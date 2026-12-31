# istasyon

Sahip: YTS. Su–pompa sistemi.

> **Şarj istasyonu projeden çıkarıldı (31.12.2026, karar #26).** Klasör adı eskiden kaldı, içinde artık yalnız su sistemi var. Akü robottan sökülüp 24 V kurşun-asit cihazla (28,8–29 V, en çok 1,75 A) şarj edilir. `Varil_Pompa_Haberlesme.xlsx` içindeki istasyon ESP32'si ve istasyon kaynağı seçenekleri artık geçersizdir.

- Su: 19 L damacana (prototip) + basınç şalterli 12 V diyafram pompa + şamandıra; robotta 24 V NC vana + 4 yassı fan nozul.
- `hidrolik_pano/` – damacananın yanındaki su panosu (Taslak A, 25.12.2026): `Hidrolik_Pano.pdf` devre şeması, yerleşim ve parça listesi; `hidrolik_pano_ciz.py` paftaları çizer. Tezgâhta denenmedi.
- `Varil_Pompa_Haberlesme.xlsx` – depo/pompa haberleşme ve güvenlik mantığı.
