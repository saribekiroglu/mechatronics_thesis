"""Pure model helpers shared by robot, observer and offline tests."""
import json, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'config.json').read_text(encoding='utf-8'))
P,S=CFG['locked'],CFG['simulation']
TILT=math.radians(P['tilt_deg']); C=math.cos(TILT); SN=math.sin(TILT)
def wrap(x): return math.atan2(math.sin(x),math.cos(x))
def clamp(x,lo,hi): return min(hi,max(lo,x))
def to_panel(xyz):
    x,y,z=xyz; z-=S['panel_center_height_m']
    return C*x+SN*z,y,-SN*x+C*z
def surface_yaw(rpy):
    _,pitch,yaw=rpy
    forward=(math.cos(yaw)*math.cos(pitch),math.sin(yaw)*math.cos(pitch),-math.sin(pitch))
    return math.atan2(forward[1],C*forward[0]+SN*forward[2])
def body_corners(u,v,yaw,margin=0):
    # Conservative full 600x480 mm rectangular envelope, brush included.
    out=[]
    for x in [-S['body_rear_extent_m']-margin,S['body_front_extent_m']+margin]:
        for y in [-P['width_m']/2-margin,P['width_m']/2+margin]:
            out.append((u+math.cos(yaw)*x-math.sin(yaw)*y,v+math.sin(yaw)*x+math.cos(yaw)*y))
    return out
def on_panel(corners):
    return all(abs(u)<S['panel_length_m']/2 and abs(v)<S['panel_width_m']/2 for u,v in corners)
def turn_fits(u,v,heading,sign):
    # Sample the whole 180-degree forward arc with 50 mm odometry allowance.
    r=P['turn_radius_m']; cu=u-sign*r*math.sin(heading); cv=v+sign*r*math.cos(heading)
    for i in range(33):
        h=heading+sign*math.pi*i/32
        uu=cu+sign*r*math.sin(h); vv=cv-sign*r*math.cos(h)
        if not on_panel(body_corners(uu,vv,h,.05)): return False
    return True
def force_model(m,fn=10,hose=5,accel=.2):
    n=m*P['gravity']*C-fn
    f=m*P['gravity']*SN+P['rolling_cr']*n+P['brush_mu']*fn+hose+m*accel
    return {'normal':n,'force':f,'selection_torque':P['torque_margin']*f*P['radius_m']/(2*P['eta_t']),'mu_required':f/n}
