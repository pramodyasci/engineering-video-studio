"""Catalog browsing and dependency-free mesh export."""
from pathlib import Path
import json
from .asset_catalog import CATALOG,build
from .asset_mesh import validate_part,bounds
def inspect_asset(asset_id,params):
    a=CATALOG[asset_id];parts=build(asset_id,**params);reports=[validate_part(p) for p in parts]
    return {**a.metadata(),'effective_parameters':{**{k:getattr(a,k) for k in a.metadata()['parameters']},**params},'parts':len(parts),'vertices':sum(r['vertices'] for r in reports),'faces':sum(r['faces'] for r in reports),'bounds':bounds(parts),'status':'passed'}
def export_obj(asset_id,params,destination):
    parts=build(asset_id,**params);report=inspect_asset(asset_id,params)
    path=Path(destination)
    if path.suffix.lower()!='.obj':raise ValueError('Expected .obj output')
    path.parent.mkdir(parents=True,exist_ok=True);mtl=path.with_suffix('.mtl')
    colors={'steel':(.47,.53,.59),'aluminium':(.61,.66,.7),'bronze':(.63,.31,.095),'rubber':(.025,.03,.037),'blue':(.025,.13,.24)}
    mtl.write_text(''.join('newmtl '+k+'\nKd '+' '.join(str(c) for c in rgb)+'\nKs .35 .35 .35\nNs 120\n\n' for k,rgb in colors.items()))
    lines=['# EVS original visual asset; not manufacturing CAD','mtllib '+mtl.name];offset=1
    for i,p in enumerate(parts):
        lines+=['o '+str(i)+'_'+p.name.replace(' ','_'),'usemtl '+p.material]
        lines += [('v %.9g %.9g %.9g'%v) for v in p.vertices]
        lines += ['f '+' '.join(str(x+offset) for x in f) for f in p.faces];offset+=len(p.vertices)
    path.write_text('\n'.join(lines)+'\n');path.with_suffix('.json').write_text(json.dumps(report,indent=2))
    return report
