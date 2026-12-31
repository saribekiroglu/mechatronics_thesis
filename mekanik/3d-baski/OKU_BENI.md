# 3B baskılar (Bambu Lab A1, 0,4 nozul, dokulu PEI tabla, PETG)

Robotta kalan bütün parçalar PETG. PLA güneş altındaki panelde yumuşar, robotta kullanma.

| Sıra | Dosya | İçinde | Süre / filament |
|---|---|---|---|
| 1 | `1_DENEME_PETG/1_DENEME_PETG.3mf` | D1 diş denemesi, D2 delik denemesi | 47 dk, 14 g |
| 2 | `2_BAS_PETG/2_BAS_PETG_kasnaklar.3mf` | 2 × T06 tahrik kasnağı, 2 × T07 avara kasnağı, 6 × F11 ara halka (4 lazım, 2 yedek) | 10 saat, 213 g |
| – | `3_BEKLE/` | K02 ve K03 (sol, sağ), K04. **Basma**: sensör kararı (#25) açık ve gerçek switch ölçülmedi. Proje dosyası bilerek yok | – |

Filament profili "Generic PETG". Makaran Bambu ise Bambu Studio'da kendi PETG profilini seç ve yeniden dilimle.

## Deneme nasıl okunur
Deneme de PETG ile basılmalı, çünkü delik payı malzemeye göre değişir.
- **D1:** Kayışı dişlerin üstüne sar. 13 dişin hepsi dibine kadar oturmalı, boşluk veya binme olmamalı.
- **D2 büyük delikler (22,0 / 22,1 / 22,2):** 608 rulman elle bastırınca sıkı girmeli. Kasnakta 22,1 kullanıldı.
- **D2 küçük delikler (8,1 / 8,2 / 8,3):** Ø8 mil boşluksuz kaymalı. Kasnakta 8,2 kullanıldı.
- **D2 dikdörtgen delik (3,6 × 7,3):** M4 somun yan çevrilip girmeli, içinde dönmemeli.

22,1 veya 8,2 uymazsa kasnağı basma; `uretici/parcalar.py` içindeki `RULMAN` veya `MIL` değiştirilip dosyalar yeniden üretilir.

## Çizime göre baskı için eklenenler
- Dişler gerçek HTD 5M profili (derinlik 2,2 mm). 3B çizimdeki basit yuvarlak dişler 1,5 mm derindi, kayış oturmazdı.
- T06: setuskurun tutunacağı diş yoktu. Kasnak başına 2 M4 somun yuvası eklendi. **4 adet M4 somun (DIN 934, 7 × 3,2 mm) lazım (listede C47).** Somun üstteki yuvadan indirilir, M4×20 setuskur yandan takılır.
- T07: rulman arası göbek 12,2 yerine 19,5 mm; dönen kasnak sabit burca sürtmesin.
- Üst flanşın altı 45°; destek gerekmiyor.
- F11 deliği 4,5 mm.

- K02, K03, K04: kol switch'e değecek ve teker 10 mm düşebilecek şekilde 31.12.2026'da yeniden tasarlandı (`geo.py`). K02'nin durdurma tırnağı basılırken destek ister. K04 listede TPU.

Kasnakların dayanımı hesaplanmadı ve parçalar gerçekte denenmedi.
