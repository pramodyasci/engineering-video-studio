"""Optional project-level native camera shot contract, inspired by shot-director.
Blender owns camera animation; this module validates coverage and motion semantics."""
from __future__ import annotations
import math

def _vec(v):
    return isinstance(v,list) and len(v)==3 and all(type(x) in (int,float) and math.isfinite(x) for x in v)

def _distance(a,b):
    return math.dist(a,b)

def validate_shots(shots, total_frames, component_ids):
    if not isinstance(shots,list) or not 1<=len(shots)<=24:raise ValueError("Expected 1–24 camera shots")
    expected=1;seen=set()
    fields={"id","start","end","purpose","subject_action","reference","move","position","end_position","target","lens_mm","visible"}
    for shot in shots:
        if not isinstance(shot,dict) or set(shot)!=fields:raise ValueError("Invalid shot fields")
        k=shot["id"]
        if not isinstance(k,str) or not k or not k.replace("_","").isalnum() or k in seen:raise ValueError("Bad or duplicate shot id")
        seen.add(k)
        if type(shot["start"]) is not int or type(shot["end"]) is not int or shot["start"]!=expected or not expected<=shot["end"]<=total_frames:raise ValueError("Shots must cover timeline without gaps or overlaps")
        expected=shot["end"]+1
        if any(not isinstance(shot[x],str) or not shot[x].strip() for x in ("purpose","subject_action","reference")):raise ValueError("Shot purpose/action/reference required")
        visible=shot["visible"]
        if not isinstance(visible,list) or not visible or any(not isinstance(v,str) or v not in component_ids for v in visible) or len(set(visible))!=len(visible):raise ValueError("Invalid shot framing targets")
        if not all(_vec(shot[x]) for x in ("position","end_position","target")):raise ValueError("Invalid shot camera vectors")
        p,q,t=(shot[x] for x in ("position","end_position","target"))
        a=[x-y for x,y in zip(p,t)];b=[x-y for x,y in zip(q,t)]
        da=math.hypot(*a);db=math.hypot(*b)
        if min(da,db)<.1 or type(shot["lens_mm"]) not in (int,float) or not 15<=shot["lens_mm"]<=120:raise ValueError("Invalid camera distance/lens")
        move=shot["move"]
        if move=="hold":
            if _distance(p,q)>1e-7:raise ValueError("Hold shot must have fixed camera")
        elif move=="dolly":
            if shot["start"]==shot["end"] or _distance(p,q)<1e-6 or math.dist([x/da for x in a],[x/db for x in b])>1e-6:raise ValueError("Dolly must move along fixed sightline")
        elif move=="orbit":
            ra=math.hypot(*a[:2]);rb=math.hypot(*b[:2])
            if shot["start"]==shot["end"] or min(ra,rb)<.1 or _distance(p,q)<1e-6 or not math.isclose(ra,rb,rel_tol=1e-6) or not math.isclose(a[2],b[2],abs_tol=1e-6):raise ValueError("Orbit must preserve radius/elevation")
            angle=math.atan2(a[0]*b[1]-a[1]*b[0],a[0]*b[0]+a[1]*b[1])
            if abs(angle)>math.pi/2+1e-7:raise ValueError("Orbit limited to 90 degrees per shot")
        else:raise ValueError("Unknown shot move")
    if expected!=total_frames+1:raise ValueError("Shots do not cover final frame")
    return shots

def active_shot(shots, frame):
    return next(x for x in shots if x["start"]<=frame<=x["end"])
