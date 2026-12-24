"""Original illustrative mechanical library. No manufacturer tolerances or rated loads."""
from math import pi,tau,sin,cos,acos,tan
from dataclasses import dataclass,asdict
from .asset_mesh import *

COUNT_KINDS=set("spur helical helical_left herringbone bevel internal rack worm sprocket ball angular roller needle tapered thrust hex_bolt socket button countersunk stud flywheel flange impeller open_impeller axial rotor compressor stator".split())

@dataclass(frozen=True)
class Asset:
    id:str; category:str; kind:str; label:str; diameter:float; length:float; count:int; material:str
    note:str='Conceptual visualization; not a certified CAD or manufacturing design.'
    @property
    def throat_ratio(self):return 1.0
    def metadata(self):
        d=asdict(self);d.update(units='scene units',axis=[0,0,1],pivot=[0,0,0],license='MIT',parameters=['diameter','length']+(['count'] if self.kind in COUNT_KINDS else [])+(['throat_ratio'] if self.kind=='pipe' else []))
        return d

def _spec(cat,rows):
    return [Asset(i,cat,k,n,d,l,c,m) for i,k,n,d,l,c,m in rows]
CATALOG={a.id:a for a in (
_spec('gears',[
('spur_12','spur','Spur gear (12 teeth)',1.6,.30,12,'steel'),('spur_24','spur','Spur gear (24 teeth)',2,.33,24,'steel'),
('helical_right','helical','Right-hand helical gear',1.9,.45,20,'steel'),('helical_left','helical_left','Left-hand helical gear',1.9,.45,20,'steel'),
('herringbone','herringbone','Herringbone gear',2,.65,20,'steel'),('bevel_gear','bevel','Bevel gear concept',2,.50,18,'steel'),
('internal_ring','internal','Internal ring gear',2.5,.36,36,'steel'),('rack_gear','rack','Straight rack',2.4,.35,12,'steel'),
('worm_gear','worm','Worm screw concept',.8,2,5,'bronze'),('sprocket','sprocket','Chain sprocket concept',1.9,.25,18,'steel')])+
_spec('bearings',[
('deep_groove_ball','ball','Deep-groove ball bearing',2,.42,10,'steel'),('angular_contact','angular','Angular-contact bearing concept',2,.44,11,'steel'),
('cylindrical_roller','roller','Cylindrical roller bearing',2,.58,10,'steel'),('needle_roller','needle','Needle roller bearing',1.6,.65,16,'steel'),
('tapered_roller','tapered','Tapered roller bearing concept',2.2,.6,12,'steel'),('thrust_ball','thrust','Thrust ball bearing',2,.5,12,'steel'),
('sleeve_bearing','sleeve','Bronze sleeve bearing',1.2,.7,64,'bronze'),('flanged_bushing','flanged','Flanged bronze bushing',1.2,.8,64,'bronze')])+
_spec('fasteners',[
('hex_bolt','hex_bolt','Hex-head bolt',.55,1.6,6,'steel'),('socket_cap','socket','Socket-head cap screw',.5,1.35,6,'steel'),
('button_head','button','Button-head screw',.46,1.1,6,'steel'),('countersunk','countersunk','Countersunk screw',.5,1.25,6,'steel'),
('stud','stud','Threaded stud',.36,1.6,8,'steel'),('hex_nut','nut','Hex nut',.74,.32,6,'steel'),
('lock_nut','locknut','Nylon-insert locknut',.74,.37,6,'steel'),('flat_washer','washer','Flat washer',.8,.10,64,'steel'),
('flange_nut','flangenut','Flange nut',.88,.38,6,'steel'),('spacer','spacer','Tubular spacer',.55,.65,64,'steel')])+
_spec('motion',[
('shaft','shaft','Stepped drive shaft',.63,2.6,64,'steel'),('crankshaft','crank','Single-throw crankshaft concept',1.35,2.3,64,'steel'),
('connecting_rod','rod','Connecting rod',.8,2.2,64,'steel'),('piston','piston','Piston with ring grooves',1.25,1.1,64,'aluminium'),
('cam','cam','Eccentric cam',1.4,.35,64,'steel'),('shaft_coupling','coupling','Flexible shaft coupling concept',1.25,.7,8,'steel'),
('pulley','pulley','V-groove pulley',1.8,.48,64,'steel'),('flywheel','flywheel','Spoked flywheel',2.2,.38,6,'steel')])+
_spec('hydraulic',[
('straight_pipe','pipe','Straight pipe',.8,2.2,64,'steel'),('pipe_elbow','elbow','90-degree pipe elbow',.8,1.8,64,'steel'),
('pipe_tee','tee','Pipe tee concept',.8,1.8,64,'steel'),('pipe_flange','flange','Bolted pipe flange',1.6,.28,8,'steel'),
('pipe_union','union','Hex pipe union',.85,1.2,6,'steel'),('ball_valve','valve','Ball valve cutaway concept',1.15,1.8,64,'bronze'),
('hydraulic_cylinder','cylinder','Hydraulic actuator with rod',1.05,2.2,64,'steel'),('hose_connector','hose','Barbed hose connector',.7,1.6,64,'bronze')])+
_spec('turbines',[
('pump_impeller','impeller','Centrifugal pump impeller',2.2,.6,8,'bronze'),('open_impeller','open_impeller','Open centrifugal impeller',2,.5,6,'steel'),
('axial_fan','axial','Axial fan rotor',2.3,.55,7,'aluminium'),('turbine_rotor','rotor','Turbine rotor concept',2.2,.7,14,'steel'),
('compressor_disc','compressor','Compressor disc concept',2.2,.56,16,'steel'),('stator_ring','stator','Stator vane ring concept',2.4,.6,12,'steel')]))}

def _involute_profile(z,r,pressure=20*pi/180):
    """Sample nominal external involute flanks; radial root transition, no fillet/undercut."""
    m=2*r/(z+2);rp=m*z/2;rb=rp*cos(pressure);rr=rp-1.25*m
    def inv(a):return tan(a)-a
    def half(ra):return pi/(2*z)+inv(pressure)-inv(acos(min(1,rb/max(rb,ra))))
    start=max(rr,rb);out=[]
    for i in range(z):
        a=i*tau/z;h0=half(start)
        root_half=h0+(.12*(pi/z-h0) if start>rr+1e-9 else 0)
        out.append(polar(rr,a-root_half)[:2])
        for j in range(5):
            rad=start+(r-start)*j/4
            if j==0 and abs(rad-rr)<1e-9:continue
            out.append(polar(rad,a-half(rad))[:2])
        ht=half(r);out.append(polar(r,a)[:2]);out.append(polar(r,a+ht)[:2])
        for j in range(1,5):
            rad=r-(r-start)*j/4
            if j==4 and abs(rad-rr)<1e-9:continue
            out.append(polar(rad,a+half(rad))[:2])
        out.append(polar(rr,a+root_half)[:2]);out.append(polar(rr,a+pi/z)[:2])
    return out
def _tooth_profile(z,r,inside=False):
    return [polar(r*(.88 if j in (0,3) else 1) if not inside else r*(1 if j in (0,3) else .88),tau*(i+j/4)/z)[:2] for i in range(z) for j in range(4)]
def _hex_profile(n,r):
    return [polar(r*cos(pi/6)/cos((tau*i/n)%(pi/3)-pi/6),tau*i/n)[:2] for i in range(n)]
def _ring_profile(name,outer,inner,zlen,m):
    n=len(inner);v=[(x,y,z) for z in (-zlen/2,zlen/2) for p in (outer,inner) for x,y in p];f=[]
    for i in range(n):
        j=(i+1)%n;f.extend([(i,j,2*n+j,2*n+i),(n+j,n+i,3*n+i,3*n+j),(2*n+i,2*n+j,3*n+j,3*n+i),(j,i,n+i,n+j)])
    return orient(Part(name,v,f,m,.006))
def _thread(name,r,l,n,material):
    # raised single-start helix is a visual approximation, not exact thread geometry
    steps=n*22;points=[polar(r,tau*n*i/steps,-l/2+l*i/steps) for i in range(steps+1)]
    return tube_path(name,points,r*.065,n=8,material=material)
def build(asset_id,**params):
    if asset_id not in CATALOG:raise ValueError('Unknown asset: '+asset_id)
    a=CATALOG[asset_id]
    if set(params)-set(a.metadata()['parameters']):raise ValueError('Unsupported parameter for '+asset_id)
    d=params.get('diameter',a.diameter);l=params.get('length',a.length);n=params.get('count',a.count)
    if type(d) not in (int,float) or type(l) not in (int,float) or not all(isfinite(x) and .05<=x<=1000 for x in (d,l)) or type(n)!=int or not 3<=n<=128:raise ValueError('Invalid dimensions/count')
    r=d/2;k=a.kind;m=a.material;p=[]
    # Local generators with stable part names; all axial parts default to +Z.
    def cy(name,rad,h,z=0,bore=0,mat=m,sides=64):
        if sides==6 and bore:
            q=extrude(name,_hex_profile(48,rad),[-h/2,h/2],bore=bore,material=mat,bevel=min(rad,h)*.025);q.smooth=False
        else:
            q=cylinder(name,rad,h,sides,bore,mat,min(rad,h)*.025)
            if sides<=8:q.smooth=False
        return translate(q,(0,0,z))
    def rod(name,rad,length,axis,origin,mat=m):return axis_part(cylinder(name,rad,length,48,0,mat),axis,origin)
    def bolt_ring(rad,z,count=8,rad_bolt=None):
        return [translate(cy('Fastener %02d'%i,rad_bolt or r*.065,l*.19,z,mat='steel',sides=6),polar(rad,tau*i/count)) for i in range(count)]
    if a.category=='gears':
        if k=='rack':
            p=[box('Rack base',(d,r*.33,l),m)]
            step=d/n
            for i in range(n):
                x=-d/2+step*(i+.5);prof=[(-step*.42,0),(step*.42,0),(step*.23,r*.19),(-step*.23,r*.19)]
                p.append(translate(extrude('Rack tooth %02d'%i,prof,[-l/2,l/2],material=m),(x,r*.16,0)))
        elif k=='worm':
            p=[cy('Worm shaft',r*.7,l),_thread('Helical ridge',r*.75,l*.9,n,m)]
        elif k=='internal':
            prof=_tooth_profile(n,r*.78,True);outer=[polar(r, tau*(i+j/4)/n)[:2] for i in range(n) for j in range(4)]
            p=[_ring_profile('Toothed ring',outer,prof,l,m)]
        else:
            if k!='sprocket' and n<10:raise ValueError('External involute gears require at least 10 teeth')
            prof=_tooth_profile(n,r) if k=='sprocket' else _involute_profile(n,r)
            zs=[-l/2,l/2];sc=[1,1];tw=[0,0]
            if k in ('helical','helical_left'):
                tw=[0,(1 if k=='helical' else -1)*.3];zs=[-l/2,-l/6,l/6,l/2];tw=[tw[1]*i/3 for i in range(4)];sc=[1]*4
            elif k=='herringbone':zs=[-l/2,0,l/2];sc=[1]*3;tw=[0,.24,0]
            elif k=='bevel':sc=[1,.72]
            p=[extrude('Teeth and hub',prof,zs,sc,tw,r*.24,m,.005)]
    elif a.category=='bearings':
        if k=='sleeve':p=[cy('Bronze sleeve',r,l,bore=r*.62)]
        elif k=='flanged':p=[cy('Bushing body',r*.77,l,bore=r*.48),cy('Integral flange',r,l*.2,l*.4,r*.48)]
        elif k=='thrust':
            p=[cy('Lower washer',r,l*.19,-l*.405,r*.36),cy('Upper washer',r,l*.19,l*.405,r*.36)]
            br=min(l*.28,r*.67*pi/n*.78)
            p += [translate(sphere('Ball %02d'%i,br,material='steel'),polar(r*.67,tau*i/n)) for i in range(n)]
        else:
            bore=r*.39;inner=r*.51;outer=r*.86
            p=[cy('Inner race',inner,l,bore=bore),cy('Outer race',r,l,bore=outer)]
            mid=(inner+outer)/2;br=min((outer-inner)*.48,mid*pi/n*.77,l*.43)
            for i in range(n):
                loc=polar(mid,tau*i/n)
                if k in ('ball','angular'):q=sphere('Rolling ball %02d'%i,br,material='steel')
                elif k=='tapered':q=extrude('Tapered roller %02d'%i,loop(24,br),[-l*.39,l*.39],[1,.72],material='steel')
                else:q=cy('Roller %02d'%i,br*(.70 if k=='needle' else 1),l*.78,sides=32)
                p.append(translate(q,loc))
    elif a.category=='fasteners':
        if k in ('washer','spacer'):p=[cy('Annulus',r,l,bore=r*.56)]
        elif k in ('nut','locknut','flangenut'):
            p=[cy('Hex nut body',r*.86 if k=='flangenut' else r,l*.8 if k!='nut' else l,bore=r*.47,sides=6)]
            if k=='flangenut':p.append(cy('Flange',r,l*.2,-l*.4,r*.47))
            if k=='locknut':p.append(cy('Polymer insert',r*.76,l*.2,l*.4,r*.47,'rubber'))
        else:
            head=k!='stud';shaft_r=r*.55 if head else r*.88;sl=l*.79 if head else l;z=-l*.105 if head else 0
            p=[cy('Shank',shaft_r,sl,z),translate(_thread('Raised thread',shaft_r,sl*.85,max(3,min(n+3,20)),m),(0,0,z))]
            if head:
                if k=='hex_bolt':p.append(cy('Hex head',r,l*.21,l*.395,sides=6))
                elif k=='socket':p.append(translate(_ring_profile('Hex recess socket head',loop(48,r),_hex_profile(48,r*.34),l*.21,m),(0,0,l*.395)));p.append(cy('Socket floor',r,l*.03,l*.305))
                elif k=='button':p.append(translate(extrude('Rounded head',loop(48,r),[0,l*.08,l*.21],[1,.92,.45],bore=r*.24,material=m),(0,0,l*.29)))
                else:p.append(translate(extrude('Countersunk head',loop(48,r),[0,l*.21],[.58,1],bore=r*.25,material=m),(0,0,l*.29)))
    elif a.category=='motion':
        if k=='shaft':p=[cy('Main shaft',r*.68,l),cy('Shoulder',r,l*.18,-l*.2)]
        elif k=='crank':
            p=[cy('Upper journal',r*.22,l*.30,l*.35),cy('Lower journal',r*.22,l*.30,-l*.35)]
            for z in [-l*.18,l*.18]:p.append(cy('Crank web',r,l*.14,z))
            p.append(translate(cy('Offset crankpin',r*.24,l*.25),(r*.48,0,0)))
        elif k=='rod':
            p=[translate(cy('Big end',r,l*.22,bore=r*.62),(0,-l*.36,0)),translate(cy('Small end',r*.59,l*.18,bore=r*.35),(0,l*.36,0)),box('Rod shank',(r*.38,l*.57,l*.14),m)]
        elif k=='piston':
            prof=[(r*.35,-l*.5),(r*.90,-l*.5),(r*.98,-l*.25),(r*.98,l*.10),(r*.89,l*.10),(r*.89,l*.15),(r*.98,l*.15),(r*.98,l*.24),(r*.89,l*.24),(r*.89,l*.29),(r,l*.29),(r,l*.5),(r*.35,l*.5)]
            p=[lathe('Grooved piston shell',prof,material=m),cy('Crown insert',r*.35,l*.12,l*.44)]
        elif k=='cam':
            profile=[polar(r*(.63+.37*((1+cos(tau*i/96))/2)**2),tau*i/96)[:2] for i in range(96)]
            p=[extrude('Cam profile',profile,[-l/2,l/2],bore=r*.2,material=m)]
        elif k=='coupling':
            p=[cy('Input hub',r,l*.37,-l*.315,r*.34),cy('Output hub',r,l*.37,l*.315,r*.34),cy('Flexible insert',r*.85,l*.22,bore=r*.34,mat='rubber')]
        elif k=='pulley':
            p=[lathe('V-groove pulley',[(r*.23,-l/2),(r,-l/2),(r*.70,0),(r,l/2),(r*.23,l/2)],material=m)]
        else:
            p=[cy('Flywheel rim',r,l,bore=r*.76),cy('Hub',r*.26,l*1.1,bore=r*.12)]
            p.extend([rotate_z(translate(box('Spoke %02d'%i,(r*.61,r*.13,l*.7),m),(r*.48,0,0)),tau*i/n) for i in range(n)])
    elif a.category=='hydraulic':
        if k=='pipe':
            ratio=params.get('throat_ratio',1.)
            if type(ratio) not in (int,float) or not isfinite(ratio) or not .4<=ratio<=1:raise ValueError('Invalid throat_ratio')
            if ratio==1:p=[cy('Pipe wall',r,l,bore=r*.76)]
            else:
                from .effects_math import radius
                wide=r*.76;wall=r-wide
                inner=[(radius(l*i/64,l,wide,wide*ratio),l*i/64-l/2) for i in range(65)]
                # Reuse closed profile lathe; consistent wall thickness. Existing straight-pipe stays default.
                outer=[(ri+wall,z) for ri,z in inner]
                p=[rotate_z(lathe('Variable bore duct',outer+list(reversed(inner)),64,m,.003),pi/64)]
        elif k=='elbow':
            R=max(l*.65,r*1.65);points=[(R*cos(i*pi/40),R*sin(i*pi/40),0) for i in range(21)]
            p=[tube_path('Curved pipe',points,r,r*.76,32,m)]
        elif k=='tee':
            p=[cy('Primary pipe',r,l,bore=r*.76),axis_part(cylinder('Branch pipe',r*.85,l*.55,48,r*.64,m),(1,0,0),(l*.27,0,0))]
        elif k=='flange':
            p=[cy('Flange body',r,l,bore=r*.35),cy('Raised neck',r*.55,l*.5,l*.65,r*.35)]+bolt_ring(r*.77,l*.6,n)
        elif k=='union':
            p=[cy('Hex union',r,l*.47,bore=r*.45,sides=6),cy('End A',r*.70,l*.3,-l*.35,r*.45),cy('End B',r*.70,l*.3,l*.35,r*.45)]
        elif k=='valve':
            p=[cy('Valve shell open bore',r,l*.58,bore=r*.73),cy('End collar A',r*.85,l*.2,-l*.4,r*.56),cy('End collar B',r*.85,l*.2,l*.4,r*.56),translate(sphere('Illustrative ball',r*.49,material='steel'),(0,0,0)),rod('Stem',r*.12,r*.9,(1,0,0),(r*.7,0,0)),translate(box('Lever',(r*.15,l*.6,r*.13),'blue'),(r*1.12,l*.16,0))]
        elif k=='cylinder':
            p=[cy('Cylinder barrel',r,l*.72,-l*.14,r*.77),cy('End cap',r,l*.12,-l*.49),cy('Rod guide',r,l*.10,l*.26,r*.27),cy('Moving piston rod',r*.24,l*.85,l*.54),cy('Piston',r*.72,l*.12,-l*.06)]
        else:
            p=[cy('Bore body',r*.72,l,bore=r*.40)]
            for i in range(4):p.append(translate(extrude('Hose barb %d'%i,loop(48,r),[0,l*.12],[.72,1],bore=r*.40,material=m),(0,0,-l*.42+i*l*.19)))
    elif a.category=='turbines':
        if k=='stator':p=[cy('Outer stator ring',r,l,bore=r*.83),cy('Inner stator ring',r*.37,l,bore=r*.25)]
        else:
            p=[cy('Hub',r*.25,l,bore=r*.10)]
            if k in ('impeller','compressor','rotor'):p.append(cy('Backplate',r*.94,l*.15,-l*.41,bore=r*.10))
        for i in range(n):
            # Curved closed vane via 2D swept arc profile, shallow axial twist for axial blades.
            pts=[]
            for j in range(13):
                t=j/12;rad=r*(.28+.54*t);angle=t*t*.56
                pts.append(polar(rad,angle-.045)[:2])
            for j in reversed(range(13)):
                t=j/12;rad=r*(.28+.54*t);angle=t*t*.56
                pts.append(polar(rad,angle+.045)[:2])
            q=extrude('Vane %02d'%i,pts,[-l*.30,l*.41],twists=[0,.22 if k in ('axial','rotor') else .03],material=m,bevel=.003)
            p.append(rotate_z(q,tau*i/n))
    if not p:raise ValueError('Unimplemented asset '+asset_id)
    return p
