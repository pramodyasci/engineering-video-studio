"""Shared float RGB PFM transport for external OIDN."""
import numpy as np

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
