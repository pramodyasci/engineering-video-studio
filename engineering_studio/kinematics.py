"""Ideal rigid kinematics; consistent units, radians. Not design certification."""
from math import cos, sin, sqrt, atan2, hypot, tau
def slider_crank(theta,radius,length):
    if not 0<radius<length:raise ValueError('Require 0<radius<length')
    x,y=radius*cos(theta),radius*sin(theta)
    sx=x+sqrt(length**2-y**2)
    return (x,y),(sx,0.),atan2(-y,sx-x)
def gear_angle(theta,driver_teeth,follower_teeth,phase=0.,internal=False):
    if min(driver_teeth,follower_teeth)<=0:raise ValueError('Positive tooth counts required')
    return phase+(1 if internal else -1)*theta*driver_teeth/follower_teeth
def screw_travel(theta,lead,handedness=1):
    if lead<=0 or handedness not in (-1,1):raise ValueError('Invalid screw')
    return handedness*lead*theta/tau
def smoothstep(t):
    t=max(0.,min(1.,t));return t*t*(3-2*t)
def explode_position(rest,offset,t):
    if len(rest)!=3 or len(offset)!=3:raise ValueError('Expected XYZ vectors')
    return tuple(a+smoothstep(t)*b for a,b in zip(rest,offset))
def four_bar(theta,crank,coupler,rocker,ground,branch=1):
    if min(crank,coupler,rocker,ground)<=0 or branch not in (-1,1):raise ValueError('Invalid linkage')
    a=(crank*cos(theta),crank*sin(theta));dx=ground-a[0];dy=-a[1];d=hypot(dx,dy)
    if d==0 or not abs(coupler-rocker)<=d<=coupler+rocker:raise ValueError('Unreachable pose')
    u=(coupler**2-rocker**2+d**2)/(2*d);h=sqrt(max(0,coupler**2-u**2))*branch
    b=(a[0]+(u*dx-h*dy)/d,a[1]+(u*dy+h*dx)/d)
    return a,b,atan2(b[1],b[0]-ground)

def planetary_speeds(sun_teeth,ring_teeth,*,sun=None,ring=None,carrier=None):
    """Ideal simple planetary, any two specified angular velocities in one consistent unit.
    Willis equation only; tooth phasing, backlash, load sharing and contact are separate."""
    from math import isfinite
    if any(type(t) is not int or t<3 for t in (sun_teeth,ring_teeth)) or ring_teeth<=sun_teeth or (ring_teeth-sun_teeth)%2:
        raise ValueError('Invalid simple planetary tooth counts')
    values=(sun,ring,carrier)
    if sum(x is None for x in values)!=1 or any(type(x) not in (int,float) or not isfinite(x) for x in values if x is not None):
        raise ValueError('Specify exactly two finite angular velocities')
    ns,nr=sun_teeth,ring_teeth
    if carrier is None:carrier=(ns*sun+nr*ring)/(ns+nr)
    elif sun is None:sun=((ns+nr)*carrier-nr*ring)/ns
    else:ring=((ns+nr)*carrier-ns*sun)/nr
    np=(nr-ns)//2
    planet=carrier-ns/np*(sun-carrier)
    return {'sun':sun,'ring':ring,'carrier':carrier,'planet':planet,'planet_teeth':np}

def cam_lift(theta,lift,rise,dwell,fall):
    """Ideal harmonic rise/return follower law, angles in radians.
    Remaining angle is low dwell; returns lift and derivative per radian.
    Not actual cam envelope/contact, pressure-angle or stress validation."""
    from math import isfinite,pi
    if any(type(q) not in (int,float) or not isfinite(q) for q in (theta,lift,rise,dwell,fall)) or min(lift,rise,fall)<=0 or dwell<0 or rise+dwell+fall>tau:
        raise ValueError('Invalid follower law')
    angle=theta%tau
    if angle<rise:
        u=pi*angle/rise
        return lift*(1-cos(u))/2, lift*pi*sin(u)/(2*rise)
    angle-=rise
    if angle<dwell:return lift,0.
    angle-=dwell
    if angle<fall:
        u=pi*angle/fall
        return lift*(1+cos(u))/2,-lift*pi*sin(u)/(2*fall)
    return 0.,0.

def belt_speed(driver_speed,driver_pitch_radius,follower_pitch_radius,crossed=False):
    """Ideal no-slip belt drive angular speed; no belt stretch/contact solver."""
    from math import isfinite
    if any(type(x) not in (int,float) or not isfinite(x) for x in (driver_speed,driver_pitch_radius,follower_pitch_radius)) or min(driver_pitch_radius,follower_pitch_radius)<=0 or type(crossed) is not bool:
        raise ValueError('Invalid belt drive')
    return (-1 if crossed else 1)*driver_speed*driver_pitch_radius/follower_pitch_radius

def chain_speed(driver_speed,driver_teeth,follower_teeth):
    """Ideal average speed of open chain/sprocket drive; no polygonal action."""
    from math import isfinite
    if type(driver_speed) not in (int,float) or not isfinite(driver_speed) or any(type(t) is not int or t<3 for t in (driver_teeth,follower_teeth)):
        raise ValueError('Invalid chain drive')
    return driver_speed*driver_teeth/follower_teeth

def differential_speeds(*,carrier=None,left=None,right=None):
    """Ideal symmetric open differential; any two angular velocities determine third.
    Not a torque, traction, limited-slip or vehicle dynamics model."""
    from math import isfinite
    v=(carrier,left,right)
    if sum(x is None for x in v)!=1 or any(type(x) not in (int,float) or not isfinite(x) for x in v if x is not None):
        raise ValueError('Specify exactly two finite angular velocities')
    if carrier is None:carrier=(left+right)/2
    elif left is None:left=2*carrier-right
    else:right=2*carrier-left
    return {'carrier':carrier,'left':left,'right':right}
