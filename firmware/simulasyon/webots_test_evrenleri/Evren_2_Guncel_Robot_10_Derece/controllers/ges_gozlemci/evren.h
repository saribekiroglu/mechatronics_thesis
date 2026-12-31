// ============================================================================
//  evren.h  -  EVREN 2: GÜNCEL ROBOT (REV5): GERÇEĞİN AYARLARI (beyin bunları görmez)
// Sürtünme: Rev5 kabulleri, kuru 0,60 ve ıslak 0,40. Ölçüm değil.
// Kayma elle girilmez, kuvvet dengesinden kendiliğinden çıkar.
// ============================================================================
#pragma once
#define EVREN_ADI "EVREN 2: GÜNCEL ROBOT (REV5)"
constexpr double EGIM_DERECE = 10;         // Asıl eğim sahne dosyasından okunur.
constexpr double MU_KURU = 0.6, MU_ISLAK = 0.4;
constexpr bool   KUVVET_MODELI = true;    // true: kuvvet dengesi, false: analizdeki kayma sayıları.
constexpr double KAYMA_ORANI = 0.0, YANAL_KAYMA_M_S = 0.0;
constexpr double BASLA_U = -2.04, BASLA_V = -2.22, BASLA_ACI = 1.5707963267949;   // m, m, rad.
