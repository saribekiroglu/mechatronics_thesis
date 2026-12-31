# Telemetri ve Firebase veri yapısı

Robot ve depo verilerini ESP-NOW ile köprü kartına yollar; bu kart telefon hotspot'u üzerinden Firebase Realtime Database'e yazar. Uygulama (`uygulama/`) buradan okur. Bu yapı başlangıç önerisidir, ihtiyaca göre değiştirilebilir.

> Şarj istasyonu kalktı (karar #26). Köprünün hangi kart olacağı (örn. depo ESP32) henüz seçilmedi.

## Bağlantı
- Hotspot: **2,4 GHz**, kanal sabit (öneri: 6). ESP-NOW eşleri de aynı kanalda olmalı (köprü STA modunda AP kanalını kullanır).
- Köprü kimliği: Firebase Auth e-posta/şifre hesabı `kopru@ges-robotu.local` (şifre `secrets.h`'de, repoya girmez). REST ile `idToken` alınır, `?auth=<idToken>` ile yazılır.
- Yazma sıklığı: `canli` 1 Hz (üzerine yazılır); `gunluk` 30 s'de bir; `gorevler`, `uyarilar` olay olduğunda.

## Yollar
| Yol | İçerik | Yazan |
|---|---|---|
| `canli` | Anlık durum (aşağıda) – tek kayıt, üzerine yazılır | Köprü |
| `gunluk/YYYY-AA-GG` (yerel tarih, TR saati) | `{sure_s, alan_m2, su_l, enerji_wh}` | Köprü |
| `gorevler/<id>` | `{bas, sure_s, alan_m2, su_l, enerji_wh, bitis_nedeni}` | Köprü |
| `uyarilar/<id>` | `{ts, seviye: bilgi/uyari/kritik, mesaj, kod}` | Köprü |
| `bakim/<parca>` | `{ad, sayac, esik, birim, son_degisim, not}` – sayaçları köprü artırır, sıfırlamayı uygulama yapar | Köprü + uygulama |
| `komut` | (v3) `{istek: BASLA/DON/DUR, ts, kim}` – robot ancak güvenli koşullarda uygular | Uygulama |

## `canli` alanları
| Alan | Birim | Kaynak |
|---|---|---|
| `durum` | BEKLEMEDE / TEMIZLIYOR / TIRMANIYOR / DONUYOR / HATA / ACIL_STOP | Robot durum makinesi |
| `batarya_yuzde`, `batarya_v`, `akim_a` | %, V, A | INA226 (akım sayma) |
| `sicaklik_bat` | °C | DS18B20; elektrik şemasında yok, boş kalır |
| `su_litre`, `su_dk_kaldi` | L, dk | Damacana tartısı (yük hücresi + HX711); kalan = su / ortalama debi |
| `sira`, `konum_m` | –, m | Yapılandırılmış harita + enkoder |
| `kir_on`, `kir_arka` | ham değer | Keyence CZ-V21A (H35S fırça önü, H32 arkası). Elektrik şemasında yok (#25), kesinleşirse boş kalır |
| `firca_akim_a` | A | Fırça motoru akımı (yıpranma trendi için); INA226 yalnız toplam akımı ölçer, ayrı ölçüm yok |
| `ts` | ms (Unix) | Köprü saati (NTP) |

## Bakım sayaçları (başlangıç eşikleri – tahmini, testle güncellenecek)
| Parça | Sayaç | Eşik | Not |
|---|---|---|---|
| Rulo fırça | çalışma saati | 100 saat | Ayrıca aynı devir/baskıda fırça akımı trendi ve CZ temizlik kalitesi izlenir |
| Palet kayışları | km | 50 km | Enkoder mesafesi |
| Sürüş motorları | saat | 500 saat | |
| Pompa | saat | 300 saat | Depo kartı |
| Nozul/süzgeç temizliği | saat | 20 saat | |
| Batarya | döngü | 2000 döngü | LiFePO4 eşiği; Rev5 kuru aküsü için belirlenecek |

## Ek donanım
Damacana tartısı (50 kg yük hücresi + HX711) ve pompa çıkışına akış sensörü (YF-S201 tipi) – depo kartına bağlanır.
