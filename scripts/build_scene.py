"""Executable, config-driven Blender scene. Run only inside Blender."""
import bpy,sys,pathlib,math,json
from mathutils import Vector
from math import pi,sin,cos
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from blender_modules.cinematic import *
from blender_modules.materials import mat
from blender_modules.geometry import *
from engineering_studio.config import load
from engineering_studio.kinematics import smoothstep
from engineering_studio.effects_math import FlowTravel
args=sys.argv[sys.argv.index('--')+1:]
cfg=load(args[0]);out=pathlib.Path(args[1]).resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
steel=mat('Stainless steel',(.48,.55,.62),.9,.25,.16);brass=mat('Machined bronze',(.63,.32,.095),.92,.24,.1);black=mat('Anodized graphite',(.045,.066,.085),.72,.32,.12);blue=mat('Deep ocean enamel',(.025,.115,.20),.55,.24,.08);floor=mat('Charcoal studio',(.038,.045,.057),.18,.42)
box('Studio floor',(0,0,-.09),(200,200,.12),floor,0)
cylinder('Display plinth',.15,2.45,.3,black,b=.08)
ring('Machined mounting flange',.43,2.03,1.43,.23,steel,b=.04)
ring('Blue cast housing',.78,1.88,1.54,.56,blue,b=.06)
ring('Upper polished rim',1.12,1.93,1.56,.15,steel)
for i in range(12):
 t=i*2*pi/12;x=1.8*cos(t);y=1.8*sin(t)
 cylinder('Socket cap fastener',1.245,.104,.17,steel,n=6,b=.011,x=x,y=y)
 cylinder('Dark bolt socket',1.336,.052,.013,black,n=6,b=.002,x=x,y=y)
cylinder('Rotor backplate',.91,1.46,.14,brass,b=.025)
cylinder('Rotor hub',1.18,.44,.57,brass,b=.025)
cylinder('Shaft',1.49,.24,1.04,steel,b=.025)
ring('Shaft retaining ring',1.88,.35,.245,.10,black)
# Individually curved impeller vanes, smoothly swept, illustrative geometry.
for k in range(10):
 theta=2*pi*k/10;verts=[]
 for j in range(17):
  u=j/16;r=.49+.93*u;a=theta+.85*u*u
  for side in [-1,1]:
   delta=side*.05/r
   for zz in [.99,1.42-.13*u]:
    verts.append((r*cos(a+delta),r*sin(a+delta),zz))
 faces=[]
 for j in range(16):
  a=j*4;b=(j+1)*4
  faces.extend([(a,b,b+1,a+1),(a+2,a+3,b+3,b+2),(a,a+2,b+2,b),(a+1,b+1,b+3,a+3)])
 faces.extend([(0,1,3,2),(64,66,67,65)])
 m=bpy.data.meshes.new('Curved vane');m.from_pydata(verts,[],faces);m.update();o=bpy.data.objects.new('Bronze vane %02d'%k,m);s.collection.objects.link(o)
 for p in m.polygons:p.use_smooth=True
 finish(o,o.name,brass,.013)
# Subtle machined details
for z in [ .35,.52,1.09]:
 ring('Flange circular groove',z,2.015 if z<.6 else 1.925,2.002 if z<.6 else 1.914,.017,black,b=.003)

# Modular mechanical transform groups. The rotor is one rigid assembly.
rotor=bpy.data.objects.new('Rotor group',None);s.collection.objects.link(rotor)
for o in list(s.objects):
 if o.name.startswith(('Rotor backplate','Rotor hub','Shaft','Bronze vane')):
  o.parent=rotor
cover=bpy.data.objects.new('Cover and fastener group',None);s.collection.objects.link(cover)
for o in list(s.objects):
 if o.name.startswith(('Upper polished rim','Socket cap fastener','Dark bolt socket')):
  o.parent=cover
for f in range(1,cfg['frames']+1):
 u=(f-1)/(cfg['frames']-1)
 rotor.rotation_euler.z=2*pi*cfg['rotation_turns']*u
 rotor.keyframe_insert(data_path='rotation_euler',frame=f,index=2)
 cover.location.z=.55*smoothstep((u-.23)/.62) if cfg['explode'] else 0
 cover.keyframe_insert(data_path='location',frame=f,index=2)
# Optional qualitative tracer overlay. It is not CFD; labels in documentation disclose this.
tracers=[]
if cfg['show_tracers']:
 tracer_mat=mat('Tracer blue',(.025,.65,1),.15,.28);bs=tracer_mat.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Emission Color'].default_value=(.025,.45,1,1);bs.inputs['Emission Strength'].default_value=1.1
 for i in range(12):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.038);o=bpy.context.object;o.name=f'Illustrative tracer {i:02}';o.data.materials.append(tracer_mat);tracers.append(o)
  for f in range(1,cfg['frames']+1):
   u=(f-1)/(cfg['frames']-1);a=2*pi*(i/12+u*.7)
   o.location=(1.19*cos(a),1.19*sin(a),1.72);o.keyframe_insert(data_path='location',frame=f)
for o in [rotor,cover,*tracers]:
 for fc in o.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
cam_data=bpy.data.cameras.new('Cinema 40mm');cam=bpy.data.objects.new('Cinema camera',cam_data);s.collection.objects.link(cam);s.camera=cam
cam_data.lens=39;cam_data.sensor_width=36;cam_data.clip_end=250
focus=bpy.data.objects.new('Focus target',None);s.collection.objects.link(focus);focus.location=(0,0,1.15)
cam_data.dof.use_dof=True;cam_data.dof.focus_object=focus;cam_data.dof.aperture_fstop=8
a,b=cfg['camera_orbit'];orbit(cam,(0,0,.94),8.8,6.2,a,b,1,cfg['frames'])
world_hdri(ROOT/'assets/hdri/blocky_photo_studio_2k.hdr',.4,.4);studio_lights(cfg['lighting'],(0,0,.9))
cycles_preset(s,'review',cfg['denoise']=='native')
s.cycles.samples=cfg['samples'];s.cycles.adaptive_threshold=cfg['adaptive_threshold']
s.render.resolution_x=cfg['width'];s.render.resolution_y=cfg['height'];s.render.fps=cfg['fps']
s.render.image_settings.color_mode='RGB';s.frame_start=1;s.frame_end=cfg['frames'];s.frame_set(1)
# Actual evaluated framing and rigid motion checks; not a collision/FEA certificate.
from bpy_extras.object_utils import world_to_camera_view
minmargin=1.;maxerr=0.;checks=0
for f in range(1,cfg['frames']+1):
 s.frame_set(f);bpy.context.view_layer.update();u=(f-1)/(cfg['frames']-1)
 maxerr=max(maxerr,abs(rotor.rotation_euler.z-2*pi*cfg['rotation_turns']*u))
 for point in [(2.45*cos(a*pi/8),2.45*sin(a*pi/8),.15) for a in range(16)]+[(0,0,2.01),(0,0,1.9)]:
  p=world_to_camera_view(s,cam,Vector(point));minmargin=min(minmargin,p.x,1-p.x,p.y,1-p.y);assert p.z>0;checks+=1
assert minmargin>.025 and maxerr<1e-4,(minmargin,maxerr)
s.frame_set(1);s.render.filepath='//frames/frame_';bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'scene.blend'))
(out/'scene_validation.json').write_text(json.dumps({'frames':cfg['frames'],'framing_checks':checks,'minimum_projection_margin':minmargin,'rotor_angle_max_error_rad':maxerr,'object_count':len(s.objects),'note':'Conceptual geometry; no mesh collision or CFD certification.'},indent=2))
