# Telemetri ve Firebase veri yapısı

Robot ve depo verilerini ESP-NOW ile istasyona yollar; istasyon ESP32 telefon hotspot'u üzerinden Firebase Realtime Database'e yazar. Uygulama (`uygulama/`) buradan okur. Bu yapı başlangıç önerisidir, ihtiyaca göre değiştirilebilir.

## Bağlantı
- Hotspot: **2,4 GHz**, kanal sabit (öneri: 6). ESP-NOW eşleri de aynı kanalda olmalı (istasyon STA modunda AP kanalını kullanır).
- İstasyon kimliği: Firebase Auth e-posta/şifre hesabı `istasyon@ges-robotu.local` (şifre `secrets.h`'de, repoya girmez). REST ile `idToken` alınır, `?auth=<idToken>` ile yazılır.
- Yazma sıklığı: `canli` 1 Hz (üzerine yazılır); `gunluk` 30 s'de bir; `gorevler`, `uyarilar` olay olduğunda.

## Yollar
| Yol | İçerik | Yazan |
|---|---|---|
| `canli` | Anlık durum (aşağıda) – tek kayıt, üzerine yazılır | İstasyon |
| `gunluk/YYYY-AA-GG` (yerel tarih, TR saati) | `{sure_s, alan_m2, su_l, enerji_wh}` | İstasyon |
| `gorevler/<id>` | `{bas, sure_s, alan_m2, su_l, enerji_wh, bitis_nedeni}` | İstasyon |
| `uyarilar/<id>` | `{ts, seviye: bilgi/uyari/kritik, mesaj, kod}` | İstasyon |
| `istasyon` | İstasyonun anlık durumu (aşağıda) – tek kayıt, üzerine yazılır, 1 Hz | İstasyon |
| `istasyon_gecmis/<id>` | `{ts, v, a}` – şarj sırasında dakikada bir; yeni şarj başlarken eski kayıtlar silinir | İstasyon |
| `bakim/<parca>` | `{ad, sayac, esik, birim, son_degisim, not}` – sayaçları istasyon artırır, sıfırlamayı uygulama yapar | İstasyon + uygulama |
| `komut` | (v3) `{istek: BASLA/DON/DUR, ts, kim}` – robot ancak güvenli koşullarda uygular | Uygulama |

## `canli` alanları
| Alan | Birim | Kaynak |
|---|---|---|
| `durum` | BEKLEMEDE / TEMIZLIYOR / TIRMANIYOR / DONUYOR / SARJ / HATA / ACIL_STOP | Robot durum makinesi |
| `batarya_yuzde`, `batarya_v`, `akim_a` | %, V, A | INA226 (akım sayma) |
| `sicaklik_bat` | °C | DS18B20; elektrik şemasında yok, boş kalır |
| `su_litre`, `su_dk_kaldi` | L, dk | Damacana tartısı (yük hücresi + HX711); kalan = su / ortalama debi |
| `sira`, `konum_m` | –, m | Yapılandırılmış harita + enkoder |
| `kir_on`, `kir_arka` | ham değer | Keyence CZ-V21A (H35S fırça önü, H32 arkası). Elektrik şemasında yok (#25), kesinleşirse boş kalır |
| `firca_akim_a` | A | Fırça motoru akımı (yıpranma trendi için); INA226 yalnız toplam akımı ölçer, ayrı ölçüm yok |
| `ts` | ms (Unix) | İstasyon saati (NTP) |

## `istasyon` alanları
| Alan | Birim | Kaynak |
|---|---|---|
| `durum` | BOS / YANASIYOR / DOGRULANIYOR / SARJ / DOLU / HATA | İstasyon durum makinesi |
| `kontak`, `sensor`, `role` | true / false | Sinyal kontağı, yerleşme sensörü, şarj rölesi |
| `asama` | SABIT_AKIM / SABIT_GERILIM / KORUMA | Şarj aşaması |
| `sarj_v`, `sarj_a` | V, A | İstasyon tarafında akım/gerilim ölçümü |
| `sarj_ah`, `sarj_s`, `kalan_s` | Ah, s, s | Bu şarjda verilen yük, geçen süre, tahmini kalan süre |
| `kutu_c` | °C | İstasyon kutusu sıcaklığı |
| `robot_ts`, `depo_ts` | ms (Unix) | Robottan ve depodan gelen son sinyal |
| `ts` | ms (Unix) | İstasyon saati (NTP) |

Ekrandaki sınırlar (30,0 V ve 2,1 A) 2 × 12 V 7 Ah seri kuru akü içindir; kullanılan akünün etiketinden teyit edilmeli. Sınır kontrolü yalnız gösterimdir, koruma şarj cihazı ve donanımda kalır.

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
