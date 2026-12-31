# Rev5 hesapları (MATLAB)

**Güncel tasarımın (Rev5, 22.12.2026) hesapları.** Eski hesaplar (`hesaplar_rev3.py`, `hesaplar_rev4.py`) `arsiv/mekanik/hesaplar/` içindedir. Rev3'teki hidrolik ve rüzgâr hesaplarının Rev5 karşılığı yoktur. Dosya adındaki "kilitli", hesap girdilerinin sabitlendiği anlamına gelir.

Kaynak: Şasi Tasarım Raporu Rev5, 22.12.2026 ([`docs/raporlar/Sasi_Tasarim_Raporu_Rev5.docx`](../../../docs/raporlar/Sasi_Tasarim_Raporu_Rev5.docx)) ve BBA'nın hesap kabulleri. Girdiler `kilitli_sabitler.json` içindedir; Script 1 ve 2 bu dosyayı okur.

| Dosya | İçerik |
|---|---|
| `s01_kuvvet_tork_tutunma.m` | 10 / 12 / 12,14 / 13 / 17 kg için çekiş, tork, gerekli sürtünme, durma mesafesi |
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

## 17 kg üst sınırında (karar #31)

Aynı kabullerle (fırça baskısı 10 N, hortum 5 N, kayış verimi 0,85). Son iki satır dışında `s01` denklemleri kullanıldı.

| Büyüklük | 12,14 kg, 15° | 17 kg, 15° | 17 kg, 20° |
|---|---|---|---|
| Çekiş kuvveti | 45,40 N | 60,10 N | 73,84 N |
| Gereken tork, paysız | 0,855 N·m (8,7 kgf·cm) | 1,131 N·m (11,5 kgf·cm) | 1,390 N·m (14,2 kgf·cm) |
| Motor seçim torku (SF = 2) | 1,709 N·m (17,4 kgf·cm) | 2,262 N·m (23,1 kgf·cm) | 2,780 N·m (28,3 kgf·cm) |
| Gerekli sürtünme katsayısı | 0,432 | 0,398 | 0,503 |
| Durma mesafesi (0,85 m/s² fren kabulü) | 15,76 mm | 15,76 mm | 15,76 mm |
| Yan kiriş gerilmesi (rapordaki 19 MPa kütleyle orantılandı) | 19 MPa | ≈27 MPa, katsayı ≈5,4 | – |

- Hortum çekişi 15 N olursa 17 kg için seçim torku 15°'de 26,9, 20°'de 32,2 kgf·cm olur.
- Durma mesafesi kütleden bağımsız çıkar çünkü fren ivmesi kabuldür, ölçülmedi. Yokuş aşağı, 15° ve μ = 0,40 iken tutunma 17 kg'da en çok ≈1,0 m/s² frene izin verir; 20°'de aynı μ ile ≈0,1 m/s² kalır, yani 15,76 mm orada geçerli değildir (bu 12,14 kg için de böyledir).
- Görev süresi 40 W ortalama güç kabulüne dayanır, kütleyi içermez. 17 kg tırmanırken mekanik güç yalnız ≈1,2 W artar; elektriksel karşılığı ölçülmedi.
- `s01` 17 kg satırıyla MATLAB'de henüz çalıştırılmadı; değerler aynı denklemlerle Python'da hesaplandı.

## Sınırlar

- Hesaplar yalnız ileri hareketi ve yay dönüşü kapsar. Geri gitme ve yerinde dönüş serbest bırakıldı (karar #28), hesabı henüz yok.
- Motor devri 23,87 rpm kabul edildi. Elektrik raporu (27.12.2026) 200:1, yükte 30 rpm motor öneriyor; nominal torku 3,1 N·m, buradaki 1,709 N·m (17 kg'da 2,262 N·m) seçim torkunun üstünde. Alınacak enkoderli motorun kendi tork değeri henüz bilinmiyor. Hız hesapta 0,08 m/s kaldı.
- Bunlar hesaptır, ölçüm değildir. Robot tartılmadı; 12,14 kg toplamında cıvata, köşebent, kablo ve kapak yok.
- r = 32 mm ve v = 0,08 m/s rapordan geri hesap, B = 439 mm plaka zincirinden türetme, L = 400 mm temas boyu kabulüdür.
- Sürtünme ölçülmedi. Islak cam senaryosundaki μ = 0,40, 15° tırmanış için gereken 0,432'nin altındadır.
- 2,30 saat, 40 W ortalama güç ve bataryanın %55'inin kullanılması kabulüne dayanır.
- Rev4 hesabından farklar (eğim, hız, hortum yükü, batarya, gövde) nedeniyle iki sonuç doğrudan karşılaştırılamaz. Eski kalan yerler: [`docs/karar_kaydi.md`](../../../docs/karar_kaydi.md).
