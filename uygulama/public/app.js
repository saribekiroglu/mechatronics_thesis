// GES Robotu – PWA. Veri yapısı: docs/telemetri.md
import { firebaseConfig } from './firebase-config.js';

const SDK = 'https://www.gstatic.com/firebasejs/10.12.2/';
const DAMACANA_L = 19;
const DURUM = {
  BEKLEMEDE: ['Beklemede', 'Göreve hazır'],
  TEMIZLIYOR: ['Temizliyor', 'Su açık, fırça dönüyor'],
  TIRMANIYOR: ['Tırmanıyor', 'Kuru şeritte yukarı çıkıyor'],
  DONUYOR: ['İstasyona dönüyor', 'Görev bitti veya enerji eşiği'],
  SARJ: ['Şarj oluyor', 'İstasyonda, kontaklar aktif'],
  HATA: ['Hata', 'Uyarılar sekmesine bakın'],
  ACIL_STOP: ['Acil durdurma', 'E-stop basılı'],
};
const $ = id => document.getElementById(id);

// ---------- sayfa geçişi ----------
document.querySelectorAll('nav.alt button').forEach(b => b.onclick = () => {
  document.querySelectorAll('nav.alt button').forEach(x => x.classList.toggle('aktif', x === b));
  document.querySelectorAll('.sayfa').forEach(s => s.classList.toggle('aktif', s.id === b.dataset.s));
});
if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});

// ---------- yardımcılar ----------
const sure = s => { s = Math.round(s || 0); const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60); return h ? `${h} sa ${m} dk` : `${m} dk`; };
const saat = ts => new Date(ts).toLocaleString('tr-TR', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' });
const gunKey = d => d.toLocaleDateString('sv-SE'); // yerel tarih, YYYY-AA-GG
const bugunKey = () => gunKey(new Date());
function barRenk(el, yuzde) { el.style.width = Math.max(0, Math.min(100, yuzde)) + '%'; el.className = yuzde < 20 ? 'dusuk' : yuzde < 40 ? 'orta-seviye' : ''; }

// ---------- istasyon ----------
// 2 x 12 V 7 Ah seri kuru akü; sınırlar akü etiketinden teyit edilmeli (döngülü kullanım: 14,4-15,0 V / akü, en çok 2,1 A)
const SINIR = { v: 30.0, a: 2.1 };
const IST_DURUM = {
  BOS: ['Boş', 'Robot sahada, kontaklar enerjisiz'],
  YANASIYOR: ['Robot yanaşıyor', 'Kontaklar enerjisiz'],
  DOGRULANIYOR: ['Doğrulanıyor', 'Sinyal kontağı ve sensör bekleniyor'],
  SARJ: ['Şarj ediyor', ''],
  DOLU: ['Şarj bitti', 'Röle açıldı, robot çıkabilir'],
  HATA: ['Hata', 'Röle açık, Uyarılar sekmesine bakın'],
};
const ASAMA = { SABIT_AKIM: '1. aşama: sabit akım', SABIT_GERILIM: '2. aşama: sabit gerilim', KORUMA: '3. aşama: koruma gerilimi' };
const sayi = (x, n) => x == null ? '—' : Number(x).toLocaleString('tr-TR', { minimumFractionDigits: n, maximumFractionDigits: n });
let sonIst = null;

function cizIstasyon(i) {
  if (!i) return;
  sonIst = i;
  const eski = (Date.now() - i.ts) / 1000 > 10;
  const [ad, alt] = IST_DURUM[i.durum] || [i.durum, ''];
  $('istDurum').textContent = eski ? 'Güncel veri yok' : ad;
  $('istAlt').textContent = eski ? `Son bilinen durum: ${ad}, ${sure((Date.now() - i.ts) / 1000)} önce` : (i.durum === 'SARJ' ? ASAMA[i.asama] || '' : alt);
  $('istV').textContent = sayi(i.sarj_v, 1);
  $('istA').textContent = sayi(i.sarj_a, 2);
  const sinir = (id, asti, metin) => { $(id).textContent = asti ? 'Sınır aşıldı!' : metin; $(id).className = asti ? 'sinir' : 'muted'; };
  sinir('istVAlt', i.sarj_v > SINIR.v, 'Üst sınır 30,0 V');
  sinir('istAAlt', i.sarj_a > SINIR.a, 'Üst sınır 2,1 A');
  $('istSure').textContent = i.sarj_s == null ? '—' : sure(i.sarj_s);
  $('istAh').textContent = i.sarj_ah == null ? '—' : sayi(i.sarj_ah, 1) + ' Ah';
  $('istKalan').textContent = i.kalan_s == null ? '—' : sure(i.kalan_s);
  $('istAdim').innerHTML = [['Sinyal kontağı', i.kontak, 'Temas var', 'Temas yok'], ['Yerleşme sensörü', i.sensor, 'Robot yerinde', 'Robot yok'],
    ['Şarj rölesi', i.role, 'Akım veriliyor', 'Akım yok']]
    .map(([a, d, e, h]) => `<li class="${d ? 'tamam' : ''}"><span>${a}</span><b>${d ? e : h}</b></li>`).join('');
  $('istKutu').textContent = i.kutu_c == null ? '—' : sayi(i.kutu_c, 0) + ' °C';
  const sinyal = ts => ts == null ? '—' : Date.now() - ts < 3000 ? 'Var' : `${Math.round((Date.now() - ts) / 1000)} sn önce`;
  $('istRobot').textContent = sinyal(i.robot_ts);
  $('istDepo').textContent = sinyal(i.depo_ts);
}
setInterval(() => cizIstasyon(sonIst), 5000); // veri kesilirse ekranda eski değer güncel görünmesin

function cizSarjEgrisi(kayit) {
  const k = Object.values(kayit || {}).sort((a, b) => a.ts - b.ts);
  if (k.length < 2) { $('istGrafik').innerHTML = '<p class="muted">Şarj başlayınca çizilir.</p>'; return; }
  const W = 320, H = 150, sol = 26, sag = 24, ust = 8, alt = 20, t0 = k[0].ts, t1 = k[k.length - 1].ts || t0 + 1;
  const x = t => sol + (t - t0) / Math.max(1, t1 - t0) * (W - sol - sag);
  const y = (d, a, b) => ust + (1 - (Math.min(b, Math.max(a, d)) - a) / (b - a)) * (H - ust - alt);
  const yol = (al, a, b) => k.map((p, n) => `${n ? 'L' : 'M'}${x(p.ts).toFixed(1)} ${y(al(p), a, b).toFixed(1)}`).join('');
  const izgara = [0, .5, 1].map(o => { const yy = ust + (1 - o) * (H - ust - alt);
    return `<path d="M${sol} ${yy}H${W - sag}" stroke="var(--cizgi)"/><text x="${sol - 4}" y="${yy + 4}" text-anchor="end">${24 + o * 6}</text><text x="${W - sag + 4}" y="${yy + 4}">${o * 2}</text>`; }).join('');
  $('istGrafik').innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Şarj gerilimi ve akımının zamana göre eğrisi">${izgara}
    <path d="${yol(p => p.v, 24, 30)}" fill="none" stroke="var(--mavi)" stroke-width="2"/><path d="${yol(p => p.a, 0, 2)}" fill="none" stroke="var(--sari)" stroke-width="2"/>
    <text x="${sol}" y="${H - 4}">0</text><text x="${W - sag}" y="${H - 4}" text-anchor="end">${sure((t1 - t0) / 1000)}</text></svg>`;
}

// ---------- çiziciler ----------
function cizCanli(c) {
  if (!c) return;
  const [ad, alt] = DURUM[c.durum] || [c.durum, ''];
  $('durum').textContent = ad;
  $('durumAlt').textContent = `${alt}${c.sira != null ? ` · Sıra ${c.sira}, ${c.konum_m?.toFixed(1)} m` : ''}`;
  $('bat').textContent = Math.round(c.batarya_yuzde);
  barRenk($('batBar'), c.batarya_yuzde);
  $('istYuzde').textContent = '%' + Math.round(c.batarya_yuzde);
  barRenk($('istBar'), c.batarya_yuzde);
  $('batAlt').textContent = `${c.batarya_v?.toFixed(1)} V · ${c.akim_a?.toFixed(1)} A · ${c.sicaklik_bat?.toFixed(0)} °C`;
  $('su').textContent = c.su_litre?.toFixed(1);
  barRenk($('suBar'), c.su_litre / DAMACANA_L * 100);
  $('suAlt').textContent = c.su_dk_kaldi != null ? `≈${Math.round(c.su_dk_kaldi)} dk yeter` : '—';
  $('kirOn').textContent = c.kir_on ?? '—';
  $('kirArka').textContent = c.kir_arka ?? '—';
  const yas = (Date.now() - c.ts) / 1000;
  baglanti(yas < 10 ? 'ok' : 'kotu', yas < 10 ? 'Canlı' : `Son veri ${sure(yas)} önce`);
}
function cizGunluk(g) {
  const b = g?.[bugunKey()] || {};
  $('bugunSure').textContent = sure(b.sure_s);
  $('bugunAlan').textContent = `${Math.round(b.alan_m2 || 0)} m²`;
  $('bugunSu').textContent = `${(b.su_l || 0).toFixed(1)} L`;
  const gunler = [...Array(7)].map((_, i) => gunKey(new Date(Date.now() - (6 - i) * 864e5)));
  const maks = Math.max(1, ...gunler.map(k => g?.[k]?.alan_m2 || 0));
  $('grafik').innerHTML = gunler.map(k => { const v = g?.[k]?.alan_m2 || 0;
    return `<div><b style="height:${v / maks * 110}px"></b>${k.slice(8)}.${k.slice(5, 7)}<br>${Math.round(v)}</div>`; }).join('');
}
function cizGorevler(gs) {
  const l = Object.values(gs || {}).sort((a, b) => b.bas - a.bas).slice(0, 10);
  $('gorevListe').innerHTML = l.map(g => `<div class="kart"><div class="satir"><b>${saat(g.bas)}</b><span class="muted">${sure(g.sure_s)}</span></div>
    <div class="muted">${Math.round(g.alan_m2)} m² · ${g.su_l.toFixed(1)} L su · ${Math.round(g.enerji_wh)} Wh · bitiş: ${g.bitis_nedeni}</div></div>`).join('')
    || '<p class="muted">Henüz görev yok.</p>';
}
function cizBakim(bk) {
  $('bakimListe').innerHTML = Object.entries(bk || {}).map(([k, p]) => {
    const y = Math.min(100, p.sayac / p.esik * 100), kalan = Math.max(0, p.esik - p.sayac);
    return `<div class="kart"><div class="satir"><b>${p.ad}</b><button class="btn" data-parca="${k}">Değiştirildi</button></div>
      <div class="bar"><i style="width:${y}%" class="${y > 90 ? 'dusuk' : y > 70 ? 'orta-seviye' : ''}"></i></div>
      <div class="muted">${p.sayac.toFixed(1)} / ${p.esik} ${p.birim} · ≈${kalan.toFixed(0)} ${p.birim} kaldı${p.not ? ' · ' + p.not : ''}</div></div>`;
  }).join('');
  document.querySelectorAll('[data-parca]').forEach(b => b.onclick = () => {
    if (b.dataset.emin) return veri.sifirla(b.dataset.parca);
    b.dataset.emin = '1'; b.textContent = 'Sıfırlansın mı?'; // ikinci dokunuşta sıfırlar
    setTimeout(() => { delete b.dataset.emin; b.textContent = 'Değiştirildi'; }, 4000);
  });
}
function cizUyarilar(u) {
  const l = Object.values(u || {}).sort((a, b) => b.ts - a.ts).slice(0, 30);
  const yeni = l.filter(x => Date.now() - x.ts < 864e5 && x.seviye !== 'bilgi');
  $('uyariSayi').hidden = !yeni.length; $('uyariSayi').textContent = yeni.length;
  $('uyariListe').innerHTML = l.map(x => `<div class="kart"><div class="satir"><span class="seviye ${x.seviye}">${x.seviye.toUpperCase()}</span><span class="muted">${saat(x.ts)}</span></div><div>${x.mesaj}</div></div>`).join('')
    || '<p class="muted">Uyarı yok.</p>';
  const son = yeni[0];
  $('sonUyari').hidden = !son; if (son) $('sonUyari').innerHTML = `<div class="etiket">Son uyarı · ${saat(son.ts)}</div>${son.mesaj}`;
}
function baglanti(d, t) { $('baglanti').className = 'dot ' + d; $('baglantiYazi').textContent = t; }

// ---------- veri katmanı ----------
let veri;
if (!firebaseConfig.databaseURL) {
  veri = demoVeri();
  $('modEtiket').hidden = false;
} else {
  veri = await firebaseVeri();
}

async function firebaseVeri() {
  const { initializeApp } = await import(SDK + 'firebase-app.js');
  const { getAuth, onAuthStateChanged, signInWithEmailAndPassword } = await import(SDK + 'firebase-auth.js');
  const { getDatabase, ref, onValue, query, limitToLast, update } = await import(SDK + 'firebase-database.js');
  const app = initializeApp(firebaseConfig), auth = getAuth(app), db = getDatabase(app);
  onAuthStateChanged(auth, u => {
    if (!u) { $('giris').showModal(); return; }
    $('giris').close();
    onValue(ref(db, 'canli'), s => cizCanli(s.val()));
    onValue(query(ref(db, 'gunluk'), limitToLast(7)), s => cizGunluk(s.val()));
    onValue(query(ref(db, 'gorevler'), limitToLast(10)), s => cizGorevler(s.val()));
    onValue(ref(db, 'istasyon'), s => cizIstasyon(s.val()));
    onValue(query(ref(db, 'istasyon_gecmis'), limitToLast(480)), s => cizSarjEgrisi(s.val()));
    onValue(ref(db, 'bakim'), s => cizBakim(s.val()));
    onValue(query(ref(db, 'uyarilar'), limitToLast(30)), s => cizUyarilar(s.val()));
    onValue(ref(db, '.info/connected'), s => { if (!s.val()) baglanti('kotu', 'Bağlantı yok'); });
  });
  $('girisForm').onsubmit = async e => {
    e.preventDefault();
    try { await signInWithEmailAndPassword(auth, $('eposta').value, $('sifre').value); }
    catch (err) { $('girisHata').textContent = 'Giriş başarısız: ' + err.code; }
  };
  return { sifirla: p => update(ref(db, 'bakim/' + p), { sayac: 0, son_degisim: Date.now() }) };
}

function demoVeri() {
  const s = {
    canli: { durum: 'TEMIZLIYOR', batarya_yuzde: 78, batarya_v: 25.1, akim_a: 3.4, su_litre: 14.2, su_dk_kaldi: 9, sira: 1, konum_m: 6.4, kir_on: 412, kir_arka: 688, sicaklik_bat: 31, ts: Date.now() },
    gunluk: {}, gorevler: {},
    bakim: {
      firca: { ad: 'Rulo fırça', sayac: 61.5, esik: 100, birim: 'saat', not: 'akım trendi: −%6' },
      palet: { ad: 'Palet kayışları', sayac: 12.4, esik: 50, birim: 'km' },
      surus_motor: { ad: 'Sürüş motorları', sayac: 74, esik: 500, birim: 'saat' },
      pompa: { ad: 'Pompa', sayac: 38, esik: 300, birim: 'saat' },
      nozul: { ad: 'Nozul ve süzgeç temizliği', sayac: 18, esik: 20, birim: 'saat' },
      batarya: { ad: 'Batarya', sayac: 46, esik: 2000, birim: 'döngü', not: 'LiFePO4 eşiği, kuru akü için güncellenecek' },
    },
    uyarilar: {
      a: { ts: Date.now() - 35 * 60e3, seviye: 'uyari', mesaj: 'Damacanada su %25’in altına indi.' },
      b: { ts: Date.now() - 3 * 3600e3, seviye: 'bilgi', mesaj: 'Görev tamamlandı, istasyona dönüldü.' },
      c: { ts: Date.now() - 26 * 3600e3, seviye: 'kritik', mesaj: 'Sağ ön kenar sensörü: kenar algılandı, robot durdu.' },
    },
  };
  for (let i = 0; i < 7; i++) {
    const d = gunKey(new Date(Date.now() - i * 864e5));
    s.gunluk[d] = { sure_s: 3600 + Math.random() * 4000, alan_m2: 120 + Math.random() * 160, su_l: 30 + Math.random() * 40 };
    s.gorevler['g' + i] = { bas: Date.now() - i * 864e5 - 4 * 3600e3, sure_s: s.gunluk[d].sure_s, alan_m2: s.gunluk[d].alan_m2, su_l: s.gunluk[d].su_l, enerji_wh: 80 + Math.random() * 60, bitis_nedeni: i % 3 ? 'görev bitti' : 'su bitti' };
  }
  const ciz = () => { cizCanli(s.canli); cizGunluk(s.gunluk); cizGorevler(s.gorevler); cizBakim(s.bakim); cizUyarilar(s.uyarilar); };
  // Hızlandırılmış istasyon benzetimi: 1 s = 5 dk
  const ist = { durum: 'SARJ', kutu_c: 29 }; let egri = {}, faz = 0, t = 0, ah = 0;
  const SURE = { SARJ: 54, DOLU: 8, BOS: 14, YANASIYOR: 4, DOGRULANIYOR: 4 }, SIRA = ['SARJ', 'DOLU', 'BOS', 'YANASIYOR', 'DOGRULANIYOR'];
  function istasyonAdim() {
    const c = s.canli, simdi = Date.now();
    if (t >= SURE[SIRA[faz]]) { faz = (faz + 1) % SIRA.length; t = 0; if (SIRA[faz] === 'SARJ') { egri = {}; ah = 0; } }
    const d = ist.durum = SIRA[faz], dk = t * 5, sarj = d === 'SARJ', yerinde = sarj || d === 'DOLU';
    if (sarj) {
      const cc = dk < 110; // önce sabit akım, sonra 28,8 V'ta azalan akım
      ist.asama = cc ? 'SABIT_AKIM' : 'SABIT_GERILIM';
      ist.sarj_v = cc ? 25.6 + 3.2 * Math.pow(dk / 110, 1.4) : 28.8;
      ist.sarj_a = cc ? 1.5 : 1.5 * Math.exp(-(dk - 110) / 60);
      ah += ist.sarj_a * 5 / 60;
      c.batarya_yuzde = Math.min(100, 45 + 55 * ah / 4.15);
      ist.sarj_s = dk * 60; ist.sarj_ah = ah; ist.kalan_s = (SURE.SARJ * 5 - dk) * 60;
      egri[t] = { ts: dk * 60000, v: ist.sarj_v, a: ist.sarj_a };
    } else { ist.sarj_v = 0; ist.sarj_a = 0; ist.kalan_s = null; if (d === 'DOLU') c.batarya_yuzde = 100; else if (d !== 'DOLU') { ist.sarj_s = null; ist.sarj_ah = null; } }
    ist.kontak = yerinde || d === 'DOGRULANIYOR'; ist.sensor = yerinde || (d === 'DOGRULANIYOR' && t >= 2); ist.role = sarj;
    ist.kutu_c = 28 + (sarj ? 5 * ist.sarj_a : 0); ist.ts = ist.robot_ts = ist.depo_ts = simdi; t++;
    if (d === 'BOS') c.batarya_yuzde = Math.max(45, 100 - t * 4);
    c.durum = yerinde ? 'SARJ' : d === 'BOS' ? 'TEMIZLIYOR' : 'DONUYOR';
    c.batarya_v = sarj ? ist.sarj_v : 24.2 + c.batarya_yuzde / 100 * 1.4;
    cizIstasyon(ist); cizSarjEgrisi(egri);
  }
  $('istDemo').hidden = false;
  for (let n = 0; n < 26; n++) istasyonAdim(); // ekran şarjın ortasında açılsın
  setInterval(() => { // sahte canlı veri
    const c = s.canli; c.ts = Date.now(); istasyonAdim();
    if (c.durum !== 'TEMIZLIYOR') { c.akim_a = c.durum === 'SARJ' ? -ist.sarj_a : 1.5; cizCanli(c); return; }
    c.konum_m = (c.konum_m + 0.15) % 24; c.su_litre = Math.max(0, c.su_litre - 0.025); c.su_dk_kaldi = c.su_litre / 1.5;
    c.akim_a = 1.5 + Math.random() * 0.4; c.kir_arka = 660 + Math.round(Math.random() * 40);
    const g = s.gunluk[bugunKey()]; g.sure_s += 1; g.alan_m2 += 0.054; g.su_l += 0.025;
    cizCanli(c); cizGunluk(s.gunluk);
  }, 1000);
  ciz();
  return { sifirla: p => { s.bakim[p].sayac = 0; cizBakim(s.bakim); } };
}
