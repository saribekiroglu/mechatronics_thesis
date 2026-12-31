// ============================================================================
//  panel_haritasi.h  -  HANGİ NOKTA TEMİZLENDİ, HANGİ NOKTA ISLAK?
//  Panel 2 cm'lik karelere bölünür. Su ve fırça birlikte açıkken fırçanın cama
//  değdiği çizgi kareleri "temiz ve ıslak" yapar. Kuruma hesaba katılmaz.
// ============================================================================
#pragma once
#include <cmath>
#include <vector>

struct PanelHaritasi {
  static constexpr double BOY = 4.80, EN = 5.00, KARE = 0.02;
  static constexpr int NU = 240, NV = 250;
  std::vector<unsigned char> temiz = std::vector<unsigned char>(NU * NV, 0);
  int sayi = 0;

  static bool ustunde(double u, double v) { return std::fabs(u) < BOY / 2 && std::fabs(v) < EN / 2; }
  static int kare(double u, double v) {
    return (int)((u + BOY / 2) / KARE) * NV + (int)((v + EN / 2) / KARE);
  }
  bool islak(double u, double v) const { return ustunde(u, v) && temiz[kare(u, v)]; }
  double oran() const { return (double)sayi / (NU * NV); }

  void fircala(double u, double v, double aci) {   // Fırça: 45 cm en, camda 3 cm'lik iz (kabul).
    const double c = std::cos(aci), s = std::sin(aci);
    for (double x = 0.285; x <= 0.3151; x += 0.01)
      for (double y = -0.225; y <= 0.2251; y += 0.01) {
        const double a = u + c * x - s * y, b = v + s * x + c * y;
        if (ustunde(a, b) && !temiz[kare(a, b)]) { temiz[kare(a, b)] = 1; sayi++; }
      }
  }
};
