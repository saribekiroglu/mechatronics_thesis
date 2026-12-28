# AGENTS.md – Yapay zeka ajanları için proje kuralları

Bu dosya, ekip üyelerinin yapay zeka ajanlarının (Claude Code, Codex, Gemini CLI, Copilot, Cursor vb.) bu repoda nasıl çalışacağını tanımlar. Bu araçlar dosyayı repo açıldığında kendiliğinden okur.

## Temel ilke: plan değişebilir, karar ekip üyesinindir

Bu repodaki plan, görev dağılımı, tasarım tablosu ve hesaplar **bir başlangıç noktasıdır, kesin talimat değildir.** Ekip üyeleri projeyi geliştirirken robotun herhangi bir parçasına, plana veya programa farklı bir yaklaşım getirebilir.

- Ajan, kullanıcıya **ne yapması gerektiğini söylemez**, görev atamaz, sıradaki işi dayatmaz. Kullanıcı ne istiyorsa ona yardım eder.
- Kullanıcı mevcut bir kararı, planı veya başka birinin alanındaki bir tasarımı değiştirmek isterse ajan bunu **engellemez**; değişikliği yapar. Yalnızca etkilediği yerleri (hesaplar, BOM, diğer alt sistemler) bilgi olarak belirtir ve karar kaydına not düşer.
- Ajan kendi görüşünü sorulursa söyler; sorulmazsa önerilerini kısa tutar.

## Oturum başlangıcı

1. Kullanıcıyı tanı: `git config user.name` / GitHub kullanıcı adından (tablo aşağıda). Bulamazsan gerekirse sor.
2. Bağlamı sessizce oku: bu dosya, `STATUS.md`, `docs/karar_kaydi.md`, ilgili klasörün `README.md`'si; `git pull` ile son hâli al.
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
| Boyut / kütle | 600 (boy) × 480 (en) × 190 mm. 12,14 kg **ara toplam** (cıvata, köşebent, kablo, kapak hariç; tartılmadı), hesap üst sınırı 13 kg. ≤ 10 kg hedefi sonraki LiFePO4'lü sürüm içindir |
| Şasi | 20×20 sigma profil + Al 5754 levha, 2,78 kg |
| Panel eğimi | 15° nominal, 20° tasarım üst sınırı |
| Yürüyüş | 2 × HTD 5M palet (1000-5M kayış), 40 diş kasnak, eksen 400 mm, 0,08 m/s; 24 V, 23,87 rpm sonsuz vidalı motor, enkoderli (model seçilmedi) |
| Hareket | Kuru tırmanma, sonra yatay satırlarda ıslak temizlik; yalnız ileri, R = 0,50 m yay dönüş |
| Temizlik | Önde yaylı tek rulo fırça, Ø90 × 450 mm; 120 rpm hedef (23,87 rpm motorla ≈5 kat hız artırma gerekir, aktarma seçilmedi) |
| Su | Pompa robotta **değil**, depo (prototipte 19 L damacana) yanında. Robotta yalnız 24 V NC selenoid vana + nozul çubuğu. Nozul, debi ve basınç için taslak: `istasyon/hidrolik_pano/` (4 yassı fan, hedef 0,50 L/dk; denenmedi) |
| Enerji | Prototipte 2 × 12 V 7 Ah seri kuru akü (24 V, 168 Wh); ≈2,30 saat (hesap: 40 W ve %55 kullanım kabulü) |
| Beyin | ESP32-WROOM-32D, 3 × BTS7960B; bağımsız harici watchdog (parça seçilmedi) + donanım E-stop |
| Sensörler | Önde aşağı bakan 2 Keyence lazer (PC817 izolasyonlu), palet ucundan 110 mm ileride; BNO055 (manyetometresiz), 2 enkoder, INA226 + 50 A/75 mV şönt, MCP23017. Rev5'te değeri olmayan önceki seçimler: 4 × VL53L0X, DS18B20, limit switch, kir tespiti için CZ-V21A + CZ-H35S/H32 |
| Kamera | **Yok.** Kir tespiti sensörle |
| Haberleşme | Robot ↔ depo/istasyon ESP-NOW, 1 Hz yaşam sinyali, 3 s kayıpta pompa kapanır. Güvenlik işlevleri kablolu |
| Mobil uygulama | PWA (`uygulama/`), Firebase Realtime Database; istasyon ESP32 telefon hotspot'u üzerinden veri yazar. Veri yapısı: `docs/telemetri.md` |
| Şarj | **Açık.** Önceki 14,6 V CC/CV LiFePO4 istasyonu 24 V kuru aküye uygun değil; Rev5'te şarj çözümü yok. Kontaklı istasyon fikri (IR işaret + V kılavuz + yaylı kontak, #12) duruyor |
| Konum | Yapılandırılmış harita (sıra boyu/modül sayısı), enkoder + IMU, kenarda ve istasyonda sıfırlama |
| Dosyalar | `mekanik/cad/rev5/` (SolidWorks, teknik resim), `docs/raporlar/Sasi_Tasarim_Raporu_Rev5.docx`, `docs/raporlar/R4_Tasarim_Raporu.docx` (taslak, teslim edilmedi), `mekanik/hesaplar/rev5/`, `firmware/robot/` (iskelet), `firmware/simulasyon/webots_rev5/` |

## Ekip ve sorumluluk alanları

Sorumluluk alanı "kim bu konuyu en iyi biliyor / kime haber verilmeli" demektir; **kimse başkasının alanında değişiklik yapmaktan men edilmez.**

| Kısaltma | Kişi | Alan | Sahip olduğu klasörler |
|---|---|---|---|
| MET | Muhammed Emir Tokaç | **Proje yöneticisi**, elektrik | `docs/`, `elektrik/` |
| YSY | Yusuf Serdar Yalçıner | Mekanik | `mekanik/` |
| BBA | Barış Berker Arslan | Gömülü yazılım | `firmware/` |
| YTS | Yusuf Taha Sarıbekiroğlu | İstasyon, su–pompa, mobil uygulama; esnek (flex) destek | `istasyon/`, `uygulama/`, `bom/`, `literatur/` |

`testler/` ortak alandır.

## Çalışma kuralları (ajanlar dahil herkes için)

1. **Dal kullan:** İş kendi dalında yapılır (`kisaltma/kisa-aciklama`, örn. `yts/istasyon-v-kilavuz`) ve PR ile birleştirilir. Bu bir onay zorunluluğu değil, herkesin değişikliği görebilmesi içindir; `CODEOWNERS` yalnızca ilgili kişiye bildirim gönderir.
2. **Başkasının alanında** değişiklik serbesttir; PR'da o kişiyi etiketlemek yeterlidir.
3. **İkili dosyalar birleştirilemez** (`.docx`, `.xlsx`, `.SLDPRT`, `.SLDASM`, `.SLDDRW`, `.pdf`). Düzenlemeden önce kilitle: `git lfs lock <dosya>`, bitince `git lfs unlock <dosya>`. Kilitli dosyayı düzenleme.
4. **Tasarım kararı değişiyorsa** `docs/karar_kaydi.md`'ye bir satır ekle (tarih, karar, gerekçe, kim). Bu bir izin süreci değil, ekibin neyin neden değiştiğini görmesi içindir. Eski kararı silme, "geçersiz" diye işaretle.
5. **`STATUS.md`** isteğe bağlı bir pano; kullanıcı isterse güncellenir.
6. **Sayı uydurma.** Hesaplar `mekanik/hesaplar/rev5/` ile tutarlı olmalı (`hesaplar_rev3.py`, `hesaplar_rev4.py` ve `bom/GES_Robotu_BOM_v2.xlsx` eski tasarıma aittir). Literatürden bir bilgi kullanıyorsan `literatur/GES_Robotu_Literatur_Taramasi.xlsx`'teki kayda dayan; kaynağı olmayan rakam yazma.
7. **Şifre, API anahtarı, Wi-Fi bilgisi commit etme.** Bunlar `secrets.h` / `.env` içinde tutulur (git'e girmez); örnek için `firmware/secrets.example.h`.
8. **Büyük dosyalar:** 50 MB üstü (videolar, ham test kayıtları) repoya girmez; Drive'a koy, linkini ilgili klasöre `LINKLER.md` olarak ekle.
9. **Dil:** Raporlar ve dokümantasyon Türkçe; kod içi değişken adları İngilizce, yorumlar Türkçe veya İngilizce olabilir.
10. **Commit mesajı:** `[alan] kısa açıklama` (örn. `[firmware] ESP-NOW yaşam sinyali eklendi`).

## Klasör düzeni

```
docs/        raporlar (R1–R4, final), karar kaydı, görev listesi, Gantt
mekanik/     CAD (SolidWorks), teknik resim, hesaplar
elektrik/    şemalar, güç bütçesi, kablaj
firmware/    robot/, istasyon/, depo/ – ESP32 kodları
uygulama/    mobil uygulama (PWA) + Firebase ayarları
istasyon/    şarj istasyonu ve su–pompa sistemi tasarımı
bom/         malzeme listesi, sipariş takibi
literatur/   literatür matrisi, makale PDF'leri (makaleler/), TÜRKPATENT, rakip analizi
testler/     deney planları ve sonuçları (her deney ayrı klasör: YYYY-AA-GG_konu/)
scripts/     yardımcı scriptler (örn. Issue oluşturma)
```

## Teslim takvimi (H1 = 21.09.2026)

R1 Literatür – H4 (18.10) · R2 Problem tanımı – H5 (25.10) · R3 Proje planı – H6 (01.11) · R4 Kavramsal tasarım – H12 (13.12) · MKT403 final – H14 (27.12) · MKT402: imalat ve test (bahar).

## Açık riskler (bilgi amaçlı)

- 12,14 kg ara toplamdır; satın alınan parçaların kütleleri tahmin. 13 kg sınırına 0,86 kg pay kalıyor.
- Sürtünme ölçülmedi. 12,14 kg ve 15° için gereken μ = 0,432; ıslak cam senaryosu μ = 0,40 bunun altında → rampa testi gerekli.
- Tam rota yalnız kinematik benzetimde tamamlanıyor. İki fizikli rota denemesi `ACIL_DURUS` ile bitiyor, konum hatası ≈1,36 m.
- Robot yazılımı iskelettir: çıkışlar kapalı, donanımda denenmedi. `APPROACH = 0,28 m`, R = 0,50 m dönüş için kısa (en az 0,464 m).
- 24 V motorun modeli, fırça aktarması ve yayı seçilmedi; hesaplanan sürüş seçim torku ≈17,4 kgf·cm (SF = 2).
- Üst kapak ve sıçrama perdesi tasarımda yok; ıslak fırça panonun önünde.
- Hortum çekme yükü yönetilmezse motor yetersiz kalıyor.
- BNO055 üreticide "yeni tasarımlarda önerilmez" durumunda.
- ZEMZEM pompa değerleri doğrulanmadı; BOM'da "TAHMİNİ" fiyatlar var.
- Keyence sensörlerin kütle/güç etkisi (≈0,6–0,7 kg, ≈5–6 W) henüz hesaplara girmedi.
