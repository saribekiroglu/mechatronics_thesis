# EspPanel

ESP32'deki gerçek değerleri telefonda gösteren tek sayfalık panel. Başlat ve Durdur düğmeleri var. İnternet, Firebase ve ek kütüphane gerekmez; sayfayı ESP32 kendisi açar. `uygulama/` klasöründeki Firebase uygulamasını değiştirmez.

**Deneme kodudur, motor sürmez.** Başlat yalnız kart üstündeki LED'i (GPIO2) yakar. Durdur düğmesi acil stop yerine geçmez; acil stop kablolu kalır.

**Durum (25.12.2026):** esp32 paketi 4.0.0 ile ESP32 Dev Module için derlendi, bellek alanına sığıyor. Başlat, Durdur ve kendiliğinden durma halleri bilgisayarda sahte sensörle denendi. Gerçek kartta henüz denenmedi.

## Kurulum

1. `secrets.example.h` dosyasını `secrets.h` adıyla kopyalayın, en az 8 karakterlik bir şifre yazın.
2. Arduino IDE'de `EspPanel.ino` dosyasını açın. Kart: **ESP32 Dev Module** (esp32 paketi 4.0.0). Yükleyin.
3. Telefonda **GES-Robotu** Wi-Fi ağına bağlanın. "İnternet yok" uyarısında bağlı kalın, gerekirse mobil veriyi kapatın.
4. Tarayıcıda `http://192.168.4.1` adresini açın.

## Bağlantılar

| Parça | ESP32 | Not |
|---|---|---|
| INA226 SDA / SCL | GPIO21 / GPIO22 | 3,3 V besleme. Takılınca kendiliğinden görünür |
| Şönt 50 A / 75 mV | INA226 IN+ / IN− | Kart üstündeki küçük şönt sökülmeli, yoksa akım yanlış çıkar |
| Sol / sağ kenar sensörü | GPIO34 / GPIO35 | PC817 üzerinden, harici 10 kΩ pull-up ile. Bağlayınca `KENAR_TAKILI = true` yapın |

Takılı olmayan sensör ekranda "bağlı değil" yazar. Pinler `elektrik/` raporundaki tabloyla aynıdır (31.12.2026'da değişti, bu hâliyle yeniden derlenmedi).

## Kendiliğinden durduğu haller

- Telefondan 3 saniye istek gelmezse (ekran kilitlenirse de durur).
- Kenar sensörleri takılıyken biri paneli görmezse.
- Kart yeniden başlarsa "Duruyor" durumunda açılır.
