"""Reuse EVS asset bridge, Blender's native F-curves/drivers and Exact Boolean.
Called by existing run pipeline for schema 2 projects.
"""
import bpy,bmesh,sys,pathlib,math,json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from engineering_studio.assembly import load_assembly,order_nodes,gear_reference,separation_at,expected_motion
from engineering_studio.shots import active_shot
from engineering_studio.sculta import glb_valid
from engineering_studio.kinematics import smoothstep, screw_travel
from blender_modules.asset_bridge import collection_asset,instance,sculta_pipe_collection
from blender_modules.cinematic import aim,world_hdri,studio_lights,cycles_preset,assembly_cinematic,native_shot_cameras,material_lights
from blender_modules.geometry import box
from blender_modules.materials import mat,machined_finish
from blender_modules.engineering_effects import build_effects,validate_effect_frame,effect_report
args=sys.argv[sys.argv.index('--')+1:];cfg=load_assembly(args[0]);out=pathlib.Path(args[1]).resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
def native_section(collection,section):
    """Cut fixed local source mesh using Blender Exact Boolean; retain manifold meshes."""
    s.collection.children.link(collection)
    meshes=[o for o in collection.objects if o.type=='MESH'];axis='XYZ'.index(section['axis']);off=section['offset']
    lo=min(v.co[axis] for o in meshes for v in o.data.vertices);hi=max(v.co[axis] for o in meshes for v in o.data.vertices)
    if not lo<off<hi:raise ValueError('Section plane must cross component')
    extent=max(abs(c) for o in meshes for v in o.data.vertices for c in v.co)+abs(off)+1;side=extent*4
    center=[0.,0.,0.];center[axis]=off+(-side/2 if section['keep']=='positive' else side/2)
    bpy.ops.mesh.primitive_cube_add(size=side,location=center);cutter=bpy.context.object;cutter.name='Temporary local section cutter'
    cutmat=mat('Section face copper',(.54,.26,.08),.65,.34);cutter.data.materials.append(cutmat)
    count=0;removed=0
    for o in meshes:
        o.data.materials.append(cutmat)
        mod=o.modifiers.new('Exact local section','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
        mod.material_mode='TRANSFER'
        o.modifiers.move(len(o.modifiers)-1,0)
        bpy.context.view_layer.objects.active=o;o.select_set(True)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        if not o.data.polygons:bpy.data.objects.remove(o,do_unlink=True);removed+=1;continue
        bm=bmesh.new();bm.from_mesh(o.data)
        if not all(e.is_manifold for e in bm.edges) or abs(bm.calc_volume(signed=True))<1e-10:bm.free();raise ValueError('Boolean result invalid: '+o.name)
        bm.free();count+=1
    bpy.data.objects.remove(cutter,do_unlink=True);s.collection.children.unlink(collection)
    if not count:raise ValueError('Section removed all source meshes')
    return {'retained_meshes':count,'removed_meshes':removed,'solver':'Blender Exact'}
def driver(target,path,index,src,expression):
    fc=target.driver_add(path,index);d=fc.driver;d.type='SCRIPTED';v=d.variables.new();v.name='theta';v.type='SINGLE_PROP';v.targets[0].id=src;v.targets[0].data_path='rotation_euler[2]';d.expression=expression
by={n['id']:n for n in cfg['components']};order=order_nodes(cfg['components']);objects={};roots={};pivots={};sections={};gears={};backend_checks={}
for n in order:
    k=n['id']
    if n.get('geometry_backend')=='sculta':
        folder=out/'sculta'/k;glb=folder/'sleeve.glb'
        report=json.loads((folder/'sleeve.json').read_text())
        if glb_valid(glb)!=report['glb_sha256']:raise ValueError('Sculta GLB fingerprint mismatch')
        collection,pivot,backend_checks[k]=sculta_pipe_collection(glb,n['parameters'],report)
    else:collection,pivot,parts=collection_asset(n['asset'],n['parameters'],mark=False)
    if 'section' in n:sections[k]=native_section(collection,n['section'])
    r=bpy.data.objects.new(k+' | placement',None);s.collection.objects.link(r);r.location=n['location'];r.rotation_euler=n.get('rotation',[0,0,0])
    if n.get('parent'):r.parent=pivots[n['parent']]
    j=bpy.data.objects.new(k+' | joint',None);s.collection.objects.link(j);j.parent=r;j.rotation_mode='XYZ'
    ob=instance(collection,name=k);ob.parent=j;roots[k]=r;pivots[k]=j;objects[k]=ob
    m=n['motion'];kind=m['kind']
    if kind=='gear':
        g=gear_reference(by[m['source']],n);gears[k]=g;driver(j,'rotation_euler',2,pivots[m['source']],f"{g['initial_phase']:.17g}+theta*({g['ratio']:.17g})")
    elif kind=='follow':driver(j,'rotation_euler',2,pivots[m['source']],'theta')
    for f in range(1,cfg['frames']+1):
        u=(f-1)/(cfg['frames']-1);t=smoothstep(u/cfg['motion_end']);offset=separation_at(n,u)
        r.location=Vector(n['location'])+Vector(offset);r.keyframe_insert(data_path='location',frame=f)
        if kind in ('revolute','screw'):j.rotation_euler.z=math.tau*m['turns']*t;j.keyframe_insert(data_path='rotation_euler',index=2,frame=f)
        if kind=='screw':
            j.location.z=screw_travel(math.tau*m['turns']*t,abs(m['lead']),1 if m['lead']>0 else -1);j.keyframe_insert(data_path='location',index=2,frame=f)
        if kind=='prismatic':j.location=Vector(m['travel'])*t;j.keyframe_insert(data_path='location',frame=f)
    for o in (r,j):
        if o.animation_data and o.animation_data.action:
            for fc in o.animation_data.action.fcurves:
                for kp in fc.keyframe_points:kp.interpolation='LINEAR'
# Stage, camera and native lighting presets.
base=mat('Stage graphite',(.025,.034,.045),.05,.58) if 'cinematic' in cfg else mat('Stage graphite',(.045,.07,.1),.35,.4)
effect_nodes=[n for n in cfg['components'] if 'effect' in n]
stage_length=max([5.6]+[n['parameters'].get('length',2.2)+.6 for n in effect_nodes])
box('Display plinth',(0,0,-.14),(stage_length,3.2,.24),base,.04);box('Studio floor',(0,0,-.30),(100,100,.1),base,0)
for n in effect_nodes:
    if n.get('rotation')==[0,math.pi/2,0] and n['location'][2]>n['parameters']['diameter']/2:
        d=n['parameters']['diameter'];length=n['parameters']['length'];z=n['location'][2]-d/2
        for side in (-1,1):
            box('Illustrative display support',(n['location'][0]+side*length*.37,n['location'][1],z/2-.03),(.38,d*.52,z+.02),base,.025)
cd=bpy.data.cameras.new('Assembly camera');cam=bpy.data.objects.new('Assembly camera',cd);s.collection.objects.link(cam);s.camera=cam
cam.location=cfg['camera']['position'];aim(cam,cfg['camera']['target']);cd.type='ORTHO';cd.ortho_scale=cfg['camera']['ortho_scale']
rig=cfg.get('cinematic',{}).get('material_rig')
if rig:
    light_report=material_lights(ROOT/'assets/hdri/blocky_photo_studio_2k.hdr',rig,cfg['camera']['target'])
else:
    world_hdri(ROOT/'assets/hdri/blocky_photo_studio_2k.hdr',.30,.25);studio_lights(cfg['lighting'],cfg['camera']['target']);light_report={'name':cfg['lighting'],'hdri_strength':.30}
cycles_preset(s,'review',cfg['denoise']=='native')
s.cycles.samples=cfg['samples'];s.cycles.adaptive_threshold=cfg['adaptive_threshold'];s.render.resolution_x=cfg['width'];s.render.resolution_y=cfg['height'];s.render.fps=cfg['fps'];s.frame_start=1;s.frame_end=cfg['frames'];s.render.image_settings.color_mode='RGB';s.render.filepath='//frames/frame_'
cinema=None
if 'cinematic' in cfg:
    cinema=assembly_cinematic(s,cam,cfg)
    cinema['finished_materials']=[m.name for m in bpy.data.materials if cfg['cinematic']['machined_finish'] and machined_finish(m,cfg['cinematic'].get('surface_finish')=='precision')]
    cinema['surface_finish']=cfg['cinematic'].get('surface_finish','classic')
    cinema['lighting']=light_report
effects=build_effects(cfg,objects,pivots)
shot_cameras=native_shot_cameras(s,cfg['shots'],cfg.get('cinematic',{}).get('dof_fstop',0),cfg.get('cinematic',{}).get('sharp_shots',[])) if 'shots' in cfg else {}
shot_margins={k:1. for k in shot_cameras}
from engineering_studio.production import HEADER_FRACTION
header_gap=1.
# Check evaluated native motion channels and world-space conservative AABBs at every rendered frame.
allowed={tuple(sorted(p)) for p in cfg['allow_overlap']};warnings={};clearance_proofs={};checks=0;maxerr=0.;margin=1.;gear_errors={k:0. for k in gears}
for f in range(1,cfg['frames']+1):
    u=(f-1)/(cfg['frames']-1);s.frame_set(f);bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();known={};aabbs={}
    shot=active_shot(cfg['shots'],f) if shot_cameras else None
    active_cam=shot_cameras[shot['id']] if shot else cam
    if s.camera!=active_cam:raise RuntimeError('Native timeline camera marker did not switch at frame '+str(f))
    validate_effect_frame(effects,cfg,f,s,active_cam,deps)
    frame_margin=1.
    visible=set(shot['visible']) if shot else set(objects)
    for n in order:
        k=n['id'];j=pivots[k].evaluated_get(deps);r=roots[k].evaluated_get(deps);theta,travel=expected_motion(n,u,cfg['motion_end'],known,by);known[k]=(theta,travel)
        error=max(abs(j.rotation_euler.z-theta),(j.location-Vector(travel)).length,(r.location-Vector(n['location'])-Vector(separation_at(n,u))).length)
        maxerr=max(maxerr,error);checks+=1
        if k in gears:gear_errors[k]=max(gear_errors[k],error)
        ob=objects[k].evaluated_get(deps);pts=[]
        for o in objects[k].instance_collection.objects:
            if o.type!='MESH':continue
            for v in o.bound_box:
                pt=ob.matrix_world @ o.matrix_world @ Vector(v);pts.append(pt)
                if k in visible:
                    q=world_to_camera_view(s,active_cam,pt)
                    if q.z<=0:raise ValueError('Framing target behind camera')
                    frame_margin=min(frame_margin,q.x,1-q.x,q.y,1-q.y)
                    if 'production' in cfg:header_gap=min(header_gap,1-HEADER_FRACTION-q.y)
        aabbs[k]=([min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)])
    margin=min(margin,frame_margin)
    if shot:shot_margins[shot['id']]=min(shot_margins[shot['id']],frame_margin)
    ids=list(aabbs);candidate_pairs=[]
    for i,a in enumerate(ids):
        for b in ids[i+1:]:
            pair=tuple(sorted((a,b)))
            if pair in allowed:continue
            aa,bb=aabbs[a],aabbs[b]
            if all(min(aa[1][j],bb[1][j])-max(aa[0][j],bb[0][j])>1e-5 for j in range(3)):candidate_pairs.append((a,b,pair))
    # AABB overlaps can be false positives: bound the actual evaluated instance
    # vertices (including modifiers) in world-XY disks about each component pivot.
    if candidate_pairs:
        centers={k:objects[k].evaluated_get(deps).matrix_world.translation.copy() for k in ids}
        needed={k for a,b,pair in candidate_pairs for k in (a,b)}
        radii={k:0. for k in needed};counts={k:0 for k in needed}
        for inst in deps.object_instances:
            if not inst.is_instance or not inst.parent or inst.object.type!='MESH':continue
            k=inst.parent.original.name
            if k not in needed:continue
            matrix=inst.matrix_world.copy();c=centers[k]
            for vertex in inst.object.data.vertices:
                pt=matrix@vertex.co
                radii[k]=max(radii[k],math.hypot(pt.x-c.x,pt.y-c.y));counts[k]+=1
        for a,b,pair in candidate_pairs:
            key=' | '.join(pair);ca,cb=centers[a],centers[b]
            gap=math.hypot(ca.x-cb.x,ca.y-cb.y)-radii[a]-radii[b]
            if counts[a] and counts[b] and gap>1e-5:
                proof=clearance_proofs.setdefault(key,{'frames':0,'minimum_xy_disk_gap':gap})
                proof['frames']+=1;proof['minimum_xy_disk_gap']=min(proof['minimum_xy_disk_gap'],gap)
            else:warnings.setdefault(key,[]).append(f)
if maxerr>1e-4:raise RuntimeError('Native motion validation failed: '+str(maxerr))
if 'production' in cfg and header_gap<.008:raise RuntimeError('Required subject overlaps annotation header: '+str(header_gap))
if margin<.015:raise RuntimeError('Camera framing below margin: '+str(margin)+' shot margins='+str(shot_margins))
s.frame_set(1);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out/'scene.blend'),compress=True)
(out/'scene_validation.json').write_text(json.dumps({'status':'passed_native_motion_and_framing','evaluated_transforms':checks,'max_channel_error':maxerr,'minimum_camera_margin':margin,'cinematic':cinema,'shot_margins':shot_margins,'annotation_header_gap':header_gap if 'production' in cfg else None,'geometry_backend_checks':backend_checks,'engineering_effects':effect_report(effects),'proven_disjoint_aabb_candidates':clearance_proofs,'gear_relations':gears,'gear_max_errors':gear_errors,'sections':sections,'unapproved_aabb_overlap_candidates':{k:{'first_frame':v[0],'frames':len(v)} for k,v in warnings.items()},'limitations':'Positive XY disk gaps prove separation only at evaluated frames for the shown meshes; other AABB candidates are not mesh collision checks. Allowed overlap pairs require engineering review. Nominal gear pitch and section topology checks do not certify actual tooth contact or CAD tolerances.'},indent=2))
