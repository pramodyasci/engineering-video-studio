// Persistent runtime, fresh session per geometry trial. Uses pinned Sculta's own API.
import {readFile,writeFile} from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
import {join} from 'node:path';
import {performance} from 'node:perf_hooks';
const [runtime,script,fixture,out,countString]=process.argv.slice(2);
const {loadSculta}=await import(pathToFileURL(join(runtime,'lib/index.mjs')));
const engine=await loadSculta();
const code=await readFile(script,'utf8');
const metrics=[];
for(let i=0;i<Number(countString);i++){
 const t=performance.now();
 const session=engine.createSession();
 const obs=session.eval(code,{strict:true});
 const p=obs.parts[fixture];
 if(!obs.ok||obs.boolean_approximate!==false||!p.watertight||!p.consistent_winding||p.genus!==(fixture==='flange'?5:1)||p.non_manifold_edges!==0||p.boundary_edges!==0||p.degenerate_faces!==0)throw new Error('Strict geometry failed');
 const glb=session.exportBytes('glb',{part:fixture});
 await writeFile(join(out,fixture+'_'+i+'.glb'),glb);
 session.free();
 metrics.push({seconds:(performance.now()-t)/1000,glb_bytes:glb.length,volume_mm3:p.volume,genus:p.genus,dimensions_mm:p.size});
}
console.log('BENCH_JSON '+JSON.stringify(metrics));
