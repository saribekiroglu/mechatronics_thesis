# Rev5 Webots benzetimi

**Güncel tasarımın (Rev5, 22.12.2026) benzetimi.** Rev5 geometrisinin (600 × 480 × 190 mm, 12,14 kg, 15°) basitleştirilmiş modeli. Python kontrolcüsü ESP32 yazılımı değildir.

> Benzetim yalnız ileri sürüş ve R = 0,50 m yay dönüş içerir. Geri gitme ve yerinde dönüş artık serbest (karar #28), burada denenmedi.

## Ne gösteriyor, ne göstermiyor?

Webots R2027a, 24.12.2026:

| Sahne | Tür | Sonuç |
|---|---|---|
| `ges_rev5_15deg_12_14kg` | Kinematik | 3 satırı tamamladı (150,3 s) |
| `test_tirmanma_10kg`, `_12kg`, `_12_14kg`, `_13kg` | Fizik, düz tırmanma | Tamamlandı |
| `test_kenar_durusu`, `test_acil_durus`, `test_pompa_iletisim` | Kinematik | Beklenen `ACIL_DURUS` |
| `test_islak_yuzey` (μ = 0,4) | Fizik, rota | **Başarısız:** `ACIL_DURUS`, konum hatası ≈1,36 m |
| `deneysel_fizik_rota_12_14kg` (μ = 0,6) | Fizik, rota | **Başarısız:** `ACIL_DURUS`, konum hatası ≈1,36 m |

- **Tam rota yalnız kinematik sahnede tamamlanıyor.** O sahnede kayma, kuvvet ve tork yoktur.
- İki fizikli rota denemesi de dönüş sırasında `ODOMETRY_FOOTPRINT_LIMIT` ile duruyor. Robotun bu rotayı gerçekte izleyebileceği gösterilmiş değildir.
- `run_tests.py` bu iki sahneyi `DIAGNOSTIC_NOT_A_VALIDATION` olarak yazar ve başarısız saymaz. "8 test geçti" çıktısı bunları kapsamaz.
- `ges_15deg_12kg` ve `deneysel_fizik_rota_12kg` test listesinde değildir.
- Üç satır arası 1 m, fırça 0,45 m: panelin tamamı temizlenmez.

Diğer model sınırları: [`MODEL_SINIRLARI.md`](MODEL_SINIRLARI.md)

## Çalıştırma

1. **Önce Python yolunu düzelt.** `controllers/ges_robot/runtime.ini` ve `controllers/ges_supervisor/runtime.ini` içindeki `COMMAND` satırı BBA'nın bilgisayarındaki bir Python'u gösterir. Kendi Python 3.10+ yolunu yaz, bu değişikliği commit etme.
2. Webots ile `worlds/ges_rev5_15deg_12_14kg.wbt` dosyasını aç ve **Run** düğmesine bas.
3. Testler (`logs/` klasörünü kendisi açar):

```
python tools/run_tests.py --webots "<webots.exe yolu>"
```

`logs/`, `__pycache__/` ve `.wbproj` dosyaları git'e girmez. Dünyalar `config.json` değerlerinden `python tools/build_worlds.py` ile yeniden üretilir.
