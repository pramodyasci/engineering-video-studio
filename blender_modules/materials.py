"""Procedural metallic PBR materials."""
import bpy
def mat(name,c,metal,rough,micro=.0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;n=m.node_tree.nodes;bs=n.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
 if micro:
  coord=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=155;noise.inputs['Detail'].default_value=2;m.node_tree.links.new(coord.outputs['Object'],noise.inputs['Vector'])
  bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=micro;bump.inputs['Distance'].default_value=.005;m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
 return m

def machined_finish(material,precision=False):
    """Native Principled BSDF finish: subtle directional roughness, not geometry or texture substitution."""
    if not material.use_nodes or not material.name.startswith('EVS '):return False
    tree=material.node_tree;bs=tree.nodes.get('Principled BSDF')
    if bs is None or bs.inputs['Metallic'].default_value<.5:return False
    rough=bs.inputs['Roughness'].default_value
    coord=tree.nodes.new('ShaderNodeTexCoord');coord.label='Part-local stable finish'
    scale=tree.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(12,12,220)
    noise=tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=2
    ramp=tree.nodes.new('ShaderNodeMapRange');ramp.inputs['To Min'].default_value=max(.18,rough-.035);ramp.inputs['To Max'].default_value=min(.6,rough+.065)
    tree.links.new(coord.outputs['Object'],scale.inputs[0]);tree.links.new(scale.outputs['Vector'],noise.inputs['Vector'])
    tree.links.new(noise.outputs['Fac'],ramp.inputs['Value']);tree.links.new(ramp.outputs['Result'],bs.inputs['Roughness'])
    # Brushing is object anchored; keep pre-existing micro bump subtle.
    for node in tree.nodes:
        if node.bl_idname=='ShaderNodeBump':node.inputs['Strength'].default_value=.04;node.inputs['Distance'].default_value=.002
    if precision:
        tangent=tree.nodes.new('ShaderNodeTangent');tangent.direction_type='RADIAL';tangent.axis='Z'
        tree.links.new(tangent.outputs['Tangent'],bs.inputs['Tangent'])
        bs.inputs['Anisotropic'].default_value=.28
        bs.inputs['Anisotropic Rotation'].default_value=0.
        for node in tree.nodes:
            if node.bl_idname=='ShaderNodeBump':node.inputs['Strength'].default_value=.025;node.inputs['Distance'].default_value=.0008
        material['finish_mode']='native radial anisotropic illustrative metal'
    return True
