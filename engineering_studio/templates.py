"""Reusable, original engineering shot templates using schema-2 asset/motion contracts."""
from __future__ import annotations
import copy
import json
import math
from pathlib import Path
from .config import validate

ROOT=Path(__file__).resolve().parents[1]
PROFILES={
    # width, height, FPS, seconds, per-shot samples, threshold, denoise
    "smoke":(480,270,6,2,(6,8,10),(.08,.07,.06),"off"),
    "preview":(480,270,12,4,(16,24,24),(.045,.035,.035),"nlmeans"),
    "cpu1080p":(1920,1080,24,3,(6,10,8),(.10,.08,.09),"oidn"),
    "1080p":(1920,1080,24,4,(128,192,160),(.018,.012,.015),"oidn"),
    "4k":(3840,2160,24,4,(192,256,224),(.015,.009,.012),"oidn"),
}
TEMPLATES={
    "gear_train":{"label":"Spur gears and bearing cutaway","concept":"24-tooth driver and 12-tooth follower; nominal ratio and staged lift."},
    "screw_travel":{"label":"Rotation to linear travel","concept":"Ideal prescribed bolt rotation and axial travel; no certified thread fit."},
    "rotor_stator":{"label":"Rotor and stator cutaway","concept":"Conceptual rotating and stationary rows with separated stator; no flow simulation."},
    "venturi_flow":{"label":"Venturi mean-flow cutaway","concept":"Incompressible area-mean continuity; animated markers colored by model speed, not CFD."},
    "heat_diffusion":{"label":"Axial heat diffusion","concept":"Exact heat-equation mode in a homogeneous constant-section tube; scientific false color."},
}

def _hold(id,position,target,lens,visible,purpose,action,ref):
    return dict(id=id,start=1,end=1,purpose=purpose,subject_action=action,reference=ref,
                move="hold",position=position,end_position=position.copy(),target=target,lens_mm=lens,visible=visible)

def _dolly(id,position,target,lens,visible,purpose,action,ref,factor=.86):
    s=_hold(id,position,target,lens,visible,purpose,action,ref)
    s["move"]="dolly";s["end_position"]=[t+factor*(p-t) for p,t in zip(position,target)]
    return s

def _orbit(id,position,target,lens,visible,purpose,action,ref,degrees=13):
    s=_hold(id,position,target,lens,visible,purpose,action,ref)
    a=math.radians(degrees);x=position[0]-target[0];y=position[1]-target[1]
    s["move"]="orbit";s["end_position"]=[target[0]+x*math.cos(a)-y*math.sin(a),target[1]+x*math.sin(a)+y*math.cos(a),position[2]]
    return s

def _node(id,asset,d,l,location,motion,**extra):
    return {"id":id,"asset":asset,"parameters":{"diameter":d,"length":l},"location":location,"motion":motion,**extra}

def _base(name,nodes,shots,allow,motion_end=.92):
    return dict(schema_version=2,name=name,scene="assembly",frames=12,fps=6,width=480,height=270,samples=10,
                adaptive_threshold=.06,lighting="studio",denoise="off",motion_end=motion_end,components=nodes,
                camera={"position":[4,-8,5],"target":[0,0,1.2],"ortho_scale":7},allow_overlap=allow,
                cinematic={"arc_degrees":0,"machined_finish":True,"seed":17,"animated_seed":False,"indirect_clamp":4,"motion_blur":0},
                shots=shots)

def _gear():
    # Reuse the tested assembly JSON and its first/last camera geometry, rather than duplicating its parts or motion.
    c=json.loads((ROOT/"projects/gearbox_directed_hybrid_preview.json").read_text())
    # Replace occluded bearing close-up with an explicit gear detail; reveal bearing during staged lift.
    c["shots"][1]=_dolly("mesh_detail",[2.0,-7.0,4.5],[0,0,1.65],49,["input_gear","output_gear"],
                        "Show the two nominal meshing gear sizes","Driver and follower rotate in opposite directions","Keep driver at screen left",.90)
    c["shots"][2]["visible"]+=["input_bearing","output_bearing","sectioned_sleeve"]
    c["shots"][2]["purpose"]="Lift the gears to expose the shafts, bearings and cutaway"
    return c,[("Spur gear drive","24 teeth drive 12 teeth - nominal 2x speed"),("Gear mesh","Opposite rotation - ideal tooth ratio"),
              ("Bearing cutaway","Orange = section face / gears lifted for clarity")]

def _screw():
    nodes=[
        _node("washer","flat_washer",1.45,.18,[0,0,.12],{"kind":"fixed"}),
        _node("nut","hex_nut",1.25,.44,[0,0,.44],{"kind":"fixed"},section={"axis":"Y","offset":0,"keep":"positive"}),
        _node("bolt","hex_bolt",.85,2.2,[0,0,1.61],{"kind":"screw","turns":1.5,"lead":-.24})
    ]
    ids=[n["id"] for n in nodes]
    shots=[_orbit("establish",[3.1,-9.0,5.0],[0,0,1.52],44,ids,"Establish bolt, nut and washer","Bolt turns and descends","Stationary cutaway nut and washer"),
           _dolly("thread_detail",[1.9,-8.7,4.1],[0,0,1.44],48,["nut","washer","bolt"],"Show prescribed rotation and advance","Bolt rotates as it travels through nominal nut","Keep nut stationary",.92),
           _hold("travel",[2.6,-8.6,4.7],[0,0,1.48],44,ids,"Show final axial movement","Bolt continues moving toward washer","Washer is reference")]
    return _base("screw_travel",nodes,shots,[["bolt","nut"],["bolt","washer"]],.99),[
        ("Screw and nut","Illustrative rotation to axial travel"),("Nominal screw lead","1.5 turns x 0.24 scene units per turn"),("Axial displacement","Total nominal travel 0.36 scene units")]

def _rotor():
    nodes=[
        _node("shaft","shaft",.42,1.44,[0,0,.75],{"kind":"revolute","turns":.65}),
        _node("rotor","turbine_rotor",2.2,.55,[0,0,1.05],{"kind":"follow","source":"shaft"}),
        _node("stator","stator_ring",2.4,.5,[0,0,1.78],{"kind":"fixed"},separation={"offset":[0,0,.55],"start":.70,"end":1.0}),
        _node("casing","straight_pipe",3.3,1.48,[0,0,1.37],{"kind":"fixed"},section={"axis":"Y","offset":0,"keep":"positive"})
    ]
    ids=[n["id"] for n in nodes]
    shots=[_orbit("establish",[3.8,-10,5.9],[0,0,1.48],43,ids,"Establish axial stage and stationary casing","Rotor rotates inside protective cutaway","Casing stays fixed"),
           _dolly("rotor_detail",[2.5,-9,4.8],[0,0,1.48],45,["rotor","casing"],"Show rotating row through open casing","Rotor rotates below fixed stator","Fixed casing cut face",.94),
           _hold("separate",[3.4,-10,5.8],[0,0,1.65],43,ids,"Lift stator to show two rows","Stator lifts for explanation after prescribed motion","Rotor and casing remain in place")]
    # Enclosing casing overlaps AABBs by construction; no contact/clearance certification.
    return _base("rotor_stator",nodes,shots,[["shaft","rotor"],["shaft","casing"],["rotor","casing"],["stator","casing"]],.67),[
        ("Rotor and stator","Conceptual axial stage - no flow simulation"),("Rotating row","Orange = section face / casing remains fixed"),("Exploded axial stage","Stationary stator lifted for explanation")]

def _flow():
    node=_node("duct","straight_pipe",1.8,6.,[0,0,1.34],{"kind":"fixed"},
               rotation=[0,math.pi/2,0],section={"axis":"Y","offset":0,"keep":"positive"},
               effect={"type":"duct_flow","flow_lps":1.6,"clock_seconds":4.0,"particles":36})
    node["parameters"]["throat_ratio"]=.5
    ids=["duct"]
    shots=[_orbit("establish",[-1.8,-12.5,4.8],[0,0,1.47],43,ids,"Establish full longitudinal duct","Stream markers enter, contract and exit","Fixed duct and support",8),
           _dolly("throat",[.4,-11.6,4.1],[0,0,1.40],43,ids,"Show increased axial speed near throat","Continuity drives higher mean speed","Fixed sectional geometry",.93),
           _hold("outlet",[2.,-12.8,4.7],[0,0,1.40],43,ids,"Reveal wider outlet region","Markers slow again downstream","Same stationary duct")]
    c=_base("venturi_flow",[node],shots,[]);c["cinematic"]["surface_finish"]="precision"
    return c,[("Venturi continuity","Cyan slow / gold fast - mean flow"),("Narrow throat","Narrower area - greater mean speed"),("Wider outlet","Flow rate conserved - no CFD")]

def _heat():
    node=_node("tube","straight_pipe",.9,6.,[0,0,1.12],{"kind":"fixed"},rotation=[0,math.pi/2,0],
               effect={"type":"heat_diffusion","alpha_m2_s":.00008,"baseline_c":20.,"amplitude_c":80.,"clock_seconds":600.})
    ids=["tube"]
    shots=[_orbit("establish",[-1.6,-12.4,4.6],[0,0,1.28],44,ids,"Establish initial axial temperature profile","Hot center and cold fixed ends","Uniform tube cross-section",9),
           _dolly("diffusion",[.1,-11.4,4.1],[0,0,1.26],43,ids,"Show continuous analytic cooling","Sine-mode amplitude decays","Fixed boundaries",.93),
           _hold("cooling",[1.6,-12.2,4.5],[0,0,1.25],44,ids,"Show reduced peak temperature","Heat flows to fixed-temperature ends","Tube shape stays fixed")]
    c=_base("heat_diffusion",[node],shots,[]);c["cinematic"]["surface_finish"]="precision"
    return c,[("Axial heat diffusion","False color - blue cold / orange hot"),("Heat equation","Fixed ends - insulated sides"),("Cooling profile","Exact single mode - no FEA")]

def make_template(name,profile="preview",seconds=None,geometry="native",denoise=None,material_rig=None):
    if name not in TEMPLATES or profile not in PROFILES:raise ValueError("Unknown template/profile")
    if geometry not in ("native","sculta") or geometry=="sculta" and name!="gear_train":raise ValueError("Sculta supported only in gear_train")
    cfg,labels={"gear_train":_gear,"screw_travel":_screw,"rotor_stator":_rotor,"venturi_flow":_flow,"heat_diffusion":_heat}[name]()
    w,h,fps,default_duration,samples,thresholds,default_denoise=PROFILES[profile]
    dur=default_duration if seconds is None else seconds
    if type(dur) is not int or not 2<=dur<=120:raise ValueError("Template duration must be 2-120 integer seconds")
    cfg.update(name=f"{name}_{profile}_{dur}s",frames=fps*dur,fps=fps,width=w,height=h,samples=max(samples),
               adaptive_threshold=min(thresholds),denoise=denoise or default_denoise)
    if denoise=="hdr_oidn":cfg["cinematic"]["surface_finish"]="precision"
    if profile=="cpu1080p":
        cfg["cinematic"].update(render_preset="cpu_fast",surface_finish="precision",
                                material_rig="steel",dof_fstop=11.,motion_blur=.12,
                                sharp_shots=[cfg["shots"][1]["id"]])
        # No subframe wrapping or blurred quantitative field data.
        if any("effect" in n for n in cfg["components"]):
            cfg["cinematic"]["motion_blur"]=0.
            cfg["cinematic"]["dof_fstop"]=0.
    if material_rig is not None:cfg["cinematic"]["material_rig"]=material_rig
    for n in cfg["components"]:
        if geometry=="native":n.pop("geometry_backend",None)
    settings={}
    for i,shot in enumerate(cfg["shots"]):
        shot["start"]=i*cfg["frames"]//3+1;shot["end"]=(i+1)*cfg["frames"]//3
        settings[shot["id"]]={"samples":samples[i],"adaptive_threshold":thresholds[i],"title":labels[i][0],"detail":labels[i][1],"motion_expected":True}
    cfg["production"]={"template_id":name,"profile":profile,"shots":settings}
    return validate(cfg)
