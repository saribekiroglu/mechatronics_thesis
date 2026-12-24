/* ESP32-WROOM-32D, Arduino-ESP32 3.x sunum iskeleti.
   Donanim surucusu degildir: sensor/PCNT/ESP-NOW adaptoru tamamlanmadan
   readInputs() false doner, motor EN ve valf kapali kalir.
   Pinler ORNEKTIR; ekip semasi ile eslestirilmeden robota yuklenmez.
   E-Stop + harici watchdog motor barasini CPU'dan bagimsiz keser.
*/
#include <Arduino.h>
#include <Wire.h>
#include <math.h>

enum State { BEKLEME, KURU_TIRMANMA, YATAY_TEMIZLIK,
             YAY_DONUS, UST_SATIRA_GECIS, ACIL_DURUS };
State state=BEKLEME;
// Rev5: v/r geri hesap, B plaka zincirinden turetilmis; CAD/olcum teyidi gerekir.
constexpr float V=0.08f, B=0.439f, R=0.50f, PULLEY_R=0.032f;
constexpr float WMAX=V/R, APPROACH=0.28f; // 25-30 cm tetik bandi
constexpr uint32_t CONTROL_MS=10, SENSOR_MAX_AGE=100;
constexpr int RPWM[3]={25,27,13}, LPWM[3]={26,32,14};
constexpr int ENABLE_ALL=4, VALVE=16, WD_HEARTBEAT=17;
// I2C: SDA21/SCL22. Enkoder PCNT: A/B=34/35 ve 36/39 (harici pull-up).
// On lazerler PC817 sonrasi GPIO18/19. E-Stop zincir geri bildirimi GPIO23.
// MCP23017 kritik kenar/E-Stop yolunun yerine gecmez.
struct Inputs {
  uint32_t timestamp=0;
  bool start=false, reset=false, hardwareOK=false;
  bool frontPanelLeft=false, frontPanelRight=false;
  bool imuOK=false, powerOK=false, pumpLinkOK=false, pumpReady=false;
  bool mapValid=false, sweptEnvelopeOK=false, dryRouteOK=false;
  bool climbAndAlignmentDone=false, firstArcDone=false, nextRowAligned=false;
  bool missionDone=false;
  float remainingLine_m=0, yawRateCommand=0;
  int turnSign=1;
};
struct Outputs { float left=0, right=0; bool brush=false, valve=false, enable=false; };

bool readInputs(Inputs& in) {
  // INTEGRASYON: BNO055 IMUPLUS -> goreli yaw/yawRate.
  // PCNT -> her palet devir sayisi; Ntur cikis milinde x4 dahil sayim/devirdir.
  // s=2*pi*PULLEY_R*Nk/Ntur. INA226: Rshunt=0.075/50=0.0015 ohm.
  // ESP-NOW -> gecerli kimlik/sira numarali pompa ACK + yerel zaman damgasi.
  // Lazerler panel VAR/YOK verir; kenara 28 cm olcumunu enkoder/harita verir.
  // timestamp ancak butun gerekli okumalar tutarli/guncelse yenilenir.
  (void)in; return false;
}
bool planNextForwardTurn(Inputs& in) {
  // Harita + 60x48 cm dis zarf + firca/nozul cikintilari + konum belirsizligi
  // ile TUM manevranin supurulen alani kontrol edilir. R=0.50 m korunur.
  // Rota kuru olmali; H siniri, gecis mesafesi ve iki 90 derece yay onaylanmali.
  // 28 cm tek basina bu onayi vermez. Adaptorsuz iskelet hareket izni vermez.
  return in.sweptEnvelopeOK && in.dryRouteOK;
}
void advanceState(const Inputs& in) {
  if(state==ACIL_DURUS) {
    if(in.reset && in.hardwareOK && in.imuOK && in.powerOK &&
       in.frontPanelLeft && in.frontPanelRight) state=BEKLEME;
    return; // reset motoru otomatik yeniden baslatmaz
  }
  if(!in.hardwareOK || !in.imuOK || !in.powerOK ||
     !in.frontPanelLeft || !in.frontPanelRight ||
     (uint32_t)(millis()-in.timestamp)>SENSOR_MAX_AGE) {
    state=ACIL_DURUS; return;
  }
  switch(state) {
    case BEKLEME:
      if(in.start && in.mapValid && in.dryRouteOK) state=KURU_TIRMANMA;
      break;
    case KURU_TIRMANMA:
      // Baslangicta yatay seride hizalanma da ileri yay ile yapilir.
      if(in.climbAndAlignmentDone) state=YATAY_TEMIZLIK;
      break;
    case YATAY_TEMIZLIK:
      if(in.missionDone) state=BEKLEME;
      else if(!in.pumpLinkOK || !in.pumpReady) state=ACIL_DURUS;
      else if(in.remainingLine_m<=APPROACH) state=YAY_DONUS;
      break;
    case YAY_DONUS:
      if(!in.sweptEnvelopeOK || !in.dryRouteOK) state=ACIL_DURUS;
      else if(in.firstArcDone) state=UST_SATIRA_GECIS;
      break;
    case UST_SATIRA_GECIS:
      if(!in.sweptEnvelopeOK || !in.dryRouteOK) state=ACIL_DURUS;
      else if(in.nextRowAligned) state=YATAY_TEMIZLIK;
      break;
    default: state=ACIL_DURUS; break;
  }
}
Outputs makeOutputs(const Inputs& in) {
  Outputs o; float w=0;
  if(state==BEKLEME || state==ACIL_DURUS) return o;
  if(!in.mapValid || !in.dryRouteOK) return o;
  if(state==YAY_DONUS || state==UST_SATIRA_GECIS) {
    if(!(in.sweptEnvelopeOK && in.dryRouteOK)) return o;
    // 1. 90 derece yay, sonra planlayicinin duz/gecis/2. yay komutu.
    w=(state==YAY_DONUS) ? (in.turnSign>=0 ? WMAX : -WMAX)
                          : in.yawRateCommand;
  } else w=in.yawRateCommand;
  if(!isfinite(w)) return o;
  w=constrain(w,-WMAX,WMAX);
  o.left=V-B*w/2; o.right=V+B*w/2; // 0.04488...0.11512 m/s; geri yok
  o.enable=true;
  o.brush=(state==YATAY_TEMIZLIK && in.pumpReady && in.pumpLinkOK);
  o.valve=o.brush;
  return o;
}
bool speedLoopsToDuty(float left,float right,int& dL,int& dR) {
  // Her palet PCNT hiz geri beslemeli PI/PID -> ileri PWM.
  // Motor gerilimi/devir/PWM iliskisi kalibre edilmeden sabit PWM uydurulmaz.
  (void)left; (void)right; dL=0; dR=0; return false;
}
int brushSpeedDuty() { return 0; } // 120 rpm hedefi: Rev5 23.87 rpm motor icin ~5.03 aktarim dogrulanmadi
void allOff() {
  digitalWrite(ENABLE_ALL,LOW); digitalWrite(VALVE,LOW);
  for(int i=0;i<3;++i) { ledcWrite(RPWM[i],0); ledcWrite(LPWM[i],0); }
}
bool applyOutputs(const Outputs& o) {
  if(!o.enable) { allOff(); return true; }
  int dL=0,dR=0;
  if(!speedLoopsToDuty(o.left,o.right,dL,dR)) { allOff(); return false; }
  if(dL<0 || dR<0) { allOff(); return false; }
  ledcWrite(RPWM[0],constrain(dL,0,1023)); ledcWrite(LPWM[0],0);
  ledcWrite(RPWM[1],constrain(dR,0,1023)); ledcWrite(LPWM[1],0);
  ledcWrite(RPWM[2],o.brush ? constrain(brushSpeedDuty(),0,1023) : 0);
  ledcWrite(LPWM[2],0); digitalWrite(VALVE,o.valve ? HIGH:LOW);
  digitalWrite(ENABLE_ALL,HIGH); return true;
}
bool pwmOK=false;
void setup() {
  Serial.begin(115200);
  pinMode(ENABLE_ALL,OUTPUT); pinMode(VALVE,OUTPUT); pinMode(WD_HEARTBEAT,OUTPUT);
  digitalWrite(ENABLE_ALL,LOW); digitalWrite(VALVE,LOW); digitalWrite(WD_HEARTBEAT,LOW);
  pwmOK=true;
  for(int i=0;i<3;++i) {
    // LEDC: 20 kHz / 10 bit, Arduino-ESP32 3.x pin tabanli API.
    pwmOK=ledcAttach(RPWM[i],20000,10) && pwmOK;
    pwmOK=ledcAttach(LPWM[i],20000,10) && pwmOK;
  }
  allOff(); Wire.begin(21,22); Wire.setTimeOut(10);
  // PCNT, BNO055(OPERATION_MODE_IMUPLUS), INA226, MCP23017, ESP-NOW init.
}
void loop() {
  static uint32_t last=0;
  const uint32_t now=millis();
  if((uint32_t)(now-last)<CONTROL_MS) return;
  last=now;
  Inputs in;
  if(!pwmOK || !readInputs(in)) { state=ACIL_DURUS; allOff(); return; }
  // Plan sertifikasi gerekiyorsa guvenlik cikisindan once degerlendir.
  if(state==YATAY_TEMIZLIK && in.remainingLine_m<=APPROACH)
    in.sweptEnvelopeOK=planNextForwardTurn(in);
  advanceState(in);
  if(!applyOutputs(makeOutputs(in))) { state=ACIL_DURUS; allOff(); return; }
  // Harici watchdog'a yalniz saglikli tam kontrol cevriminden sonra nabiz.
  if(state!=ACIL_DURUS) digitalWrite(WD_HEARTBEAT,!digitalRead(WD_HEARTBEAT));
  // ESP-NOW / telemetri: bloklamayan kuyruk, kontrol yolunda delay() yok.
}
