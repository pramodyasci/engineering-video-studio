"""Native FFmpeg signalstats and blackframe analysis, with shot-aware review flags."""
from __future__ import annotations
import math
import re
import subprocess
from .production import REVIEW_CRITERIA

FILTER = "scale=160:90:flags=area,format=yuv420p,blackframe=amount=98:threshold=32,signalstats,metadata=mode=print:file=-"

def parse_metadata(text, count):
    frames=[]
    for line in text.splitlines():
        m=re.match(r"frame:(\d+)\s",line)
        if m:
            if int(m.group(1))!=len(frames):raise ValueError("Noncontiguous FFmpeg signal metrics")
            frames.append({})
        elif line.startswith("lavfi.") and "=" in line and frames:
            k,v=line.split("=",1)
            if k in {"lavfi.blackframe.pblack","lavfi.signalstats.YAVG","lavfi.signalstats.YDIF"}:
                frames[-1][k.rsplit(".",1)[1]]=float(v)
    if len(frames)!=count or any(not {"YAVG","YDIF"}<=f.keys() or not all(math.isfinite(v) and 0<=v<=255 for v in f.values()) for f in frames):
        raise ValueError("Incomplete/nonfinite FFmpeg metrics")
    return frames

def evaluate_metrics(cfg,frames):
    black=[i+1 for i,f in enumerate(frames) if f.get("pblack",0)>=98]
    reviews=[];summaries=[]
    min_run=max(2,math.ceil(.45*cfg["fps"]))
    for shot in cfg["shots"]:
        a,b=shot["start"],shot["end"];s=cfg["production"]["shots"][shot["id"]]
        # Ignore shot cuts: YDIF at the first frame refers to previous shot.
        seg=frames[a-1:b];diffs=[f["YDIF"] for f in seg[1:]]
        low_run=0;start=None;runs=[]
        for i in range(a+1,b+1):
            if frames[i-1]["YDIF"]<.18:
                if low_run==0:start=i-1
                low_run+=1
            else:
                if low_run>=min_run:runs.append([start,i-1])
                low_run=0
        if low_run>=min_run:runs.append([start,b])
        if s["motion_expected"]:
            for first,last in runs:reviews.append({"shot":shot["id"],"kind":"near_static","frames":[first,last]})
        for i in range(a+1,b+1):
            delta=abs(frames[i-1]["YAVG"]-frames[i-2]["YAVG"])
            if delta>=22:reviews.append({"shot":shot["id"],"kind":"large_mean_luma_change","frame":i,"delta":round(delta,3)})
        summaries.append({"shot":shot["id"],"frames":[a,b],"mean_luma":round(sum(f["YAVG"] for f in seg)/len(seg),3),
                          "mean_adjacent_luma_difference":round(sum(diffs)/max(1,len(diffs)),3),"near_static_runs":runs})
    return {"status":"fail" if black else "review_required","black_frames":black,"review_flags":reviews,"shots":summaries,
            "limits":"Downscaled luma heuristics: >=98% dark pixels is a hard failure; near-static frames and large mean luma changes are review flags, not proof of freeze/flicker. Motion/noise/cuts affect these metrics.",
            "manual_review":{k:"pending" for k in REVIEW_CRITERIA}}

def inspect_sequence(folder,cfg,ffmpeg="ffmpeg"):
    from pathlib import Path
    r=subprocess.run([ffmpeg,"-v","error","-xerror","-filter_threads","1","-framerate",str(cfg["fps"]),"-start_number","1",
                     "-i",str(Path(folder)/"frame_%06d.png"),"-frames:v",str(cfg["frames"]),"-vf",FILTER,
                     "-f","null","-"],check=True,capture_output=True,text=True)
    frames=parse_metadata(r.stdout,cfg["frames"])
    return evaluate_metrics(cfg,frames)
