"""Strict versioned JSON job contract; unknown keys rejected to catch typos."""
import json,math
from pathlib import Path
FIELDS={'schema_version','name','scene','frames','fps','width','height','samples','adaptive_threshold','lighting','rotation_turns','explode','show_tracers','camera_orbit','denoise'}
def validate(c):
    if isinstance(c,dict) and c.get("schema_version")==2:
        from .assembly import validate_assembly
        return validate_assembly(c)
    if not isinstance(c,dict) or set(c)!=FIELDS:raise ValueError('Job must contain exactly documented schema fields')
    if c['schema_version']!=1 or c['scene']!='impeller':raise ValueError('Unsupported scene/schema')
    if not isinstance(c['name'],str) or not c['name'] or not c['name'].replace('_','').replace('-','').isalnum():raise ValueError('Invalid name')
    for k,lo,hi in [('frames',2,100000),('fps',1,120),('width',16,7680),('height',16,4320),('samples',1,8192)]:
        if type(c[k]) is not int or not lo<=c[k]<=hi:raise ValueError('Invalid '+k)
    if c['width']%2 or c['height']%2:raise ValueError('Even dimensions required for yuv420p')
    for k in ['adaptive_threshold','rotation_turns']:
        if isinstance(c[k],bool) or not isinstance(c[k],(int,float)) or not math.isfinite(c[k]):raise ValueError('Invalid '+k)
    if not 0<c['adaptive_threshold']<=1 or abs(c['rotation_turns'])>100:raise ValueError('Invalid motion/sampling')
    if c['lighting'] not in ('studio','dramatic','technical'):raise ValueError('Invalid studio')
    if c['denoise'] not in ('off','external_optional','native','nlmeans','oidn'):raise ValueError('Invalid denoise')
    if any(type(c[k]) is not bool for k in ['explode','show_tracers']):raise ValueError('Expected boolean')
    a=c['camera_orbit']
    if not isinstance(a,list) or len(a)!=2 or not all(type(x) in (int,float) and math.isfinite(x) and -85<=x<=-25 for x in a):raise ValueError('Invalid camera azimuth')
    return c
def load(path):return validate(json.loads(Path(path).read_text(encoding='utf-8')))
