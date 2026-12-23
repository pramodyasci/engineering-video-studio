"""Optional adapter to build123d's native Solid/Compound joint API.
Call in regular Python with build123d installed (not inside Blender).
"""
def place_cad_part(base,moving,kind,value=0,axis=None,base_location=None,mate_location=None):
    from build123d import RigidJoint,RevoluteJoint,LinearJoint,Axis,Location
    axis=axis if axis is not None else Axis.Z
    mate_location=mate_location if mate_location is not None else Location()
    mate=RigidJoint('evs_mate',moving,mate_location)
    if kind=='fixed':
        joint=RigidJoint('evs_base',base,base_location if base_location is not None else Location())
        joint.connect_to(mate)
    elif kind=='revolute':
        joint=RevoluteJoint('evs_base',base,axis=axis,angular_range=(-360,360))
        joint.connect_to(mate,angle=value) # build123d angle in degrees
    elif kind=='prismatic':
        joint=LinearJoint('evs_base',base,axis=axis,linear_range=(-1e9,1e9))
        joint.connect_to(mate,position=value)
    else:raise ValueError('Unsupported CAD joint '+kind)
    return moving.location
