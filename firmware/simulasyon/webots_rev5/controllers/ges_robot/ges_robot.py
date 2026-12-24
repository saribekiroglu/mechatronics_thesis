"""Webots-only robot controller. Not ESP32 firmware or hardware emulation."""
import sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import P,S,wrap,clamp,surface_yaw,turn_fits,body_corners,on_panel
from controller import Robot, Keyboard

robot=Robot(); dt_ms=int(robot.getBasicTimeStep()); dt=dt_ms/1000
meta=json.loads(robot.getCustomData()); scenario=meta['scenario']
kinematic=meta.get('mode')=='kinematic'
class IdealBelt:
    def __init__(self): self.speed=0; self.distance=0
    def setPosition(self,x): pass
    def setVelocity(self,x): self.speed=x
    def enable(self,x): pass
    def getValue(self): return self.distance
left=IdealBelt() if kinematic else robot.getDevice('left_motor')
right=IdealBelt() if kinematic else robot.getDevice('right_motor')
brush=robot.getDevice('brush')
for motor in [left,right,brush]: motor.setPosition(float('inf')); motor.setVelocity(0)
encL=left if kinematic else robot.getDevice('encoder_left')
encR=right if kinematic else robot.getDevice('encoder_right')
imu=robot.getDevice('imu'); gyro=robot.getDevice('gyro')
edgeL=robot.getDevice('edge_left'); edgeR=robot.getDevice('edge_right')
receiver=robot.getDevice('station_link'); emitter=robot.getDevice('telemetry')
for dev in [encL,encR,imu,edgeL,edgeR,receiver]: dev.enable(dt_ms)
if not kinematic: gyro.enable(dt_ms)
nozzles=[robot.getDevice('nozzle_'+str(i)) for i in range(5)]
keyboard=robot.getKeyboard(); keyboard.enable(dt_ms)
state='BEKLEME'; reason='initializing'; phase=''; direction=1; row=0
u,v=meta['start_u'],meta['start_v']; yaw=meta['start_heading']
prevL=prevR=None; v_cmd=0; actual_start=None; last_ack=-10; pump_ready=False
last_telemetry=-1; started_once=False; init_complete=False; manual_start=False
climb_goal=u+S['initial_climb_m']; line_u=u; yaw_integral=0; prev_error=0
valve=False; brush_on=False; armed=False

def transition(next_state, why):
    global state,reason,yaw_integral,prev_error
    print(f'[{robot.getTime():7.3f}] {state} -> {next_state}: {why}',flush=True)
    state=next_state; reason=why; yaw_integral=0; prev_error=0

while robot.step(dt_ms)!=-1:
    t=robot.getTime()
    if kinematic:
        left.distance+=left.speed*dt; right.distance+=right.speed*dt
    while receiver.getQueueLength():
        try:
            msg=json.loads(receiver.getString())
            if msg.get('kind')=='pump_ack': last_ack=t; pump_ready=bool(msg.get('ready'))
            if msg.get('kind')=='estop': transition('ACIL_DURUS','E_STOP_INJECTED')
        except (ValueError,TypeError): pass
        receiver.nextPacket()
    key=keyboard.getKey()
    if key in [ord('E'),27]: transition('ACIL_DURUS','MANUAL_E_STOP')
    if key in [ord('S'),32]: manual_start=True
    if key==ord('R') and state=='ACIL_DURUS':
        transition('BEKLEME','manual reset; S to start'); manual_start=False
    l,r=encL.getValue(),encR.getValue(); rp=imu.getRollPitchYaw()
    imu_yaw=surface_yaw(rp)+S['imu_bias_rad_s']*t
    if prevL is not None:
        dl=l-prevL; dr=r-prevR; ds=(dl+dr)/2  # Track PositionSensor reports metres
        pred=yaw+(dr-dl)/P['track_centres_m']
        fused=pred+.98*wrap(imu_yaw-pred)
        mid=yaw+wrap(fused-yaw)/2
        u+=ds*math.cos(mid); v+=ds*math.sin(mid); yaw=fused
    else: yaw=imu_yaw
    prevL,prevR=l,r
    dL,dR=edgeL.getValue(),edgeR.getValue()
    panel_ok=(.015<dL<.18 and .015<dR<.18)
    finite=all(math.isfinite(x) for x in [l,r,*rp,dL,dR])
    if t>1:
        if not finite: transition('ACIL_DURUS','NONFINITE_SENSOR') if state!='ACIL_DURUS' else None
        elif not panel_ok and state!='ACIL_DURUS': transition('ACIL_DURUS','EDGE_PANEL_LOST')
    if state not in ['BEKLEME','ACIL_DURUS','TAMAMLANDI'] and t-last_ack>S['pump_ack_timeout_s']:
        transition('ACIL_DURUS','PUMP_ACK_TIMEOUT')
    target_yaw=yaw; wanted_v=0; valve=brush_on=False
    if state=='BEKLEME' and t>1.2 and panel_ok and pump_ready:
        if not started_once or manual_start:
            started_once=True; manual_start=False; actual_start=t
            climb_goal=u+S['initial_climb_m']
            if scenario=='edge': transition('KENAR_TESTI','isolated front-laser safety test')
            else: transition('KURU_TIRMANMA','dry approach')
    if state=='KURU_TIRMANMA':
        wanted_v=P['speed_m_s']; target_yaw=0
        if scenario=='straight':
            if t-actual_start>=S['straight_duration_s']: transition('TAMAMLANDI','straight test complete')
        elif u>=climb_goal: phase='align'; transition('YAY_DONUS','initial forward 90-degree alignment')
    elif state=='KENAR_TESTI':
        wanted_v=P['speed_m_s']; target_yaw=math.pi/2
        # Only this explicitly fault-isolation test bypasses planned-end guard.
        # Front lasers remain active; brush/valve are always off.
    elif state=='YATAY_TEMIZLIK':
        wanted_v=P['speed_m_s']
        target_yaw=direction*(math.pi/2-math.atan2(1.2*(line_u-u),.5))
        brush_on=valve=pump_ready and t-last_ack<=S['pump_ack_timeout_s']
        # Early turning line is deliberate: 28 cm is not sufficient for R=0.5.
        if direction*v>=S['row_end_v_m']:
            brush_on=valve=False
            if row>=S['rows']-1: transition('TAMAMLANDI','3 demonstration rows complete; not full coverage proof')
            elif turn_fits(u,v,yaw,-direction):
                phase='row'; transition('YAY_DONUS','swept envelope checked with 50 mm allowance')
            else: transition('ACIL_DURUS','TURN_ENVELOPE_REJECTED')
    elif state=='YAY_DONUS':
        wanted_v=P['speed_m_s']
        target_yaw=math.pi/2 if phase=='align' else 0
        if abs(wrap(target_yaw-yaw))<.018:
            if phase=='align':
                line_u=u; transition('YATAY_TEMIZLIK','lateral heading aligned')
            else: transition('UST_SATIRA_GECIS','first quarter-circle complete')
    elif state=='UST_SATIRA_GECIS':
        wanted_v=P['speed_m_s']; target_yaw=-direction*math.pi/2
        if abs(wrap(target_yaw-yaw))<.018:
            direction=-direction; row+=1; line_u=u
            transition('YATAY_TEMIZLIK','next sparse demonstration row aligned')
    if state in ['BEKLEME','ACIL_DURUS','TAMAMLANDI']:
        wanted_v=0; valve=brush_on=False
    if scenario!='edge' and wanted_v>0 and not on_panel(body_corners(u,v,yaw,.03)):
        transition('ACIL_DURUS','ODOMETRY_FOOTPRINT_LIMIT'); wanted_v=0; valve=brush_on=False
    if not panel_ok and t>1: wanted_v=0; valve=brush_on=False
    # Forward-only, limited acceleration and curvature; no pivot/reverse.
    step=P['accel_m_s2']*dt
    v_cmd=clamp(wanted_v,v_cmd-step,v_cmd+step)
    if state=='ACIL_DURUS': v_cmd=0
    error=wrap(target_yaw-yaw)
    yaw_integral=clamp(yaw_integral+error*dt,-.3,.3)
    w=clamp(2.0*error+.15*yaw_integral,-v_cmd/P['turn_radius_m'],v_cmd/P['turn_radius_m'])
    v_left=max(0,v_cmd-P['track_centres_m']*w/2)
    v_right=max(0,v_cmd+P['track_centres_m']*w/2)
    left.setVelocity(v_left); right.setVelocity(v_right)
    brush.setVelocity(P['brush_rpm']*2*math.pi/60 if brush_on else 0)
    for led in nozzles: led.set(1 if valve else 0)
    if t-last_telemetry>=.032:
        payload={'state':state,'reason':reason,'u_hat':u,'v_hat':v,'yaw':yaw,
                 'vl':v_left,'vr':v_right,'brush':brush_on,'valve':valve,
                 'edge_l':dL,'edge_r':dR,'row':row,'pump_ok':t-last_ack<=S['pump_ack_timeout_s'],
                 'enc_l_m':l,'enc_r_m':r}
        emitter.send(json.dumps(payload).encode('utf-8')); last_telemetry=t
