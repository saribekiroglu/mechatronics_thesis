# GES Panel Temizleme Robotu – MKT403/MKT402 Bitirme Projesi

Güneş enerjisi santrali panellerini su ve rulo fırça ile temizleyen, otonom paletli robot. Güncel tasarım Rev5'tir (22.12.2026): 600 × 480 × 190 mm (yükseklik sınırı yok), 12,14 kg ara toplam (tartılmadı).

**Ekip:** Muhammed Emir Tokaç (proje yöneticisi, elektrik) · Yusuf Serdar Yalçıner · Barış Berker Arslan (gömülü yazılım) · Yusuf Taha Sarıbekiroğlu (mekanik, su–pompa, mobil uygulama)

## Nereden başlamalı?

| Ne arıyorsun? | Nerede? |
|---|---|
| Kim ne üzerinde çalışıyor? | [`STATUS.md`](STATUS.md) ve GitHub Projects panosu |
| Tasarım kararları ve gerekçeleri | [`docs/karar_kaydi.md`](docs/karar_kaydi.md) |
| Görev listesi (R3 – başlangıç planı, değiştirilebilir) | [`docs/gorevler.md`](docs/gorevler.md) |
| Raporlar | [`docs/raporlar/`](docs/raporlar/) |
| Malzeme listesi ve hesaplar | [`bom/`](bom/), [`mekanik/hesaplar/`](mekanik/hesaplar/) |
| Eski tasarımların dosyaları (Rev3, Rev4) | [`arsiv/`](arsiv/) |
| Literatür, makaleler, patentler | [`literatur/`](literatur/) |
| Yapay zeka ajanı kuralları | [`AGENTS.md`](AGENTS.md) |

## Güncel tasarım: Rev5 (22.12.2026)

Değerler [`AGENTS.md`](AGENTS.md) tablosunda. Repoda henüz eski tasarıma göre kalan yerler: [`docs/karar_kaydi.md`](docs/karar_kaydi.md), "Rev5'e göre güncellenecek yerler".

- [`Rev5_Guncel_Durum_Raporu.docx`](docs/raporlar/Rev5_Guncel_Durum_Raporu.docx): 31.12.2026 itibarıyla robotun tamamı, hesaplar, şema uyumu ve açık konular
- [`R4_Tasarim_Raporu.docx`](docs/raporlar/R4_Tasarim_Raporu.docx) (**taslak, teslim edilmedi; konsept puanlarını ekip henüz onaylamadı**): Rev5'in genel anlatımı, konsept seçimi ve şartnameyle karşılaştırma
- [`Yapim_Plani.docx`](docs/raporlar/Yapim_Plani.docx): çizimden gerçeğe alım, kesim, montaj ve test sırası (öneri)
- [`mekanik/aluminyum-parcalar/`](mekanik/aluminyum-parcalar/) ve [`mekanik/3d-baski/`](mekanik/3d-baski/): ustaya ve yazıcıya gidecek dosyalar
- [`docs/proje_gecmisi.md`](docs/proje_gecmisi.md): baştan beri yapılanlar, değişenler ve vazgeçilenler
- [`istasyon/hidrolik_pano/`](istasyon/hidrolik_pano/): su panosu şeması (Taslak A)
- [`mekanik/cad/rev5/`](mekanik/cad/rev5/): SolidWorks parçaları, montaj ve teknik resimler; açıklaması [`Sasi_Tasarim_Raporu_Rev5.docx`](docs/raporlar/Sasi_Tasarim_Raporu_Rev5.docx)
- [`mekanik/hesaplar/rev5/`](mekanik/hesaplar/rev5/): MATLAB kuvvet, tork, kontrol ve enerji hesapları
- [`firmware/robot/`](firmware/robot/): ESP32 yazılım iskeleti (çıkışlar kapalı, donanımda denenmedi) ve mimari belgesi
- [`firmware/simulasyon/webots_rev5/`](firmware/simulasyon/webots_rev5/): Webots benzetimi (tam rota yalnız kinematik sahnede tamamlanıyor)

## İlk kurulum (her üye bir kez)

1. [Git LFS](https://git-lfs.com) kur, sonra: `git lfs install`
2. Repoyu klonla: `git clone https://github.com/saribekiroglu/mechatronics_thesis.git`
3. Word/Excel/CAD dosyasını düzenlemeden önce: `git lfs lock <dosya>` – bitince `git lfs unlock <dosya>`

GitHub Desktop kullanıyorsan LFS'yi otomatik kurar; kilitleme için komut satırı gerekir.

> Bu repo **gizli (private)** kalmalıdır: tasarım patent açısından hassas, makale PDF'leri telifli.

## Yapay zeka ile çalışma

**Kodlama ajanları** (Claude Code, Codex, Gemini CLI, Copilot, Cursor): Repoyu açman yeterli. `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` dosyalarını kendileri okur, kim olduğunu ve projenin bağlamını bilir; sana iş dayatmaz, ne istersen ona yardım eder. Plan ve kararlar başlangıç noktasıdır, değiştirebilirsin.

**Web sohbetleri** (claude.ai, ChatGPT, Gemini sitesi) repoyu kendiliğinden görmez. Sohbetin başına şunu yapıştır ve `AGENTS.md`, `STATUS.md`, `docs/karar_kaydi.md` dosyalarını ekle:

> Ben [adın] ([MET/YSY/BBA/YTS]). Ekli AGENTS.md bizim bitirme projemizin kuralları ve bağlamı; STATUS.md kimin ne yaptığını, karar_kaydi.md alınan kararları gösteriyor. Bunları bağlam olarak kullan; plan ve kararlar kesin değil, farklı bir yaklaşım istersem ona göre yardım et ve neleri etkilediğini söyle. Şimdi şunu istiyorum: ...
