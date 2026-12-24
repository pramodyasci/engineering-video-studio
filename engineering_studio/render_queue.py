"""Sequential local render queue atop the verified job-local native/selected frame receipts."""
import argparse,json,re
from pathlib import Path
from .production import atomic_json,sha_file
from .config import load

def load_queue(manifest):
    p=Path(manifest).resolve();value=json.loads(p.read_text())
    if not isinstance(value,dict) or set(value)!={'schema_version','jobs'} or value['schema_version']!=1 or not isinstance(value['jobs'],list) or not 1<=len(value['jobs'])<=100:
        raise ValueError('Invalid queue manifest schema')
    jobs=[];seen=set()
    for job in value['jobs']:
        if not isinstance(job,dict) or set(job)!={'id','project'} or not isinstance(job['id'],str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,50}',job['id']) or job['id'] in seen or not isinstance(job['project'],str):
            raise ValueError('Invalid/duplicate queue job ID or project')
        seen.add(job['id']);source=(p.parent/job['project']).resolve();cfg=load(source)
        if not cfg.get('production'):raise ValueError('Queue requires production jobs with frame receipts')
        jobs.append({'id':job['id'],'project':source,'denoise':cfg['denoise']})
    return jobs

def run_queue(args,runner=None):
    from .cli import run_job
    runner=runner or run_job
    jobs=load_queue(args.manifest)
    root=Path(args.output).resolve();root.mkdir(parents=True,exist_ok=True);state_path=root/'queue_state.json'
    identity=sha_file(Path(args.manifest))
    if state_path.exists():
        saved=json.loads(state_path.read_text())
        if saved.get('manifest_sha256')!=identity:raise ValueError('Queue manifest changed; use a new output directory')
    state={'manifest_sha256':identity,'jobs':{j['id']:{'status':'pending'} for j in jobs}}
    atomic_json(state_path,state)
    for job in jobs:
        slot=state['jobs'][job['id']];slot['status']='running';atomic_json(state_path,state)
        settings=vars(args).copy();settings.update(project=str(job['project']),output=str(root/job['id']))
        if job['denoise'] not in ('oidn','hdr_oidn','external_optional'):settings['oidn']=None
        try:
            runner(argparse.Namespace(**settings))
        except Exception:
            slot['status']='failed';atomic_json(state_path,state);raise
        slot['status']='verified';atomic_json(state_path,state)
    return state
