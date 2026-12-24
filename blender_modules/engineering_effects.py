"""Native Blender overlays driven by tested analytic fields; no solver substitution."""
import math
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from engineering_studio.engineering_effects import (flow_model,flow_analytics,particle_state,heat_factor,heat_analytics,HEAT_STOPS)
from engineering_studio.asset_mesh import sphere,validate_part

def linear_keys(data):
    if data.animation_data and data.animation_data.action:
        for fc in data.animation_data.action.fcurves:
            for k in fc.keyframe_points:k.interpolation='LINEAR'

def camera_emission(tree,base,source):
    nodes=tree.nodes;links=tree.links
    old=nodes.get('Material Output')
    for l in list(old.inputs['Surface'].links):links.remove(l)
    emission=nodes.new('ShaderNodeEmission');emission.inputs['Strength'].default_value=1.
    links.new(source,emission.inputs['Color'])
    # False-color data is camera-only, not incandescent heat or light emitted into the model.
    path=nodes.new('ShaderNodeLightPath');mix=nodes.new('ShaderNodeMixShader')
    links.new(path.outputs['Is Camera Ray'],mix.inputs[0]);links.new(base.outputs[0],mix.inputs[1]);links.new(emission.outputs[0],mix.inputs[2])
    links.new(mix.outputs[0],old.inputs['Surface'])

def build_effects(cfg,objects,pivots):
    result=[]
    for n in cfg['components']:
        if 'effect' not in n:continue
        e=n['effect'];key=n['id'];effect={'node':n,'kind':e['type'],'checks':0,'max_native_error':0.,'min_margin':1.,'min_header_gap':1.}
        if e['type']=='duct_flow':
            model=flow_model(n);analytic=flow_analytics(model)
            if analytic['max_flux_abs_error_scene3_s']>1e-10 or analytic['max_travel_relative_error']>.005:raise ValueError("Flow math validation failed")
            base_state=particle_state(model,0,e['particles'],0)
            part=sphere('Stream marker',base_state['radius'],n=12,m=8);validate_part(part)
            mesh=bpy.data.meshes.new('Shared stream marker');mesh.from_pydata(part.vertices,[],part.faces);mesh.update()
            for poly in mesh.polygons:poly.use_smooth=True
            mat=bpy.data.materials.new('Analytic flow speed color');mat.use_nodes=True
            tree=mat.node_tree;bs=tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.01,.025,.04,1)
            info=tree.nodes.new('ShaderNodeObjectInfo');camera_emission(tree,bs,info.outputs['Color'])
            mesh.materials.append(mat);markers=[]
            for i in range(e['particles']):
                o=bpy.data.objects.new(f'{key} | flow marker {i:02d}',mesh);bpy.context.scene.collection.objects.link(o);o.parent=pivots[key];markers.append(o)
                for f in range(1,cfg['frames']+1):
                    t=e['clock_seconds']*(f-1)/(cfg['frames']-1);q=particle_state(model,i,e['particles'],t)
                    o.location=q['position'];o.scale=(q['scale'],)*3;o.color=q['color']
                    for prop in ('location','scale','color'):o.keyframe_insert(data_path=prop,frame=f)
                linear_keys(o)
            effect.update(model=model,markers=markers,analytic=analytic,min_clearance=math.inf)
        else:
            analytic=heat_analytics(n)
            if analytic['max_pde_residual_c_s']>1e-4:raise ValueError("Heat PDE residual check failed")
            mesh_obj=next(o for o in objects[key].instance_collection.objects if o.type=='MESH')
            mat=mesh_obj.data.materials[0].copy();mat.name='Analytic heat field - false color';mesh_obj.data.materials[0]=mat
            tree=mat.node_tree;nd=tree.nodes;links=tree.links;bs=nd.get('Principled BSDF')
            tex=nd.new('ShaderNodeTexCoord');xyz=nd.new('ShaderNodeSeparateXYZ');links.new(tex.outputs['Generated'],xyz.inputs[0])
            pi=nd.new('ShaderNodeMath');pi.operation='MULTIPLY';pi.inputs[1].default_value=math.pi;links.new(xyz.outputs['Z'],pi.inputs[0])
            sine=nd.new('ShaderNodeMath');sine.operation='SINE';links.new(pi.outputs[0],sine.inputs[0])
            amp=nd.new('ShaderNodeValue');amp.label='Analytic normalized decay'
            mul=nd.new('ShaderNodeMath');mul.operation='MULTIPLY';links.new(sine.outputs[0],mul.inputs[0]);links.new(amp.outputs[0],mul.inputs[1])
            ramp=nd.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='LINEAR'
            first,last=ramp.color_ramp.elements
            first.position,first.color=HEAT_STOPS[0];last.position,last.color=HEAT_STOPS[-1]
            for pos,color in HEAT_STOPS[1:-1]:ramp.color_ramp.elements.new(pos).color=color
            links.new(mul.outputs[0],ramp.inputs[0]);camera_emission(tree,bs,ramp.outputs['Color'])
            for f in range(1,cfg['frames']+1):
                t=e['clock_seconds']*(f-1)/(cfg['frames']-1)
                amp.outputs[0].default_value=heat_factor(n,t);amp.outputs[0].keyframe_insert(data_path='default_value',frame=f)
            linear_keys(tree);effect.update(amp=amp,analytic=analytic)
        result.append(effect)
    return result

def validate_effect_frame(effects,cfg,f,scene,cam,deps):
    from engineering_studio.production import HEADER_FRACTION
    for x in effects:
        n=x['node'];e=n['effect'];t=e['clock_seconds']*(f-1)/(cfg['frames']-1)
        if x['kind']=='duct_flow':
            for i,obj in enumerate(x['markers']):
                q=particle_state(x['model'],i,e['particles'],t);o=obj.evaluated_get(deps)
                err=max((o.location-Vector(q['position'])).length,max(abs(v-q['scale']) for v in o.scale),
                        max(abs(a-b) for a,b in zip(o.color,q['color'])))
                x['max_native_error']=max(x['max_native_error'],err);x['checks']+=1
                x['min_clearance']=min(x['min_clearance'],q['clearance_scene_units'])
                if q['scale']>.001:
                    for v in o.bound_box:
                        p=world_to_camera_view(scene,cam,o.matrix_world @ Vector(v))
                        if p.z<=0:raise ValueError("Flow marker behind camera")
                        x['min_margin']=min(x['min_margin'],p.x,1-p.x,p.y,1-p.y)
                        x['min_header_gap']=min(x['min_header_gap'],1-HEADER_FRACTION-p.y)
        else:
            err=abs(x['amp'].outputs[0].default_value-heat_factor(n,t))
            x['max_native_error']=max(x['max_native_error'],err);x['checks']+=1
        if x['max_native_error']>1e-5 or x['min_margin']<.015 or x['min_header_gap']<.008:
            raise ValueError("Native effect position/color/channel or framing validation failed")

def effect_report(effects):
    out={}
    for x in effects:
        r={"type":x["kind"],"model":x["analytic"],"checks":x["checks"],"max_native_error":x["max_native_error"],
           "units_m_per_scene_unit":.1}
        if x["kind"]=="duct_flow":
            r.update(particle_count=len(x["markers"]),minimum_analytic_bore_clearance=x["min_clearance"],
                     minimum_marker_camera_margin=x["min_margin"],minimum_marker_header_gap=x["min_header_gap"],
                     color_legend="Cyan = lower cross-sectional mean speed; gold = higher. Bounded visual markers.")
        else:
            r.update(color_legend="Blue to orange over the initial temperature range; data colors, not incandescent radiation.",
                     shader_scalar_validation="Normalized temporal decay evaluated at native frames; spatial sine in native shader.")
        out[x["node"]["id"]]=r
    return out
