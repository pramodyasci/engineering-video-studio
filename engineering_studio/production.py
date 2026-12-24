"""Optional production-layer contract. Native Cycles, FFmpeg and existing asset QA do the work."""
from __future__ import annotations
import hashlib
import json
import math
import re
from pathlib import Path

# Prior v0.4 CPU excerpt: 3 native 1080p frames at 32 samples, mean 49.30 s.
REFERENCE = {"seconds_per_frame": 49.30, "width": 1920, "height": 1080, "samples": 32,
             "threads": 8, "source": "docs/evidence/v0.4/hd_excerpt.json"}
HEADER_FRACTION = .14
SAFE_LABEL = re.compile(r"^[A-Za-z0-9 .,/()+%=-]+$")
REVIEW_CRITERIA = ["engineering geometry and motion", "readable required subjects and labels",
                   "material realism and highlights", "temporal shimmer and continuity",
                   "cut timing and composition", "physics assumptions and source attribution"]

def validate_production(cfg):
    p = cfg["production"]
    if not isinstance(p, dict) or set(p) != {"template_id","profile","shots"}:
        raise ValueError("Invalid production settings")
    if not isinstance(p["template_id"], str) or not re.fullmatch(r"[a-z0-9_]{1,50}", p["template_id"]):
        raise ValueError("Invalid production template id")
    if p["profile"] not in ("smoke","preview","cpu1080p","1080p","4k","custom"):
        raise ValueError("Invalid production profile")
    if not cfg.get("shots") or cfg["width"] < 384 or cfg["height"] < 216 or cfg["width"]*9 != cfg["height"]*16:
        raise ValueError("Production templates require explicit shots and at least 384x216 16:9")
    settings = p["shots"]
    if not isinstance(settings, dict) or set(settings) != {s["id"] for s in cfg["shots"]}:
        raise ValueError("Production settings must cover exactly the native shots")
    for k, s in settings.items():
        if not isinstance(s, dict) or set(s)!={"samples","adaptive_threshold","title","detail","motion_expected"}:
            raise ValueError("Invalid production shot "+k)
        if type(s["samples"]) is not int or not 1 <= s["samples"] <= 8192:
            raise ValueError("Invalid shot samples")
        t=s["adaptive_threshold"]
        if type(t) not in (int,float) or not math.isfinite(t) or not 0<t<=1:
            raise ValueError("Invalid shot adaptive threshold")
        if type(s["motion_expected"]) is not bool:
            raise ValueError("Expected motion flag must be boolean")
        # A bounded, safe string subset also prevents FFmpeg expression/filter injection.
        for field, limit in (("title",30),("detail",60)):
            value=s[field]
            if not isinstance(value,str) or not 1<=len(value)<=limit or not SAFE_LABEL.fullmatch(value) or not value.strip():
                raise ValueError("Invalid or overlong production label "+field)
    if any("effect" in n for n in cfg.get("components",[])):
        for s in settings.values():
            if len(s["title"])>26 or len(s["detail"])>38:
                raise ValueError("Effects need shorter labels to reserve telemetry columns")
    if cfg["samples"] != max(s["samples"] for s in settings.values()):
        raise ValueError("Base sample count must equal highest per-shot sample ceiling")
    return p

def sample_floor(cfg,samples):
    return min(2 if cfg.get("cinematic",{}).get("render_preset")=="cpu_fast" else 16,samples)

def render_plan(cfg):
    plan=[]
    for shot in cfg["shots"]:
        s=cfg["production"]["shots"][shot["id"]]
        cinema=cfg.get("cinematic",{})
        sharp=shot["id"] in cinema.get("sharp_shots",[])
        plan.append({"id":shot["id"],"start":shot["start"],"end":shot["end"],
                     "samples":s["samples"],"adaptive_threshold":s["adaptive_threshold"],"adaptive_min_samples":sample_floor(cfg,s["samples"]),
                     "motion_blur":0 if sharp else cinema.get("motion_blur",0),
                     "dof_fstop":0 if sharp else cinema.get("dof_fstop",0)})
    return plan

def estimate_budget(cfg):
    shots=[]
    for row in render_plan(cfg):
        n=row["end"]-row["start"]+1
        cost=max(1.5, REFERENCE["seconds_per_frame"]*(cfg["width"]*cfg["height"]/(1920*1080))*row["samples"]/REFERENCE["samples"])
        shots.append({**row,"frames":n,"estimated_seconds":round(n*cost,2)})
    return {"basis":REFERENCE,"shots":shots,"estimated_render_seconds":round(sum(s["estimated_seconds"] for s in shots),2),
            "limitations":"Illustrative scaling of prior 3-frame CPU measurement, not a deadline; scene, CPU, adaptive sampling and I/O change cost. Excludes scene build, denoise and encode."}

def sha_file(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()

def atomic_json(path,value):
    path=Path(path);tmp=path.with_suffix(path.suffix+".tmp")
    tmp.write_text(json.dumps(value,indent=2)+"\n",encoding="utf-8");tmp.replace(path)

def settings_for_frame(plan,frame):
    return next(r for r in plan if r["start"]<=frame<=r["end"])

def frame_receipt_valid(folder,cfg,frame,plan,fp):
    from .qa import png_valid
    image=Path(folder)/f"frame_{frame:06d}.png"
    try:
        receipt=json.loads(image.with_suffix(".json").read_text())
        row=settings_for_frame(plan,frame)
        valid=(receipt["fingerprint"]==fp and receipt["frame"]==frame and receipt["shot"]==row["id"]
                and receipt["samples"]==row["samples"] and receipt["adaptive_threshold"]==row["adaptive_threshold"]
                and math.isclose(receipt["actual_adaptive_threshold"],row["adaptive_threshold"],rel_tol=1e-6)
                and type(receipt["seconds"]) in (int,float) and math.isfinite(receipt["seconds"]) and receipt["seconds"]>=0
                and png_valid(image,cfg["width"],cfg["height"]) and receipt["sha256"]==sha_file(image))
        if cfg.get("cinematic",{}).get("render_preset")=="cpu_fast":
            valid=valid and receipt.get("actual_adaptive_min_samples")==row["adaptive_min_samples"]
            valid=valid and math.isclose(receipt.get("motion_blur",-1),row["motion_blur"],abs_tol=1e-6) and math.isclose(receipt.get("dof_fstop",-1),row["dof_fstop"],abs_tol=1e-6)
        if cfg.get("denoise")=="hdr_oidn":
            selected=Path(folder).parent/"denoised_frames"/image.name
            guide=receipt["hdr_guide"]
            valid=valid and guide["filter"].startswith("OIDN RT HDR") and png_valid(selected,cfg["width"],cfg["height"]) and guide["selected_sha256"]==sha_file(selected)
            valid=valid and all(type(guide[k]) in (int,float) and math.isfinite(guide[k]) for k in ("seconds","color_max","albedo_out_of_range_fraction","linear_output_max"))
        return valid
    except (OSError,ValueError,KeyError,TypeError):return False

def production_missing(folder,cfg,plan,fp):
    return [i for i in range(1,cfg["frames"]+1) if not frame_receipt_valid(folder,cfg,i,plan,fp)]

def measured_shot_times(folder,plan):
    output=[]
    for row in plan:
        receipts=[json.loads((Path(folder)/f"frame_{f:06d}.json").read_text()) for f in range(row["start"],row["end"]+1)]
        times=[r["seconds"] for r in receipts]
        stats={**row,"native_frames":len(times),"render_seconds":round(sum(times),3),"mean_seconds":round(sum(times)/len(times),3)}
        if "hdr_guide" in receipts[0]:
            guides=[r["hdr_guide"] for r in receipts]
            stats.update(hdr_post_seconds=round(sum(g["seconds"] for g in guides),3),
                         hdr_max_linear_input=max(g["color_max"] for g in guides),
                         hdr_max_albedo_clipped_fraction=max(g["albedo_out_of_range_fraction"] for g in guides))
        output.append(stats)
    return output

def overlay_filter(cfg):
    """Native FFmpeg drawbox/drawtext. Fixed safe header; only allowed label characters."""
    w,h=cfg["width"],cfg["height"]
    # The title and explanatory detail use consistent scale, not a watermark.
    filter_parts=[f"drawbox=x=0:y=0:w=iw:h={math.ceil(h*HEADER_FRACTION)}:color=0x111a24@0.94:t=fill"]
    effect=next((n for n in cfg.get("components",[]) if "effect" in n),None)
    if effect:
        from .engineering_effects import flow_analytics,flow_model,heat_factor
        e=effect["effect"]
        flow=flow_analytics(flow_model(effect)) if e["type"]=="duct_flow" else None
    for shot in cfg["shots"]:
        s=cfg["production"]["shots"][shot["id"]]
        enable=f"between(n,{shot['start']-1},{shot['end']-1})"
        detail=s["detail"]
        if effect and e["type"]=="heat_diffusion" and shot["id"]=="establish":
            detail=f"Blue {e['baseline_c']:g} C / orange {e['baseline_c']+e['amplitude_c']:g} C"
        for text,y,sz,color,font in [(s["title"],.012,.052,"white","DejaVu Sans"),(detail,.075,.038,"0xc9d9e7","DejaVu Sans Mono")]:
            filter_parts.append(f"drawtext=font='{font}':text='{text}':expansion=none:fontcolor={color}:fontsize={max(9,round(h*sz))}:x={round(.035*w)}:y={round(h*y)}:enable='{enable}'")
        if effect:
            if flow:
                telemetry=(f"Q {flow['flow_lps']:.2f} L/s",f"{flow['inlet_m_s']:.2f}-{flow['throat_m_s']:.2f} m/s ({flow['speed_ratio']:.1f}x)")
            else:
                start=(shot['start']-1)/(cfg['frames']-1)*e['clock_seconds'];end=(shot['end']-1)/(cfg['frames']-1)*e['clock_seconds']
                peak=lambda t:e['baseline_c']+e['amplitude_c']*heat_factor(effect,t)
                telemetry=(f"Peak {peak(start):.0f}-{peak(end):.0f} C",f"Model time {start:.0f}-{end:.0f} s")
            for text,y,sz,color,font in [(telemetry[0],.012,.045,"0xf6be63","DejaVu Sans Mono"),(telemetry[1],.075,.032,"0xc9d9e7","DejaVu Sans Mono")]:
                if not SAFE_LABEL.fullmatch(text):raise ValueError("Unsafe generated metrics")
                filter_parts.append(f"drawtext=font='{font}':text='{text}':expansion=none:fontcolor={color}:fontsize={max(8,round(h*sz))}:x=w-text_w-{round(.035*w)}:y={round(h*y)}:enable='{enable}'")
    return ",".join(filter_parts)

def ldr_receipt_valid(raw,selected,cfg,fp):
    """Reuse only a decoded-size/CRC/hash-valid selected frame for the same raw input and job."""
    from .qa import png_valid
    raw,selected=Path(raw),Path(selected)
    try:
        r=json.loads(selected.with_suffix(".json").read_text())
        return (r["fingerprint"]==fp and r["raw_sha256"]==sha_file(raw)
                and r["filter"]=="OIDN RT LDR sRGB"
                and png_valid(selected,cfg["width"],cfg["height"])
                and r["selected_sha256"]==sha_file(selected)
                and type(r["seconds"]) in (int,float) and math.isfinite(r["seconds"]) and r["seconds"]>=0)
    except (OSError,ValueError,KeyError,TypeError):return False
