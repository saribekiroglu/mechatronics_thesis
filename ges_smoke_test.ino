/*
  GES Panel Temizleme Robotu - Wi-Fi Smoke Test Yazilimi
  Nihai Rapor (Revizyon A), Bolum 6 testleri icindir. Buzzer (BZ1 / GPIO4) iptal, kullanilmaz.

  Kart    : ESP32 Dev Module (ESP32-WROOM-32D)
  Paket   : "esp32 by Espressif Systems" 3.3.13
  Kutuphane: Ayrica kurulacak kutuphane YOK, hepsi kart paketiyle gelir.
  Telefon : Wi-Fi "GES_SMOKE_TEST", sifre "12345678", adres http://192.168.4.1

  USB takmadan once Q1 OFF. Yukleme bitince USB'yi sok, sonra Q1 ON.

  DIKKAT: Bu yazilim robot TAKOZDAYKEN kullanilir. Kenar sensorleri yalnizca ekranda
  gosterilir, motoru durdurmaz. Robotu panel ustunde bu yazilimla yurutme.

  Kirmizi LED (LED_ERR, GPIO17)            Yesil LED (LED_RUN, GPIO16)
    surekli yanik   : asiri akim, kilitli    surekli yanik : hazir (K1 cekili)
    cift flas       : INA226/VBAT okunmuyor  hizli         : motor veya valf calisiyor
    hizli (5 Hz)    : aku > 27,0V, kilitli   saniyede 1    : K1 kapali, Start bekliyor
    yavas (1 Hz)    : aku < 21,6V, gorev sonu
    2 sn'de 1 flas  : aku < 22,8V, uyari
*/

#include <Arduino.h>
#include <WiFi.h>
#include <Wire.h>
#include <esp_http_server.h>
#include <esp_task_wdt.h>
#include <soc/gpio_struct.h>

#if !defined(ESP_ARDUINO_VERSION_MAJOR) || ESP_ARDUINO_VERSION_MAJOR < 3
#error "Kart Yoneticisi'nden 'esp32 by Espressif Systems' 3.3.13 surumunu kur."
#endif
#if !CONFIG_IDF_TARGET_ESP32
#error "Kart olarak 'ESP32 Dev Module' sec."
#endif

// ---------------------------------------------------------------- Wi-Fi
static const char *AP_SSID = "GES_SMOKE_TEST";
static const char *AP_PASS = "12345678";  // en az 8 karakter

// ---------------------------------------------------------------- Pinler (Rapor, Bolum 2 / 5A)
static const uint8_t PIN_RPWM_L = 25, PIN_LPWM_L = 26, PIN_RPWM_R = 32, PIN_LPWM_R = 33;
static const uint8_t PIN_PWM_BRUSH = 27, PIN_EN_TRACK = 18, PIN_EN_BRUSH = 19, PIN_VALVE = 23;
static const uint8_t PIN_LED_RUN = 16, PIN_LED_ERR = 17;
static const uint8_t PIN_START = 13;                                                          // dahili pull-up, basinca 0
static const uint8_t PIN_REAR_EDGE = 36, PIN_EDGE_L = 34, PIN_EDGE_R = 35, PIN_K1_OK = 39;  // harici 10k pull-up
static const uint8_t PIN_SDA = 21, PIN_SCL = 22;
static const uint8_t NO_PIN = 255;

// ---------------------------------------------------------------- Sinirlar (Rapor, "Yazilima gececek sinirlar")
static const float SHUNT_OHM = 0.0015f;  // 50A / 75mV FL-2 sont. Karttaki R100 sokuk olmali.
static const float V_FULL_LOCK = 27.0f;  // ustunde motor baslatilmaz
static const float V_FULL_FREE = 26.8f;  // bu degere inince kilit acilir
static const float V_LOW_WARN = 22.8f;
static const float V_LOW_END = 21.6f;
static const float V_PRESENT = 18.0f;  // altindaysa olcum yok sayilir (Q1 OFF veya kablo 1.14 kopuk)
static const float I_LIMIT = 7.0f;
static const uint32_t I_LIMIT_MS = 1000;
static const uint32_t LOW_BATT_MS = 2000;     // kalkistaki kisa dususler uyari vermesin
static const uint32_t K1_SETTLE_MS = 200;     // K1 cekince bu kadar kararli kalmali
static const uint32_t REVERSE_WAIT_MS = 500;  // ters yone gecmeden once durma suresi
static const uint32_t SENSOR_STALE_MS = 500;  // INA226 bu kadar susarsa motorlar durur
static const uint32_t VALVE_MAX_MS = 60000;   // AC/KAPAT dugmesi icin ust sinir
static const uint32_t T10_MS = 600000;        // T3.15: 10 dakika
static const uint32_t T10_SKIP_MS = 3000;     // kalkis akimi maksimuma sayilmaz
static const uint32_t CMD_MAX_AGE_MS = 1500;  // Wi-Fi'da geciken baslatma komutu calistirilmaz

static const uint32_t PWM_HZ = 10000;  // BTS7960 en fazla 25 kHz. 10 kHz'te hafif otme normaldir.
static const uint8_t PWM_BITS = 10;
static const uint32_t PWM_MAX = (1u << PWM_BITS) - 1;
static const uint32_t WDT_MS = 2000;
static const uint32_t SAFETY_MS = 5;  // guvenlik gorevinin periyodu

// ---------------------------------------------------------------- Tipler
struct Motor {
  uint8_t rpwm;
  uint8_t lpwm;  // fircada NO_PIN (LPWM fiziksel olarak GND'de)
  bool active;
  int8_t pct;          // istenen: -100..+100
  int8_t outPct;       // su an pine yazili olan
  int8_t lastPct;      // en son donen yon
  uint32_t lastRunMs;  // en son dondugu an
  uint32_t startMs;
  uint32_t durMs;
};

enum CmdType : uint8_t { CMD_MOTOR, CMD_VALVE, CMD_VALVE_TOGGLE, CMD_T10, CMD_CLEAR };

struct Command {
  const char *id;
  CmdType type;
  uint8_t ch;
  int8_t pct;
  uint32_t ms;
};

struct T10Test {
  bool running;
  uint32_t startMs, elapsedMs;
  float v0, vNow, dropMax, iMax;
  const char *result;
};

enum { M_LEFT, M_RIGHT, M_BRUSH, M_COUNT };

// Telefon yalnizca bu listedeki komutlari calistirabilir. Sure ve hiz disaridan verilemez.
static const Command COMMANDS[] = {
  { "sol_ileri20", CMD_MOTOR, M_LEFT, 20, 2000 },
  { "sol_geri20", CMD_MOTOR, M_LEFT, -20, 2000 },
  { "sol_ileri100", CMD_MOTOR, M_LEFT, 100, 5000 },
  { "sag_ileri20", CMD_MOTOR, M_RIGHT, 20, 2000 },
  { "sag_geri20", CMD_MOTOR, M_RIGHT, -20, 2000 },
  { "sag_ileri100", CMD_MOTOR, M_RIGHT, 100, 5000 },
  { "firca20", CMD_MOTOR, M_BRUSH, 20, 2000 },
  { "firca100", CMD_MOTOR, M_BRUSH, 100, 5000 },
  { "valf_3sn", CMD_VALVE, 0, 0, 3000 },
  { "valf_degis", CMD_VALVE_TOGGLE, 0, 0, VALVE_MAX_MS },
  { "test10", CMD_T10, 0, 0, T10_MS },
  { "hata_sil", CMD_CLEAR, 0, 0, 0 },
};
static const uint8_t COMMAND_COUNT = sizeof(COMMANDS) / sizeof(COMMANDS[0]);

// ---------------------------------------------------------------- Durum
// Cikislara YALNIZCA guvenlik gorevi yazar. Olcumleri loop(), istekleri web sunucusu birakir.
static Motor motors[M_COUNT] = {
  { PIN_RPWM_L, PIN_LPWM_L, false, 0, 0, 0, 0, 0, 0 },
  { PIN_RPWM_R, PIN_LPWM_R, false, 0, 0, 0, 0, 0, 0 },
  { PIN_PWM_BRUSH, NO_PIN, false, 0, 0, 0, 0, 0, 0 },
};
static bool valveActive = false;
static uint32_t valveStartMs = 0, valveDurMs = 0;
static T10Test t10 = { false, 0, 0, 0, 0, 0, 0, "Henüz yapılmadı" };

static QueueHandle_t cmdQueue = nullptr;
static volatile bool stopRequest = false;
static volatile bool pwmOk = false;
static volatile bool fullLock = false, errorLatched = false, lowWarn = false, lowEnd = false;
static volatile bool k1Ready = false;
static const char *volatile lastEvent = "Açıldı";

static volatile bool inaOk = false;
static volatile uint32_t inaMs = 0;
static volatile float vbat = 0, amps = 0, ampsMax = 0;
static volatile uint8_t bnoAddr = 0;
static volatile float pitchDeg = 0, rollDeg = 0, yawDeg = 0;
static volatile bool sdaHigh = false, sclHigh = false;
static char scanText[64] = "taranıyor";
static portMUX_TYPE scanMux = portMUX_INITIALIZER_UNLOCKED;

// ================================================================ GUVENLIK
// Watchdog dolunca kart resetlenmeden hemen once calisir. Pinleri LOW yapar ve ESP32'yi hattan
// ayirir, boylece R8, R11, R13 ve R22 pull-down direncleri suruculeri ve valfi reset boyunca kapali tutar.
extern "C" void IRAM_ATTR esp_task_wdt_isr_user_handler(void) {
  const uint32_t mask = (1u << PIN_EN_TRACK) | (1u << PIN_EN_BRUSH) | (1u << PIN_VALVE);
  GPIO.out_w1tc = mask;
  GPIO.enable_w1tc = mask;
}

static bool inaFresh() {
  const uint32_t t = inaMs;
  return inaOk && (int32_t)(millis() - t) < (int32_t)SENSOR_STALE_MS;
}

static bool vbatValid() {
  return inaFresh() && vbat >= V_PRESENT;
}

// Kosul kesintisiz 'ms' kadar surduyse true
static bool heldFor(bool cond, uint32_t &since, uint32_t now, uint32_t ms) {
  if (!cond) since = now;
  return cond && (now - since) >= ms;
}

static const char *valveBlockReason() {
  if (errorLatched) return "AŞIRI AKIM KİLİDİ: nedenini bul, sonra Hatayı sil";
  if (!k1Ready) return "K1 KAPALI: Acil Stop'u aç, Start'a 1 sn bas, bırak";
  return nullptr;
}

static const char *motorBlockReason() {
  const char *r = valveBlockReason();
  if (r) return r;
  if (!pwmOk) return "PWM kurulamadı, kartı resetle";
  if (!inaFresh()) return "INA226 OKUNMUYOR: motorlar kilitli (2.10, 5.13, 5.14)";
  if (!vbatValid()) return "VBAT OKUNMUYOR: motorlar kilitli (kablo 1.14)";
  if (fullLock) return "AKÜ DOLU: 26,8V'a inene kadar motorlar kilitli";
  return nullptr;
}

static void setMotorPwm(Motor &m, int8_t pct) {
  if (pct == m.outPct) return;
  const uint32_t duty = (uint32_t)abs(pct) * PWM_MAX / 100;
  // Once karsi yonu sifirla, iki giris hicbir zaman birlikte surulmesin
  if (pct <= 0) ledcWrite(m.rpwm, 0);
  if (pct >= 0 && m.lpwm != NO_PIN) ledcWrite(m.lpwm, 0);
  if (pct > 0) ledcWrite(m.rpwm, duty);
  if (pct < 0 && m.lpwm != NO_PIN) ledcWrite(m.lpwm, duty);
  m.outPct = pct;
}

static bool anyActive() {
  return motors[M_LEFT].active || motors[M_RIGHT].active || motors[M_BRUSH].active || valveActive;
}

static bool motorActive() {
  return motors[M_LEFT].active || motors[M_RIGHT].active || motors[M_BRUSH].active;
}

// Her seyi hemen keser. Bekleyen komutlari da siler, yani hicbir sey kendiliginden baslamaz.
static void stopAll(const char *reason, uint32_t now) {
  digitalWrite(PIN_EN_TRACK, LOW);
  digitalWrite(PIN_EN_BRUSH, LOW);
  digitalWrite(PIN_VALVE, LOW);
  for (Motor &m : motors) {
    setMotorPwm(m, 0);
    m.active = false;
  }
  valveActive = false;
  xQueueReset(cmdQueue);
  if (t10.running) {
    t10.running = false;
    t10.elapsedMs = now - t10.startMs;
    t10.result = reason;
  }
  lastEvent = reason;
}

static void startMotor(Motor &m, int8_t pct, uint32_t ms, uint32_t now) {
  const bool reversing = m.lastPct != 0 && ((pct > 0) != (m.lastPct > 0));
  uint32_t wait = 0;
  if (reversing && (now - m.lastRunMs) < REVERSE_WAIT_MS) wait = REVERSE_WAIT_MS - (now - m.lastRunMs);
  m.pct = pct;
  m.startMs = now + wait;
  m.durMs = ms;
  m.active = true;
}

static void openValve(uint32_t ms, uint32_t now) {
  valveActive = true;
  valveStartMs = now;
  valveDurMs = ms;
}

static void runCommand(const Command &c, uint32_t now) {
  if (c.type == CMD_CLEAR) {
    errorLatched = false;
    lastEvent = "Hata silindi";
    return;
  }
  if (t10.running) {
    lastEvent = "Reddedildi: 10 dakika testi sürüyor";
    return;
  }
  if (c.type == CMD_VALVE_TOGGLE && valveActive) {
    valveActive = false;
    lastEvent = "Valf kapatıldı";
    return;
  }
  const bool needsMotor = c.type == CMD_MOTOR || c.type == CMD_T10;
  const char *block = needsMotor ? motorBlockReason() : valveBlockReason();
  if (block) {
    lastEvent = block;
    return;
  }
  if (!anyActive()) ampsMax = 0;  // maks akim her testte yeniden baslar
  switch (c.type) {
    case CMD_MOTOR:
      startMotor(motors[c.ch], c.pct, c.ms, now);
      lastEvent = "Motor testi başladı";
      break;
    case CMD_VALVE:
    case CMD_VALVE_TOGGLE:
      openValve(c.ms, now);
      lastEvent = "Valf açıldı";
      break;
    case CMD_T10:
      t10.running = true;
      t10.startMs = now;
      t10.elapsedMs = 0;
      t10.v0 = t10.vNow = vbat;
      t10.dropMax = t10.iMax = 0;
      t10.result = "Sürüyor";
      for (Motor &m : motors) startMotor(m, 100, c.ms, now);
      openValve(c.ms, now);
      lastEvent = "10 dakika testi başladı";
      break;
    default: break;
  }
}

static void updateLeds(uint32_t now) {
  bool err = false, run = false;
  if (now < 1500) {
    err = run = true;  // acilista iki LED de yanar: lamba testi
  } else {
    if (errorLatched) err = true;
    else if (!vbatValid()) err = (now % 1500) < 100 || ((now % 1500) >= 250 && (now % 1500) < 350);
    else if (fullLock) err = (now % 200) < 100;
    else if (lowEnd) err = (now % 1000) < 500;
    else if (lowWarn) err = (now % 2000) < 100;

    if (anyActive()) run = (now % 200) < 100;
    else if (k1Ready) run = true;
    else run = (now % 1000) < 100;
  }
  digitalWrite(PIN_LED_ERR, err ? HIGH : LOW);
  digitalWrite(PIN_LED_RUN, run ? HIGH : LOW);
}

static void safetyStep(uint32_t now) {
  static uint32_t k1LowSince = 0, overSince = 0, warnSince = 0, endSince = 0;

  // 1) K1_OK: HIGH okundugu anda her sey kesilir
  const bool k1Low = digitalRead(PIN_K1_OK) == LOW;
  k1Ready = heldFor(k1Low, k1LowSince, now, K1_SETTLE_MS);
  if (!k1Low && anyActive()) stopAll("DURDU: K1 bıraktı (Acil Stop)", now);

  // 2) Telefondan durdurma
  if (stopRequest) {
    stopRequest = false;
    stopAll("DURDURULDU: telefondan", now);
  }

  // 3) Aku ve akim
  if (vbatValid()) {
    if (vbat > V_FULL_LOCK) fullLock = true;
    else if (vbat <= V_FULL_FREE) fullLock = false;
  }
  lowWarn = heldFor(vbatValid() && vbat < V_LOW_WARN, warnSince, now, LOW_BATT_MS);
  lowEnd = heldFor(vbatValid() && vbat < V_LOW_END, endSince, now, LOW_BATT_MS);
  if (heldFor(inaFresh() && fabsf(amps) > I_LIMIT, overSince, now, I_LIMIT_MS) && !errorLatched) {
    errorLatched = true;
    stopAll("DURDU: akım 1 sn boyunca 7A üstünde", now);
  }
  if (motorActive() && !vbatValid()) stopAll("DURDU: INA226 veya VBAT okunmuyor", now);

  // 4) Yeni komutlar
  uint8_t idx;
  while (xQueueReceive(cmdQueue, &idx, 0) == pdTRUE) runCommand(COMMANDS[idx], now);

  // 5) 10 dakika testinin kaydi
  if (t10.running) {
    t10.elapsedMs = now - t10.startMs;
    t10.vNow = vbat;
    if (t10.elapsedMs >= T10_SKIP_MS) {
      if (t10.v0 - vbat > t10.dropMax) t10.dropMax = t10.v0 - vbat;
      if (fabsf(amps) > t10.iMax) t10.iMax = fabsf(amps);
    }
    if (t10.elapsedMs >= T10_MS) stopAll("TAMAMLANDI: 10 dakika doldu", now);
  }

  // 6) Sureler ve cikislar
  bool on[M_COUNT];
  for (int i = 0; i < M_COUNT; i++) {
    Motor &m = motors[i];
    const bool waiting = (int32_t)(now - m.startMs) < 0;  // yon degisimi beklemesi
    if (m.active && !waiting && (now - m.startMs) >= m.durMs) m.active = false;
    on[i] = m.active && !waiting;
    setMotorPwm(m, on[i] ? m.pct : 0);
    if (on[i]) {
      m.lastPct = m.pct;
      m.lastRunMs = now;
    }
  }
  if (valveActive && (now - valveStartMs) >= valveDurMs) valveActive = false;
  digitalWrite(PIN_EN_TRACK, (on[M_LEFT] || on[M_RIGHT]) ? HIGH : LOW);
  digitalWrite(PIN_EN_BRUSH, on[M_BRUSH] ? HIGH : LOW);
  digitalWrite(PIN_VALVE, valveActive ? HIGH : LOW);

  updateLeds(now);
}

static void safetyTask(void *) {
  esp_task_wdt_add(NULL);
  TickType_t wake = xTaskGetTickCount();
  for (;;) {
    safetyStep(millis());
    esp_task_wdt_reset();
    vTaskDelayUntil(&wake, pdMS_TO_TICKS(SAFETY_MS));
  }
}

// ================================================================ I2C: INA226 ve BNO055
static const uint8_t INA_ADDR = 0x40;
static const uint8_t INA_REG_CONFIG = 0x00, INA_REG_SHUNT = 0x01, INA_REG_BUS = 0x02;
static const uint16_t INA_CONFIG = 0x4527;  // 16 ornek ortalama, 1,1 ms + 1,1 ms, surekli olcum

static const uint8_t BNO_REG_CHIP_ID = 0x00, BNO_REG_EULER = 0x1A, BNO_REG_UNIT = 0x3B;
static const uint8_t BNO_REG_MODE = 0x3D, BNO_REG_PWR = 0x3E, BNO_REG_PAGE = 0x07;
static const uint8_t BNO_CHIP_ID = 0xA0;
static const uint8_t OPERATION_MODE_CONFIG = 0x00, OPERATION_MODE_IMUPLUS = 0x08;  // IMUPLUS: pusulasiz

static bool i2cReadRegs(uint8_t addr, uint8_t reg, uint8_t *buf, uint8_t len) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(addr, (size_t)len) != len) return false;
  for (uint8_t i = 0; i < len; i++) buf[i] = Wire.read();
  return true;
}

static bool i2cWriteReg8(uint8_t addr, uint8_t reg, uint8_t val) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  Wire.write(val);
  return Wire.endTransmission() == 0;
}

static bool i2cPresent(uint8_t addr) {
  Wire.beginTransmission(addr);
  return Wire.endTransmission() == 0;
}

static bool inaBegin() {
  if (!i2cPresent(INA_ADDR)) return false;
  Wire.beginTransmission(INA_ADDR);
  Wire.write(INA_REG_CONFIG);
  Wire.write(INA_CONFIG >> 8);
  Wire.write(INA_CONFIG & 0xFF);
  if (Wire.endTransmission() != 0) return false;
  delay(80);  // ilk ortalama hazir olsun
  return true;
}

static bool inaRead() {
  uint8_t s[2], b[2];
  if (!i2cReadRegs(INA_ADDR, INA_REG_SHUNT, s, 2) || !i2cReadRegs(INA_ADDR, INA_REG_BUS, b, 2)) return false;
  const int16_t shuntRaw = (int16_t)((s[0] << 8) | s[1]);
  const uint16_t busRaw = (uint16_t)((b[0] << 8) | b[1]);
  const float a = shuntRaw * 2.5e-6f / SHUNT_OHM;  // adim 2,5 uV: 21 mV = 14A
  vbat = busRaw * 0.00125f;                        // adim 1,25 mV
  amps = a;
  if (fabsf(a) > ampsMax) ampsMax = fabsf(a);
  inaMs = millis();
  return true;
}

static bool bnoBegin(uint8_t addr) {
  uint8_t id = 0;
  if (!i2cPresent(addr) || !i2cReadRegs(addr, BNO_REG_CHIP_ID, &id, 1) || id != BNO_CHIP_ID) return false;
  if (!i2cWriteReg8(addr, BNO_REG_MODE, OPERATION_MODE_CONFIG)) return false;
  delay(25);
  bool ok = i2cWriteReg8(addr, BNO_REG_PAGE, 0) && i2cWriteReg8(addr, BNO_REG_PWR, 0)
            && i2cWriteReg8(addr, BNO_REG_UNIT, 0)  // derece
            && i2cWriteReg8(addr, BNO_REG_MODE, OPERATION_MODE_IMUPLUS);
  delay(25);
  return ok;
}

static bool bnoRead() {
  uint8_t d[6];
  if (!i2cReadRegs(bnoAddr, BNO_REG_EULER, d, 6)) return false;
  yawDeg = (int16_t)(d[0] | (d[1] << 8)) / 16.0f;
  rollDeg = (int16_t)(d[2] | (d[3] << 8)) / 16.0f;
  pitchDeg = (int16_t)(d[4] | (d[5] << 8)) / 16.0f;
  return true;
}

static void i2cScan() {
  sdaHigh = gpio_get_level((gpio_num_t)PIN_SDA);
  sclHigh = gpio_get_level((gpio_num_t)PIN_SCL);
  char text[64] = "";
  if (!sdaHigh || !sclHigh) {
    strlcpy(text, "hat 0V'ta takılı", sizeof(text));
  } else {
    for (uint8_t a = 0x08; a < 0x78; a++) {
      esp_task_wdt_reset();
      Wire.beginTransmission(a);
      const uint8_t err = Wire.endTransmission();
      if (err == 0 && strlen(text) < sizeof(text) - 8) {
        char one[8];
        snprintf(one, sizeof(one), "%s0x%02X", text[0] ? ", " : "", a);
        strlcat(text, one, sizeof(text));
      }
      if (err == 5) break;  // zaman asimi: hat bozuk, devam etme
    }
    if (!text[0]) strlcpy(text, "cihaz bulunamadı", sizeof(text));
  }
  portENTER_CRITICAL(&scanMux);
  memcpy(scanText, text, sizeof(scanText));
  portEXIT_CRITICAL(&scanMux);
}

// ================================================================ WEB SAYFASI
static const char PAGE[] = R"HTML(<!doctype html>
<html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>GES Smoke Test</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#eef0f2;color:#14181c;font:16px/1.4 system-ui,sans-serif;padding:0 0 104px}
main{max-width:560px;margin:auto;padding:10px}
#st{position:sticky;top:0;z-index:2;background:#555;color:#fff;font-weight:700;padding:11px 14px;font-size:17px}
#st.ok{background:#0b7a2b}#st.no{background:#b3261e}#st.w{background:#8a5200}
#ev{padding:8px 14px;background:#fff;border-bottom:1px solid #cdd2d7;font-size:14px}
section{background:#fff;border:1px solid #cdd2d7;border-radius:10px;padding:12px 14px;margin:10px 0}
h2{font-size:18px;margin:0 0 2px}h3{font-size:15px;margin:14px 0 6px}
.t{color:#555e67;font-size:13px;margin:0 0 8px}
.r{display:flex;justify-content:space-between;gap:12px;padding:6px 0;border-top:1px solid #e6e9ec;align-items:baseline}
.r b{font-size:18px;font-variant-numeric:tabular-nums;text-align:right;white-space:nowrap}
#tr{font-size:15px;white-space:normal}
.r small{display:block;color:#555e67;font-size:12.5px}
.s{font-size:14px;padding:3px 9px;border-radius:6px;background:#e6e9ec;font-weight:700;white-space:nowrap}
.s.g{background:#d5f0dc;color:#0a5c22}.s.k{background:#fbdcd9;color:#8c1d16}
.g3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px}.g2{display:grid;grid-template-columns:1fr 1fr;gap:8px}
button{font:inherit;font-weight:700;border:0;border-radius:9px;padding:12px 6px;min-height:56px;background:#1d55a5;color:#fff;touch-action:manipulation;line-height:1.2}
button small{display:block;font-weight:400;font-size:13px}
button:disabled{background:#c3c9cf;color:#5b646d}
button.on{background:#0b7a2b;color:#fff}
.dur{background:#c81e14!important;color:#fff;width:100%;font-size:21px;min-height:66px}
#bar{position:fixed;left:0;right:0;bottom:0;padding:9px 10px 10px;background:#fff;border-top:1px solid #cdd2d7}
#bar .dur{display:block;max-width:540px;margin:auto}
#bar p{margin:3px auto 0;text-align:center;font-size:12px;color:#555e67}
#clr{background:#8a5200;width:100%;margin-top:8px}
.big{font-size:34px;font-weight:700;text-align:center;font-variant-numeric:tabular-nums;margin:4px 0 8px}
.old .r b,.old .big{opacity:.35}
.n{font-size:13px;color:#8c1d16;margin:10px 0 0}
</style></head><body>
<div id="st">Bağlanıyor…</div>
<div id="ev"></div>
<main id="m">
<button id="clr" data-c="hata_sil" hidden>Hatayı sil</button>

<section><h2>Faz 1: Güç ve I2C</h2><p class="t">T1.8, T1.9</p>
<div class="r"><span>I2C cihazları<small>Beklenen: 0x40 ve 0x28 (veya 0x29)</small></span><b id="sc">–</b></div>
<div class="r"><span>SDA / SCL seviyesi<small>Boşta ikisi de 1</small></span><b id="ln">–</b></div>
<div class="r"><span>VBAT<small>Multimetreyle farkı en fazla 0,1 V</small></span><b id="v">–</b></div>
<div class="r"><span>Anlık akım<small>Boşta 0,03–0,15 A. Eksi ise 1.12 ile 1.13 ters</small></span><b id="a">–</b></div>
<div class="r"><span>Maks akım<small>Son test başladığından beri</small></span><b id="am">–</b></div>
<div class="r"><span>Pitch<small id="bn">BNO055</small></span><b id="p">–</b></div>
<div class="r"><span>Roll</span><b id="ro">–</b></div>
<div class="r"><span>Yaw</span><b id="y">–</b></div>
</section>

<section><h2>Faz 2: Girişler</h2><p class="t">T2.3–T2.10. Ham değer ve anlamı</p>
<div class="r"><span>START<small>GPIO13</small></span><span><b id="i0">–</b> <span class="s" id="s0"></span></span></div>
<div class="r"><span>REAR_EDGE<small>GPIO36, arka sensör</small></span><span><b id="i1">–</b> <span class="s" id="s1"></span></span></div>
<div class="r"><span>EDGE_L<small>GPIO34, sol switch</small></span><span><b id="i2">–</b> <span class="s" id="s2"></span></span></div>
<div class="r"><span>EDGE_R<small>GPIO35, sağ switch</small></span><span><b id="i3">–</b> <span class="s" id="s3"></span></span></div>
<div class="r"><span>K1_OK<small>GPIO39</small></span><span><b id="i4">–</b> <span class="s" id="s4"></span></span></div>
</section>

<section><h2>Faz 3A ve 3B: Motorlar ve valf</h2><p class="t">T3.2–T3.12. Süre dolunca kendiliğinden durur</p>
<h3>Sol palet <span id="r0"></span></h3>
<div class="g3"><button class="mo" data-c="sol_ileri20">+%20<small>2 sn</small></button><button class="mo" data-c="sol_geri20">−%20<small>2 sn</small></button><button class="mo" data-c="sol_ileri100">+%100<small>5 sn</small></button></div>
<h3>Sağ palet <span id="r1"></span></h3>
<div class="g3"><button class="mo" data-c="sag_ileri20">+%20<small>2 sn</small></button><button class="mo" data-c="sag_geri20">−%20<small>2 sn</small></button><button class="mo" data-c="sag_ileri100">+%100<small>5 sn</small></button></div>
<h3>Fırça, tek yön <span id="r2"></span></h3>
<div class="g2"><button class="mo" data-c="firca20">+%20<small>2 sn</small></button><button class="mo" data-c="firca100">+%100<small>5 sn</small></button></div>
<h3>Solenoid valf <span id="r3"></span></h3>
<div class="g2"><button class="va" data-c="valf_3sn">AÇ<small>3 sn</small></button><button class="va" id="vt" data-c="valf_degis">AÇ / KAPAT<small>en fazla 60 sn</small></button></div>
<p class="n">Robot takozda dursun. Kenar sensörleri bu yazılımda motoru durdurmaz.</p>
</section>

<section><h2>Faz 3C: 10 dakika boşta test</h2><p class="t">T3.15. Üç motor %100 ve valf birlikte çalışır</p>
<div class="big" id="tl">10:00</div>
<div class="r"><span>Başlangıç VBAT</span><b id="t0">–</b></div>
<div class="r"><span>VBAT düşüşü, şu an<small>Beklenen: 1 V altı</small></span><b id="td">–</b></div>
<div class="r"><span>En büyük düşüş</span><b id="tm">–</b></div>
<div class="r"><span>Maks akım<small>Beklenen: 4,4 A altı. İlk 3 sn (kalkış) sayılmaz</small></span><b id="ti">–</b></div>
<div class="r"><span>Sonuç</span><b id="tr">–</b></div>
<button class="mo" id="tb" style="width:100%;margin:10px 0 8px">10 dakika testini başlat</button>
<button class="dur">TÜMÜNÜ DURDUR</button>
<p class="t" style="margin:8px 0 0">T3.17: VMOT'u multimetrenin MAX kademesinde izlerken buna bas.</p>
</section>
<p class="t" id="up"></p>
</main>
<div id="bar"><button class="dur">ACİL DURDUR</button><p>Kapaktaki kırmızı Acil Stop butonunun yerine geçmez</p></div>
<script>
const $=i=>document.getElementById(i);
const nf=(x,d,u)=>x.toFixed(d).replace('.',',')+' '+u;
const ms=t=>{const s=Math.ceil(t/1000);return Math.floor(s/60)+':'+String(s%60).padStart(2,'0')};
const TXT=[['BASILI','SERBEST'],['GÜVENLİ','DUR'],['GÜVENLİ','DUR'],['GÜVENLİ','DUR'],['HAZIR','KAPALI']];
let off=0,last=0,j=null;
const get=(u,o,t)=>{const c=new AbortController();const h=setTimeout(()=>c.abort(),t);return fetch(u,{...o,signal:c.signal,cache:'no-store'}).finally(()=>clearTimeout(h))};
const draw=()=>{
 $('st').textContent=j.mb||(j.t10.run?'10 DAKİKA TESTİ SÜRÜYOR':j.le?'AKÜ BİTTİ (21,6V altı): testi bitir, şarj et':j.lw?'HAZIR, akü düşük (22,8V altı)':'HAZIR');
 $('st').className=j.mb?'no':(j.le||j.lw)?'w':'ok';
 $('ev').textContent='Son olay: '+j.ev;
 $('clr').hidden=!j.err;
 $('sc').textContent=j.sc;$('ln').textContent=j.sda+' / '+j.scl;
 $('v').textContent=j.ina?nf(j.v,2,'V'):'okunmuyor';
 $('a').textContent=j.ina?nf(j.a,2,'A'):'okunmuyor';
 $('am').textContent=j.ina?nf(j.am,2,'A'):'–';
 $('bn').textContent=j.bno?'BNO055 0x'+j.bno.toString(16)+', pusulasız IMU modu':'BNO055 bulunamadı';
 [['p',j.p],['ro',j.r],['y',j.y]].forEach(x=>{$(x[0]).textContent=j.bno?nf(x[1],1,'°'):'–'});
 j.in.forEach((x,i)=>{$('i'+i).textContent=x;$('s'+i).textContent=TXT[i][x];$('s'+i).className='s '+(i?(x?'k':'g'):(x?'':'g'))});
 j.rem.forEach((x,i)=>{$('r'+i).textContent=x>0&&!j.t10.run?'· '+(x/1000).toFixed(1).replace('.',',')+' sn':''});
 document.querySelectorAll('.mo').forEach(b=>{b.disabled=!!j.mb||(j.t10.run&&b.id!=='tb')});
 document.querySelectorAll('.va').forEach(b=>{b.disabled=!!j.vb||j.t10.run});
 $('vt').className='va'+(j.rem[3]>0?' on':'');
 const t=j.t10;
 $('tl').textContent=ms(t.left);
 $('t0').textContent=t.v0?nf(t.v0,2,'V'):'–';
 $('td').textContent=t.v0?nf(t.v0-t.vn,2,'V'):'–';
 $('tm').textContent=t.v0?nf(t.dm,2,'V'):'–';
 $('ti').textContent=t.v0?nf(t.im,2,'A'):'–';
 $('tr').textContent=t.res+(t.v0&&!t.run?' ('+ms(t.el)+')':'');
 if(t.run)$('tb').disabled=false;
 $('tb').textContent=t.run?'10 dakika testini durdur':'10 dakika testini başlat';
 const u=Math.floor(j.ms/1000);
 $('up').textContent='Kart '+Math.floor(u/60)+' dk '+u%60+' sn önce açıldı. Açılış nedeni: '+j.rst+'. (T3.14: motor kalkınca bu süre sıfırlanmamalı.)';
};
const poll=async()=>{
 try{const r=await get('/api',{},1200);j=await r.json();off=j.ms-performance.now();last=performance.now();$('m').className='';draw()}
 catch(e){if(performance.now()-last>1500){$('st').textContent='BAĞLANTI YOK, ekrandaki değerler eski';$('st').className='no';$('m').className='old'}}
 setTimeout(poll,300)};
const send=async c=>{
 try{const r=await get('/cmd?c='+c+'&t='+Math.round(performance.now()+off),{method:'POST'},1200);
 if(!r.ok)$('ev').textContent=await r.text()}
 catch(e){$('ev').textContent='Komut gitmedi: '+c}};
const stop=async()=>{for(let i=0;i<20;i++){try{const r=await get('/dur',{method:'POST'},700);if(r.ok)return}catch(e){}await new Promise(k=>setTimeout(k,80))}
 $('ev').textContent='DURDURMA GİTMEDİ: kırmızı Acil Stop butonuna bas'};
document.querySelectorAll('.dur').forEach(b=>{b.addEventListener('pointerdown',stop);b.addEventListener('click',stop)});
document.querySelectorAll('[data-c]').forEach(b=>b.addEventListener('click',()=>send(b.dataset.c)));
$('tb').addEventListener('click',()=>{if(j&&j.t10.run)stop();else if(confirm('Robot takozda mı? Su hortumu sökük mü? Üç motor ve valf 10 dakika çalışacak.'))send('test10')});
poll();
</script></body></html>)HTML";

// ================================================================ WEB SUNUCUSU
static const char *resetReasonText() {
  switch (esp_reset_reason()) {
    case ESP_RST_POWERON: return "enerji verildi veya EN düğmesi";
    case ESP_RST_BROWNOUT: return "GERİLİM DÜŞTÜ (brownout)";
    case ESP_RST_TASK_WDT:
    case ESP_RST_INT_WDT:
    case ESP_RST_WDT: return "WATCHDOG (yazılım kilitlendi)";
    case ESP_RST_PANIC: return "YAZILIM HATASI";
    case ESP_RST_SW: return "yazılım yüklendi";
    default: return "diğer";
  }
}

static uint32_t remaining(bool active, uint32_t startMs, uint32_t durMs, uint32_t now) {
  if (!active) return 0;
  const int32_t left = (int32_t)(startMs + durMs - now);
  return left > 0 ? (uint32_t)left : 0;
}

static esp_err_t handlePage(httpd_req_t *req) {
  httpd_resp_set_type(req, "text/html; charset=utf-8");
  httpd_resp_set_hdr(req, "Cache-Control", "no-store");
  return httpd_resp_send(req, PAGE, HTTPD_RESP_USE_STRLEN);
}

static esp_err_t handleApi(httpd_req_t *req) {
  char scan[sizeof(scanText)];
  portENTER_CRITICAL(&scanMux);
  memcpy(scan, scanText, sizeof(scan));
  portEXIT_CRITICAL(&scanMux);
  const uint32_t now = millis();
  const char *mb = motorBlockReason();
  const char *vb = valveBlockReason();
  uint32_t rem[M_COUNT];
  for (int i = 0; i < M_COUNT; i++) rem[i] = remaining(motors[i].active, motors[i].startMs, motors[i].durMs, now);

  char out[1400];
  snprintf(out, sizeof(out),
           "{\"ms\":%lu,\"rst\":\"%s\",\"sc\":\"%s\",\"sda\":%d,\"scl\":%d,"
           "\"ina\":%d,\"v\":%.3f,\"a\":%.3f,\"am\":%.3f,\"bno\":%u,\"p\":%.1f,\"r\":%.1f,\"y\":%.1f,"
           "\"in\":[%d,%d,%d,%d,%d],\"mb\":\"%s\",\"vb\":\"%s\",\"err\":%d,\"lw\":%d,\"le\":%d,\"ev\":\"%s\","
           "\"rem\":[%lu,%lu,%lu,%lu],"
           "\"t10\":{\"run\":%s,\"left\":%lu,\"el\":%lu,\"v0\":%.3f,\"vn\":%.3f,\"dm\":%.3f,\"im\":%.3f,\"res\":\"%s\"}}",
           (unsigned long)now, resetReasonText(), scan, sdaHigh, sclHigh,
           inaFresh(), vbat, amps, ampsMax, bnoAddr, pitchDeg, rollDeg, yawDeg,
           digitalRead(PIN_START), digitalRead(PIN_REAR_EDGE), digitalRead(PIN_EDGE_L), digitalRead(PIN_EDGE_R), digitalRead(PIN_K1_OK),
           mb ? mb : "", vb ? vb : "", errorLatched, lowWarn, lowEnd, lastEvent,
           (unsigned long)rem[M_LEFT], (unsigned long)rem[M_RIGHT], (unsigned long)rem[M_BRUSH],
           (unsigned long)remaining(valveActive, valveStartMs, valveDurMs, now),
           t10.running ? "true" : "false", (unsigned long)(t10.elapsedMs < T10_MS ? T10_MS - t10.elapsedMs : 0),
           (unsigned long)t10.elapsedMs, t10.v0, t10.vNow, t10.dropMax, t10.iMax, t10.result);
  httpd_resp_set_type(req, "application/json; charset=utf-8");
  httpd_resp_set_hdr(req, "Cache-Control", "no-store");
  return httpd_resp_send(req, out, HTTPD_RESP_USE_STRLEN);
}

static esp_err_t handleStop(httpd_req_t *req) {
  stopRequest = true;
  return httpd_resp_send(req, "ok", 2);
}

static esp_err_t sendReject(httpd_req_t *req, const char *text) {
  httpd_resp_set_status(req, "409 Conflict");
  httpd_resp_set_type(req, "text/plain; charset=utf-8");
  return httpd_resp_send(req, text, HTTPD_RESP_USE_STRLEN);
}

static esp_err_t handleCommand(httpd_req_t *req) {
  char query[80], id[24], sent[16];
  if (httpd_req_get_url_query_str(req, query, sizeof(query)) != ESP_OK
      || httpd_query_key_value(query, "c", id, sizeof(id)) != ESP_OK
      || httpd_query_key_value(query, "t", sent, sizeof(sent)) != ESP_OK) {
    return sendReject(req, "Reddedildi: eksik komut");
  }
  // Wi-Fi'da takilip gec gelen baslatma komutu, basan kisi motora uzanmisken calismasin
  const int32_t age = (int32_t)(millis() - (uint32_t)strtoul(sent, nullptr, 10));
  if (age > (int32_t)CMD_MAX_AGE_MS || age < -(int32_t)CMD_MAX_AGE_MS) return sendReject(req, "Reddedildi: komut geç geldi, tekrar bas");
  for (uint8_t i = 0; i < COMMAND_COUNT; i++) {
    if (strcmp(id, COMMANDS[i].id) == 0) {
      if (xQueueSend(cmdQueue, &i, 0) != pdTRUE) return sendReject(req, "Reddedildi: çok hızlı basıldı");
      return httpd_resp_send(req, "ok", 2);
    }
  }
  return sendReject(req, "Reddedildi: bilinmeyen komut");
}

static bool startWeb() {
  httpd_config_t cfg = HTTPD_DEFAULT_CONFIG();
  cfg.stack_size = 8192;
  cfg.lru_purge_enable = true;  // telefonun acik unuttugu baglantilar yer kaplamasin
  httpd_handle_t server = nullptr;
  if (httpd_start(&server, &cfg) != ESP_OK) return false;
  httpd_uri_t route = {};
  route.uri = "/";
  route.method = HTTP_GET;
  route.handler = handlePage;
  httpd_register_uri_handler(server, &route);
  route.uri = "/api";
  route.handler = handleApi;
  httpd_register_uri_handler(server, &route);
  route.uri = "/cmd";
  route.method = HTTP_POST;  // tarayici onceden acsa bile motor baslamasin diye POST
  route.handler = handleCommand;
  httpd_register_uri_handler(server, &route);
  route.uri = "/dur";
  route.handler = handleStop;
  httpd_register_uri_handler(server, &route);
  return true;
}

// ================================================================ SETUP ve LOOP
void setup() {
  // 1) Ilk is: butun cikislar LOW
  const uint8_t outputs[] = { PIN_EN_TRACK, PIN_EN_BRUSH, PIN_VALVE, PIN_RPWM_L, PIN_LPWM_L,
                              PIN_RPWM_R, PIN_LPWM_R, PIN_PWM_BRUSH, PIN_LED_RUN, PIN_LED_ERR };
  for (uint8_t p : outputs) {
    gpio_set_level((gpio_num_t)p, 0);
    pinMode(p, OUTPUT);
    digitalWrite(p, LOW);
  }
  pinMode(PIN_START, INPUT_PULLUP);
  pinMode(PIN_REAR_EDGE, INPUT);
  pinMode(PIN_EDGE_L, INPUT);
  pinMode(PIN_EDGE_R, INPUT);
  pinMode(PIN_K1_OK, INPUT);

  // 2) PWM kanallari (Core 3.x), gorev orani 0
  bool ok = true;
  const uint8_t pwmPins[] = { PIN_RPWM_L, PIN_LPWM_L, PIN_RPWM_R, PIN_LPWM_R, PIN_PWM_BRUSH };
  for (uint8_t p : pwmPins) ok = ledcAttach(p, PWM_HZ, PWM_BITS) && ledcWrite(p, 0) && ok;
  pwmOk = ok;

  // 3) Task Watchdog: 2 sn cevap gelmezse kart resetlenir
  esp_task_wdt_config_t wdt = {};
  wdt.timeout_ms = WDT_MS;
  wdt.idle_core_mask = 0;
  wdt.trigger_panic = true;
  if (esp_task_wdt_reconfigure(&wdt) != ESP_OK) esp_task_wdt_init(&wdt);

  // 4) Guvenlik gorevi Wi-Fi'dan once baslar
  cmdQueue = xQueueCreate(4, sizeof(uint8_t));
  xTaskCreatePinnedToCore(safetyTask, "guvenlik", 4096, nullptr, 10, nullptr, 1);

  Serial.begin(115200);
  Serial.printf("\nGES Smoke Test. Acilis nedeni: %s\n", resetReasonText());

  // 5) I2C, 100 kHz
  Wire.begin(PIN_SDA, PIN_SCL, 100000);
  Wire.setTimeOut(25);

  // 6) Telefon agi ve sayfa
  WiFi.persistent(false);
  WiFi.mode(WIFI_AP);
  const bool ap = WiFi.softAP(AP_SSID, AP_PASS, 6, 0, 2);
  const bool web = startWeb();
  Serial.printf("Wi-Fi: %s (%s)  Sayfa: http://%s (%s)\n", AP_SSID, ap ? "acik" : "HATA",
                WiFi.softAPIP().toString().c_str(), web ? "acik" : "HATA");

  esp_task_wdt_add(NULL);  // loop() da izlenir
}

void loop() {
  static uint32_t tIna = 0, tBno = 0, tSlow = 0;
  static uint8_t inaFail = 0, bnoFail = 0;
  static bool first = true;
  const uint32_t now = millis();
  esp_task_wdt_reset();

  if (inaOk && now - tIna >= 50) {
    tIna = now;
    if (inaRead()) inaFail = 0;
    else if (++inaFail >= 5) inaOk = false;
  }
  if (bnoAddr && now - tBno >= 100) {
    tBno = now;
    if (bnoRead()) bnoFail = 0;
    else if (++bnoFail >= 5) bnoAddr = 0;
  }
  // Tarama ve yeniden baglanma 3 sn'de bir, yalnizca motorlar dururken
  if (first || (now - tSlow >= 3000 && !motorActive())) {
    first = false;
    tSlow = now;
    if (!inaOk && !bnoAddr && now > 5000) {  // ikisi de yoksa hatti bastan kur
      Wire.end();
      Wire.begin(PIN_SDA, PIN_SCL, 100000);
      Wire.setTimeOut(25);
    }
    i2cScan();
    if (!inaOk && inaBegin()) {
      inaFail = 0;
      inaOk = inaRead();
    }
    uint8_t mode = 0;
    if (bnoAddr && (!i2cReadRegs(bnoAddr, BNO_REG_MODE, &mode, 1) || (mode & 0x0F) != OPERATION_MODE_IMUPLUS)) bnoAddr = 0;
    if (!bnoAddr) bnoAddr = bnoBegin(0x28) ? 0x28 : bnoBegin(0x29) ? 0x29 : 0;
  }
  delay(5);
}
