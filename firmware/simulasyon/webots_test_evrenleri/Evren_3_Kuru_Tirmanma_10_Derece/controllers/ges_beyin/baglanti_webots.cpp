// ============================================================================
//  baglanti_webots.cpp  -  SANAL SENSÖRLER VE TUŞLAR
//  Lazerler ve IMU, Webots sahnesinden gerçekten ölçülür. Enkoderleri ve "pompa
//  hazır" bilgisini gözlemci yollar. Robotun gerçek konumu beyne HİÇ verilmez.
// ============================================================================
#include "baglanti_webots.h"
#include <webots/DistanceSensor.hpp>          // Ön kenar lazerleri.
#include <webots/Emitter.hpp>                 // Gözlemciye mesaj.
#include <webots/InertialUnit.hpp>            // BNO055'in yerine.
#include <webots/Keyboard.hpp>
#include <webots/LED.hpp>                     // Beş su memesi.
#include <webots/Motor.hpp>                   // Fırça.
#include <webots/Receiver.hpp>                // Gözlemciden mesaj.
#include <webots/Robot.hpp>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <sstream>
#include <string>

using namespace webots;

constexpr double PI = 3.14159265358979;
constexpr double FIRCA_RAD_S = 120 * 2 * PI / 60;   // 120 dev/dk hedefi.
constexpr double KOSE_EN_AZ_M = 0.015, KOSE_EN_COK_M = 0.18;   // LV-H37 bu aralıkta cam görür (kabul).
constexpr double ORTA_EN_AZ_M = 0.035, ORTA_EN_COK_M = 0.25;   // LR-ZB250AN katalog aralığı.
constexpr double POMPA_OMRU_S = 0.25;         // Bundan eski "pompa hazır" sayılmaz.
constexpr double HAZIRLIK_S = 0.5;            // İlk ölçümler otursun.
// Sanal INA226. Güçler Rev5 bütçesinden, ÖLÇÜM DEĞİL. Gerilim ve direnç varsayım.
constexpr double GUC_BEKLE_W = 16, GUC_DONUS_W = 35, GUC_TEMIZLIK_W = 44, GUC_YURUME_W = 50;
constexpr double AKU_BOS_V = 25.0, AKU_IC_DIRENC = 0.10, SIKISMA_A = 4.0, BITIK_AKU_V = 20.0;

static Robot* robot;
static int adim_ms;
static double egim_rad;                       // Panel eğimi, sahnedeki customData'dan.
static Motor* firca;
static DistanceSensor *solLazer, *ortaLazer, *sagLazer;
static InertialUnit* imu;
static Receiver* alici;
static Emitter* verici;
static LED* memeler[5];
static Keyboard* klavye;
static Cikislar sonEmir;
static double solEnk_m = 0, sagEnk_m = 0, sonPompa_s = -10, aku_V = AKU_BOS_V, aku_A = 0;

void baglantiKur() {
  robot = new Robot();
  adim_ms = (int)robot->getBasicTimeStep();
  egim_rad = std::atof(robot->getCustomData().c_str()) * PI / 180;
  firca = robot->getMotor("brush");
  firca->setPosition(INFINITY);               // Açıya gitme, sürekli dön.
  firca->setVelocity(0);
  solLazer = robot->getDistanceSensor("edge_left");
  ortaLazer = robot->getDistanceSensor("edge_center");
  sagLazer = robot->getDistanceSensor("edge_right");
  for (DistanceSensor* l : {solLazer, ortaLazer, sagLazer}) l->enable(adim_ms);
  imu = robot->getInertialUnit("imu");
  imu->enable(adim_ms);
  alici = robot->getReceiver("station_link");
  alici->enable(adim_ms);
  verici = robot->getEmitter("telemetry");
  klavye = robot->getKeyboard();
  klavye->enable(adim_ms);
  for (int i = 0; i < 5; i++) memeler[i] = robot->getLED("nozzle_" + std::to_string(i));
}

bool zamaniIlerlet() { return robot->step(adim_ms) != -1; }

static double yuzeyAcisi() {                  // IMU açılarından panel üstündeki yönü bul.
  const double* a = imu->getRollPitchYaw();
  const double x = std::cos(a[2]) * std::cos(a[1]), y = std::sin(a[2]) * std::cos(a[1]), z = -std::sin(a[1]);
  return std::atan2(y, std::cos(egim_rad) * x + std::sin(egim_rad) * z);
}
static bool arada(double x, double alt, double ust) { return x > alt && x < ust; }

// Otomatik testte tuşa basılmış gibi yapar. Örnek: GES_TUSLAR="1:S 30:E 32:R 40-41:J"
static bool testTusu(char tus, double t) {
  static const char* yazi = std::getenv("GES_TUSLAR");
  if (!yazi) return false;
  std::istringstream liste(yazi);
  for (std::string p; liste >> p;) {
    if (p.back() != tus) continue;
    const double bas = std::atof(p.c_str());
    const size_t cizgi = p.find('-');
    const double son = cizgi == std::string::npos ? bas + 0.05 : std::atof(p.c_str() + cizgi + 1);
    if (t >= bas && t < son) return true;
  }
  return false;
}

static void akuyuHesapla(bool sikisma, bool akuBitik) {
  double guc = GUC_BEKLE_W;
  if (sonEmir.motorIzni) {
    const bool donuyor = std::fabs(sonEmir.sagHiz - sonEmir.solHiz) > 0.02;
    guc = sonEmir.firca ? GUC_TEMIZLIK_W : (donuyor ? GUC_DONUS_W : GUC_YURUME_W);
  }
  aku_A = guc / AKU_BOS_V + (sikisma && sonEmir.motorIzni ? SIKISMA_A : 0);
  aku_V = (akuBitik ? BITIK_AKU_V : AKU_BOS_V) - AKU_IC_DIRENC * aku_A;
}

Girdiler girdileriOku() {
  const double t = robot->getTime();
  while (alici->getQueueLength() > 0) {       // "E sol sag": enkoderler. "P": pompa hazır.
    const std::string m((const char*)alici->getData(), alici->getDataSize());
    if (m[0] == 'E') std::sscanf(m.c_str() + 1, "%lf %lf", &solEnk_m, &sagEnk_m);
    if (m[0] == 'P') sonPompa_s = t;
    alici->nextPacket();
  }
  bool tus[128] = {};
  for (int k = klavye->getKey(); k != -1; k = klavye->getKey()) if (k > 0 && k < 128) tus[k] = true;
  for (char k : {'S', 'R', 'E', 'A', 'W', 'D', 'J', 'B', 'P'}) if (testTusu(k, t)) tus[(int)k] = true;

  Girdiler g;
  g.simdi_ms = g.veriZamani_ms = (unsigned long)std::lround(t * 1000);
  g.acilStop = tus['E'];
  static bool sOnce = false, rOnce = false;   // Basılı tutmak tek basış sayılır.
  g.baslat = tus['S'] && !sOnce && t > HAZIRLIK_S;
  g.reset = tus['R'] && !rOnce;
  sOnce = tus['S'];
  rOnce = tus['R'];

  g.panelSol = arada(solLazer->getValue(), KOSE_EN_AZ_M, KOSE_EN_COK_M) && !tus['A'];
  g.panelOrta = arada(ortaLazer->getValue(), ORTA_EN_AZ_M, ORTA_EN_COK_M) && !tus['W'];
  g.panelSag = arada(sagLazer->getValue(), KOSE_EN_AZ_M, KOSE_EN_COK_M) && !tus['D'];
  g.pompaHazir = t - sonPompa_s <= POMPA_OMRU_S && !tus['P'];
  akuyuHesapla(tus['J'], tus['B']);
  g.gucTamam = true;
  g.aku_V = (float)aku_V;
  g.aku_A = (float)aku_A;
  g.yaw_rad = (float)yuzeyAcisi();
  g.imuTamam = std::isfinite(g.yaw_rad);
  g.solYol_m = (float)solEnk_m;
  g.sagYol_m = (float)sagEnk_m;
  if (t < HAZIRLIK_S) {                       // Sensörler daha ölçmedi, arıza sayma.
    g.panelSol = g.panelOrta = g.panelSag = g.imuTamam = true;
    if (!std::isfinite(g.yaw_rad)) g.yaw_rad = 0;
  }
  return g;
}

void cikislariUygula(const Beyin& b, const Cikislar& c) {
  sonEmir = c;
  if (!c.motorIzni) sonEmir.solHiz = sonEmir.sagHiz = 0;   // İzin yoksa palet dönmez.
  firca->setVelocity(c.firca ? FIRCA_RAD_S : 0);
  for (LED* m : memeler) m->set(c.vana ? 1 : 0);
  char m[256];
  std::snprintf(m, sizeof m, "%.6f %.6f %d %d %s %s %d %.4f %.2f %.2f %.3f", sonEmir.solHiz, sonEmir.sagHiz,
                c.firca, c.vana, durumAdi(b.durum()), b.neden(), b.satir() + 1, b.dikey(), aku_V, aku_A,
                b.kullanilan_Wh());
  verici->send(m, (int)std::strlen(m) + 1);
}
