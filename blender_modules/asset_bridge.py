"""Convert pure Python components to reusable Blender collection assets."""
import bpy,json
from engineering_studio.asset_catalog import CATALOG,build
from engineering_studio.asset_mesh import validate_part,bounds
from .materials import mat
PALETTE={
 'steel':((.47,.53,.59),.9,.26,.12),
 'aluminium':((.61,.66,.7),.85,.31,.1),
 'bronze':((.63,.31,.095),.90,.27,.12),
 'rubber':((.025,.03,.037),.05,.56,.08),
 'blue':((.025,.13,.24),.55,.27,.08),
}
def material(key):
    name='EVS '+key
    return bpy.data.materials.get(name) or mat(name,*PALETTE[key])
def collection_asset(asset_id,parameters=None,mark=True):
    a=CATALOG[asset_id];params=parameters or {};parts=build(asset_id,**params)
    c=bpy.data.collections.new(a.label);c.use_fake_user=True
    root=bpy.data.objects.new(asset_id+' | pivot',None);c.objects.link(root);root.empty_display_type='PLAIN_AXES';root.empty_display_size=.12
    root['asset_id']=asset_id;root['axis']=[0.,0.,1.];root['parameters_json']=json.dumps({**{k:getattr(a,k) for k in ['diameter','length','count']},**params},sort_keys=True)
    for part in parts:
        validate_part(part)
        mesh=bpy.data.meshes.new(asset_id+' | '+part.name);mesh.from_pydata(part.vertices,[],part.faces);mesh.update()
        if mesh.validate(verbose=False):raise ValueError('Blender corrected mesh '+part.name)
        o=bpy.data.objects.new(part.name,mesh);c.objects.link(o);o.parent=root;o['mesh_validation']='closed manifold topology, positive signed volume'
        mesh.materials.append(material(part.material))
        # Only cylindrical/tubular quad sides smoothed; caps and detailed polygon surfaces stay sharp.
        for f in mesh.polygons:f.use_smooth=part.smooth and len(f.vertices)==4 and abs(f.normal.z)<.92
        if part.bevel:
            b=o.modifiers.new('Machined edge finish','BEVEL');b.width=part.bevel;b.segments=2;b.limit_method='ANGLE';b.angle_limit=.6
            n=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    c['asset_id']=asset_id;c['category']=a.category;c['license']='MIT';c['scope']=a.note
    if mark:
        c.asset_mark();c.asset_data.description=a.note
        for tag in (a.category,'engineering','parametric'):c.asset_data.tags.new(tag)
    return c,root,parts

def instance(c,location=(0,0,0),scale=1.,rotation=(0,0,0),name=None):
    o=bpy.data.objects.new(name or c.name,None);bpy.context.scene.collection.objects.link(o)
    o.instance_type='COLLECTION';o.instance_collection=c;o.location=location;o.scale=(scale,)*3;o.rotation_euler=rotation
    return o

def sculta_pipe_collection(glb,parameters,report):
    """Round-trip a verified centered GLB sleeve through native Blender, then reuse collection instancing."""
    import bmesh, math
    from mathutils import Matrix
    a=CATALOG["straight_pipe"]
    diameter=parameters.get("diameter",a.diameter);length=parameters.get("length",a.length)
    previous=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    imported=list(set(bpy.data.objects)-previous)
    if len(imported)!=1 or imported[0].type!="MESH":
        raise ValueError("Expected one named sleeve mesh, no extra nodes")
    o=imported[0];imported_name=o.name
    if not imported_name.startswith("sleeve"):raise ValueError("Unexpected imported sleeve name")
    # glTF carries split normals; weld coincident vertices, not dissimilar geometry.
    o.data.transform(o.matrix_world)
    o.matrix_world=Matrix.Identity(4)
    bm=bmesh.new();bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=min(diameter,length)*1e-7)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.verts.ensure_lookup_table()
    if not all(e.is_manifold for e in bm.edges) or not all(v.is_manifold for v in bm.verts):
        bm.free();raise ValueError("GLB sleeve after normal welding is not manifold")
    expected_genus=report["genus"]
    genus=(2-(len(bm.verts)-len(bm.edges)+len(bm.faces)))/2
    vol=bm.calc_volume(signed=True)
    bounds=[[fn(v.co[i] for v in bm.verts) for i in range(3)] for fn in (min,max)]
    dims=[b-a for a,b in zip(*bounds)]
    expected=[diameter,diameter,length]
    if genus!=expected_genus or not math.isclose(vol,report["volume_mm3"]*1e-9,rel_tol=1e-5) or any(not math.isclose(x,y,rel_tol=1e-5,abs_tol=1e-7) for x,y in zip(dims,expected)) or any(not math.isclose(x+y,0,abs_tol=max(expected)*1e-5) for x,y in zip(*bounds)):
        bm.free();raise ValueError("GLB sleeve dimensions, volume, genus or centered pivot failed validation")
    verification={"name":imported_name,"source_materials":[m.name for m in o.data.materials if m],"dimensions_scene_units":dims,"bounds":bounds,"volume_scene_units3":vol,"genus":genus,"welded_vertices":len(bm.verts),"manifold":True,"backend":"Sculta WASM "+report["version"],"glb_sha256":report["glb_sha256"]}
    bm.to_mesh(o.data);bm.free();o.data.update()
    c=bpy.data.collections.new(a.label+" (Sculta)");c.use_fake_user=True
    root=bpy.data.objects.new("straight_pipe | pivot",None);c.objects.link(root)
    root["axis"]=[0.,0.,1.];root["asset_id"]="straight_pipe";root["geometry_backend"]="sculta"
    for old in list(o.users_collection):old.objects.unlink(o)
    c.objects.link(o);o.parent=root;o.name="Pipe wall (Sculta)"
    o.data.materials.clear();o.data.materials.append(material("steel"))
    for f in o.data.polygons:f.use_smooth=abs(f.normal.z)<.92
    b=o.modifiers.new("Machined edge finish","BEVEL");b.width=min(diameter/2,length)*.025;b.segments=2;b.limit_method="ANGLE";b.angle_limit=.6
    o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    c["asset_id"]="straight_pipe";c["geometry_backend"]="Sculta WASM"
    c["scope"]="Nominal illustrative 64-sided annular sleeve; verified dimensions and topology, not certified CAD"
    return c,root,verification
