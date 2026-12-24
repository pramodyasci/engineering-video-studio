import bpy,sys,pathlib,time,json,resource
p=pathlib.Path(sys.argv[sys.argv.index('--')+1]);s=bpy.context.scene
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.cycles.device='CPU';s.cycles.use_denoising=False;s.cycles.use_animated_seed=False;s.cycles.use_adaptive_sampling=True
s.render.use_motion_blur=False;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
r=[]
for name,frame,n,threshold,fast in [('baseline32',18,32,.035,False),('cpu6_first',18,6,.10,True),('cpu6_next',19,6,.10,True),('cpu10',18,10,.08,True)]:
    s.frame_set(frame);s.cycles.samples=n;s.cycles.adaptive_threshold=threshold;s.cycles.adaptive_min_samples=2 if fast else min(16,n)
    s.cycles.max_bounces=4 if fast else 8;s.cycles.diffuse_bounces=1 if fast else 3;s.cycles.glossy_bounces=2 if fast else 4;s.cycles.transmission_bounces=2 if fast else 4
    s.render.use_persistent_data=fast
    t=time.monotonic();s.render.filepath=str(p/(name+'.png'));bpy.ops.render.render(write_still=True);r.append(dict(name=name,frame=frame,samples=n,seconds=time.monotonic()-t,peak_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024))
    (p/'timings.json').write_text(json.dumps(r,indent=2));print('BENCH',r[-1],flush=True)
