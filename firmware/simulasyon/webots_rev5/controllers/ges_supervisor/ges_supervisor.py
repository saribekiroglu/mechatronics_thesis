"""Explicit kinematic plant OR experimental physical observer, plus station.

The robot controller never receives the observer's true position.
"""
import sys,os,json,math,csv,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import ROOT,P,S,C,SN,to_panel,body_corners,on_panel
sys.path.insert(0,str(ROOT/'tools'))
from build_worlds import camera_rotation
from controller import Supervisor

sim=Supervisor(); ms=int(sim.getBasicTimeStep()); dt=ms/1000
meta=json.loads(sim.getCustomData()); scenario=meta['scenario']; mass=meta['mass_kg']
kinematic=meta.get('mode')=='kinematic'
kin_u,kin_v,kin_yaw=meta['start_u'],meta['start_v'],meta['start_heading']
node=sim.getFromDef('GES'); rx=sim.getDevice('telemetry_in'); tx=sim.getDevice('station_out'); rx.enable(ms)
contact=sim.getFromDef('RUBBER_CONTACT'); hose=sim.getFromDef('HOSE_POINTS').getField('point')
logs=ROOT/'logs'; logs.mkdir(exist_ok=True)
tag=os.getenv('GES_RUN_TAG',scenario+'_'+str(mass).replace('.','_')+'kg')
logfile=open(logs/(tag+'.csv'),'w',newline='',encoding='utf-8'); writer=csv.writer(logfile)
columns=['t_s','state','reason','u_true_m','v_true_m','u_hat_m','v_hat_m','position_error_m','normal_height_m',
         'vl_cmd_m_s','vr_cmd_m_s','valve','brush','edge_l_m','edge_r_m','energy_budget_Wh','applied_tangent_N','mu']
writer.writerow(columns)
data={}; last_ack=-1; last_log=-1; last_status=-1; last_draw=-1
spent=0; max_error=0; min_height=100; negative=False; outside=False; estop_at=None; stopped_at=None
seen=set(); last_state=None; screenshot=False; start_xyz=None; end_u=None
preview_phase=0; preview_time=0; saved_view=None
trail=sim.getFromDef('CLEANING_TRAIL').getField('children'); last_patch=None
summary={}; normal_force=P['brush_normal_N']; injected=False
def finish():
    summary.update({'scenario':scenario,'mass_kg':mass,'tilt_deg':P['tilt_deg'],'sim_time_s':sim.getTime(),
      'last_state':data.get('state'),'last_reason':data.get('reason'),'states_seen':sorted(seen),
      'negative_command':negative,'outside_panel':outside,'max_estimation_error_m':max_error,
      'min_normal_height_m':min_height,'u_end_m':end_u,
      'energy_used_Wh':spent,'log_file':logfile.name,
      'estop_injected_s':estop_at,'command_zero_s':stopped_at,
      'mode':meta.get('mode'),
      'model':('KINEMATIC differential-drive pose integrator; no slip/torque validation' if kinematic else 'EXPERIMENTAL ODE native Track; inclined-contact restriction applies'),
      'observer_pose_sent_to_controller':False})
    (logs/(tag+'_summary.json')).write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
    logfile.flush(); print('GES_SUMMARY '+json.dumps(summary),flush=True)
try:
    while sim.step(ms)!=-1:
        t=sim.getTime()
        while rx.getQueueLength():
            try: data=json.loads(rx.getString())
            except ValueError: pass
            rx.nextPacket()
        if not data: continue
        state=data.get('state'); seen.add(state)
        if state!=last_state:
            print(f'OBSERVER {t:.3f}s state={state}',flush=True); last_state=state
        no_link=(scenario=='link_loss' and t>=6)
        if t-last_ack>=.08 and not no_link:
            tx.send(json.dumps({'kind':'pump_ack','ready':True}).encode()); last_ack=t
        if scenario=='estop' and t>=6 and not injected:
            tx.send(json.dumps({'kind':'estop'}).encode()); injected=True; estop_at=t
        if scenario=='wet' and t>=4: contact.getField('coulombFriction').setMFFloat(0,.4)
        if kinematic:
            # Explicit kinematic plant, NOT physics-based or a hidden pose correction.
            vl,vr=data.get('vl',0),data.get('vr',0)
            w=(vr-vl)/P['track_centres_m']; ds=(vl+vr)*dt/2; mid=kin_yaw+w*dt/2
            kin_u+=ds*math.cos(mid); kin_v+=ds*math.sin(mid); kin_yaw+=w*dt
            normal_offset=S['root_normal_offset_m']
            node.getField('translation').setSFVec3f([C*kin_u-SN*normal_offset,kin_v,S['panel_center_height_m']+SN*kin_u+C*normal_offset])
            cp,sp=math.cos(kin_yaw),math.sin(kin_yaw)
            mat=[[C*cp,-C*sp,-SN],[sp,cp,0],[SN*cp,-SN*sp,C]]
            angle=math.acos(max(-1,min(1,(sum(mat[i][i] for i in range(3))-1)/2)))
            axis=[mat[2][1]-mat[1][2],mat[0][2]-mat[2][0],mat[1][0]-mat[0][1]]
            norm=math.sqrt(sum(x*x for x in axis))
            node.getField('rotation').setSFRotation([x/norm for x in axis]+[angle])
        xyz=node.getPosition(); orient=node.getOrientation(); u,v,height=to_panel(xyz); end_u=u
        forward=(orient[0],orient[3],orient[6]); yaw=math.atan2(forward[1],C*forward[0]+SN*forward[2])
        if start_xyz is None: start_xyz=xyz
        active=(data.get('vl',0)+data.get('vr',0)>.001)
        clean=data.get('brush',False) and data.get('valve',False)
        if clean and (last_patch is None or math.hypot(u-last_patch[0],v-last_patch[1])>.10):
            bu=u+S['brush_x_m']*math.cos(yaw); bv=v+S['brush_x_m']*math.sin(yaw)
            pos=[C*bu-SN*.003,bv,S['panel_center_height_m']+SN*bu+C*.003]
            rot=node.getField('rotation').getSFRotation()
            patch='Pose { translation '+' '.join(map(str,pos))+' rotation '+' '.join(map(str,rot))+''' children [ Shape {
              appearance PBRAppearance { baseColor 0.05 0.65 0.40 transparency 0.45 roughness 0.2 metalness 0 }
              geometry Box { size 0.12 BRUSH_WIDTH 0.001 } } ] }'''
            patch=patch.replace('BRUSH_WIDTH',str(P['brush_width_m']))
            trail.importMFNodeFromString(-1,patch); last_patch=(u,v)
        fn=normal_force if clean else 0
        # These are resultant loads from the locked model, not CFD/bristle contact.
        tangent=P['hose_N']+P['rolling_cr']*(mass*P['gravity']*C-fn)+(P['brush_mu']*fn)
        if active and not kinematic:
            force=[-tangent*forward[0]-fn*SN,-tangent*forward[1],-tangent*forward[2]+fn*C]
            node.addForce(force,False)
        else: tangent=0
        power=44 if clean else (35 if state in ['YAY_DONUS','UST_SATIRA_GECIS'] else 50 if active else 16)
        spent+=power*dt/3600
        remaining=max(0,P['battery_Wh']*P['usable_energy_fraction']-spent)
        error=math.hypot(u-data.get('u_hat',u),v-data.get('v_hat',v)); max_error=max(max_error,error)
        min_height=min(min_height,height)
        negative |= data.get('vl',0)<-1e-9 or data.get('vr',0)<-1e-9
        # Front brush may overhang in isolated edge test, but support points must remain on sheet.
        if scenario!='edge': outside |= not on_panel(body_corners(u,v,yaw))
        else: outside |= abs(v)>S['panel_width_m']/2-P['track_contact_length_m']/2-P['radius_m']
        if estop_at is not None and stopped_at is None and data.get('vl',1)==0 and data.get('vr',1)==0: stopped_at=t
        if t-last_log>=.08:
            writer.writerow([round(t,4),state,data.get('reason'),u,v,data.get('u_hat'),data.get('v_hat'),error,height,
              data.get('vl'),data.get('vr'),int(data.get('valve',False)),int(data.get('brush',False)),data.get('edge_l'),data.get('edge_r'),remaining,tangent,
              .4 if scenario=='wet' else meta['mu']]); last_log=t
        if t-last_draw>=.1:
            hose.setMFVec3f(3,[xyz[0],xyz[1],xyz[2]+.08]); last_draw=t
            sim.setLabel(0,'GES Rev5 | 15 deg | '+str(mass)+' kg | '+state,.02,.02,.058,0x102030,0,'Arial')
            sim.setLabel(1,f'vL {data.get("vl",0):.3f}   vR {data.get("vr",0):.3f} m/s | row {data.get("row",0)+1}',.02,.10,.043,0x102030,0,'Arial')
            sim.setLabel(2,f'Brush: {"ON / 120 rpm" if clean else "OFF"} | valve: {"OPEN" if data.get("valve") else "CLOSED"} | external tank 19 L',.02,.16,.040,0x102030,0,'Arial')
            sim.setLabel(3,f'{mass}kg prototype / 24V 7Ah dry batteries | budget {remaining:.2f} Wh',.02,.22,.035,0x102030,0,'Arial')
            sim.setLabel(4,('KINEMATIC: ideal motion, no force validation' if kinematic else 'EXPERIMENTAL PHYSICS: native Track contact')+' | S:start E:stop R:reset',.02,.93,.033,0x102030,0,'Arial')
        if t>=20 and preview_phase==0 and os.getenv('GES_NO_SCREENSHOT')!='1':
            sim.exportImage(str(logs/(tag+'_preview.png')),95)
            view=sim.getFromDef('VIEW'); pf=view.getField('position'); rf=view.getField('orientation')
            saved_view=(pf.getSFVec3f(),rf.getSFRotation())
            near=[xyz[0]-.85,xyz[1]+1.10,xyz[2]+.80]
            aim=[xyz[0],xyz[1],xyz[2]+.03]
            pf.setSFVec3f(near); rf.setSFRotation([float(x) for x in camera_rotation(near,aim).split()])
            preview_phase=1; preview_time=t
        elif preview_phase==1 and t-preview_time>=.16:
            # A rendered simulation step is required after moving the camera.
            sim.exportImage(str(logs/(tag+'_robot_detail.png')),95)
            pf.setSFVec3f(saved_view[0]); rf.setSFRotation(saved_view[1]); preview_phase=2
        if t>3 and (height<-.05 or negative):
            tx.send(json.dumps({'kind':'estop'}).encode())
        max_time=24 if scenario in ['straight','edge','estop','link_loss'] else S['run_duration_s']
        done=(state=='TAMAMLANDI' and t>4) or (state=='ACIL_DURUS' and t>10) or t>=max_time
        if done and os.getenv('GES_TEST_RUN')=='1':
            finish(); sim.simulationQuit(0); break
        if done and t-last_status>5:
            finish(); last_status=t
except Exception as exc:
    print('OBSERVER_ERROR '+repr(exc),flush=True)
    summary['observer_error']=repr(exc); finish()
    if os.getenv('GES_TEST_RUN')=='1': sim.simulationQuit(2)
finally:
    logfile.close()
