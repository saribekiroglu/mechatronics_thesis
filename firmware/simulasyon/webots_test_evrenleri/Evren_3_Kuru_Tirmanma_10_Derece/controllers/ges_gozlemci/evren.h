// ============================================================================
//  evren.h  -  EVREN 3: KURU TIRMANMA: GERÇEĞİN AYARLARI (beyin bunları görmez)
// Sürtünme: panel camında ölçülmüş kauçuk değerlerinden, Shore A50 için ara değer.
// Kaynak: MDPI Appl. Sci. 14(1), 145. A50 bizim paletin ölçülmüş sertliği değil, kabul.
// ============================================================================
#pragma once
#define EVREN_ADI "EVREN 3: KURU TIRMANMA"
constexpr double EGIM_DERECE = 10;         // Asıl eğim sahne dosyasından okunur.
constexpr double MU_KURU = 0.456, MU_ISLAK = 0.404;
constexpr bool   KUVVET_MODELI = true;    // true: kuvvet dengesi, false: analizdeki kayma sayıları.
constexpr double KAYMA_ORANI = 0.0, YANAL_KAYMA_M_S = 0.0;
constexpr double BASLA_U = -2.04, BASLA_V = 0, BASLA_ACI = 0.0;   // m, m, rad.
