// ============================================================================
//  ges_gozlemci.cpp  -  GERÇEĞİN YERİNE GEÇEN KISIM
//  1. Beynin palet emirlerini alır, robot_modeli.h ile hareketi hesaplar.
//  2. Robotu sahnede o konuma taşır, enkoder ve pompa bilgisini robota yollar.
//  3. Temizlenen yeri boyar, kapsamayı sayar, ekrana ve logs klasörüne yazar.
//  Beyne gerçek konumu söylemez, rotasını düzeltmez.
// ============================================================================
#include "panel_haritasi.h"
#include "robot_modeli.h"
#include <webots/Emitter.hpp>
#include <webots/Field.hpp>
#include <webots/Node.hpp>
#include <webots/Receiver.hpp>
#include <webots/Supervisor.hpp>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <set>
#include <string>

using namespace webots;

constexpr double PANEL_Z = 1.0, KOK_YUKSEKLIK = 0.036;   // Sahnedeki panel ortası ve robot kökü.

struct Bilgi {                                // Robottan gelen son mesaj.
  double sol = 0, sag = 0, dikey = 0, V = 0, A = 0, Wh = 0;
  int firca = 0, vana = 0, satir = 1;
  char durum[32] = "BEKLEME", neden[40] = "ACILIS";
};

static const std::map<std::string, std::string> DURUM_TR = {
  {"BEKLEME", "BEKLİYOR (S'ye bas)"}, {"SATIR_TEMIZLIK", "Sırayı temizliyor"},
  {"KENARDAN_GERI", "Kenarı gördü, çekiliyor"}, {"YUKARI_DONUS", "Yerinde yukarı dönüyor"},
  {"KURU_TIRMANMA", "Kuru tırmanıyor"}, {"SATIRA_DONUS", "Yeni sıraya dönüyor"},
  {"SATIR_BASI", "Sıranın başını temizliyor"}, {"KISA_GERI", "Kenardan biraz çekiliyor"},
  {"TERS_DONUS", "Öteki yöne dönüyor"}, {"GOREV_BITTI", "GÖREV BİTTİ"},
  {"ACIL_DURUS", "DURDU: önce R, sonra S"}};

int main() {
  setvbuf(stdout, nullptr, _IONBF, 0);
  Supervisor sim;
  const int ms = (int)sim.getBasicTimeStep();
  const double dt = ms / 1000.0;
  RobotModeli robot;
  robot.egim = std::atof(sim.getCustomData().c_str());   // Sahnenin eğimi.
  robot.u = BASLA_U; robot.v = BASLA_V; robot.aci = BASLA_ACI;
  const double ce = std::cos(robot.egim * M_PI / 180), se = std::sin(robot.egim * M_PI / 180);
  PanelHaritasi harita;
  const auto surtunme = [&](double u, double v) { return harita.islak(u, v) ? MU_ISLAK : MU_KURU; };

  Node* ges = sim.getFromDef("GES");
  Field *konum = ges->getField("translation"), *yon = ges->getField("rotation");
  Field* hortum = sim.getFromDef("HOSE_POINTS")->getField("point");
  Field* izler = sim.getFromDef("CLEANING_TRAIL")->getField("children");
  Receiver* alici = sim.getReceiver("telemetry_in");
  Emitter* verici = sim.getEmitter("station_out");
  alici->enable(ms);

  const bool test = std::getenv("GES_TEST_RUN") != nullptr;   // Test bitince Webots kapanır.
  const std::string ad = std::getenv("GES_RUN_TAG") ? std::getenv("GES_RUN_TAG") : "son_kosu";
  const std::string kok = "../../logs/" + ad;
  std::set<int> fotograflar;                  // GES_FOTO="20 600": bu saniyelerde ekran görüntüsü.
  if (const char* f = std::getenv("GES_FOTO"))
    for (char* p = std::strtok(const_cast<char*>(f), " "); p; p = std::strtok(nullptr, " ")) fotograflar.insert(std::atoi(p));
  const bool iziCiz = !test || !fotograflar.empty();   // Fotoğrafsız testte yeşil iz çizme, hızlansın.
  std::FILE* csv = std::fopen((kok + ".csv").c_str(), "w");
  if (csv) std::fprintf(csv, "t_s,durum,neden,satir,u_m,v_m,aci_derece,u_tahmin_m,hiz_m_s,sol_emir,sag_emir,firca,su,kapsama_yuzde,aku_V,aku_A,Wh,tork_Nm\n");

  Bilgi b;
  std::string oncekiDurum;
  double sonKayit = -1, sonYazi = -1, sonPompa = -1, izU = 99, izV = 99, durusBasi = -1;
  double enSuluTirmanma = 0, enCokCikis = 0;  // Kontrol: su kapalıyken tırmandı mı, palet camdan çıktı mı?
  bool ozetYazildi = false;
  for (long adim = 0; sim.step(ms) != -1; adim++) {
    const double t = sim.getTime();
    while (alici->getQueueLength() > 0) {
      std::sscanf((const char*)alici->getData(), "%lf %lf %d %d %31s %39s %d %lf %lf %lf %lf", &b.sol, &b.sag,
                  &b.firca, &b.vana, b.durum, b.neden, &b.satir, &b.dikey, &b.V, &b.A, &b.Wh);
      alici->nextPacket();
    }
    const std::string durum = b.durum;

    // ---------------------------------------------------- hareket ve sahne
    robot.adim(b.sol, b.sag, b.firca, dt, surtunme);
    const double c = std::cos(robot.aci), s = std::sin(robot.aci);
    const double xyz[3] = {ce * robot.u - se * KOK_YUKSEKLIK, robot.v, PANEL_Z + se * robot.u + ce * KOK_YUKSEKLIK};
    konum->setSFVec3f(xyz);
    // Önce panel üstünde dön (z ekseni), sonra panel kadar yat (-y ekseni): iki kuaterniyonun çarpımı.
    const double e = -robot.egim * M_PI / 360, a = robot.aci / 2;
    const double w = std::cos(e) * std::cos(a), x = std::sin(e) * std::sin(a), y = std::sin(e) * std::cos(a), z = std::cos(e) * std::sin(a);
    const double boy = std::sqrt(x * x + y * y + z * z);
    const double donus[4] = {boy > 1e-9 ? x / boy : 0, boy > 1e-9 ? y / boy : 0, boy > 1e-9 ? z / boy : 1, 2 * std::atan2(boy, w)};
    yon->setSFRotation(donus);

    // ---------------------------------------------------- robota giden bilgi
    char m[96];
    std::snprintf(m, sizeof m, "E %.7f %.7f", robot.solEnk, robot.sagEnk);
    verici->send(m, (int)std::strlen(m) + 1);
    if (t - sonPompa >= 0.08) { verici->send("P", 2); sonPompa = t; }

    // ---------------------------------------------------- temizlenen yer
    if (b.firca && b.vana) {
      if (adim % 4 == 0) harita.fircala(robot.u, robot.v, robot.aci);
      if (iziCiz && std::hypot(robot.u - izU, robot.v - izV) > 0.15) {
        const double fu = robot.u + 0.30 * c, fv = robot.v + 0.30 * s;
        char iz[512];
        std::snprintf(iz, sizeof iz,
          "Pose { translation %f %f %f rotation %f %f %f %f children [ Shape { castShadows FALSE appearance PBRAppearance "
          "{ baseColor 0.10 0.70 0.45 transparency 0.45 roughness 0.3 metalness 0 } geometry Box { size 0.155 0.45 0.001 } } ] }",
          ce * fu - se * 0.003, fv, PANEL_Z + se * fu + ce * 0.003, donus[0], donus[1], donus[2], donus[3]);
        izler->importMFNodeFromString(-1, iz);
        izU = robot.u; izV = robot.v;
      }
    }
    if (durum == "KURU_TIRMANMA" && b.vana) enSuluTirmanma += dt;
    for (double px : {-0.232, 0.232}) for (double py : {-0.237, 0.237})
      enCokCikis = std::max({enCokCikis, std::fabs(robot.u + c * px - s * py) - 2.4, std::fabs(robot.v + s * px + c * py) - 2.5});

    // ---------------------------------------------------- kayıt ve ekran
    if (durum != oncekiDurum) {
      std::printf("  gercek konum: u=%+.3f v=%+.3f aci=%+.0f  kapsama %.1f%%  [%s]\n", robot.u, robot.v, robot.aci * 57.2958,
                  100 * harita.oran(), b.neden);
      oncekiDurum = durum;
    }
    if (csv && t - sonKayit >= 0.0999) {
      std::fprintf(csv, "%.2f,%s,%s,%d,%.4f,%.4f,%.2f,%.4f,%.4f,%.4f,%.4f,%d,%d,%.2f,%.2f,%.2f,%.3f,%.3f\n", t, b.durum, b.neden, b.satir,
                   robot.u, robot.v, robot.aci * 57.2958, BASLA_U + b.dikey, std::hypot(robot.Vu, robot.Vv), b.sol, b.sag,
                   b.firca, b.vana, 100 * harita.oran(), b.V, b.A, b.Wh, robot.enBuyukTork);
      sonKayit = t;
    }
    if (t - sonYazi >= 0.1) {
      const double sonHortum[3] = {xyz[0], xyz[1], xyz[2] + 0.08};
      hortum->setMFVec3f(3, sonHortum);
      const auto tr = DURUM_TR.find(durum);
      const bool durmus = durum == "ACIL_DURUS";
      char m0[160], m2[160], m3[160], m4[160], m5[160];
      std::snprintf(m0, sizeof m0, "Panel %.0f°   Sıra %d   Süre %.0f s", robot.egim, b.satir, t);
      std::snprintf(m2, sizeof m2, "Sebep: %s", b.neden);
      std::snprintf(m3, sizeof m3, "Su: %s   Fırça: %s", b.vana ? "AÇIK" : "KAPALI", b.firca ? "DÖNÜYOR" : "DURUYOR");
      std::snprintf(m4, sizeof m4, "Temizlenen: %%%.1f", 100 * harita.oran());
      std::snprintf(m5, sizeof m5, "Akü modeli: %.1f V  %.1f A", b.V, b.A);
      const std::string yazilar[] = {EVREN_ADI, m0, tr != DURUM_TR.end() ? tr->second : durum, m2, m3, m4, m5, "",
        "S: başla / devam", "E: acil stop   R: reset", "A W D: sol, orta, sağ", "lazer kenar gördü", "Basılı tut:",
        "J motor sıkıştı", "B akü bitti", "P pompa koptu"};
      for (int i = 0; i < 16; i++)
        sim.setLabel(i, yazilar[i], 0.01, 0.02 + 0.045 * i, i == 2 ? 0.065 : 0.055,
                     i == 2 ? (durmus ? 0xC01010 : 0x0A5A30) : 0x102030, 0, "Arial");
      sonYazi = t;
    }
    if (!fotograflar.empty() && t >= *fotograflar.begin()) {
      sim.exportImage(kok + "_" + std::to_string(*fotograflar.begin()) + "s.png", 95);
      fotograflar.erase(fotograflar.begin());
    }

    // ---------------------------------------------------- bitiş özeti
    const bool durdu = durum == "GOREV_BITTI" || durum == "ACIL_DURUS";
    if (!durdu) { durusBasi = -1; ozetYazildi = false; continue; }
    if (durusBasi < 0) durusBasi = t;
    if (t - durusBasi > 1.0 && !ozetYazildi) {
      ozetYazildi = true;
      char o[600];
      std::snprintf(o, sizeof o,
        "Evren: %s\nEgim: %.0f derece\nSon durum: %s (%s)\nSure: %.1f s\nSira: %d\nKapsama: %.2f %%\n"
        "Gercek son konum: u=%.3f v=%.3f m\nBeynin yukseklik hatasi: %.3f m\nEn buyuk motor torku: %.2f Nm (Rev5 tasarim: 1.71)\n"
        "Enerji (guc butcesinden): %.1f Wh (kullanilabilir 92.4)\nSu acikken kuru tirmanma: %.2f s\nPalet kosesi camdan en cok disari: %.3f m\n",
        EVREN_ADI, robot.egim, b.durum, b.neden, t, b.satir, 100 * harita.oran(), robot.u, robot.v,
        BASLA_U + b.dikey - robot.u, robot.enBuyukTork, b.Wh, enSuluTirmanma, std::max(0.0, enCokCikis));
      std::printf("%s", o);
      if (std::FILE* f = std::fopen((kok + "_ozet.txt").c_str(), "w")) { std::fputs(o, f); std::fclose(f); }
      if (csv) std::fflush(csv);
    }
    if (test && t - durusBasi > 8.0) { if (csv) std::fclose(csv); csv = nullptr; sim.simulationQuit(0); break; }
  }
  if (csv) std::fclose(csv);
  return 0;
}
