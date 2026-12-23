import unittest,tempfile
from pathlib import Path
from collections import Counter
from engineering_studio.asset_catalog import CATALOG,build
from engineering_studio.asset_mesh import validate_part,bounds
from engineering_studio.asset_cli import export_obj
class AssetTests(unittest.TestCase):
 def test_catalog(self):
  self.assertEqual(Counter(a.category for a in CATALOG.values()),{'gears':10,'bearings':8,'fasteners':10,'motion':8,'hydraulic':8,'turbines':6})
 def test_all_defaults_and_resized(self):
  for name,a in CATALOG.items():
   for params in [{},{'diameter':a.diameter*1.13,'length':a.length*1.09}]:
    with self.subTest(asset=name,parameters=params):
     parts=build(name,**params)
     for p in parts:self.assertTrue(validate_part(p)['closed_manifold'])
     lo,hi=bounds(parts);self.assertTrue(all(x<y for x,y in zip(lo,hi)))
 def test_configurable_gear_and_count(self):
  a=build('spur_24',count=30);b=build('spur_24',count=20)
  self.assertGreater(len(a[0].vertices),len(b[0].vertices))
  for p in a+b:validate_part(p)
 def test_reject_invalid(self):
  for params in [{'diameter':0},{'length':float('nan')},{'count':2},{'foo':1}]:
   with self.assertRaises(ValueError):build('spur_24',**params)
  with self.assertRaises(ValueError):build('shaft',count=3)
 def test_obj(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'gear.obj';r=export_obj('spur_24',{'count':18},p)
   self.assertTrue(p.exists() and p.with_suffix('.mtl').exists() and p.with_suffix('.json').exists())
   self.assertEqual(r['status'],'passed')
   self.assertGreater(len(p.read_text().splitlines()),100)
