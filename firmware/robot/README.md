# robot
Robot ana kartı (ESP32-WROOM-32D) yazılımı. Sahip: BBA.

## Rev5 iskeleti (güncel tasarım, 22.12.2026)

- [`ges_juri_iskelet/ges_juri_iskelet.ino`](ges_juri_iskelet/ges_juri_iskelet.ino): durum makinesi ve palet hız komutları (ileri, geri ve yerinde dönüş; karar #28) (Arduino-ESP32 3.x).
- [`ESP32_MIMARI_VE_AKIS.md`](ESP32_MIMARI_VE_AKIS.md): görev ayrımı, durum akışı, hata davranışı, dönüş geometrisi.

**Bu kod çalışan robot yazılımı değildir, iskelettir:**

- `readInputs()` ve `speedLoopsToDuty()` her zaman `false` döner. Motor EN, PWM ve vana kapalı kalır; robot hareket etmez.
- Donanım için derlenmedi, gerçek kart veya robotta denenmedi. Pin numaraları `elektrik/` nihai raporundaki tabloyla eşleştirildi (karar #24, 31.12.2026).
- **Enkoder bağlantısı şemada yok.** Motorlar enkoderli alınacak (karar #29), pinleri seçilmedi. Hız ve konum kontrolü enkoder olmadan tamamlanamaz.
- ESP32-WROOM-32D için yazıldı (karar #22). Önceki ESP32-S3 pin planı kullanılamaz.
- **`APPROACH = 0.28 m`, R = 0,50 m dönüş için kısa.** Gövdenin ön ucundan ileride en az 0,464 m gerekir: √((0,50 + 0,24)² + 0,358²) − 0,358 (yarı genişlik 0,24 m, ön uzantı 0,358 m, pay hariç). Değer bilerek değiştirilmedi. Kod, süpürülen alan onaylanmadan dönüşe izin vermez.
- Durum adları `docs/telemetri.md` içindeki `durum` değerlerinden farklıdır; eşleme yapılmadı.

Benzetim: [`../simulasyon/webots_rev5/`](../simulasyon/webots_rev5/)
