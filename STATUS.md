# STATUS – Kim nerede?

Her üye (ve ajanı) işe başlarken ve bitirirken kendi satırını günceller. Son güncelleme tarihini yaz.

|Üye|Şu an üzerinde çalıştığı|Dal / Issue|Engel / yardım lazım|Son güncelleme|
|-|-|-|-|-|
|MET – Muhammed Emir Tokaç|*(kendin doldur)*|–|–|–|
|YSY – Yusuf Serdar Yalçıner|*(kendin doldur)*|–|–|–|
|BBA – Barış Berker Arslan|Gömülü sistem çalışması|–|–|–|
|YTS – Yusuf Taha Sarıbekiroğlu|Repo kurulumu; istasyon ve su sistemi; R1 literatür (tamamlandı)|–|–|17.10.2026|

## Bu haftanın hedefleri (H4: 12–18.10.2026)

* \[x] R1 Literatür taraması (Rev. 3) tamamlandı
* \[ ] R2 Problem tanımı – teslim 25.10.2026
* \[ ] R3 Proje planı – teslim 01.11.2026
* \[ ] Risk deneyleri (2.d) için malzeme listesi

\#### Güncel Duyuru – Elektrik Paketi, Sensörler ve Çizim/Simülasyon Notları (31.12.2026 · MET)

\- \*\*Elektrik paketi hazır:\*\* `elektrik/` klasörüne Nihai Rapor (`GES\\\_Robotu\\\_Elektrik\\\_Elektronik\\\_Nihai\\\_Rapor.pdf`), KiCad şeması (`ges\\\_robotu\\\_elektrik.kicad\\\_sch`), smoke test kodu (`ges\\\_smoke\\\_test.ino`) ve MATLAB simülasyonu (`ges\\\_simulasyon\\\_v2.m`) eklendi.

\- \*\*Yazılım ve Simülasyon için (BBA):\*\* 18 sinyalin tamamı doğrudan ESP32 pinlerinde (`MCP23017` çıkarıldı); INA226 şönt değeri `0.0015 Ω`, BNO055 pusulasız IMU modunda. Ön kenarlarda \*\*2× IP67 mikro limit switch (NO)\*\*, arkada \*\*1× Keyence LR-ZB250AN\*\* (geri adım/geri manevra korumalı) yer alıyor; LV-N12N ve CZ sensörleri iptal (karar aşamasında, `docs/karar\\\_kaydi.md` #24–#25).

\- \*\*Mekanik CAD Çizimi için (YSY):\*\* Ana pano \*\*`250×200×110 mm`\*\* (kapak buton derinliği için yer varsa \*\*`150 mm`\*\*) IP65 ABS + yan duvar PG rakorları; akü kutusu \*\*`190×150×120 mm`\*\*. Ön iki köşeye hafif IP67 makaralı limit switch braketi, arkaya 1× LR-ZB250AN braketi planlandı (karar aşamasında).

