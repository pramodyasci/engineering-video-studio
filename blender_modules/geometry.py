"""Parametric mesh primitives with bevels; dimensions in scene units."""
import bpy
from math import pi, sin, cos
def finish(o,name,m,b=.025):
 o.name=name;o.data.materials.append(m)
 if b:
  mod=o.modifiers.new('Precision edge bevel','BEVEL');mod.width=b;mod.segments=3
  o.modifiers.new('Area weighted normals','WEIGHTED_NORMAL')
 return o
def cylinder(name,z,r,h,m,n=96,b=.025,x=0,y=0):
 bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h,location=(x,y,z));o=bpy.context.object
 for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
 return finish(o,name,m,b)
def ring(name,z,outer,inner,h,m,n=128,b=.018):
 verts=[(r*cos(2*pi*i/n),r*sin(2*pi*i/n),z+dz) for dz,r in [(-h/2,outer),(-h/2,inner),(h/2,outer),(h/2,inner)] for i in range(n)]
 faces=[]
 for i in range(n):
  j=(i+1)%n;faces.extend([(i,j,2*n+j,2*n+i),(n+j,n+i,3*n+i,3*n+j),(2*n+i,2*n+j,3*n+j,3*n+i),(j,i,n+i,n+j)])
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(o)
 for p in mesh.polygons:p.use_smooth=p.index%4<2
 return finish(o,name,m,b)
def box(name,loc,dim,m,b=.025):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return finish(o,name,m,b)
