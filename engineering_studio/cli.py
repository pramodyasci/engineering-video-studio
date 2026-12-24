"""One-command pipeline with job fingerprints, resumable render and validation."""
import argparse,hashlib,json,pathlib,shutil,subprocess,sys,time
from .config import load
from .qa import check_sequence,validate_video
ROOT=pathlib.Path(__file__).resolve().parents[1]
def fingerprint(cfg,environment=None):
    h=hashlib.sha256(json.dumps(cfg,sort_keys=True).encode())
    if environment is not None:h.update(json.dumps(environment,sort_keys=True).encode())
    for folder in ('engineering_studio','blender_modules','scripts','assets'):
        for p in sorted((ROOT/folder).rglob('*')):
            if p.is_file() and ('__pycache__' not in p.parts) and p.suffix not in ('.pyc',):
                h.update(str(p.relative_to(ROOT)).encode());h.update(p.read_bytes())
    return h.hexdigest()
def run_cmd(cmd,log=None,timeout=None):
    if log:
        with open(log,'a',encoding='utf-8') as f:
            f.write('\nCOMMAND '+repr(cmd)+'\n');f.flush()
            subprocess.run(cmd,check=True,stdout=f,stderr=subprocess.STDOUT,timeout=timeout)
    else:subprocess.run(cmd,check=True,timeout=timeout)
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
    if cfg['denoise'] in ('oidn','hdr_oidn') and not args.oidn:raise ValueError('OIDN mode requires --oidn /path/to/oidnDenoise')
    if args.oidn and cfg['denoise'] in ('native','off','nlmeans'):raise ValueError('OIDN is incompatible with selected denoise mode')
    if args.oidn:require(args.oidn)
    production=cfg.get('production')
    environment=None;plan=None;budget=None
    require(args.blender);require(args.ffmpeg);require(args.ffprobe)
    if production:
        from .production import (render_plan,estimate_budget,atomic_json,sha_file,production_missing,
                                 measured_shot_times,overlay_filter)
        plan=render_plan(cfg);budget=estimate_budget(cfg)
        if args.max_estimated_seconds is not None and budget['estimated_render_seconds']>args.max_estimated_seconds:
            raise ValueError('Estimated native render exceeds requested budget; choose a cheaper profile or shorter duration')
        filters=subprocess.check_output([args.ffmpeg,'-hide_banner','-filters'],text=True,stderr=subprocess.STDOUT)
        for filt in ('drawtext','drawbox','blackframe','signalstats','metadata'):
            if not any(line.split()[1:2]==[filt] for line in filters.splitlines()):raise ValueError('Required FFmpeg filter unavailable: '+filt)
        environment={}
        for name,tool in [('blender',args.blender),('ffmpeg',args.ffmpeg),('ffprobe',args.ffprobe),('oidn',args.oidn)]:
            if tool:
                exe=pathlib.Path(shutil.which(tool)).resolve()
                environment[name]={'sha256':sha_file(exe),'name':exe.name}
        environment['threads']=args.threads
        if command:
            environment['sculta_node_sha256']=sha_file(command[0])
        # Fontconfig is optional on other platforms; record resolved font when available.
        if shutil.which('fc-match'):
            for family in ('DejaVu Sans','DejaVu Sans Mono'):
                font=subprocess.check_output(['fc-match','-f','%{file}',family],text=True).strip()
                if pathlib.Path(font).is_file():environment[family+'_sha256']=sha_file(font)
    elif args.max_estimated_seconds is not None or args.render_timeout_seconds is not None:
        raise ValueError('Render budgets/timeouts require a production template')
    out=pathlib.Path(args.output).resolve();out.mkdir(parents=True,exist_ok=True)
    job=out/'job.json';fp=fingerprint(cfg,environment)
    if job.exists():
        if json.loads(job.read_text())['fingerprint']!=fp:raise RuntimeError('Existing output belongs to a different job; choose another output directory.')
    elif any(out.iterdir()):raise RuntimeError('Output folder is not empty. Choose a new directory.')
    if production:atomic_json(job,{'fingerprint':fp,'config':cfg,'environment':environment})
    else:job.write_text(json.dumps({'fingerprint':fp,'config':cfg},indent=2))
    frozen=out/'project.json';frozen.write_text(json.dumps(cfg,indent=2))
    log=out/'pipeline.log';t=time.monotonic();scene=out/'scene.blend'
    validation=out/'scene_validation.json'
    if production:
        atomic_json(out/'production_report.json',{'status':'running','budget':budget,'fingerprint':fp})
        receipt=out/'scene_receipt.json'
        has_frames=any((out/'raw_frames').glob('frame_*.png'))
        if scene.exists() or validation.exists():
            try:
                saved=json.loads(receipt.read_text())
                sound=(saved['fingerprint']==fp and saved['scene_sha256']==sha_file(scene) and saved['validation_sha256']==sha_file(validation))
            except (ValueError,OSError,KeyError,TypeError):sound=False
            if not sound:
                # Rebuild only if no prior images can accidentally be mixed with a newly built scene.
                if has_frames:raise RuntimeError('Cached packed scene/validation receipt mismatch; use a new output directory')
                scene.unlink(missing_ok=True);validation.unlink(missing_ok=True)
        elif has_frames:raise RuntimeError('Cached frames lack packed scene; use a new output directory')
    if not scene.exists() or not validation.exists():
        if backend_nodes:
            from .sculta import pipe_spec, export_geometry
            for n in backend_nodes:
                export_geometry(command,pipe_spec(n['parameters']),out/'sculta'/n['id'])
        print('Building Blender scene...',flush=True)
        run_cmd([args.blender,'-b','-t',str(args.threads),'--python-exit-code','1','--python',str(ROOT/'scripts'/('build_assembly_scene.py' if cfg['scene']=='assembly' else 'build_scene.py')),'--',str(frozen),str(out)],log)
        if not scene.exists() or not validation.exists():raise RuntimeError('No complete scene produced')
        if production:atomic_json(receipt,{'fingerprint':fp,'scene_sha256':sha_file(scene),'validation_sha256':sha_file(validation)})
    if production:
        scene_checks=json.loads(validation.read_text())
        if scene_checks.get('unapproved_aabb_overlap_candidates') or scene_checks.get('annotation_header_gap',0)<.008:
            atomic_json(out/'production_report.json',{'status':'fail','reason':'Unresolved overlap or annotation framing','scene_checks':scene_checks})
            raise RuntimeError('Production scene gate failed; review scene report before rendering')
    frames=out/'raw_frames';frames.mkdir(exist_ok=True);missing=production_missing(frames,cfg,plan,fp) if production else check_sequence(frames,cfg)
    render_start=time.monotonic()
    if missing:
        print(f'Rendering {len(missing)} missing/invalid native frames...',flush=True)
        for start in range(0,len(missing),args.chunk):
            batch=missing[start:start+args.chunk]
            cmd=[args.blender,'-b',str(scene),'-t',str(args.threads),'--python-exit-code','1','--python',str(ROOT/'scripts/render_frames.py'),'--',str(frames),json.dumps(batch)]
            if production:
                context={'fingerprint':fp,'plan':plan}
                if cfg['denoise']=='hdr_oidn':context['hdr_oidn']={'exe':str(pathlib.Path(shutil.which(args.oidn)).resolve()),'threads':args.threads}
                cmd.append(json.dumps(context))
            timeout=None
            if args.render_timeout_seconds is not None:
                timeout=args.render_timeout_seconds-(time.monotonic()-render_start)
                if timeout<=0:raise RuntimeError('Native render time budget exhausted; resume same job')
            run_cmd(cmd,log,timeout=timeout)
            print(f'Rendered through batch ending at frame {batch[-1]}',flush=True)
    if (production_missing(frames,cfg,plan,fp) if production else check_sequence(frames,cfg)):raise RuntimeError('Raw sequence validation failed')
    use=frames;ldr_cached=None
    if cfg['denoise']=='nlmeans':
        if args.oidn:raise ValueError('Choose either nlmeans or OIDN, not both')
        from .postprocess import nlmeans_sequence
        use=out/'denoised_frames';nlmeans_sequence(frames,use,cfg,args.ffmpeg,args.threads,log)
    if cfg['denoise']=='hdr_oidn':
        use=out/'denoised_frames'
        if check_sequence(use,cfg):raise RuntimeError('Guided HDR sequence invalid')
    elif args.oidn:
        if cfg['denoise']=='native':raise ValueError('Do not apply standalone LDR denoising after native denoising')
        if cfg['denoise']=='off':raise ValueError('Project has denoise disabled')
        require(args.oidn)
        from .denoise_frames import denoise,denoise_cached
        use=out/'denoised_frames';use.mkdir(exist_ok=True)
        ldr_cached=0
        for i in range(1,cfg['frames']+1):
            name=f'frame_{i:06d}.png'
            if production:ldr_cached+=int(denoise_cached(frames/name,use/name,args.oidn,args.threads,cfg,fp))
            else:denoise(frames/name,use/name,args.oidn,threads=args.threads)
        if check_sequence(use,cfg):raise RuntimeError('Denoised sequence invalid')
    quality=None
    if production:
        from .quality import inspect_sequence
        quality=inspect_sequence(use,cfg,args.ffmpeg)
        quality.update(budget=budget,measured_shots=measured_shot_times(frames,plan),fingerprint=fp,
                       cached_frames=cfg['frames']-len(missing),approval='pending')
        if ldr_cached is not None:quality['cached_ldr_frames']=ldr_cached
        atomic_json(out/'production_report.json',quality)
        if quality['status']=='fail':raise RuntimeError('Production image gate failed: black frames '+str(quality['black_frames']))
    dest=out/'video.mp4';tmp=out/'video.tmp.mp4'
    print('Encoding and validating...',flush=True)
    encode=[args.ffmpeg,'-v','error','-y','-framerate',str(cfg['fps']),'-start_number','1','-i',str(use/'frame_%06d.png'),'-frames:v',str(cfg['frames'])]
    if production:encode+=['-vf',overlay_filter(cfg)]
    run_cmd(encode+['-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(tmp)],log)
    video=validate_video(tmp,cfg,args.ffprobe,args.ffmpeg);tmp.replace(dest)
    report={'status':'pass','video':video,'native_frames':cfg['frames'],'selected_frames':use.name,'denoise_method':'external_oidn_hdr_guided' if cfg['denoise']=='hdr_oidn' else ('ffmpeg_nlmeans' if cfg['denoise']=='nlmeans' else ('external_oidn' if args.oidn else ('native' if cfg['denoise']=='native' else 'none'))),'elapsed_seconds_this_run':round(time.monotonic()-t,2),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'scene_checks':json.loads((out/'scene_validation.json').read_text()),'limitations':['Not certified CAD, CFD or collision simulation.','File verification is not visual quality certification.']}
    if production:
        report['production']=quality;quality['video_sha256']=report['sha256'];quality['video_file_verified']=True
        atomic_json(out/'production_report.json',quality)
    (out/'qa_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
def main(argv=None):
    parser=argparse.ArgumentParser(prog='engineering-studio')
    sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('run');p.add_argument('project');p.add_argument('--output',required=True);p.add_argument('--blender',default='blender');p.add_argument('--ffmpeg',default='ffmpeg');p.add_argument('--ffprobe',default='ffprobe');p.add_argument('--threads',type=int,default=4);p.add_argument('--chunk',type=int,default=24);p.add_argument('--oidn',default=None);p.add_argument('--sculta-runtime',default=None);p.add_argument('--max-estimated-seconds',type=float,default=None);p.add_argument('--render-timeout-seconds',type=float,default=None)
    p=sub.add_parser('queue');p.add_argument('manifest');p.add_argument('--output',required=True);p.add_argument('--blender',default='blender');p.add_argument('--ffmpeg',default='ffmpeg');p.add_argument('--ffprobe',default='ffprobe');p.add_argument('--threads',type=int,default=4);p.add_argument('--chunk',type=int,default=24);p.add_argument('--oidn',default=None);p.add_argument('--sculta-runtime',default=None);p.add_argument('--max-estimated-seconds',type=float,default=None);p.add_argument('--render-timeout-seconds',type=float,default=None)
    p=sub.add_parser('validate');p.add_argument('project')
    p=sub.add_parser('templates');ts=p.add_subparsers(dest='template_command',required=True)
    ts.add_parser('list')
    q=ts.add_parser('create');q.add_argument('template');q.add_argument('--profile',choices=['smoke','preview','cpu1080p','1080p','4k'],default='preview');q.add_argument('--seconds',type=int);q.add_argument('--geometry',choices=['native','sculta'],default='native');q.add_argument('--denoise',choices=['off','nlmeans','oidn','hdr_oidn','native']);q.add_argument('--material-rig',choices=['steel','aluminium','bronze','rubber','mixed']);q.add_argument('--output',required=True)
    q=sub.add_parser('plan');q.add_argument('project')
    p=sub.add_parser('cad');cad=p.add_subparsers(dest='cad_command',required=True)
    q=cad.add_parser('inspect');q.add_argument('step')
    q=cad.add_parser('mesh');q.add_argument('step');q.add_argument('--output',required=True);q.add_argument('--mm-per-scene-unit',required=True,type=float);q.add_argument('--tolerance-mm',type=float,default=.03)
    p=sub.add_parser('assets');a=p.add_subparsers(dest='asset_command',required=True)
    a.add_parser('list')
    for cmd in ('inspect','export'):
        q=a.add_parser(cmd);q.add_argument('asset_id');q.add_argument('--diameter',type=float);q.add_argument('--length',type=float);q.add_argument('--count',type=int)
        if cmd=='export':q.add_argument('--output',required=True)
    args=parser.parse_args(argv)
    try:
        if args.command=='validate':print(json.dumps(load(args.project),indent=2))
        elif args.command=='templates':
            from .templates import make_template,TEMPLATES,PROFILES
            if args.template_command=='list':print(json.dumps({'templates':TEMPLATES,'profiles':list(PROFILES)},indent=2))
            else:
                cfg=make_template(args.template,args.profile,args.seconds,args.geometry,args.denoise,args.material_rig)
                dest=pathlib.Path(args.output)
                dest.parent.mkdir(parents=True,exist_ok=True)
                with dest.open('x',encoding='utf-8') as f:json.dump(cfg,f,indent=2);f.write('\n')
                print(str(dest))
        elif args.command=='plan':
            from .production import estimate_budget
            cfg=load(args.project)
            if 'production' not in cfg:raise ValueError('Expected production template')
            print(json.dumps(estimate_budget(cfg),indent=2))
        elif args.command=='cad':
            from .cad_step import inspect_step,export_step_mesh
            result=inspect_step(args.step) if args.cad_command=='inspect' else export_step_mesh(args.step,args.output,args.mm_per_scene_unit,args.tolerance_mm)
            print(json.dumps(result,indent=2))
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
            import math
            if args.threads<=0 or args.chunk<=0:raise ValueError('Positive threads / chunk required')
            if any(v is not None and (not math.isfinite(v) or v<=0) for v in (args.max_estimated_seconds,args.render_timeout_seconds)):raise ValueError('Positive finite budget required')
            if args.command=='queue':
                from .render_queue import run_queue
                print(json.dumps(run_queue(args),indent=2))
            else:run_job(args)
    except (ValueError,RuntimeError,OSError,subprocess.CalledProcessError,subprocess.TimeoutExpired) as e:
        parser.exit(1,f'Error: {e}\n')
