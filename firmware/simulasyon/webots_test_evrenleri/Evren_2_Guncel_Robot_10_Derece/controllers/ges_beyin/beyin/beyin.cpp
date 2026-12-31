// ============================================================================
//  beyin.cpp  -  KENARDAN KENARA TARAMA BEYNİ
//  Sıra: satırı temizle -> kenarı gör -> suyu kapat -> geri çekil -> yukarı dön
//  -> kuru tırman -> kenara dön -> satırın ucunu temizle -> öteki yöne dön.
//  Panelin eni yalnız "beklenen satır boyu" için kullanılır. Durma kararını
//  her zaman kenar lazerleri verir.
// ============================================================================
#include "beyin.h"
#include <math.h>

static const float PI_SAYISI = 3.14159265f;

static float sinirla(float x, float alt, float ust) { return x < alt ? alt : (x > ust ? ust : x); }
static float aciSar(float a) { return atan2f(sinf(a), cosf(a)); }
static float yaklas(float x, float hedef, float adim) {   // x'i hedefe en çok bir adım yaklaştır.
  return sinirla(hedef, x - adim, x + adim);
}

const char* durumAdi(Durum d) {
  switch (d) {
    case BEKLEME:        return "BEKLEME";
    case SATIR_TEMIZLIK: return "SATIR_TEMIZLIK";
    case KENARDAN_GERI:  return "KENARDAN_GERI";
    case YUKARI_DONUS:   return "YUKARI_DONUS";
    case KURU_TIRMANMA:  return "KURU_TIRMANMA";
    case SATIRA_DONUS:   return "SATIRA_DONUS";
    case SATIR_BASI:     return "SATIR_BASI";
    case KISA_GERI:      return "KISA_GERI";
    case TERS_DONUS:     return "TERS_DONUS";
    case GOREV_BITTI:    return "GOREV_BITTI";
    case ACIL_DURUS:     return "ACIL_DURUS";
  }
  return "?";
}

void Beyin::gec(Durum yeni, const char* neden) {
  durum_ = yeni;
  neden_ = neden;
  yol_ = 0;                                   // Her durum kendi yolunu ve süresini sayar.
  donusSuresi_s_ = 0;
  hizaliSure_s_ = 0;
  hiz_ = 0;
  donus_ = 0;
}

// ------------------------------------------------------------- 1. YOL HESABI
void Beyin::yoluGuncelle(const Girdiler& g) {
  const float ds = ((g.solYol_m - oncekiSol_) + (g.sagYol_m - oncekiSag_)) / 2 * (1 - KAYMA_TAHMINI);
  oncekiSol_ = g.solYol_m;
  oncekiSag_ = g.sagYol_m;
  aci_ = aciSar(g.yaw_rad - aciSifiri_);
  yol_ += ds;                                 // Geri giderken eksi birikir.
  const bool donuyor = durum_ == YUKARI_DONUS || durum_ == SATIRA_DONUS || durum_ == TERS_DONUS;
  if (!donuyor) dikey_ += ds * cosf(aci_);    // Dönüşte enkodere güvenme, sonunda modelden ekle.
  if (!donuyor && hiz_ != 0)                  // Yan giderken modelden beklenen aşağı kayma.
    dikey_ -= YANAL_KAYMA_TAHMINI * fabsf(sinf(aci_)) * (float)(g.simdi_ms - onceki_ms_) / 1000.0f;
}

// --------------------------------------------------------------- 2. GÜVENLİK
const char* Beyin::arizaVarMi(const Girdiler& g) const {
  if (g.acilStop)      return "E_STOP";
  if (!g.imuTamam)     return "IMU_ARIZASI";
  if (!g.gucTamam)     return "INA226_ARIZASI";
  if (!isfinite(g.yaw_rad) || !isfinite(g.solYol_m) || !isfinite(g.sagYol_m) ||
      !isfinite(g.aku_V) || !isfinite(g.aku_A)) return "GECERSIZ_SAYI";
  if (g.simdi_ms - g.veriZamani_ms > VERI_OMRU_MS) return "ESKI_VERI";
  return nullptr;
}
const char* Beyin::gucArizasi(const Girdiler& g) {
  const bool akimYuksek = g.aku_A > AKIM_EN_COK_A;
  if (akimYuksek && !akimYuksek_) akimBasi_ms_ = g.simdi_ms;
  akimYuksek_ = akimYuksek;
  const bool akuDusuk = g.aku_V < AKU_EN_AZ_V;
  if (akuDusuk && !akuDusuk_) akuBasi_ms_ = g.simdi_ms;
  akuDusuk_ = akuDusuk;
  if (akimYuksek_ && g.simdi_ms - akimBasi_ms_ >= AKIM_BEKLE_MS) return "SIKISMA";
  if (akuDusuk_ && g.simdi_ms - akuBasi_ms_ >= AKU_BEKLE_MS)     return "AKU_DUSUK";
  return nullptr;
}

// ---------------------------------------------------------------- 3. HAREKET
Cikislar Beyin::duzGit(float hiz, float hedefAci, float dt) {
  hiz_ = yaklas(hiz_, hiz, IVME_M_S2 * dt);
  const float hata = aciSar(hedefAci - aci_);
  const float fark = sinirla(ACI_KAZANCI * hata * PALET_ARASI_M / 2, -DUZELTME_M_S, DUZELTME_M_S);
  Cikislar c;
  c.solHiz = hiz_ - fark;
  c.sagHiz = hiz_ + fark;
  c.motorIzni = true;
  return c;
}
Cikislar Beyin::yerindeDon(float hedefAci, float dt) {
  float hata = aciSar(hedefAci - aci_);
  // 180 derecelik dönüş hep yukarıdan geçsin: burun aşağı bakmasın.
  if (fabsf(hata) > PI_SAYISI / 2) hata = aci_ > 0 ? -fabsf(hata) : fabsf(hata);
  float istek = sinirla(ACI_KAZANCI * hata * PALET_ARASI_M / 2, -DONUS_PALET_M_S, DONUS_PALET_M_S);
  if (fabsf(istek) < DONUS_EN_AZ_M_S && fabsf(hata) > ACI_TOLERANSI_RAD / 2)
    istek = istek < 0 ? -DONUS_EN_AZ_M_S : DONUS_EN_AZ_M_S;   // Çok yavaş kalıp takılmasın.
  donus_ = yaklas(donus_, istek, IVME_M_S2 * dt);
  Cikislar c;
  hiz_ = yaklas(hiz_, DONUS_ILERI_M_S, IVME_M_S2 * dt);   // 0: tam yerinde. Artı: hafif ileri yay.
  c.solHiz = hiz_ - donus_;
  c.sagHiz = hiz_ + donus_;
  c.motorIzni = true;
  return c;
}
bool Beyin::donusBitti(const Girdiler& g, float hedefAci) {
  const float dt = (g.simdi_ms - onceki_ms_) / 1000.0f;
  donusSuresi_s_ += dt;
  hizaliSure_s_ = fabsf(aciSar(hedefAci - aci_)) < ACI_TOLERANSI_RAD ? hizaliSure_s_ + dt : 0;
  return hizaliSure_s_ >= 0.2f;               // Yalnız geçerken değil, durulunca bitti say.
}
float Beyin::satirAcisi() const {             // Satır çizgisinden kaymayı burnu kaldırarak toparla.
  const float telafi = asinf(sinirla(YANAL_KAYMA_TAHMINI / (HIZ_M_S * (1 - KAYMA_TAHMINI)), -0.5f, 0.5f));
  const float duzeltme = atan2f(SATIR_KAZANCI * (satirCizgisi_ - dikey_), 0.5f);
  return yon_ * (PI_SAYISI / 2 - sinirla(telafi + duzeltme, -0.35f, 0.35f));
}

float Beyin::geriAcisi() const {              // Geri giderken aynı telafi ters işaretlidir.
  const float telafi = asinf(sinirla(YANAL_KAYMA_TAHMINI / (HIZ_M_S * (1 - KAYMA_TAHMINI)), -0.5f, 0.5f));
  return yon_ * (PI_SAYISI / 2 + telafi);
}

// ------------------------------------------------------------- 4. ANA ADIM
Cikislar Beyin::adim(const Girdiler& g) {
  if (ilkAdim_) {
    oncekiSol_ = g.solYol_m;
    oncekiSag_ = g.sagYol_m;
    onceki_ms_ = g.simdi_ms;
    ilkAdim_ = false;
  }
  const float dt = (g.simdi_ms - onceki_ms_) / 1000.0f;
  const bool hareketli = durum_ != BEKLEME && durum_ != GOREV_BITTI && durum_ != ACIL_DURUS;
  if (isfinite(g.solYol_m) && isfinite(g.sagYol_m) && isfinite(g.yaw_rad)) yoluGuncelle(g);
  kullanilan_Wh_ += g.aku_V * g.aku_A * dt / 3600;

  const char* ariza = arizaVarMi(g);
  if (!ariza) ariza = gucArizasi(g);
  const bool kenar = !g.panelSol || !g.panelOrta || !g.panelSag;   // Üçünden biri yeter.
  if (!kenar) kenarOnayli_ = false;           // Cam yeniden görüldü, onay kalktı.

  // Reset + başlat ile devam edilebilsin diye ne yaptığını ve ne kadar gittiğini sakla.
  auto dur = [&](const char* neden) {
    if (hareketli) kayitli_ = durum_;
    durum_ = ACIL_DURUS;                      // gec() değil: yol_ sayacı korunmalı.
    neden_ = neden;
    hiz_ = donus_ = 0;
    onceki_ms_ = g.simdi_ms;
    return Cikislar();                        // Boş emir: motor, fırça ve su kapalı.
  };
  if (ariza) {
    if (durum_ != ACIL_DURUS) return dur(ariza);
    onceki_ms_ = g.simdi_ms;
    return Cikislar();
  }

  // Enkoder panelden uzun yol sayıyor ama kenar yok: palet boşa dönüyor ya da lazer kör.
  if ((durum_ == SATIR_TEMIZLIK || durum_ == KURU_TIRMANMA) && yol_ > EN_UZUN_YOL_M) return dur("KENAR_BULUNAMADI");

  const float yukari = 0, buKenar = yon_ * PI_SAYISI / 2;
  Cikislar c;
  switch (durum_) {
    case BEKLEME:
      if (!g.baslat) break;
      if (kayitli_ != BEKLEME) {              // Yarım kalan iş var: aynı yerden sürdür.
        durum_ = kayitli_;
        kayitli_ = BEKLEME;
        neden_ = "DEVAM";
        if (yol_ > EN_UZUN_YOL_M) yol_ = SATIR_EN_AZ_M;   // Aynı sınıra hemen yeniden takılmasın.
        donusSuresi_s_ = hizaliSure_s_ = 0;
        kenarOnayli_ = kenar;                 // Kenardayken S'ye basıldıysa bu gerçek kenardır.
      } else {                                // Yeni görev. Robot sola bakarken başlar.
        aciSifiri_ = g.yaw_rad - (YALNIZ_TIRMANMA ? 0 : PI_SAYISI / 2);
        dikey_ = satirCizgisi_ = 0;
        satir_ = 0;
        yon_ = 1;
        sonSatir_ = false;
        gec(YALNIZ_TIRMANMA ? KURU_TIRMANMA : SATIR_TEMIZLIK, "BASLAT");
      }
      break;

    case SATIR_TEMIZLIK:
      if (!g.pompaHazir) return dur("POMPA_YOK");
      if (kenar) {
        if (yol_ < SATIR_EN_AZ_M && !kenarOnayli_) return dur("BEKLENMEYEN_KENAR");
        kenarOnayli_ = false;
        if (sonSatir_) gec(GOREV_BITTI, "SON_SATIR_TAMAM");
        else           gec(KENARDAN_GERI, "SATIR_SONU_KENARI");
        break;
      }
      c = duzGit(HIZ_M_S, satirAcisi(), dt);
      c.firca = c.vana = true;
      break;

    case KENARDAN_GERI:                       // Arkada sensör yok, yol kısa ve az önce geçilen yerde.
      if (yol_ <= -KENARDAN_GERI_M) { gec(YUKARI_DONUS, "YER_ACILDI"); break; }
      c = duzGit(-HIZ_M_S, geriAcisi(), dt);
      break;

    case YUKARI_DONUS:
    case SATIRA_DONUS:
    case TERS_DONUS: {
      const float hedef = durum_ == YUKARI_DONUS ? yukari : (durum_ == SATIRA_DONUS ? buKenar : -buKenar);
      if (kenar) {                            // Köşe dışarı taştı: biraz çekil, aynı dönüşe devam et.
        if (++geriDeneme_ > 4) { geriDeneme_ = 0; return dur("DONUSTE_KENAR"); }
        if (durum_ == SATIRA_DONUS && fabsf(aci_) < PI_SAYISI / 4) sonSatir_ = true;   // Burnu yukarıda: üst kenar.
        geriSonrasi_ = durum_;
        gec(KISA_GERI, "DONUSTE_KENAR_GORULDU");
        break;
      }
      if (donusBitti(g, hedef)) {
        geriDeneme_ = 0;
        if (durum_ == YUKARI_DONUS) {
          dikey_ += YUKARI_DONUS_NET_M;       // Bu dönüşte modelden beklenen yükseklik değişimi.
          gec(KURU_TIRMANMA, "BURUN_YUKARI");
        } else if (durum_ == SATIRA_DONUS) {
          dikey_ += SATIRA_DONUS_NET_M;
          satirCizgisi_ = dikey_;
          gec(SATIR_BASI, "KENARA_BAKIYOR");
        } else {
          yon_ = -yon_;
          satir_++;
          dikey_ += TERS_DONUS_NET_M;
          if (!sonSatir_) satirCizgisi_ = dikey_;   // Son satırda yukarıdaki çizgiye geri tırman.
          gec(SATIR_TEMIZLIK, "YENI_SATIR");
        }
        break;
      }
      if (donusSuresi_s_ > DONUS_EN_COK_S) return dur("DONEMIYORUM");
      c = yerindeDon(hedef, dt);
      // Sıra başlıyor: öteki yöne dönerken de temizle ki sıra başında kirli boşluk kalmasın.
      if (TERS_DONUSTE_SU && durum_ == TERS_DONUS) c.firca = c.vana = g.pompaHazir;
      break;
    }

    case KURU_TIRMANMA: {
      if (kenar) {                            // Üst kenar.
        if (YALNIZ_TIRMANMA) { gec(GOREV_BITTI, "UST_KENAR"); break; }
        if (yol_ < UST_YENI_ALAN_M) { gec(GOREV_BITTI, "UST_KENAR_YENI_ALAN_YOK"); break; }
        sonSatir_ = true;
        geriSonrasi_ = SATIRA_DONUS;
        gec(KISA_GERI, "UST_KENAR");
        break;
      }
      // Sonraki iki dönüşte kaybedilecek yüksekliği baştan ekle.
      if (!YALNIZ_TIRMANMA &&
          dikey_ >= satirCizgisi_ + SATIR_ARALIGI_M - SATIRA_DONUS_NET_M - TERS_DONUS_NET_M) {
        gec(SATIRA_DONUS, "UST_SATIRA_GELDI");
        break;
      }
      c = duzGit(HIZ_M_S, yukari, dt);
      break;
    }

    case SATIR_BASI:
      if (!g.pompaHazir) return dur("POMPA_YOK");
      if (kenar) { geriSonrasi_ = TERS_DONUS; gec(KISA_GERI, "SATIR_BASI_TEMIZ"); break; }
      if (yol_ > KENARDAN_GERI_M + 0.60f) return dur("KENAR_BULUNAMADI");
      c = duzGit(HIZ_M_S, satirAcisi(), dt);
      c.firca = c.vana = true;
      break;

    case KISA_GERI: {                         // Kenardan çekil, sonra sıradaki dönüşe geç.
      const bool yanKenar = geriSonrasi_ == TERS_DONUS && geriDeneme_ == 0;
      if (yol_ <= -(yanKenar ? KISA_GERI_M : USTTEN_GERI_M)) { gec(geriSonrasi_, "YER_ACILDI"); break; }
      c = duzGit(-HIZ_M_S, yanKenar ? geriAcisi() : aci_, dt);
      break;
    }

    case GOREV_BITTI:
      break;

    case ACIL_DURUS:
      if (g.reset) { durum_ = BEKLEME; neden_ = "RESET"; }
      break;
  }
  onceki_ms_ = g.simdi_ms;
  return c;
}
