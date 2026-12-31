// ============================================================================
//  ayarlar.h  -  EVREN 2: GÜNCEL ROBOT (REV5)
//  Birimler: metre, saniye, radyan.
// ============================================================================
#pragma once

constexpr bool  YALNIZ_TIRMANMA    = false;   // true: yalnız düz yukarı çık, üst kenarda dur.

// --- Rev5 değerleri ---------------------------------------------------------
constexpr float HIZ_M_S            = 0.08f;   // İlerleme hızı.
constexpr float IVME_M_S2          = 0.20f;   // Hızlanma sınırı.
constexpr float PALET_ARASI_M      = 0.439f;  // B: palet merkezleri arası.

// --- Tarama düzeni (Claude'un seçimi) ---------------------------------------
constexpr float SATIR_ARALIGI_M    = 0.438f;   // 45 cm fırçada kalan pay bindirme olur.
constexpr float KENARDAN_GERI_M    = 0.4f;   // Dönmeden önce açılan yer.
constexpr float KISA_GERI_M        = 0.2f;   // Ters dönüş öncesi kenardan çekilme.
constexpr bool  TERS_DONUSTE_SU    = true;   // Sıraya dönerken su ve fırça açık mı?
constexpr float USTTEN_GERI_M      = 0.10f;   // Üst kenardan çekilme.
constexpr float UST_YENI_ALAN_M    = 0.10f;   // Bundan az tırmanıldıysa yeni satır açma.
constexpr float EN_UZUN_YOL_M      = 6.00f;   // Tek seferde bundan uzun yol olamaz: KENAR_BULUNAMADI.
constexpr float SATIR_EN_AZ_M      = 3.40f;   // Bundan önce görülen kenar "beklenmeyen" sayılır.

// --- Beynin kayma tahmini ----------------------------------------------------
constexpr float KAYMA_TAHMINI      = 0.0f;   // Paletin döndüğü yolun boşa giden oranı.
constexpr float YANAL_KAYMA_TAHMINI = 0.0f; // Satırda saniyede aşağı kayma, m/s.
// Dönüşlerde yükseklik değişimi, m. Eksi: aşağı kayar. Robot modelinden alındı, ölçüm değil.
constexpr float YUKARI_DONUS_NET_M = 0.019f;   // Kenardan yukarıya, 90 derece.
constexpr float SATIRA_DONUS_NET_M = 0.031f;   // Yukarıdan kenara, 90 derece.
constexpr float TERS_DONUS_NET_M   = -0.106f;   // Kenardan öteki yöne, 180 derece.

// --- Kontrol ----------------------------------------------------------------
constexpr float DONUS_PALET_M_S    = 0.05f;   // Yerinde dönüşte palet hızı.
constexpr float DONUS_ILERI_M_S    = 0.03f;   // Dönerken ileri hız. 0: tam yerinde dönüş.
constexpr float DONUS_EN_AZ_M_S    = 0.012f;  // Dönüş sonunda en düşük palet hızı.
constexpr float DONUS_EN_COK_S     = 60.0f;   // Bu sürede dönemezse DONEMIYORUM.
constexpr float ACI_KAZANCI        = 2.0f;
constexpr float SATIR_KAZANCI      = 0.6f;
constexpr float DUZELTME_M_S       = 0.03f;   // Düz giderken iki palet arası en çok fark.
constexpr float ACI_TOLERANSI_RAD  = 0.026f;  // 1,5 derece.

// --- INA226 sınırları: ÖLÇÜLMEDİ, VARSAYIM ----------------------------------
constexpr float AKU_EN_AZ_V        = 21.0f;
constexpr unsigned long AKU_BEKLE_MS = 2000;
constexpr float AKIM_EN_COK_A      = 4.0f;
constexpr unsigned long AKIM_BEKLE_MS = 500;
constexpr unsigned long VERI_OMRU_MS = 100;
