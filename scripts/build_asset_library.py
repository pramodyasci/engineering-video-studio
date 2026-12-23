"""Build all components as reusable Blender Asset Browser collections, and optional previews.
blender -b --python-exit-code 1 --python scripts/build_asset_library.py -- outputs/assets --render
"""
import bpy,sys,pathlib,json,math,time
from mathutils import Vector
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from engineering_studio.asset_catalog import CATALOG
from engineering_studio.asset_mesh import bounds,validate_part
from blender_modules.asset_bridge import collection_asset,instance
from blender_modules.cinematic import aim,world_hdri,softbox,cycles_preset
from blender_modules.geometry import box
from blender_modules.materials import mat
args=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(args[0]).resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;records=[];library={}
for aid,a in CATALOG.items():
    c,root,parts=collection_asset(aid);library[aid]=(c,parts);stats=[validate_part(p) for p in parts]
    lo,hi=bounds(parts)
    records.append({**a.metadata(),'parts':len(parts),'vertices':sum(t['vertices'] for t in stats),'faces':sum(t['faces'] for t in stats),'bounds':[lo,hi]})
assert len(library)==50 and sum(c.asset_data is not None for c,p in library.values())==50
# Keep each asset centered in its collection; only instances are displayed on gallery floor.
floor=mat('Gallery floor',(.043,.057,.074),.15,.45)
labelmat=mat('Labels',(.8,.86,.91),0,.6)
def label(text,at,sz=.14):
    data=bpy.data.curves.new(text,'FONT');data.body=text;data.align_x='CENTER';data.size=sz
    obj=bpy.data.objects.new(text,data);s.collection.objects.link(obj);obj.location=at;data.materials.append(labelmat)
    return obj
# A 10 x 5 library overview with actual labels and individual collection instances.
for i,(aid,(c,parts)) in enumerate(library.items()):
    row,col=divmod(i,10);x=(col-4.5)*2.45;y=(2-row)*2.75
    lo,hi=bounds(parts);span=max(hi[j]-lo[j] for j in range(3));scale=1.5/span
    cx=(lo[0]+hi[0])*scale/2;cy=(lo[1]+hi[1])*scale/2
    instance(c,(x-cx,y-cy,-lo[2]*scale+.04),scale,name=aid)
    label(CATALOG[aid].label.replace(' concept',''),(x,y-1.08,.018),.12)
box('Backdrop',(0,0,-.11),(26,15,.2),floor,.0)
data=bpy.data.cameras.new('Gallery camera');cam=bpy.data.objects.new('Gallery camera',data);s.collection.objects.link(cam);s.camera=cam;cam.location=(0,-9,29);aim(cam,(0,0,0));data.type='ORTHO';data.ortho_scale=27
s.render.engine='BLENDER_WORKBENCH';s.display.render_aa='8';s.display.shading.light='STUDIO';s.display.shading.color_type='MATERIAL';s.display.shading.show_shadows=False;s.display.shading.show_cavity=True;s.display.shading.cavity_type='BOTH'
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
s.render.filepath='//Asset_Gallery.png'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Engineering_Asset_Library.blend'),compress=True)
if '--render' in args:
    s.render.filepath=str(out/'Asset_Gallery.png');bpy.ops.render.render(write_still=True)
# Separate close-up scene using representative reusable collections.
for o in list(s.objects):bpy.data.objects.remove(o,do_unlink=True) if o.instance_type=='COLLECTION' or o.type in ('CAMERA','FONT') or o.name=='Backdrop' else None
# Source objects do not belong to active scene; collections with fake users persist.
for aid,x,y,scale in [('spur_24',-1.80,0,.85),('helical_right',.25,0,.88),('deep_groove_ball',1.92,.12,.70),('hex_bolt',-.9,-1.5,.75),('pump_impeller',.85,1.65,.78)]:
    c,parts=library[aid];lo,hi=bounds(parts)
    instance(c,(x,y,-lo[2]*scale+.05),scale,name=aid)
floor2=mat('Studio stage',(.065,.078,.095),.22,.45)
box('Studio stage',(0,0,-.12),(100,100,.20),floor2,0)
data=bpy.data.cameras.new('Showcase camera');cam=bpy.data.objects.new('Showcase camera',data);s.collection.objects.link(cam);s.camera=cam;cam.location=(5.7,-8,7.5);aim(cam,(0,.15,.3));data.type='ORTHO';data.ortho_scale=7.4
world_hdri(ROOT/'assets/hdri/blocky_photo_studio_2k.hdr',.36,.4)
softbox('Key',(-3,-4,6),(0,0,0),1600,4,3);softbox('Cool fill',(4,-2,4),(0,0,0),850,3,4,(.83,.91,1));softbox('Rim',(1,4,6),(0,0,0),1900,4,3)
cycles_preset(s,'review',False);s.cycles.samples=32;s.cycles.adaptive_threshold=.035;s.render.filepath='//Asset_Showcase_Raw.png'
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out/'Asset_Showcase.blend'),compress=True)
if '--render' in args:
    s.render.filepath=str(out/'Asset_Showcase_Raw.png');bpy.ops.render.render(write_still=True)
(out/'asset_validation.json').write_text(json.dumps({'assets':len(records),'parts':sum(r['parts'] for r in records),'vertices':sum(r['vertices'] for r in records),'faces':sum(r['faces'] for r in records),'blender_version':bpy.app.version_string,'status':'passed','records':records,'limitations':'Topology checks do not certify pressure, contact, self-intersection, clearance, or actual manufacturing dimensions.'},indent=2))
