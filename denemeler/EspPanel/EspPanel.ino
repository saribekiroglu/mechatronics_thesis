/* EspPanel – ESP32'deki gerçek değerleri telefonda gösterir, Başlat / Durdur komutu alır.
   Kart: ESP32-WROOM-32D, Arduino-ESP32 4.0.0. Ek kütüphane gerekmez.

   Telefon "GES-Robotu" ağına bağlanır, tarayıcıda http://192.168.4.1 açılır.

   DENEME KODUDUR: motor sürmez. "Çalışıyor" durumu yalnız CALIS_PIN çıkışını açar
   (kart üstündeki LED). Durdur düğmesi acil stop DEĞİLDİR; acil stop kablolu kalır. */
#include <WiFi.h>
#include <WebServer.h>
#include <Wire.h>
#include "sayfa.h"
#if __has_include("secrets.h")
#include "secrets.h"
#else
#error "secrets.example.h dosyasini secrets.h adiyla kopyalayip sifreyi yazin"
#endif
static_assert(sizeof(AP_SIFRE) > 8, "secrets.h: AP_SIFRE en az 8 karakter olmali");

// ---- Ayarlar ----
const int CALIS_PIN = 2;                       // kart üstündeki LED
const int SDA_PIN = 21, SCL_PIN = 22;
const int KENAR_SOL_PIN = 34, KENAR_SAG_PIN = 35; // elektrik/ pin tablosu; PC817 çıkışı, LOW = panel var
const bool KENAR_TAKILI = false;               // Keyence sensörler bağlanınca true yapın
const uint8_t INA_ADRES = 0x40;
const float SONT_OHM = 0.075f / 50.0f;         // 50 A / 75 mV şönt
const uint32_t TELEFON_SURE_MS = 3000;         // bu süre telefondan istek gelmezse durur

WebServer sunucu(80);
bool calisiyor = false, inaVar = false;
float gerilim = 0, akim = 0, enerjiWh = 0;
uint32_t baslamaMs = 0, calismaMs = 0, sonIstekMs = 0, sonOlcumMs = 0, sonAramaMs = 0;
const char* olay = "Kart açıldı, komut bekliyor";

// ---- INA226 ----
bool inaOku(uint8_t reg, uint16_t& deger) {
  Wire.beginTransmission(INA_ADRES);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((int)INA_ADRES, 2) != 2) return false;
  deger = (uint16_t)Wire.read() << 8;
  deger |= (uint16_t)Wire.read();
  return true;
}
bool inaBul() {
  uint16_t kimlik;
  if (!inaOku(0xFE, kimlik) || kimlik != 0x5449) return false; // üretici kodu "TI"
  Wire.beginTransmission(INA_ADRES);
  Wire.write((uint8_t)0x00); Wire.write((uint8_t)0x45); Wire.write((uint8_t)0x27); // 16 ölçüm ortalaması, sürekli
  return Wire.endTransmission() == 0;
}
void olc() {
  uint32_t simdi = millis();
  if (!inaVar) {
    if (simdi - sonAramaMs < 3000) return;
    sonAramaMs = simdi;
    inaVar = inaBul();
    sonOlcumMs = simdi;
    return;
  }
  if (simdi - sonOlcumMs < 200) return;
  uint16_t hamV, hamS;
  if (!inaOku(0x02, hamV) || !inaOku(0x01, hamS)) { inaVar = false; return; } // sensör çıktı
  gerilim = hamV * 0.00125f;                     // 1,25 mV / adım
  akim = (int16_t)hamS * 0.0000025f / SONT_OHM;  // 2,5 uV / adım
  if (calisiyor) enerjiWh += gerilim * akim * (simdi - sonOlcumMs) / 3600000.0f;
  sonOlcumMs = simdi;
}

// ---- Başlat / durdur ----
bool panelVar(int pin) { return digitalRead(pin) == LOW; }
bool kenarUygun() { return !KENAR_TAKILI || (panelVar(KENAR_SOL_PIN) && panelVar(KENAR_SAG_PIN)); }

void durdur(const char* neden) {
  digitalWrite(CALIS_PIN, LOW);
  if (calisiyor) calismaMs = millis() - baslamaMs;
  calisiyor = false;
  olay = neden;
}
void baslat() {
  if (calisiyor) return;
  if (!kenarUygun()) { olay = "Başlamadı: kenar sensörü panel görmüyor"; return; }
  enerjiWh = 0; baslamaMs = millis(); calisiyor = true;
  olay = "Telefondan başlatıldı";
  digitalWrite(CALIS_PIN, HIGH);
}

// ---- Web ----
String sayiYaz(bool var, float x) { return var ? String(x, 3) : String("null"); }
String kenarYaz(int pin) { return KENAR_TAKILI ? String(panelVar(pin) ? "true" : "false") : String("null"); }
void veriGonder() {
  uint32_t gecen = calisiyor ? millis() - baslamaMs : calismaMs;
  String j = "{\"calisiyor\":";
  j += calisiyor ? "true" : "false";
  j += ",\"olay\":\"";       j += olay;
  j += "\",\"gerilim\":";    j += sayiYaz(inaVar, gerilim);
  j += ",\"akim\":";         j += sayiYaz(inaVar, akim);
  j += ",\"guc\":";          j += sayiYaz(inaVar, gerilim * akim);
  j += ",\"enerji\":";       j += sayiYaz(inaVar, enerjiWh);
  j += ",\"kenar_sol\":";    j += kenarYaz(KENAR_SOL_PIN);
  j += ",\"kenar_sag\":";    j += kenarYaz(KENAR_SAG_PIN);
  j += ",\"sure_s\":";       j += String((unsigned long)(gecen / 1000));
  j += "}";
  sunucu.sendHeader("Cache-Control", "no-store");
  sunucu.send(200, "application/json; charset=utf-8", j);
}

void setup() {
  pinMode(CALIS_PIN, OUTPUT);
  digitalWrite(CALIS_PIN, LOW); // elektrik gelince her zaman duruyor
  pinMode(KENAR_SOL_PIN, INPUT); // 34 ve 35'te dahili pull-up yok, kartta 10k var
  pinMode(KENAR_SAG_PIN, INPUT);
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);
  WiFi.mode(WIFI_AP);
  if (!WiFi.softAP(AP_ADI, AP_SIFRE)) Serial.println("Wi-Fi agi acilamadi");
  Serial.print("Adres: http://"); Serial.println(WiFi.softAPIP());
  sunucu.on("/", HTTP_GET, []() { sunucu.send_P(200, "text/html; charset=utf-8", SAYFA); });
  sunucu.on("/veri", HTTP_GET, []() { sonIstekMs = millis(); veriGonder(); });
  sunucu.on("/baslat", HTTP_POST, []() { sonIstekMs = millis(); baslat(); veriGonder(); });
  sunucu.on("/durdur", HTTP_POST, []() { sonIstekMs = millis(); durdur("Telefondan durduruldu"); veriGonder(); });
  sunucu.onNotFound([]() { sunucu.send(404, "text/plain", "yok"); });
  sunucu.begin();
}

void loop() {
  sunucu.handleClient();
  olc();
  if (calisiyor) {
    if (!kenarUygun()) durdur("Durdu: kenar sensörü panel görmüyor");
    else if (millis() - sonIstekMs > TELEFON_SURE_MS) durdur("Durdu: telefon bağlantısı kesildi");
  }
  delay(2);
}
