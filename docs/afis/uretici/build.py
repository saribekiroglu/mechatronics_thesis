import glob
CSS='''@page{size:420mm 594mm;margin:0}*{box-sizing:border-box;margin:0;padding:0}html,body{width:420mm;height:594mm;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.p{position:relative;width:420mm;height:594mm}html{overflow:hidden}.ab{position:absolute}img{display:block}.f{width:100%;height:100%;object-fit:cover}
'''
TEAM=['Muhammed Emir Tokaç','Yusuf Taha Sarıbekiroğlu','Yusuf Serdar Yalçıner','Barış Berker Arslan']
ADV='Doç. Dr. Öznur Küçüksarı'
UNI='Kocaeli Üniversitesi'; DEP='Mekatronik Mühendisliği Bölümü'
NOTE='Robot görselleri 3B modelden üretildi, prototip yapım aşamasında. Uygulama ekranı demo verisi gösterir.'
FULL='Güneş enerjisi santralleri için otonom panel temizleme robotu'
def page(n,font,css,body):
    h=f'''<!doctype html><html lang="tr"><head><meta charset="utf-8">{"".join(f'<link rel="stylesheet" href="node_modules/{x}">' for x in font)}<style>{CSS}{css}</style></head><body><div class="p">{body}</div></body></html>'''
    open(f'{n}.html','w').write(h)
# ---------------- 1  Sinematik
T=[('D2','Mekanik','50% 60%'),('D1','Su ve fırça','55% 60%'),('sch','Elektrik','0% 0%'),('sim','Simülasyon','50% 50%'),('app','Mobil uygulama','50% 0%')]
css='''body{font-family:"Archivo Variable"}.hero{inset:0 0 104mm 0}
.g1{inset:0 -1mm auto 0;height:265mm;background:linear-gradient(180deg,rgba(10,30,62,.86) 0%,rgba(22,54,98,.55) 42%,rgba(255,176,92,.34) 74%,rgba(255,176,92,0) 100%)}
h1{left:20mm;top:33mm;color:#fff;font-size:53mm;line-height:.9;font-weight:800;font-stretch:88%;letter-spacing:-.025em}
.sub{left:21.5mm;top:135mm;color:#fff;font-size:9.6mm;line-height:1.28;font-weight:500;width:270mm}
.top{left:21mm;right:21mm;top:18mm;display:flex;justify-content:space-between;color:#fff;font-size:6.2mm;font-weight:600}
.bar{left:0;right:-1mm;bottom:-1mm;height:151mm;background:#0b1e3b;color:#fff}
.tiles{left:20mm;right:20mm;bottom:58mm;display:grid;grid-template-columns:repeat(5,1fr);gap:6mm}
.t{height:72mm;border-radius:2.5mm;overflow:hidden;background:#fff}.c{font-size:7mm;font-weight:650;margin-top:3.6mm;color:#fff}
.ft{left:20mm;right:20mm;bottom:15mm;display:flex;justify-content:space-between;align-items:flex-end;color:#fff;font-size:5.9mm;line-height:1.42}.ft b{font-weight:700}.n{font-size:3.7mm;opacity:.75;width:100mm;text-align:right;line-height:1.4}'''
tiles=''.join(f'<div><div class="t"><img class="f" src="a/{i}.jpg" style="object-position:{p}"></div><div class="c">{c}</div></div>' for i,c,p in T)
page('1',['@fontsource-variable/archivo/wdth.css'],css,f'''<img class="ab" src="a/A.jpg" style="left:0;top:-37mm;width:421mm;height:595.5mm"><div class="ab g1"></div>
<div class="ab top"><span>{UNI}</span><span>{DEP}</span></div><h1 class="ab">Güneşin<br>önünü açıyoruz</h1>
<div class="ab sub">{FULL}</div><div class="ab bar"></div><div class="ab tiles">{tiles}</div>
<div class="ab ft"><div><b>{TEAM[0]}, {TEAM[1]}<br>{TEAM[2]}, {TEAM[3]}</b><br>Danışman: {ADV}</div><div class="n">Bitirme projesi, 2026–2027. {NOTE}</div></div>''')
# ---------------- 2  Patlatilmis
IW=380; IH=IW*1.12; IX=20; IY=89
L=[('Acil stop ve kumanda',.52,.19,.30,.145,'r'),('ESP32 ve motor sürücüler',.43,.385,.27,.33,'r'),('2 × 12 V akü',.735,.335,.80,.27,'l'),('Arka kenar sensörü',.745,.475,.80,.42,'l'),
('Alüminyum şasi',.36,.575,.22,.48,'r'),('Palet ve 3B baskı kasnak',.80,.66,.80,.56,'l'),('Su nozulları',.33,.67,.0,.0,'x'),('Ön kenar sensörü',.437,.775,.60,.865,'l'),('45 cm rulo fırça',.215,.845,.15,.90,'r')]
lab='';ln=''
for t,x,y,lx,ly,s in L:
    if s=='x': continue
    X,Y=IX+x*IW,IY+y*IH; A,B=IX+lx*IW,IY+ly*IH
    ln+=f'<path d="M{X} {Y}L{A} {B}"/><circle cx="{X}" cy="{Y}" r="1.5"/>'
    st=f'left:{A+2}mm;text-align:left' if s=='l' else f'right:{420-A+2}mm;text-align:right'
    lab+=f'<div class="ab lb" style="{st};top:{B-4.2}mm">{t}</div>'
C=[('D1','Su','62% 60%'),('sch','Elektrik','2% 2%'),('D3','Pano','40% 50%'),('sim','Simülasyon','45% 50%'),('app','Uygulama','50% 12%')]
circ=''.join(f'<div><div class="r"><img class="f" src="a/{i}.jpg" style="object-position:{p}"></div><div class="c">{c}</div></div>' for i,c,p in C)
css='''html{background:#f7b516}body{font-family:"Barlow Condensed"}.p{background:#f7b516;color:#14213a}
h1{left:17mm;top:36mm;white-space:nowrap;font-size:69mm;line-height:.82;font-weight:800;letter-spacing:-.012em}
.top{left:19mm;right:19mm;top:15mm;display:flex;justify-content:space-between;font-size:7.6mm;font-weight:600}
.lb{font-size:8.2mm;line-height:1;font-weight:600;white-space:nowrap}
.sub{left:19mm;top:107mm;font-size:11.5mm;line-height:1.08;font-weight:600;width:150mm}
svg{inset:0;width:420mm;height:594mm}path{stroke:#14213a;stroke-width:.55;fill:none}circle{fill:#14213a}
.cs{left:19mm;right:19mm;bottom:36mm;display:flex;justify-content:space-between}.r{width:58mm;height:58mm;border-radius:50%;overflow:hidden;background:#fff}.c{font-size:8.6mm;font-weight:700;text-align:center;margin-top:2mm}
.ft{left:19mm;right:19mm;bottom:12mm;display:flex;justify-content:space-between;align-items:flex-end;font-size:6.3mm;line-height:1.25;font-weight:600}.n{font-size:4.5mm;font-weight:500;text-align:right;width:112mm}'''
page('2',[f'@fontsource/barlow-condensed/{w}.css' for w in(500,600,700,800)],css,f'''<img class="ab" src="a/B.png" style="left:{IX}mm;top:{IY}mm;width:{IW}mm;height:{IH}mm">
<svg class="ab" viewBox="0 0 420 594">{ln}</svg>{lab}<div class="ab top"><span>{UNI}</span><span>{DEP}</span></div><h1 class="ab">İÇİNDE NE VAR?</h1>
<div class="ab sub">{FULL}</div><div class="ab cs">{circ}</div>
<div class="ab ft"><div>{TEAM[0]}, {TEAM[1]}, {TEAM[2]}, {TEAM[3]}<br>Danışman: {ADV}</div><div class="n">{NOTE}</div></div>''')
# ---------------- 3  Kustan
S1=[('D1','Su ve fırça','60% 60%'),('D2','Palet','40% 60%'),('D4','Kenar algılama','60% 50%')]
S2=[('D3','Elektronik','45% 50%'),('sim','Simülasyon','45% 50%'),('app','Mobil uygulama','50% 0%')]
col=lambda S:''.join(f'<div><div class="t"><img class="f" src="a/{i}.jpg" style="object-position:{p}"></div><div class="c">{c}</div></div>' for i,c,p in S)
css='''body{font-family:"Bricolage Grotesque Variable"}.p{color:#1d2233}
.shade{inset:0 0 auto 0;height:160mm;background:linear-gradient(180deg,rgba(236,214,180,.75),rgba(236,214,180,0))}
.top{left:16mm;right:16mm;top:14mm;display:flex;justify-content:space-between;font-size:6.4mm;font-weight:600}
h1{left:0;right:0;top:28mm;text-align:center;font-size:57mm;line-height:.86;font-weight:800;letter-spacing:-.045em}
.sub{left:0;right:0;top:136mm;text-align:center;font-size:8.6mm;font-weight:600}
.col{top:176mm;width:93mm;display:grid;gap:7mm}.t{height:84mm;border-radius:3mm;overflow:hidden;border:1.6mm solid #fff;background:#fff}.c{font-size:8mm;font-weight:700;margin-top:2.2mm}
.lane{left:130mm;width:158mm;bottom:17mm;color:#fff;text-align:center;font-size:7.2mm;line-height:1.36;font-weight:600}.lane .d{margin-top:5mm;font-weight:500;font-size:6.4mm}.lane .n{margin-top:5mm;font-size:3.9mm;font-weight:400;line-height:1.4}
.ls{left:125.5mm;width:167.5mm;bottom:0;height:130mm;background:linear-gradient(0deg,rgba(9,22,54,.95) 55%,rgba(9,22,54,0))}'''
page('3',['@fontsource-variable/bricolage-grotesque/wght.css'],css,f'''<img class="ab" src="a/C.jpg" style="left:0;top:0;width:421mm;height:595.5mm"><div class="ab shade"></div><div class="ab ls"></div>
<div class="ab top"><span>{UNI}</span><span>{DEP}</span></div><h1 class="ab">Tozu sil,<br>güneşi al</h1><div class="ab sub">{FULL}</div>
<div class="ab col" style="left:16mm">{col(S1)}</div><div class="ab col" style="right:16mm">{col(S2)}</div>
<div class="ab lane">{"<br>".join(TEAM)}<div class="d">Danışman: {ADV}</div><div class="n">{NOTE}</div></div>''')
# ---------------- 4  Mozaik
css='''html{background:#f3f6f9}body{font-family:"Manrope Variable"}.p{background:#f3f6f9;color:#0d2340}
h1{left:16mm;top:16mm;font-size:30mm;line-height:.98;font-weight:800;letter-spacing:-.045em}
.sub{left:17mm;top:82mm;font-size:7.6mm;line-height:1.3;width:118mm;font-weight:600}
.b{position:absolute;overflow:hidden;border-radius:3mm;background:#fff}.cap{position:absolute;left:0;bottom:0;background:#0d2340;color:#fff;font-size:6.2mm;font-weight:700;padding:1.8mm 4.5mm 2.2mm;border-top-right-radius:3mm}
.ft{left:16mm;right:16mm;bottom:12mm;display:grid;grid-template-columns:118mm 1fr 104mm;gap:8mm;align-items:end;font-size:5.6mm;line-height:1.42;font-weight:600}.n{font-size:3.7mm;font-weight:500;line-height:1.42}'''
def b(x,y,w,h,i,c,p='50% 50%',fit='cover',pad=0): return f'<div class="b" style="left:{x}mm;top:{y}mm;width:{w}mm;height:{h}mm;padding:{pad}mm"><img class="f" src="a/{i}.jpg" style="object-position:{p};object-fit:{fit}"><div class="cap">{c}</div></div>'
g=5; X=16; W=388
Y1=270; H1=104; Y2=Y1+H1+g; H2=86; Y3=Y2+H2+g; H3=70
w3=(W-2*g)/3
body=b(X,Y1,166,H1,'D1','Su ve fırça','55% 60%')+b(X+166+g,Y1,150,H1,'D3','Elektronik','50% 50%')+b(X+166+150+2*g,Y1,W-316-2*g,H1,'app','Uygulama','50% 0%')
body+=b(X,Y2,w3,H2,'D2','Palet','40% 60%')+b(X+w3+g,Y2,w3,H2,'D4','Kenar algılama','60% 50%')+b(X+2*(w3+g),Y2,w3,H2,'sim','Simülasyon','45% 50%')
body+=b(X,Y3,98,H3,'sch','Devre şeması','0% 0%')+b(X+98+g,Y3,172,H3,'hyd','Su devresi','50% 50%','contain',3)+b(X+270+2*g,Y3,W-270-2*g,H3,'mat','Kuvvet hesabı','50% 40%','contain',3)
page('4',['@fontsource-variable/manrope/wght.css'],css,f'''<img class="ab" src="a/D5.jpg" style="left:0;top:0;width:421mm;height:265mm;object-fit:cover"><h1 class="ab">GES panel<br>temizleme<br>robotu</h1>
{body}<div class="ab ft"><div>{UNI}<br>{DEP}<br>Bitirme projesi, 2026–2027</div><div>{TEAM[0]}, {TEAM[1]}<br>{TEAM[2]}, {TEAM[3]}<br>Danışman: {ADV}</div><div class="n">{NOTE}</div></div>''')
