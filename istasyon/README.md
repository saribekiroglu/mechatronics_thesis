# istasyon

Sahip: YTS. Sıra sonu şarj istasyonu ve su–pompa sistemi.

> **Rev5 notu:** Robot artık 2 × 12 V 7 Ah seri kuru akü (24 V) kullanıyor. Aşağıdaki 14,6 V LiFePO4 şarj değeri bu aküyle **uyumsuzdur, bağlanmamalı**; uygun şarj çözümü henüz seçilmedi (karar #12, #22). Robottaki vana da 24 V NC oldu.

- İstasyon: IR 38 kHz kodlu işaret, V kılavuz, fiziksel durdurucu, yaylı kontaklar (robot doğrulanmadan enerjisiz), 14,6 V CC/CV LiFePO4 şarj.
- Su: 19 L damacana (prototip) + basınç şalterli 12 V diyafram pompa + şamandıra; robotta NC vana + 4 yassı fan nozul.
- `hidrolik_pano/` – damacananın yanındaki su panosu (Taslak A, 25.12.2026): `Hidrolik_Pano.pdf` devre şeması, yerleşim ve parça listesi; `hidrolik_pano_ciz.py` paftaları çizer. Tezgâhta denenmedi.
- `Varil_Pompa_Haberlesme.xlsx` – depo/pompa haberleşme ve güvenlik mantığı.
