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
