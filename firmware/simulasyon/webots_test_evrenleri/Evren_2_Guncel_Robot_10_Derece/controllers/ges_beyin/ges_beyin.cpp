// ============================================================================
//  ges_beyin.cpp  -  ROBOTUN ANA DÖNGÜSÜ
//  Her 8 ms'de bir: oku -> düşün -> uygula. Durum değişince konsola yazar.
// ============================================================================
#include "baglanti_webots.h"
#include <cstdio>

int main() {
  setvbuf(stdout, nullptr, _IONBF, 0);        // Yazılar beklemeden konsola düşsün.
  baglantiKur();
  Beyin beyin;
  std::printf("Hazir. 3B sahneye bir kez tikla, sonra S ile baslat.\n");
  std::printf("S: basla/devam  E: acil stop  R: reset  A/W/D: sol/orta/sag lazer kenar gordu\n");
  std::printf("J: motor sikisti  B: aku bitti  P: pompa koptu (bu ucunu basili tut)\n");
  while (zamaniIlerlet()) {
    const Durum onceki = beyin.durum();
    const Girdiler g = girdileriOku();        // 1. OKU
    const Cikislar c = beyin.adim(g);         // 2. DÜŞÜN
    cikislariUygula(beyin, c);                // 3. UYGULA
    if (beyin.durum() != onceki)
      std::printf("[%7.2f s] satir %d: %s -> %s (%s)\n", g.simdi_ms / 1000.0, beyin.satir() + 1,
                  durumAdi(onceki), durumAdi(beyin.durum()), beyin.neden());
  }
  return 0;
}
