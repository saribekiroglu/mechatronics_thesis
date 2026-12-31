# elektrik

Güç dağıtımı, batarya/BMS, motor sürücüleri, E-stop zinciri, kablaj şemaları. Sahip: MET.

\## Simülasyon (BBA) ve CAD Çizimi (YSY) İçin Özet (31.12.2026)



> \*\*Durum:\*\* Elektrik bağlantıları tamamlandı; ön limit switch'ler, arka sensör ve geri manevra düzeni \*\*karar aşamasındadır\*\* (`docs/karar\_kaydi.md` #24–#25). Simülasyon ve çizim yaparken aşağıdaki güncel düzeni baz alabilirsiniz.



\- \*\*Ana Referanslar:\*\* `GES\_Robotu\_Elektrik\_Elektronik\_Nihai\_Rapor.pdf` (52 sayfa, 88 kablo ve 18 GPIO pin haritası), `ges\_robotu\_elektrik.kicad\_sch` (KiCad şema), `ges\_smoke\_test.ino` (ESP32 test kodu), `ges\_simulasyon\_v2.m` (MATLAB).

\- \*\*Kenar Sensörleri \& Geri Manevra:\*\*

&#x20; - \*\*Ön sağ \& sol:\*\* 2× hafif IP67 uzun makaralı mikro limit switch (NO kontak, PC817 izolasyonlu, `0 = Güvenli / 1 = DUR`).

&#x20; - \*\*Arka:\*\* 1× Keyence LR-ZB250AN (NPN, PC817 izolasyonlu) — satır sonu geri adım / geri manevra güvenliği için.

&#x20; - \*\*Çıkarılanlar:\*\* Keyence LV-N12N / LV-S41 (LV-N11N ana ünite yok), CZ renk sensörleri ve Balluff.

\- \*\*Kontrol \& Bağlantı Özeti:\*\* 24 V (2× 12 V 7 Ah seri), F0 30 A + Q1 25/30 A DC kesici, FL-2 50 A/75 mV şönt + INA226 (`0.0015 Ω`), K1 (40 A) + K2 (MY4 ön dolumlu) E-Stop/Start mühürleme, 3× BTS7960B (3,3 V lojik, 1.5KE33A TVS), D4184 + 1N5408 valf, BNO055 (pusulasız IMU modu), 18 sinyal doğrudan ESP32-WROOM-32D'de (`MCP23017` yok).

\- \*\*CAD Kutuları \& Kablo Çıkışı:\*\* Pano \*\*`250×200×110 mm`\*\* (tercihen \*\*`150 mm`\*\*) IP65 ABS + yalnızca yan duvar PG rakorları; akü kutusu \*\*`190×150×120 mm`\*\*; pano dışı motor kabloları TTR `2×1,5 mm²`.

- `datasheet/`: Rev5 parçalarının veri sayfaları ve indirme listesi
