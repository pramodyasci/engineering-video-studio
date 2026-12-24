import copy,json,shutil,subprocess,tempfile,unittest
from pathlib import Path
from engineering_studio.config import load,validate
from engineering_studio.qa import check_sequence
from engineering_studio.postprocess import nlmeans_sequence
ROOT=Path(__file__).resolve().parents[1]
class CinematicTests(unittest.TestCase):
    def test_profiles(self):
        for suffix,dimensions in [('preview',(480,270)),('1080p',(1920,1080)),('4k',(3840,2160))]:
            cfg=load(ROOT/f'projects/gearbox_cinematic_{suffix}.json')
            self.assertEqual((cfg['width'],cfg['height']),dimensions)
            self.assertEqual(cfg['denoise'],'nlmeans' if suffix=='preview' else 'oidn')
    def test_invalid_cinematic(self):
        cfg=json.loads((ROOT/'projects/gearbox_cinematic_preview.json').read_text())
        for k,v in [('arc_degrees',91),('seed',True),('animated_seed',0),('indirect_clamp',-1),('motion_blur',1.1),('machined_finish','yes')]:
            c=copy.deepcopy(cfg);c['cinematic'][k]=v
            with self.assertRaises(ValueError):validate(c)
    @unittest.skipUnless(shutil.which('ffmpeg'),'FFmpeg unavailable')
    def test_nlmeans_roundtrip(self):
        cfg={'width':64,'height':48,'frames':3,'fps':12}
        with tempfile.TemporaryDirectory() as td:
            src=Path(td)/'raw';src.mkdir();dst=Path(td)/'processed'
            subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','testsrc2=size=64x48:rate=12','-frames:v','3','-threads','1',str(src/'frame_%06d.png')],check=True)
            nlmeans_sequence(src,dst,cfg,threads=1)
            self.assertEqual(check_sequence(dst,cfg),[])
            (src/'frame_000002.png').unlink()
            with self.assertRaises(ValueError):nlmeans_sequence(src,dst,cfg)
    def test_pfm_roundtrip(self):
        try:
            import numpy as np
            from engineering_studio.denoise_frames import write_pfm,read_pfm
        except ImportError:self.skipTest('Optional numpy/Pillow unavailable')
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'test.pfm';a=np.arange(18,dtype=np.float32).reshape(2,3,3)/18
            write_pfm(p,a);np.testing.assert_allclose(read_pfm(p),a)
