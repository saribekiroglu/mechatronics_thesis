# Rev5 hesapları (MATLAB)

**Güncel tasarımın (Rev5, 22.12.2026) hesapları.** `hesaplar_rev3.py` ve `hesaplar_rev4.py` eski tasarıma aittir, geçmiş için durur. Rev3'teki hidrolik ve rüzgâr hesaplarının Rev5 karşılığı yoktur. Dosya adındaki "kilitli", hesap girdilerinin sabitlendiği anlamına gelir.

Kaynak: Şasi Tasarım Raporu Rev5, 22.12.2026 ([`docs/raporlar/Sasi_Tasarim_Raporu_Rev5.docx`](../../../docs/raporlar/Sasi_Tasarim_Raporu_Rev5.docx)) ve BBA'nın hesap kabulleri. Girdiler `kilitli_sabitler.json` içindedir; Script 1 ve 2 bu dosyayı okur.

| Dosya | İçerik |
|---|---|
| `s01_kuvvet_tork_tutunma.m` | 10 / 12 / 12,14 / 13 kg için çekiş, tork, gerekli sürtünme, durma mesafesi |
| `s02_imu_pid_yanal_kayma.m` | Yaw PID ve yanal kayma benzetimi |
| `s03_gorev_enerji.m` | 24 V 7 Ah için görev süresi |

Çalıştırma (bu klasörde, MATLAB R2025b ile 24.12.2026'da denendi):

```
matlab -batch "s01_kuvvet_tork_tutunma; s02_imu_pid_yanal_kayma; s03_gorev_enerji"
```

Grafik ve CSV çıktıları `sonuclar/` altına yazılır, git'e girmez.

## 12,14 kg ve 15° sonuçları

| Büyüklük | Değer |
|---|---|
| Çekiş kuvveti | 45,40 N |
| Motor seçim torku (SF = 2) | 1,709 N·m/motor (≈17,4 kgf·cm) |
| Gerekli sürtünme katsayısı | 0,432 |
| Durma mesafesi | 15,76 mm |
| Görev süresi | ≈2,30 saat |

## Sınırlar

- Hesaplar yalnız ileri hareketi ve yay dönüşü kapsar. Geri gitme ve yerinde dönüş serbest bırakıldı (karar #28), hesabı henüz yok.
- Motor devri 23,87 rpm kabul edildi. Elektrik raporu (27.12.2026) 200:1, yükte 30 rpm motor öneriyor; nominal torku 3,1 N·m, buradaki 1,709 N·m seçim torkunun üstünde. Hız hesapta 0,08 m/s kaldı.
- Bunlar hesaptır, ölçüm değildir. Robot tartılmadı; 12,14 kg toplamında cıvata, köşebent, kablo ve kapak yok.
- r = 32 mm ve v = 0,08 m/s rapordan geri hesap, B = 439 mm plaka zincirinden türetme, L = 400 mm temas boyu kabulüdür.
- Sürtünme ölçülmedi. Islak cam senaryosundaki μ = 0,40, 15° tırmanış için gereken 0,432'nin altındadır.
- 2,30 saat, 40 W ortalama güç ve bataryanın %55'inin kullanılması kabulüne dayanır.
- Rev4 hesabından farklar (eğim, hız, hortum yükü, batarya, gövde) nedeniyle iki sonuç doğrudan karşılaştırılamaz. Eski kalan yerler: [`docs/karar_kaydi.md`](../../../docs/karar_kaydi.md).
