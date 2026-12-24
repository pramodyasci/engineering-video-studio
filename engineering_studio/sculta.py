"""Optional, pinned Sculta WASM geometry producer. No automatic downloads."""
from __future__ import annotations

import hashlib
import json
import math
import shutil
import struct
import subprocess
import time
from pathlib import Path

from .asset_catalog import CATALOG

VERSION = "0.4.8"
REVISION = "f583f63fc70c6fd9e571703e776b871326f46931"
RUNTIME_BLOBS = {
    "LICENSE": "f288702d2fa16d3cdf0035b15a9fcbc552cd88e7",
    "package.json": "2c9fd702ef636ec03d1bfa90b9166befaaee5fff",
    "bin/sculta.mjs": "7b0c3a65dc46c7fd5d995b152758590f78022430",
    "bin/blend-bridge.mjs": "4afe9c643652916cfd78e2d3a4bac56f414be6a4",
    "lib/index.mjs": "c9e5a9e9093e9fcf5f8fe265bab951f6f888ad36",
    "lib/edge.mjs": "ee75767c161e92dad4d1e4801e6f01b45a49766b",
    "wasm/sculta.wasm": "6eda68d582de91e3c46c41185c4ec7958a245bd8",
}

def git_blob_sha(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

def verify_runtime(root):
    root = Path(root).resolve(strict=True)
    for name, expected in RUNTIME_BLOBS.items():
        file = root / name
        if not file.is_file() or not file.resolve().is_relative_to(root):
            raise ValueError(f"Missing or external runtime file: {name}")
        if git_blob_sha(file.read_bytes()) != expected:
            raise ValueError(f"Sculta runtime hash does not match pinned release: {name}")
    node = shutil.which("node")
    if not node:
        raise RuntimeError("Node.js 18+ is required for Sculta WASM")
    cli = str(root / "bin/sculta.mjs")
    result = subprocess.run([node, cli, "--version"], check=True, capture_output=True, text=True, timeout=15)
    if result.stdout.strip() != f"sculta {VERSION}":
        raise ValueError("Unexpected Sculta runtime version")
    return [node, cli]

def pipe_spec(parameters):
    """Mirror native straight_pipe's 64-sided annulus. Scene unit = metre for GLB exchange."""
    if parameters.get("throat_ratio",1)!=1:raise ValueError("Sculta adapter supports constant bore only")
    a = CATALOG["straight_pipe"]
    d, l = (parameters.get(k, getattr(a,k)) for k in ("diameter","length"))
    if any(type(x) not in (float,int) or not math.isfinite(x) or not .05 <= x <= 1000 for x in (d,l)):
        raise ValueError("Invalid sleeve dimensions")
    r = d * 500
    h = l * 1000
    ri = r * .76
    fmt = lambda x: format(x, ".15g")
    code = (f'units("mm")\nsleeve = cyl({fmt(r)}, {fmt(h)}, segs=64) | cut(cyl({fmt(ri)}, {fmt(2*h)}, segs=64))\n'
            '  | mat("steel", color=(0.47, 0.53, 0.59), metallic=0.9, roughness=0.28)\nsection(sleeve, 0.0)\n')
    # Cross-section of a regular n-gon, not an analytic circle.
    area_factor = 32 * math.sin(math.tau / 64)
    return code, "sleeve", [d*1000,d*1000,l*1000], 1, area_factor*(r*r-ri*ri)*h

def flange_spec():
    code = '''units("mm")
flange = box(100, 60, 10)
  | mat("steel", color=(0.47, 0.53, 0.59), metallic=0.9, roughness=0.28)
  | cut(cyl(12, 20, segs=64))
  | cut(cyl(4, 20, segs=64), at=[(-38,-18,0),(-38,18,0),(38,-18,0),(38,18,0)])
section(flange, 0.0)
'''
    return code,"flange",[100,60,10],5,(100*60-32*math.sin(math.tau/64)*(12**2+4*4**2))*10

def validate_observation(obs, part, dimensions, genus, expected_volume):
    if not obs.get("ok") or obs.get("boolean_approximate") is not False or obs.get("warnings"):
        raise ValueError("Sculta did not produce a clean strict result")
    if set(obs.get("parts",{})) != {part}:
        raise ValueError("Unexpected Sculta parts")
    mesh=obs["parts"][part]
    if not mesh.get("watertight") or not mesh.get("consistent_winding") or mesh.get("components")!=1 or mesh.get("genus")!=genus:
        raise ValueError("Sculta topology mismatch")
    if any(mesh.get(k)!=0 for k in ("non_manifold_edges","non_manifold_verts","boundary_edges","degenerate_faces","nan_verts")):
        raise ValueError("Sculta mesh has invalid features")
    if any(not math.isclose(a,b,rel_tol=1e-6,abs_tol=1e-6) for a,b in zip(mesh["size"],dimensions)) or len(mesh["size"])!=3:
        raise ValueError("Sculta dimensions mismatch")
    if not math.isclose(mesh["volume"],expected_volume,rel_tol=1e-6):
        raise ValueError("Sculta volume mismatch")
    if not all(math.isclose(a+b,0,abs_tol=max(dimensions)*1e-6) for a,b in zip(mesh["bbox_min"],mesh["bbox_max"])):
        raise ValueError("Sculta pivot not centered")
    if len(obs.get("sections",[]))!=1 or obs["sections"][0].get("loops")!=genus+1:
        raise ValueError("Sculta section hole count mismatch")
    return mesh

def glb_valid(path):
    data=Path(path).read_bytes()
    if len(data)<20 or struct.unpack_from("<4sII",data)!=(b"glTF",2,len(data)):
        raise ValueError("Invalid GLB header")
    return hashlib.sha256(data).hexdigest()

def export_geometry(command, spec, directory, preview=False):
    """Run controlled, generated inputs only, never arbitrary scripts or shell commands."""
    code, part, dims, genus, volume=spec
    out=Path(directory).resolve();out.mkdir(parents=True,exist_ok=True)
    script=out/(part+".sculta");glb=out/(part+".glb")
    script.write_text(code,encoding="utf-8")
    args=[*command,"eval","--strict","--json","--pivot","origin","--out",glb.name]
    if preview:args+=["--render",part+".png"]
    args.append(script.name)
    t=time.monotonic()
    r=subprocess.run(args,cwd=out,capture_output=True,text=True,check=True,timeout=60)
    obs=json.loads(r.stdout)
    mesh=validate_observation(obs,part,dims,genus,volume)
    report={"backend":"Sculta WASM","version":VERSION,"revision":REVISION,"part":part,
            "dimensions_mm":dims,"genus":genus,"volume_mm3":mesh["volume"],"expected_polygonal_volume_mm3":volume,
            "strict":True,"glb_sha256":glb_valid(glb),"glb_bytes":glb.stat().st_size,
            "wall_seconds":round(time.monotonic()-t,6),"observation":obs}
    (out/(part+".json")).write_text(json.dumps(report,indent=2),encoding="utf-8")
    return glb,report
