# Karar kaydı

Tasarım kararları burada tutulur. Kayıt bir izin süreci değildir; herkes kararı değiştirebilir, yalnızca neyin neden değiştiği görünsün diye satır eklenir. Karar değişirse eski satır silinmez; "Durum" sütunu **geçersiz** yapılır ve yeni satır eklenir. Baştan sona okunacak özet ve vazgeçilenler: [`proje_gecmisi.md`](proje_gecmisi.md).

| # | Tarih | Karar | Gerekçe | Karar veren | Durum |
|---|---|---|---|---|---|
| 1 | 09.2026 | Paletli yürüyüş (HTD 5M 25 mm, C = 520 mm) | Ağırlığı geniş şeride yayar, modül boşluklarını geçer; tekerlekte ıslak camda kayma bildirilmiş | Ekip | **Geçersiz** → #21 (paletli yürüyüş sürüyor, kasnak ekseni değişti) |
| 2 | 09.2026 | 12 V 60 rpm 16 kgf·cm sonsuz vidalı motor (sürüş + fırça aynı model) | Bataryayla doğrudan çalışır, enerjisizken kendinden kilitli, tek tip yedek | Ekip | **Geçersiz** → #22. Önceki not: tork payı ≈1,1; 24 V seçeneği açık. 10.11.2026: üretici sitesinde 31ZY-EN tork tablosu çelişkili (12 V ~60 rpm'de sürekli ≈5 kgf·cm); 5840-555-EN (12 V, 108:1, 15 kgf·cm) aday, yeni boyutla hesap yenilenince karar verilecek |
| 3 | 09.2026 | Tek beyin ESP32-S3 + Arduino Nano harici watchdog + donanım E-stop | Kamera kalkınca Pi gereksiz; güvenlik yazılımdan bağımsız | Ekip | **Geçersiz** → #22 (donanım E-stop ve bağımsız watchdog ilkesi sürüyor) |
| 4 | 10.2026 | Temizlik: su + rulo fırça | Nem/çiy tozu cama yapıştırır, kuru temizlik yetersiz | Ekip | Geçerli |
| 5 | 10.2026 | Kamera yok; kir tespiti sensörle | Maliyet, işlem gücü, güneşte görüntü sorunları | Ekip | Geçerli |
| 6 | 10.2026 | Pompa robotta (0,57 kg) | – | Ekip | **Geçersiz** → #7 |
| 7 | 10.2026 | Pompa depo/damacana yanında, basınç şalterli; robotta yalnız NC vana | Emiş yüksekliği sınırı (≈1,8 m) panel yüksekliğinde riskli; robot 0,42 kg hafifler; su kontrolü haberleşmeden bağımsız | Ekip | Geçerli |
| 8 | 10.2026 | Prototip deposu 19 L damacana | Basit prototip; ≈30–60 m² temizlik yeter | YTS | Geçerli |
| 9 | 10.2026 | Robot ↔ depo/istasyon ESP-NOW, 1 Hz yaşam sinyali, 3 s kayıpta pompa kapanır | Wi-Fi altyapısız, düşük gecikme; güvenlik kablolu kalır | Ekip | Geçerli – yalnız robot ↔ depo (#26) |
| 10 | 10.2026 | Konum: yapılandırılmış harita + enkoder + manyetometresiz IMU, kenarda/istasyonda sıfırlama | Panel sırası sabit dikdörtgen; SLAM gereksiz | Ekip | Geçerli – istasyonda sıfırlama kalktı (#26) |
| 11 | 10.2026 | Şarj: Type-C atölye girişi | – | YTS | **Geçersiz** → #12 |
| 12 | 10.2026 | Şarj yalnız kontaklı istasyondan (IR işaret + V kılavuz + yaylı kontak, 14,6 V CC/CV); robotta ayrı soket yok | Açık havada soket su/toz alır; otomatik yerleşmede fişe girmek hassas hizalama ister | Ekip | **Geçersiz** → #26 |
| 13 | 10.2026 | Ekipteki Keyence sensörler kullanılacak: CZ-V21A + CZ-H35S/H32 kir, LR-ZB250AN ön kenar, LV-S41 + LV-N12N yedek kenar | Elde mevcut, endüstriyel; kir tespiti boşluğunu kapatır | Ekip | Geçerli – kütle/güç etkisi cam testinden sonra hesaplara girecek |
| 14 | 10.2026 | Strateji: "kuru tırman, ıslak in" | Islak camda tırmanma çekişi yetersiz (oran 0,63) | Ekip | **Geçersiz** → #23 (kuru tırmanma sürüyor, ıslak temizlik yatay satırlarda) |
| 15 | 18.10.2026 | Mobil uygulama ilk prototipe eklendi (R3'te "kapsam dışı" idi) | Bakım, su ve çalışma takibi; okul tanıtımı | Ekip | Geçerli |
| 16 | 18.10.2026 | Uygulama PWA (web uygulaması, "Ana Ekrana Ekle"); Apple Developer/App Store yok | Ücretsiz, iPhone + Android, kurulum kolay | YTS | Geçerli |
| 17 | 18.10.2026 | Veritabanı Firebase Realtime Database; istasyon ESP32 köprü | ESP32 desteği kolay, canlı veri, ücretsiz plan yeterli | Ekip | **Kısmen geçersiz** → #26: veritabanı sürüyor, köprü kartı yeniden seçilecek |
| 18 | 18.10.2026 | Prototipte bağlantı telefon hotspot'u (2,4 GHz, sabit kanal); modem/4G yok | Okul ağı ESP32 için sorunlu; tanıtım için yeterli | Ekip | Geçerli – sahada 4G modem gerekebilir |
| 19 | 18.10.2026 | Su seviyesi damacana tartısıyla (yük hücresi + HX711); isteğe bağlı akış sensörü | Litre cinsinden doğrudan ölçüm | Ekip | Geçerli |
| 20 | 10.11.2026 | Robot boyutu 500 × 600 mm (önceki 700 × 500 mm), tek rulo fırça | Ekip kararı | Ekip | **Geçersiz** → #21 (tek rulo fırça sürüyor) |
| 21 | 22.12.2026 | Rev5 mekanik: gövde 600 (boy) × 480 (en) × 190 mm, 12,14 kg ara toplam; 2 × HTD 5M palet, 40 diş kasnak, eksen 400 mm, 0,08 m/s; önde yaylı tek rulo fırça, Ø90 × 450 mm; 15° nominal / 20° üst sınır | Şasi Tasarım Raporu Rev5 (22.12.2026, dört ekip üyesi adına). Fırça çapı ve hesap kabulleri: `mekanik/hesaplar/rev5/` | BBA (Rev5) | Geçerli – kütle tartılmadı; hız ve kasnak yarıçapı geri hesap. ≤ 10 kg hedefi sonraki LiFePO4'lü sürüm için. 190 mm artık sınır değil (#27) |
| 22 | 22.12.2026 | Rev5 elektrik: 3 × 24 V, 23,87 rpm sonsuz vidalı motor; prototipte 2 × 12 V 7 Ah seri kuru akü; ESP32-WROOM-32D, 3 × BTS7960B; bağımsız harici watchdog + donanım E-stop | Motor ve akü: Rev5 raporu. Denetleyici ve sürücü: BBA'nın Rev5 brifingi | BBA (Rev5) | Geçerli – elektrik ayrıntısı ve parçalar → #24. Elektrik raporu yürüyüşte 200:1 (yükte 30 rpm), fırçada 100:1 (yükte 60 rpm) motor öneriyor. Bağımsız watchdog şemada yok (açık not 2) |
| 23 | 22.12.2026 | Rev5 hareket: kuru tırmanma, yatay satırlarda ıslak temizlik; yalnız ileri, R = 0,50 m yay dönüş | BBA'nın Rev5 brifingi; benzetim: `firmware/simulasyon/webots_rev5/` | BBA (Rev5) | **Kısmen geçersiz** → #28: "yalnız ileri" kısıtı kalktı. Yay dönüş yalnız kinematik benzetimde tamamlandı; iki fizikli rota denemesi başarısız, sürtünme ölçülmedi |
| 24 | 31.12.2026 | Rev5 elektrik-elektronik ve pano bağlantıları tamamlandı (`elektrik/`): 24 V (2× 12 V 7 Ah seri), F0 30 A + Q1 25/30 A DC kesici, FL-2 50 A/75 mV şönt + INA226 (R100 sökülü, 0,0015 Ω), K1 (24 V 40 A oto röle) + K2 (MY4, 1 sn 100 Ω 5 W ön dolumlu) donanımsal E-Stop/Start mühürleme; 3× BTS7960B (VCC 3,3 V, 1.5KE33A TVS, fırça LPWM=GND), D4184 + 1N5408 valf, XL4015 (1N5819 USB korumalı), BNO055 pusulasız IMU modu; 18 sinyal doğrudan ESP32-WROOM-32D'de (`MCP23017`, `INA219` ve `LR7843` çıkarıldı). Pano: `250×200×110 mm` (tercihen `150 mm`) IP65 ABS + yan duvar PG rakorları; akü kutusu: `190×150×120 mm` | Tüm detay, 88 kablo haritası, 18 GPIO pin tablosu, KiCad şeması ve smoke test kodu `elektrik/` klasöründedir. Yazılım/simülasyon (BBA) ve CAD yerleşim çizimi (YSY) bu ölçü ve bağlantıları baz almalıdır | MET | Geçerli (CAD kutu sığma kontrolü ve pin eşlemesi yapılacak) |
| 25 | 31.12.2026 | **Sensör & Manevra Güncellemesi (Karar aşamasında):** Ön kenarlar için **2× hafif IP67 uzun makaralı mikro limit switch (NO kontak, PC817 izolasyonlu)**, arka kenar için **1× Keyence LR-ZB250AN (NPN, PC817 izolasyonlu)** elektrik şemasına işlendi. LV-N12N/LV-S41 (LV-N11N ana ünite olmadığı için), CZ renk sensörleri ve Balluff sistemden çıkarıldı | Limit switch ıslak cam ve güneş parlamasından etkilenmez; arka LR-ZB250AN ise satır sonundaki olası **geri adım / geri manevra** senaryosunda arka kenar emniyeti sağlar. Simülasyon (BBA) ve ön/arka braket CAD çizimi (YSY) bu düzene göre değerlendirilmelidir | MET | **Karar aşamasında** – Ekip (BBA, YSY, YTS) bu düzeni görerek simülasyon ve çizim yapacaktır |
| 26 | 31.12.2026 | Şarj istasyonu projeden tamamen çıkarıldı (kontak, V kılavuz, IR işaret, istasyon kartı). Akü sökülerek şarj edilir | YTS'nin bildirimi; elektrik raporu da böyle kurulu | YTS | Geçerli – su panosu ve damacana sürüyor. Açılan sorular aşağıda |
| 27 | 31.12.2026 | Robot yüksekliği için sınır yok; 190 mm yalnız CAD'deki mevcut değer | Pano (110–150 mm) ve akü kutusu yer tutuculardan büyük (#24) | YTS | Geçerli |
| 28 | 31.12.2026 | Geri gitme ve yerinde dönüş yasak değil | Manevra seçimi serbest kalsın; #25 ve yeni benzetimler ikisini de kullanıyor | YTS | Geçerli – kenar güvenliği aynen sürer; tutunma ölçülmedi |
| 29 | 31.12.2026 | Motorlar dahili enkoderli alınacak, ayrı palet enkoderi eklenmeyecek | Hız ve konum kontrolü enkodere dayanıyor (#10); enkoderli motor bunu karşılar | MET | Geçerli – enkoder bağlantısı şemada yok (açık not 1). Alınacak motorun enkoderli olduğunu MET sorup doğruladı |
| 30 | 31.12.2026 | Güncel malzeme listesi `bom/GES_Robotu_BOM_v3_Rev5.xlsx`; eski `GES_Robotu_BOM_v2.xlsx` silindi | Liste MET'in alım listesine ve Rev5 çizimine dayanıyor; v2 Rev3 parçalarını anlatıyordu | YTS | Geçerli – listede ÖNERİ yazan parçalar (genişletilmiş akü tepsisi, avara ve kol rulmanları, vana braketi, sensör braketleri) henüz karar değildir |
| 31 | 31.12.2026 | Robotun ağırlık üst sınırı 13 kg'dan 17 kg'a çıkarıldı | Ayrıntılı çizim 13,8 kg çıktı (#30) ve kablo, hortum, yay, kapak daha eklenecek | YTS | Geçerli – motor seçim torku (SF = 2) 15°'de 23,1, 20°'de 28,3 kgf·cm olur; elektrik raporundaki en az 2,12 N·m (≈21,6 kgf·cm) şartı düşük kalır (MET). Hesap: `mekanik/hesaplar/rev5/README.md`. Webots tırmanma denemeleri 13 kg'a kadardır |
| 32 | 31.12.2026 | Eski tasarımlara (Rev3, Rev4) ait hesap, model, şekil ve raporlar `arsiv/` klasörüne taşındı; güncel olan yalnız Rev5 | Eski ve yeni sayılar karışmasın | YTS | Geçerli – hiçbir dosya silinmedi, liste `arsiv/README.md`'de |
| 33 | 31.12.2026 | Arka lazer braketi 40 mm uzatıldı, fırça ile pano arasına 1,5 mm sac sıçrama perdesi eklendi | Lens paletin ucundan ≈20 mm gerideydi, palet görüşe girebilirdi; ıslak fırça panonun önünde | Claude önerdi, YTS'ye bildirildi | Öneri – YTS isterse geri alınır. Lens artık paletin ucundan ≈60 mm geride, sensör gövdeden ≈58 mm taşar. Çizimdeki kütle 13,9 kg. SolidWorks'e işlenmedi |
| 34 | 31.12.2026 | Ön sensör braketinin (R5-11, K01) flanşı alttan üste alındı | Çizimdeki hâliyle bükülemiyordu: ön bar cıvata deliği bükümün içinde kalıyordu | Claude önerdi, YTS'ye bildirildi | Öneri – SolidWorks'e işlenmedi. Tutucunun sağlamlığı hesaplanmadı |
| 35 | 31.12.2026 | Ön kenar sensörünün baskı parçaları (K02, K03) yeniden çizildi: kolda switch'e basan pim, tekerlek için 10 mm düşme payı ve alt durdurma tırnağı var | Eski çizimde kol switch'e hiç değmiyordu, tekerlek yalnız ≈2 mm düşebiliyordu; kenar algılanamazdı | Claude, YTS'ye bildirildi | Öneri – denenmedi. 20 mm panel arasında tekerlek ≈2,1 mm iner, kenarda ≈4 mm'de switch bırakmalı; delikler ±2 mm ayarlı. Gerçek switch'le doğrulanmalı. Düzen hâlâ #25'e bağlı |

## Rev5'e göre güncellenecek yerler

Rev5 güncel tasarımdır. Aşağıdaki yerler henüz eski tasarıma göredir; README'lere uyarı notu eklendi, tasarım dosyalarının kendisi değiştirilmedi.

| Yer | Alan | Şu an | Rev5 |
|---|---|---|---|
| Fırça motoru: `mekanik/cad/rev5/` | YTS | CAD'deki 40/20 kasnak 23,87 rpm motorla ≈48 rpm verir | Elektrik raporundaki 100:1 motorla (yükte 60 rpm) aynı kasnak 120 rpm verir. Yay ve üst kapak çizilmedi, sıçrama perdesi yalnız 3B çizimde (#33). `arsiv/mekanik/cad/sasi_rev4*` eski tasarımdır |
| `arsiv/mekanik/`: `hesaplar_rev3.py`, `hesaplar_rev4.py`, `fig_*.png` | YTS | 20°, 0,15 m/s, 12 V motor, LiFePO4, 8,6–9,3 kg (Rev4) | `mekanik/hesaplar/rev5/`: 15°, 0,08 m/s, 12,14 kg. Hidrolik için taslak `istasyon/hidrolik_pano/`; rüzgâr hesabı Rev5'te yok |
| Pano ve akü kutusu: `mekanik/cad/rev5/` | YTS, MET | Pano yer tutucusu 240×190×90 mm, akü çıplak 151 mm | Pano 250×200×110 mm (tercihen 150), akü kutusu 190×150×120 mm (#24). 110 mm'lik pano aynı yerde robotu 190 mm'nin biraz üstüne çıkarır; yükseklik sınırı olmadığı için sorun değil (#27), CAD ve ağırlık merkezi güncellenmeli |
| Kenar algılama | MET, BBA, YTS | CAD ve `webots_rev5` önde 2 Keyence lazer kullanıyor | Önde 2 limit switch, arkada LR-ZB250AN (#25, karar aşamasında). Braketler çizilmedi |
| Watchdog | MET, BBA | #22: bağımsız harici watchdog | Şemada yok. ESP32'nin kendi watchdog'u var, E-stop rölesi yazılımdan bağımsız. Yeterli olup olmadığına karar verilmeli |
| Yay dönüş kısıtı: `firmware/simulasyon/webots_rev5/`, `mekanik/hesaplar/rev5/` | BBA | Benzetim ve MATLAB hesabı yalnız ileri giden yay dönüşünü inceler | Geri gitme ve yerinde dönüş serbest (#28). Mevcut sonuçlar geçerli, yeni manevrayı kapsamaz |
| Enkoder | MET, BBA | Yazılım iskeleti, benzetimler ve #10 iki palet enkoderi varsayar | Motorun içinde gelecek (#29). Bağlantısı şemada ve 18 sinyalde yok, yalnız GPIO14 boş |
| Telemetri alanları: `docs/telemetri.md` | YTS, MET | `kir_on`, `kir_arka`, `sicaklik_bat`, `firca_akim_a` | Şemada CZ ve DS18B20 yok; INA226 yalnız toplam akımı ölçer. Bu alanlar boş kalır |
| Haberleşme kaybı süresi (#9) | BBA, YTS | Depo: 3 s sonra pompa kapanır | Geçerli; benzetimde robot 0,25 s ACK kaybında duruyor. İki süre birlikte tanımlanmalı |
| Durum adları: `docs/telemetri.md`, `uygulama/public/app.js`, `denemeler/TelemetriDeneme/` | YTS, BBA | BEKLEMEDE, TIRMANIYOR, TEMIZLIYOR, DONUYOR (geri dönüş), HATA, ACIL_STOP | BEKLEME, KURU_TIRMANMA, YATAY_TEMIZLIK, YAY_DONUS, UST_SATIRA_GECIS, ACIL_DURUS. Eşleme gerekli; geri dönüş ve hata durumu Rev5'te yok |
| Batarya bakım eşiği: `docs/telemetri.md` | YTS | LiFePO4, 2000 döngü (belgede ve uygulamada notla işaretli) | Kuru akü için eşik belirlenmeli |
| Rampa deneyi: `testler/README.md` | Ortak | 20° rampa torku | 15° nominal + 20° üst sınır |
| Raporlar: `docs/raporlar/` | MET | R1–R3 eski tasarımı anlatır, `arsiv/raporlar/` içinde (#32) | Teslim edilmiş raporlar kayıt olarak kalabilir; yeni raporlar Rev5'i kullanmalı |

## Açık notlar (31.12.2026)

Netleşmesi gereken konular. Karar değildir.

1. **Enkoder bağlantısı:** Motorlar enkoderli alınacak (#29). İki yürüyüş motorunun A/B sinyali 4 pin ister, yalnız GPIO14 boş. Pinleri, beslemeyi ve sinyal seviyesini (ESP32 en çok 3,3 V) MET ayarlayacak; o zamana kadar boş bırakılır.
2. **Bağımsız watchdog (#22):** Şemada yok. K1/K2 rölesi ile ESP32'nin kendi watchdog'u yeterli sayılacak mı? YTS, BBA'ya soracak.
3. **Uygulamaya veriyi kim yollayacak?** Önceden istasyon ESP32'si köprüydü (#17), istasyon kalktı (#26). Depo kartı bu işi üstlenebilir mi?
4. **Görev bitince robot nereye gidecek?** İstasyona dönüş kalktı; bitiş yeri ve robotun panelden nasıl alınacağı tanımlı değil.

Kapananlar: ayrı palet enkoderi (#29), geri manevra (#28), istasyon şarjı (#26), pano yüksekliği (#27).
