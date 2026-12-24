"""Portable CPU post-tonemap OIDN fallback for PNG stills/sequences.
Requires Pillow, numpy and a compatible official oidnDenoise executable.
For final production, prefer native HDR (linear) denoising with albedo/normal guides.
Independent per-frame denoising may cause temporal flicker; inspect motion."""
import pathlib,subprocess,argparse,tempfile
import numpy as np
from PIL import Image

from .pfm import write_pfm,read_pfm

def denoise(src,dest,exe,threads=4):
    im=Image.open(src).convert('RGB');a=np.asarray(im,dtype=np.float32)/255
    with tempfile.TemporaryDirectory() as tmp:
        inp=pathlib.Path(tmp)/'in.pfm';out=pathlib.Path(tmp)/'out.pfm'
        write_pfm(inp,a)
        subprocess.run([exe,'--device','cpu','--ldr',str(inp),'--srgb','--output',str(out),'--threads',str(threads),'--quality','high','--verbose','0'],check=True)
        b=read_pfm(out)
        if b.shape!=a.shape or not np.isfinite(b).all():raise ValueError('Invalid OIDN output')
        dest.parent.mkdir(parents=True,exist_ok=True);Image.fromarray((np.clip(b,0,1)*255+.5).astype(np.uint8)).save(dest)
    return float(np.mean(np.abs(a-b)))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('input',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--oidn',required=True)
 a=p.parse_args()
 if a.input.is_dir():
    files=sorted(a.input.glob('*.png'));assert files,'No frames'
    for f in files:print(f.name,denoise(f,a.output/f.name,a.oidn),flush=True)
 else:print('Mean absolute correction:',denoise(a.input,a.output,a.oidn))

def denoise_cached(src,dest,exe,threads,cfg,fingerprint):
    """Atomic selected-frame production receipt; report whether already valid."""
    import time
    from .production import ldr_receipt_valid,sha_file,atomic_json
    from .qa import png_valid
    src,dest=pathlib.Path(src),pathlib.Path(dest)
    if ldr_receipt_valid(src,dest,cfg,fingerprint):return True
    start=time.monotonic()
    tmp=dest.with_name('.'+dest.name)
    denoise(src,tmp,exe,threads)
    if not png_valid(tmp,cfg['width'],cfg['height']):raise ValueError('Invalid denoised PNG')
    tmp.replace(dest)
    atomic_json(dest.with_suffix('.json'),{'fingerprint':fingerprint,'raw_sha256':sha_file(src),
                'selected_sha256':sha_file(dest),'seconds':round(time.monotonic()-start,3),
                'filter':'OIDN RT LDR sRGB'})
    return False
