# Webots test evrenleri

Rev5 robotunun üç ayrı Webots R2027a sahnesi (25.12.2026). Kontrol kodu C++ ile yazıldı. Her klasör kendi başına çalışır, içindeki PDF o evrenin raporudur.

| Klasör | Ne deniyor? | Eğim | Kayıtlı sonuç (`logs/referans_ozet.txt`) |
|---|---|---|---|
| `Evren_1_Matematik_Model_15_Derece` | Tam temizlik, kayma değerleri matematik modelden | 15° | Görev bitti, 14 sıra, %88,79 kapsama, 1560 s |
| `Evren_2_Guncel_Robot_10_Derece` | Tam temizlik, kayma kuvvet dengesinden | 10° | Görev bitti, 11 sıra, %80,34 kapsama, 1295 s |
| `Evren_3_Kuru_Tirmanma_10_Derece` | Yalnız kuru tırmanma | 10° (karşılaştırma: 15°) | Üst kenara ulaştı, 53 s |

## Sınırlar

- Hareketi Webots'un fizik motoru değil, `controllers/ges_gozlemci/robot_modeli.h` hesaplar. Robot sahnede hesaplanan konuma taşınır.
- Evren 1'de kuvvet ve tork hesabı yoktur, robotun tutunduğu kabul edilir. Özetteki 0 Nm bu yüzdendir.
- Sürtünme değerleri kabuldür, bizim paletle ölçülmedi. Akü ve akım sınırları da varsayımdır.
- Bu kod ESP32'ye yüklenecek yazılım değildir.

## Çalıştırma (Windows)

1. `1_EVRENI_AC.bat` dosyasını çalıştır. Webots yolu `D:\Webots` olarak yazılıdır. Seninki başka yerdeyse `worlds/` içindeki `.wbt` dosyasını doğrudan Webots ile aç.
2. Sahnede **S** başlatır, **E** acil durdurur, **R** sıfırlar. Diğer tuşlar ekranda yazar.
3. Derlenmiş `.exe` dosyaları hazırdır. Kodu değiştirirsen `2_DERLE_kod_degisirse.bat` ile yeniden derle; Webots yolun farklıysa içindeki `D:\Webots` satırlarını düzelt.

Her koşu `logs/` içine CSV ve özet yazar. Git'e yalnız `referans`, `devam` ve `karsilastirma_15` özetleri girer.
