# Copyright 2026 FORGE-X contributors.
# Licensed under the Apache License, Version 2.0.
# See the repository LICENSE file for the full license text.
"""PLE local-tool adapter for the FORGE-X engineering engine."""
from copy import deepcopy
import json
import forge_x_engine as engine

TOOL_NAME="forge_x_calculate"
CALCULATE_SCHEMA={"type":"function","function":{"name":TOOL_NAME,"description":"Calculate a supported structural, civil, electrical, or mechanical quantity. Prefer each input as {value, unit}; bare numbers are assumed SI base units and flagged. A numerical cross-check is not engineering approval.","parameters":{"type":"object","properties":{"discipline":{"type":"string","enum":["structural","civil","electrical","mechanical"]},"method":{"type":"string","enum":["axial_stress","axial_strain","hookes_law_stress","rectangular_area","prismatic_volume","discharge","ohms_law_current","electrical_power","series_resistance","newtons_second_law","kinetic_energy","mechanical_work"]},"inputs":{"type":"object"},"evidence_ids":{"type":"array","items":{"type":"string"}}},"required":["discipline","method","inputs"],"additionalProperties":False}}}
EVIDENCE_SCHEMA={"type":"function","function":{"name":"forge_x_record_evidence","description":"Record a fact with an exact excerpt from a file already read using the official read_file tool. Traceability only; source is not authenticated.","parameters":{"type":"object","properties":{"evidence_id":{"type":"string"},"source_path":{"type":"string"},"excerpt":{"type":"string"},"value":{"anyOf":[{"type":"number"},{"type":"string"},{"type":"object"},{"type":"array"},{"type":"boolean"}]},"unit":{"type":"string"},"discipline":{"type":"string"},"evidence_class":{"type":"string","enum":["DOCUMENTED","SPECIFIED","MEASURED","ASSUMPTION","ESTIMATE"]}},"required":["source_path","excerpt","value"],"additionalProperties":False}}}

def calculate_and_verify(payload):
 if not isinstance(payload,dict): raise ValueError("Payload must be an object.")
 return engine.calculate(payload.get("discipline"),payload.get("method"),payload.get("inputs"),payload.get("evidence_ids"))

def merge_tools(existing):
 if existing is None: existing=[]
 if not isinstance(existing,(list,tuple)): raise TypeError("Official tools must be a list.")
 merged=deepcopy(list(existing)); names={x.get("function",{}).get("name") for x in merged if isinstance(x,dict)}
 for schema in (CALCULATE_SCHEMA,EVIDENCE_SCHEMA):
  name=schema["function"]["name"]
  if name in names: raise ValueError("Duplicate local tool: "+name)
  merged.append(deepcopy(schema)); names.add(name)
 return merged

def extract_tool_call(value,depth=0):
 if depth>10:return None
 if isinstance(value,str):
  try:value=json.loads(value)
  except Exception:return None
 if isinstance(value,(list,tuple)):
  for item in value:
   found=extract_tool_call(item,depth+1)
   if found is not None:return found
  return None
 if not isinstance(value,dict):return None
 fn=value.get("function")
 if isinstance(fn,dict) and fn.get("name") in {TOOL_NAME,"forge_x_record_evidence"}:return value
 if value.get("name") in {TOOL_NAME,"forge_x_record_evidence"}:return value
 for key in ("args","kwargs","tool_call","tool_calls","arguments","content","message","messages"):
  if key in value:
   found=extract_tool_call(value[key],depth+1)
   if found is not None:return found
 return None

def parse_arguments(call):
 fn=call.get("function",call); args=fn.get("arguments",{})
 if isinstance(args,str):args=json.loads(args)
 if not isinstance(args,dict):raise ValueError("Tool arguments must be an object.")
 return args

def prepare_tool_result(call):
 name=call.get("name") or call.get("function",{}).get("name"); args=parse_arguments(call)
 if name==TOOL_NAME:return calculate_and_verify(args)
 if name=="forge_x_record_evidence":
  args.setdefault("evidence_id","")
  return engine.record_evidence(**args)
 raise ValueError("Unsupported FORGE-X local tool.")

def tool_call_id(call): return call.get("id") or call.get("tool_call_id") or "forge-x-local-tool"
