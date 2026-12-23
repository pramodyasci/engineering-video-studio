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
