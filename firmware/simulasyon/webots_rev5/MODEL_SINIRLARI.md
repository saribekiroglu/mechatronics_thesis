# Model kapsamı ve varsayımlar

## Rev5 köken ayrımı

450 mm tek fırça, 20x20 profil, alçak tepsi ve orta pano rapordan alınmıştır. 12,14 kg cıvata/köşebent/kablo/kapak hariç ara toplamdır. r=32 mm/v=0,08 geri hesap; B=439 mm plaka zinciri; L=400 mm temas modeli kabulüdür. Raporun CoG 75 mm/-5 mm değeri fizik sahnesinde bileşik kütle merkezi hedefidir; inertia ve alt kütle dağılımları gerçek CAD’den aktarılmamıştır. 20° tasarım sınırı saha onayı değildir. Yay, kayış, koruma ve gerçek motor tork-devir eğrisi yoktur.

## Kinematik ana model

`ges_rev5_15deg_12_14kg.wbt` içindeki Supervisor, iki paletin komut hızından hareketi açıkça entegre eder:

```text
v = (vR + vL) / 2
w = (vR - vL) / B
du/dt = v cos(psi), dv/dt = v sin(psi), dpsi/dt = w
```

`u` panel boyunca yukarı, `v` yatay satır yönüdür. Sonuç 15° düzlemdeki 3B konuma dönüştürülür. Bu bir fizik çözümüne eklenmiş gizli konum düzeltmesi değildir; ana dünyanın hareket modeli doğrudan budur. Robot kontrolcüsü ayrı süreçte çalışır; gerçek konum yerine ideal palet mesafelerini ve sahnenin InertialUnit çıktısını kullanır. Supervisor gerçek konumu yalnızca kayıt/görsel/güvenlik ölçümünde kullanır.

Bu dünyada kütle etiketi 12,14 kg rapor ara toplamı'dır; dinamik kütle simüle edilmez. Yerçekimi kaynaklı kayma, gerçek palet kuvveti, motor akımı, gerçek durma mesafesi ve eğimde dönüş performansı bu dünyadan çıkarılamaz.

## Deneysel fizik dünyaları

`test_tirmanma_10kg/12kg/12_14kg/13kg.wbt`, `test_islak_yuzey.wbt` ve `deneysel_fizik_rota_12_14kg.wbt` Webots ODE fiziğini, yerçekimini ve native Track nesnesini kullanır. Kök gövde + iki palet + fırça kütleleri seçilen toplam kütleyi verir. Alt bileşen kütleleri yerleşim varsayımıdır; gerçek BOM/tartım değildir.

Webots Track belgesindeki doğru çalışma koşullarından biri Track z ekseninin dünya yukarı yönüne paralel olmasıdır. 15° eğimli robottaki palet bu koşulu sağlamaz. Bu nedenle bu sahneler **deneyseldir**; düz tırmanmanın çalışması fiziksel palet modelinin doğrulandığı anlamına gelmez. Kaynak: [Cyberbotics Track referansı](https://github.com/cyberbotics/webots/blob/master/docs/reference/track.md).

Denemelerde düz tırmanma 10/12/12,14/13 kg için tamamlandı. Tam rota ve ıslak zemin deneylerinde dönüş/yol kestirimi ayrıştı, kontrolcü `ODOMETRY_FOOTPRINT_LIMIT` ile durdu. Bu sonuçlar başarılı dönüş veya gerçek ıslak cam tutunması olarak sunulmaz. Dönüşün fiziksel doğrulanması için örneğin mafsallı palet baklaları/temas modeli, ölçülmüş sürtünme ve deneysel karşılaştırma gerekir.

Kullanılan eşdeğer yükler:

```text
N = m g cos(15°) - Fn
F = m g sin(15°) + cr N + mu_b Fn + H + m a
T_tasarim = 2 F r / (2 eta_t)
mu_gerekli = F / N
```

12,14 kg, Fn = 10 N, H = 5 N ve a = 0,20 m/s² için F ≈ 45,40 N, T ≈ 1,71 N·m/motor, mu ≈ 0,432. Kontrolcü hareket halindeyken gözlemci hortum/yürüme/fırça dirençlerini bileşke kuvvet olarak uygular. Ağırlık ve ivme fiziğin kendisinden gelir. Normal fırça tepkisi kütle merkezine uygulanır; gerçek ön fırça kuvvetinin devrilme momentini temsil etmez. Fırça normal yükü yalnızca temizlik açıkken uygulanır.

Motor kuvvet sınırı tasarım torkundan türetilmiştir; belirli bir 24 V sonsuz vidalı motorun ölçülmüş tork-devir eğrisi değildir. Redüktörün enerji kesildiğinde kendinden kilitlenmesi bu modelde ayrıca uygulanmaz. Palet geometrisi tam bakla modeli değildir. Hortum yalnızca görsel çizgi + varsayılan 5 N bileşke dirençtir.

## Donanım ve güvenlik sınırları

- Python kontrolcü ESP32 ikili yazılımını çalıştırmaz; LEDC/PCNT, BTS7960B elektrik davranışı, I2C, PC817, LR7843 ve flyback diyot devresi emüle edilmez.
- Göreli InertialUnit, pusulasız IMU davranışının ideal yön soyutlamasıdır; BNO055 sensör gürültüsü/kalibrasyonu/üretici füzyonu emüle edilmez.
- İki ışın, ön köşelerde panel varlığı/yokluğunu ölçer. Keyence cihazlarının birebir optiği, NPN çıkışı, gecikmesi ve cam yansımaları modellenmez.
- İstasyon haberleşmesi Webots Emitter/Receiver ACK paketidir; ESP-NOW radyo modeli değildir. ACK kaybında 250 ms sonra güvenli duruş istenir.
- Simüle E-stop sonrası komutun sıfırlanması ölçülür. Donanımsal motor barasının ≤100 ms kesilmesi kanıtlanmaz; frenleme/gerçek durma mesafesi bu ölçümden çıkarılamaz.
- Kayma yokken odometri hatası küçük olabilir. Yanal kayma gerçek ortamda yalnız IMU yaw ile gözlenemez. Kinematik test sonuçları gerçek lateral kayma telafisini kanıtlamaz.
- Güvenlik zarfı bilinen örnek panel sınırları ve bilinen başlangıca dayanır. İki ön sensör, bütün gövdenin kenara göre konumunu tek başına ölçemez.
- 33 pozla örneklenen dönüş zarfı + 50 mm pay planlama kontrolüdür; matematiksel sürekli-zaman garantisi veya sertifikalı güvenlik sistemi değildir.

## Enerji ve kapsama

Güç bütçesi ölçülmüş INA226 verisi değildir: temizlik 44 W, dönüş 35 W, tırmanma 50 W, bekleme 16 W varsayılır. 168 Wh nominal enerjinin %55'i kullanılabilir kabul edilir: 92,4 Wh. Böylece sabit 40 W için 2,31 saat bütçe çıkar; akü Peukert etkisi, gerilim çökmesi ve gerçek sürücü kayıpları modellenmez. %55 bir kabul katsayısıdır, akü üreticisi garantisi değildir.

Panel 4,8 × 5,0 m ve kesintisiz kabul edilmiştir; hücre çizgileri görseldir. Modül aralıkları, çerçeve aşma, kablolar ve yüzey kusurları fiziksel olarak yoktur. 0,50 m yarım daire ile satırlar yaklaşık 1 m ayrılır; 0,45 m fırça tam kapsama sağlamaz. Bu ilk proje rota/kontrol çalışmaları için başlangıçtır; gerçek robot çalıştırma izni veya güvenlik onayı değildir.
