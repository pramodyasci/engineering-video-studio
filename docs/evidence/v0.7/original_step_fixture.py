import cadquery as cq
from pathlib import Path
p=Path('outputs/v07_benchmark/original_sleeve.step')
s=cq.Workplane("XY").circle(20).circle(12).extrude(50).val()
cq.exporters.export(s,str(p))
s=cq.importers.importStep(str(p)).val()
print(cq.__version__,s.ShapeType(),s.isValid(),s.Volume(),s.BoundingBox().xlen,s.BoundingBox().zlen)
v,t=s.tessellate(.03,.1);print(len(v),len(t),v[0].toTuple())
