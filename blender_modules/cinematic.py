"""Reusable Blender 4.3+ lighting, camera and render setup."""
import bpy, math
from mathutils import Vector

def aim(obj,target):
    direction=Vector(target)-obj.location
    if direction.length<1e-6:raise ValueError("Camera/light overlaps target")
    obj.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
def softbox(name,loc,target,power,width,height,color=(1,1,1)):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='RECTANGLE';data.size=width;data.size_y=height;data.color=color
    obj=bpy.data.objects.new(name,data);bpy.context.scene.collection.objects.link(obj);obj.location=loc;aim(obj,target);return obj
MATERIAL_RIGS={
    # HDRI strength/rotation, key/fill/rim power, broad softbox dimensions and neutral/warm tone.
    "steel":(.26,.32,(1100,520,1500),(4,3),(2,4),(3,2),(1,.96,.91)),
    "aluminium":(.35,.6,(900,620,1100),(5,4),(4,4),(4,3),(1,.98,.96)),
    "bronze":(.28,.25,(1050,480,1450),(4,3),(3,4),(3,2),(1,.91,.80)),
    "rubber":(.40,.1,(1400,800,1600),(5,4),(4,4),(3,3),(1,.98,.96)),
    "mixed":(.30,.25,(1250,650,1800),(4,3),(2,4),(3,2),(1,.96,.90)),
}
def material_lights(path,rig,target):
    strength,rotation,powers,key,fill,rim,tone=MATERIAL_RIGS[rig]
    world_hdri(path,strength,rotation)
    for o in list(bpy.context.scene.objects):
        if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
    for name,offset,power,size,color in zip(("Material key","Material fill","Material rim"),
        ((-3.5,-4.5,5.5),(4,-2.5,3),(2,4,4.5)),powers,(key,fill,rim),(tone,(.85,.93,1.),(1.,1.,1.))):
        softbox(name,Vector(target)+Vector(offset),target,power,*size,color)
    return {"name":rig,"hdri_strength":strength,"hdri_rotation":rotation,"lights":3,"powers_w":powers}

def studio_lights(style='studio',target=(0,0,1)):
    s=bpy.context.scene
    for o in list(s.objects):
        if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
    if style=='studio':
        specs=[('Key softbox',(-3.5,-4.5,6.5),1250,4,3,(1,.91,.82)),('Fill strip',(4,-2,4),650,2,4,(.78,.88,1)),('Rim strip',(2,4,5.5),1800,3,2,(1,1,1)),('Top softbox',(-.5,1,7),850,3,3,(1,1,1))]
    elif style=='dramatic':
        specs=[('Warm key',(-4,-3,5.5),1300,2,3,(1,.75,.49)),('Cool rim',(3,3,4.2),1700,2,3,(.35,.64,1)),('Soft fill',(1,-5,3),250,4,4,(.78,.86,1))]
    elif style=='technical':
        specs=[('Broad key',(-3,-4,6),1200,5,5,(1,1,1)),('Broad fill',(3,-3,6),1100,5,5,(1,1,1)),('Top',(-1,4,6),1200,4,4,(1,1,1))]
    else:raise ValueError(style)
    return [softbox(n,p,target,w,a,b,c) for n,p,w,a,b,c in specs]
def world_hdri(path,strength=.35,rotation=0,background=(.022,.028,.037,1)):
    s=bpy.context.scene;w=bpy.data.worlds.new('Studio HDRI');s.world=w;w.use_nodes=True
    nd=w.node_tree.nodes;nd.clear();links=w.node_tree.links
    tex=nd.new('ShaderNodeTexEnvironment');tex.image=bpy.data.images.load(str(path),check_existing=True)
    coords=nd.new('ShaderNodeTexCoord');mapping=nd.new('ShaderNodeMapping');mapping.inputs['Rotation'].default_value.z=rotation
    links.new(coords.outputs['Generated'],mapping.inputs['Vector']);links.new(mapping.outputs['Vector'],tex.inputs['Vector'])
    bg=nd.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=strength;links.new(tex.outputs['Color'],bg.inputs['Color'])
    back=nd.new('ShaderNodeBackground');back.inputs['Color'].default_value=background
    ray=nd.new('ShaderNodeLightPath');mix=nd.new('ShaderNodeMixShader');links.new(ray.outputs['Is Camera Ray'],mix.inputs[0]);links.new(bg.outputs[0],mix.inputs[1]);links.new(back.outputs[0],mix.inputs[2])
    out=nd.new('ShaderNodeOutputWorld');links.new(mix.outputs[0],out.inputs['Surface']);return w
def orbit(camera,target,radius,elevation,azimuth_start,azimuth_end,start,end):
    if end<=start or radius<=0:raise ValueError('Invalid orbit')
    for f in range(start,end+1):
        u=(f-start)/(end-start);u=u*u*(3-2*u);a=math.radians(azimuth_start+(azimuth_end-azimuth_start)*u)
        camera.location=Vector(target)+Vector((radius*math.cos(a),radius*math.sin(a),elevation));aim(camera,target)
        camera.keyframe_insert(data_path='location',frame=f);camera.keyframe_insert(data_path='rotation_euler',frame=f)
    for ch in camera.animation_data.action.fcurves:
        for k in ch.keyframe_points:k.interpolation='LINEAR'
def cycles_preset(scene,quality='preview',denoise=False):
    profiles={'preview':(640,360,24,.04),'review':(960,540,96,.015),'production':(1920,1080,256,.006)}
    x,y,n,threshold=profiles[quality];scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=n;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=threshold
    scene.cycles.use_denoising=denoise;scene.cycles.max_bounces=8;scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=4;scene.cycles.transmission_bounces=4
    scene.render.resolution_x=x;scene.render.resolution_y=y;scene.render.resolution_percentage=100
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.render.image_settings.file_format='PNG'
    scene.render.fps=24;return profiles[quality]


def assembly_cinematic(scene,camera,cfg):
    """Opt-in Cycles settings and native orbit, keeping old jobs unchanged."""
    q=cfg['cinematic'];target=Vector(cfg['camera']['target'])
    delta=Vector(cfg['camera']['position'])-target
    radius=math.hypot(delta.x,delta.y);az=math.degrees(math.atan2(delta.y,delta.x))
    if q['arc_degrees']:
        orbit(camera,target,radius,delta.z,az,az+q['arc_degrees'],1,cfg['frames'])
    scene.cycles.seed=q['seed'];scene.cycles.use_animated_seed=q['animated_seed']
    scene.cycles.sample_clamp_indirect=q['indirect_clamp']
    scene.cycles.caustics_reflective=False;scene.cycles.caustics_refractive=False
    from engineering_studio.production import sample_floor
    scene.cycles.adaptive_min_samples=sample_floor(cfg,cfg['samples'])
    fast=q.get('render_preset')=='cpu_fast'
    if fast:
        scene.render.use_persistent_data=True
        scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=1
        scene.cycles.glossy_bounces=2;scene.cycles.transmission_bounces=2
    fstop=q.get('dof_fstop',0)
    if fstop:
        camera.data.dof.use_dof=True;camera.data.dof.aperture_fstop=fstop
        camera.data.dof.focus_distance=(camera.location-target).length
    scene.render.use_motion_blur=q['motion_blur']>0
    scene.render.motion_blur_shutter=q['motion_blur']
    return {'arc_degrees':q['arc_degrees'],'seed':q['seed'],'animated_seed':q['animated_seed'],
            'indirect_clamp':q['indirect_clamp'],'caustics':False,'motion_blur':q['motion_blur'],
            'render_preset':q.get('render_preset','standard'),'persistent_data':scene.render.use_persistent_data,
            'max_bounces':scene.cycles.max_bounces,'diffuse_bounces':scene.cycles.diffuse_bounces,
            'glossy_bounces':scene.cycles.glossy_bounces,'transmission_bounces':scene.cycles.transmission_bounces,
            'dof_fstop':fstop,'view_transform':scene.view_settings.view_transform,'blender_version':bpy.app.version_string}


def native_shot_cameras(scene,shots,fstop=0,sharp_shots=()):
    """Create Blender cameras per planned shot, bound with native timeline markers."""
    cameras={}
    for shot in shots:
        cd=bpy.data.cameras.new("Shot | "+shot["id"]);cd.type="PERSP";cd.lens=shot["lens_mm"];cd.sensor_width=36
        cam=bpy.data.objects.new("Shot | "+shot["id"],cd);scene.collection.objects.link(cam)
        p=Vector(shot["position"]);q=Vector(shot["end_position"]);target=Vector(shot["target"])
        start,end=shot["start"],shot["end"]
        if shot["move"]=="orbit":
            a=p-target;b=q-target
            az=math.degrees(math.atan2(a.y,a.x))
            delta=math.degrees(math.atan2(a.x*b.y-a.y*b.x,a.x*b.x+a.y*b.y))
            orbit(cam,target,math.hypot(a.x,a.y),a.z,az,az+delta,start,end)
        else:
            for frame in range(start,end+1):
                u=(frame-start)/max(1,end-start);u=u*u*(3-2*u)
                cam.location=p.lerp(q,u);aim(cam,target)
                cam.keyframe_insert(data_path="location",frame=frame);cam.keyframe_insert(data_path="rotation_euler",frame=frame)
            for fc in cam.animation_data.action.fcurves:
                for k in fc.keyframe_points:k.interpolation="LINEAR"
        if fstop and shot["id"] not in sharp_shots:
            cd.dof.use_dof=True;cd.dof.aperture_fstop=fstop
            # Focus follows the fixed subject point, including dolly and orbit.
            focus=bpy.data.objects.new("Focus | "+shot["id"],None);scene.collection.objects.link(focus);focus.location=target
            cd.dof.focus_object=focus
        marker=scene.timeline_markers.new(shot["id"],frame=start);marker.camera=cam;cameras[shot["id"]]=cam
    scene.camera=cameras[shots[0]["id"]]
    return cameras
