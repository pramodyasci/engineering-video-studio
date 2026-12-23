"""Original aligned shaft / bearing / gear example with reversible separation.
blender -b --python-exit-code 1 --python scripts/build_shaft_assembly.py -- outputs/assembly --render
No manufacturer tolerances, collision certification or functional gear pairing claimed.
"""
import bpy,sys,pathlib,math,json
from mathutils import Vector
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from blender_modules.asset_bridge import collection_asset,instance
from blender_modules.cinematic import aim,world_hdri,softbox,cycles_preset
from blender_modules.geometry import box
from blender_modules.materials import mat
from engineering_studio.kinematics import smoothstep
args=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(args[0]);out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
# Nominal radii chosen for visual fit. Clearance checks below are analytical radial checks only.
shaft_d=.70;shaft_r=shaft_d/2*.68;gear_d=2.04;gear_bore=gear_d/2*.24;bearing_d=1.25;bearing_bore=bearing_d/2*.39
assert gear_bore>shaft_r and bearing_bore>shaft_r
# All components aligned to Z, then upper parts translated along their axis.
items=[]
for aid,params,z,offset in [
 ('shaft',{'diameter':shaft_d,'length':2.5},1.48,0),
 ('deep_groove_ball',{'diameter':bearing_d,'length':.38},1.43,.05),
 ('spur_24',{'diameter':gear_d,'length':.32},1.78,.65),
 ('flat_washer',{'diameter':.92,'length':.10},2.03,1.07)]:
 c,_,_=collection_asset(aid,params);o=instance(c,(0,0,z),name=aid);items.append((o,z,offset))
# Washer sits above gear; enlarge its bore beyond the nominal shaft.
assert .92/2*.56>shaft_r
for f in range(1,73):
 u=(f-1)/71;t=smoothstep(u)
 for o,z,off in items:
  o.location.z=z+off*t;o.keyframe_insert(data_path='location',frame=f)
for o,z,off in items:
 for fc in o.animation_data.action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
checks=0;maxerr=0.
for f in range(1,73):
 s.frame_set(f);bpy.context.view_layer.update()
 for o,z,off in items:
  p=o.matrix_world.translation;maxerr=max(maxerr,abs(p.x),abs(p.y),abs(p.z-(z+off*smoothstep((f-1)/71))));checks+=1
assert maxerr<1e-5
base=mat('Base',(.045,.07,.1),.35,.4);box('Display plinth',(0,0,.12),(3.0,3.0,.20),base,.04);box('Studio floor',(0,0,-.06),(100,100,.1),base,0)
data=bpy.data.cameras.new('Assembly camera');cam=bpy.data.objects.new('Assembly camera',data);s.collection.objects.link(cam);s.camera=cam;cam.location=(5.4,-8.3,5.4);aim(cam,(0,0,1.65));data.type='ORTHO';data.ortho_scale=6.7
from bpy_extras.object_utils import world_to_camera_view
margin=1.
for f in range(1,73):
 s.frame_set(f);bpy.context.view_layer.update()
 for o,_,_ in items:
  for obj in o.instance_collection.objects:
   if obj.type!='MESH':continue
   for pt in obj.bound_box:
    p=world_to_camera_view(s,cam,o.matrix_world @ obj.matrix_world @ Vector(pt))
    margin=min(margin,p.x,1-p.x,p.y,1-p.y)
assert margin>.025,margin
world_hdri(ROOT/'assets/hdri/blocky_photo_studio_2k.hdr',.32,.25)
softbox('Key',(-3,-4,6),(0,0,1),1100,4,3);softbox('Fill',(4,-2,4),(0,0,1),550,2,4,(.8,.9,1));softbox('Rim',(1,4,6),(0,0,1),1600,3,3)
cycles_preset(s,'review',False);s.cycles.samples=48;s.cycles.adaptive_threshold=.025;s.frame_start=1;s.frame_end=72;s.frame_set(72);s.render.filepath='//Shaft_Assembly.png'
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out/'Shaft_Assembly.blend'),compress=True)
if '--render' in args:
 s.render.filepath=str(out/'Shaft_Assembly.png');bpy.ops.render.render(write_still=True)
(out/'assembly_validation.json').write_text(json.dumps({'status':'passed','evaluated_part_transforms':checks,'max_axis_error':maxerr,'minimum_camera_margin':margin,'nominal_gear_radial_clearance':gear_bore-shaft_r,'nominal_bearing_radial_clearance':bearing_bore-shaft_r,'limits':'No mesh-level collision analysis or load certification.'},indent=2))
