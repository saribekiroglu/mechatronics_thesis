/* ESP32-WROOM-32D, Arduino-ESP32 3.x sunum iskeleti.
   Donanim surucusu degildir: sensor/PCNT/ESP-NOW adaptoru tamamlanmadan
   readInputs() false doner, motor EN ve valf kapali kalir.
   Pinler elektrik/ nihai raporundaki Blok 5 tablosundandir (karar #24).
   E-Stop, K1/K2 roleleriyle motor barasini CPU'dan bagimsiz keser.
   Bagimsiz harici watchdog semada YOK. Motorlar enkoderli gelecek (karar #29),
   enkoder pinleri semada YOK: ikisi de acik konu.
   Geri gitme ve yerinde donus serbest (karar #28); kenar sensorleri hep etkin.
*/
#include <Arduino.h>
#include <Wire.h>
#include <math.h>

enum State { BEKLEME, KURU_TIRMANMA, YATAY_TEMIZLIK,
             YAY_DONUS, UST_SATIRA_GECIS, ACIL_DURUS };
State state=BEKLEME;
// Rev5: v/r geri hesap, B plaka zincirinden turetilmis; CAD/olcum teyidi gerekir.
constexpr float V=0.08f, B=0.439f, R=0.50f, PULLEY_R=0.032f;
constexpr float WMAX=V/R, VTRACK_MAX=V+B*WMAX/2; // palet ust hizi 0.11512 m/s
constexpr uint32_t REVERSE_WAIT_MS=500; // yon degisiminde bekleme (elektrik/ges_smoke_test.ino)
constexpr float APPROACH=0.28f; // 25-30 cm tetik bandi
constexpr uint32_t CONTROL_MS=10, SENSOR_MAX_AGE=100;
constexpr int NO_PIN=-1; // fircada LPWM fiziksel olarak GND'de
constexpr int RPWM[3]={25,32,27}, LPWM[3]={26,33,NO_PIN}; // sol, sag, firca
constexpr int EN_TRACK=18, EN_BRUSH=19, VALVE=23, LED_RUN=16, LED_ERR=17;
constexpr int START_PIN=13; // dahili pull-up, basinca 0
// PC817 girisleri: 0 = guvenli, 1 = DUR. Harici 10k pull-up var.
constexpr int REAR_EDGE=36, EDGE_L=34, EDGE_R=35, K1_OK=39;
// I2C: SDA21/SCL22, 100 kHz. GPIO4 buzzer, GPIO14 yedek.
// Raporun sinirlari: >27,0 V baslatma yok (26,8 V'ta izin), 22,8 V uyari,
// 21,6 V gorev sonu, toplam akim 1 s boyunca >7 A ise dur.
struct Inputs {
  uint32_t timestamp=0;
  bool start=false, reset=false, hardwareOK=false;
  bool frontPanelLeft=false, frontPanelRight=false, rearPanel=false;
  bool imuOK=false, powerOK=false, pumpLinkOK=false, pumpReady=false;
  bool mapValid=false, sweptEnvelopeOK=false, dryRouteOK=false;
  bool climbAndAlignmentDone=false, firstArcDone=false, nextRowAligned=false;
  bool missionDone=false;
  float remainingLine_m=0, yawRateCommand=0;
  // Donuste planlayicinin hizi: eksi = geri, 0 = yerinde donus (karar #28).
  float speedCommand=V;
  int turnSign=1;
};
struct Outputs { float left=0, right=0; bool brush=false, valve=false, enable=false; };

bool readInputs(Inputs& in) {
  // INTEGRASYON: BNO055 IMUPLUS -> goreli yaw/yawRate.
  // GPIO: hardwareOK=(K1_OK==0); frontPanelLeft/Right=(EDGE_L/R==0);
  // rearPanel=(REAR_EDGE==0). Kablo koparsa 1 okunur ve robot durur.
  // ACIK KONU: motor enkoderinin pinleri secilmedi. Secilince PCNT -> her palet devir sayisi; Ntur cikis milinde x4 dahil sayim/devirdir.
  // s=2*pi*PULLEY_R*Nk/Ntur. INA226: Rshunt=0.075/50=0.0015 ohm.
  // ESP-NOW -> gecerli kimlik/sira numarali pompa ACK + yerel zaman damgasi.
  // Kenar sensorleri panel VAR/YOK verir; kenara 28 cm olcumunu enkoder/harita verir.
  // timestamp ancak butun gerekli okumalar tutarli/guncelse yenilenir.
  (void)in; return false;
}
bool planNextTurn(Inputs& in) {
  // Harita + 60x48 cm dis zarf + firca/nozul cikintilari + konum belirsizligi
  // ile TUM manevranin supurulen alani kontrol edilir. Yay, geri veya yerinde donus olabilir.
  // Rota kuru olmali; H siniri, gecis mesafesi ve donus manevrasi onaylanmali.
  // 28 cm tek basina bu onayi vermez. Adaptorsuz iskelet hareket izni vermez.
  return in.sweptEnvelopeOK && in.dryRouteOK;
}
void advanceState(const Inputs& in) {
  if(state==ACIL_DURUS) {
    if(in.reset && in.hardwareOK && in.imuOK && in.powerOK &&
       in.frontPanelLeft && in.frontPanelRight && in.rearPanel) state=BEKLEME;
    return; // reset motoru otomatik yeniden baslatmaz
  }
  if(!in.hardwareOK || !in.imuOK || !in.powerOK ||
     !in.frontPanelLeft || !in.frontPanelRight || !in.rearPanel ||
     (uint32_t)(millis()-in.timestamp)>SENSOR_MAX_AGE) {
    state=ACIL_DURUS; return;
  }
  switch(state) {
    case BEKLEME:
      if(in.start && in.mapValid && in.dryRouteOK) state=KURU_TIRMANMA;
      break;
    case KURU_TIRMANMA:
      // Baslangicta yatay seride hizalanma da yapilir.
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
  Outputs o; float v=V, w=0;
  if(state==BEKLEME || state==ACIL_DURUS) return o;
  if(!in.mapValid || !in.dryRouteOK) return o;
  if(state==YAY_DONUS || state==UST_SATIRA_GECIS) {
    if(!(in.sweptEnvelopeOK && in.dryRouteOK)) return o;
    // Planlayici hiz + donus komutu verir. YAY_DONUS'ta komut yoksa R=0.50 m yay.
    v=in.speedCommand; w=in.yawRateCommand;
    if(state==YAY_DONUS && w==0 && v==V) w=in.turnSign>=0 ? WMAX : -WMAX;
  } else w=in.yawRateCommand;
  if(!isfinite(v) || !isfinite(w)) return o;
  if(state==KURU_TIRMANMA || state==YATAY_TEMIZLIK) w=constrain(w,-WMAX,WMAX);
  o.left=constrain(v-B*w/2,-VTRACK_MAX,VTRACK_MAX);
  o.right=constrain(v+B*w/2,-VTRACK_MAX,VTRACK_MAX);
  o.enable=true;
  o.brush=(state==YATAY_TEMIZLIK && in.pumpReady && in.pumpLinkOK);
  o.valve=o.brush;
  return o;
}
bool speedLoopsToDuty(float left,float right,int& dL,int& dR) {
  // Her palet PCNT hiz geri beslemeli PI/PID -> isaretli PWM (eksi = geri).
  // Motor gerilimi/devir/PWM iliskisi kalibre edilmeden sabit PWM uydurulmaz.
  (void)left; (void)right; dL=0; dR=0; return false;
}
int brushSpeedDuty() { return 0; } // 120 rpm hedefi: 100:1 motor (yukte 60 rpm) + 2:1 kasnak onerisi dogrulanmadi
void allOff() {
  digitalWrite(EN_TRACK,LOW); digitalWrite(EN_BRUSH,LOW); digitalWrite(VALVE,LOW);
  for(int i=0;i<3;++i) { ledcWrite(RPWM[i],0); if(LPWM[i]!=NO_PIN) ledcWrite(LPWM[i],0); }
}
// duty>0 RPWM, duty<0 LPWM. Yon degisirken once iki kanal da 500 ms sifirda kalir.
void driveTrack(int i,int duty) {
  static int lastDir[2]={0,0};
  static uint32_t lastRun[2]={0,0};
  const int dir=(duty>0)-(duty<0);
  if(dir!=0 && lastDir[i]!=0 && dir!=lastDir[i] &&
     (uint32_t)(millis()-lastRun[i])<REVERSE_WAIT_MS) duty=0;
  else if(dir!=0) { lastDir[i]=dir; lastRun[i]=millis(); }
  ledcWrite(RPWM[i],duty>0 ? constrain(duty,0,1023) : 0);
  ledcWrite(LPWM[i],duty<0 ? constrain(-duty,0,1023) : 0);
}
bool applyOutputs(const Outputs& o) {
  if(!o.enable) { allOff(); return true; }
  int dL=0,dR=0;
  if(!speedLoopsToDuty(o.left,o.right,dL,dR)) { allOff(); return false; }
  driveTrack(0,dL); driveTrack(1,dR);
  ledcWrite(RPWM[2],o.brush ? constrain(brushSpeedDuty(),0,1023) : 0);
  digitalWrite(VALVE,o.valve ? HIGH:LOW);
  digitalWrite(EN_BRUSH,o.brush ? HIGH:LOW);
  digitalWrite(EN_TRACK,HIGH); return true;
}
bool pwmOK=false;
void setup() {
  Serial.begin(115200);
  for(int p : {EN_TRACK,EN_BRUSH,VALVE,LED_RUN,LED_ERR}) { pinMode(p,OUTPUT); digitalWrite(p,LOW); }
  pinMode(START_PIN,INPUT_PULLUP);
  for(int p : {REAR_EDGE,EDGE_L,EDGE_R,K1_OK}) pinMode(p,INPUT);
  pwmOK=true;
  for(int i=0;i<3;++i) {
    // LEDC: 10 kHz / 10 bit (elektrik/ges_smoke_test.ino ile ayni), Arduino-ESP32 3.x pin tabanli API.
    pwmOK=ledcAttach(RPWM[i],10000,10) && pwmOK;
    if(LPWM[i]!=NO_PIN) pwmOK=ledcAttach(LPWM[i],10000,10) && pwmOK;
  }
  allOff(); Wire.begin(21,22,100000); Wire.setTimeOut(10);
  // BNO055(OPERATION_MODE_IMUPLUS), INA226, ESP-NOW init; enkoder pinleri secilince PCNT.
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
    in.sweptEnvelopeOK=planNextTurn(in);
  advanceState(in);
  if(!applyOutputs(makeOutputs(in))) { state=ACIL_DURUS; allOff(); return; }
  // Kart ici watchdog (esp_task_wdt) eklenince yalniz saglikli cevrim sonunda beslenir.
  digitalWrite(LED_RUN,state!=ACIL_DURUS ? HIGH:LOW);
  // ESP-NOW / telemetri: bloklamayan kuyruk, kontrol yolunda delay() yok.
}
