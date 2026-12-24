"""Blender-native cold/warm fixture export. Run in background Blender."""
import bpy,bmesh,sys,json,time,math
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
fixture,folder,count=args[0],Path(args[1]),int(args[2]);folder.mkdir(parents=True,exist_ok=True)
def clear():
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    for m in list(bpy.data.meshes):
        if not m.users:bpy.data.meshes.remove(m)

def cylinder(r,h,center=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=h,location=center)
    return bpy.context.object

def cut(body,tool):
    bpy.context.view_layer.objects.active=body
    mod=body.modifiers.new("Exact cut","BOOLEAN");mod.operation="DIFFERENCE";mod.solver="EXACT";mod.object=tool
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool,do_unlink=True)

def trial(i):
    start=time.perf_counter();clear()
    if fixture=='flange':
        bpy.ops.mesh.primitive_cube_add(size=1)
        body=bpy.context.object;body.dimensions=(.1,.06,.01);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        cut(body,cylinder(.012,.02))
        for x in (-.038,.038):
            for y in (-.018,.018):cut(body,cylinder(.004,.02,(x,y,0)))
        expected=(100*60-32*math.sin(math.tau/64)*(12**2+4*4**2))*10*1e-9;genus=5;dims=(.1,.06,.01)
    else:
        body=cylinder(.86,.72);cut(body,cylinder(.6536,1.44))
        expected=32*math.sin(math.tau/64)*(.86**2-.6536**2)*.72;genus=1;dims=(1.72,1.72,.72)
    body.name=fixture
    bm=bmesh.new();bm.from_mesh(body.data)
    g=(2-len(bm.verts)+len(bm.edges)-len(bm.faces))/2;vol=bm.calc_volume(signed=True)
    assert g==genus and all(e.is_manifold for e in bm.edges) and math.isclose(vol,expected,rel_tol=1e-5)
    assert all(math.isclose(a,b,rel_tol=1e-5) for a,b in zip(body.dimensions,dims))
    bm.free()
    m=bpy.data.materials.get("Benchmark steel") or bpy.data.materials.new("Benchmark steel")
    m.use_nodes=True;bs=m.node_tree.nodes.get("Principled BSDF");bs.inputs["Base Color"].default_value=(.47,.53,.59,1);bs.inputs["Metallic"].default_value=.9;bs.inputs["Roughness"].default_value=.28
    body.data.materials.append(m)
    path=folder/f"{fixture}_{i}.glb"
    bpy.ops.export_scene.gltf(filepath=str(path),export_format="GLB",export_yup=True)
    return {"seconds":time.perf_counter()-start,"glb_bytes":path.stat().st_size,"volume_m3":vol,"genus":g,"dimensions_m":list(body.dimensions)}
results=[]
for i in range(count):
    results.append(trial(i))
print("BENCH_JSON "+json.dumps(results))
