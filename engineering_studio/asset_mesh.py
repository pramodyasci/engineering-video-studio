"""Pure Python geometry primitives, all coordinates in configurable scene units.
Each mesh part is a closed orientable shell. Separate parts may intentionally touch.
"""
from dataclasses import dataclass
from math import sin,cos,tau,pi,sqrt,isfinite
from collections import Counter
from typing import Sequence

@dataclass
class Part:
    name: str
    vertices: list
    faces: list
    material: str = 'steel'
    bevel: float = .008
    smooth: bool = True
    def transformed(self,fn):
        return Part(self.name,[tuple(fn(v)) for v in self.vertices],self.faces,self.material,self.bevel,self.smooth)

def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,c):return tuple(x*c for x in a)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):return sqrt(dot(a,a))
def unit(a):
    n=norm(a)
    if n<1e-12:raise ValueError('Zero-length vector')
    return mul(a,1/n)

def polar(r,a,z=0):return (r*cos(a),r*sin(a),z)
def loop(n,r,phase=0):return [(r*cos(tau*i/n+phase),r*sin(tau*i/n+phase)) for i in range(n)]
def translate(p,xyz):return p.transformed(lambda v:add(v,xyz))
def rotate_z(p,a):return p.transformed(lambda v:(v[0]*cos(a)-v[1]*sin(a),v[0]*sin(a)+v[1]*cos(a),v[2]))
def axis_part(p,axis,origin=(0,0,0)):
    z=unit(axis);ref=(0,1,0) if abs(z[1])<.95 else (1,0,0);x=unit(cross(ref,z));y=cross(z,x)
    return p.transformed(lambda v:add(origin,add(add(mul(x,v[0]),mul(y,v[1])),mul(z,v[2]))))

def _volume(v,f):
    total=0
    for face in f:
        a=v[face[0]]
        for i in range(1,len(face)-1):total+=dot(a,cross(v[face[i]],v[face[i+1]]))/6
    return total

def orient(p):
    if _volume(p.vertices,p.faces)<0:p.faces=[tuple(reversed(f)) for f in p.faces]
    return p

def extrude(name,profile,zs,scales=None,twists=None,bore=0,material='steel',bevel=.008):
    """Extrude ordered CCW XY boundary, optionally twist/taper and bore.
    Layers must have increasing Z, matching vertex counts. Bore uses angular correspondence."""
    n=len(profile);k=len(zs);scales=scales or [1]*k;twists=twists or [0]*k
    if n<3 or k<2 or len(scales)!=k or len(twists)!=k or any(b<=a for a,b in zip(zs,zs[1:])):raise ValueError('Invalid extrusion')
    from math import atan2
    v=[]
    for z,s,t in zip(zs,scales,twists):
        v += [(s*(x*cos(t)-y*sin(t)),s*(x*sin(t)+y*cos(t)),z) for x,y in profile]
    f=[]
    for l in range(k-1):
        for i in range(n):
            j=(i+1)%n;a=l*n;b=(l+1)*n;f.append((a+i,a+j,b+j,b+i))
    if bore>0:
        if any(norm((x,y))*min(scales)<=bore for x,y in profile):raise ValueError('Bore exceeds profile')
        base=len(v)
        for z,t in [(zs[0],twists[0]),(zs[-1],twists[-1])]:
            v += [polar(bore,atan2(y,x)+t,z) for x,y in profile]
        top=(k-1)*n
        for i in range(n):
            j=(i+1)%n
            f.extend([(base+i,base+n+i,base+n+j,base+j),(i,base+i,base+j,j),(top+i,top+j,base+n+j,base+n+i)])
    else:
        f += [tuple(reversed(range(n))),tuple((k-1)*n+i for i in range(n))]
    return orient(Part(name,v,f,material,bevel))

def cylinder(name,r,h,n=64,bore=0,material='steel',bevel=.008):
    return extrude(name,loop(n,r),[-h/2,h/2],bore=bore,material=material,bevel=bevel)

def lathe(name,profile,n=64,material='steel',bevel=.008):
    """Revolve a closed non-self-intersecting radius/Z contour, positive radii only."""
    if len(profile)<3 or any(r<=0 for r,z in profile):raise ValueError('Invalid annular profile')
    v=[polar(r,tau*i/n,z) for r,z in profile for i in range(n)]
    f=[]
    for k in range(len(profile)):
        a=k*n;b=((k+1)%len(profile))*n
        for i in range(n):
            j=(i+1)%n;f.append((a+i,a+j,b+j,b+i))
    return orient(Part(name,v,f,material,bevel))

def box(name,size,material='steel',bevel=.01):
    x,y,z=[a/2 for a in size]
    return extrude(name,[(-x,-y),(x,-y),(x,y),(-x,y)],[-z,z],material=material,bevel=bevel)

def tube_path(name,points,r,inner=0,n=16,material='steel'):
    """Circular tube sweep using consistent parallel-ish per-section frame; open ends capped."""
    if len(points)<2 or not 0<=inner<r:raise ValueError('Invalid tube')
    rings=[]
    for i,p in enumerate(points):
        tangent=unit(sub(points[min(i+1,len(points)-1)],points[max(0,i-1)]))
        ref=(0,0,1) if abs(tangent[2])<.95 else (0,1,0)
        x=unit(cross(ref,tangent));y=cross(tangent,x)
        if rings and dot(x,rings[-1][1])<0:x=mul(x,-1);y=mul(y,-1)
        rings.append((p,x,y))
    v=[add(p,add(mul(x,rad*cos(tau*j/n)),mul(y,rad*sin(tau*j/n)))) for rad in ([r,inner] if inner else [r]) for p,x,y in rings for j in range(n)]
    f=[];k=len(points);off=k*n
    for l in range(k-1):
        for i in range(n):
            j=(i+1)%n;a=l*n;b=(l+1)*n
            f.append((a+i,a+j,b+j,b+i))
            if inner:f.append((off+a+i,off+b+i,off+b+j,off+a+j))
    if inner:
        for i in range(n):
            j=(i+1)%n;a=(k-1)*n
            f.extend([(i,off+i,off+j,j),(a+i,a+j,off+a+j,off+a+i)])
    else:f.extend([tuple(reversed(range(n))),tuple((k-1)*n+i for i in range(n))])
    return orient(Part(name,v,f,material,0))

def sphere(name,r,n=24,m=12,material='steel'):
    v=[(0,0,-r)]
    for i in range(1,m):
        ph=-pi/2+pi*i/m
        v.extend([polar(r*cos(ph),tau*j/n,r*sin(ph)) for j in range(n)])
    top=len(v);v.append((0,0,r));f=[]
    for j in range(n):
        k=(j+1)%n;f.append((0,1+k,1+j));a=1+(m-2)*n;f.append((a+j,a+k,top))
    for i in range(m-2):
        a=1+i*n;b=a+n
        for j in range(n):
            k=(j+1)%n;f.append((a+j,a+k,b+k,b+j))
    return orient(Part(name,v,f,material,0))

def validate_part(p):
    v,f=p.vertices,p.faces
    if len(v)<4 or not f or any(len(x)!=3 or not all(isfinite(c) for c in x) for x in v):raise ValueError(p.name+': invalid vertices')
    edges=Counter();directed=Counter()
    for face in f:
        if len(face)<3 or len(set(face))!=len(face) or any(i<0 or i>=len(v) for i in face):raise ValueError(p.name+': invalid face')
        a=v[face[0]]
        area=norm(tuple(sum(cross(sub(v[face[i]],a),sub(v[face[i+1]],a))[j] for i in range(1,len(face)-1)) for j in range(3)))
        if area<1e-12:raise ValueError(p.name+': degenerate polygon')
        for i,j in zip(face,face[1:]+face[:1]):
            if norm(sub(v[i],v[j]))<1e-10:raise ValueError(p.name+': zero edge')
            edges[tuple(sorted((i,j)))]+=1;directed[(i,j)]+=1
    if any(n!=2 for n in edges.values()) or any(directed[(a,b)]!=1 or directed[(b,a)]!=1 for a,b in edges):raise ValueError(p.name+': nonmanifold/winding')
    vol=_volume(v,f)
    if vol<=1e-12:raise ValueError(p.name+': nonpositive volume')
    return {'vertices':len(v),'faces':len(f),'closed_manifold':True,'volume':vol}
def bounds(parts):
    vs=[v for p in parts for v in p.vertices]
    return tuple(min(v[i] for v in vs) for i in range(3)),tuple(max(v[i] for v in vs) for i in range(3))
