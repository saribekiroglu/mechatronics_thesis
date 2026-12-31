# ESP32 gömülü mimarisi ve durum makinesi

> **Durum: güncel tasarım (Rev5, 22.12.2026).** Yazılım iskelet düzeyindedir, donanımda denenmedi. Kararlar ve repoda eski kalan yerler: [`docs/karar_kaydi.md`](../../docs/karar_kaydi.md). "Script 1": [`s01_kuvvet_tork_tutunma.m`](../../mekanik/hesaplar/rev5/s01_kuvvet_tork_tutunma.m).

Bu belge Rev5 mekanik raporu ve korunmuş elektronik brifingini esas alır. Mimari ve kod iskeleti tasarımdır; donanımda doğrulanmış firmware veya ≤100 ms ölçüm raporu değildir.

Rev5 analiz girdileri: 450 mm fırça, v=0,08 m/s ve r=32 mm geri hesap; B=439 mm plaka zincirinden türetilmiştir. CAD/ölçüm teyidi gerekir. Fırça 120 dev/dk hedefine, rapordaki 23,87 dev/dk motorla yaklaşık 5,03 hız artırma aktarımı gerekir; henüz seçilmemiştir.

> **Elektrik güncellemesi (31.12.2026, karar #24–#25):** Donanım listesi ve pinler `elektrik/` klasöründeki nihai rapora uyarlandı. Motorlar enkoderli alınacak (karar #29) ama enkoder bağlantısı ve bağımsız harici watchdog şemada yoktur; aşağıda bunlara dayanan yerler açık konudur.

## Donanım

- ESP32-WROOM-32D, 38 pin; çift çekirdek, LEDC PWM, iki yürüyüş enkoderi için PCNT.
- 3× BTS7960B/IBT-2, ekip tanımıyla 40 A sınıfı; iki yürüyüş ve bir tek ön fırça motoru. 3×24 V sonsuz vidalı redüktörlü DC motor; yürüyüşte iki motor enkoderi (karar #29), bağlantısı elektrik şemasında yok.
- Prototip: 2×12 V 7 Ah seri kuru akü; 24 V, 7 Ah, 168 Wh. Nihai LiFePO4 sürümünde 10 kg hedefi korunur; prototip LiFePO4 değildir.
- BNO055, pusulasız altı eksenli IMUPLUS; INA226 + FL-2 50 A/75 mV şönt. MCP23017 çıkarıldı, 18 sinyal doğrudan ESP32'de.
- Önde iki limit switch (NO), arkada Keyence LR-ZB250AN; PC817 dört kanallı optokuplör üzerinden 3,3 V lojik, 0 = güvenli, 1 = DUR (#25, karar aşamasında).
- Pompa harici 19 L deponun yanında; ESP-NOW ile haberleşme. Robotta yalnız 24 V NC selenoid vana; D4184 MOSFET kartı ve 1N5408 flyback diyot.
- Donanımsal E-Stop: K1 + K2 rölesi, Start ile mühürleme; motor barasını en geç 100 ms içinde kesme hedefi. Yazılım durması veya I2C kilitlenmesi bu zinciri devre dışı bırakmamalı.

## Veri ve görev ayrımı

```mermaid
flowchart LR
  ENC[İki motor enkoderi, pinleri açık] --> PCNT[PCNT donanımsal sayım]
  IMU[BNO055 IMUPLUS] --> I2C[Tek sahipli I2C toplama]
  SH[FL-2 50A/75mV] --> INA[INA226]
  INA --> I2C
  EDGE[Önde 2 limit switch, arkada LR-ZB250AN] --> OPTO[PC817 izolasyon]
  OPTO --> GPIO[Doğrudan kritik GPIO]
  PCNT --> CTL[Kontrol ve durum makinesi]
  I2C --> SNAP[Zaman damgalı tutarlı veri]
  SNAP --> CTL
  GPIO --> CTL
  CTL --> LEDC[LEDC 5 PWM çıkışı]
  LEDC --> BTS[3 BTS7960B]
  BTS --> MOT[2 yürüyüş ve 1 fırça]
  CTL --> VDRV[D4184 ve 1N5408]
  VDRV --> VALVE[24 V NC vana]
  CTL <--> Q[Bloklamayan haberleşme kuyruğu]
  Q <--> NOW[ESP-NOW depo pompa ACK]
  ESTOP[E-Stop, K1 ve K2 rölesi] --> CUT[Motor barasını fiziksel kesme]
```

Hedef görev yapısı: kontrol çekirdek 1'de 100 Hz; sensör toplama ve ESP-NOW/telemetri çekirdek 0'da. I2C işlemlerinin tek sahibi vardır; diğer görevler zaman damgalı bir veri anlık görüntüsünü okur. ESP-NOW callback içinde I2C, bekleme veya motor hesabı yapılmaz; mesaj kuyruğa yazılır. Kısa Arduino iskeleti aynı mantığın 10 ms çevrimli, tek döngülü gösterimidir; tam FreeRTOS uygulaması değildir.

LEDC, iki yürüyüş ve bir fırça IBT-2 kartının RPWM/LPWM girişlerini sürer; taşıyıcı 10 kHz, çözünürlük 10 bit; fırçanın LPWM girişi GND'ye bağlıdır. İleri çalışma yönü kablo bağlantısıyla kalibre edilir. Eksi palet komutu LPWM ile geri sürer; yön değişirken iki kanal 500 ms sıfırda kalır. Motor hızı PCNT geri beslemesiyle PWM'ye çevrilir; 0,08 m/s için rastgele PWM yüzdesi atanmaz. Fırçanın 120 dev/dk komutu enkodersiz motor üzerinde kalibrasyon gerektirir; gerçek kapalı çevrim devir regülasyonu iddiası kurulmaz.

I2C örnek adresleri: BNO055 0x28, INA226 0x40; fiziksel adres pinleri ve modül pull-up'ları kontrol edilir. I2C lojik seviyesi 3,3 V'tur; sensörlerin 24 V beslemesi I2C hattına bağlanmaz.

INA226 için Rşönt=75 mV/50 A=0,0015 ohm. 50 A'da şönt kaybı I²R=3,75 W'tır; Kelvin bağlantısı ve doğru kalibrasyon kullanılır. Güç P=V_bus×I, görev enerjisi ΔE=P×Δt/3600 ile birikir. Tek başına gerilim veya INA226 değeri kuru akünün gerçek SOC yüzdesi değildir.

## Durum akışı

```mermaid
flowchart TD
  B[BEKLEME: motor, fırça, vana kapalı] -->|Başlat, öz test, geçerli harita ve kuru rota| K[KURU_TIRMANMA]
  K -->|Enkoder hedefi ve ileri yayla yatay hizalama tamam| Y[YATAY_TEMIZLIK]
  Y -->|Haritadan kalan mesafe 25-30 cm bandında| D[YAY_DONUS: su/fırça kapalı, manevra serbest]
  D -->|İlk dönüş tamam, süpürülen alan uygun| U[UST_SATIRA_GECIS]
  U -->|Geçiş ve ikinci dönüş tamam, yeni satır hizalı| Y
  Y -->|Görev tamam| B
  F[Her aktif durumda: E-Stop, kenar kaybı, sensör arızası, kritik zaman aşımı] --> A[ACIL_DURUS]
  A -->|Arıza kalktı ve kullanıcı resetledi| B
```

ACIL_DURUS normal bir satır geçişi değildir. Arıza ile her aktif durumdan girilir; kilitli kalır. Reset yalnız BEKLEME'ye döndürür, robot kendiliğinden yeniden hareket etmez. Normal görev tamamlandığında BEKLEME'ye dönülür. Frenle durma, enerji kesme ve eğimde konumu tutma ayrı işlevlerdir; kendinden kilitli motor tanımı bunların ölçümlerinin yerine geçmez.

| Durum | Yürüyüş | Fırça / vana | Geçişin kanıtı |
| --- | --- | --- | --- |
| BEKLEME | Sıfır | Kapalı | Kullanıcı başlatma ve öz test |
| KURU_TIRMANMA | İleri; gerekirse ileri yayla hizalama | Kapalı | Enkoder mesafesi + göreli yaw + panel varlığı |
| YATAY_TEMIZLIK | İleri; yaw/rota düzeltmesi | Pompa ACK varsa açık | Enkoder/harita ile satır sonu yaklaşımı |
| YAY_DONUS | Yay, geri veya yerinde dönüş; varsayılan R=0,50 m ileri yay | Kapalı | Enkoder ve yaw ile ilk dönüş tamamı |
| UST_SATIRA_GECIS | Düz bölüm / ikinci dönüş; geri serbest | Kapalı | Harita ofseti ve sonraki satır yaw hizalaması |
| ACIL_DURUS | PWM=0, EN kapalı; E-Stop'ta K1 barayı ayrıca keser | Kapalı | Manuel reset ve giderilmiş arıza |

## Dönüş geometrisinin sınırı

Merkez hız 0,08 m/s ve R=0,50 m için yaw hızı 0,16 rad/s; B=0,439 m (türetilmiş) ile iç palet 0,04488 m/s ve dış palet 0,11512 m/s olur. Bu yayda ikisi de ileridir. Geri ve yerinde dönüşte palet hızı eksi olabilir; yön değişirken 500 ms beklenir. Dış paletin 0,11512 m/s değerini sağlayabilmesi motor sürüşüyle doğrulanmalıdır.

Ancak 25–30 cm yaklaşım tetik mesafesi, R=0,50 m dönüş için tek başına yeterli alan kanıtı değildir. Robot dış zarfı yaklaşık 0,60×0,48 m; dönüşte tüm gövde/nozul/fırça zarfının panel üzerinde kalması gerekir. Doğrudan 180° yarım dairenin iki paralel hat arasındaki ofseti 2R=1,00 m'dir. Aynı yöne iki 90° yay ve aradaki düz bölüm de en az 1,00 m ofset ister. Bu geometriyi 0,45 m komşu şerit aralığına otomatik eşitlemek yanlıştır. Yay dönüşte uygun koridor/satır sıralaması planlanmalı veya geri/yerinde dönüş kullanılmalı; doğrulanmış geçiş alanı yoksa iskelet hareketi durdurur. Öndeki iki limit switch ve arkadaki tek sensör, bütün yan/arka süpürülen zarfın güvenli olduğunu ölçmez.

Geri gitme ve yerinde dönüş serbesttir (karar #28), ama tutunması henüz ölçülmedi. Script 1 yalnız bir boyutlu eğim boyunca kuvvet dengesi verir; yerinde dönüşün tüm sürtünme sınırını tek başına hesaplamaz. Bunun kanıtı için L, B, temas basıncı ve dönme direnç momentini kullanan iki boyutlu model/test gerekir.

## Hata ve emniyet davranışı

- Kenar sensörlerinde beklenmeyen panel yokluğu: hemen yazılım durdurma; E-Stop rölesi motor barasını ayrıca keser. Kritik sinyaller I2C üzerinden taşınmaz.
- I2C zaman aşımı, geçersiz yaw, ölçüm eskimesi veya güç arızası: ACIL_DURUS; eski veriyle sürüş sürdürülmez.
- Temizlikte pompa ACK/bağlantısı yoksa vana ve fırça kapatılır; iskelet kontrollü devamı varsaymadan arıza durumuna geçer. Depo tarafında da iletişim zaman aşımı pompayı kapatmalıdır.
- Bağımsız harici watchdog şemada yok (açık konu); eklenirse nabız yalnız sağlıklı tam kontrol çevrimi sonunda üretilir. Sistem kilitlenirken koşmaya devam eden bağımsız bir timer nabzı kullanılmaz.
- Motor barası kesilmesi fiziksel durma veya yerinde tutma anlamına gelmez. ≤100 ms zincir hedefi, td=150 ms toplam durma hesabı ve mekanik durma yolu ayrı ölçülür.
- Kodda `readInputs()` ve hız-PWM adaptörleri varsayılan olarak başarısız döner; saha adaptörleri tamamlanmadan çıkışlar kapalı kalır. Pinler `elektrik/` raporundaki tablodandır, kart üzerinde denenmedi. Arduino hedefinde derleme/robot testi yapılmış değildir.

## Birincil teknik kaynaklar

- [ESP32-WROOM-32D donanım veri sayfası](https://documentation.espressif.com/esp32-wroom-32d_esp32-wroom-32u_datasheet_en.pdf)
- [ESP32 PCNT ve quadrature örneği](https://docs.espressif.com/projects/esp-idf/en/v5.1/esp32/api-reference/peripherals/pcnt.html)
- [Arduino-ESP32 LEDC API](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/ledc.html) — iskelet API hedefi Arduino-ESP32 3.x; ana sürüm değişimlerinde API/duty sınırları tekrar kontrol edilir.
- [BNO055 IMU/relative orientation modu](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bno055-ds000.pdf)
- [INA226 ölçüm aralığı ve kalibrasyon](https://www.ti.com/lit/ds/symlink/ina226.pdf)
