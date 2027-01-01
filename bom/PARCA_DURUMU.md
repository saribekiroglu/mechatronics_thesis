# Parça durumu: neler kesin, neler karar bekliyor

01.01.2027. Ölçüler `uretici/geo.py` dosyasından okunur, 3B çizim ve Excel aynı yerden üretilir. Ölçü değişirse önce orası değişir.
Çizim bilgisayarda çakışmasız kuruluyor (157 kalem). Gerçek parçayla denenmedi, sağlamlık hesabı yapılmadı.

## 01.01.2027: nozullar kelepçeli gövdeye geçti (karar #36)
Yusuf kelepçeli gövdeyi seçti. Boru çapı, malzemesi ve yerleşim Claude'un önerisi. Ölçüler mm, denenmedi.
- **S03 boru:** PVC-U Ø20 × 1,5, 2 × 200. Eksen y −324, z 155. Parçalar x 11–211 (sağda aynısı). Alt yüzde Ø7 delikler: x ±56,25 ve ±168,75, yani borunun TE tarafındaki ucundan 45,25 ve 157,75 mm. İmalat ustası gerekmiyor, testere ve matkap yeter.
- **S05 plaka:** artık büküm yok. 3 mm Al 5754, 50 × 52 düz levha, 2 adet. Alt kenardan 10 mm yukarıda, ortadan ±16 mm'de 2 × Ø5,5; alt kenardan 39 mm yukarıda, ortada 1 × Ø8,5. Robotta x ±112,5, z 116–168, y −301…−298.
- **S10 nozul gövdesi:** 20 mm boruya kelepçelenen, damla kesicili ilaçlama gövdesi, 4 adet. **S11:** 1/2 inç M8 somunlu kauçuklu kelepçe, 2 adet. **S06, S07:** PVC-U kör tapa ve 20 × 1/2 inç iç dişli TE. Yeni cıvata C48: 2 × M8×12. C27 ve C28'e 2'şer adet eklendi.
- Nozul ağzı camdan 90 mm yukarıda (en az 66 olmalı). Gövdenin ağzı ile boru ekseni arası 65 mm varsayıldı; bu ölçü 89 mm'yi geçerse boru yükseltilmeli.
- Ön uç ≈37 mm uzadı: en öndeki nokta tekerlek değil, damla kesici (y −364).
- **Önce bir nozul gövdesi alıp ölç**, S05'i ondan sonra kestir. Türkiye'deki ilanlarda boru çapı yazmıyor.

## 31.12.2026'da değişenler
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
- M12'nin üst dış köşesi tam köşe. Dış ölçüler aynı.
- Model keskin köşelidir. İmalat çiziminde iç büküm yarıçapı sac kalınlığı kadar alınıyor.

## Alüminyum ve metal
| Durum | Parçalar |
|---|---|
| Kesin, imalata hazırlanabilir | M01, M02, M03, M04, M05, M09, P03, T04, F05 |
| Öneri: Rev5'te yoktu, itiraz gelmezse yapılır | M12, K05, K01, S02, S09, T09, F10 |
| Parça eline gelince ölç, sonra deldir | M07 akü tepsisi (196 mm, karar #37; kutu ölçülünce kesilir), S05 (nozul gövdesi ve kelepçe), M08 (motor delikleri katalogdan), M06 (pano ve vana delikleri), F03 (Ø16 delik, seçilen rulmana göre) |
| **Karar bekliyor, kestirme** | Y02 üst kapak (tasarımı yok), F02 fırça tahrik mili (kasnak seçimine bağlı) |

K01 ve K05 kenar sensörü düzenine (karar #25) bağlı. O karar değişirse bu ikisi de değişir.

## 3B baskı
| Durum | Parçalar |
|---|---|
| Kesin | T06, T07 kasnaklar (PETG). Önce bir deneme baskısı: diş kayışa, yuva rulmana otursun |
| Öneri | K02 switch tutucu, K03 kol (PETG), K04 teker (TPU). F11 ara halka (PETG). K02 ve K03 için gerçek switch ölçülmeli, ondan önce basma |

Yusuf'un filamenti PLA veya PETG, listede K04 TPU yazıyor.

## Karar bekleyen satın almalar
- S04 nozul ucu (95° 0050) ve ona uyan başlık: satıcı netleşmedi. Gövdeyle hazır gelen tarla ucu (ör. 110-02) yaklaşık dört kat fazla su verir, kullanılmaz.
- Y01 fırça yayı: seçilmedi.
- F06, F07, F08 fırça kasnakları ve kayışı: tip seçilmedi (HTD-3M ise ≈276 mm, GT2 ise ≈246 mm).

## SolidWorks dosyaları eski
Repodaki R5 dosyaları ve teknik resimler bu çizimle aynı değil: akü tepsisi, fırça kolu delikleri, tabla ve plaka delikleri değişti; K01'in flanşı yer değiştirdi; K05, M12, S02, S05, S09 orada hiç yok. Fark olan yerde `geo.py` geçerlidir. Eski dosyayı doğrudan lazer kesime gönderme.
