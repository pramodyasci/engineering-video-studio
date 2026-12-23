import unittest,copy,json,math
from pathlib import Path
from engineering_studio.config import load,validate
from engineering_studio.assembly import order_nodes,gear_reference,separation_at,expected_motion
ROOT=Path(__file__).resolve().parents[1]
class AssemblyTests(unittest.TestCase):
 def setUp(self):self.cfg=json.loads((ROOT/'projects/gearbox_assembly.json').read_text());self.by={n['id']:n for n in self.cfg['components']}
 def test_schema_and_legacy(self):
  self.assertEqual(load(ROOT/'projects/gearbox_assembly.json')['schema_version'],2)
  self.assertEqual(load(ROOT/'projects/impeller.json')['schema_version'],1)
 def test_ratio_and_pitch(self):
  g=gear_reference(self.by['input_gear'],self.by['output_gear'])
  self.assertEqual(g['ratio'],-2);self.assertAlmostEqual(g['module'],.08);self.assertAlmostEqual(g['center_distance'],1.44)
  n=copy.deepcopy(self.by['output_gear']);n['location'][0]+=.05
  with self.assertRaises(ValueError):gear_reference(self.by['input_gear'],n)
 def test_order_and_cycle(self):
  ordered=order_nodes(self.cfg['components']);ids=[n['id'] for n in ordered]
  self.assertLess(ids.index('driver_shaft'),ids.index('input_gear'));self.assertLess(ids.index('input_gear'),ids.index('output_gear'))
  self.by['driver_shaft']['parent']='output_shaft'
  with self.assertRaises(ValueError):order_nodes(self.cfg['components'])
 def test_timing_and_return(self):
  n={'separation':{'offset':[0,0,2],'start':.4,'end':.6,'return_start':.7,'return_end':1}}
  for t,v in [(0,0),(.5,1),(.65,2),(1,0)]:self.assertAlmostEqual(separation_at(n,t)[2],v)
 def test_motion_reference(self):
  for u in [0,.1,.48,.6,1]:
   known={}
   for n in order_nodes(self.cfg['components']):known[n['id']]=expected_motion(n,u,self.cfg['motion_end'],known,self.by)
   self.assertAlmostEqual(known['output_gear'][0],math.pi/12-2*known['input_gear'][0])
  n={'motion':{'kind':'screw','turns':2,'lead':-.2}}
  self.assertAlmostEqual(expected_motion(n,1,.5,{}, {})[1][2],-.4)
 def test_reject_bad_schema(self):
  for k,v in [('motion_end',0),('frames',0),('allow_overlap',[['bad','input_gear']])]:
   c=copy.deepcopy(self.cfg);c[k]=v
   with self.assertRaises(ValueError):validate(c)
  c=copy.deepcopy(self.cfg);c['components'][0]['motion']['bad']=True
  with self.assertRaises(ValueError):validate(c)
class OptionalCadTests(unittest.TestCase):
 def test_native_cad_joints(self):
  try:from build123d import Box,Location
  except ImportError:self.skipTest('Optional build123d not installed')
  from engineering_studio.cad_joints import place_cad_part
  a=Box(1,1,1);b=Box(.5,.5,.5)
  x=place_cad_part(a,b,'revolute',30);self.assertAlmostEqual(x.orientation.Z,30,6)
  c=Box(.5,.5,.5);x=place_cad_part(a,c,'prismatic',1.5);self.assertAlmostEqual(x.position.Z,1.5,6)
  d=Box(.5,.5,.5);x=place_cad_part(a,d,'fixed',base_location=Location((0,0,2)));self.assertAlmostEqual(x.position.Z,2,6)
