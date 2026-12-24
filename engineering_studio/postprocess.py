"""Reuse FFmpeg's spatial NLM filter; no temporal mixing or synthesized frames."""
from pathlib import Path
import subprocess,tempfile
from .qa import check_sequence

NLM_FILTER='nlmeans=s=4:p=7:r=11'

def nlmeans_sequence(source,dest,cfg,ffmpeg='ffmpeg',threads=4,log=None):
    source=Path(source);dest=Path(dest)
    if check_sequence(source,cfg):raise ValueError('Invalid raw sequence')
    dest.mkdir(parents=True,exist_ok=True)
    # Always re-process to avoid stale denoised output after interrupted or changed render.
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        temp=Path(temp)
        cmd=[ffmpeg,'-v','error','-y','-filter_threads',str(threads),'-framerate',str(cfg['fps']),'-start_number','1',
             '-i',str(source/'frame_%06d.png'),'-vf',NLM_FILTER,'-frames:v',str(cfg['frames']),
             '-threads','2','-start_number','1',str(temp/'frame_%06d.png')]
        if log:
            with open(log,'a') as f:
                f.write('\nCOMMAND '+repr(cmd)+'\n');f.flush();subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,check=True)
        else:subprocess.run(cmd,check=True)
        if check_sequence(temp,cfg):raise RuntimeError('FFmpeg denoise output invalid')
        for i in range(1,cfg['frames']+1):
            name=f'frame_{i:06d}.png';(temp/name).replace(dest/name)
    return dest
