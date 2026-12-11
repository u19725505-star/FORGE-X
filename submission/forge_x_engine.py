# Copyright 2026 FORGE-X contributors.
# Licensed under the Apache License, Version 2.0.
# See the repository LICENSE file for the full license text.
"""FORGE-X task-scoped evidence, dimensional reasoning and audit engine.

A numerical cross-check is not engineering approval. A file observation is
not an authenticated source. Missing evidence remains UNRESOLVED.
"""
from __future__ import annotations
import contextvars, hashlib, json, math, os, threading, uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ENGINE_VERSION = "1.0.0"
_LOCK = threading.RLock()
_TASK = contextvars.ContextVar("forge_x_task", default=None)
_STATE_ROOT = Path(os.environ.get("FORGE_X_STATE_DIR", "/tmp/forge-x-state"))

# Dimensions: mass, length, time, current, temperature.
D0=(0,0,0,0,0)
UNITS={
 "1":(1.0,D0),"dimensionless":(1.0,D0),
 "kg":(1.0,(1,0,0,0,0)),"g":(1e-3,(1,0,0,0,0)),"lbm":(0.45359237,(1,0,0,0,0)),
 "m":(1.0,(0,1,0,0,0)),"cm":(1e-2,(0,1,0,0,0)),"mm":(1e-3,(0,1,0,0,0)),
 "km":(1e3,(0,1,0,0,0)),"ft":(0.3048,(0,1,0,0,0)),"in":(0.0254,(0,1,0,0,0)),
 "m2":(1.0,(0,2,0,0,0)),"m^2":(1.0,(0,2,0,0,0)),"cm2":(1e-4,(0,2,0,0,0)),
 "mm2":(1e-6,(0,2,0,0,0)),"ft2":(0.09290304,(0,2,0,0,0)),"in2":(0.00064516,(0,2,0,0,0)),
 "m3":(1.0,(0,3,0,0,0)),"m^3":(1.0,(0,3,0,0,0)),"L":(1e-3,(0,3,0,0,0)),
 "ft3":(0.028316846592,(0,3,0,0,0)),"in3":(1.6387064e-5,(0,3,0,0,0)),"gal":(0.003785411784,(0,3,0,0,0)),
 "s":(1.0,(0,0,1,0,0)),"min":(60.0,(0,0,1,0,0)),"h":(3600.0,(0,0,1,0,0)),
 "N":(1.0,(1,1,-2,0,0)),"kN":(1000.0,(1,1,-2,0,0)),"lbf":(4.4482216152605,(1,1,-2,0,0)),"kip":(4448.2216152605,(1,1,-2,0,0)),
 "Pa":(1.0,(1,-1,-2,0,0)),"kPa":(1000.0,(1,-1,-2,0,0)),"MPa":(1e6,(1,-1,-2,0,0)),"GPa":(1e9,(1,-1,-2,0,0)),"psi":(6894.757293168,(1,-1,-2,0,0)),"ksi":(6894757.293168,(1,-1,-2,0,0)),"psf":(47.88025898,(1,-1,-2,0,0)),
 "V":(1.0,(1,2,-3,-1,0)),"A":(1.0,(0,0,0,1,0)),
 "ohm":(1.0,(1,2,-3,-2,0)),"Ω":(1.0,(1,2,-3,-2,0)),
 "W":(1.0,(1,2,-3,0,0)),"kW":(1000.0,(1,2,-3,0,0)),"hp":(745.6998716,(1,2,-3,0,0)),
 "J":(1.0,(1,2,-2,0,0)),"kJ":(1000.0,(1,2,-2,0,0)),"ft-lbf":(1.3558179483,(1,2,-2,0,0)),"in-lbf":(0.112984829,(1,2,-2,0,0)),
 "m/s":(1.0,(0,1,-1,0,0)),"ft/s":(0.3048,(0,1,-1,0,0)),"mph":(0.44704,(0,1,-1,0,0)),"km/h":(0.2777777778,(0,1,-1,0,0)),
 "m/s2":(1.0,(0,1,-2,0,0)),"m/s^2":(1.0,(0,1,-2,0,0)),"ft/s2":(0.3048,(0,1,-2,0,0)),
}
def utc_now(): return datetime.now(timezone.utc).isoformat()
def digest(value):
 raw=value if isinstance(value,bytes) else json.dumps(value,sort_keys=True,ensure_ascii=False,default=str).encode()
 return hashlib.sha256(raw).hexdigest()
def _task_dir():
 ctx=_TASK.get(); p=_STATE_ROOT/(ctx["task_id"] if ctx else "unscoped"); p.mkdir(parents=True,exist_ok=True); return p
def _append(name,record):
 with _LOCK,(_task_dir()/name).open("a",encoding="utf-8") as f: f.write(json.dumps(record,sort_keys=True,ensure_ascii=False,default=str,allow_nan=False)+"\n")
def event(kind,payload=None):
 p=payload or {}; r={"timestamp":utc_now(),"engine_version":ENGINE_VERSION,"task_id":(_TASK.get() or {}).get("task_id"),"event_type":kind,"payload":p,"payload_sha256":digest(p)}; _append("events.jsonl",r); return r
def begin_task(instruction,workdir,task_id=None):
 task_id=task_id or "task-"+uuid.uuid4().hex
 ctx={"task_id":task_id,"instruction_sha256":digest(instruction),"workdir":str(workdir),"started_at":utc_now(),"status":"RUNNING","observed_files":{},"evidence_records":{},"graph":EvidenceGraph()}
 _TASK.set(ctx); _append("task.jsonl",{k:v for k,v in ctx.items() if k not in {"observed_files","evidence_records","graph"}}); event("TASK_STARTED",{"instruction_sha256":ctx["instruction_sha256"],"workdir":str(workdir)}); return task_id
def end_task(final_message=None):
 ctx=_TASK.get()
 if not ctx:return {"status":"NO_ACTIVE_TASK"}
 r={"task_id":ctx["task_id"],"status":"COMPLETED","ended_at":utc_now(),"final_message_sha256":digest(final_message or ""),"observed_file_count":len(ctx["observed_files"])}
 _append("task.jsonl",r); event("TASK_ENDED",r); _TASK.set(None); return r

@dataclass(frozen=True)
class Quantity:
 si_value: float
 dimensions: tuple[int,int,int,int,int]
 assumed_si: bool=False
 def __post_init__(self):
  if not math.isfinite(float(self.si_value)): raise ValueError("Quantity must be finite.")
 @classmethod
 def parse(cls,raw,default_unit):
  if isinstance(raw,bool): raise ValueError("Boolean is not a physical quantity.")
  if isinstance(raw,dict):
   if set(raw)!={"value","unit"} or isinstance(raw["value"],bool): raise ValueError("Quantity object requires numeric value and unit.")
   value,unit=float(raw["value"]),str(raw["unit"]); assumed=False
  else: value,unit,assumed=float(raw),default_unit,True
  if not math.isfinite(value): raise ValueError("Quantity must be finite.")
  if unit not in UNITS: raise ValueError("Unsupported unit: "+unit)
  factor,dims=UNITS[unit]; return cls(value*factor,dims,assumed)
 def require(self,unit,name):
  if unit not in UNITS or self.dimensions!=UNITS[unit][1]: raise ValueError(f"{name} has incompatible dimensions; expected {unit}.")
  return self.si_value
 def to(self,unit):
  if unit not in UNITS or self.dimensions!=UNITS[unit][1]: raise ValueError("Incompatible unit conversion.")
  return self.si_value/UNITS[unit][0]
 def __add__(self,other):
  if not isinstance(other,Quantity) or self.dimensions!=other.dimensions: raise ValueError("Cannot add quantities with incompatible dimensions.")
  return Quantity(self.si_value+other.si_value,self.dimensions,self.assumed_si or other.assumed_si)
 def __sub__(self,other):
  if not isinstance(other,Quantity) or self.dimensions!=other.dimensions: raise ValueError("Cannot subtract quantities with incompatible dimensions.")
  return Quantity(self.si_value-other.si_value,self.dimensions,self.assumed_si or other.assumed_si)
 def __mul__(self,other):
  if isinstance(other,Quantity): return Quantity(self.si_value*other.si_value,tuple(a+b for a,b in zip(self.dimensions,other.dimensions)),self.assumed_si or other.assumed_si)
  return Quantity(self.si_value*float(other),self.dimensions,self.assumed_si)
 def __truediv__(self,other):
  if isinstance(other,Quantity):
   if other.si_value==0: raise ZeroDivisionError("Quantity division by zero.")
   return Quantity(self.si_value/other.si_value,tuple(a-b for a,b in zip(self.dimensions,other.dimensions)),self.assumed_si or other.assumed_si)
  if float(other)==0: raise ZeroDivisionError("Quantity division by zero.")
  return Quantity(self.si_value/float(other),self.dimensions,self.assumed_si)
 def __pow__(self,power):
  if not isinstance(power,int): raise ValueError("Only integer quantity powers are supported.")
  return Quantity(self.si_value**power,tuple(a*power for a in self.dimensions),self.assumed_si)

class EvidenceGraph:
 def __init__(self):
  self.nodes={}; self.edges={}
 def add_node(self,node_id,status="ACTIVE"):
  self.nodes[node_id]=status; self.edges.setdefault(node_id,set())
 def _reachable(self,start,target):
  seen=set(); stack=[start]
  while stack:
   node=stack.pop()
   if node==target:return True
   if node in seen:continue
   seen.add(node); stack.extend(self.edges.get(node,()))
  return False
 def add_dependency(self,upstream,downstream):
  self.add_node(upstream); self.add_node(downstream)
  if upstream==downstream or self._reachable(downstream,upstream): raise ValueError("Evidence dependency cycle rejected.")
  self.edges[upstream].add(downstream)
 def invalidate(self,node_id,reason):
  if node_id not in self.nodes: raise KeyError(node_id)
  affected=[]; stack=[node_id]
  while stack:
   node=stack.pop()
   if node in affected:continue
   affected.append(node); self.nodes[node]="INVALIDATED"; stack.extend(self.edges.get(node,()))
  return {"invalidated":affected,"reason":reason}
 def summary(self):
  return {"nodes":len(self.nodes),"invalidated":[k for k,v in self.nodes.items() if v=="INVALIDATED"]}

METHODS={
 "structural":{"axial_stress","axial_strain","hookes_law_stress"},
 "civil":{"rectangular_area","prismatic_volume","discharge"},
 "electrical":{"ohms_law_current","electrical_power","series_resistance"},
 "mechanical":{"newtons_second_law","kinetic_energy","mechanical_work"}}
def _q(x,k,u):
 if k not in x: raise ValueError("Missing required input: "+k)
 return Quantity.parse(x[k],u).require(u,k)
def calculate(discipline,method,inputs,evidence_ids=None):
 d,m=str(discipline).lower(),str(method).lower()
 # Preserve the original four-tool runtime names as aliases for compatibility.
 m={"flow_rate":"discharge","ohms_law":"ohms_law_current"}.get(m,m)
 if d not in METHODS or m not in METHODS[d]: raise ValueError("Unsupported discipline/method combination.")
 if not isinstance(inputs,dict): raise ValueError("inputs must be an object.")
 assumptions=[]
 for k,v in inputs.items():
  if isinstance(v,dict): continue
  if isinstance(v,list) and all(isinstance(item,dict) for item in v): continue
  assumptions.append(f"{k}: bare numeric interpreted in SI base units")
 ctx=_TASK.get()
 evidence_ids=list(evidence_ids or [])
 if evidence_ids:
  if not ctx: raise ValueError("Evidence IDs require an active task.")
  missing=[eid for eid in evidence_ids if eid not in ctx["evidence_records"]]
  invalid=[eid for eid in evidence_ids if eid in ctx["evidence_records"] and ctx["graph"].nodes.get(eid)=="INVALIDATED"]
  if missing or invalid: raise ValueError(f"Evidence references unavailable or invalidated: missing={missing}, invalidated={invalid}")
 if m=="axial_stress":
  f,a=_q(inputs,"force","N"),_q(inputs,"area","m2")
  if a<=0: raise ValueError("Area must be positive.")
  x={"force_N":f,"area_m2":a}; result,unit,eq=f/a,"Pa","sigma = F/A"; check=f*(1/a)
 elif m=="axial_strain":
  dl,L=_q(inputs,"change_length","m"),_q(inputs,"original_length","m")
  if L<=0: raise ValueError("Original length must be positive.")
  x={"change_length_m":dl,"original_length_m":L}; result,unit,eq=dl/L,"dimensionless","epsilon = delta_L/L"; check=(dl*1000)/(L*1000)
 elif m=="hookes_law_stress":
  E,e=_q(inputs,"elastic_modulus","Pa"),_q(inputs,"strain","1")
  if E<=0: raise ValueError("Elastic modulus must be positive.")
  x={"elastic_modulus_Pa":E,"strain":e}; result,unit,eq=E*e,"Pa","sigma = E*epsilon"; check=e*E
 elif m=="rectangular_area":
  L,w=_q(inputs,"length","m"),_q(inputs,"width","m")
  if L<=0 or w<=0: raise ValueError("Length and width must be positive.")
  x={"length_m":L,"width_m":w}; result,unit,eq=L*w,"m2","A = L*W"; check=w*L
 elif m=="prismatic_volume":
  a,z=_q(inputs,"area","m2"),_q(inputs,"depth","m")
  if a<=0 or z<=0: raise ValueError("Area and depth must be positive.")
  x={"area_m2":a,"depth_m":z}; result,unit,eq=a*z,"m3","V = A*d"; check=z*a
 elif m=="discharge":
  v,t=_q(inputs,"volume","m3"),_q(inputs,"time","s")
  if v<0 or t<=0: raise ValueError("Volume must be nonnegative and time positive.")
  x={"volume_m3":v,"time_s":t}; result,unit,eq=v/t,"m3/s","Q = V/t"; check=v*(1/t)
 elif m=="ohms_law_current":
  v,r=_q(inputs,"voltage","V"),_q(inputs,"resistance","ohm")
  if r<=0: raise ValueError("Resistance must be positive.")
  x={"voltage_V":v,"resistance_ohm":r}; result,unit,eq=v/r,"A","I = V/R"; check=v*(1/r)
 elif m=="electrical_power":
  v,i=_q(inputs,"voltage","V"),_q(inputs,"current","A")
  x={"voltage_V":v,"current_A":i}; result,unit,eq=v*i,"W","P = V*I"; check=i*v
 elif m=="series_resistance":
  vals=inputs.get("resistances")
  if not isinstance(vals,list) or not vals: raise ValueError("resistances must be a non-empty list.")
  rs=[Quantity.parse(v,"ohm").require("ohm",f"resistances[{i}]") for i,v in enumerate(vals)]
  if any(v<0 for v in rs): raise ValueError("Resistance must be nonnegative.")
  x={"resistances_ohm":rs}; result,unit,eq=sum(rs),"ohm","R_total = sum(R_i)"; check=math.fsum(rs)
 elif m=="newtons_second_law":
  mass,a=_q(inputs,"mass","kg"),_q(inputs,"acceleration","m/s2")
  if mass<0: raise ValueError("Mass must be nonnegative.")
  x={"mass_kg":mass,"acceleration_m_s2":a}; result,unit,eq=mass*a,"N","F = m*a"; check=a*mass
 elif m=="kinetic_energy":
  mass,v=_q(inputs,"mass","kg"),_q(inputs,"velocity","m/s")
  if mass<0: raise ValueError("Mass must be nonnegative.")
  x={"mass_kg":mass,"velocity_m_s":v}; result,unit,eq=0.5*mass*v*v,"J","KE = 0.5*m*v^2"; check=(v*v*mass)/2
 else:
  f,z=_q(inputs,"force","N"),_q(inputs,"distance","m")
  x={"force_N":f,"distance_m":z}; result,unit,eq=f*z,"J","W = F*d"; check=z*f
 result,check=float(result),float(check)
 if not math.isfinite(result) or not math.isfinite(check): raise ValueError("Non-finite calculation result.")
 error=abs(result-check); status="NUMERICALLY_CONSISTENT" if error<=max(1e-12,abs(result)*1e-10) else "FAIL"
 rec={"calculation_id":"CAL-"+uuid.uuid4().hex[:16],"discipline":d,"method":m,"equation":eq,"normalized_inputs":x,"result_si":result,"result_unit":unit,"cross_check_si":check,"absolute_difference":error,"verification_status":status,"evidence_ids":list(evidence_ids or []),"input_assumptions":assumptions,"engineering_status":"UNRESOLVED","engineering_signoff":False,"evidence_authenticated":False,"timestamp":utc_now()}
 _append("calculations.jsonl",rec)
 if ctx:
  ctx["graph"].add_node(rec["calculation_id"])
  for eid in evidence_ids: ctx["graph"].add_dependency(eid,rec["calculation_id"])
 event("CALCULATION_RECORDED",{"calculation_id":rec["calculation_id"],"method":m,"status":status})
 return {"discipline":d,"method":m,"equation":eq,"result":result,"unit":unit,"independent_result":check,"absolute_difference":error,"verification_status":status,"engineering_status":"UNRESOLVED","engineering_signoff":False,"evidence_authenticated":False,"calculation_id":rec["calculation_id"],"evidence_ids":rec["evidence_ids"],"input_assumptions":assumptions,"limitations":["Numerical cross-check is not independent engineering verification.","Source evidence is not authenticated by this tool.","Codes, load combinations, boundary conditions and design criteria require task-specific review.","No professional engineering signoff is implied."]}

def observe_tool_result(args,kwargs,result):
 call=next((x for x in list(args or ())+list((kwargs or {}).values()) if isinstance(x,dict) and ("name" in x or "function" in x)),None)
 name,params="unknown",{}
 if call:
  name=call.get("name") or call.get("function",{}).get("name") or "unknown"; fn=call.get("function",call); raw=fn.get("arguments",{}) if isinstance(fn,dict) else {}
  try: params=json.loads(raw) if isinstance(raw,str) else (raw if isinstance(raw,dict) else {})
  except Exception: params={}
 event("TOOL_RESULT_OBSERVED",{"tool_name":name,"arguments_sha256":digest(params),"result_sha256":digest(str(result)),"result_preview":str(result)[:2000]})
 if name=="read_file" and isinstance(result,str) and _TASK.get():
  path=str(params.get("path",""))
  if path:
   _TASK.get()["observed_files"][path]={"text":result,"sha256":digest(result)}
   _append("file_observations.jsonl",{"path":path,"sha256":digest(result),"characters":len(result),"timestamp":utc_now()})
 return result

def record_evidence(evidence_id,source_path,excerpt,value,unit=None,discipline=None,evidence_class="DOCUMENTED"):
 ctx=_TASK.get()
 if not ctx: raise ValueError("No active task context.")
 if evidence_id and evidence_id in ctx["evidence_records"]: raise ValueError("Duplicate evidence ID.")
 if source_path not in ctx["observed_files"]: raise ValueError("Source path has not been observed through read_file in this task.")
 if not excerpt or excerpt not in ctx["observed_files"][source_path]["text"]: raise ValueError("Excerpt must match text returned by read_file.")
 if evidence_class not in {"DOCUMENTED","SPECIFIED","MEASURED","ASSUMPTION","ESTIMATE"}: raise ValueError("Unsupported evidence class.")
 rec={"evidence_id":evidence_id or "EVD-"+uuid.uuid4().hex[:16],"source_path":source_path,"source_sha256":ctx["observed_files"][source_path]["sha256"],"excerpt":excerpt,"excerpt_sha256":digest(excerpt),"value":value,"unit":unit,"discipline":discipline,"evidence_class":evidence_class,"source_authenticated":False,"status":"OBSERVED_NOT_AUTHENTICATED","timestamp":utc_now()}
 _append("evidence.jsonl",rec); ctx["evidence_records"][rec["evidence_id"]]=rec; ctx["graph"].add_node(rec["evidence_id"]); event("EVIDENCE_RECORDED",{"evidence_id":rec["evidence_id"],"source_path":source_path,"class":evidence_class}); return rec

def prepare_messages(messages):
 prompt=("You are FORGE-X, an autonomous engineering agent in the official PLE task container. Inspect the task and referenced files first. Plan deliverables, constraints, criteria, assumptions and missing inputs. Use only exposed tools. Read source files before extracting facts. For important facts, call forge_x_record_evidence with an exact excerpt from a file previously read; this is traceability, not source authentication. Use forge_x_calculate for supported quantitative methods and attach evidence IDs where available. Prefer {value, unit} inputs; bare numbers are assumed SI base units and flagged. Numerical cross-checks are not independent engineering verification or professional signoff. Check dimensions, units, codes, load cases, boundary conditions and safety margins. Produce every requested deliverable at the exact path, then re-open and inspect it. Report missing evidence, assumptions, unresolved checks and failed tests honestly. Finish with deliverables, key results, verification and unresolved risks.")
 if not isinstance(messages,list): return messages
 if any(isinstance(m,dict) and m.get("role")=="system" and "You are FORGE-X" in str(m.get("content","")) for m in messages): return messages
 return [{"role":"system","content":prompt}]+list(messages)

def invalidate_evidence(evidence_id,reason):
 ctx=_TASK.get()
 if not ctx or evidence_id not in ctx["evidence_records"]: raise ValueError("Unknown evidence ID.")
 result=ctx["graph"].invalidate(evidence_id,reason)
 event("EVIDENCE_INVALIDATED",result)
 return result

def task_status():
 ctx=_TASK.get()
 return {"task":{k:v for k,v in (ctx or {}).items() if k not in {"observed_files","evidence_records","graph"}},"observed_files":list((ctx or {}).get("observed_files",{})),"evidence_count":len((ctx or {}).get("evidence_records",{})),"graph":(ctx or {}).get("graph").summary() if ctx else {},"state_dir":str(_task_dir())}
