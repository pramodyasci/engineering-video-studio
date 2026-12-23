"""File and encoded-video validation without external Python dependencies."""
import pathlib,struct,zlib,json,subprocess
from fractions import Fraction
def png_valid(path,width,height):
    try:
        with open(path,'rb') as f:
            if f.read(8)!=b'\x89PNG\r\n\x1a\n':return False
            ihdr=False;idat=False
            while True:
                data=f.read(8)
                if len(data)!=8:return False
                size,typ=struct.unpack('>I4s',data)
                if size>100_000_000:return False
                body=f.read(size);crc=f.read(4)
                if len(body)!=size or len(crc)!=4 or zlib.crc32(typ+body)&0xffffffff!=struct.unpack('>I',crc)[0]:return False
                if typ==b'IHDR':
                    if ihdr or size!=13 or struct.unpack('>II',body[:8])!=(width,height):return False
                    ihdr=True
                elif typ==b'IDAT':idat=True
                elif typ==b'IEND':return ihdr and idat and size==0 and not f.read(1)
    except OSError:return False
def check_sequence(folder,cfg):
    p=pathlib.Path(folder);return [i for i in range(1,cfg['frames']+1) if not png_valid(p/f'frame_{i:06d}.png',cfg['width'],cfg['height'])]
def validate_video(path,cfg,ffprobe='ffprobe',ffmpeg='ffmpeg'):
    r=subprocess.run([ffprobe,'-v','error','-select_streams','v:0','-count_frames','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_read_frames,duration','-of','json',str(path)],check=True,capture_output=True,text=True)
    v=json.loads(r.stdout)['streams'][0]
    if (v['width'],v['height'],int(v['nb_read_frames']))!=(cfg['width'],cfg['height'],cfg['frames']) or Fraction(v['r_frame_rate'])!=cfg['fps']:raise ValueError('Mismatch: '+str(v))
    subprocess.run([ffmpeg,'-v','error','-xerror','-i',str(path),'-f','null','-'],check=True)
    return v
