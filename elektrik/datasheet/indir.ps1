# Datasheet PDF'lerini bu klasore indirir. Var olan dosyaya dokunmaz.
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36'
$list = @(
  @('TI_INA226.pdf', 'https://www.ti.com/lit/ds/symlink/ina226.pdf'),
  @('Espressif_ESP32-WROOM-32D.pdf', 'https://documentation.espressif.com/esp32-wroom-32d_esp32-wroom-32u_datasheet_en.pdf'),
  @('Infineon_BTS7960.pdf', 'https://www.infineon.com/dgdl/Infineon-BTS7960-DS-v01_01-en.pdf'),
  @('Bosch_BNO055.pdf', 'https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bno055-ds000.pdf'),
  @('Microchip_MCP23017.pdf', 'https://www.farnell.com/datasheets/4797368.pdf'),
  @('Sharp_PC817X.pdf', 'https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8886/PC817X.pdf'),
  @('XLSEMI_XL4015.pdf', 'https://hadex.cz/spec/m408b.pdf'),
  @('Infineon_IRLR7843.pdf', 'https://www.infineon.com/assets/row/public/documents/24/49/infineon-irlr7843-datasheet-en.pdf'),
  @('Vishay_1N5408.pdf', 'https://www.vishay.com/docs/88516/1n5400.pdf'),
  @('Keyence_LR-ZB250AN.pdf', 'https://www.eurosensor.com/img/pdf/keyence-lr-zb250an-2m-laser-sensor-pdf-34916.pdf'),
  @('Keyence_CZ-V20_serisi_katalog.pdf', 'https://357103.selcdn.ru/radioelementy/iblock/3e9/3e9406b7ce20183b26e82869fdc6b500/de8fd34f833425f0de069d6bb3059d95.pdf')
)
$fail = 0
foreach ($i in $list) {
  $out = Join-Path $here $i[0]
  if (Test-Path $out) { Write-Host "VAR    $($i[0])"; continue }
  $tmp = "$out.tmp"
  curl.exe -sSL --fail --max-time 90 -A $ua -o $tmp $i[1]
  $ok = $false
  if (($LASTEXITCODE -eq 0) -and (Test-Path $tmp)) {
    $s = [System.IO.File]::OpenRead($tmp)
    $b = New-Object byte[] 4
    [void]$s.Read($b, 0, 4)
    $s.Close()
    $ok = ([System.Text.Encoding]::ASCII.GetString($b) -eq '%PDF')
  }
  if ($ok) { Move-Item $tmp $out; Write-Host "INDI   $($i[0])" }
  else {
    if (Test-Path $tmp) { Remove-Item $tmp }
    $fail++
    Write-Host "OLMADI $($i[0])  ->  $($i[1])"
  }
}
Write-Host "Bitti. Inmeyen: $fail"
