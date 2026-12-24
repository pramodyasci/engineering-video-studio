"""Run matched 64-sided flange and sleeve geometry + GLB export benchmarks.
No render, installation, network access or arbitrary upstream script execution.
Run sequentially on an otherwise idle machine; psutil samples process-tree RSS.
"""
from pathlib import Path
import json,subprocess,time,statistics,sys,platform
import psutil
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engineering_studio.sculta import verify_runtime,flange_spec,pipe_spec,validate_observation,glb_valid
def measure(cmd,cwd,output):
    t=time.perf_counter();peak=0
    with output.open('w') as log:
        p=subprocess.Popen(cmd,cwd=cwd,stdout=log,stderr=subprocess.STDOUT)
        me=psutil.Process(p.pid)
        while p.poll() is None:
            try:peak=max(peak,sum(x.memory_info().rss for x in [me,*me.children(recursive=True)]))
            except (psutil.NoSuchProcess,psutil.AccessDenied,ProcessLookupError):pass
            time.sleep(.005)
        if p.returncode:raise RuntimeError(f'Failed: {cmd!r}; see {output}')
    return {"wall_seconds":time.perf_counter()-t,"sampled_peak_tree_rss_mib":peak/(1024**2)}
def native_args(fixture,out,count):
    return ['blender','-b','--factory-startup','-t','4','--python-exit-code','1','--python',str(ROOT/'benchmarks/native_geometry.py'),'--',fixture,str(out),str(count)]
def extract(log):
    return json.loads(next(l[11:] for l in log.read_text().splitlines() if l.startswith('BENCH_JSON ')))
def summarize(xs,key):
    return round(statistics.median(x[key] for x in xs),6)
def main():
    out=Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=False)
    runtime=ROOT/'tools/sculta-v0.4.8';cli=verify_runtime(runtime)
    result={'hardware':{'platform':platform.platform(),'logical_cpus':psutil.cpu_count(),'ram_gib':round(psutil.virtual_memory().total/1024**3,2)},'versions':{'Sculta':'0.4.8 (WASM/Node)','Blender':subprocess.check_output(['blender','--version'],text=True).splitlines()[0]},'fixtures':{},'limits':['Cold includes process startup and GLB disk write. Warm excludes first trial, uses a fresh Sculta session or cleared Blender scene. Memory is sampled whole process-tree RSS, not incremental allocator use. Timings apply only to these two fixtures; not video speed.']}
    for spec in (flange_spec(),pipe_spec({'diameter':1.72,'length':.72})):
        code,fixture,dims,g,volume=spec;folder=out/fixture;folder.mkdir()
        script=folder/(fixture+'.sculta');script.write_text(code)
        engines={}
        for engine in ('sculta','blender'):
            cold=[]
            for i in range(5):
                d=folder/f'{engine}_cold_{i}';d.mkdir();log=d/'trial.txt'
                if engine=='sculta':
                    m=measure([*cli,'eval','--strict','--json','--pivot','origin','--out','result.glb',str(script)],d,log)
                    obs=json.loads(log.read_text().splitlines()[0]);validate_observation(obs,fixture,dims,g,volume);p=d/'result.glb'
                else:
                    m=measure(native_args(fixture,d,1),d,log);extract(log);p=d/f'{fixture}_0.glb'
                glb_valid(p);m['glb_bytes']=p.stat().st_size;cold.append(m)
            d=folder/f'{engine}_warm';d.mkdir();log=d/'trial.txt'
            cmd=[cli[0],str(ROOT/'benchmarks/sculta_warm.mjs'),str(runtime),str(script),fixture,str(d),'6'] if engine=='sculta' else native_args(fixture,d,6)
            warm_process=measure(cmd,d,log);warm=extract(log)[1:]
            for i in range(6):glb_valid(d/f'{fixture}_{i}.glb')
            engines[engine]={'cold_trials':cold,'warm_trials':warm,'warm_process':warm_process,'cold_median_seconds':summarize(cold,'wall_seconds'),'cold_median_rss_mib':summarize(cold,'sampled_peak_tree_rss_mib'),'warm_median_seconds':summarize(warm,'seconds')}
        result['fixtures'][fixture]=engines
        print(f'{fixture}: {[(k,v["cold_median_seconds"],v["warm_median_seconds"]) for k,v in engines.items()]}',flush=True)
        (out/'report.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
