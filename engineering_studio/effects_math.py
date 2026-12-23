"""Deterministic engineering visualization primitives. Geometry units are arbitrary
unless a consistent physical unit system is assigned. Not a CFD or FEA solver."""
from math import pi, exp, sin, sqrt, isfinite
from bisect import bisect_right

def radius(x, L=7.0, wide=.77, narrow=.38):
    if not 0<narrow<=wide or L<=0: raise ValueError("Invalid duct")
    return wide-(wide-narrow)*exp(-((x-L/2)/(.17*L))**4)

def mean_speed(x, Q, L=7.0, wide=.77,narrow=.38):
    return Q/(pi*radius(x,L,wide,narrow)**2)

class FlowTravel:
    """Plug-flow streamline tracer: ds/dt=Q/A(s), radial fraction conserved.
    Trapezoidal travel-time table; not a Navier-Stokes solution."""
    def __init__(self,Q=2.3,L=7.,wide=.77,narrow=.38,n=4000):
        if Q<=0 or n<2:raise ValueError("Invalid flow")
        self.Q,self.L,self.wide,self.narrow=Q,L,wide,narrow
        self.x=[L*i/n for i in range(n+1)];self.t=[0.]
        for a,b in zip(self.x,self.x[1:]):
            self.t.append(self.t[-1]+(b-a)*.5*(1/mean_speed(a,Q,L,wide,narrow)+1/mean_speed(b,Q,L,wide,narrow)))
    def position(self,t):
        t=t%self.t[-1];i=min(len(self.x)-2,max(0,bisect_right(self.t,t)-1))
        return self.x[i]+(self.x[i+1]-self.x[i])*(t-self.t[i])/(self.t[i+1]-self.t[i])
    def xyz(self,t,radial_fraction,theta):
        from math import cos
        if not 0<=radial_fraction<1:raise ValueError("Tracer must stay inside wall")
        x=self.position(t);r=radius(x,self.L,self.wide,self.narrow)*radial_fraction
        return x,r*cos(theta),r*sin(theta)

def rod_temperature(x,t,L=1.,alpha=.012,baseline=20.,amplitude=80.):
    """Exact 1D heat-equation single sine mode, fixed-temperature endpoints."""
    if L<=0 or alpha<0 or t<0 or not 0<=x<=L: raise ValueError("Invalid rod")
    return baseline+amplitude*sin(pi*x/L)*exp(-alpha*(pi/L)**2*t)

def ballistic(origin,velocity,t,gravity=(0,0,-9.81)):
    """Ideal gravity-only particle path, no drag or collisions."""
    if t<0:raise ValueError("Negative time")
    return tuple(p+v*t+.5*g*t*t for p,v,g in zip(origin,velocity,gravity))

def smoothstep(x):
    x=max(0.,min(1.,x));return x*x*(3-2*x)
