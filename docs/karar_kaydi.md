# Karar kaydı

Tasarım kararları burada tutulur. Kayıt bir izin süreci değildir; herkes kararı değiştirebilir, yalnızca neyin neden değiştiği görünsün diye satır eklenir. Karar değişirse eski satır silinmez; "Durum" sütunu **geçersiz** yapılır ve yeni satır eklenir.

| # | Tarih | Karar | Gerekçe | Karar veren | Durum |
|---|---|---|---|---|---|
| 1 | 09.2026 | Paletli yürüyüş (HTD 5M 25 mm, C = 520 mm) | Ağırlığı geniş şeride yayar, modül boşluklarını geçer; tekerlekte ıslak camda kayma bildirilmiş | Ekip | Geçerli – palet genişliği Faz-1 testine bağlı (40–60 mm) |
| 2 | 09.2026 | 12 V 60 rpm 16 kgf·cm sonsuz vidalı motor (sürüş + fırça aynı model) | Bataryayla doğrudan çalışır, enerjisizken kendinden kilitli, tek tip yedek | Ekip | Geçerli – tork payı ≈1,1; 24 V seçeneği açık. 10.11.2026: üretici sitesinde 31ZY-EN tork tablosu çelişkili (12 V ~60 rpm'de sürekli ≈5 kgf·cm); 5840-555-EN (12 V, 108:1, 15 kgf·cm) aday, yeni boyutla hesap yenilenince karar verilecek |
| 3 | 09.2026 | Tek beyin ESP32-S3 + Arduino Nano harici watchdog + donanım E-stop | Kamera kalkınca Pi gereksiz; güvenlik yazılımdan bağımsız | Ekip | Geçerli |
| 4 | 10.2026 | Temizlik: su + rulo fırça | Nem/çiy tozu cama yapıştırır, kuru temizlik yetersiz | Ekip | Geçerli |
| 5 | 10.2026 | Kamera yok; kir tespiti sensörle | Maliyet, işlem gücü, güneşte görüntü sorunları | Ekip | Geçerli |
| 6 | 10.2026 | Pompa robotta (0,57 kg) | – | Ekip | **Geçersiz** → #7 |
| 7 | 10.2026 | Pompa depo/damacana yanında, basınç şalterli; robotta yalnız NC vana | Emiş yüksekliği sınırı (≈1,8 m) panel yüksekliğinde riskli; robot 0,42 kg hafifler; su kontrolü haberleşmeden bağımsız | Ekip | Geçerli |
| 8 | 10.2026 | Prototip deposu 19 L damacana | Basit prototip; ≈30–60 m² temizlik yeter | YTS | Geçerli |
| 9 | 10.2026 | Robot ↔ depo/istasyon ESP-NOW, 1 Hz yaşam sinyali, 3 s kayıpta pompa kapanır | Wi-Fi altyapısız, düşük gecikme; güvenlik kablolu kalır | Ekip | Geçerli |
| 10 | 10.2026 | Konum: yapılandırılmış harita + enkoder + manyetometresiz IMU, kenarda/istasyonda sıfırlama | Panel sırası sabit dikdörtgen; SLAM gereksiz | Ekip | Geçerli |
| 11 | 10.2026 | Şarj: Type-C atölye girişi | – | YTS | **Geçersiz** → #12 |
| 12 | 10.2026 | Şarj yalnız kontaklı istasyondan (IR işaret + V kılavuz + yaylı kontak, 14,6 V CC/CV); robotta ayrı soket yok | Açık havada soket su/toz alır; otomatik yerleşmede fişe girmek hassas hizalama ister | Ekip | Geçerli |
| 13 | 10.2026 | Ekipteki Keyence sensörler kullanılacak: CZ-V21A + CZ-H35S/H32 kir, LR-ZB250AN ön kenar, LV-S41 + LV-N12N yedek kenar | Elde mevcut, endüstriyel; kir tespiti boşluğunu kapatır | Ekip | Geçerli – kütle/güç etkisi cam testinden sonra hesaplara girecek |
| 14 | 10.2026 | Strateji: "kuru tırman, ıslak in" | Islak camda tırmanma çekişi yetersiz (oran 0,63) | Ekip | Geçerli – Faz-1 testiyle doğrulanacak |
| 15 | 18.10.2026 | Mobil uygulama ilk prototipe eklendi (R3'te "kapsam dışı" idi) | Bakım, su ve çalışma takibi; okul tanıtımı | Ekip | Geçerli |
| 16 | 18.10.2026 | Uygulama PWA (web uygulaması, "Ana Ekrana Ekle"); Apple Developer/App Store yok | Ücretsiz, iPhone + Android, kurulum kolay | YTS | Geçerli |
| 17 | 18.10.2026 | Veritabanı Firebase Realtime Database; istasyon ESP32 köprü | ESP32 desteği kolay, canlı veri, ücretsiz plan yeterli | Ekip | Geçerli |
| 18 | 18.10.2026 | Prototipte bağlantı telefon hotspot'u (2,4 GHz, sabit kanal); modem/4G yok | Okul ağı ESP32 için sorunlu; tanıtım için yeterli | Ekip | Geçerli – sahada 4G modem gerekebilir |
| 19 | 18.10.2026 | Su seviyesi damacana tartısıyla (yük hücresi + HX711); isteğe bağlı akış sensörü | Litre cinsinden doğrudan ölçüm | Ekip | Geçerli |
| 20 | 10.11.2026 | Robot boyutu 500 × 600 mm (önceki 700 × 500 mm), tek rulo fırça | Ekip kararı | Ekip | Geçerli – kütle, çekiş, tork, enerji hesapları ve fırça boyu yeni boyuta göre yenilenecek |
| 21 | 24.12.2026 | Rev5 mekanik: 600 (boy) × 480 (en) × 190 mm, 12,14 kg ara toplam, kasnak ekseni 400 mm, önde Ø90 × 450 mm fırça, 15° nominal / 20° üst sınır, 0,08 m/s | Şasi Tasarım Raporu Rev5 (22.12.2026); hesap: `mekanik/hesaplar/rev5/` | BBA (öneri) | Rev5 önerisi (BBA), ekip teyidi bekliyor – #1, #2, #20 geçerliliğini korur |
| 22 | 24.12.2026 | Rev5 elektrik ve yazılım: ESP32-WROOM-32D, 3 × BTS7960B, 24 V motorlar, prototipte 2 × 12 V 7 Ah seri kuru akü | BBA'nın Rev5 çalışma notları; iskelet: `firmware/robot/` | BBA (öneri) | Rev5 önerisi (BBA), ekip teyidi bekliyor – #2, #3, #12 geçerliliğini korur |
| 23 | 24.12.2026 | Rev5 hareket: yatay satır temizliği, yalnız ileri, R = 0,50 m yay dönüş | BBA'nın Rev5 çalışma notları; benzetim: `firmware/simulasyon/webots_rev5/` | BBA (öneri) | Rev5 önerisi (BBA), ekip teyidi bekliyor – #14 geçerliliğini korur; fizikli rota denemeleri başarısız |

## Rev5 önerisi – çelişkiler

Rev5 önerisi (BBA), ekip teyidi bekliyor. "Ekip" sütunu geçerli kararları ve 11.11.2026 tarihli Rev4 dosyalarını gösterir; bunlar değiştirilmedi.

| Konu | Ekip (geçerli) | Rev5 önerisi | Neden önemli? |
|---|---|---|---|
| Gövde | #20: 500 × 600 mm. Rev4 hesap ve CAD: boy 500, en 600 | Boy 600, en 480 mm | Yürüme yönü de değişiyor; Rev4 şasi modeli Rev5'e uymaz |
| Kütle | Hedef ≤ 10 kg; Rev4 hesabı 8,6–9,3 kg | 12,14 kg ara toplam | 10 kg hedefi aşılıyor |
| Eğim | 20° | 15° nominal, 20° üst sınır | Rev5 tork ve sürtünme sonuçları 15° içindir |
| Kasnak | #1: C = 520 mm; Rev4: 425 mm, 30 diş | C = 400 mm, 40 diş | Kayış boyu ve tork değişir |
| Fırça yeri / boyu | Rev4 CAD: orta arkada, 400 mm (yer tutucu) | Önde, 450 mm | Taşıyıcı ve ağırlık merkezi değişir |
| Hız | Rev4: 0,15 m/s | 0,08 m/s | Temizlik kapasitesi |
| Motor | #2: 12 V, 60 rpm, 16 kgf·cm (24 V seçeneği açık) | 24 V, 23,87 rpm; hesapta 17,4 kgf·cm (SF = 2) | Aynı motor 120 rpm fırçayı doğrudan süremez |
| Batarya / şarj | 12,8 V 12 Ah LiFePO4; #12: 14,6 V CC/CV istasyon | 24 V kurşun-asit (2 × 12 V seri) | **14,6 V LiFePO4 şarjı bu aküyle uyumsuz**; istasyon, BMS ve gerilim seviyeleri etkilenir |
| Beyin | #3: ESP32-S3 | ESP32-WROOM-32D | Pin planı ve çevre birimleri farklı |
| Watchdog | #3: Arduino Nano | Bağımsız harici watchdog (parça belirtilmedi) | E-stop zinciri netleşmeli |
| Kenar algılama | 4 × VL53L0X; Keyence LR-ZB250AN ön, LV yedek | Yalnız önde iki Keyence lazer | Yan ve arka kenar kapsamı |
| Haberleşme kaybı | #9: 3 s sonra pompa kapanır | Robot tarafında, benzetimde 0,25 s ACK kaybında durur | İki süre birlikte tanımlanmalı |
| Temizlik yönü | #14: kuru tırman, ıslak in | Yatay satırlar | Islak camda yanal kayma riski |
| Durum adları | `docs/telemetri.md`: BEKLEMEDE, TIRMANIYOR, TEMIZLIYOR, DONUYOR, SARJ, HATA, ACIL_STOP | BEKLEME, KURU_TIRMANMA, YATAY_TEMIZLIK, YAY_DONUS, UST_SATIRA_GECIS, ACIL_DURUS | Uygulama Rev5 adlarını tanımaz; Rev5'te SARJ ve HATA karşılığı yok |
