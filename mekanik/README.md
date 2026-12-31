# mekanik

Sahip: YTS (31.12.2026'dan beri, önceki YSY). Şasi, palet modülü, fırça taşıyıcı; SolidWorks dosyaları, teknik resimler, hesaplar.

- `cad/rev5/` – **güncel tasarım (Rev5)** SolidWorks parçaları, montaj, teknik resimler ve bunları üreten makrolar
- `hesaplar/sasi_rev5_kontrol.py` – Rev5 şasi ağırlık merkezi, devrilme ve kiriş kontrolü
- `hesaplar/rev5/` – **güncel tasarım (Rev5, 22.12.2026)** MATLAB hesapları
- CAD düzeni: her revizyon kendi klasöründe, `cad/rev5/parcalar/`, `cad/rev5/montaj/`, `cad/rev5/teknik_resim/`
- Eski tasarımların (Rev3, Rev4) hesapları ve modelleri: [`arsiv/mekanik/`](../arsiv/mekanik/)
- [`aluminyum-parcalar/`](aluminyum-parcalar/) – ustaya verilecek çizimler (PDF, DXF, STEP), malzeme listesi ve kestirme rehberi. `BEKLEYEN_kestirme/` içindekiler karar bekliyor, kestirilmez
- [`3d-baski/`](3d-baski/) – Bambu Lab A1 için baskı dosyaları; önce [`OKU_BENI.md`](3d-baski/OKU_BENI.md). `3_BEKLE/` içindekiler basılmaz
- İkisinin ölçüleri `bom/uretici/geo.py`'den gelir. `cad/rev5/` SolidWorks dosyaları bu ölçülere göre eskidir, kesim için kullanılmaz
