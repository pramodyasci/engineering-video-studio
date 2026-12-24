"""Native Cycles guide passes -> existing OIDN CPU CLI -> Blender scene-color PNG."""
import bpy
import numpy as np
import pathlib
import subprocess
import time
from engineering_studio.pfm import write_pfm,read_pfm

def setup_guides(scene,folder):
    if scene.render.engine!='CYCLES':raise ValueError("HDR guides require Cycles")
    scene.cycles.use_denoising=False
    view=scene.view_layers[0]
    if not hasattr(view.cycles,'denoising_store_passes'):raise RuntimeError("Cycles denoising guide passes unavailable")
    view.cycles.denoising_store_passes=True
    scene.use_nodes=True
    tree=scene.node_tree;tree.nodes.clear()
    rl=tree.nodes.new("CompositorNodeRLayers")
    rl.layer=view.name
    comp=tree.nodes.new("CompositorNodeComposite")
    tree.links.new(rl.outputs['Image'],comp.inputs['Image'])
    output=tree.nodes.new("CompositorNodeOutputFile")
    output.base_path=str(folder);output.format.file_format='OPEN_EXR';output.format.color_mode='RGB';output.format.color_depth='32'
    output.file_slots.clear()
    for key,socket in (('color_','Image'),('alb_','Denoising Albedo'),('nrm_','Denoising Normal')):
        if socket not in rl.outputs or not rl.outputs[socket].enabled:raise RuntimeError("Missing Cycles guide: "+socket)
        output.file_slots.new(key)
        tree.links.new(rl.outputs[socket],output.inputs[key])

def load_exr(path,noncolor=False):
    im=bpy.data.images.load(str(path),check_existing=False)
    try:
        im.colorspace_settings.name='Non-Color' if noncolor else 'Linear Rec.709'
        w,h=im.size
        a=np.empty(w*h*4,dtype=np.float32)
        im.pixels.foreach_get(a)
        a=np.flipud(a.reshape(h,w,4)[:,:,:3]).copy()
        if not np.isfinite(a).all():raise ValueError("Nonfinite HDR guide")
        return a
    finally:bpy.data.images.remove(im)

def save_linear_png(a,path,scene):
    h,w,_=a.shape
    im=bpy.data.images.new('OIDN linear result',width=w,height=h,alpha=True,float_buffer=True)
    try:
        im.colorspace_settings.name='Linear Rec.709'
        rgba=np.ones((h,w,4),dtype=np.float32);rgba[:,:,:3]=np.flipud(a)
        im.pixels.foreach_set(rgba.ravel());im.update()
        im.save_render(str(path),scene=scene)
    finally:bpy.data.images.remove(im)

def denoise_guided(scene,folder,frame,dest,exe,threads):
    """Read actual EXR outputs, preserve HDR, and only apply AgX after CPU OIDN."""
    folder=pathlib.Path(folder);dest=pathlib.Path(dest)
    exrs=[folder/(prefix+f'{frame:04d}.exr') for prefix in ('color_','alb_','nrm_')]
    if not all(p.is_file() for p in exrs):raise RuntimeError("Incomplete Cycles guide outputs")
    start=time.monotonic()
    c,a,n=[load_exr(p,i>0) for i,p in enumerate(exrs)]
    expected=(scene.render.resolution_y,scene.render.resolution_x,3)
    if any(v.shape!=expected for v in (c,a,n)):raise ValueError("Unexpected guide resolution")
    stats={'color_min':float(c.min()),'color_max':float(c.max()),'albedo_min':float(a.min()),'albedo_max':float(a.max()),
           'normal_min':float(n.min()),'normal_max':float(n.max())}
    stats['albedo_out_of_range_fraction']=float(np.mean((a<0)|(a>1)))
    if stats['color_min']<-.01 or stats['normal_min']<-1.01 or stats['normal_max']>1.01:
        raise ValueError("HDR guide out of expected range: "+str(stats))
    inputs=[folder/name for name in ('color.pfm','albedo.pfm','normal.pfm')]
    output=folder/'oidn_out.pfm'
    for path,arr in zip(inputs,(np.maximum(c,0),np.clip(a,0,1),np.clip(n,-1,1))):write_pfm(path,arr)
    subprocess.run([str(exe),'--device','cpu','--hdr',str(inputs[0]),'--alb',str(inputs[1]),'--nrm',str(inputs[2]),
                    '--output',str(output),'--threads',str(threads),'--quality','high','--verbose','0'],check=True)
    b=read_pfm(output)
    if b.shape!=c.shape or not np.isfinite(b).all():raise ValueError("Invalid OIDN HDR result")
    dest.parent.mkdir(parents=True,exist_ok=True)
    tmp=dest.with_name('.'+dest.name)
    save_linear_png(np.maximum(b,0),tmp,scene)
    if not tmp.is_file():raise RuntimeError("No OIDN guided PNG")
    tmp.replace(dest)
    stats.update(seconds=round(time.monotonic()-start,3),linear_output_max=float(b.max()),
                 filter='OIDN RT HDR with Cycles albedo and normal; noisy guides; AgX after denoise')
    for p in (*exrs,*inputs,output):p.unlink()
    return stats
