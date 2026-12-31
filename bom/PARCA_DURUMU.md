# Parça durumu: neler kesin, neler karar bekliyor

31.12.2026. Ölçüler `uretici/geo.py` dosyasından okunur, 3B çizim ve Excel aynı yerden üretilir. Ölçü değişirse önce orası değişir.
Çizim bilgisayarda çakışmasız kuruluyor (154 kalem). Gerçek parçayla denenmedi, sağlamlık hesabı yapılmadı.

## Bugün değişenler
- **K05 arka sensör braketi:** 40 mm geriye uzadı. 3 mm Al 5754, 52 mm geniş, iki bükümlü Z. Flanş z 61–82, raf y 300–343, dikme z 79–112 (mm). Delikler: flanşta 2 × Ø5,5 (x ±18, z 70), dikmede 2 × Ø3,4 (x ±12,7, z 89,6). Lens paletin arka ucundan ≈60 mm geride, sensör gövdeden ≈58 mm taşıyor.
- **M12 sıçrama perdesi:** yeni. 1,5 mm Al 5754, 320 mm geniş. 20 mm ayak, 88 mm dik yüz, üstte öne 15 mm dudak. Delikler: ayakta 2 × Ø5,5 (x ±90), dik yüzde Ø20 hortum deliği (x 40, z 108).
- M12'nin iki cıvatası M5×8 yerine M5×10 oldu (C46).
- K05 ve M12 Claude'un önerisi, Yusuf'a söylendi. Yusuf vazgeçerse geri alınır.
- **K01 ön sensör braketi:** Rev5'teki hâliyle bükülemiyordu, cıvata deliği büküme geliyordu. 3 mm L, 20 mm geniş (y −299…−279), dikme z 116–142, flanş artık üstte: z 139–142, x 202–238. Delikler: Ø5,5 + ≈Ø10,4 havşa (y −288, z 126), flanşta 2 × Ø3,4 (x 220, y −295 ve −287).
- **Ön kenar sensörü (K02, K03, K04) yeniden çizildi.** Eski kol switch'e hiç değmiyordu ve tekerlek yalnız ≈2 mm düşebiliyordu, yani panelin bittiğini algılayamazdı. Yeni ölçüler (y, z): mafsal (−252, 104), tekerlek (−302, 25), switch pimi (−279,5, 94,5) Ø8, mafsal–tekerlek arası ≈93,5 mm.
  - Cam varken pim switch'i basılı tutar. Tekerlek 10 mm düşünce K02'deki tırnağa dayanır, fırçaya değmez.
  - 20 mm'lik panel arasında tekerlek ≈2,1 mm iner (pim 1,2 mm), kenarda ≈4 mm inince pim 2,3 mm inmiş olur. Switch bu ikisinin arasında bırakmalı; delikleri bu yüzden ±2 mm ayarlı. Hesaptır, denenmedi. Gerçek switch gelince kol ölçüsü ve ayar doğrulanmalı.
  - K02 ve K03 sol ve sağ için ayna simetriktir. Switch cıvatası M2×12 yerine M2×25 + somun oldu.
- **Kasnaklar:** T06'ya kasnak başına 2 M4 somun yuvası (4 somun, C47), T07'nin iç deliği 19,5 mm, F11 deliği 4,5 mm ve PETG baskı. Gerçek diş profili baskı dosyasındadır (`mekanik/3d-baski/uretici/parcalar.py`); buradaki diş yaklaşıktır.
- S05 ayağı 2,3 yerine 2,0 mm, M12'nin üst dış köşesi tam köşe. Dış ölçüler aynı.
- Model keskin köşelidir. İmalat çiziminde iç büküm yarıçapı sac kalınlığı kadar alınıyor.

## Alüminyum ve metal
| Durum | Parçalar |
|---|---|
| Kesin, imalata hazırlanabilir | M01, M02, M03, M04, M05, M09, P03, T04, F05 |
| Öneri: Rev5'te yoktu, itiraz gelmezse yapılır | M12, K05, K01, S02, S09, T09, F10 |
| Parça eline gelince ölç, sonra deldir | M08 (motor delikleri katalogdan), M06 (pano ve vana delikleri), F03 (Ø16 delik, seçilen rulmana göre) |
| **Karar bekliyor, kestirme** | M07 akü tepsisi (Emir'in kutusu için 136 yerine 196 mm), Y02 üst kapak (tasarımı yok), F02 fırça tahrik mili (kasnak seçimine bağlı), S03 nozul borusu ve S05 kelepçesi (Ø10 boruya 1/8 inç diş açılamıyor, nozul gövdesiyle birlikte seçilecek) |

K01 ve K05 kenar sensörü düzenine (karar #25) bağlı. O karar değişirse bu ikisi de değişir.

## 3B baskı
| Durum | Parçalar |
|---|---|
| Kesin | T06, T07 kasnaklar (PETG). Önce bir deneme baskısı: diş kayışa, yuva rulmana otursun |
| Öneri | K02 switch tutucu, K03 kol (PETG), K04 teker (TPU). F11 ara halka (PETG). K02 ve K03 için gerçek switch ölçülmeli, ondan önce basma |

Yusuf'un filamenti PLA veya PETG, listede K04 TPU yazıyor.

## Karar bekleyen satın almalar
- S04 nozul bağlantı gövdesi, S06 tapa, S07 giriş rekoru: boru çapına bağlı.
- Y01 fırça yayı: seçilmedi.
- F06, F07, F08 fırça kasnakları ve kayışı: tip seçilmedi (HTD-3M ise ≈276 mm, GT2 ise ≈246 mm).

## SolidWorks dosyaları eski
Repodaki R5 dosyaları ve teknik resimler bu çizimle aynı değil: akü tepsisi, fırça kolu delikleri, tabla ve plaka delikleri değişti; K01'in flanşı yer değiştirdi; K05, M12, S02, S05, S09 orada hiç yok. Fark olan yerde `geo.py` geçerlidir. Eski dosyayı doğrudan lazer kesime gönderme.
