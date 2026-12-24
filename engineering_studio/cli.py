"""One-command pipeline with job fingerprints, resumable render and validation."""
import argparse,hashlib,json,pathlib,shutil,subprocess,sys,time
from .config import load
from .qa import check_sequence,validate_video
ROOT=pathlib.Path(__file__).resolve().parents[1]
def fingerprint(cfg):
    h=hashlib.sha256(json.dumps(cfg,sort_keys=True).encode())
    for folder in ('engineering_studio','blender_modules','scripts','assets'):
        for p in sorted((ROOT/folder).rglob('*')):
            if p.is_file() and ('__pycache__' not in p.parts) and p.suffix not in ('.pyc',):
                h.update(str(p.relative_to(ROOT)).encode());h.update(p.read_bytes())
    return h.hexdigest()
def run_cmd(cmd,log=None):
    if log:
        with open(log,'a',encoding='utf-8') as f:
            f.write('\nCOMMAND '+repr(cmd)+'\n');f.flush()
            subprocess.run(cmd,check=True,stdout=f,stderr=subprocess.STDOUT)
    else:subprocess.run(cmd,check=True)
def require(tool):
    if not shutil.which(tool):raise RuntimeError(f'Missing executable: {tool}')
def run_job(args):
    cfg=load(args.project)
    backend_nodes=[n for n in cfg.get('components',[]) if n.get('geometry_backend')=='sculta']
    command=None
    if backend_nodes:
        if not args.sculta_runtime:raise ValueError('Sculta component requires --sculta-runtime PATH')
        from .sculta import verify_runtime
        command=verify_runtime(args.sculta_runtime)
    # Fail before expensive native rendering if selected post-processing cannot run.
    if cfg['denoise']=='oidn' and not args.oidn:raise ValueError('OIDN mode requires --oidn /path/to/oidnDenoise')
    if args.oidn and cfg['denoise'] in ('native','off','nlmeans'):raise ValueError('OIDN is incompatible with selected denoise mode')
    if args.oidn:require(args.oidn)
    out=pathlib.Path(args.output).resolve();out.mkdir(parents=True,exist_ok=True)
    job=out/'job.json';fp=fingerprint(cfg)
    if job.exists():
        if json.loads(job.read_text())['fingerprint']!=fp:raise RuntimeError('Existing output belongs to a different job; choose another output directory.')
    elif any(out.iterdir()):raise RuntimeError('Output folder is not empty. Choose a new directory.')
    require(args.blender);require(args.ffmpeg);require(args.ffprobe)
    job.write_text(json.dumps({'fingerprint':fp,'config':cfg},indent=2))
    frozen=out/'project.json';frozen.write_text(json.dumps(cfg,indent=2))
    log=out/'pipeline.log';t=time.monotonic();scene=out/'scene.blend'
    if not scene.exists() or not (out/'scene_validation.json').exists():
        if backend_nodes:
            from .sculta import pipe_spec, export_geometry
            for n in backend_nodes:
                export_geometry(command,pipe_spec(n['parameters']),out/'sculta'/n['id'])
        print('Building Blender scene...',flush=True)
        run_cmd([args.blender,'-b','-t',str(args.threads),'--python-exit-code','1','--python',str(ROOT/'scripts'/('build_assembly_scene.py' if cfg['scene']=='assembly' else 'build_scene.py')),'--',str(frozen),str(out)],log)
        if not scene.exists():raise RuntimeError('No scene produced')
    frames=out/'raw_frames';frames.mkdir(exist_ok=True);missing=check_sequence(frames,cfg)
    if missing:
        print(f'Rendering {len(missing)} missing/invalid native frames...',flush=True)
        for start in range(0,len(missing),args.chunk):
            batch=missing[start:start+args.chunk]
            run_cmd([args.blender,'-b',str(scene),'-t',str(args.threads),'--python-exit-code','1','--python',str(ROOT/'scripts/render_frames.py'),'--',str(frames),json.dumps(batch)],log)
            print(f'Rendered through batch ending at frame {batch[-1]}',flush=True)
    if check_sequence(frames,cfg):raise RuntimeError('Raw sequence validation failed')
    use=frames
    if cfg['denoise']=='nlmeans':
        if args.oidn:raise ValueError('Choose either nlmeans or OIDN, not both')
        from .postprocess import nlmeans_sequence
        use=out/'denoised_frames';nlmeans_sequence(frames,use,cfg,args.ffmpeg,args.threads,log)
    if args.oidn:
        if cfg['denoise']=='native':raise ValueError('Do not apply standalone LDR denoising after native denoising')
        if cfg['denoise']=='off':raise ValueError('Project has denoise disabled')
        require(args.oidn)
        from .denoise_frames import denoise
        use=out/'denoised_frames';use.mkdir(exist_ok=True)
        for i in range(1,cfg['frames']+1):
            name=f'frame_{i:06d}.png';denoise(frames/name,use/name,args.oidn,threads=args.threads)
        if check_sequence(use,cfg):raise RuntimeError('Denoised sequence invalid')
    dest=out/'video.mp4';tmp=out/'video.tmp.mp4'
    print('Encoding and validating...',flush=True)
    run_cmd([args.ffmpeg,'-v','error','-y','-framerate',str(cfg['fps']),'-start_number','1','-i',str(use/'frame_%06d.png'),'-frames:v',str(cfg['frames']),'-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(tmp)],log)
    video=validate_video(tmp,cfg,args.ffprobe,args.ffmpeg);tmp.replace(dest)
    report={'status':'pass','video':video,'native_frames':cfg['frames'],'selected_frames':use.name,'denoise_method':'ffmpeg_nlmeans' if cfg['denoise']=='nlmeans' else ('external_oidn' if args.oidn else ('native' if cfg['denoise']=='native' else 'none')),'elapsed_seconds_this_run':round(time.monotonic()-t,2),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'scene_checks':json.loads((out/'scene_validation.json').read_text()),'limitations':['Not certified CAD, CFD or collision simulation.','File verification is not visual quality certification.']}
    (out/'qa_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
def main(argv=None):
    parser=argparse.ArgumentParser(prog='engineering-studio')
    sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('run');p.add_argument('project');p.add_argument('--output',required=True);p.add_argument('--blender',default='blender');p.add_argument('--ffmpeg',default='ffmpeg');p.add_argument('--ffprobe',default='ffprobe');p.add_argument('--threads',type=int,default=4);p.add_argument('--chunk',type=int,default=24);p.add_argument('--oidn',default=None);p.add_argument('--sculta-runtime',default=None)
    p=sub.add_parser('validate');p.add_argument('project')
    p=sub.add_parser('assets');a=p.add_subparsers(dest='asset_command',required=True)
    a.add_parser('list')
    for cmd in ('inspect','export'):
        q=a.add_parser(cmd);q.add_argument('asset_id');q.add_argument('--diameter',type=float);q.add_argument('--length',type=float);q.add_argument('--count',type=int)
        if cmd=='export':q.add_argument('--output',required=True)
    args=parser.parse_args(argv)
    try:
        if args.command=='validate':print(json.dumps(load(args.project),indent=2))
        elif args.command=='assets':
            from .asset_catalog import CATALOG
            from .asset_cli import inspect_asset,export_obj
            if args.asset_command=='list':print(json.dumps([a.metadata() for a in CATALOG.values()],indent=2))
            else:
                params={k:getattr(args,k) for k in ('diameter','length','count') if getattr(args,k) is not None}
                if args.asset_id not in CATALOG:raise ValueError('Unknown asset '+args.asset_id)
                result=inspect_asset(args.asset_id,params) if args.asset_command=='inspect' else export_obj(args.asset_id,params,args.output)
                print(json.dumps(result,indent=2))
        else:
            if args.threads<=0 or args.chunk<=0:raise ValueError('Positive threads / chunk required')
            run_job(args)
    except (ValueError,RuntimeError,OSError,subprocess.CalledProcessError) as e:
        parser.exit(1,f'Error: {e}\n')
