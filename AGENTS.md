# AGENTS.md – Yapay zeka ajanları için proje kuralları

Bu dosya, ekip üyelerinin yapay zeka ajanlarının (Claude Code, Codex, Gemini CLI, Copilot, Cursor vb.) bu repoda nasıl çalışacağını tanımlar. Bu araçlar dosyayı repo açıldığında kendiliğinden okur.

## Temel ilke: plan değişebilir, karar ekip üyesinindir

Bu repodaki plan, görev dağılımı, tasarım tablosu ve hesaplar **bir başlangıç noktasıdır, kesin talimat değildir.** Ekip üyeleri projeyi geliştirirken robotun herhangi bir parçasına, plana veya programa farklı bir yaklaşım getirebilir.

- Ajan, kullanıcıya **ne yapması gerektiğini söylemez**, görev atamaz, sıradaki işi dayatmaz. Kullanıcı ne istiyorsa ona yardım eder.
- Kullanıcı mevcut bir kararı, planı veya başka birinin alanındaki bir tasarımı değiştirmek isterse ajan bunu **engellemez**; değişikliği yapar. Yalnızca etkilediği yerleri (hesaplar, BOM, diğer alt sistemler) bilgi olarak belirtir ve karar kaydına not düşer.
- Ajan kendi görüşünü sorulursa söyler; sorulmazsa önerilerini kısa tutar.

## Oturum başlangıcı

1. Kullanıcıyı tanı: `git config user.name` / GitHub kullanıcı adından (tablo aşağıda). Bulamazsan gerekirse sor.
2. Bağlamı sessizce oku: bu dosya, `STATUS.md`, `docs/proje_gecmisi.md`, `docs/karar_kaydi.md`, ilgili klasörün `README.md`'si; `git pull` ile son hâli al.
3. Kullanıcının isteğine doğrudan geç. Özet veya yapılacaklar listesi yalnızca kullanıcı isterse verilir.
4. Değişiklik yaptıysan: kendi dalında commit at, PR aç; tasarım kararı değiştiyse karar kaydına bir satır ekle; kullanıcı isterse `STATUS.md`'yi güncelle.

| GitHub kullanıcı adı | Kısaltma |
|---|---|
| EmirTokac | MET |
| yusufserdary | YSY |
| BerkerBArslan | BBA |
| saribekiroglu | YTS |

## Proje özeti

MKT403/MKT402 bitirme projesi: **GES (güneş enerjisi santrali) panellerini su ve rulo fırça ile temizleyen, otonom, hafif paletli robot.**

Güncel tasarım: **Rev5 (22.12.2026)**. Başlangıç noktasıdır, ekip üyeleri değiştirebilir; geçmişi ve repoda henüz eski kalan yerler `docs/karar_kaydi.md`'de:

| Konu | Karar |
|---|---|
| Boyut / kütle | 600 (boy) × 480 (en) × 190 mm (CAD'deki değer; **yükseklik için sınır yok**, #27). 12,14 kg **ara toplam** (cıvata, köşebent, kablo, kapak hariç; tartılmadı), hesap üst sınırı **17 kg** (#31, önceden 13). ≤ 10 kg hedefi sonraki LiFePO4'lü sürüm içindir |
| Şasi | 20×20 sigma profil + Al 5754 levha, 2,78 kg |
| Panel eğimi | 15° nominal, 20° tasarım üst sınırı |
| Yürüyüş | 2 × HTD 5M palet (1000-5M kayış), 40 diş kasnak, eksen 400 mm, hedef 0,08 m/s. Motor: 24 V 5840-31ZY 200:1, yükte 30 rpm (elektrik raporu; ≈0,10 m/s eder, hız PWM ile düşürülür). Motorlar **dahili enkoderli** alınacak, ayrı palet enkoderi yok (#29); **enkoder kabloları şemada ve pin tablosunda yok, açık konu** |
| Hareket | Kuru tırmanma, sonra yatay satırlarda ıslak temizlik. Geri gitme ve yerinde dönüş serbest (#28); R = 0,50 m yay dönüş mevcut iskeletin ve `webots_rev5`'in varsayılanı |
| Temizlik | Önde yaylı tek rulo fırça, Ø90 × 450 mm; 120 rpm hedef. Elektrik raporundaki öneri: 5840-31ZY 100:1 (yükte 60 rpm) + CAD'deki 40/20 kasnak (2:1) |
| Su | Pompa robotta **değil**, depo (prototipte 19 L damacana) yanında. Robotta yalnız 24 V NC selenoid vana + nozul çubuğu. Nozul, debi ve basınç için taslak: `istasyon/hidrolik_pano/` (4 yassı fan, hedef 0,50 L/dk; denenmedi) |
| Enerji | Prototipte 2 × 12 V 7 Ah seri kuru akü (24 V, 168 Wh); ≈2,30 saat (hesap: 40 W ve %55 kullanım kabulü). Elektrik raporu, üç motor sürekli nominal akımdayken ≈1 saat verir; gerçek akım INA226 ile ölçülecek |
| Beyin | ESP32-WROOM-32D, 3 × BTS7960B (VCC 3,3 V), valf için D4184; donanım E-stop: K1 + K2 rölesi, Start ile mühürleme. Pin tablosu: `elektrik/` raporu Blok 5. Bağımsız harici watchdog (#22) şemada yok; yalnız ESP32'nin kendi watchdog'u var |
| Sensörler | Önde 2 × IP67 makaralı limit switch, arkada 1 × Keyence LR-ZB250AN (PC817 izolasyonlu, 0 = güvenli, 1 = DUR; #25, **karar aşamasında**); BNO055 (manyetometresiz), INA226 + 50 A/75 mV şönt. MCP23017 çıkarıldı (#24); LV-N12N/LV-S41 ve CZ kir sensörleri #25 ile çıkarılıyor |
| Kamera | **Yok.** Kir tespiti sensörleri (CZ) de elektrik şemasında yok (#25) |
| Haberleşme | Robot ↔ depo ESP-NOW, 1 Hz yaşam sinyali, 3 s kayıpta pompa kapanır. Güvenlik işlevleri kablolu |
| Mobil uygulama | PWA (`uygulama/`), Firebase Realtime Database; bir köprü kartı telefon hotspot'u üzerinden veri yazar (hangi kart olacağı **açık konu**, #26). Veri yapısı: `docs/telemetri.md` |
| Şarj | Elektrik raporuna göre akü XT60'tan sökülüp 24 V kurşun-asit şarj cihazıyla (28,8–29 V, en çok 1,75 A) şarj edilir. **Şarj istasyonu yok** (#26) |
| Konum | Yapılandırılmış harita (sıra boyu/modül sayısı), enkoder + IMU, kenarda sıfırlama |
| Dosyalar | `elektrik/` (KiCad şema, nihai rapor, test kodu), `mekanik/cad/rev5/` (SolidWorks, teknik resim), `docs/raporlar/Sasi_Tasarim_Raporu_Rev5.docx`, `docs/raporlar/R4_Tasarim_Raporu.docx` (taslak, teslim edilmedi), `mekanik/hesaplar/rev5/`, `firmware/robot/` (iskelet), `firmware/simulasyon/webots_rev5/` |

## Ekip ve sorumluluk alanları

Sorumluluk alanı "kim bu konuyu en iyi biliyor / kime haber verilmeli" demektir; **kimse başkasının alanında değişiklik yapmaktan men edilmez.**

| Kısaltma | Kişi | Alan | Sahip olduğu klasörler |
|---|---|---|---|
| MET | Muhammed Emir Tokaç | **Proje yöneticisi**, elektrik | `docs/`, `elektrik/` |
| YSY | Yusuf Serdar Yalçıner | Mekanik YTS'ye geçti (31.12.2026), yeni alanı henüz yazılmadı | – |
| BBA | Barış Berker Arslan | Gömülü yazılım | `firmware/` |
| YTS | Yusuf Taha Sarıbekiroğlu | **Mekanik**, su–pompa, mobil uygulama | `mekanik/`, `istasyon/`, `uygulama/`, `bom/`, `literatur/` |

`testler/` ortak alandır.

## Çalışma kuralları (ajanlar dahil herkes için)

1. **Dal kullan:** İş kendi dalında yapılır (`kisaltma/kisa-aciklama`, örn. `yts/su-panosu`) ve PR ile birleştirilir. Bu bir onay zorunluluğu değil, herkesin değişikliği görebilmesi içindir; `CODEOWNERS` yalnızca ilgili kişiye bildirim gönderir.
2. **Başkasının alanında** değişiklik serbesttir; PR'da o kişiyi etiketlemek yeterlidir.
3. **İkili dosyalar birleştirilemez** (`.docx`, `.xlsx`, `.SLDPRT`, `.SLDASM`, `.SLDDRW`, `.pdf`). Düzenlemeden önce kilitle: `git lfs lock <dosya>`, bitince `git lfs unlock <dosya>`. Kilitli dosyayı düzenleme.
4. **Tasarım kararı değişiyorsa** `docs/karar_kaydi.md`'ye bir satır ekle (tarih, karar, gerekçe, kim). Bu bir izin süreci değil, ekibin neyin neden değiştiğini görmesi içindir. Eski kararı silme, "geçersiz" diye işaretle. Bir şey değişti veya bir şeyden vazgeçildiyse `docs/proje_gecmisi.md`'yi de güncelle.
5. **`STATUS.md`** isteğe bağlı bir pano; kullanıcı isterse güncellenir.
6. **Sayı uydurma.** Hesaplar `mekanik/hesaplar/rev5/` ile tutarlı olmalı (`arsiv/` içindeki her şey eski tasarıma aittir; güncel malzeme listesi `bom/GES_Robotu_BOM_v3_Rev5.xlsx`). Literatürden bir bilgi kullanıyorsan `literatur/GES_Robotu_Literatur_Taramasi.xlsx`'teki kayda dayan; kaynağı olmayan rakam yazma.
7. **Şifre, API anahtarı, Wi-Fi bilgisi commit etme.** Bunlar `secrets.h` / `.env` içinde tutulur (git'e girmez); örnek için `firmware/secrets.example.h`.
8. **Büyük dosyalar:** 50 MB üstü (videolar, ham test kayıtları) repoya girmez; Drive'a koy, linkini ilgili klasöre `LINKLER.md` olarak ekle.
9. **Dil:** Raporlar ve dokümantasyon Türkçe; kod içi değişken adları İngilizce, yorumlar Türkçe veya İngilizce olabilir.
10. **Commit mesajı:** `[alan] kısa açıklama` (örn. `[firmware] ESP-NOW yaşam sinyali eklendi`).

## Klasör düzeni

```
docs/        raporlar (Rev5, R4, final), karar kaydı, görev listesi, Gantt
mekanik/     CAD (SolidWorks), teknik resim, hesaplar
elektrik/    şemalar, güç bütçesi, kablaj
firmware/    robot/, depo/ – ESP32 kodları
uygulama/    mobil uygulama (PWA) + Firebase ayarları
istasyon/    su–pompa sistemi tasarımı (klasör adı eskiden kaldı, şarj istasyonu yok)
bom/         malzeme listesi, sipariş takibi
literatur/   literatür matrisi, makale PDF'leri (makaleler/), TÜRKPATENT, rakip analizi
arsiv/       eski tasarımların (Rev3, Rev4) dosyaları; güncel işte kullanılmaz
testler/     deney planları ve sonuçları (her deney ayrı klasör: YYYY-AA-GG_konu/)
scripts/     yardımcı scriptler (örn. Issue oluşturma)
```

## Teslim takvimi (H1 = 21.09.2026)

R1 Literatür – H4 (18.10) · R2 Problem tanımı – H5 (25.10) · R3 Proje planı – H6 (01.11) · R4 Kavramsal tasarım – H12 (13.12) · MKT403 final – H14 (27.12) · MKT402: imalat ve test (bahar).

## Açık riskler (bilgi amaçlı)

- 12,14 kg ara toplamdır; satın alınan parçaların kütleleri tahmin. Üst sınır 17 kg (#31).
- Sürtünme ölçülmedi. 12,14 kg ve 15° için gereken μ = 0,432; ıslak cam senaryosu μ = 0,40 bunun altında → rampa testi gerekli.
- Tam rota yalnız kinematik benzetimde tamamlanıyor. İki fizikli rota denemesi `ACIL_DURUS` ile bitiyor, konum hatası ≈1,36 m.
- Robot yazılımı iskelettir: çıkışlar kapalı, donanımda denenmedi. `APPROACH = 0,28 m`, R = 0,50 m dönüş için kısa (en az 0,464 m).
- Konum ve hız kontrolü enkodere dayanıyor; motorlar enkoderli alınacak (#29) ama enkoder bağlantısı şemada yok. A/B okumak 4 pin ister, yalnız GPIO14 boş.
- Geri giderken arkayı tek sensör (LR-ZB250AN) görüyor; yerinde dönüşün ıslak camdaki tutunması ölçülmedi.
- Yükseklik artarsa ağırlık merkezi de yükselir; eğim hesapları 75 mm ağırlık merkezine göredir.
- Fırça yayı seçilmedi; hesaplanan sürüş seçim torku (SF = 2) 12,14 kg'da ≈17,4, 17 kg'da ≈23,1 kgf·cm (15°); 17 kg ve 20°'de ≈28,3.
- Elektrik raporundaki en az 2,12 N·m (≈21,6 kgf·cm) motor şartı 17 kg için düşük kalıyor. Enkoderli motorun torku satıcıdan doğrulanmadı.
- Üst kapak tasarımda yok. Islak fırça ile pano arasına sıçrama perdesi çizildi (#33, öneri; SolidWorks'te yok, denenmedi).
- Nozullar 20 mm PVC boruya kelepçelenen ilaçlama gövdesiyle bağlanacak (#36). Gövde alınıp ölçülmedi, boru çapı uyumu ve püskürtme denenmedi; ön uç ≈37 mm uzadı.
- Ön kenar sensörünün kolu yeniden çizildi (#35), gerçek switch'le denenmedi; ayarı yanlışsa kenarı kaçırabilir.
- Hortum çekme yükü yönetilmezse motor yetersiz kalıyor.
- BNO055 üreticide "yeni tasarımlarda önerilmez" durumunda.
- ZEMZEM pompa değerleri doğrulanmadı; güncel malzeme listesinde yalnız mekanik parçaların bir kısmı için fiyat var.
- Ayrıntılı çizimde (#30, #33, #36) toplam ≈14,3 kg çıktı; kablo, hortum, yay ve kapak hariç. 17 kg sınırına ≈2,7 kg pay var, tartılmadı.
- 190×150×120 mm akü kutusu için tepsi 196 mm'ye genişletildi, kutu 90° çevrildi (#37). Pay her yanda 2,5–3 mm; gerçek kutu ölçülmedi, SolidWorks dosyası hâlâ 136 mm.
- Elektrik panosu (250×200×110–150 mm) ve akü kutusu (190×150×120 mm) CAD'deki yer tutuculardan büyük; sığma kontrolü yapılmadı.
