# Datasheet'ler

PDF'leri indirmek için: `powershell -ExecutionPolicy Bypass -File elektrik\datasheet\indir.ps1`

| Parça | Robottaki yeri | Dosya | Belge |
|---|---|---|---|
| Keyence LR-ZB250AN | Ön kenar sensörü | `Keyence_LR-ZB250AN.pdf` | Keyence veri sayfası (satıcı sitesinden) |
| Keyence CZ-V21A, CZ-H35S, CZ-H32 | Kir tespiti (karar #13) | `Keyence_CZ-V20_serisi_katalog.pdf` | Keyence CZ-V20 serisi kataloğu, 2004 (satıcı kopyası) |
| ESP32-WROOM-32D | Ana denetleyici | `Espressif_ESP32-WROOM-32D.pdf` | Espressif |
| BTS7960B | Motor sürücü | `Infineon_BTS7960.pdf` | Infineon, Rev. 1.1 (2004) |
| BNO055 | IMU | `Bosch_BNO055.pdf` | Bosch, Rev. 1.8 |
| INA226 | Akım/gerilim ölçümü | `TI_INA226.pdf` | TI, SBOS547C |
| MCP23017 | I/O genişletici | `Microchip_MCP23017.pdf` | Microchip, DS20001952E (Farnell kopyası) |
| PC817 | Optokuplör | `Sharp_PC817X.pdf` | Sharp, D2-A03101EN (Digi-Key kopyası) |
| XL4015 | Buck dönüştürücü | `XLSEMI_XL4015.pdf` | XLSEMI, Rev. 1.5 (satıcı kopyası) |
| LR7843 (IRLR7843) | MOSFET | `Infineon_IRLR7843.pdf` | Infineon |
| 1N5408 | Diyot | `Vishay_1N5408.pdf` | Vishay, 88516 |

## PDF'i henüz eklenmeyenler

- **Keyence LV-S41, LV-N11N, LV-N12N (yedek kenar):** doğrudan PDF linki bulunamadı. Ürün sayfası: <https://www.keyence.com/products/sensor/laser/lv-n/models/lv-s41/>, kılavuz: <https://www.manualsdir.com/manuals/657909/keyence-lv-n10-series.html>
- **Motor:** model kesinleşmedi. Adaylardan NFP-5840-555-EN: <https://microdcmotors.com/?p=254338>

Modül kartlarının (BTS7960, XL4015, LR7843 kartı) kendi şemaları bu belgelerde yoktur; bunlar kart üzerindeki yongaların belgeleridir. Kartta farklı üreticinin eşdeğer parçası olabilir.
