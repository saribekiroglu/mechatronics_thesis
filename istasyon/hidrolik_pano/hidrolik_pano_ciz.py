# Hidrolik pano paftalarını (A3, 2 sayfa) çizer: python hidrolik_pano_ciz.py
import math, os
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as H
for d in ('/usr/share/fonts/truetype/liberation/', 'C:/Windows/Fonts/'):
    a = [(d+'LiberationSans-Regular.ttf', d+'LiberationSans-Bold.ttf'), (d+'arial.ttf', d+'arialbd.ttf')]
    for r, b in a:
        if os.path.exists(r): pdfmetrics.registerFont(TTFont('R', r)); pdfmetrics.registerFont(TTFont('B', b))
INK, GRI, EMIS, YB, AB, AK = H('#1a1a1a'), H('#666666'), H('#17609E'), H('#B3261E'), H('#1B7A34'), H('#F3F3F1')
c = canvas.Canvas(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Hidrolik_Pano.pdf'), pagesize=(420*mm, 297*mm))
c.setTitle('Hidrolik pano')
def renk(k=INK, w=.35, dash=None):
    c.setStrokeColor(k); c.setLineWidth(w*mm); c.setDash([d*mm for d in dash] if dash else [])
def L(*p, k=INK, w=.35, dash=None):
    renk(k, w, dash); q = c.beginPath(); q.moveTo(p[0]*mm, p[1]*mm)
    for i in range(2, len(p), 2): q.lineTo(p[i]*mm, p[i+1]*mm)
    c.drawPath(q)
def R(x, y, w, h, k=INK, lw=.35, f=None, dash=None, r=0):
    renk(k, lw, dash)
    if f: c.setFillColor(f)
    (c.roundRect(x*mm, y*mm, w*mm, h*mm, r*mm, fill=bool(f)) if r else c.rect(x*mm, y*mm, w*mm, h*mm, fill=bool(f)))
def C(x, y, r, k=INK, lw=.35, f=H('#ffffff')):
    renk(k, lw)
    if f: c.setFillColor(f)
    c.circle(x*mm, y*mm, r*mm, fill=bool(f))
def P(pts, k=INK, lw=.35, f=None):
    renk(k, lw); q = c.beginPath(); q.moveTo(pts[0][0]*mm, pts[0][1]*mm)
    for a, b in pts[1:]: q.lineTo(a*mm, b*mm)
    q.close()
    if f: c.setFillColor(f)
    c.drawPath(q, fill=bool(f))
def T(x, y, s, b=3, f='R', a='l', k=INK):
    c.setFillColor(k); c.setFont(f, b*mm/.72)
    {'l': c.drawString, 'c': c.drawCentredString, 'r': c.drawRightString}[a](x*mm, y*mm, s)
def gen(s, b, f='R'): return pdfmetrics.stringWidth(s, f, b*mm/.72)/mm
def ok(x, y, yon, k=INK, s=1.6):
    dx, dy = {'r': (1, 0), 'l': (-1, 0), 'u': (0, 1), 'd': (0, -1)}[yon]
    P([(x, y), (x-dx*s*1.6-dy*s*.6, y-dy*s*1.6-dx*s*.6), (x-dx*s*1.6+dy*s*.6, y-dy*s*1.6+dx*s*.6)], k, .1, k)
def tablo(x, y, ws, rows, h=5.6, b=2.5, bas=True):
    for i, r in enumerate(rows):
        yy = y-(i+1)*h
        if i == 0 and bas: R(x, yy, sum(ws), h, INK, .2, AK)
        xx = x
        for w, s in zip(ws, r):
            f = 'B' if (i == 0 and bas) or xx == x else 'R'
            if gen(s, b, f) > w-2: print('TASMA', s, round(gen(s, b, f)-w+2, 1))
            T(xx+1.2, yy+h/2-b*.36, s, b, f, k=YB if s.startswith('DEĞİŞTİ') else INK); xx += w
        L(x, yy, x+sum(ws), yy, w=.12, k=GRI)
    R(x, y-len(rows)*h, sum(ws), len(rows)*h, INK, .25)
def cerceve(ad, no, olcek):
    R(8, 8, 404, 281, INK, .6)
    x, y = 262, 8
    R(x, y, 150, 30, INK, .5); L(x, y+10, x+150, y+10, w=.25); L(x, y+20, x+150, y+20, w=.25)
    for q in (50, 100): L(x+q, y, x+q, y+10, w=.25)
    T(x+3, y+23, 'GES panel temizleme robotu', 3.4, 'B'); T(x+3, y+13, ad, 3.4, 'B')
    T(x+3, y+3.2, 'Tarih: 25.12.2026', 2.8); T(x+53, y+3.2, 'Ölçek: '+olcek, 2.8); T(x+103, y+3.2, 'Pafta '+no+' / Taslak A', 2.8)

# ------------------------------------------------ PAFTA 1
cerceve('Hidrolik pano: devre şeması', '1/2', 'yok')
Y = 205
R(70, 150, 258, 118, GRI, .3, None, (4, 2)); T(73, 262.5, 'PANO (panelin altında, damacananın yanında)', 3.2, 'B', k=GRI)
R(348, 150, 60, 118, GRI, .3, None, (4, 2)); T(351, 262.5, 'ROBOT', 3.2, 'B', k=GRI)
# hatlar
L(42, 172, 42, Y, 82, Y, k=EMIS, w=.8)
L(94, Y, 109, Y, k=EMIS, w=.8)
L(121, Y, 232, Y, k=YB, w=.8)
L(250, Y, 364, Y, k=AB, w=.8); L(376, Y, 394, Y, k=AB, w=.8)
# damacana
R(20, 152, 40, 38, INK, .4); L(20, 180, 60, 180, k=EMIS, w=.3)
for i in range(4): L(24+i*9, 176-i%2*3, 29+i*9, 176-i%2*3, k=EMIS, w=.2)
T(40, 156, 'Damacana 19 L', 2.8, 'B', 'c')
C(30, 170, 2.2, INK, .3); L(30, 172.2, 30, 196, w=.25); T(29, 201.5, 'LS1', 3.1, 'B', 'c'); T(29, 197.7, 'şamandıra', 2.5, a='c')
def elmas(x, y, s=6): P([(x-s, y), (x, y+s), (x+s, y), (x, y-s)], f=H('#ffffff')); L(x, y+s, x, y-s, w=.25, dash=(1, .8))
def etiket(x, y, ad, alt, alt2=None):
    T(x, y, ad, 3.1, 'B', 'c'); T(x, y-3.8, alt, 2.5, a='c')
    if alt2: T(x, y-7.2, alt2, 2.5, a='c')
def mano(x, y, ad, alt):
    C(x, y, 5.5); L(x-3, y-2.6, x+2.6, y+2.8, w=.3); ok(x+3, y+3.2, 'u', s=1.1)
    T(x, y+11, ad, 3.1, 'B', 'c'); T(x, y+7.2, alt, 2.5, a='c')
elmas(88, Y); etiket(88, Y-11, 'F1', 'süzgeç', '50 mesh')
C(115, Y, 6); P([(121, Y), (116.5, Y+2.8), (116.5, Y-2.8)], f=INK); etiket(115, Y-11, 'P1', 'pompa', '3,6 L/dk')
L(115, Y+6, 115, Y+13); C(115, Y+17, 4); T(115, Y+15.9, 'M', 3, 'B', 'c'); T(115, Y+23, '12 V', 2.5, a='c')
# emniyet ventili
L(139, Y, 139, Y-9, k=YB, w=.8); C(139, Y, .9, YB, .2, YB); R(134.5, Y-18, 9, 9, f=H('#ffffff')); L(141.5, Y-9, 141.5, Y-16.5, w=.3); ok(141.5, Y-17.5, 'd', s=1.1)
L(134.5, Y-13.5, *sum(([132.8-i*1.1, Y-13.5+(1.3 if i % 2 else -1.3)] for i in range(4)), []), w=.25)
L(139, Y-18, 139, 158, 60, 158, k=EMIS, w=.4, dash=(2, 1.2)); ok(60.5, 158, 'l', EMIS)
T(145.5, Y-12, 'RV1', 3.1, 'B'); T(145.5, Y-15.8, 'emniyet, 6 bar', 2.5); T(98, 160, 'dönüş, damacanaya', 2.5, a='c', k=EMIS)
# çek valf
C(161, Y, 2.2); L(162.3, Y+4.4, 157.9, Y, 162.3, Y-4.4, w=.4) ; etiket(161, Y+9.5, 'CV1', 'çek valf')
# genleşme tankı
L(184, Y, 184, Y+12, k=YB, w=.8); C(184, Y, .9, YB, .2, YB); R(178.5, Y+12, 11, 20, f=H('#ffffff'), r=5.4); L(178.5, Y+22, 189.5, Y+22, w=.3)
P([(184, Y+24.5), (182.4, Y+27.6), (185.6, Y+27.6)], lw=.25); T(192, Y+25, 'AC1', 3.1, 'B'); T(192, Y+21.2, 'genleşme tankı', 2.5); T(192, Y+17.8, '0,75-2 L', 2.5)
L(212, Y, 212, Y+6.5, k=YB, w=.8); C(212, Y, .9, YB, .2, YB)
C(212, Y+8+4, 5.5); L(209, Y+9.4, 214.6, Y+14.8, w=.3); ok(215, Y+15.2, 'u', s=1.1); T(219.5, Y+12.6, 'PG1', 3.1, 'B'); T(219.5, Y+8.8, '0-10 bar', 2.5)
elmas(226, Y); etiket(223, Y-11, 'F2', 'Y filtre', '100 mesh')
# basınç düşürücü
R(237, Y-5.5, 11, 11, f=H('#ffffff')); L(232, Y, 237, Y, k=YB, w=.8); L(248, Y, 252, Y, k=AB, w=.8); L(238.5, Y, 246, Y, w=.35); ok(247, Y, 'r', s=1.2)
L(252, Y, 252, Y-9, 242.5, Y-9, 242.5, Y-5.5, w=.25, dash=(1, .8)); L(242.5, Y+5.5, *sum(([242.5+(1.5 if i % 2 else -1.5), Y+6.6+i*1.1] for i in range(4)), []), w=.25); L(239.5, Y+6, 246, Y+12, w=.25); ok(246.3, Y+12.3, 'u', s=1)
etiket(246, Y-15, 'PR1', 'basınç düşürücü', 'çıkış 1,8 bar')
L(260, Y, 260, Y+20, k=AB, w=.8); C(260, Y, .9, AB, .2, AB); C(260, Y+25.5, 5.5); L(257, Y+22.9, 262.6, Y+28.3, w=.3); ok(263, Y+28.7, 'u', s=1.1); T(260, Y+37, 'PG2', 3.1, 'B', 'c'); T(260, Y+33.2, '0-4 bar', 2.5, a='c')
C(273, Y, 5); T(273, Y-1.1, 'Q', 3, 'B', 'c'); etiket(273, Y-11, 'FT1', 'akış', 'sensörü')
L(287, Y, 287, Y+9, k=AB, w=.8); C(287, Y, .9, AB, .2, AB); C(287, Y+14, 5); T(287, Y+12.9, 'P', 3, 'B', 'c'); T(287, Y+25, 'PT1', 3.1, 'B', 'c'); T(287, Y+21.2, 'basınç sensörü', 2.5, a='c')
def kuresel(x, y, dik=False):
    if dik: P([(x-2.6, y+4), (x+2.6, y+4), (x-2.6, y-4), (x+2.6, y-4)], f=H('#ffffff'))
    else: P([(x-4, y+2.6), (x-4, y-2.6), (x+4, y+2.6), (x+4, y-2.6)], f=H('#ffffff')); L(x, y, x, y+4.5); L(x-2, y+4.5, x+2, y+4.5)
L(296, Y, 296, Y-10, k=AB, w=.8); C(296, Y, .9, AB, .2, AB); kuresel(296, Y-14, True); L(296, Y-18, 296, Y-25, k=AB, w=.4); ok(296, Y-26, 'd', AB); T(300, Y-13, 'BV2', 3.1, 'B'); T(300, Y-16.8, 'tahliye', 2.5)
kuresel(308, Y); etiket(308, Y+12, 'BV1', 'elle kapama')
P([(319, Y+2.6), (322, Y), (319, Y-2.6)]); P([(326, Y+2.6), (323, Y), (326, Y-2.6)]) ; T(322.5, Y-7.5, 'QC1', 3.1, 'B', 'c')
T(338, Y+3, 'hortum', 2.5, a='c'); T(338, Y-5, '1/2", 20 m', 2.5, a='c')
# robot vanası 2/2 NC
R(364, Y-5, 6, 10, f=H('#ffffff')); R(370, Y-5, 6, 10, f=H('#ffffff')); L(367, Y-5, 367, Y+5, w=.3); ok(367, Y+4.4, 'u', s=1) ; L(373, Y-5, 373, Y-2, w=.3); L(371.8, Y-2, 374.2, Y-2, w=.4); L(373, Y+5, 373, Y+2, w=.3); L(371.8, Y+2, 374.2, Y+2, w=.4)
R(358.5, Y+1, 5.5, 4, f=H('#ffffff')); L(358.5, Y+1, 364, Y+5, w=.25); L(376, Y+3, *sum(([377+i*1, Y+3+(1.3 if i % 2 else -1.3)] for i in range(4)), []), w=.25)
etiket(370, Y+12, 'SV1', '24 V, enerjisizken kapalı')
R(393, Y-34, 3, 46, f=H('#ffffff'))
for yy in (Y-29, Y-17, Y-5, Y+7):
    P([(396, yy+1.5), (396, yy-1.5), (399, yy)], f=INK)
    for d in (-3, 0, 3): L(399.6, yy, 405, yy+d, k=EMIS, w=.25)
T(377, Y-20, 'N1-N4', 3.1, 'B', 'c'); T(377, Y-23.8, '95°, 0050 boyut', 2.5, a='c'); T(377, Y-27.2, '1,5 bar', 2.5, a='c')
# bölge açıklaması
for i, (k, s) in enumerate([(EMIS, 'Emiş ve dönüş, basınçsız'), (YB, 'Pompa tarafı, en çok 6 bar'), (AB, 'Robot tarafı, 1,8 bar')]):
    L(20+i*68, 276, 32+i*68, 276, k=k, w=1); T(34+i*68, 275, s, 3)
# tablolar
T(14, 139, 'Ayarlar', 3.6, 'B')
tablo(14, 136.5, [48, 32, 78], [('Eleman', 'Değer', 'Nedeni'),
 ('PR1 çıkış basıncı', '1,8 bar', 'Nozulda 1,5 + yükseklik 0,16 + kayıp payı 0,1 bar'),
 ('Pompa durma basıncı', '≤ 5,5 bar', 'Satıcı verisi; PG1 üzerinden ölçülecek'),
 ('Pompa kalkma basıncı', '≥ 2,5 bar', 'PR1 düzgün çalışsın diye çıkıştan yüksek olmalı'),
 ('AC1 ön gaz basıncı', 'kalkma − 0,2 bar', 'Tank boşken, su basıncı yokken ayarlanır'),
 ('RV1 açma basıncı', '6 bar', 'Şalter bozulursa suyu damacanaya döndürür'),
 ('PT1 alarm (düşük)', '< 1,0 bar', 'Vana açıkken kaçak işareti; testle kesinleşir')])
T(14, 88, 'Nozul seçimi (nozulda 1,5 bar)', 3.6, 'B')
tablo(14, 85.5, [40, 24, 24, 38, 32], [('Seçenek', 'Debi', 'Tüketim', 'Bir damacana', 'En az yükseklik'),
 ('4 × 0050, 95° (çizilen)', '0,56 L/dk', '0,26 L/m²', '48 dk, 73 m²', '66 mm'),
 ('2 × 01, 110°', '0,56 L/dk', '0,26 L/m²', '48 dk, 73 m²', '105 mm'),
 ('4 × 01', '1,12 L/dk', '0,52 L/m²', '24 dk, 37 m²', '-'),
 ('Rev5 hedefi', '0,50 L/dk', '0,231 L/m²', '54 dk, 82 m²', '-')])
for i, t in enumerate(['Debi ve açı: Spraying Systems VeeJet kataloğu. Su sürenin %70’inde açık, 90,72 m²/saat, 450 mm fırça.',
 'Su açık kalma payı %62’ye inerse 4 × 0050 da 0,231 L/m² verir. 0050 deliği 0,46 mm, 01 deliği 0,66 mm:',
 'küçük delik çabuk tıkanır, F2 filtresi bu yüzden şart.']): T(14, 53-i*4, t, 2.4, k=GRI)
T(182, 139, 'Çalışma', 3.6, 'B')
for i, s in enumerate(['1. SV1 açılır, hatta basınç düşer. Su önce AC1 tankından gelir.',
 '2. Basınç kalkma değerine inince P1 kendiliğinden çalışır ve tankı doldurur.',
 '3. SV1 kapanınca basınç yükselir, P1 basınç şalteriyle durur.',
 '4. Bağlantı 3 saniye kesilirse depo kartı P1’i, robot SV1’i kapatır.',
 '5. Damacana boşalınca LS1, kartın komutunu keser ve P1 durur.']): T(182, 133-i*5, s, 2.8)
T(182, 100, 'Tankın etkisi (hesap)', 3.6, 'B')
tablo(182, 97.5, [36, 40, 40], [('AC1 hacmi', 'Pompa kalkışı', 'Bekleme / çalışma'), ('0,75 L', 'saatte ≈109', '24 s / 9 s'), ('2 L', 'saatte ≈41', '63 s / 24 s')])
T(182, 76.5, 'Kabul: 3,5 / 5,5 bar şalter, 0,56 L/dk tüketim, basınç altında 2 L/dk pompa debisi.', 2.5, k=GRI)
T(182, 66, 'Çalıştırmadan önce', 3.6, 'B')
for i, s in enumerate(['BV1 kapalı, BV2 açık: havayı al, sonra BV2’yi kapat.', 'P1 durunca PG1 değeri 10 dakika düşmemeli.', 'BV1’i aç, SV1 açıkken PR1’i 1,8 bar’a ayarla.', '1 dakikada kaba dolan suyu ölç: hedef 0,56 L.', 'İş bitince BV2’yi aç. Donma riskinde tüm suyu boşalt.']):
    T(182, 60-i*5, '•  '+s, 2.8)
c.showPage()

# ------------------------------------------------ PAFTA 2 (1:4)
cerceve('Hidrolik pano: yerleşim ve parça listesi', '2/2', '1:4')
OX, OY, K = 34, 132, .25
X = lambda v: OX+v*K
YY = lambda v: OY+v*K
R(X(0), YY(0), 800*K, 550*K, INK, .6, H('#FBFBFA'))
for a in (25, 775):
    for b in (25, 525): C(X(a), YY(b), 1, INK, .3); L(X(a)-2.2, YY(b), X(a)+2.2, YY(b), w=.15); L(X(a), YY(b)-2.2, X(a), YY(b)+2.2, w=.15)
def boru(*p, k): L(*sum(([X(p[i]), YY(p[i+1])] for i in range(0, len(p), 2)), []), k=k, w=2.6)
boru(0, 150, 150, 150, k=EMIS); boru(210, 150, 252, 150, 252, 290, 735, 290, 735, 110, 685, 110, k=YB); boru(645, 110, 350, 110, 350, 0, k=AB); boru(292, 290, 292, 262, k=YB)
boru(292, 200, 292, 0, k=EMIS); boru(462, 110, 462, 0, k=AB)
def kutu(x, y, w, h, ad, alt=None, r=.8, f=H('#ffffff')):
    R(X(x), YY(y), w*K, h*K, INK, .35, f, r=r); T(X(x+w/2), YY(y+h/2)-(0 if alt else 1), ad, 2.8, 'B', 'c')
    if alt: T(X(x+w/2), YY(y+h/2)-3.2, alt, 2.2, a='c')
kutu(50, 370, 240, 150, 'E1', 'IP65 kutu 240 × 160 × 90'); 
for v in (90, 130, 170, 210, 250): R(X(v)-1.2, YY(370)-1.8, 2.4, 1.8, INK, .25, AK)
kutu(130, 140, 100, 160, 'P1', 'motor üstte'); R(X(130), YY(130), 25, 11, INK, .35, AK); T(X(180), YY(130)+4.4, 'başlık', 2.2, a='c')
kutu(40, 115, 65, 70, 'F1')
kutu(275, 200, 34, 66, 'RV1'); kutu(330, 272, 54, 36, 'CV1')
R(X(405), YY(330), 120*K, 185*K, INK, .35, H('#ffffff'), r=5); L(X(465), YY(290), X(465), YY(330), k=YB, w=2.6); T(X(465), YY(425), 'AC1', 2.8, 'B', 'c'); T(X(465), YY(412)-.6, '0,75-2 L', 2.2, a='c')
L(X(578), YY(290), X(578), YY(345), k=YB, w=2); C(X(578), YY(376), 63*K/2); T(X(578), YY(376)-1, 'PG1', 2.8, 'B', 'c')
kutu(630, 256, 72, 68, 'F2')
kutu(640, 72, 78, 76, 'PR1'); L(X(679), YY(148), X(679), YY(165), k=AB, w=2); C(X(679), YY(190), 50*K/2); T(X(679), YY(190)-1, 'PG2', 2.6, 'B', 'c')
kutu(560, 85, 62, 50, 'FT1'); L(X(521), YY(110), X(521), YY(150), k=AB, w=2); kutu(498, 145, 46, 50, 'PT1')
kutu(440, 30, 44, 52, 'BV2', r=.4); kutu(378, 90, 52, 40, 'BV1', r=.4); kutu(330, 12, 40, 50, 'QC1', r=.4)
T(X(-3), YY(158), 'Emiş', 2.6, a='r', k=EMIS); ok(X(18), YY(150), 'r', H('#ffffff'), 1)
T(X(292), YY(-22), 'Dönüş', 2.6, a='c', k=EMIS); T(X(350), YY(-22), 'Robota', 2.6, 'B', 'c', AB); T(X(462), YY(-22), 'Tahliye', 2.6, a='c', k=AB)
# ölçüler
def olcuX(a, b, y, s):
    L(X(a), y, X(b), y, w=.18); ok(X(a), y, 'l', s=.9); ok(X(b), y, 'r', s=.9); L(X(a), y-1.5, X(a), y+1.5, w=.18); L(X(b), y-1.5, X(b), y+1.5, w=.18)
    T(X((a+b)/2), y+1, s, 2.6, a='c')
def olcuY(a, b, x, s):
    L(x, YY(a), x, YY(b), w=.18); ok(x, YY(a), 'd', s=.9); ok(x, YY(b), 'u', s=.9); L(x-1.5, YY(a), x+1.5, YY(a), w=.18); L(x-1.5, YY(b), x+1.5, YY(b), w=.18)
    c.saveState(); c.translate((x-1)*mm, YY((a+b)/2)*mm); c.rotate(90); c.setFillColor(INK); c.setFont('R', 2.6*mm/.72); c.drawCentredString(0, 0, s); c.restoreState()
olcuX(0, 800, YY(550)+9, '800'); olcuX(25, 775, YY(550)+4, '750 (4 × Ø8)'); olcuY(0, 550, X(800)+11, '550'); olcuY(25, 525, X(800)+5, '500')
T(14, 283, 'Ön görünüş (ölçüler mm)', 3.6, 'B')
# parça listesi
T(256, 283, 'Parça listesi', 3.6, 'B')
tablo(256, 280.5, [16, 40, 57, 39], [('No', 'Parça', 'Özellik', 'Durum'),
 ('P1', 'Diyafram pompa', '12 V, 3,6 L/dk, 2,2 A, şalterli', 'BOM 28'),
 ('F1', 'Emiş süzgeci', '50 mesh, şeffaf gövde', 'Yeni'),
 ('RV1', 'Emniyet ventili', '1/2", 6 bar', 'Yeni'),
 ('CV1', 'Çek valf', '1/2"', 'Yeni'),
 ('AC1', 'Genleşme tankı', '0,75-2 L, en az 8 bar', 'BOM 35, artık zorunlu'),
 ('PG1', 'Manometre', 'Ø63, 0-10 bar', 'Yeni'),
 ('F2', 'Y filtre', '1/2", 100 mesh', 'Yeni'),
 ('PR1', 'Basınç düşürücü', '1/2", 1-4 bar ayarlı', 'Yeni'),
 ('PG2', 'Manometre', 'Ø50, 0-4 bar', 'Yeni'),
 ('FT1', 'Akış sensörü', 'YF-S401, 0,3-6 L/dk, 7 mm uç', 'DEĞİŞTİ (BOM 37)'),
 ('PT1', 'Basınç sensörü', '0-10 bar, analog çıkış', 'BOM 34'),
 ('BV1, 2', 'Küresel vana', '1/2" mini, 2 adet', 'Yeni'),
 ('QC1', 'Hızlı bağlantı', '1/2" hortum', 'BOM 26'),
 ('LS1', 'Şamandıra', 'Su varken kontak kapalı', 'BOM 30'),
 ('E1', 'Kutu ve içindekiler', 'ESP32, MOSFET, 12 V 5 A, sigorta', 'BOM 31-33, kutu yeni'),
 ('SV1', 'Selenoid vana', '1/2", 24 V DC, enerjisizken kapalı', 'DEĞİŞTİ (BOM 23)'),
 ('N1-N4', 'Yassı fan nozul', '95°, 0050 boyut, 4 adet', 'DEĞİŞTİ (BOM 25)'),
 ('Levha', 'HDPE veya PVC köpük', '800 × 550 × 10 mm', 'Yeni')], h=6.1, b=2.5)
T(256, 160, 'Kutu ölçüleri ön görünüştedir. Gerçek parçalar ölçülmeden delik açılmamalı.', 2.5, k=GRI)
T(256, 153, 'Yerleşim kuralları', 3.6, 'B')
for i, s in enumerate(['Elektrik kutusu yukarıda, su hatları aşağıda ve yanda.', 'Kablolar kutuya alttan, damlatma kıvrımıyla girer.', 'Pompanın motoru üstte: kaçak su motora inmez.', 'Pompa ve tank ayaklarında titreşim lastiği olmalı.', 'Pano damacananın en çok 1 m üstünde dursun (emiş).', 'Duvara veya ayağa dik asılır, robot vanası panoda değildir.', 'Tezgâh deneyinde SV1 ve nozullar QC1 çıkışına takılır.']):
    T(256, 147-i*5, '•  '+s, 2.8)
# elektrik
T(14, 113, 'Elektrik bağlantısı', 3.6, 'B')
def blok(x, y, w, h, a, b=None):
    R(x, y, w, h, INK, .35, H('#ffffff'), r=.8); T(x+w/2, y+h/2+(.4 if b else -1), a, 2.8, 'B', 'c')
    if b: T(x+w/2, y+h/2-3.4, b, 2.3, a='c')
R(12, 44, 178, 65, GRI, .3, None, (4, 2)); T(14, 46, 'PANO, 12 V', 2.8, 'B', k=GRI)
blok(14, 88, 36, 14, '12 V 5 A', '30 mA korumalı prizden'); L(50, 95, 56, 95, k=YB, w=.6); blok(56, 88, 20, 14, 'Sigorta', '5 A'); L(76, 95, 96, 95, k=YB, w=.6); blok(96, 88, 24, 14, 'P1', 'pompa')
L(120, 95, 140, 95, w=.6); blok(140, 88, 24, 14, 'MOSFET', 'D4184'); L(164, 95, 176, 95, 176, 91, w=.6); L(173, 91, 179, 91, w=.5); L(174, 89.8, 178, 89.8, w=.4); L(175, 88.6, 177, 88.6, w=.3); T(181, 90, 'GND', 2.4)
L(90, 95, 90, 105, 106, 105, k=INK, w=.3); L(110, 105, 128, 105, 128, 95, w=.3); P([(110, 106.7), (110, 103.3), (106.5, 105)], f=INK); L(106.5, 106.9, 106.5, 103.1, w=.4); T(130, 104, 'D1 1N5408', 2.4); C(90, 95, .8, INK, .2, INK); C(128, 95, .8, INK, .2, INK)
L(86, 95, 86, 80, 36, 80, 36, 74, k=YB, w=.4); C(86, 95, .8, YB, .2, YB); blok(22, 60, 28, 14, '12 → 5 V', 'dönüştürücü'); L(50, 67, 62, 67, k=YB, w=.4); blok(62, 56, 34, 20, 'ESP32', 'depo kartı')
L(96, 71, 108, 71, w=.4); blok(108, 65, 28, 12, 'LS1', 'şamandıra'); L(136, 71, 152, 71, 152, 87, w=.4); ok(152, 87.6, 'u'); T(154, 78, 'su yoksa komut', 2.4); T(154, 75, 'MOSFET’e ulaşmaz', 2.4)
L(108, 60, 97.5, 60, w=.4); ok(96.6, 60, 'l'); T(110, 59, 'PT1 ve FT1 sinyali (5 V ise gerilim bölücüyle 3,3 V)', 2.4)
T(62, 51.5, 'MOSFET girişinden GND’ye 10 kΩ: kablo koparsa pompa durur.', 2.4); T(62, 48, 'ESP32, LS1’in durumunu da okur (su bitti bilgisi).', 2.4)
R(12, 13, 178, 27, GRI, .3, None, (4, 2)); T(14, 35.5, 'ROBOT, 24 V', 2.8, 'B', k=GRI)
blok(16, 18, 40, 13, 'Acil stop hattı', 'watchdog dahil'); L(56, 24.5, 70, 24.5, k=YB, w=.6); blok(70, 18, 26, 13, 'SV1', '24 V vana'); L(96, 24.5, 112, 24.5, w=.6); blok(112, 18, 32, 13, 'LR7843', 'robot ESP32 sürer'); L(144, 24.5, 152, 24.5, 152, 21, w=.6); L(149, 21, 155, 21, w=.5); L(150, 19.8, 154, 19.8, w=.4); L(151, 18.6, 153, 18.6, w=.3)
T(158, 24, 'Bobine ters 1N5408', 2.4)
T(196, 104, 'İki tarafın', 2.8, 'B'); T(196, 100, 'beslemesi ayrı.', 2.8, 'B'); T(196, 94, 'Aralarında yalnız', 2.6); T(196, 90.4, 'hortum ve', 2.6); T(196, 86.8, 'ESP-NOW var.', 2.6)
c.showPage(); c.save()
