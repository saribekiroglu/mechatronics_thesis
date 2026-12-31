// ============================================================================
//  robot_modeli.h  -  ROBOTUN HAREKET MODELİ (gerçeğin yerine geçen kısım)
//  Beyin bu dosyayı görmez. Yalnız gözlemci kullanır ve robotu buna göre taşır.
//
//  u: panelde yukarı, v: panelde sola, aci: 0 yukarı bakar, +90 sola bakar.
//
//  MATEMATIK: Projenin matematiksel analizindeki kayma oranı ve yanal kayma.
//  KUVVET   : Her adımda kuvvet dengesi çözülür. Palet temasının her noktasında
//             Coulomb sürtünmesi vardır ve kaymanın tam tersine çalışır.
// ============================================================================
#pragma once
#include "evren.h"                            // Bu evrenin eğimi, sürtünmesi, modeli.
#include <algorithm>
#include <array>
#include <cmath>
#include <deque>
#include <functional>

struct RobotModeli {
  // Rev5
  static constexpr double M = 12.14, G = 9.81, B = 0.439, L = 0.40, H_AGIRLIK = 0.075, X_AGIRLIK = -0.005;
  static constexpr double R_KASNAK = 0.032, VERIM = 0.85, HORTUM_N = 5, YUVARLANMA = 0.03;
  static constexpr double FIRCA_N = 10, FIRCA_MU = 0.40, FIRCA_X = 0.30, FIRCA_EN = 0.45;
  static constexpr double GECIKME_S = 0.15, FREN_M_S2 = 0.85;   // Durma hesabındaki kabuller.
  static constexpr double YUMUSATMA = 1e-4;   // m/s. Duran temas için sayısal pay (0,1 mm/s).
  static constexpr int HUCRE = 21;            // Her palette temas noktası sayısı.

  double egim = EGIM_DERECE;                  // Panel eğimi, derece. Gözlemci sahneden okuyup yazar.
  double u = 0, v = 0, aci = 0;               // Gerçek konum.
  double Vu = 0, Vv = 0, w = 0;               // Gerçek hız.
  double solEnk = 0, sagEnk = 0;              // Paletlerin döndüğü yol.
  double solHiz = 0, sagHiz = 0;              // Paletlerin gerçek hızı.
  double solKuvvet = 0, sagKuvvet = 0, enBuyukTork = 0;
  std::deque<std::pair<double, double>> emirler;

  static double yaklas(double x, double hedef, double adim) { return std::clamp(hedef, x - adim, x + adim); }

  // Emir 0,15 s gecikir; yavaşlama 0,85 m/s2 ile sınırlıdır.
  void motorlar(double sol, double sag, double dt) {
    emirler.push_back({sol, sag});
    if ((double)emirler.size() * dt > GECIKME_S) { sol = emirler.front().first; sag = emirler.front().second; emirler.pop_front(); }
    else sol = sag = 0;
    solHiz = yaklas(solHiz, sol, FREN_M_S2 * dt);
    sagHiz = yaklas(sagHiz, sag, FREN_M_S2 * dt);
    solEnk += solHiz * dt;
    sagEnk += sagHiz * dt;
  }

  void adim(double solEmir, double sagEmir, bool fircaDonuyor, double dt,
            const std::function<double(double, double)>& surtunme) {
    motorlar(solEmir, sagEmir, dt);
    if (KUVVET_MODELI) kuvvetAdimi(fircaDonuyor, dt, surtunme);
    else matematikAdimi(dt);
    u += Vu * dt; v += Vv * dt; aci += w * dt;
    aci = std::atan2(std::sin(aci), std::cos(aci));
  }

  void matematikAdimi(double dt) {
    (void)dt;
    const double U = (solHiz + sagHiz) / 2 * (1 - KAYMA_ORANI);
    w = (sagHiz - solHiz) / B;
    const double kay = std::fabs(U) > 1e-4 ? YANAL_KAYMA_M_S * std::fabs(std::sin(aci)) : 0;
    Vu = U * std::cos(aci) - kay;
    Vv = U * std::sin(aci);
  }

  void kuvvetAdimi(bool fircaDonuyor, double dt, const std::function<double(double, double)>& surtunme) {
    const double th = egim * M_PI / 180, c = std::cos(aci), s = std::sin(aci);
    const double Wn = M * G * std::cos(th), Wt = M * G * std::sin(th);
    const double N = Wn - FIRCA_N;            // Fırça yayla basar, paletlerden 10 N alır.
    const double xc = (Wn * X_AGIRLIK - Wt * c * H_AGIRLIK - FIRCA_N * FIRCA_X) / N;  // Basıncın merkezi.
    const double yan = Wt * s * H_AGIRLIK / B;   // Yokuş aşağıdaki palet daha çok yüklenir.
    const double Npalet[2] = {N / 2 + yan, N / 2 - yan}, vb[2] = {solHiz, sagHiz};

    struct Nokta { double x, y, bant, sinir; int palet; };
    std::array<Nokta, 2 * HUCRE + 9> p; int n = 0;
    for (int k = 0; k < 2; k++) {
      const double y = k == 0 ? B / 2 : -B / 2;
      double toplam = 0; const int ilk = n;
      for (int i = 0; i < HUCRE; i++) {
        const double x = -L / 2 + L * (i + 0.5) / HUCRE;
        const double yuk = std::max(0.0, 1 + 12 * xc * x / (L * L));
        toplam += yuk;
        p[n++] = {x, y, vb[k], yuk, k};
      }
      for (int i = ilk; i < n; i++)
        p[i].sinir *= Npalet[k] / toplam * surtunme(u + c * p[i].x - s * y, v + s * p[i].x + c * y);
    }
    if (!fircaDonuyor)                        // Duran fırça camda sürünür, dönüşe de direnir.
      for (int i = 0; i < 9; i++) p[n++] = {FIRCA_X, FIRCA_EN * ((i + 0.5) / 9 - 0.5), 0, FIRCA_N * FIRCA_MU / 9, -1};

    // Sabit kuvvetler (robot ekseninde): ağırlık + hortum aşağı, yuvarlanma, dönen fırça.
    const auto yuv = [&](int k) { return -YUVARLANMA * Npalet[k] * std::tanh(vb[k] / 0.002); };
    const double Fx = -(Wt + HORTUM_N) * c + yuv(0) + yuv(1) - (fircaDonuyor ? FIRCA_N * FIRCA_MU : 0);
    const double Fy = (Wt + HORTUM_N) * s;
    const double Mz = -(B / 2) * yuv(0) + (B / 2) * yuv(1);
    const double I = M / 12 * (0.60 * 0.60 + 0.48 * 0.48);
    const double q0[3] = {Vu * c + Vv * s, -Vu * s + Vv * c, w};
    const double kut[3] = {M / dt, M / dt, I / dt}, F[3] = {Fx, Fy, Mz};

    // Dışbükey enerjiyi küçült: örtük Euler + Newton + adım kısaltma.
    double q[3] = {q0[0], q0[1], q0[2]};
    const double e2 = YUMUSATMA * YUMUSATMA;
    const auto enerji = [&](const double* r) {
      double E = 0;
      for (int j = 0; j < 3; j++) E += kut[j] / 2 * (r[j] - q0[j]) * (r[j] - q0[j]) - F[j] * r[j];
      for (int i = 0; i < n; i++) {
        const double sx = r[0] - r[2] * p[i].y - p[i].bant, sy = r[1] + r[2] * p[i].x;
        E += p[i].sinir * std::sqrt(sx * sx + sy * sy + e2);
      }
      return E;
    };
    for (int tur = 0; tur < 60; tur++) {
      double g[3], A[3][3] = {};
      for (int j = 0; j < 3; j++) { g[j] = kut[j] * (q[j] - q0[j]) - F[j]; A[j][j] = kut[j]; }
      for (int i = 0; i < n; i++) {
        const double sx = q[0] - q[2] * p[i].y - p[i].bant, sy = q[1] + q[2] * p[i].x;
        const double r = std::sqrt(sx * sx + sy * sy + e2), k = p[i].sinir / r;
        const double gx = k * sx, gy = k * sy;
        const double hxx = k * (1 - sx * sx / (r * r)), hyy = k * (1 - sy * sy / (r * r)), hxy = -k * sx * sy / (r * r);
        const double Jx[3] = {1, 0, -p[i].y}, Jy[3] = {0, 1, p[i].x};
        for (int a = 0; a < 3; a++) {
          g[a] += Jx[a] * gx + Jy[a] * gy;
          for (int b = 0; b < 3; b++)
            A[a][b] += Jx[a] * hxx * Jx[b] + Jy[a] * hyy * Jy[b] + (Jx[a] * Jy[b] + Jy[a] * Jx[b]) * hxy;
        }
      }
      if (std::fabs(g[0]) + std::fabs(g[1]) + 5 * std::fabs(g[2]) < 1e-5) break;
      const double d = A[0][0] * (A[1][1] * A[2][2] - A[1][2] * A[2][1]) - A[0][1] * (A[1][0] * A[2][2] - A[1][2] * A[2][0]) +
                       A[0][2] * (A[1][0] * A[2][1] - A[1][1] * A[2][0]);
      double dq[3];
      for (int j = 0; j < 3; j++) {
        double C[3][3];
        for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++) C[a][b] = b == j ? -g[a] : A[a][b];
        dq[j] = (C[0][0] * (C[1][1] * C[2][2] - C[1][2] * C[2][1]) - C[0][1] * (C[1][0] * C[2][2] - C[1][2] * C[2][0]) +
                 C[0][2] * (C[1][0] * C[2][1] - C[1][1] * C[2][0])) / d;
      }
      const double E0 = enerji(q), egim = g[0] * dq[0] + g[1] * dq[1] + g[2] * dq[2];
      double t = 1, r[3];
      for (int deneme = 0; deneme < 40; deneme++, t /= 2) {
        for (int j = 0; j < 3; j++) r[j] = q[j] + t * dq[j];
        if (enerji(r) <= E0 + 1e-4 * t * egim + 1e-13) break;
      }
      for (int j = 0; j < 3; j++) q[j] = r[j];
    }
    double Fp[2] = {};
    for (int i = 0; i < n; i++) if (p[i].palet >= 0) {
      const double sx = q[0] - q[2] * p[i].y - p[i].bant, sy = q[1] + q[2] * p[i].x;
      Fp[p[i].palet] -= p[i].sinir * sx / std::sqrt(sx * sx + sy * sy + e2);
    }
    solKuvvet = Fp[0]; sagKuvvet = Fp[1];
    for (int k = 0; k < 2; k++)
      if (std::fabs(vb[k]) > 1e-3) enBuyukTork = std::max(enBuyukTork, std::fabs(Fp[k] - yuv(k)) * R_KASNAK / VERIM);
    Vu = q[0] * c - q[1] * s;
    Vv = q[0] * s + q[1] * c;
    w = q[2];
  }
};
