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
