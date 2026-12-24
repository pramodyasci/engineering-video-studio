"""Portable CPU post-tonemap OIDN fallback for PNG stills/sequences.
Requires Pillow, numpy and a compatible official oidnDenoise executable.
For final production, prefer native HDR (linear) denoising with albedo/normal guides.
Independent per-frame denoising may cause temporal flicker; inspect motion."""
import pathlib,subprocess,argparse,tempfile
import numpy as np
from PIL import Image

def write_pfm(path, rgb):
    h,w,_=rgb.shape
    with open(path,'wb') as f:
        f.write(f'PF\n{w} {h}\n-1.0\n'.encode())
        np.flipud(rgb).astype('<f4').tofile(f)
def read_pfm(path):
    with open(path,'rb') as f:
        if f.readline().strip()!=b'PF':raise ValueError('Expected RGB PFM')
        w,h=map(int,f.readline().split());scale=float(f.readline())
        a=np.fromfile(f,dtype='<f4' if scale<0 else '>f4')
    if a.size!=w*h*3 or not np.isfinite(scale) or scale==0:raise ValueError('Invalid PFM data')
    return np.flipud(a.reshape(h,w,3))*abs(scale)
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
