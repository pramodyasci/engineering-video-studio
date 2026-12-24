import importlib.util,math,tempfile,unittest
from pathlib import Path
from engineering_studio.kinematics import planetary_speeds,cam_lift,belt_speed,chain_speed,differential_speeds

class MotionMathTests(unittest.TestCase):
    def test_planetary_willis(self):
        r=planetary_speeds(24,72,sun=120,ring=0)
        self.assertEqual(r['carrier'],30)
        self.assertAlmostEqual(24*(r['sun']-r['carrier'])+72*(r['ring']-r['carrier']),0)
        self.assertAlmostEqual(24*(r['sun']-r['carrier'])+r['planet_teeth']*(r['planet']-r['carrier']),0)
        self.assertEqual(planetary_speeds(24,72,ring=0,carrier=30)['sun'],120)
        self.assertEqual(planetary_speeds(24,72,sun=120,carrier=30)['ring'],0)
        with self.assertRaises(ValueError):planetary_speeds(24,71,sun=1,ring=0)
    def test_cam_boundaries(self):
        pi=math.pi
        for angle,y in [(0,0),(pi/4,1),(pi/2,2),(pi,2),(5*pi/4,1),(3*pi/2,0),(2*pi,0)]:
            value,_=cam_lift(angle,2,pi/2,pi/2,pi/2);self.assertAlmostEqual(value,y)
        for angle in (0,pi/2,pi,3*pi/2):
            self.assertAlmostEqual(cam_lift(angle,2,pi/2,pi/2,pi/2)[1],0,places=7)
        with self.assertRaises(ValueError):cam_lift(0,2,pi,pi,pi)
    def test_belt_chain_differential(self):
        self.assertEqual(belt_speed(60,2,4),30)
        self.assertEqual(belt_speed(60,2,4,True),-30)
        self.assertEqual(chain_speed(60,12,24),30)
        self.assertEqual(differential_speeds(carrier=30,left=10)['right'],50)
        self.assertEqual(differential_speeds(left=10,right=50)['carrier'],30)
        with self.assertRaises(ValueError):chain_speed(60,True,24)
        with self.assertRaises(ValueError):belt_speed(60,0,24)

@unittest.skipUnless(importlib.util.find_spec('cadquery'),'Optional CadQuery not installed')
class StepTests(unittest.TestCase):
    def test_original_step_sleeve(self):
        import cadquery as cq
        from engineering_studio.cad_step import inspect_step,export_step_mesh
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);f=p/'sleeve.step'
            cq.exporters.export(cq.Workplane('XY').circle(20).circle(12).extrude(50),str(f))
            r=inspect_step(f)
            self.assertTrue(r['brep_valid'])
            self.assertAlmostEqual(r['brep_volume_mm3'],math.pi*(20**2-12**2)*50,places=7)
            r=export_step_mesh(f,p/'sleeve.obj',100,.03)
            self.assertTrue(r['mesh']['closed_manifold'])
            self.assertLess(r['volume_relative_error'],.01)
            self.assertLess(r['max_sampled_bound_error_mm'],.06)
            with self.assertRaises(ValueError):export_step_mesh(f,p/'bad.obj',0)
            with self.assertRaises(ValueError):export_step_mesh(f,p/'sleeve.obj',100)
