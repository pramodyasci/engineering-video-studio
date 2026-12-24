import bpy,sys,pathlib,json,bmesh
args=sys.argv[sys.argv.index('--')+1:];p=pathlib.Path(args[0]);r=json.loads(p.with_suffix('.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=str(p),forward_axis='Y',up_axis='Z')
o=next(o for o in bpy.context.scene.objects if o.type=='MESH')
bm=bmesh.new();bm.from_mesh(o.data)
assert all(e.is_manifold for e in bm.edges)
v=abs(bm.calc_volume(signed=True));bm.free()
dims=list(o.dimensions);expected=[(hi-lo)/r['mm_per_scene_unit'] for lo,hi in zip(*r['mesh_bounds_mm'])]
# Native OBJ importer preserves axes for Y/Z as exported.
assert max(abs(a-b) for a,b in zip(dims,expected))<1e-5,(dims,expected)
assert abs(v-r['mesh']['volume'])<1e-6
print(json.dumps({'native_blender':bpy.app.version_string,'dimensions_scene_units':dims,'expected_dimensions_scene_units':expected,'mesh_volume_scene3':v,'closed_manifold':True}))
