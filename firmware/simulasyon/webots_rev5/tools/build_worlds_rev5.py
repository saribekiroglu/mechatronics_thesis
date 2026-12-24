"""Rev5 geometry from source report; simplified placement, not original CAD."""
import json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'config.json').read_text(encoding='utf-8'))
P,S=CFG['locked'],CFG['simulation']

def shape(geom,color,pos=(0,0,0),rot=None,metal=0):
    rr='' if rot is None else 'rotation '+' '.join(map(str,rot))
    return f'Pose {{ translation {" ".join(map(str,pos))} {rr} children [ Shape {{ appearance PBRAppearance {{ baseColor {color} roughness 0.65 metalness {metal} }} geometry {geom} }} ] }}'

def axis_angle(m):
    a=math.acos(max(-1,min(1,(sum(m[i][i] for i in range(3))-1)/2)))
    if abs(a)<1e-8:return '0 0 1 0'
    v=[m[2][1]-m[1][2],m[0][2]-m[2][0],m[1][0]-m[0][1]]; n=math.sqrt(sum(x*x for x in v))
    return ' '.join(str(x/n) for x in v)+' '+str(a)

def camera_rotation(pos,target):
    def norm(v):
        n=math.sqrt(sum(x*x for x in v));return [x/n for x in v]
    def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
    x=norm([target[i]-pos[i] for i in range(3)]);y=norm(cross([0,0,1],x));z=cross(x,y)
    return axis_angle([[x[i],y[i],z[i]] for i in range(3)])

def plate(points,yy,thickness=.003):
    n=len(points); verts=[(x,yy+d,z) for d in [-thickness/2,thickness/2] for x,z in points]
    faces=[list(range(n-1,-1,-1)),list(range(n,2*n))]
    faces += [[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]
    return shape('IndexedFaceSet { convex FALSE coord Coordinate { point [ '+' '.join(' '.join(map(str,v))+',' for v in verts)+' ] } coordIndex [ '+' '.join(' '.join(map(str,f))+' -1,' for f in faces)+' ] }','0.43 0.49 0.54',metal=.6)

def make_world(name,mass,scenario='nominal',friction=.6,heading=0,mode='kinematic'):
    tilt=math.radians(P['tilt_deg']);c,s=math.cos(tilt),math.sin(tilt);r=P['radius_m'];b=P['track_centres_m'];L=P['track_contact_length_m'];tw=S['track_width_m'];zoff=S['root_normal_offset_m']; bw=P['brush_width_m'];bx=S['brush_x_m'];sx=S['sensor_x_m']
    u,v=(0,1.8) if scenario=='edge' else (S['start_u_m'],S['start_v_m'])
    xyz=[c*u-s*zoff,v,S['panel_center_height_m']+s*u+c*zoff];cp,sp=math.cos(heading),math.sin(heading)
    ori=axis_angle([[c*cp,-c*sp,-s],[sp,cp,0],[s*cp,-s*sp,c]])
    vis=[]
    # R5-03/04/05: actual cut lengths, 20x20 square visual sections.
    for yy in [-.189,.189]:vis.append(shape('Box { size .480 .020 .020 }','0.67 0.70 0.73',(-.002,yy,.044),metal=.7))
    for xx in [-.232,-.052,.228]:vis.append(shape('Box { size .020 .358 .020 }','0.67 0.70 0.73',(xx,0,.044),metal=.7))
    vis.append(shape('Box { size .020 .398 .020 }','0.67 0.70 0.73',(.348,0,.096),metal=.7))
    nose=[(-.242,-.022),(.236,-.022),(.236,.070),(.354,.070),(.354,.110),(.256,.110),(.216,.044),(-.242,.044)]
    for sign in [-1,1]:
        vis.append(plate(nose,sign*.2005))
        vis.append(shape('Box { size .448 .003 .044 }','0.43 0.49 0.54',(0,sign*.2385,0),metal=.6))
        for xx in [-.116,.116]:vis.append(shape('Box { size .084 .0035 .020 }','0.12 0.16 0.19',(xx,sign*.2403,0)))
        for xx in [-.116,0,.116]:vis.append(shape('Cylinder { radius .005 height .035 }','0.65 0.68 0.70',(xx,sign*.2195,0),rot=(1,0,0,math.pi/2),metal=.6))
        # R5-10 arm: 45 mm horizontal, 81 mm vertical projection.
        length=math.hypot(.045,.081)
        vis.append(shape(f'Box {{ size .020 .005 {length} }}','0.61 0.36 0.21',(.2775,sign*.232,.0495),rot=(0,1,0,-math.atan2(.045,.081)),metal=.4))
        vis.append(shape('Box { size .016 .022 .022 }','0.63 0.45 0.22',(sx,sign*.229,.08)))
    # R5-06 low battery tray: floor at 22 mm above glass.
    vis.append(shape('Box { size .155 .136 .002 }','0.64 0.49 0.23',(-.130,0,.021-zoff),metal=.5))
    for xx in [-.2085,-.0515]:vis.append(shape('Box { size .002 .136 .060 }','0.64 0.49 0.23',(xx,0,.052-zoff),metal=.5))
    for yy in [-.0345,.0345]:vis.append(shape('Box { size .151 .065 .094 }','0.09 0.11 0.15',(-.130,yy,.069-zoff)))
    # R5-08 396x274x1.5 mm deck, separate from battery tray.
    vis.append(shape('Box { size .274 .396 .0015 }','0.59 0.62 0.65',(.095,0,.058),metal=.5))
    for yy in [-.165,.165]:
        vis.append(shape('Cylinder { radius .022 height .080 }','0.30 0.33 0.36',(-.12,yy,.020),rot=(0,1,0,math.pi/2),metal=.5))
        vis.append(shape('Box { size .040 .043 .045 }','0.27 0.29 0.31',(-.18,yy,.020),metal=.5))
    vis.append(shape('Cylinder { radius .020 height .070 }','0.30 0.33 0.36',(.255,-.150,.090),rot=(1,0,0,math.pi/2),metal=.5))
    # Enclosure is a placement placeholder, not a purchase dimension.
    vis.append(shape('Box { size .240 .260 .080 }','0.55 0.58 0.61',(.055,0,.105),metal=.4))
    vis.append(shape('Cylinder { radius .018 height .014 }','0.88 0.025 0.025',(.075,.050,.147)))
    # No front cover/splash shield: absent in Rev5 source model.
    for j in range(5):
        yy=(j-2)*.09
        vis.append(shape('Cylinder { radius .005 height .015 }','0.70 0.50 0.14',(.326,yy,.065)))
        vis.append(f'LED {{ translation .326 {yy} .051 name "nozzle_{j}" color [ 0 .75 1 ] children [ Shape {{ appearance PBRAppearance {{ baseColor 0 .6 .8 transparency .65 metalness 0 roughness 1 }} geometry Cone {{ bottomRadius .012 height .025 }} }} ] }}')
    n=mass*P['gravity']*c-P['brush_normal_N'];f=mass*P['gravity']*s+P['rolling_cr']*n+P['brush_mu']*P['brush_normal_N']+P['hose_N']+mass*P['accel_m_s2'];tau=P['torque_margin']*f*r/(2*P['eta_t'])
    tracks=[]
    for side,yy in [('left',b/2),('right',-b/2)]:
        if mode=='physics':
            wheels=''
            for xx in [-L/2,L/2]:
                wh=shape(f'Cylinder {{ radius {r*.85} height {tw} }}','0.50 0.42 0.24',rot=(1,0,0,math.pi/2))
                wheels+=f'TrackWheel {{ position {xx} 0 radius {r} children [ {wh} ] }}'
            tracks.append(f'''Track {{ translation 0 {yy} 0 name "{side}_rubber_track" contactMaterial "rubber" children [ {wheels} ]
              device [ LinearMotor {{ name "{side}_motor" maxVelocity .20 acceleration .20 maxForce {tau*P['eta_t']/r} }} PositionSensor {{ name "encoder_{side}" }} ]
              boundingObject Pose {{ translation 0 0 {-zoff+.004} children [ Box {{ size {L} {tw} .008 }} ] }}
              physics Physics {{ density -1 mass {S['native_track_mass_kg']} centerOfMass [ 0 0 0 ] }}
              animatedGeometry Shape {{ appearance PBRAppearance {{ baseColor .045 .05 .055 roughness 1 metalness 0 }} geometry Box {{ size .010 {tw} .008 }} }} geometriesCount 80 }}''')
        else:
            tracks.append(shape(f'Box {{ size {L} {tw} {2*zoff} }}','0.04 0.045 0.05',(0,yy,0)))
            for xx in [-L/2,L/2]:
                tracks.append(shape(f'Cylinder {{ radius {zoff} height {tw} }}','0.04 0.045 0.05',(xx,yy,0),rot=(1,0,0,math.pi/2)))
                tracks.append(shape(f'Cylinder {{ radius {r*.8} height {tw+.002} }}','0.56 0.46 0.25',(xx,yy,0),rot=(1,0,0,math.pi/2)))
            for j in range(22):tracks.append(shape(f'Box {{ size .009 {tw+.002} .004 }}','0.10 0.11 0.12',(-L/2+j*L/21,yy,zoff)))
    brush=shape(f'Cylinder {{ radius {P["brush_radius_m"]} height {bw} subdivision 32 }}','0.03 0.27 0.20',rot=(1,0,0,math.pi/2))
    for j in range(16):
        a=2*math.pi*j/16;brush+=shape(f'Box {{ size .007 {bw} .005 }}','0.13 0.38 0.27',(.042*math.cos(a),0,.042*math.sin(a)),rot=(0,1,0,-a))
    brushz=P['brush_radius_m']-zoff
    brushphysics='NULL' if mode=='kinematic' else f'Physics {{ density -1 mass {S["brush_mass_kg"]} centerOfMass [0 0 0] }}'
    brush_node=f'''HingeJoint {{ jointParameters HingeJointParameters {{ axis 0 1 0 anchor {bx} 0 {brushz} dampingConstant .0001 }} device [ RotationalMotor {{ name "brush" maxVelocity 15 maxTorque .36 }} ] endPoint Solid {{ translation {bx} 0 {brushz} name "single_front_brush_450mm" children [ {brush} ] boundingObject Box {{ size .06 {bw} .01 }} physics {brushphysics} }} }}'''
    sensors=[]
    for side,yy in [('left',.229),('right',-.229)]:
        sensors.append(f'''DistanceSensor {{ translation {sx} {yy} .060 rotation 0 1 0 1.57079632679 name "edge_{side}" type "laser" numberOfRays 1 aperture .002 lookupTable [0 0 0, .18 .18 0, .60 .60 0] children [Shape {{ appearance PBRAppearance {{baseColor .85 .10 .03}} geometry Box {{ size .014 .018 .020 }} }}] }}''')
    rootmass=mass-2*S['native_track_mass_kg']-S['brush_mass_kg']
    rootcgx=(mass*P['cg_x_m']-S['brush_mass_kg']*bx)/rootmass
    rootcgz=(mass*(P['cg_height_m']-zoff)-S['brush_mass_kg']*brushz)/rootmass
    physics='NULL' if mode=='kinematic' else f'Physics {{ density -1 mass {rootmass} centerOfMass [ {rootcgx} 0 {rootcgz} ] }}'
    cells=[]
    for i in range(13):cells.append(shape('Box { size .004 5 .001 }','0.35 0.55 0.73',(-2.4+i*.4,0,.0008)))
    for j in range(21):cells.append(shape('Box { size 4.8 .004 .001 }','0.35 0.55 0.73',(0,-2.5+j*.25,.0008)))
    for xx in [-2.42,2.42]:cells.append(shape('Box { size .04 5.08 .04 }','0.65 0.69 0.72',(xx,0,-.01),metal=.7))
    for yy in [-2.52,2.52]:cells.append(shape('Box { size 4.8 .04 .04 }','0.65 0.69 0.72',(0,yy,-.01),metal=.7))
    meta={'revision':'Rev5','scenario':scenario,'mode':mode,'mass_kg':mass,'mu':friction,'start_u':u,'start_v':v,'start_heading':heading,'cg_height_target_m':P['cg_height_m'],'B_provisional_m':b,'r_provisional_m':r}
    escaped=json.dumps(meta).replace('"','\\"');vp=(-7.,-9.,7.4)
    world=f'''#VRML_SIM R2025a utf8
# Rev5 simplified model. B/r/v are provisional derived parameters; not manufacturing CAD.
WorldInfo {{ title "GES Rev5 - {name}" basicTimeStep {S['step_ms']} gravity {P['gravity']} coordinateSystem "ENU" randomSeed 42 contactProperties [ DEF RUBBER_CONTACT ContactProperties {{ material1 "rubber" material2 "solar_glass" coulombFriction [{friction}] bounce 0 softCFM .000001 softERP .4 }} ContactProperties {{material1 "default" material2 "solar_glass" coulombFriction [.4] bounce 0}} ] }}
DEF VIEW Viewpoint {{ position {' '.join(map(str,vp))} orientation {camera_rotation(vp,(-.2,-.65,.7))} fieldOfView .85 near .01 }}
Background {{ skyColor [.76 .84 .93] }} DirectionalLight {{ direction -.4 .4 -1 intensity 2 castShadows TRUE }}
Solid {{translation 0 0 -.06 name "ground" children [{shape('Box {size 16 16 .1}','.32 .39 .32')}] boundingObject Box {{size 16 16 .1}}}}
DEF PANEL Solid {{translation 0 0 {S['panel_center_height_m']} rotation 0 1 0 {-tilt} name "15_degree_test_panel" contactMaterial "solar_glass" children [{shape('Box {size 4.8 5 .04}','.025 .11 .24',(0,0,-.02),metal=.15)} {' '.join(cells)}] boundingObject Pose {{translation 0 0 -.02 children [Box {{size 4.8 5 .04}}]}} }}
DEF GES Robot {{translation {' '.join(map(str,xyz))} rotation {ori} name "GES_REV5_{mass}KG" controller "ges_robot" supervisor FALSE customData "{escaped}" children [ {' '.join(vis)} {' '.join(tracks)} {brush_node} {' '.join(sensors)} InertialUnit {{name "imu"}} Gyro {{name "gyro"}} Emitter {{name "telemetry" channel 21}} Receiver {{name "station_link" channel 22}} ] boundingObject Pose {{translation -.015 0 .04 children [Box {{size .448 .398 .044}}]}} physics {physics} }}
DEF STATION Solid {{translation -1.3 -3.2 .03 name "external_19L_station" children [{shape('Box {size .65 .5 .06}','.55 .59 .64')} {shape('Cylinder {radius .13 height .36}','.05 .39 .73',(-.10,0,.21))} {shape('Box {size .16 .10 .08}','.14 .17 .20',(.17,0,.08))}]}}
DEF HOSE Shape {{appearance Appearance {{material Material {{diffuseColor .06 .07 .08}}}} geometry IndexedLineSet {{coord DEF HOSE_POINTS Coordinate {{point [-1.13 -3.2 .15, -.8 -2.8 .4, -1 -2 .9, {xyz[0]} {xyz[1]} {xyz[2]+.08}]}} coordIndex [0 1 2 3 -1]}}}}
DEF CLEANING_TRAIL Group {{children []}}
Robot {{name "station_and_observer" supervisor TRUE controller "ges_supervisor" customData "{escaped}" children [Receiver {{name "telemetry_in" channel 21}} Emitter {{name "station_out" channel 22}}]}}
'''
    (ROOT/'worlds'/(name+'.wbt')).write_text(world,encoding='utf-8')

def build_all():
    (ROOT/'worlds').mkdir(exist_ok=True)
    make_world('ges_rev5_15deg_12_14kg',12.14)
    make_world('ges_15deg_12kg',12)
    for m in [10,12,12.14,13]:make_world('test_tirmanma_'+str(m).replace('.','_')+'kg',m,'straight',mode='physics')
    make_world('test_kenar_durusu',12.14,'edge',heading=math.pi/2)
    make_world('test_acil_durus',12.14,'estop');make_world('test_pompa_iletisim',12.14,'link_loss')
    make_world('test_islak_yuzey',12.14,'wet',friction=.4,mode='physics')
    make_world('deneysel_fizik_rota_12_14kg',12.14,mode='physics')
    make_world('deneysel_fizik_rota_12kg',12,mode='physics')
    print('12 Rev5 worlds built: 12 kg nominal + 12.14 kg incomplete CAD budget; 15 degrees; r/v/B provisional.')
if __name__=='__main__':build_all()
