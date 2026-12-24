# ESP32 gömülü mimarisi ve geri manevrasız durum makinesi

> **Durum: Rev5 önerisi (BBA), ekip teyidi bekliyor.** Metindeki "kilitli" ve "ekip tanımı" ifadeleri BBA'nın Rev5 çalışma notlarından gelir, ekip kararı değildir. Ekibin geçerli kararlarıyla farklar: [`docs/karar_kaydi.md`](../../docs/karar_kaydi.md). "Script 1": [`s01_kuvvet_tork_tutunma.m`](../../mekanik/hesaplar/rev5/s01_kuvvet_tork_tutunma.m).

Bu belge Rev5 mekanik raporu ve korunmuş elektronik brifingini esas alır. Mimari ve kod iskeleti tasarımdır; donanımda doğrulanmış firmware veya ≤100 ms ölçüm raporu değildir.

Rev5 analiz girdileri: 450 mm fırça, v=0,08 m/s ve r=32 mm geri hesap; B=439 mm plaka zincirinden türetilmiştir. CAD/ölçüm teyidi gerekir. Fırça 120 dev/dk hedefine, rapordaki 23,87 dev/dk motorla yaklaşık 5,03 hız artırma aktarımı gerekir; henüz seçilmemiştir.

## Kilitli donanım

- ESP32-WROOM-32D, 38 pin; çift çekirdek, LEDC PWM, iki yürüyüş enkoderi için PCNT.
- 3× BTS7960B/IBT-2, ekip tanımıyla 40 A sınıfı; iki yürüyüş ve bir tek ön fırça motoru. 3×24 V sonsuz vidalı redüktörlü DC motor; yalnız yürüyüşte iki enkoder.
- Prototip: 2×12 V 7 Ah seri kuru akü; 24 V, 7 Ah, 168 Wh. Nihai LiFePO4 sürümünde 10 kg hedefi korunur; prototip LiFePO4 değildir.
- BNO055, pusulasız altı eksenli IMUPLUS; INA226 + FL-2 50 A/75 mV şönt; MCP23017.
- Ön iki köşedeki aşağı bakan Keyence lazerler: LR-ZB250AN, LV-N12N ve kafalar; PC817 dört kanallı optokuplörler üzerinden 3,3 V lojik.
- Pompa harici 19 L depo/istasyonda; ESP-NOW ile haberleşme. Robotta yalnız 24 V NC selenoid vana; LR7843 opto-MOSFET ve 1N5408 flyback diyot.
- Donanımsal E-Stop + watchdog zinciri; motor barasını en geç 100 ms içinde kesme hedefi. Yazılım durması veya I2C kilitlenmesi bu zinciri devre dışı bırakmamalı.

## Veri ve görev ayrımı

```mermaid
flowchart LR
  ENC[İki enkoder] --> PCNT[PCNT donanımsal sayım]
  IMU[BNO055 IMUPLUS] --> I2C[Tek sahipli I2C toplama]
  SH[FL-2 50A/75mV] --> INA[INA226]
  INA --> I2C
  MCP[MCP23017 yardımcı giriş/çıkış] --> I2C
  LASER[Ön iki Keyence lazer] --> OPTO[PC817 izolasyon]
  OPTO --> GPIO[Doğrudan kritik GPIO]
  PCNT --> CTL[Kontrol ve durum makinesi]
  I2C --> SNAP[Zaman damgalı tutarlı veri]
  SNAP --> CTL
  GPIO --> CTL
  CTL --> LEDC[LEDC 6 PWM çıkışı]
  LEDC --> BTS[3 BTS7960B]
  BTS --> MOT[2 yürüyüş ve 1 fırça]
  CTL --> VDRV[LR7843 ve 1N5408]
  VDRV --> VALVE[24 V NC vana]
  CTL <--> Q[Bloklamayan haberleşme kuyruğu]
  Q <--> NOW[ESP-NOW depo pompa ACK]
  ESTOP[E-Stop ve bağımsız watchdog] --> CUT[Motor barasını fiziksel kesme]
```

Hedef görev yapısı: kontrol çekirdek 1'de 100 Hz; sensör toplama ve ESP-NOW/telemetri çekirdek 0'da. I2C işlemlerinin tek sahibi vardır; diğer görevler zaman damgalı bir veri anlık görüntüsünü okur. ESP-NOW callback içinde I2C, bekleme veya motor hesabı yapılmaz; mesaj kuyruğa yazılır. Kısa Arduino iskeleti aynı mantığın 10 ms çevrimli, tek döngülü gösterimidir; tam FreeRTOS uygulaması değildir.

LEDC, iki yürüyüş ve bir fırça IBT-2 kartının RPWM/LPWM girişlerini sürer; örnek taşıyıcı 20 kHz, çözünürlük 10 bit. İleri çalışma yönü kablo bağlantısıyla kalibre edilir. Ters PWM kullanılmaz; sağ/sol palet komutları negatif olamaz. Motor hızı PCNT geri beslemesiyle PWM'ye çevrilir; 0,08 m/s için rastgele PWM yüzdesi atanmaz. Fırçanın 120 dev/dk komutu enkodersiz motor üzerinde kalibrasyon gerektirir; gerçek kapalı çevrim devir regülasyonu iddiası kurulmaz.

I2C örnek adresleri: BNO055 0x28/0x29, INA226 0x40, MCP23017 0x20; fiziksel adres pinleri ve modül pull-up'ları kontrol edilir. I2C lojik seviyesi 3,3 V'tur; sensörlerin 24 V beslemesi I2C hattına bağlanmaz. LV-N12N bir genişleme amplifikatörüdür; mevcut LV ana ünite/besleme zinciri donanım ekibiyle doğrulanmalıdır. Yazılımda pin adı değiştirmek eksik ana amplifikatörün yerini tutmaz.

INA226 için Rşönt=75 mV/50 A=0,0015 ohm. 50 A'da şönt kaybı I²R=3,75 W'tır; Kelvin bağlantısı ve doğru kalibrasyon kullanılır. Güç P=V_bus×I, görev enerjisi ΔE=P×Δt/3600 ile birikir. Tek başına gerilim veya INA226 değeri kuru akünün gerçek SOC yüzdesi değildir.

## Durum akışı

```mermaid
flowchart TD
  B[BEKLEME: motor, fırça, vana kapalı] -->|Başlat, öz test, geçerli harita ve kuru rota| K[KURU_TIRMANMA]
  K -->|Enkoder hedefi ve ileri yayla yatay hizalama tamam| Y[YATAY_TEMIZLIK]
  Y -->|Haritadan kalan mesafe 25-30 cm bandında| D[YAY_DONUS: su/fırça kapalı]
  D -->|R=0,50 m ilk yay tamam, süpürülen alan uygun| U[UST_SATIRA_GECIS]
  U -->|İleri geçiş ve ikinci yay tamam, yeni satır hizalı| Y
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
| YAY_DONUS | Yalnız ileri yay, R≥0,50 m | Kapalı | Enkoder ve yaw ile ilk yay tamamı |
| UST_SATIRA_GECIS | İleri düz bölüm / ikinci yay | Kapalı | Harita ofseti ve sonraki satır yaw hizalaması |
| ACIL_DURUS | PWM=0, EN kapalı, bağımsız bara kesme | Kapalı | Manuel reset ve giderilmiş arıza |

## Dönüş geometrisinin sınırı

Merkez hız 0,08 m/s ve R=0,50 m için yaw hızı 0,16 rad/s; B=0,439 m (türetilmiş) ile iç palet 0,04488 m/s ve dış palet 0,11512 m/s olur. İkisi de ileridir; pivot veya geri yoktur. Dış paletin 0,11512 m/s değerini sağlayabilmesi motor sürüşüyle doğrulanmalıdır.

Ancak 25–30 cm yaklaşım tetik mesafesi, R=0,50 m dönüş için tek başına yeterli alan kanıtı değildir. Robot dış zarfı yaklaşık 0,60×0,48 m; dönüşte tüm gövde/nozul/fırça zarfının panel üzerinde kalması gerekir. Doğrudan 180° yarım dairenin iki paralel hat arasındaki ofseti 2R=1,00 m'dir. Aynı yöne iki 90° yay ve aradaki düz bölüm de en az 1,00 m ofset ister. Bu geometriyi 0,45 m komşu şerit aralığına otomatik eşitlemek yanlıştır. R, geri yasağı ve tetik bandı değiştirilmeden uygun koridor/satır sıralaması planlanmalı; doğrulanmış geçiş alanı yoksa iskelet hareketi durdurur. Yalnız öndeki iki varlık lazeri, bütün yan/arka süpürülen zarfın güvenli olduğunu ölçmez.

Yerinde dönüş yasağı korunur. Script 1 yalnız bir boyutlu eğim boyunca kuvvet dengesi verir; yerinde dönüşün tüm sürtünme sınırını tek başına hesaplamaz. Bunun kanıtı için L, B, temas basıncı ve dönme direnç momentini kullanan iki boyutlu model/test gerekir.

## Hata ve emniyet davranışı

- Lazerlerde beklenmeyen panel yokluğu: hemen yazılım durdurma; bağımsız zincir motor barasını keser. Kritik sinyaller yalnız MCP23017/I2C üzerinden taşınmaz.
- I2C zaman aşımı, geçersiz yaw, ölçüm eskimesi veya güç arızası: ACIL_DURUS; eski veriyle sürüş sürdürülmez.
- Temizlikte pompa ACK/bağlantısı yoksa vana ve fırça kapatılır; iskelet kontrollü devamı varsaymadan arıza durumuna geçer. Depo tarafında da iletişim zaman aşımı pompayı kapatmalıdır.
- Watchdog nabzı yalnız sağlıklı tam kontrol çevrimi sonunda üretilir. Sistem kilitlenirken koşmaya devam eden bağımsız bir timer nabzı kullanılmaz.
- Motor barası kesilmesi fiziksel durma veya yerinde tutma anlamına gelmez. ≤100 ms zincir hedefi, td=150 ms toplam durma hesabı ve mekanik durma yolu ayrı ölçülür.
- Kodda `readInputs()` ve hız-PWM adaptörleri varsayılan olarak başarısız döner; saha adaptörleri tamamlanmadan çıkışlar kapalı kalır. Örnek pinler donanım şeması değildir. Arduino hedefinde derleme/robot testi yapılmış değildir.

## Birincil teknik kaynaklar

- [ESP32-WROOM-32D donanım veri sayfası](https://documentation.espressif.com/esp32-wroom-32d_esp32-wroom-32u_datasheet_en.pdf)
- [ESP32 PCNT ve quadrature örneği](https://docs.espressif.com/projects/esp-idf/en/v5.1/esp32/api-reference/peripherals/pcnt.html)
- [Arduino-ESP32 LEDC API](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/ledc.html) — iskelet API hedefi Arduino-ESP32 3.x; ana sürüm değişimlerinde API/duty sınırları tekrar kontrol edilir.
- [BNO055 IMU/relative orientation modu](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bno055-ds000.pdf)
- [INA226 ölçüm aralığı ve kalibrasyon](https://www.ti.com/lit/ds/symlink/ina226.pdf)
