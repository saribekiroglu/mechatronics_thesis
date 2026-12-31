# bom

Sahipler: YTS, MET.

[`GES_Robotu_BOM_v3_Rev5.xlsx`](GES_Robotu_BOM_v3_Rev5.xlsx) güncel listedir. Robotun üstüne giren her şey içinde: şasi, palet, fırça, su, akü, pano, kartlar, dirençler, cıvatalar, 88 kablo ve ESP32 pinleri. Elektrik tarafı MET'in nihai raporundaki alım listesinden, mekanik tarafı Rev5 çiziminden alındı.

- Her kalemde nerede durduğu, nasıl bağlandığı ve durumu yazar: **KESİN**, **VARSAYIM**, **ÖNERİ** (tasarımda eksikti, eklendi) veya **AÇIK** (seçilmedi).
- Kodlar (M01, T01, P01, C01…) [3B çizimdeki](https://claude.ai/artifact/AUSs7RfHDakWgr2mWS46Z1) kodlarla aynıdır.
- Kütleler çizimden ve kataloglardan gelir, tartılmadı. Fiyat ve link yalnız "Mağaza linkleri" sayfasındadır: MET'in listesinde olmayan parçalar, 31.12.2026 araması.
- Karar bekleyen konular "Açık konular" sayfasındadır.

Rev3'e ait eski `GES_Robotu_BOM_v2.xlsx` silindi; gerekirse git geçmişinden alınabilir.

- [`PARCA_DURUMU.md`](PARCA_DURUMU.md): hangi parça kesin, hangisi karar bekliyor
- [`uretici/`](uretici/): listeyi ve 3B çizimi üreten Python betikleri; ölçülerin kaynağı `geo.py`
