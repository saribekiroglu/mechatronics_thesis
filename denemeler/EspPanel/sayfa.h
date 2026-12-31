#pragma once
// Telefonda açılan sayfa. ESP32 bunu kendi belleğinden gönderir, internet gerekmez.
const char SAYFA[] PROGMEM = R"HTML(<!doctype html>
<html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>GES Robotu</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#fff;color:#111;font:17px/1.4 system-ui,Roboto,Arial,sans-serif}
main{max-width:480px;margin:0 auto;padding:18px 18px 130px}
#bag{font-size:14px;color:#555;margin:0}
#bag.yok{color:#b00020;font-weight:600}
h1{font-size:34px;line-height:1.15;margin:4px 0 2px}
#olay.kotu{color:#b00020;font-weight:600}
#olay{margin:0 0 16px;color:#555;font-size:15px;min-height:21px}
table{width:100%;border-collapse:collapse}
td{padding:12px 0;border-top:1px solid #ddd}
tr:last-child td{border-bottom:1px solid #ddd}
td+td{text-align:right;font-weight:600;font-variant-numeric:tabular-nums}
td.bos{color:#888;font-weight:400}
td.kotu{color:#b00020}
.alt{position:fixed;left:0;right:0;bottom:0;background:#fff;border-top:1px solid #ddd}
.alt div{max-width:480px;margin:0 auto;padding:12px 18px 18px;display:flex;gap:12px}
button{flex:1;height:64px;border:0;border-radius:4px;font:600 19px system-ui,Roboto,Arial,sans-serif;color:#fff}
#baslat{background:#1b7a34}#durdur{background:#c21f1f}
#baslat:disabled{background:#e6e6e6;color:#888}
button:focus-visible{outline:3px solid #111;outline-offset:2px}
</style></head><body><main>
<p id="bag" role="status">Bağlanıyor</p>
<h1 id="durum">—</h1>
<p id="olay"></p>
<table><tbody id="liste"></tbody></table>
</main>
<div class="alt"><div><button id="baslat" disabled>Başlat</button><button id="durdur">Durdur</button></div></div>
<script>
const $ = i => document.getElementById(i);
const sayi = (x, n) => x.toLocaleString('tr-TR', {minimumFractionDigits: n, maximumFractionDigits: n});
const sure = s => { const m = Math.floor(s / 60); return m ? m + ' dk ' + s % 60 + ' sn' : s + ' sn'; };
const SATIR = [
  ['Akü gerilimi', v => v.gerilim, x => sayi(x, 2) + ' V'],
  ['Akım',         v => v.akim,    x => sayi(x, 2) + ' A'],
  ['Güç',          v => v.guc,     x => sayi(x, 1) + ' W'],
  ['Harcanan enerji', v => v.enerji, x => sayi(x, 2) + ' Wh'],
  ['Sol kenar sensörü', v => v.kenar_sol, x => x ? 'Panel var' : 'Panel yok', x => !x],
  ['Sağ kenar sensörü', v => v.kenar_sag, x => x ? 'Panel var' : 'Panel yok', x => !x],
  ['Çalışma süresi', v => v.sure_s, sure],
];
$('liste').innerHTML = SATIR.map(s => '<tr><td>' + s[0] + '</td><td class="bos">—</td></tr>').join('');
const hucre = [...document.querySelectorAll('#liste td+td')];
let hata = 0, emin = 0, calisiyor = false, durUlasmadi = false;

async function iste(yol, sec) {
  const c = new AbortController(), t = setTimeout(() => c.abort(), 2000);
  try { const r = await fetch(yol, {cache: 'no-store', signal: c.signal, ...sec}); if (!r.ok) throw 0; return await r.json(); }
  finally { clearTimeout(t); }
}
function eminSil() { clearTimeout(emin); emin = 0; $('baslat').textContent = 'Başlat'; }
function ciz(v) {
  hata = 0; durUlasmadi = false; calisiyor = v.calisiyor;
  $('bag').textContent = 'ESP32 bağlı'; $('bag').className = '';
  $('durum').textContent = calisiyor ? 'Çalışıyor' : 'Duruyor';
  $('olay').textContent = v.olay; $('olay').className = '';
  $('baslat').disabled = calisiyor; if (calisiyor && emin) eminSil();
  SATIR.forEach((s, i) => { const x = s[1](v), yok = x === null;
    hucre[i].textContent = yok ? 'bağlı değil' : s[2](x);
    hucre[i].className = yok ? 'bos' : s[3] && s[3](x) ? 'kotu' : ''; });
}
function koptu() { // eski değer ekranda güncelmiş gibi kalmasın
  $('bag').textContent = 'ESP32 ile bağlantı yok'; $('bag').className = 'yok';
  $('durum').textContent = 'Bilinmiyor'; 
  $('olay').textContent = durUlasmadi ? 'Durdur komutu ulaşmadı. Acil stop butonuna basın.' : 'Telefon GES-Robotu ağına bağlı mı?';
  $('olay').className = durUlasmadi ? 'kotu' : '';
  $('baslat').disabled = true; eminSil();
  hucre.forEach(h => { h.textContent = '—'; h.className = 'bos'; });
}
async function dongu() {
  try { ciz(await iste('/veri')); } catch (e) { if (++hata >= 2) koptu(); }
  setTimeout(dongu, 700);
}
$('baslat').onclick = async () => {
  if (!emin) { $('baslat').textContent = 'Etraf boş mu? Tekrar bas'; emin = setTimeout(eminSil, 4000); return; }
  eminSil();
  try { ciz(await iste('/baslat', {method: 'POST'})); } catch (e) { $('olay').textContent = 'Başlat komutu ulaşmadı'; }
};
$('durdur').onclick = async () => {
  eminSil();
  for (let i = 0; i < 3; i++) try { return ciz(await iste('/durdur', {method: 'POST'})); } catch (e) {}
  durUlasmadi = true; koptu();
};
dongu();
</script></body></html>)HTML";
