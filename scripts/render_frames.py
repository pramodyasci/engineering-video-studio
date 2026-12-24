"""Blender worker: render requested native frames to atomic filenames and optional production receipts."""
import bpy,sys,json,pathlib,time
args=sys.argv[sys.argv.index('--')+1:]
out=pathlib.Path(args[0]);frames=json.loads(args[1]);s=bpy.context.scene
ctx=json.loads(args[2]) if len(args)>2 else None
if ctx:
    sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
    from engineering_studio.production import settings_for_frame,sha_file,atomic_json
out.mkdir(parents=True,exist_ok=True)
hdr=ctx.get('hdr_oidn') if ctx else None
if hdr:
    import tempfile
    from blender_modules.hdr_guides import setup_guides,denoise_guided
    transient=tempfile.TemporaryDirectory(prefix='hdr-guides-',dir=out.parent)
    setup_guides(s,transient.name)
for f in frames:
    s.frame_set(f);tmp=out/f'.frame_{f:06d}.png';target=out/f'frame_{f:06d}.png'
    if ctx:
        row=settings_for_frame(ctx['plan'],f)
        s.cycles.samples=row['samples'];s.cycles.adaptive_threshold=row['adaptive_threshold']
        s.cycles.adaptive_min_samples=row.get('adaptive_min_samples',min(16,row['samples']))
        shutter=row.get('motion_blur',0);s.render.use_motion_blur=shutter>0;s.render.motion_blur_shutter=shutter
    s.render.filepath=str(tmp);t=time.monotonic();bpy.ops.render.render(write_still=True)
    if not tmp.exists():raise RuntimeError(f'No rendered frame: {f}')
    tmp.replace(target);stats={'frame':f,'seconds':round(time.monotonic()-t,3)}
    if ctx:
        stats.update(fingerprint=ctx['fingerprint'],shot=row['id'],samples=s.cycles.samples,
                     adaptive_threshold=row['adaptive_threshold'],actual_adaptive_threshold=s.cycles.adaptive_threshold,actual_adaptive_min_samples=s.cycles.adaptive_min_samples,motion_blur=(s.render.motion_blur_shutter if s.render.use_motion_blur else 0),dof_fstop=(s.camera.data.dof.aperture_fstop if s.camera.data.dof.use_dof else 0),sha256=sha_file(target))
        if hdr:
            selected=out.parent/'denoised_frames'/target.name
            stats['hdr_guide']=denoise_guided(s,transient.name,f,selected,hdr['exe'],hdr['threads'])
            stats['hdr_guide']['selected_sha256']=sha_file(selected)
        atomic_json(target.with_suffix('.json'),stats)
    print('STUDIO_FRAME',json.dumps(stats),flush=True)

if hdr:transient.cleanup()
