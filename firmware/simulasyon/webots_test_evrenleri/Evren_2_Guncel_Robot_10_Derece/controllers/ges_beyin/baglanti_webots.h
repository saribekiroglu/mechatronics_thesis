// ============================================================================
//  baglanti_webots.h  -  WEBOTS BAĞLANTI KATMANININ YÜZÜ
//  Beyin yalnız Girdiler ve Cikislar'ı bilir. Webots'a özgü her şey burada.
// ============================================================================
#pragma once
#include "beyin/beyin.h"

void baglantiKur();                           // Sensörleri, telsizleri ve klavyeyi hazırlar.
bool zamaniIlerlet();                         // Bir adım (8 ms) ilerler. Webots kapanınca false.
Girdiler girdileriOku();                      // Sensörleri ve tuşları okur.
void cikislariUygula(const Beyin& b, const Cikislar& c);   // Emirleri gözlemciye ve fırçaya yollar.
