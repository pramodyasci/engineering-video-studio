import copy,json,math,tempfile,unittest
from pathlib import Path
from engineering_studio.config import validate
from engineering_studio.shots import validate_shots,active_shot
from engineering_studio.sculta import pipe_spec,flange_spec,verify_runtime,export_geometry,validate_observation
ROOT=Path(__file__).resolve().parents[1]

class HybridTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg=json.loads((ROOT/'projects/gearbox_directed_hybrid_preview.json').read_text())
    def test_project_and_shots(self):
        validate(copy.deepcopy(self.cfg))
        shots=self.cfg['shots']
        self.assertEqual(active_shot(shots,1)['id'],'establish')
        self.assertEqual(active_shot(shots,16)['id'],'establish')
        self.assertEqual(active_shot(shots,17)['id'],'bearing_detail')
        self.assertEqual(active_shot(shots,48)['id'],'separation')
    def test_invalid_shots(self):
        for k,v in [('start',2),('end',17),('visible',['typo']),('lens_mm','55'),('move','hold'),('end_position',[1,2,3])]:
            cfg=copy.deepcopy(self.cfg);cfg['shots'][0][k]=v
            with self.assertRaises(ValueError):validate(cfg)
        cfg=copy.deepcopy(self.cfg);cfg['cinematic']['arc_degrees']=1
        with self.assertRaises(ValueError):validate(cfg)
    def test_backend_restriction(self):
        cfg=copy.deepcopy(self.cfg);cfg['components'][0]['geometry_backend']='sculta'
        with self.assertRaises(ValueError):validate(cfg)
        for bad in (-1,math.nan,True,'1'):
            with self.assertRaises(ValueError):pipe_spec({'diameter':bad})
    def test_runtime_missing(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError):verify_runtime(td)
    def test_strict_reject(self):
        _,part,d,g,v=flange_spec()
        with self.assertRaises(ValueError):validate_observation({'ok':True,'boolean_approximate':True},part,d,g,v)
    @unittest.skipUnless((ROOT/'tools/sculta-v0.4.8/wasm/sculta.wasm').exists(),'Optional pinned Sculta runtime absent')
    def test_real_sculta_export(self):
        cmd=verify_runtime(ROOT/'tools/sculta-v0.4.8')
        with tempfile.TemporaryDirectory() as td:
            for spec in (flange_spec(),pipe_spec({'diameter':1.72,'length':.72})):
                p,r=export_geometry(cmd,spec,td,preview=True)
                self.assertGreater(p.stat().st_size,1000)
                self.assertTrue(r['strict'])
                self.assertAlmostEqual(r['expected_polygonal_volume_mm3']/r['volume_mm3'],1,places=6)
