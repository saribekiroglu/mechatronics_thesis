// ============================================================================
//  evren.h  -  EVREN 1: MATEMATİK MODEL: GERÇEĞİN AYARLARI (beyin bunları görmez)
// Kayma oranı ve yanal kayma: matematiksel analizdeki kabuller (MATLAB s02).
// Analizdeki "model %10 yanılıyor" durumu: gerçek yanal kayma 10 mm/s, beyin 9 mm/s sanıyor.
// Bu modelde sürtünme katsayısı kullanılmaz, robot tutunuyor kabul edilir.
// ============================================================================
#pragma once
#define EVREN_ADI "EVREN 1: MATEMATİK MODEL"
constexpr double EGIM_DERECE = 15;         // Asıl eğim sahne dosyasından okunur.
constexpr double MU_KURU = 0.6, MU_ISLAK = 0.4;
constexpr bool   KUVVET_MODELI = false;    // true: kuvvet dengesi, false: analizdeki kayma sayıları.
constexpr double KAYMA_ORANI = 0.08, YANAL_KAYMA_M_S = 0.01;
constexpr double BASLA_U = -1.98, BASLA_V = -2.22, BASLA_ACI = 1.5707963267949;   // m, m, rad.
