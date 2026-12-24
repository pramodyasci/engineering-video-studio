"""Optional CadQuery STEP reader; retain exact OCCT BRep, export bounded visual mesh only."""
from pathlib import Path
import math
from .production import sha_file,atomic_json
from .asset_mesh import Part,validate_part,orient,bounds

def load_solid(path):
    try:import cadquery as cq
    except ImportError as e:raise RuntimeError("Optional CAD dependency: install cadquery==2.7.0") from e
    p=Path(path)
    if p.suffix.lower() not in ('.step','.stp') or not p.is_file():raise ValueError("Expected existing STEP solid")
    wp=cq.importers.importStep(str(p))
    values=wp.vals()
    solids=[s for v in values for s in v.Solids()]
    if len(values)!=1 or len(solids)!=1 or len(values[0].Faces())!=len(solids[0].Faces()):raise ValueError("Initial STEP adapter supports exactly one solid; assembly import is separate")
    shape=solids[0]
    if not shape.isValid() or shape.Volume()<=0:raise ValueError("Invalid STEP BRep")
    b=shape.BoundingBox()
    report={'source_sha256':sha_file(p),'cadquery_version':cq.__version__,'units':'mm (CadQuery/OCCT STEP importer)','solid_count':1,
            'brep_valid':True,'brep_volume_mm3':shape.Volume(),
            'brep_bounds_mm':[[b.xmin,b.ymin,b.zmin],[b.xmax,b.ymax,b.zmax]],
            'scope':'Exact source solid imported as OCCT BRep; render mesh is tessellated, not production tolerance certification.'}
    return shape,report

def inspect_step(path):return load_solid(path)[1]

def export_step_mesh(path,destination,mm_per_scene_unit,tolerance_mm=.03):
    if not all(type(x) in (int,float) and math.isfinite(x) and x>0 for x in (mm_per_scene_unit,tolerance_mm)):raise ValueError("Explicit positive units and tessellation tolerance required")
    dest=Path(destination)
    if dest.suffix.lower()!='.obj' or dest.exists() or dest.with_suffix('.json').exists():raise ValueError("Expected fresh .obj destination")
    s,report=load_solid(path);points,triangles=s.tessellate(tolerance_mm,.1)
    # OCCT faces can share geometrically coincident vertices with separate indices.
    # Weld only near machine precision (not the tessellation tolerance).
    eps=1e-7
    verts=[];indices={};remap=[]
    for p in points:
        xyz=p.toTuple();key=tuple(round(x/eps) for x in xyz)
        if key not in indices:
            indices[key]=len(verts);verts.append(tuple(x/mm_per_scene_unit for x in xyz))
        remap.append(indices[key])
    faces=[tuple(remap[i] for i in tri) for tri in triangles]
    part=orient(Part('STEP solid',verts,faces,'steel',0,False))
    mesh=validate_part(part)
    vol_mm3=mesh['volume']*mm_per_scene_unit**3
    volume_error=abs(vol_mm3-report['brep_volume_mm3'])/report['brep_volume_mm3']
    bb=bounds([part]);bb_mm=[[x*mm_per_scene_unit for x in a] for a in bb]
    bound_error=max(abs(a-b) for lo,hi in zip(bb_mm,report['brep_bounds_mm']) for a,b in zip(lo,hi))
    if volume_error>.01 or bound_error>2*tolerance_mm:raise ValueError("Tessellation dimensional/volume guard failed; tighten tolerance")
    report.update(mesh=mesh,mesh_volume_mm3=vol_mm3,volume_relative_error=volume_error,
                  mesh_bounds_mm=bb_mm,max_sampled_bound_error_mm=bound_error,
                  tessellation_tolerance_mm=tolerance_mm,mm_per_scene_unit=mm_per_scene_unit,
                  mesh_scope='Closed oriented triangle mesh; bounding box and volume checks are not a global Hausdorff or fit proof')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('x',encoding='utf-8') as f:
        f.write('# EVS STEP visualization; source BRep retained separately\no STEP_solid\n')
        for v in verts:f.write('v %.12g %.12g %.12g\n'%v)
        for face in faces:f.write('f '+' '.join(str(i+1) for i in face)+'\n')
    atomic_json(dest.with_suffix('.json'),report)
    return report
