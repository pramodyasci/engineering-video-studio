"""Blender worker: render requested native frames to atomic final filenames."""
import bpy,sys,json,pathlib,time
args=sys.argv[sys.argv.index('--')+1:]
out=pathlib.Path(args[0]);frames=json.loads(args[1]);s=bpy.context.scene
out.mkdir(parents=True,exist_ok=True)
stats=[]
for f in frames:
 s.frame_set(f);tmp=out/f'.frame_{f:06d}.png';target=out/f'frame_{f:06d}.png'
 s.render.filepath=str(tmp);t=time.monotonic();bpy.ops.render.render(write_still=True)
 if not tmp.exists():raise RuntimeError(f'No rendered frame: {f}')
 tmp.replace(target);stats.append({'frame':f,'seconds':round(time.monotonic()-t,3)})
 print('STUDIO_FRAME',json.dumps(stats[-1]),flush=True)
