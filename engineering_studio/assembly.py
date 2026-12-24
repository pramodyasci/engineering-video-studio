"""Declarative assembly contract: validate dependencies and nominal gear placement.
Native Blender parents, F-curves, property drivers and Boolean modifiers perform the scene work.
"""
import json,math
from pathlib import Path
from .asset_catalog import CATALOG,build
from .asset_mesh import validate_part
from .kinematics import smoothstep,gear_angle,screw_travel

def number(v):
    return type(v) in (int,float) and math.isfinite(v)
def xyz(v):
    return type(v) is list and len(v)==3 and all(number(x) for x in v)
def keys(d,required,optional=()):
    if not isinstance(d,dict) or not set(required)<=set(d)<=set(required)|set(optional):raise ValueError('Invalid fields: '+str(d))
def id_ok(x):return isinstance(x,str) and bool(x) and x.replace('_','').replace('-','').isalnum()
def _param(node,key):
    return node['parameters'].get(key,getattr(CATALOG[node['asset']],key))
def gear_reference(source,target):
    """Nominal pitch radius and starting meshing phase for external involute spur gears."""
    a,b=source,target
    if any(CATALOG[n['asset']].kind!='spur' for n in (a,b)):raise ValueError('Gear relation currently supports external spur gears only')
    if a.get('parent')!=b.get('parent'):raise ValueError('Meshing gears must share a parent frame')
    if any(any(abs(v)>1e-9 for v in n.get('rotation',[0,0,0])) for n in (a,b)):raise ValueError('Meshing gear local rest rotations must be zero; orient shared parent instead')
    na,nb=_param(a,'count'),_param(b,'count');ma=_param(a,'diameter')/(na+2);mb=_param(b,'diameter')/(nb+2)
    if not math.isclose(ma,mb,rel_tol=1e-5,abs_tol=1e-8):raise ValueError('Gear pitch modules differ')
    dx=b['location'][0]-a['location'][0];dy=b['location'][1]-a['location'][1];dz=b['location'][2]-a['location'][2]
    expected=ma*(na+nb)/2
    if abs(dz)>1e-6 or not math.isclose(math.hypot(dx,dy),expected,rel_tol=1e-5,abs_tol=1e-7):raise ValueError('Invalid nominal gear center spacing or axial alignment')
    beta=math.atan2(dy,dx)
    phase=(beta+math.pi+beta*na/nb-math.pi/nb)%(math.tau/nb)
    # Pitch-circle and phase arithmetic only; actual tooth interference not certified.
    return {'driver_teeth':na,'follower_teeth':nb,'module':ma,'center_distance':expected,'initial_phase':phase,'ratio':-na/nb}
def order_nodes(nodes):
    by={n['id']:n for n in nodes};ordered=[];visiting=set();visited=set()
    def visit(k):
        if k in visiting:raise ValueError('Assembly dependency cycle at '+k)
        if k in visited:return
        if k not in by:raise ValueError('Unknown dependency '+str(k))
        visiting.add(k);n=by[k];m=n['motion']
        for dep in (n.get('parent'),m.get('source')):
            if dep is not None:visit(dep)
        visiting.remove(k);visited.add(k);ordered.append(n)
    for n in nodes:visit(n['id'])
    return ordered
def validate_assembly(c,check_mesh=True):
    keys(c,{'schema_version','name','scene','frames','fps','width','height','samples','adaptive_threshold','lighting','denoise','motion_end','components','camera','allow_overlap'},{'cinematic','shots','production'})
    if c['schema_version']!=2 or c['scene']!='assembly':raise ValueError('Expected assembly schema 2')
    # Reuse existing render-setting validation contract.
    from .config import validate
    v={k:c[k] for k in ('name','frames','fps','width','height','samples','adaptive_threshold','lighting','denoise')}
    if v['denoise']=='hdr_oidn':
        if not c.get('production'):raise ValueError('HDR OIDN requires production frame receipts')
        v['denoise']='oidn'
    validate(dict(v,schema_version=1,scene='impeller',rotation_turns=0,explode=False,show_tracers=False,camera_orbit=[-65,-45]))
    if not number(c['motion_end']) or not 0<c['motion_end']<=1:raise ValueError('Invalid motion_end')
    camera=c['camera'];keys(camera,{'position','target','ortho_scale'})
    if not xyz(camera['position']) or not xyz(camera['target']) or math.dist(camera['position'],camera['target'])<.1 or not number(camera['ortho_scale']) or camera['ortho_scale']<=0:raise ValueError('Invalid camera')
    if 'cinematic' in c:
        q=c['cinematic'];keys(q,{'arc_degrees','machined_finish','seed','animated_seed','indirect_clamp','motion_blur'},{'surface_finish','render_preset','material_rig','dof_fstop','sharp_shots'})
        if 'render_preset' in q and q['render_preset']!='cpu_fast':raise ValueError('Unsupported optimized render preset')
        if 'material_rig' in q and q['material_rig'] not in ('steel','aluminium','bronze','rubber','mixed'):raise ValueError('Invalid material light rig')
        if 'dof_fstop' in q and (not number(q['dof_fstop']) or not (q['dof_fstop']==0 or 4<=q['dof_fstop']<=32)):raise ValueError('Invalid DOF f-stop')
        if 'sharp_shots' in q and (not isinstance(q['sharp_shots'],list) or not all(id_ok(i) for i in q['sharp_shots']) or len(set(q['sharp_shots']))!=len(q['sharp_shots'])):raise ValueError('Invalid sharp shot ids')
        if 'surface_finish' in q and (q['surface_finish']!='precision' or not q['machined_finish']):raise ValueError('Invalid precision finish')
        if not number(q['arc_degrees']) or abs(q['arc_degrees'])>90:raise ValueError('Invalid camera arc')
        if any(type(q[k]) is not bool for k in ('machined_finish','animated_seed')):raise ValueError('Expected cinematic boolean')
        if type(q['seed']) is not int or not 0<=q['seed']<=2147483647:raise ValueError('Invalid render seed')
        if not number(q['indirect_clamp']) or not 0<=q['indirect_clamp']<=100:raise ValueError('Invalid indirect clamp')
        if not number(q['motion_blur']) or not 0<=q['motion_blur']<=1:raise ValueError('Invalid motion blur shutter')
    nodes=c['components']
    if not isinstance(nodes,list) or not 1<=len(nodes)<=100:raise ValueError('Expected 1–100 components')
    ids=set()
    for n in nodes:
        keys(n,{'id','asset','parameters','location','motion'},{'rotation','parent','separation','section','geometry_backend','effect'})
        if not id_ok(n['id']) or n['id'] in ids or n['asset'] not in CATALOG:raise ValueError('Bad or duplicate component identity')
        ids.add(n['id'])
        if not xyz(n['location']) or not xyz(n.get('rotation',[0,0,0])) or not isinstance(n['parameters'],dict):raise ValueError('Bad placement or parameters')
        if n.get('parent') is not None and not id_ok(n['parent']):raise ValueError('Invalid parent')
        if 'geometry_backend' in n and (n['geometry_backend']!='sculta' or n['asset']!='straight_pipe' or n['parameters'].get('throat_ratio',1)!=1):
            raise ValueError('Sculta backend currently supports only straight_pipe')
        if check_mesh:
            for p in build(n['asset'],**n['parameters']):validate_part(p)
        m=n['motion'];kind=m.get('kind') if isinstance(m,dict) else None
        required={'fixed':{'kind'},'revolute':{'kind','turns'},'prismatic':{'kind','travel'},'screw':{'kind','turns','lead'},'gear':{'kind','source'},'follow':{'kind','source'}}.get(kind)
        if required is None:raise ValueError('Unknown motion')
        keys(m,required)
        if kind in ('revolute','screw') and (not number(m['turns']) or abs(m['turns'])>100):raise ValueError('Invalid turns')
        if kind=='screw' and (not number(m['lead']) or m['lead']==0):raise ValueError('Invalid lead')
        if kind=='prismatic' and not xyz(m['travel']):raise ValueError('Invalid travel')
        if kind in ('gear','follow') and not id_ok(m['source']):raise ValueError('Invalid source')
        if 'separation' in n:
            e=n['separation'];keys(e,{'offset','start','end'},{'return_start','return_end'})
            if not xyz(e['offset']) or not all(number(e[k]) for k in ('start','end')) or not c['motion_end']<=e['start']<e['end']<=1:raise ValueError('Separation must occur after motion')
            if ('return_start' in e)!=('return_end' in e):raise ValueError('Require both return fields')
            if 'return_start' in e and (not all(number(e[k]) for k in ('return_start','return_end')) or not e['end']<=e['return_start']<e['return_end']<=1):raise ValueError('Invalid return')
        if 'section' in n:
            e=n['section'];keys(e,{'axis','offset','keep'})
            if e['axis'] not in ('X','Y','Z') or e['keep'] not in ('positive','negative') or not number(e['offset']):raise ValueError('Invalid local section')
        if 'effect' in n:
            from .engineering_effects import validate_effect
            validate_effect(n,c)
    if any('effect' in n for n in nodes) and c.get('cinematic',{}).get('motion_blur',0)>0:
        raise ValueError('Quantitative effects require zero shutter blur')
    if sum('effect' in n for n in nodes)>1:raise ValueError('One engineering effect per production job')
    if 'shots' in c:
        from .shots import validate_shots
        if 'cinematic' not in c or c['cinematic']['arc_degrees']!=0:raise ValueError('Shots require cinematic with zero legacy arc')
        validate_shots(c['shots'],c['frames'],ids)
    if not set(c.get('cinematic',{}).get('sharp_shots',[]))<=set(s['id'] for s in c.get('shots',[])):raise ValueError('Unknown sharp shot')
    if 'production' in c:
        from .production import validate_production
        validate_production(c)
    order_nodes(nodes);by={n['id']:n for n in nodes}
    for n in nodes:
        m=n['motion']
        if m['kind'] in ('gear','follow'):
            if by[m['source']]['motion']['kind'] not in ('revolute','screw','gear','follow'):raise ValueError('Motion source must rotate')
            if m['kind']=='gear':gear_reference(by[m['source']],n)
    if not isinstance(c['allow_overlap'],list):raise ValueError('Expected allow_overlap list')
    seen=set()
    for p in c['allow_overlap']:
        if not isinstance(p,list) or len(p)!=2 or p[0]==p[1] or not all(id_ok(x) and x in ids for x in p):raise ValueError('Invalid overlap pair')
        pair=tuple(sorted(p))
        if pair in seen:raise ValueError('Duplicate overlap pair')
        seen.add(pair)
    return c
def load_assembly(path):return validate_assembly(json.loads(Path(path).read_text(encoding='utf-8')))
def separation_at(n,u):
    e=n.get('separation')
    if not e:return (0.,0.,0.)
    t=smoothstep((u-e['start'])/(e['end']-e['start']))
    if 'return_start' in e:t*=1-smoothstep((u-e['return_start'])/(e['return_end']-e['return_start']))
    return tuple(t*x for x in e['offset'])
def expected_motion(n,u,motion_end,known,by):
    """Reference values for checking native Blender evaluated channels, not a transform solver."""
    m=n['motion'];kind=m['kind'];t=smoothstep(u/motion_end);theta=0.;travel=(0.,0.,0.)
    if kind in ('revolute','screw'):theta=math.tau*m['turns']*t
    if kind=='screw':travel=(0.,0.,screw_travel(theta,abs(m['lead']),1 if m['lead']>0 else -1))
    if kind=='prismatic':travel=tuple(t*x for x in m['travel'])
    if kind=='follow':theta=known[m['source']][0]
    if kind=='gear':
        g=gear_reference(by[m['source']],n);theta=gear_angle(known[m['source']][0],g['driver_teeth'],g['follower_teeth'],g['initial_phase'])
    return theta,travel
