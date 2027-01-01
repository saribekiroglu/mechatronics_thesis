# Proje geçmişi

Projenin başından beri ne yaptık, neyi değiştirdik, neden vazgeçtik: hepsi burada, tarih sırasıyla. Son güncelleme: 31.12.2026.

- Bugünkü tasarımın tek bakışta tablosu: [`AGENTS.md`](../AGENTS.md)
- Kararların numaralı kaydı: [`karar_kaydi.md`](karar_kaydi.md). Buradaki **#7** gibi numaralar oraya aittir.
- Nedeni hiçbir yerde yazmayan değişikliklerde **"neden kayıtlı değil"** yazar. Bilen eklesin, tahmin yazılmasın.

## Bugün neredeyiz?

Tasarım **Rev5**. Paletli robot kuru camda yukarı çıkar, sonra yatay satırları su ve rulo fırçayla temizler. Pompa ve su yerde, robotta yalnız vana var. Elektrik şeması ve raporu hazır, şasinin 3B modeli ve teknik resimleri çizildi. **Robot henüz üretilmedi:** repoda gerçek test kaydı yok, robot yazılımı iskelet hâlinde, değerler hesap ve benzetim sonucu.

## Rakamlar nasıl değişti?

| | R1 / Rev3 (Ekim) | Rev4 (Kasım) | Rev5 (Aralık, güncel) |
|---|---|---|---|
| Boy × en | 700 × 500 mm | 500 × 600 mm | 600 × 480 mm |
| Kütle | ≈8,45 kg (hesap) | 8,6–9,3 kg (hesap) | 12,14 kg ara toplam (hesap) |
| Eğim | 20° | 20° | 15° nominal, 20° üst sınır |
| Hız | 0,15 m/s | 0,15 m/s | 0,08 m/s |
| Fırça | Ø90 × 470 mm | 400 mm (yer tutucu), arkada | Ø90 × 450 mm, önde |
| Kasnak, eksen arası | 30 diş, 520 mm | 30 diş, 425 mm | 40 diş, 400 mm |
| Motor | 12 V, 60 rpm | 12 V (iki aday) | 24 V; yürüyüş 200:1, fırça 100:1 |
| Akü | 12,8 V 12 Ah LiFePO4 | 12,8 V 12 Ah LiFePO4 | 2 × 12 V 7 Ah kuru akü (24 V) |
| Beyin | ESP32-S3 + Arduino Nano | ESP32-S3 | ESP32-WROOM-32D |
| Şasi (alüminyum) | – | 1,83 kg | 2,78 kg |

## Zaman çizelgesi

### Eylül – Ekim 2026: fikir, literatür, ilk tasarım

- **Rev1:** Kuru temizlik yapan, kameralı ve görev bilgisayarlı (Raspberry Pi) robot. Hesapta 8,00 kg.
- **Rev2:** Suya geçildi, pompa robotun üstündeydi. Kütle 8,87 kg'a, ortalama güç 43,7 W'tan 61,8 W'a çıktı.
- **Rev3 (R1 raporu):** Pompa yere, deponun yanına indi. Kamera ve görev bilgisayarı da bu sürüme kadar kalkmıştı. Kütle 8,45 kg, güç 44,8 W.
- Bu dönemde palet, su ve rulo fırça, sonsuz vidalı motor, ESP-NOW haberleşmesi, harita + enkoder + IMU ile konum bulma ve kontaklı şarj istasyonu seçildi (#1–#14).
- **17.10:** Repo kuruldu; R1, R2 ve R3 raporları, malzeme listesi ve literatür eklendi.
- **18.10:** Mobil uygulama ilk prototipe alındı. R2'de kapsam dışıydı; bakım, su ve çalışma takibi ile okul tanıtımı için eklendi (#15–#19).
- **19.10:** Telemetri denemesi (`denemeler/TelemetriDeneme/`) eklendi.

### Kasım 2026: Rev4

- **10.11:** Ölçü 500 × 600 mm oldu (#20). Ölçünün neden değiştiği kayıtlı değil.
- Seçili 12 V motorun üretici tablosunun çelişkili olduğu görüldü: sürekli tork 16 değil ≈5 kgf·cm (#2). Yerine düşünülen 5840-555 tipi motorun Türkiye'de stoğu bulunamadı.
- **11.11:** İlk şasi modeli eklendi (`arsiv/mekanik/cad/sasi_rev4.py`).

### 21–25 Aralık 2026: Rev5

- **22.12:** Rev5 şasi raporu yazıldı: 600 × 480 × 190 mm, 24 V motorlar, kuru akü, fırça önde (#21, #22).
- Hareket "yatay satırlar + yay dönüş" oldu, geri gitmek yasaktı (#23).
- **24.12:** Rev5 hesapları, yazılım iskeleti ve ilk Webots benzetimi eklendi. Rev5 önce öneriydi, aynı gün güncel tasarım olarak işlendi.
- **25.12:** Şasi modeli ve teknik resimler ile datasheet'ler repoya girdi. Hidrolik pano (Taslak A), ESP32'nin kendi açtığı basit panel (`denemeler/EspPanel/`) ve R4 tasarım raporu taslağı hazırlandı.

### 28 Aralık 2026: repo toparlandı

- Rev5 çalışması ana dala birleşti ([PR 2](https://github.com/saribekiroglu/mechatronics_thesis/pull/2)).
- R4 taslağı, hidrolik pano ve EspPanel eklendi, belgeler Rev5'e eşitlendi ([PR 3](https://github.com/saribekiroglu/mechatronics_thesis/pull/3), 31.12'de birleşti). R4 teslim edilmedi, taslaktır.

### 31 Aralık 2026: elektrik tasarımı ve sadeleştirme

- Elektrik paketi eklendi: KiCad şeması, nihai rapor, test kodu, benzetim (#24). Elektrikte MET'in tasarımı esas alındı, belgeler ve yazılım iskeleti ona uyduruldu.
- Üç yeni Webots sahnesi ve matematiksel analiz eklendi.
- Şarj istasyonu tamamen kaldırıldı (#26).
- Yükseklik sınırı kaldırıldı (#27).
- Geri gitme ve yerinde dönüş serbest bırakıldı (#28). #26–#28 [PR 4](https://github.com/saribekiroglu/mechatronics_thesis/pull/4) ile işlendi.
- Motorların dahili enkoderli alınacağı netleşti, ayrı palet enkoderine gerek kalmadı (#29).
- İş paylaşımı değişti: mekanik YSY'den YTS'ye geçti. Nedeni ve YSY'nin yeni alanı kayıtlı değil.
- Malzeme listesinde MET'in raporundaki satın alma listesinin esas alınmasına, eski Excel listesinin yeni liste bitince silinmesine karar verildi.
- Yeni malzeme listesi (`bom/GES_Robotu_BOM_v3_Rev5.xlsx`) ve cıvatasına kadar 3B çizim hazırlandı, eski Excel silindi (#30). Çizimde akü kutusunun Rev5 tepsisine sığmadığı, kütlenin 13,8 kg'a çıktığı ve arka lazerin palete çok yakın olduğu görüldü (çizimdeki lens merkezi paletin ucundan ≈20 mm geride).
- Bunun üzerine arka lazer braketi 40 mm uzatıldı ve fırça ile pano arasına sıçrama perdesi çizildi (#33, öneri). Kütle 13,9 kg oldu.
- İmalata hazırlanırken ön sensör braketinin çizildiği gibi bükülemediği görüldü, flanşı üste alındı (#34). Nozul çubuğundaki Ø10 boruya 1/8 inç diş açılamadığı da görüldü; boru ve nozul bağlantısı yeniden seçilecek.
- Ön kenar sensörü ilk çizimde çalışmıyordu: kol switch'e değmiyordu. Kol ve tutucu yeniden çizildi (#35), gerçek switch'le denenecek.
- Üretime geçiş hazırlandı: ustaya verilecek alüminyum çizimleri (`mekanik/aluminyum-parcalar/`), 3D baskı dosyaları (`mekanik/3d-baski/`) ve yapım planı (`docs/raporlar/Yapim_Plani.docx`). Hiçbir parça henüz üretilmedi.
- Ağırlık üst sınırı 13 kg'dan 17 kg'a çıkarıldı (#31). 17 kg'da motorun seçim torku 15°'de ≈23,1, 20°'de ≈28,3 kgf·cm oluyor.
- Rev3 ve Rev4'e ait hesap, model ve raporlar `arsiv/` klasörüne taşındı (#32). 3B çizim elektrik şemasıyla karşılaştırıldı: 83 parça ve 18 sinyal uyuşuyor, enkoder bağlantısı iki tarafta da eksik.
- Nozullar için kelepçeli ilaçlama gövdesi seçildi (01.01.2027, #36). Nozul borusu 20 mm PVC oldu, fırçanın önüne ve yukarı taşındı.
- Akü tepsisinin 196 mm olması kararlaştırıldı, akü kutusu yan çevrildi (01.01.2027, #37).

## Vazgeçtiklerimiz

### Gövde ve hareket

| Vazgeçilen | Yerine gelen | Neden |
|---|---|---|
| Tekerlek, vantuz, raylı köprü (yalnız değerlendirildi) | Palet (#1) | Tekerlekte ıslak camda kayma bildirilmiş; vantuzda su vakumu bozabilir; köprü her panel dizisine ayrı yapılmak zorunda |
| Raylı transfer tablası (sıra değiştirmek için) | Robotun kendi dönüşü | Ray ve tabla istemiyor, daha ucuz (R4: tabla için ≈3.450 TL ayrılmıştı). R4 taslağındaki puanlama yakın: 3,45'e 3,30 |
| 700 × 500 mm, sonra 500 × 600 mm gövde | 600 × 480 mm (#21) | Neden kayıtlı değil; Rev5 raporu yalnız "güncel robot ölçüsü" der |
| 190 mm yükseklik sınırı | Sınır yok (#27) | Elektrik panosu ve akü kutusu CAD'deki yerlerinden büyük çıktı |
| ≤ 10 kg hedefi (prototip için) | 12,14 kg, hesap sınırı 13 kg, sonra 17 kg (#31) | Ucuz olduğu için seçilen kuru akü ağır. 10 kg hedefi LiFePO4'lü sonraki sürüme kaldı |
| 13 kg ağırlık sınırı | 17 kg (#31) | Ayrıntılı çizimde robot 13,8 kg çıktı |
| 0,15 m/s hız | 0,08 m/s | Neden kayıtlı değil |
| 20° çalışma eğimi | 15° nominal, 20° üst sınır | Neden kayıtlı değil |
| "Kuru tırman, ıslak in" (#14) | Kuru tırman, yatay satırlarda ıslak temizle (#23) | Kuru tırmanma kaldı, çünkü ıslak camda çekiş yetmiyor. Satırların neden yatay olduğu kayıtlı değil |
| "Yalnız ileri git" kuralı (#23) | Geri ve yerinde dönüş serbest (#28) | Manevra seçimi açık kalsın; yeni benzetimler ikisini de kullanıyor |

### Temizlik ve su

| Vazgeçilen | Yerine gelen | Neden |
|---|---|---|
| Kuru temizlik (Rev1) | Su + rulo fırça (#4) | Nem ve çiy tozu cama yapıştırıyor, kuru fırça yetmiyor |
| Pompanın robotta olması (Rev2, #6) | Pompa yerde, robotta yalnız vana (#7) | Emiş yüksekliği ≈1,8 m ile sınırlı; robot 0,42 kg hafifledi |
| Fırçayı kaldıran servolar (eski malzeme listesi) | Yaylı iki kol | Neden kayıtlı değil |
| Arkadaki fırça (Rev4) | Öndeki fırça | Tek ön fırça kararı; panoya temiz alan kalıyor |
| 12 V vana | 24 V vana | Robot 24 V'a geçti |
| 1–2 L/dk nozul seti | 4 küçük yassı fan nozul, hedef 0,50 L/dk | Eski set hedef debinin üstünde kalıyordu. Yeni nozullar denenmedi |
| Ø10 alüminyum nozul borusu, 1/8 inç dişli nozul | Ø20 PVC boru, kelepçeli nozul gövdesi (#36) | Ø10 borunun eti diş açmaya yetmiyor |
| YF-S201 akış sensörü | YF-S401 (taslak) | YF-S201 ancak 1 L/dk'dan sonra ölçüyor, bizim debiyi göremez |

### Elektrik ve kontrol

| Vazgeçilen | Yerine gelen | Neden |
|---|---|---|
| Raspberry Pi | Tek ESP32 (#3) | Kamera kalkınca gerek kalmadı |
| ESP32-S3 | ESP32-WROOM-32D (#22) | Neden kayıtlı değil |
| Arduino Nano ile bağımsız watchdog | Şemada yok, yalnız ESP32'nin kendi watchdog'u | **Vazgeçildiği kesin değil.** YTS, BBA'ya soracak |
| 12 V 60 rpm motor (#2) | 24 V motorlar (#22) | Üretici tablosu çelişkiliydi, tork yetersiz göründü. 24 V'a geçişin nedeni ayrıca yazılmamış |
| LiFePO4 akü | 2 × 12 V 7 Ah kuru akü | Prototipte ucuz olduğu için (R4) |
| MCP23017 giriş/çıkış kartı | Doğrudan ESP32 pinleri (#24) | 18 sinyalin hepsi karta sığdı, kablo ve yazılım sadeleşti |
| LR7843 vana sürücüsü | D4184 (#24) | LR7843 en fazla 30 V'a dayanıyor, dolu aküde pay çok az kalıyordu |
| BTS7960 kartlarına 5 V lojik | 3,3 V (#24) | 5 V'ta kart, ESP32'nin 3,3 V sinyalini güvenilir okuyamıyor |
| Ayrı palet enkoderi (yalnız konuşuldu) | Motorun kendi enkoderi (#29) | Motorlar enkoderli alınacak, aynı işi görüyor |
| INA219 | INA226 + 50 A şönt (#24) | Neden kayıtlı değil |
| Eski malzeme listesi (`GES_Robotu_BOM_v2.xlsx`, Rev3) | `GES_Robotu_BOM_v3_Rev5.xlsx` (#30) | Eski tasarımın parçalarını anlatıyordu |

### Sensörler

| Vazgeçilen | Yerine gelen | Neden |
|---|---|---|
| Kamera (Rev1) | Sensörle kir tespiti (#5) | Maliyet, işlem gücü, güneşte görüntü sorunu |
| Kir tespiti için Keyence CZ renk sensörleri (#13) | Yerine bir şey konmadı | #25 ile şemadan çıktı, neden kayıtlı değil. #25 karar aşamasında |
| 4 köşede VL53L0X mesafe sensörü | Önde 2 Keyence lazer (Rev5) | Neden kayıtlı değil. R1, bu sensörün hatasının %19'a ulaşabildiğini yazıyor |
| Önde 2 Keyence lazer | Önde 2 limit switch, arkada 1 LR-ZB250AN (#25) | Limit switch ıslak cam ve güneş parlamasından etkilenmiyor. Karar aşamasında |
| Yedek kenar sensörü LV-S41 + LV-N12N | Çıkarıldı (#25) | Çalışması için gereken LV-N11N ana ünite elde yok |
| Balluff sensör | Çıkarıldı (#25) | Neden kayıtlı değil |

### Şarj ve uygulama

| Vazgeçilen | Yerine gelen | Neden |
|---|---|---|
| Type-C şarj girişi (#11) | Kontaklı istasyon (#12) | Açık havada soket su ve toz alır, robot fişe kendi girerken hassas hizalama ister |
| Kontaklı şarj istasyonu ve istasyona dönüş (#12) | Akü sökülüp cihazla şarj edilir (#26) | YTS'nin bildirimi; elektrik raporu da böyle kurulu. Ayrıntılı neden kayıtlı değil. Daha önce 24 V kuru aküyle uyumsuz kalmıştı |
| Uygulamadaki İstasyon ekranı | Kaldırıldı (#26) | İstasyon kalktı |
| App Store uygulaması (düşünüldü) | Web uygulaması (#16) | Ücretsiz, iPhone ve Android'de çalışıyor |
| 4G modem (prototipte) | Telefon hotspot'u (#18) | Tanıtım için yeterli; sahada modem yine gerekebilir |

## Benzetimler ne gösterdi?

Hiçbiri ölçüm değildir; sürtünme değerleri kabuldür.

| Benzetim | Sonuç |
|---|---|
| `webots_rev5`, kaymasız model | 3 satırı bitirdi. Satır arası 1 m, fırça 0,45 m; arada kalan bant için ikinci tur gerekir |
| `webots_rev5`, sürtünmeli 2 rota | İkisi de dönüşte durdu, konum hatası ≈1,36 m |
| Yeni sahne, 15° (robotun tutunduğu kabul edildi) | Görev bitti, kapsama %88,79 |
| Yeni sahne, 10° | Görev bitti, kapsama %80,34 |
| Yalnız kuru tırmanma, 10° | Üst kenara ulaştı |

## Hâlâ açık olanlar

- **Enkoder bağlantısı:** Motorlar enkoderli gelecek, ama kabloları şemada yok. 4 pin gerekiyor, 1 pin boş. MET ayarlayacak.
- **Bağımsız watchdog:** Yeterli olup olmadığı BBA'ya sorulacak.
- **Uygulamaya veriyi hangi kart yollayacak?** İstasyon kartı kalktı.
- **Görev bitince robot nereye gidecek, panelden nasıl alınacak?**
- **#25 sensör düzeni** karar aşamasında. Kir tespitinin yerine ne geleceği de belli değil.
- **Sürtünme:** Islak ve kuru camda ölçülmedi. 15° için 0,43 gerekiyor, ıslak cam kabulü 0,40.
- **Çizilmeyenler:** Fırça yayı, üst kapak, alt yan kapaklar. Limit switch ve arka lazer braketleri ile sıçrama perdesi 3B çizimde öneri olarak var, SolidWorks'te yok.
- **Motor torku:** 17 kg için enkoderli motorun nominal torku 15°'de en az ≈23, 20°'de ≈28 kgf·cm olmalı. Satıcıdan doğrulanmadı.

## Bu dosya nasıl güncellenir?

Bir şey değişince veya bir şeyden vazgeçilince: zaman çizelgesine bir satır, vazgeçilen varsa ilgili tabloya bir satır ekle, "Bugün neredeyiz" ve "Hâlâ açık olanlar" bölümlerini düzelt. Eski satırları silme. Tasarım kararı ayrıca `karar_kaydi.md`'ye numarayla yazılır.
