"""Versioned, CPU-light analytic effects; no CFD/FEA or empirical material claim."""
from __future__ import annotations
import math
from .effects_math import radius,mean_speed,FlowTravel,rod_temperature

METRIC_SCALE=.1  # one scene unit = 0.1 m, for these two explicitly scaled demonstrations
FLOW_COLD=(.012,.36,.90,1.)
FLOW_HOT=(1.,.43,.018,1.)
HEAT_STOPS=((0.,(.015,.09,.55,1.)),(.25,(.01,.55,.82,1.)),(.5,(.055,.78,.34,1.)),
            (.75,(1.,.64,.035,1.)),(1.,(.95,.10,.015,1.)))

def finite(v,lo,hi):
    return type(v) in (float,int) and math.isfinite(v) and lo<=v<=hi

def validate_effect(node,cfg):
    e=node["effect"]
    if not isinstance(e,dict) or e.get("type") not in ("duct_flow","heat_diffusion"):
        raise ValueError("Unsupported engineering effect")
    if node["asset"]!="straight_pipe" or node["motion"]["kind"]!="fixed" or node.get("parent") or "separation" in node or node.get("geometry_backend"):
        raise ValueError("Effects currently require a fixed native straight_pipe without hierarchy/separation")
    if not cfg.get("production") or cfg["frames"]>3000:
        raise ValueError("Effects require a production job of at most 3000 frames")
    ratio=node["parameters"].get("throat_ratio",1.)
    d=node["parameters"].get("diameter",.8);L=node["parameters"].get("length",2.2)
    if not finite(d,.5,5) or not finite(L,1,12):raise ValueError("Effect dimensions outside verified illustrative range")
    if e["type"]=="duct_flow":
        if set(e)!={"type","flow_lps","clock_seconds","particles"} or not finite(e["flow_lps"],.05,8) or not finite(e["clock_seconds"],.1,60) or type(e["particles"]) is not int or not 8<=e["particles"]<=64:
            raise ValueError("Invalid flow specification")
        if not .4<=ratio<=.9 or "section" not in node or node["section"]["axis"] not in ("X","Y") or node["section"]["offset"]!=0:
            raise ValueError("Duct flow requires a longitudinal centered cutaway and a narrowed bore")
        model=flow_model(node)
        if e["clock_seconds"]/(cfg["frames"]-1)>model.t[-1]*.25:
            raise ValueError("Tracer time step too large; increase frames or shorten model clock")
    else:
        if set(e)!={"type","alpha_m2_s","baseline_c","amplitude_c","clock_seconds"} or not finite(e["alpha_m2_s"],1e-7,.001) or not finite(e["baseline_c"],0,100) or not finite(e["amplitude_c"],1,200) or not finite(e["clock_seconds"],1,3600):
            raise ValueError("Invalid heat specification")
        if ratio!=1 or "section" in node:raise ValueError("Heat model requires an uncut constant-section tube")
    return e

def flow_model(node):
    p=node["parameters"];e=node["effect"];L=p.get("length",2.2);wide=p.get("diameter",.8)*.5*.76
    # m³/s = L/s * .001, scene unit = .1 m: one scene unit³ = 1 litre.
    Q=e["flow_lps"]*.001/METRIC_SCALE**3
    return FlowTravel(Q,L,wide,wide*p.get("throat_ratio",1.),n=4000)

def flow_analytics(model):
    Li=model.L
    u0=mean_speed(0,model.Q,Li,model.wide,model.narrow)
    ut=mean_speed(Li/2,model.Q,Li,model.wide,model.narrow)
    max_flux=max(abs(math.pi*radius(Li*i/1000,Li,model.wide,model.narrow)**2*mean_speed(Li*i/1000,model.Q,Li,model.wide,model.narrow)-model.Q) for i in range(1001))
    # Independent centered finite-difference check of the integrated travel-time table, away from wrap.
    dt=model.t[-1]*1e-4
    err=0.
    for i in range(1,100):
        t=model.t[-1]*i/100
        x=model.position(t);v=mean_speed(x,model.Q,Li,model.wide,model.narrow)
        rate=(model.position(t+dt)-model.position(t-dt))/(2*dt)
        err=max(err,abs(rate-v)/v)
    return {"inlet_m_s":u0*METRIC_SCALE,"throat_m_s":ut*METRIC_SCALE,"speed_ratio":ut/u0,
            "flow_lps":model.Q*METRIC_SCALE**3*1000,"transit_seconds":model.t[-1],
            "max_flux_abs_error_scene3_s":max_flux,"max_travel_relative_error":err,
            "method":"Area-mean incompressible continuity, plug-flow integration; not CFD/pressure/turbulence"}

def particle_state(model,index,count,t):
    """Deterministic seeded stream markers in local tube space; no artificial life or fluid surface."""
    phase=(index+.5)/count*model.t[-1]
    # Distribute offsets with a deterministic irrational-angle sequence.
    theta=index*math.pi*(3-math.sqrt(5))
    frac=.15+.45*((index*7)%count+.5)/count
    x,y,z=model.xyz(t+phase,frac,theta)
    r=min(.047,model.narrow*.10)
    scale=min(1.,max(0.,min(x,model.L-x)/r))  # tiny at open inlet/outlet
    R=r*scale
    v=mean_speed(x,model.Q,model.L,model.wide,model.narrow)
    lo=mean_speed(0,model.Q,model.L,model.wide,model.narrow);hi=mean_speed(model.L/2,model.Q,model.L,model.wide,model.narrow)
    u=max(0.,min(1.,(v-lo)/(hi-lo)))
    color=tuple(a+(b-a)*u for a,b in zip(FLOW_COLD,FLOW_HOT))
    # Radius minimum across the sphere's axial extent; exact for this symmetric radius profile.
    closest=max(x-R,min(model.L/2,x+R))
    clearance=radius(closest,model.L,model.wide,model.narrow)-math.hypot(y,z)-R
    if clearance<-1e-8:raise ValueError("Tracer sphere outside analytic bore")
    return {"position":(y,z,x-model.L/2),"scale":scale,"radius":r,
            "color":color,"clearance_scene_units":clearance,"speed_m_s":v*METRIC_SCALE}

def heat_factor(node,t):
    L=node["parameters"].get("length",2.2)*METRIC_SCALE
    return math.exp(-node["effect"]["alpha_m2_s"]*(math.pi/L)**2*t)

def heat_analytics(node):
    e=node["effect"];L=node["parameters"].get("length",2.2)*METRIC_SCALE
    b,A,alpha,clock=(e[k] for k in ("baseline_c","amplitude_c","alpha_m2_s","clock_seconds"))
    func=lambda x,t:rod_temperature(x,t,L,alpha,b,A)
    # Central differences of the closed form at interior points independently check the PDE.
    dx=L*1e-4;dt=min(.01,clock*1e-4)
    maxres=0.
    for x in (L*.2,L*.4,L*.6,L*.8):
        for t in (clock*.2,clock*.5,clock*.8):
            dT=(func(x,t+dt)-func(x,t-dt))/(2*dt)
            dxx=(func(x+dx,t)-2*func(x,t)+func(x-dx,t))/dx**2
            maxres=max(maxres,abs(dT-alpha*dxx))
    return {"length_m":L,"alpha_m2_s":alpha,"boundary_c":b,"start_peak_c":b+A,"end_peak_c":func(L/2,clock),
            "clock_seconds":clock,"max_pde_residual_c_s":maxres,
            "method":"Exact one-dimensional heat-equation sine mode; fixed ends and insulated radial surface; homogeneous illustrative material"}
