// ============================================================================
//  beyin.h  -  KENARDAN KENARA TARAMA BEYNİ (test evrenleri için YENİ kod)
//  Eski beyin (D:\Wokwi\GES_Beyin_Wokwi) değişmedi, bu ayrı bir sürümdür.
//  Fark: kenar sensörü artık satır sonu demek, robot geri çekilip yerinde
//  dönebiliyor ve durunca reset + başlat ile kaldığı yerden devam ediyor.
// ============================================================================
#pragma once
#include "ayarlar.h"                          // Bu evrenin sayıları.

enum Durum {
  BEKLEME,                                    // Duruyor. S: başla ya da kaldığın yerden devam et.
  SATIR_TEMIZLIK,                             // Satır boyunca gidiyor, su ve fırça açık.
  KENARDAN_GERI,                              // Kenar görüldü, su kapalı, dönecek yer açılıyor.
  YUKARI_DONUS,                               // Yerinde dönüp burnu yukarı çeviriyor.
  KURU_TIRMANMA,                              // Su kapalı, bir üst satıra çıkıyor.
  SATIRA_DONUS,                               // Burnu yine aynı kenara çeviriyor.
  SATIR_BASI,                                 // Yeni satırın kenardaki ucunu temizliyor.
  KISA_GERI,                                  // Kenardan biraz çekiliyor.
  TERS_DONUS,                                 // Öteki kenara doğru dönüyor.
  GOREV_BITTI,                                // İş tamam.
  ACIL_DURUS                                  // Her şey kapalı, reset bekliyor.
};

struct Girdiler {                             // Bağlantı katmanından gelen bilgiler.
  unsigned long simdi_ms = 0;
  unsigned long veriZamani_ms = 0;
  bool baslat = false, reset = false;         // Butonlara yeni basıldı mı?
  bool acilStop = true;                       // Bilinmiyorsa basılı say.
  bool panelSol = false, panelOrta = false, panelSag = false;  // Lazerler camı görüyor mu?
  bool imuTamam = false, gucTamam = false, pompaHazir = false;
  float aku_V = 0, aku_A = 0;                 // INA226.
  float solYol_m = 0, sagYol_m = 0;           // Enkoderler.
  float yaw_rad = 0;                          // BNO055. Yukarı 0, sola artı, sağa eksi.
};

struct Cikislar {                             // Beynin verdiği emirler.
  float solHiz = 0, sagHiz = 0;               // m/s. Bu sürümde eksi (geri) olabilir.
  bool firca = false, vana = false, motorIzni = false;
};

class Beyin {
 public:
  Cikislar adim(const Girdiler& g);           // Her adımda bir çağrılır.
  Durum durum() const { return durum_; }
  const char* neden() const { return neden_; }
  int satir() const { return satir_; }        // Kaçıncı satır (0'dan başlar).
  float dikey() const { return dikey_; }      // Başlangıca göre tahmini yükseklik, m.
  float yol() const { return yol_; }          // Bu durumda alınan tahmini yol, m.
  float kullanilan_Wh() const { return kullanilan_Wh_; }

 private:
  void gec(Durum yeni, const char* neden);
  void yoluGuncelle(const Girdiler& g);
  const char* arizaVarMi(const Girdiler& g) const;
  const char* gucArizasi(const Girdiler& g);
  Cikislar duzGit(float hiz, float hedefAci, float dt);   // Yönü koruyarak ileri ya da geri.
  Cikislar yerindeDon(float hedefAci, float dt);          // Paletler ters yöne döner.
  bool donusBitti(const Girdiler& g, float hedefAci);
  float satirAcisi() const;                   // Satırda gidilecek yön.
  float geriAcisi() const;                    // Satırda geri çekilirken yön.

  Durum durum_ = BEKLEME, kayitli_ = BEKLEME; // kayitli_: durmadan önce ne yapıyordu?
  const char* neden_ = "ACILIS";
  bool ilkAdim_ = true, sonSatir_ = false, kenarOnayli_ = false;
  int satir_ = 0;
  int geriDeneme_ = 0;                        // Aynı dönüşte kaç kez kenar görüp çekildi?
  Durum geriSonrasi_ = TERS_DONUS;            // KISA_GERI bitince hangi dönüş yapılacak?
  int yon_ = 1;                               // +1: sola giden satır, -1: sağa giden satır.
  float aci_ = 0, aciSifiri_ = 0;
  float dikey_ = 0, satirCizgisi_ = 0;        // Tahmini yükseklik ve satırın çizgisi.
  float yol_ = 0;                             // Durum başından beri gidilen yol.
  float hiz_ = 0, donus_ = 0;                 // Rampadan geçmiş hız emirleri.
  float oncekiSol_ = 0, oncekiSag_ = 0;
  float kullanilan_Wh_ = 0;
  bool akimYuksek_ = false, akuDusuk_ = false;
  unsigned long akimBasi_ms_ = 0, akuBasi_ms_ = 0, onceki_ms_ = 0;
  float donusSuresi_s_ = 0, hizaliSure_s_ = 0;
};

const char* durumAdi(Durum d);
