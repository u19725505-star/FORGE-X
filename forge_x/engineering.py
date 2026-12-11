"""Deterministic SI calculations; arithmetic consistency is not engineering approval."""
import math

def _n(d, k, lo=None, gt=False):
    v=d.get(k)
    if isinstance(v,bool) or not isinstance(v,(int,float)):
        raise ValueError(f"{k} must be a finite number")
    try:
        v=float(v)
    except (OverflowError, ValueError):
        raise ValueError(f"{k} must be a finite number") from None
    if not math.isfinite(v):
        raise ValueError(f"{k} must be a finite number")
    if lo is not None and (v<=lo if gt else v<lo):
        raise ValueError(f"{k} must be {'>' if gt else '>='} {lo}")
    return v

def _out(d,m,f,ins,outs,res,tol,assumptions):
    finite=all(math.isfinite(v) for v in outs.values()) and math.isfinite(res) and math.isfinite(tol)
    if not finite:
        raise ValueError("calculation overflowed or produced a non-finite result")
    ok=abs(res)<=tol
    return {"ok":ok,"discipline":d,"method":m,"formula":f,"inputs_si":ins,"results_si":outs,
      "arithmetic_check":{"type":"equation_identity_residual","absolute_residual":abs(res),"tolerance":tol,"status":"CONSISTENT" if ok else "INCONSISTENT"},
      "engineering_review":"REQUIRED","code_compliance":"NOT_ASSESSED","input_provenance":"Caller-supplied; not independently authenticated","assumptions":assumptions}

def calculate(discipline,method,inputs):
    if not isinstance(inputs,dict): raise ValueError("inputs must be a JSON object")
    d=str(discipline).strip().lower(); m=str(method).strip().lower()
    if d=="structural" and m=="axial_stress":
        F=_n(inputs,"force_n"); A=_n(inputs,"area_m2",0,True); s=F/A
        return _out(d,m,"sigma = F / A",{"force_n":F,"area_m2":A},{"stress_pa":s,"stress_mpa":s/1e6},s*A-F,max(abs(F)*1e-12,1e-12),["Uniform axial stress only; eccentricity, buckling, connections, and code factors are not assessed."])
    if d=="structural" and m=="bending_stress":
        M=_n(inputs,"moment_nm"); S=_n(inputs,"section_modulus_m3",0,True); s=M/S
        return _out(d,m,"sigma = M / S",{"moment_nm":M,"section_modulus_m3":S},{"stress_pa":s,"stress_mpa":s/1e6},s*S-M,max(abs(M)*1e-12,1e-12),["Elastic flexure only; stability, combined stresses, and code checks are not assessed."])
    if d=="civil" and m=="flow_rate":
        V=_n(inputs,"volume_m3",0); t=_n(inputs,"time_s",0,True); q=V/t
        return _out(d,m,"Q = V / t",{"volume_m3":V,"time_s":t},{"flow_rate_m3_s":q,"flow_rate_l_s":q*1000},q*t-V,max(abs(V)*1e-12,1e-12),["Average flow; transient behavior and system capacity are not assessed."])
    if d=="civil" and m=="hydraulic_gradient":
        h=_n(inputs,"head_loss_m",0); L=_n(inputs,"length_m",0,True); i=h/L
        return _out(d,m,"i = h_f / L",{"head_loss_m":h,"length_m":L},{"hydraulic_gradient":i},i*L-h,max(abs(h)*1e-12,1e-12),["Average gradient; friction model, flow regime, and boundary conditions are not assessed."])
    if d=="electrical" and m=="ohms_law":
        V=_n(inputs,"voltage_v"); R=_n(inputs,"resistance_ohm",0,True); I=V/R; P=V*I
        return _out(d,m,"I = V / R; P = V I",{"voltage_v":V,"resistance_ohm":R},{"current_a":I,"power_w":P},I*R-V,max(abs(V)*1e-12,1e-12),["Ideal resistive DC; AC impedance, harmonics, thermal limits, and protection are not assessed."])
    if d=="electrical" and m=="three_phase_power":
        V=_n(inputs,"line_voltage_v",0); I=_n(inputs,"line_current_a",0); pf=_n(inputs,"power_factor",0)
        if pf>1: raise ValueError("power_factor must be <= 1")
        P=math.sqrt(3)*V*I*pf
        return _out(d,m,"P = sqrt(3) V_LL I_L PF",{"line_voltage_v":V,"line_current_a":I,"power_factor":pf},{"real_power_w":P,"real_power_kw":P/1000},P-math.sqrt(3)*V*I*pf,max(abs(P)*1e-12,1e-12),["Balanced three-phase system; line quantities and total power factor assumed."])
    if d=="mechanical" and m=="kinetic_energy":
        mass=_n(inputs,"mass_kg",0); v=_n(inputs,"velocity_m_s"); E=.5*mass*v*v
        return _out(d,m,"E_k = 0.5 m v^2",{"mass_kg":mass,"velocity_m_s":v},{"kinetic_energy_j":E},2*E-mass*v*v,max(abs(mass*v*v)*1e-12,1e-12),["Translational kinetic energy only; rotation, losses, and system constraints are not assessed."])
    if d=="mechanical" and m=="shaft_power":
        T=_n(inputs,"torque_nm"); n=_n(inputs,"speed_rpm"); w=2*math.pi*n/60; P=T*w
        return _out(d,m,"P = T omega; omega = 2 pi n / 60",{"torque_nm":T,"speed_rpm":n},{"angular_speed_rad_s":w,"shaft_power_w":P,"shaft_power_kw":P/1000},P-T*w,max(abs(P)*1e-12,1e-12),["Steady shaft power; efficiency, transient loading, and component ratings are not assessed."])
    methods={"structural":["axial_stress","bending_stress"],"civil":["flow_rate","hydraulic_gradient"],"electrical":["ohms_law","three_phase_power"],"mechanical":["kinetic_energy","shaft_power"]}
    if d not in methods: raise ValueError(f"unsupported discipline: {d}")
    raise ValueError(f"unsupported {d} method {m!r}; choose from {', '.join(methods[d])}")
