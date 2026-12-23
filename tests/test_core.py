import unittest,math,copy,json,tempfile,struct,zlib
from pathlib import Path
from engineering_studio.kinematics import *
from engineering_studio.effects_math import *
from engineering_studio.config import load,validate
from engineering_studio.qa import png_valid
ROOT=Path(__file__).resolve().parents[1]
class TestCore(unittest.TestCase):
 def test_slider_crank(self):
  for i in range(1001):
   a,b,p=slider_crank(i*math.tau/1000,.62,2.65)
   self.assertAlmostEqual(math.dist(a,b),2.65,10);self.assertAlmostEqual(math.dist((0,0),a),.62,10);self.assertEqual(b[1],0)
 def test_four_bar(self):
  for i in range(1001):
   a,b,p=four_bar(i*math.tau/1000,.5,2,1.6,2.5);self.assertAlmostEqual(math.dist(a,b),2,10);self.assertAlmostEqual(math.dist((2.5,0),b),1.6,10)
 def test_gear_screw(self):
  self.assertAlmostEqual(gear_angle(math.tau,20,40),-math.pi);self.assertAlmostEqual(screw_travel(math.tau,.7),.7)
  self.assertEqual(explode_position((1,2,3),(2,3,4),1),(3,5,7))
 def test_effects(self):
  f=FlowTravel()
  for i in range(1001):
   x=7*i/1000;self.assertAlmostEqual(math.pi*radius(x)**2*mean_speed(x,f.Q),f.Q,10)
   a=f.xyz(f.t[-1]*i/1001,.8,i);self.assertLess(math.hypot(a[1],a[2]),radius(a[0]))
  self.assertAlmostEqual(rod_temperature(0,5),20);self.assertLess(rod_temperature(.5,5),rod_temperature(.5,0));self.assertEqual(ballistic((0,0,0),(1,0,0),1),(1.,0.,-4.905))
 def test_config(self):
  c=load(ROOT/'projects/impeller.json')
  for k,v in [('width',17),('frames',0),('lighting','bad'),('rotation_turns',float('nan')),('show_tracers',1),('camera_orbit',[0,2])]:
   bad=copy.deepcopy(c);bad[k]=v
   with self.assertRaises(ValueError):validate(bad)
 def test_png(self):
  def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
  b=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',2,2,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b'\x00'+b'\x00'*6+b'\x00'+b'\x00'*6))+chunk(b'IEND',b'')
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'x.png';p.write_bytes(b);self.assertTrue(png_valid(p,2,2));self.assertFalse(png_valid(p,4,2));p.write_bytes(b[:-1]);self.assertFalse(png_valid(p,2,2))
if __name__=='__main__':unittest.main()
