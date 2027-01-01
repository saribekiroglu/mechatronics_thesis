from core import *
AL='Al 5754'; AL57='"Al 5754" (density: 2700 kg/m3)'; AL63='"Al 6063-T5" (density: 2700 kg/m3)'; ST='304 stainless'; STL='1018 steel'
SHEET='#aebccb'; PROF='#d3d7db'; SCR='#c9ccd0'; BRKT='#d9b56a'
def cv(l): return [(-z,y) for z,y in l]   # Rev5 (z,y) -> (y,z)
S=(1,-1)
def sx(s,a,b): return (min(s*a,s*b),max(s*a,s*b))
# ================= SASI =================
IN=cv([(-296,14),(180,14),(180,94),(194,106),(300,106),(300,146),(120,146),(80,80),(-296,80)])
win=lambda: ' - '+slot((140,36),(84,36),28)+' - '+slot((24,36),(-32,36),28)
p=Part('m01','M01 İç yan plaka (R5-01)',2,SHEET,AL57,made='laser')
hol=' - '+circle((254,36),16)+' - '+circles([(272,36),(236,36)],5.2)+' - '+slot((-138,36),(-154,36),8.5)+' - '+circles([(170,36),(54,36),(-62,36)],5.5)+win()
hin=hol+' - '+circles([(280,70),(160,70),(40,70),(-60,70),(-160,70)],5.5)+' - '+circle((-190,126),12)+' - '+circle((-288,126),6.5)+' - '+circles([(-200,112),(-154,112),(-200,140),(-154,140)],4.5)
for s in S:
    p.ext('x',*sx(s,199,202),poly(IN)+hin,'Plaka, delikler ve hafifletme pencereleri')
    a=sx(s,199.2,202)
    p.cut('x',*a,circles([(272,36),(236,36),(-160,70)],8.6),'Havşalar')
OUT=cv([(-276,14),(172,14),(172,58),(-276,58)])
p=Part('m02','M02 Dış yan plaka (R5-02)',2,SHEET,AL57,made='laser')
for s in S: p.ext('x',*sx(s,237,240),poly(OUT)+' - '+circle((254,36),16)+' - '+slot((-138,36),(-154,36),8.5)+' - '+circles([(170,36),(54,36),(-62,36)],5.5)+win(),'Plaka')
p=Part('m03','M03 Yan kiriş 480 mm (R5-03)',2,PROF,AL63,made='saw')
for s in S: p.ext('y',-180,300,sigma((s*189,70)),'20×20 sigma profil')
p=Part('m04','M04 Travers 358 mm (R5-04)',3,PROF,AL63,made='saw')
for y in (290,105,-170): p.ext('x',-179,179,sigma((y,70)),'20×20 sigma profil')
p=Part('m05','M05 Ön bar 398 mm (R5-05)',1,PROF,AL63,made='saw then drill then thread')
p.ext('x',-199,199,sigma((-288,126),5),'20×20 sigma profil, uçlarda M5 diş')
TB=[(s*189,y) for s in S for y in(-80,40,165)]
TB=[(x,-y) for x,y in [(s*189,yy) for s in S for yy in (80,-40,-165+0)]]
TB=[(s*189,y) for s in S for y in (-80,40)]+[(s*189,-165) for s in S]+[(90,-170),(-90,-170)]
# Rev5: z=80,-40,-165(sketch y) -> y= +80?  bkz. asagida
TB=[(s*189,y) for s in S for y in (80,-40,-165)]+[(90,-170),(-90,-170)]
PB=[(98,-93),(-109.5,-79),(98,73),(-109.5,58)]
p=Part('m06','M06 Üst tabla (R5-08)',1,'#c3cad2',AL57,made='laser')
VB=[(-70,-140),(0,-140)]
p.ext('z',80,81.5,rect(-198,-180,198,94)+' - '+circles(TB,5.5)+' - '+circles([(150,60),(-150,60)],32)+' - '+circles(PB,5.5)+' - '+circles(VB,4.5),'1,5 mm levha')
p=Part('m12','M12 Sıçrama perdesi',1,SHEET,AL57,made='laser then bend')
p.ext('x',-160,160,poly([(-160,81.5),(-160,83),(-178.5,83),(-178.5,170),(-195,170),(-195,168.5),(-180,168.5),(-180,81.5)]),'1,5 mm büküm')
p.cut('z',81,84,circles([(90,-170),(-90,-170)],5.5),'Tabla cıvata delikleri'); p.cut('y',-181,-178,circle((40,108),20),'Nozul hortumu deliği')
p=Part('m07','M07 Akü tepsisi (R5-06, genişletildi)',1,BRKT,AL57,made='laser then bend')
TR=cv([(-299,82),(-299,80),(-277,80),(-277,22),(-118,22),(-118,80),(-96,80),(-96,82),(-120,82),(-120,24),(-275,24),(-275,82)])
p.ext('x',-98,98,poly(TR),'2 mm büküm')
TT=[(x,y) for x in(-80,80) for y in(290,105)]
p.cut('z',79,83,circles(TT,5.5),'Travers cıvata delikleri')
BB=[(x,y) for x in(-84,84) for y in(134,261)]
p.cut('z',21,25,circles(BB,5.5),'Akü kutusu cıvata delikleri')
p=Part('m08','M08 Motor braketi (R5-07)',2,BRKT,AL57,made='laser then bend')
MH=[(y,z) for y in(218,264) for z in(22,50)]
for s in S:
    p.ext('y',212,270,poly([(s*x,z) for x,z in[(160,14),(163,14),(163,57),(199,57),(199,60),(160,60)]]),'3 mm büküm')
p.cut('x',-164,164,circle((254,36),14)+' + '+circles(MH,4.5),'Mil ve motor cıvata delikleri')
MF=[(s*189,y) for s in S for y in(226,256)]
p.cut('z',56,61,circles(MF,5.5),'Kiriş cıvata delikleri')
AB=[(170,36),(54,36),(-62,36)]
p=Part('m09','M09 Ara boru Ø10/5,5 × 35 (R5-09)',6,'#b9bec4','6061-T6',made='saw')
for s in S: p.ext('x',*sx(s,202,237),circles(AB,10)+' - '+circles(AB,5.5),'Boru')
p=Part('m10','M10 Köşebent 20×20',8,'#b4bac1','6061-T6')
KB=[]
for s in S:
    for yf,d in((280,-1),(115,1),(95,-1),(-160,1)):
        X=s*179
        p.ext('z',61.5,78.5,poly([(X,yf),(X-s*20,yf),(X-s*20,yf+d*3),(X-s*3,yf+d*20),(X,yf+d*20)])+'','Köşebent')
        p.cut('z',64.5,75.5,poly([(X-s*3,yf+d*3),(X-s*21,yf+d*3),(X-s*21,yf+d*21),(X-s*3,yf+d*21)]),'İç boşluk')
        KB.append((s,X,yf,d))
for s in S:
    p.cut('x',*sx(s,175.9,180),circles([(270,70),(125,70),(85,70),(-150,70)],5.5),'Kiriş cıvata deliği')
for a,b in((276.9,281),(114,118.1),(91.9,96),(-161,-156.9)):
    p.cut('y',a,b,circles([(168,70),(-168,70)],5.5),'Travers cıvata deliği')
p=Part('m11','M11 Lastik kablo bileziği Ø32',1,'#4a4d52','"Kauçuk" (density: 1200 kg/m3)')
p.ext('z',78.5,80,circle((150,60),38)+' - '+circle((150,60),26),'Alt dudak'); p.ext('z',80,81.5,circle((150,60),31.8)+' - '+circle((150,60),26),'Boğaz'); p.ext('z',81.5,83,circle((150,60),38)+' - '+circle((150,60),26),'Üst dudak')
# ================= TAHRIK + PALET =================
MOT='#6d747c'
def motor(p,s,front=False):
    pass
p=Part('t01','T01 Palet motoru 5840-31ZY, 24 V, 200:1, enkoderli',2,MOT,mass=870)
for s in S:
    p.ext('x',*sx(s,133,160),rect(212,16,270,56,2)+' - '+circles(MH,3.9),'Sonsuz vida redüktörü 58×40')
    p.ext('x',*sx(s,160,175),circle((254,36),8),'Çıkış mili Ø8')
    p.ext('y',137,212,circle((s*146.5,36),31),'24 V DC motor')
    p.ext('y',125,137,circle((s*146.5,36),29),'Hall enkoder kapağı',renk='#2f6fb0')
    p.ext('y',127,134,rect(s*146.5-7,20,s*146.5+7,30),'6 pinli enkoder soketi')
p=Part('t02','T02 Rijit kaplin 8×8',3,'#c79a4b',mass=90)
for s in S: p.ext('x',*sx(s,164,184),circle((254,36),20)+' - '+circle((254,36),8),'Kaplin')
p.ext('x',203,223,circle((-190,126),20)+' - '+circle((-190,126),8),'Fırça motoru kaplini')
p=Part('t03','T03 Flanşlı yatak KFL08',2,'#8d939a',mass=120)
for s in S: p.ext('x',*sx(s,185,199),slot((243.5,36),(264.5,36),27)+' - '+circle((254,36),8)+' - '+circles([(236,36),(272,36)],5.2),'KFL08')
p=Part('t04','T04 Tahrik mili Ø8 × 64',2,'#dfe3e6',STL,made='saw')
for s in S: p.ext('x',*sx(s,176,240),circle((254,36),8),'Krom kaplı mil')
p=Part('t05','T05 Flanşlı rulman F688ZZ',6,'#e3e6e8',mass=30)
for s in S:
    p.ext('x',*sx(s,235.9,237),circle((254,36),18)+' - '+circle((254,36),8),'Flanş'); p.ext('x',*sx(s,237,242),circle((254,36),16)+' - '+circle((254,36),8),'Dış plaka rulmanı')
    pv=[(-190,126),(-235,45)]
    p.ext('x',*sx(s,227,232),circles(pv,16)+' - '+circles(pv,8),'Fırça kolu rulmanı'); p.ext('x',*sx(s,232,233.1),circles(pv,18)+' - '+circles(pv,8),'Flanş')
def pulley(p,s,cy,idler):
    b=19.5 if idler else 8.2   # baski dosyasindaki delikler; tam HTD dis profili 3d-baski/uretici/parcalar.py'de
    p.ext('x',*sx(s,205.5,233.5),f"circle(d: 62.5 mm, center: {pt((cy,36))}) - "+many("circle(d: 3.6 mm)",[(cy+30.85*math.cos(math.radians(9*i)),36+30.85*math.sin(math.radians(9*i))) for i in range(40)])+' - '+circle((cy,36),b),'HTD 5M 40 diş')
    for a,c in((204,205.5),(233.5,235)): p.ext('x',*sx(s,a,c),circle((cy,36),67)+' - '+circle((cy,36),b),'Flanş')
p=Part('t06','T06 Tahrik kasnağı HTD 5M 40 diş',2,'#e08a3c','PETG',made='print')
for s in S: pulley(p,s,254,False)
p.cut('z',2,70,circles([(s*219.5,254) for s in S],4.2),'Setuskur deliği')
for s in S: p.cut('x',*sx(s,215.3,236),rect(250.35,45.5,257.65,49.1)+' + '+rect(250.35,22.9,257.65,26.5),'M4 somun yuvaları')
p=Part('t07','T07 Avara kasnağı HTD 5M 40 diş',2,'#e08a3c','PETG',made='print')
for s in S:
    pulley(p,s,-146,True)
    p.cut('x',*sx(s,204,211),circle((-146,36),22),'608ZZ yuvası'); p.cut('x',*sx(s,228,235),circle((-146,36),22),'608ZZ yuvası')
p=Part('t08','T08 Rulman 608ZZ',4,'#e3e6e8',mass=48)
for s in S:
    for a in((204,211),(228,235)): p.ext('x',*sx(s,*a),circle((-146,36),22)+' - '+circle((-146,36),8),'608ZZ')
p=Part('t09','T09 Avara iç burcu Ø12/8,5 × 17',2,'#b9bec4','6061-T6',made='turn')
for s in S: p.ext('x',*sx(s,211,228),circle((-146,36),12)+' - '+circle((-146,36),8.5),'Burç')
def belt(ro,ri): return slot((-146,36),(254,36),2*ro)+' - '+slot((-146,36),(254,36),2*ri)
p=Part('t10','T10 Palet kayışı HTD 1000-5M-25',2,'#3b4046','"Neopren kayış" (density: 1200 kg/m3)')
for s in S: p.ext('x',*sx(s,207,232),belt(33,31.5),'Kapalı kayış')
p=Part('t11','T11 Silikon palet kaplaması 25 × 3 mm',2,'#7f8b96','"Silikon" (density: 1150 kg/m3)',made='cut then glue')
for s in S: p.ext('x',*sx(s,207,232),belt(36,33),'Cama basan şerit')
# ================= FIRCA =================
p=Part('f01','F01 Fırça motoru 5840-31ZY, 24 V, 100:1',1,MOT,mass=435)
FH=[(y,z) for y in(-200,-154) for z in(112,140)]
p.ext('x',167,194,rect(-206,106,-148,146,2)+' - '+circles(FH,3.9),'Redüktör'); p.ext('x',194,209,circle((-190,126),8),'Çıkış mili Ø8')
p.ext('y',-148,-73,circle((180.5,126),31),'24 V DC motor'); p.ext('y',-73,-61,circle((180.5,126),29),'Hall enkoder kapağı',renk='#2f6fb0')
p=Part('f02','F02 Fırça tahrik mili Ø8 × 31',1,'#dfe3e6',STL,made='saw'); p.ext('x',209,240,circle((-190,126),8),'Mil')
p=Part('f03','F03 Fırça kolu (R5-10)',2,'#c98a63',AL57,made='laser')
for s in S: p.ext('x',*sx(s,227,232),slot((-190,126),(-235,45),24)+' - '+circles([(-190,126),(-235,45)],16),'5 mm levha, Ø16 rulman yuvaları')
BR=((0,-235,45),(1,0,0))
p=Part('f04','F04 Rulo fırça Ø90 × 450',1,'#2f9e7f',mass=550,rev=BR)
teeth=many("circle(d: 5 mm)",[(-235+44*math.cos(math.radians(15*i)),45+44*math.sin(math.radians(15*i))) for i in range(24)])
p.ext('x',-225,225,circle((-235,45),90)+' - '+teeth+' - '+circle((-235,45),8),'Kıl demeti')
p=Part('f05','F05 Fırça mili Ø8 × 482',1,'#dfe3e6',STL,made='saw',rev=BR); p.ext('x',-242,240,circle((-235,45),8),'Mil')
p=Part('f06','F06 Fırça kasnağı büyük, 40 diş',1,'#3c4148',mass=20); p.ext('x',233.5,239.5,circle((-190,126),38)+' - '+circle((-190,126),8),'Kasnak')
p=Part('f07','F07 Fırça kasnağı küçük, 20 diş',1,'#3c4148',mass=10,rev=BR); p.ext('x',233.5,239.5,circle((-235,45),18)+' - '+circle((-235,45),8),'Kasnak')
p=Part('f08','F08 Fırça kayışı (tip ve boy açık)',1,'#5b6168','"Kauçuk kayış" (density: 1200 kg/m3)')
def b2(r1,r2): return f"slot(from: {pt((-190,126))}, to: {pt((-235,45))}, width: {mm(2*r1)}, end_width: {mm(2*r2)})"
p.ext('x',233.5,239.5,b2(20.5,10.5)+' - '+b2(19,9),'Kapalı kayış')
p=Part('f09','F09 Setkol (mil kilidi) Ø8',1,'#c9ccd0',mass=12,rev=BR); p.ext('x',-242,-234,circle((-235,45),16)+' - '+circle((-235,45),8),'Setkol')
p=Part('f10','F10 Sağ kol ara burcu Ø12/8,5 × 25',1,'#b9bec4','6061-T6',made='turn'); p.ext('x',-227,-202,circle((-190,126),12)+' - '+circle((-190,126),8.5),'Burç')
p=Part('f11','F11 Motor ara halkası Ø8/4,5 × 5',4,'#e08a3c','PETG',made='print'); p.ext('x',194,199,circles(FH,8)+' - '+circles(FH,4.5),'Halka')
# ================= SU =================
p=Part('s01','S01 Selenoid vana 24 V DC, NC, 1/2 inç',1,'#e9ecee',mass=250)
p.ext('x',-72,2,circle((-140,102),21)+' - '+circle((-140,102),12),'1/2 inç gövde, giriş ve çıkış'); p.ext('z',86,116,rect(-51,-156,-19,-124,4)+'','Vana gövdesi'); p.ext('z',116,142,rect(-49,-153,-21,-127,3),'24 V bobin',renk='#2b5d8f'); p.ext('y',-127,-119,rect(-40,122,-30,136),'Bobin uçları')
p=Part('s02','S02 Vana braketi',1,BRKT,AL57,made='laser then bend'); p.ext('z',81.5,84,rect(-78,-152,8,-128,3)+' - '+circles(VB,4.5),'Taban'); p.ext('z',84,86,rect(-51,-150,-19,-130),'Oturma')
# Kelepceli nozul govdesi: 20 mm boru, eksen (y,z). Govde dis olculeri QJ17560A (A100 B56 C48) ile sinirli, VARSAYIM.
TY,TZ=-324,155; T=(TY,TZ); PVC='"PVC-U" (density: 1400 kg/m3)'
NX=(-168.75,-56.25,56.25,168.75); SX=(-112.5,112.5)
p=Part('s03','S03 Nozul borusu PVC-U Ø20 × 200',2,'#8b939c',PVC,made='saw then drill')
for s in S: p.ext('x',*sx(s,11,211),circle(T,20)+' - '+circle(T,17),'Boru')
p.cut('z',144,149,circles([(x,TY) for x in NX],7),'Ø7 nozul delikleri, altta')
p=Part('s04','S04 Yassı fan nozul ucu 95°, 0050',4,'#c7a33c','360 brass')
p.ext('z',94,100,circles([(x,TY) for x in NX],10),'Flanş'); p.ext('z',90,94,hexes([(x,TY) for x in NX],8),'Uç')
p=Part('s05','S05 Nozul borusu taşıyıcı plakası',2,BRKT,AL57,made='laser')
p.ext('y',-301,-298,rects([(x,142) for x in SX],50,52),'3 mm düz levha')
NK=[(x+d,126) for x in SX for d in(-16,16)]; PK=[(x,TZ) for x in SX]
p.cut('y',-302,-297,circles(NK,5.5),'Cıvata delikleri'); p.cut('y',-302,-297,circles(PK,8.5),'Kelepçe deliği')
p=Part('s06','S06 PVC-U kör tapa Ø20',2,'#6f7780',PVC)
for s in S: p.ext('x',*sx(s,195,214),circle(T,26)+' - '+circle(T,20),'Muf'); p.ext('x',*sx(s,211,214),circle(T,20),'Dip')
p=Part('s07','S07 PVC-U TE Ø20 × 1/2 inç iç diş',1,'#6f7780',PVC)
p.ext('x',-27,27,circle(T,26),'Gövde'); p.ext('y',TY,-296,circle((0,TZ),30),'1/2 inç ağız')
p.cut('x',11,28,circle(T,20),'Boru yuvası'); p.cut('x',-28,-11,circle(T,20),'Boru yuvası'); p.cut('x',-12,12,circle(T,16),'Su yolu'); p.cut('y',TY,-295,circle((0,TZ),18.6),'1/2 inç iç diş')
p=Part('s10','S10 Kelepçeli nozul gövdesi, 20 mm boru',4,'#2e3338',mass=200)
BX=[(x,TY) for x in NX]
for x in NX: p.ext('x',x-12,x+12,circle(T,32)+' + '+rect(TY-10,TZ+10,TY+10,TZ+32)+' - '+circle(T,20),'Kelepçe')
p.ext('z',104,142,circles(BX,24)+' - '+circles(BX,8),'Gövde'); p.ext('y',-364,TY-4,circles([(x,128) for x in NX],22),'Damla kesici diyafram')
p.ext('z',94,104,circles(BX,28)+' - '+circles(BX,10),'Çeyrek tur başlık')
p=Part('s11','S11 Kauçuklu boru kelepçesi 1/2 inç, M8 somunlu',2,'#b4bac0',mass=80)
for x in SX: p.ext('x',x-10,x+10,circle(T,26)+' - '+circle(T,20),'Kelepçe')
p.ext('y',-311.2,-301,circles(PK,13)+' - '+circles(PK,8),'M8 somun')
p=Part('s08','S08 Hızlı hortum bağlantısı 1/2 inç',1,'#f0b429',mass=40); p.ext('y',232,290,circle((-189,97),20)+' - '+circle((-189,97),11),'Gövde'); p.ext('y',290,306,circle((-189,97),26)+' - '+circle((-189,97),13),'Bağlantı ucu')
p=Part('s09','S09 Hortum gergi kelepçesi',1,BRKT,AL57,made='laser then bend')
p.ext('y',244,262,circle((-189,97),25)+' + '+rect(-201,80,-177,90)+' - '+circle((-189,97),20.2),'Kelepçe'); p.ext('y',224,244,rect(-201,80,-177,83),'Ayak'); p.cut('z',79,84,circle((-189,233),5.5),'Cıvata deliği')
# ================= AKU =================
p=Part('a01','A01 Kuru akü 12 V 7 Ah',2,'#454f63',mass=4200)
for y0 in(132.4,197.6):
    p.ext('z',32,126,rect(-87,y0,64,y0+65,2),'151×65×94 gövde')
    p.ext('z',126,132,rects([(56,y0+12),(56,y0+53)],6.35,0.8),'Faston kutup F2')
p=Part('a02','A02 Akü kutusu 190×150×120 ABS',1,'#cfd6dc','ABS')
p.ext('z',24,132,rect(-95,122.5,95,272.5,4),'Kutu'); p.cut('z',27,133,rect(-92,125.5,92,269.5,2),'İç hacim'); p.cut('z',23,28,circles(BB,5.5),'Cıvata delikleri')
AG=[(150,118),(172,118)]
p.cut('x',91,96,circles(AG,12.5),'A1, A2 rakor delikleri'); p.cut('x',-96,-91,circle((160,120),12),'Nefes tapası deliği'); p.cut('y',269,273,circle((40,120),12),'Nefes tapası deliği')
p=Part('a03','A03 Akü kutusu kapağı',1,'#bcc6cf','ABS'); p.ext('z',132,144,rect(-95,122.5,95,272.5,4),'Kapak'); p.cut('z',131.9,141,rect(-92,125.5,92,269.5,2),'İç boşluk')
p=Part('a04','A04 Akü köpüğü 5 mm',1,'#6b7078','"EVA köpük" (density: 60 kg/m3)',made='cut'); p.ext('z',28.9,32,rect(-92,140,64,255),'Taban köpüğü'); p.ext('z',40,110,rect(-80,125.6,60,132.3),'Yan'); p.ext('z',40,110,rect(-80,262.7,60,269.4),'Yan')
p=Part('a05','A05 Akü kayışı 25 mm',1,'#3264a8','"Polyester" (density: 1200 kg/m3)'); p.ext('z',126,127.5,rect(-30,132.5,-5,262.5),'Kayış')
p=Part('a06','A06 Hat sigorta yuvası + F0 30 A',1,'#d84f3f',mass=30); p.ext('z',60,82,rect(68,176,84,214,2),'Su geçirmez yuva'); p.ext('z',82,90,rect(72,186,80,204),'30 A bıçak sigorta',renk='#58b368')
p=Part('a07','A07 XT60 konnektör çifti (J1)',1,'#f2c230',mass=16); p.ext('x',104,121,rect(97,82,113,90,1.5),'Akü tarafı, dişi'); p.ext('x',121,137,rect(97,82,113,90,1.5),'Pano tarafı, erkek')
p=Part('a08','A08 Bayrak faston 6,3 mm 90°',4,'#c7ccd1','360 brass')
for y0 in(132.4,197.6):
    for dy in(12,53): p.ext('z',129,136,rect(52,y0+dy+0.4,60,y0+dy+1.6)+' + '+rect(52,y0+dy-1.6,60,y0+dy-0.4),'Faston'); p.ext('z',132.05,133.2,rect(52,y0+dy-1.6,60,y0+dy+1.6),'Sırt')
# ================= PANO =================
P_=lambda sol,on:(122-sol,-107+on)
def pb(p,sol,on,w,d,z0,z1,r=0,not_='Gövde',renk=None):
    x1,y0=P_(sol,on); return p.box(x1-w,y0,z0,x1,y0+d,z1,r,not_,renk)
p=Part('p01','P01 Pano gövdesi 250×200×110 IP65 ABS',1,'#dfe3e6','ABS')
p.ext('z',81.5,171.5,rect(-125,-110,125,90,5),'Kutu'); p.cut('z',84.5,172,rect(-122,-107,122,87,3),'İç hacim')
for X in S:
    for Y in S: p.ext('z',84.5,171.5,rect(*sorted((X*122.5,X*111)),*sorted(((-10+Y*97.5),(-10+Y*86)))) if False else rect(min(X*122.5,X*112),min(-10+Y*97.5,-10+Y*87),max(X*122.5,X*112),max(-10+Y*97.5,-10+Y*87)),'Kapak vida kulesi')
SOL=[('R1',97,60,7),('R2',97,26,7),('R3',75,26,11),('R4',49,26,11),('R5',49,60,11),('R6',75,60,9),('R7',27,60,7)]
SAG=[('R8',65,60,7),('R9',85,60,7)]
DD={7:12.5,9:15.2,11:18.6}
gp=lambda o,a:(-110+o,81.5+a)
p.cut('x',121,126,' + '.join(circle(gp(o,a),DD[g]) for _,o,a,g in SOL)+' + '+rect(-1,97.5,69,141.5),'Sol duvar: 7 rakor ve Q1')
p.cut('x',-126,-121,' + '.join(circle(gp(o,a),DD[g]) for _,o,a,g in SAG)+' + '+circle(gp(127,60),12),'Sağ duvar: 2 rakor ve nefes tapası')
p.cut('z',81,85,circles(PB,5.5),'Tabla cıvata delikleri')
KD=[(125-213,-110+159),(125-79,-110+137)]; LD=[(125-125,-110+129),(125-145,-110+129),(125-165,-110+129)]
p=Part('p02','P02 Pano kapağı',1,'#c9d0d6','ABS'); p.ext('z',171.5,191.5,rect(-125,-110,125,90,5),'Kapak'); p.cut('z',171.4,188.5,rect(-122,-107,122,87,3),'İç boşluk'); p.cut('z',188,192,circles(KD,22.5)+' + '+circles(LD,8),'Acil Stop, Start ve LED delikleri')
for X in S:
    for Y in S: p.ext('z',171.5,188.6,rect(min(X*122.5,X*112),min(-10+Y*97.5,-10+Y*87),max(X*122.5,X*112),max(-10+Y*97.5,-10+Y*87)),'Vida kulesi')
LV=[(X*117,-10+Y*92) for X in S for Y in S]
p.cut('z',171,192,circles(LV,4.4),'Kapak vida delikleri')
PARTS[-2].cut('z',150,172,circles(LV,4),'Kapak vida dişi')
p=Part('p03','P03 Taban plakası 230×180×3',1,'#e6dcc3','ABS',made='laser')
x0,y0=-115,-100; cc=15
PLT=[(x0+cc,y0),(115-cc,y0),(115,y0+cc),(115,80-cc),(115-cc,80),(x0+cc,80),(x0,80-cc),(x0,y0+cc)]
SP=[P_(a,b) for a,b in((106,12),(169,12),(222,12),(70,84),(146,84),(223,84))]
BTS=[(68,'U5'),(122,'U3'),(176,'U4')]
BT4=[P_(s+a,30+b) for s,_ in BTS for a in(3.5,46.5) for b in(3.5,46.5)]
XL4=[P_(110+a,4+b) for a in(4,50) for b in(5,19)]; D42=[P_(71,8),P_(99,19)]
FB=[P_(106,127.5),P_(179,127.5)]; K1H=[P_(207,126)]; K2H=[P_(48,8),P_(48,75)]; SHH=[P_(140,173.5),P_(188,173.5)]; GNH=[P_(50,175),P_(98,175)]
p.ext('z',84.5,87.5,poly(PLT)+' - '+circles(PB,5.5)+' - '+circles(SP+BT4+XL4+D42+K2H,3.2)+' - '+circles(FB+K1H+SHH+GNH,4.2),'3 mm levha')
def gland(p,sgn,y,z,g):
    d=DD[g]; af={7:15,9:19,11:22}[g]; c=[(y,z)]; o={7:6,9:8,11:9}[g]
    p.ext('x',*sorted((sgn*125,sgn*131)),f"{hexes(c,af)} - {circles(c,o)}",'Dış gövde'); p.ext('x',*sorted((sgn*131,sgn*142)),circles(c,af-1.5)+' - '+circles(c,o),'Sıkma başlığı')
    p.ext('x',*sorted((sgn*114,sgn*125)),circles(c,d)+' - '+circles(c,o),'Diş'); p.ext('x',*sorted((sgn*117,sgn*122)),f"{hexes(c,af)} - {circles(c,d-0.5)}",'Kontra somun')
p=Part('p04','P04 PG7 rakor (R1, R2, R7, R8, R9 ve A1, A2)',7,'#50565d',mass=56)
for l,sg in((SOL,1),(SAG,-1)):
    for _,o,a,g in l:
        if g==7: gland(p,sg,*gp(o,a),7)
c=AG
p.ext('x',95,101,hexes(c,15)+' - '+circles(c,6),'A1, A2 gövdesi'); p.ext('x',101,112,circles(c,13.5)+' - '+circles(c,6),'Başlık'); p.ext('x',85,95,circles(c,12.5)+' - '+circles(c,6),'Diş'); p.ext('x',87,92,hexes(c,15)+' - '+circles(c,12),'Kontra somun')
p=Part('p05','P05 PG9 rakor (R6 vana)',1,'#50565d',mass=10); gland(p,1,*gp(75,60),9)
p=Part('p06','P06 PG11 rakor (R3, R4, R5 motorlar)',3,'#50565d',mass=39)
for _,o,a,g in SOL:
    if g==11: gland(p,1,*gp(o,a),11)
p=Part('p07','P07 Nefes tapası M12',3,'#2b6cb0','PA12')
c=[gp(127,60)]; p.ext('x',-133,-125,circles(c,17),'Pano tapası'); p.ext('x',-125,-117,circles(c,12),'Diş')
p.ext('x',-103,-95,circle((160,120),17),'Akü kutusu tapası'); p.ext('x',-95,-88,circle((160,120),12),'Diş'); p.ext('y',272.5,280,circle((40,120),17),'Akü kutusu tapası'); p.ext('y',266,272.5,circle((40,120),12),'Diş')
B0=87.5
p=Part('p08','P08 Q1 DC devre kesici 25/30 A',1,'#c23b33',mass=90); p.ext('x',77,122,rect(-3,95.5,71,143.5,2),'Gövde 74×48×45'); p.ext('x',122,128,rect(0,98.5,68,140.5,2),'Panel yüzü'); p.ext('x',128,133,rect(24,108,44,122,2),'Elle açma düğmesi',renk='#f2c230')
p.ext('x',72,77,circles([(8,119),(60,119)],6),'Saplama uçları')
p=Part('p09','P09 GND barası 8 delikli pirinç (X4)',1,'#c9a13b',mass=45)
pb(p,47,168,54,14,B0,B0+8,1,'Yalıtkan ayak',renk='#3b4046'); pb(p,47,170,54,10,B0+8,B0+16,0,'Pirinç bara')
p.cut('z',B0+9,B0+17,circles([P_(53+6*i,175) for i in range(8)],3.5),'8 bağlantı deliği'); p.cut('z',B0-1,B0+17,circles(GNH,4.2),'Montaj deliği')
p=Part('p10','P10 Şönt FL-2 50 A / 75 mV (RS1)',1,'#b87333',mass=190)
pb(p,135,163,58,21,B0,B0+7,1,'Yalıtkan taban',renk='#3b4046'); pb(p,104,161,32,25,B0+7,B0+20,1,'Bakır uç 1'); pb(p,192,161,32,25,B0+7,B0+20,1,'Bakır uç 2'); pb(p,136,166,56,15,B0+11,B0+14,0,'Direnç şeridi'); pb(p,130,163,68,21,B0+5,B0+7.5,0,'Köprü')
c=[P_(114,173.5),P_(214,173.5)]; p.ext('z',B0+20,B0+25,hexes(c,13),'Kalın akım vidası'); c=[P_(130,173.5),P_(198,173.5)]; p.ext('z',B0+20,B0+23,circles(c,6),'Küçük ölçü vidası')
p.cut('z',B0-1,B0+15,circles(SHH,4.2),'Montaj deliği')
p=Part('p11','P11 4 yollu bıçak sigorta kutusu',1,'#4b5158',mass=70); pb(p,100,104,85,47,B0,B0+24,2,'Taban 85×47'); pb(p,106,110,73,32,B0+24,B0+28,1,'Sigorta yatağı')
for i in range(5): 
    x,y=P_(108+17*i,147); p.ext('z',B0+24,B0+30,circle((x,y),6),'Vidalı uç',renk='#c9ccd0')
FBC=[P_(114.5+17*i+2,126) for i in range(4)]
p.cut('z',B0-1,B0+29,circles(FB,4.2),'Montaj deliği')
p=Part('p12','P12 Bıçak sigorta F1, F2, F3 (7,5 A)',3,'#a0703c',mass=6)
for i in range(3): x,y=FBC[i]; p.box(x-2.5,y-9.5,B0+28,x+2.5,y+9.5,B0+36,1,f'F{i+1}')
p=Part('p13','P13 Bıçak sigorta F4 (2 A)',1,'#8f98a1',mass=2); x,y=FBC[3]; p.box(x-2.5,y-9.5,B0+28,x+2.5,y+9.5,B0+36,1,'F4')
p=Part('p14','P14 Hat sigorta yuvası F5, F6',2,'#d84f3f',mass=40); 
for o in(133,145.5): pb(p,200,o,34,11,B0,B0+14,2,'Yuva')
p=Part('p15','P15 Bıçak sigorta F5 (3 A), F6 (1 A)',2,'#7d58a8',mass=4)
for o in(133,145.5): pb(p,207,o+3,19,5,B0+14,B0+20,0,'Sigorta')
p=Part('p16','P16 K1 güç rölesi 24 V 40 A + soket',1,'#38424d',mass=60); pb(p,188,90,38,39,B0,B0+18,1,'Soket',renk='#7a828a'); pb(p,192,93,30,30,B0+18,B0+50,2,'Röle'); p.cut('z',B0-1,B0+18.1,circles(K1H,4.2),'Montaj deliği') 
p.cut('z',B0+5,B0+18.1,circles(K1H,8.5),'Baş yuvası')
p=Part('p17','P17 K2 röle MY4 24 V + 14 pinli soket',1,'#cdd9e3',mass=75); pb(p,33,5,30,73,B0,B0+30,1,'Soket',renk='#7a828a'); pb(p,37,27,22,28,B0+30,B0+66,1,'MY4 röle')
c=[P_(37+7.3*i,o) for i in range(4) for o in(15,20,63,68)][:14]; p.ext('z',B0+30,B0+32,circles(c,4),'14 vidalı uç',renk='#c9ccd0'); p.cut('z',B0-1,B0+33,circles(K2H,3.2),'Montaj deliği')
WG='#e8833a'
def wago(p,x1,y0,z0): p.box(x1-30,y0,z0,x1,y0+18.6,z0+5,1,'WAGO 221-415',renk=None); [p.box(x1-3.2-5.6*i-4.4,y0+1,z0+5,x1-3.2-5.6*i,y0+12,z0+8.3,0.8,'Kol') for i in range(5)]
p=Part('p18','P18 Kollu klemens WAGO 221-415 (X1, X2, X3)',5,WG,mass=20)
Z1=149.1
for sol,on,z in((56,112,B0),(56,131,B0)): x,y=P_(sol,on); wago(p,x,y,z)
U=lambda a,b:P_(66+a,8+b)
for b in(16.4,35.2,54): x,y=U(72,b); wago(p,x,y,Z1)
p=Part('p19','P19 Acil Stop butonu 22 mm (SB1)',1,'#d3261f',mass=70)
e,st=[KD[0]],[KD[1]]
p.ext('z',191.5,194,circles(e,30),'Sarı halka',renk='#f2c230'); p.ext('z',194,206,circles(e,22),'Boyun'); p.ext('z',206,217,circles(e,40),'Mantar baş'); p.ext('z',165,191.5,circles(e,22),'Dişli gövde'); p.ext('z',136.5,165,rect(e[0][0]-15,e[0][1]-15,e[0][0]+15,e[0][1]+15,2),'NC kontak bloğu',renk='#8c949c'); p.ext('z',183.5,188.5,hexes(e,28)+' - '+circles(e,21.8),'Sıkma somunu',renk='#50565d')
p=Part('p20','P20 Start butonu 22 mm, 2NO+1NC (SB2)',1,'#28a052',mass=60)
p.ext('z',191.5,194.5,circles(st,29),'Çerçeve',renk='#c9ccd0'); p.ext('z',194.5,199,circles(st,22),'Buton'); p.ext('z',160,191.5,circles(st,22),'Dişli gövde'); p.ext('z',111.5,160,rect(st[0][0]-15,st[0][1]-15,st[0][0]+15,st[0][1]+15,2),'3 kontak bloğu',renk='#8c949c'); p.ext('z',183.5,188.5,hexes(st,28)+' - '+circles(st,21.8),'Sıkma somunu',renk='#50565d')
p=Part('p21','P21 LED yuvası, contalı',3,'#d9dde0',mass=9); p.ext('z',191.5,194,circles(LD,12)+' - '+circles(LD,5),'Bilezik'); p.ext('z',176,191.5,circles(LD,8)+' - '+circles(LD,5),'Diş'); p.ext('z',184.5,188.5,hexes(LD,10)+' - '+circles(LD,7.8),'Somun')
p=Part('p22','P22 LED 5 mm: LED1 VMOT ve LED3 hata, kırmızı',2,'#ff3b30',mass=1); p.ext('z',182,195.5,circles([LD[0],LD[2]],4.9),'LED'); p.ext('z',168,182,circles([(x+d,y) for x,y in(LD[0],LD[2]) for d in(-1.27,1.27)],0.6),'Bacaklar')
p=Part('p23','P23 LED 5 mm: LED2 çalışma, yeşil',1,'#30d158',mass=0.5); p.ext('z',182,195.5,circles([LD[1]],4.9),'LED'); p.ext('z',168,182,circles([(LD[1][0]+d,LD[1][1]) for d in(-1.27,1.27)],0.6),'Bacaklar')
p=Part('p24','P24 Delikli plaket 160×80 FR4',1,'#c69c54','"FR4" (density: 1850 kg/m3)',made='saw'); x1,y0=U(0,0)
p.ext('z',147.5,Z1,rect(x1-160,y0,x1,y0+80)+' - '+circles(SP,3.2),'Plaket')
p=Part('p25','P25 Lojik GND (X5) ve 3,3 V (X6) barası',2,'#d6dbe0','"Kalaylı bakır" (density: 8900 kg/m3)',made='solder')
for b in(31,39): x,y=U(3,b); p.box(x-32,y,146.9,x,y+2,147.5,0,'Kalaylı hat')
p=Part('p26','P26 Vidalı PCB klemens 5,08 mm 2’li',10,'#3a9d5d',mass=20)
KL=[U(5+11*c,23+8*r) for c in(0,1) for r in(0,1,2)]+[U(108.5+11*c,25.2) for c in range(4)]
for x,y in KL: p.box(x-10.16,y,Z1,x,y+7.4,Z1+10,0.4,'Klemens')
p.ext('z',Z1+10,Z1+10.4,circles([(x-2.54-5.08*i,y+3.7) for x,y in KL for i in(0,1)],3.4),'Vidalar',renk='#c9ccd0')
# ================= KARTLAR =================
PCB='#1f6f4a'; BLU='#1f4f8f'; RED='#a83232'; GOLD='#d9b44a'; BLK='#30343a'; SIL='#c9ccd0'
p=Part('e01','E01 ESP32-WROOM-32D DevKitC, 38 pin (U1)',1,BLK,mass=10)
x1,y0=U(38,21); pcbz=Z1+8.5+2.5
p.box(x1-28,y0,pcbz,x1,y0+54.4,pcbz+1.6,1,'Kart 28×54')
p.box(x1-23,y0+2,pcbz+1.6,x1-5,y0+27.5,pcbz+4.8,0.5,'WROOM-32D modülü ve metal kapak',renk=SIL); p.box(x1-18,y0+48,pcbz+1.6,x1-10,y0+55.4,pcbz+4.6,0.5,'USB girişi',renk=SIL)
for c in(5,23): p.box(x1-c-2,y0+44,pcbz+1.6,x1-c+2,y0+48,pcbz+3.6,0,'EN ve BOOT düğmesi')
PIN=[(x1-1.3-25.4*s,y0+4.3+2.54*i) for s in(0,1) for i in range(19)]
p.ext('z',pcbz-2.5,pcbz,' + '.join(rect(x1-1.3-25.4*s-1.27,y0+3,x1-1.3-25.4*s+1.27,y0+51.3) for s in(0,1)),'Pin sırası gövdesi'); p.ext('z',Z1+2.5,pcbz+1.9,rects(PIN,0.64,0.64),'38 pin',renk=GOLD)
p=Part('e02','E02 Dişi pin header 19’lu (ESP32 yuvası)',2,'#454b52',mass=5); p.ext('z',Z1,Z1+8.5,' + '.join(rect(x1-1.3-25.4*s-1.27,y0+3,x1-1.3-25.4*s+1.27,y0+51.3) for s in(0,1))+' - '+rects(PIN,0.7,0.7),'Yuva')
p=Part('e03','E03 BTS7960B motor sürücü (U3, U4, U5)',3,RED,mass=200)
for s_,u in BTS:
    pb(p,s_,30,50,50,B0+3,B0+4.6,1,f'{u} kartı 50×50'); pb(p,s_+5,41,40,28,B0+10,B0+16,0,'Soğutucu tabanı',renk='#9aa4ae')
    x,y=P_(s_+5,41); p.ext('y',y,y+28,' + '.join(rect(x-40+4.2*i,B0+15.5,x-40+4.2*i+1.8,B0+43) for i in range(10)),'Soğutucu kanatları',renk='#9aa4ae')
    pb(p,s_+6,42,38,26,B0+4.6,B0+10,0,'2 × BTS7960B ve 74HC244',renk=BLK)
    pb(p,s_+6.7,70,36.6,9,B0+4.6,B0+15,0.5,'B+, B−, M+, M− vidalı klemens',renk='#3a9d5d')
    x,y=P_(s_+25,34); p.box(x-5.08,y-2.54,B0+4.6,x+5.08,y+2.54,B0+7.1,0,'2×4 sinyal başlığı',renk=BLK); p.ext('z',B0+4.6,B0+13,rects([(x-3.81+2.54*i,y-1.27+2.54*j) for i in range(4) for j in(0,1)],0.64,0.64),'8 sinyal pini',renk=GOLD)
p.cut('z',B0+2,B0+5,circles(BT4,3.2),'Montaj delikleri')
p=Part('e04','E04 2×4 pin dişi soket, kablolu',3,'#454b52',mass=6)
for s_,u in BTS: x,y=P_(s_+25,34); p.ext('z',B0+7.6,B0+21,rect(x-5.08,y-2.54,x+5.08,y+2.54)+' - '+rects([(x-3.81+2.54*i,y-1.27+2.54*j) for i in range(4) for j in(0,1)],0.8,0.8),f'{u} soketi')
p=Part('e05','E05 XL4015 dönüştürücü 24 V → 5,1 V (U2)',1,BLU,mass=22)
pb(p,110,4,54,23,B0+10,B0+11.6,0.5,'Kart 54×23'); pb(p,128,9,13,13,B0+11.6,B0+18.5,2,'Bobin',renk=BLK); x,y=P_(119,18); p.ext('z',B0+11.6,B0+21,circle((x,y-2),8),'Giriş kondansatörü',renk=SIL); x,y=P_(151,16); p.ext('z',B0+11.6,B0+21,circle((x,y),8),'Çıkış kondansatörü',renk=SIL); pb(p,142,22,10,4.5,B0+11.6,B0+21,0,'Trimpot',renk='#2f6fe0'); p.cut('z',B0+9,B0+12,circles(XL4,3.2),'Montaj delikleri')
p=Part('e06','E06 D4184 MOSFET kartı (U9)',1,PCB,mass=8); pb(p,68,5,34,17,B0+10,B0+11.6,0.5,'Kart 34×17'); pb(p,75,7,7,6.5,B0+11.6,B0+14,0,'D4184 MOSFET',renk=BLK); pb(p,84,7,7,6.5,B0+11.6,B0+14,0,'D4184 MOSFET',renk=BLK); pb(p,75,15,16,6.5,B0+11.6,B0+20,0,'Vidalı uçlar',renk='#3a9d5d'); p.cut('z',B0+9,B0+12,circles(D42,3.2),'Montaj delikleri')
p=Part('e07','E07 INA226 akım ölçer, R100 sökük (U6)',1,'#6b3fa0',mass=3)
def mod(p,a,b,w,d,npin,yp,ad):
    x,y=U(a,b); p.box(x-w,y,Z1+2.5,x,y+d,Z1+4.1,0.5,ad); P=[(x-w/2-2.54*(npin-1)/2+2.54*i,y+yp) for i in range(npin)]
    p.box(P[0][0]-1.27,y+yp-1.27,Z1,P[-1][0]+1.27,y+yp+1.27,Z1+2.5,0,'Pin gövdesi',renk=BLK); p.ext('z',Z1-3,Z1+5.5,rects(P,0.64,0.64),f'{npin} pin',renk=GOLD); return x,y,P
MP=[]
x,y,P=mod(p,5,52,26,22,8,20,'Kart 26×22'); MP+=P; p.box(x-15,y+7,Z1+4.1,x-11,y+11,Z1+5.2,0,'INA226 çipi',renk=BLK)
p=Part('e08','E08 BNO055 eğim/yön kartı (U8)',1,'#2a5fb8',mass=3); x,y,P=mod(p,129,4,28,20,8,2,'Kart 28×20'); MP+=P; p.box(x-17,y+9,Z1+4.1,x-11.8,y+12.8,Z1+5.3,0,'BNO055 çipi',renk=BLK)
p=Part('e09','E09 PC817 4 kanal optokuplör (U7)',1,PCB,mass=20); x,y=U(108,33.5); p.box(x-50,y,Z1+4,x,y+43,Z1+5.6,0.5,'Kart 50×43')
for i in range(4): p.box(x-7-11*i-6,y+18,Z1+5.6,x-7-11*i,y+24,Z1+9.2,0,f'PC817 kanal {i+1}',renk=BLK)
p.box(x-48,y+1,Z1+5.6,x-2,y+8.5,Z1+15,0,'Çıkış klemensi V1–V4, G',renk='#3a9d5d'); p.box(x-48,y+34.5,Z1+5.6,x-2,y+42,Z1+15,0,'Giriş klemensi IN1–IN4, G1–G4',renk='#3a9d5d')
PC4=[(x-3-44*i,y+12+18*j) for i in(0,1) for j in(0,1)]
p.ext('z',Z1,Z1+4,circles(PC4,5),'Kart ayakları',renk=SIL)
p=Part('e10','E10 Aktif buzzer modülü 5 V (BZ1)',1,BLK,mass=5); x,y,P=mod(p,5,3,28,15,3,2,'Kart 28×15'); MP+=P; p.ext('z',Z1+4.1,Z1+13.5,circle((x-16,y+9),11.5)+' - '+circle((x-16,y+9),2),'Buzzer')
p=Part('e11','E11 Arka kenar sensörü LR-ZB250AN (B1)',1,'#c4cace',mass=110)
p.ext('z',85,113.7,rect(-21.5,343,21.6,357.5,3),'SUS316L gövde 43,1×14,5×28,7'); p.ext('z',84.5,85,rect(-8,346,12,355,3),'Lens',renk='#5b1f1f'); p.ext('z',113.7,114.8,circles([(-9,350),(9,350)],6),'Ayar düğmeleri',renk='#e08a3c'); p.ext('z',108,126,circle((17,350),4),'Kablo çıkışı',renk=BLK)
LH=[(-12.7,89.6),(12.7,89.6)]
p.cut('y',342,349,circles(LH,2.9),'2 × M3 diş')
p=Part('e12','E12 Ön kenar mikro switch IP67 (LS1, LS2)',2,'#3a4149',mass=20)
for s in S:
    p.ext('x',*sx(s,226,232.4),rect(-296,106,-276,117,1)+' - '+circles([(-291,109),(-281.5,109)],2.2),'Gövde 20×11×6,4'); p.ext('x',*sx(s,227.5,231),poly([(-296,105.4),(-296,104.8),(-279,102.5),(-279,103.1)]),'Uzun kol',renk=SIL); p.ext('x',*sx(s,227.5,231),rect(-293,105,-291,106.1),'Tetik',renk='#e08a3c'); p.ext('x',*sx(s,227.5,231),circle((-279.5,101),4.8),'Makara',renk='#e6e6e6')
# ---- kenar algilama mekanigi
p=Part('k01','K01 Ön sensör braketi (R5-11)',2,BRKT,AL57,made='laser then bend')
HI=[(-295,),(-287,)]
for s in S:
    p.ext('y',-299,-279,poly([(s*x,z) for x,z in[(202,116),(205,116),(205,139),(238,139),(238,142),(202,142)]]),'3 mm büküm')
p.cut('x',-206,206,circle((-288,126),5.5),'Ön bar cıvata deliği')
for s in S: p.cut('x',*sx(s,202.1,205),circle((-288,126),8.6),'Havşa (basitleştirilmiş; gerçekte 90°, ≈Ø10,4)')
HP=[(s*220,y) for s in S for y in(-295,-287)]
p.cut('z',138,143,circles(HP,3.4),'Tutucu vida delikleri')
# On kenar mekanizmasi: tekerlek 10 mm dusebilir (tirnakta durur), ≈4 mm dususte switch birakir
PV=(-252,104); WH=(-302,25); PG=(-279.5,94.5)   # mafsal, tekerlek, switch pimi (y,z)
p=Part('k02','K02 Switch tutucu (3D baskı)',2,'#e08a3c','PETG',made='print')
for s in S:
    p.ext('x',*sx(s,214,226),poly([(-299,139),(-244,139),(-244,96),(-276,96),(-276,78),(-299,78)])+' - '+circle(PV,4.2)+''.join(' - '+slot((y,107),(y,111),2.3) for y in(-291,-281.5)),'Gövde, switch delikleri ±2 mm ayarlı')
    p.ext('x',*sx(s,226,235.6),circle(PV,14.8)+' - '+circle(PV,4.2),'Mafsal göbeği')
    p.ext('x',*sx(s,226,235),rect(-283,78,-273,84),'Alt durdurma tırnağı')
p.cut('z',129,140,circles(HP,4),'M3 insert yuvası')
p=Part('k03','K03 Makaralı kol (3D baskı)',2,'#e08a3c','PETG',made='print')
for s in S:
    p.ext('x',*sx(s,236,240),slot(PV,WH,12)+' + '+slot(PV,PG,8)+' - '+circles([PV,WH],4.2),'Kol')
    p.ext('x',*sx(s,227,236.5),circle(PG,8),'Switch pimi')
p=Part('k04','K04 Yumuşak makara Ø50',2,'#6f7780','TPU',made='print')
for s in S: p.ext('x',*sx(s,227,235),circle(WH,50)+' - '+circle(WH,4.2),'Makara')
p=Part('k05','K05 Arka sensör braketi (Z büküm)',1,BRKT,AL57,made='laser then bend')
p.ext('x',-26,26,poly([(300,61),(303,61),(303,79),(343,79),(343,112),(340,112),(340,82),(300,82)]),'3 mm büküm')
p.cut('y',299,304,circles([(-18,70),(18,70)],5.5),'Travers cıvata delikleri'); p.cut('y',339,344,circles(LH,3.4),'Sensör vida delikleri')
# ================= KUCUK ELEMANLAR =================
RC='#d8b98a'; DK='#2c2f33'
p=Part('r01','R01 Direnç 10 Ω (R1, R2)',2,RC,mass=0.4)
for i in(0,1): x,y=P_(131.5,157+0*i); res(p,'z',(P_(124+9*i,157)[0],P_(0,157)[1],B0+9))
p=Part('r02','R02 Direnç 1 kΩ (R3)',1,RC,mass=0.2); a=P_(196,157); res(p,'z',(a[0],a[1],B0+9))
p=Part('r03','R03 Taş direnç 100 Ω 5 W (R4)',1,'#e9e4d6',mass=6); a=P_(110,92.5); p.box(a[0]-22,a[1]-4.7,B0+0.2,a[0],a[1]+4.7,B0+9.2,1,'Taş gövde'); p.ext('x',a[0]-32,a[0]+8,circle((a[1],B0+4.7),0.8),'Bacaklar')
p=Part('r04','R04 Direnç 4,7 kΩ (R5)',1,RC,mass=0.2); a=P_(152,93); res(p,'x',(a[0],a[1],B0+3))
p=Part('r05','R05 Direnç 10 kΩ (R6–R13, R18–R22)',13,RC,mass=2.6)
for s_,k in((122,3),(176,3),(68,2)):
    for i in range(k): a=P_(s_+34+4*i,33.6); res(p,'z',(a[0],a[1],B0+11),lead=11)
STRIP=[U(45.3+4.1*i,9) for i in range(14)]
for i in range(4,8): x,y=STRIP[i]; res(p,'y',(x,y,Z1+1.7))
a=P_(96,13.5); res(p,'y',(a[0],a[1],B0+14),lead=10)
p=Part('r06','R06 Direnç 2,2 kΩ (R14–R17)',4,RC,mass=0.8)
for i in range(4): x,y=STRIP[i]; res(p,'y',(x,y,Z1+1.7))
p=Part('r07','R07 Direnç 330 Ω (R23, R24)',2,RC,mass=0.4)
for i in(12,13): x,y=STRIP[i]; res(p,'y',(x,y,Z1+1.7))
p=Part('r08','R08 Kondansatör 100 nF (C2–C5)',4,'#d98a2b',mass=1)
for i in range(8,12): x,y=STRIP[i]; p.box(x-1.3,y-2.4,Z1+2,x+1.3,y+2.4,Z1+7,0.6,'Seramik gövde'); p.ext('z',Z1-2,Z1+2,circles([(x,y-1.27),(x,y+1.27)],0.6),'Bacaklar')
p=Part('r09','R09 Kondansatör 470 µF 16 V (C1)',1,'#22466f',mass=1.5); x,y=U(123.6,9); p.ext('z',Z1,Z1+12,circle((x,y),8),'Elektrolitik gövde'); p.ext('z',Z1-3,Z1,circles([(x,y-1.75),(x,y+1.75)],0.6),'Bacaklar')
p=Part('r10','R10 Diyot 1N4007 (D1–D4)',4,DK,mass=1.6)
def dio(ax,c,L,d,lead):
    res(p,ax,c,L,d,lead,'Diyot')
a=P_(204,129.8); dio('x',(a[0],a[1]+1,B0+3),5.2,2.7,14)
a=P_(141,93); dio('x',(a[0]+3,a[1],B0+3),5.2,2.7,9)
a=P_(207,86.5); dio('x',(a[0],a[1]-0.5,B0+7),5.2,2.7,13)
a=P_(48,81); dio('x',(a[0],a[1],B0+20),5.2,2.7,13)
p=Part('r11','R11 Schottky diyot 1N5819 (D5)',1,DK,mass=0.4); x,y=U(69,50); dio('y',(x,y,Z1+1.8),5.2,2.7,12)
p=Part('r12','R12 TVS diyot 1.5KE33A (D6, D7, D8)',3,DK,mass=3.6)
for s_,u in BTS: a=P_(s_+(11 if u=='U3' else 25),81.5); dio('x',(a[0],a[1]+1.2,B0+10),9.5,5.2,19)
p=Part('r13','R13 Diyot 1N5408 (D9)',1,DK,mass=1.1); a=P_(83,24.6); dio('x',(a[0],a[1],B0+17),9.5,5.2,20)
CAPS=[(STRIP[i][0],STRIP[i][1]+d) for i in range(8,12) for d in(-1.27,1.27)]+[(U(123.6,9)[0],U(123.6,9)[1]+d) for d in(-1.75,1.75)]
[q for q in PARTS if q.id=='p24'][0].cut('z',147,Z1+0.1,circles(MP,1.1)+' + '+circles(CAPS,1),'Pin ve bacak delikleri')
# ================= CIVATA =================
BH=dict(d=5,hd=9.5,hh=2.75,sock=3)
def tn_x(p,at,s): # kiris yan kanali (x yuzu)
    pass
def group(id,ad,adet): return Part(id,ad,adet,SCR,ST)
c5=group('c01','C01 M5×8 bombe başlı: iç plaka – kiriş',8); PL=[(280,70),(160,70),(40,70),(-60,70),(-160,70)]
for s in S: bolt(c5,'x',s*202,-s,PL[:4],8,**BH)
c=group('c45','C45 M5×8 havşa başlı: iç plaka ön ucu (kasnak payı)',2)
for s in S: bolt(c,'x',s*202,-s,PL[4:],8,5,10,2.8,None,csk=True)
t=group('c02','C02 T somun M5: iç plaka – kiriş',10)
for s in S: tnut(t,'y',[a for a,_ in PL],s*199,-s,70,'dl')
t.cut('x',-200,200,circles(PL,5),'M5 diş')
c=group('c03','C03 M5×8 bombe başlı: köşebentler',16)
t=group('c04','C04 T somun M5: köşebentler',16)
KY=[(270,70),(125,70),(85,70),(-150,70)]
for s in S:
    bolt(c,'x',s*176,s,KY,8,**BH); tnut(t,'y',[a for a,_ in KY],s*179,s,70,'dl')
t.cut('x',-190,190,circles(KY,5),'M5 diş')
KX=[(168,70),(-168,70)]
for seat,sg in((277,1),(118,-1),(92,1),(-157,-1)):
    bolt(c,'y',seat,sg,KX,8,**BH)
for face,sg in((280,1),(115,-1),(95,1),(-160,-1)):
    tnut(t,'x',(-168,168),face,sg,70,'dl')
t.cut('y',94,300,circles(KX,5),'M5 diş'); t.cut('y',-172,-159,circles(KX,5),'M5 diş')
c=group('c05','C05 M5×8 bombe başlı + pul: üst tabla',6); bolt(c,'z',82.5,-1,TB[:6],8,**BH); washer(c,'z',81.5,82.5,TB[:6],10,5.3)
c=group('c46','C46 M5×10 bombe başlı + pul: sıçrama perdesi ve tabla',2); bolt(c,'z',84,-1,TB[6:],10,**BH); washer(c,'z',83,84,TB[6:],10,5.3)
t=group('c06','C06 T somun M5: üst tabla',8)
for s in S: tnut(t,'y',(80,-40,-165),80,-1,s*189,'ld')
tnut(t,'x',(-90,90),80,-1,-170,'ld'); t.cut('z',70,81,circles(TB,5),'M5 diş')
c=group('c07','C07 M5×8 bombe başlı: akü tepsisi',4); bolt(c,'z',82,-1,TT,8,**BH)
t=group('c08','C08 T somun M5: akü tepsisi',4)
for y in(290,105): tnut(t,'x',(-80,80),80,-1,y,'ld')
t.cut('z',70,81,circles(TT,5),'M5 diş')
c=group('c09','C09 M5×8 bombe başlı: motor braketi – kiriş',4); bolt(c,'z',57,1,MF,8,**BH)
t=group('c10','C10 T somun M5: motor braketi – kiriş',4)
for s in S: tnut(t,'y',(226,256),60,1,s*189,'ld')
t.cut('z',59,70,circles(MF,5),'M5 diş')
c=group('c11','C11 M5×20 havşa başlı: ön bar uçları',2)
for s in S: bolt(c,'x',s*205,-s,[(-288,126)],20,5,10,2.8,None,csk=True)
c=group('c12','C12 M5×50 bombe başlı: ara borular',6)
for s in S: bolt(c,'x',s*241,-s,AB,50,**BH)
c=group('c13','C13 M5 fiberli somun: ara borular',6)
for s in S: nut(c,'x',*sx(s,193,198),AB,8,5)
c=group('c14','C14 M5 pul: ara borular',12)
for s in S: washer(c,'x',*sx(s,240,241),AB,10,5.3); washer(c,'x',*sx(s,198,199),AB,10,5.3)
KF=[(272,36),(236,36)]
c=group('c15','C15 M5×25 havşa başlı: KFL08',4)
for s in S: bolt(c,'x',s*202,-s,KF,25,5,10,2.8,None,csk=True)
c=group('c16','C16 M5 fiberli somun: KFL08',4)
for s in S: nut(c,'x',*sx(s,180,185),KF,8,5)
M4=dict(d=4,hd=7.6,hh=2.2,sock=2.5)
c=group('c17','C17 M4×10 bombe başlı: palet motorları',8)
for s in S: bolt(c,'x',s*163,-s,MH,10,**M4)
c=group('c18','C18 M4×16 bombe başlı: fırça motoru',4); bolt(c,'x',202,-1,FH,16,**M4)
c=group('c19','C19 M8×55 bombe başlı: avara aksı',2)
AV=[(-146,36)]; M8=dict(d=8,hd=14,hh=4.4,sock=5)
for s in S: bolt(c,'x',s*241.6,-s,AV,55,**M8)
c=group('c20','C20 M8 fiberli somun: avara aksı, sağ kol',3)
for s in S: nut(c,'x',*sx(s,189.4,197.4),AV,13,8)
nut(c,'x',-197.4,-189.4,[(-190,126)],13,8)
c=group('c21','C21 M8 pul: avara aksı, sağ kol',10)
for s in S:
    for a in((240,241.6),(235.2,236.8),(202.2,203.8),(197.4,199)): washer(c,'x',*sx(s,*a),AV,16,8.4)
washer(c,'x',-234.7,-233.1,[(-190,126)],16,8.4); washer(c,'x',-199,-197.4,[(-190,126)],16,8.4)
c=group('c22','C22 M8×50 bombe başlı: sağ fırça kolu mafsalı',1); bolt(c,'x',-234.7,1,[(-190,126)],50,**M8)
SB=[(s*219.5,254) for s in S]
c=group('c23','C23 M4×20 setuskur: tahrik kasnağı',4); c.ext('z',40.1,60,circles(SB,4),'Üst setuskur'); c.ext('z',12,31.9,circles(SB,4),'Alt setuskur')
c=group('c47','C47 M4 somun: tahrik kasnağı setuskuru',4); nut(c,'z',45.7,48.9,SB,7,4); nut(c,'z',23.1,26.3,SB,7,4)
c=group('c24','C24 M5×20 inox + contalı pul + fiberli somun: pano – tabla',4); bolt(c,'z',89,-1,PB,20,**BH); washer(c,'z',87.5,89,PB,12,5.3,'Contalı pul')
nut(c,'z',74,79,PB,8,5); washer(c,'z',79,80,PB,10,5.3)
c=group('c25','C25 M5×12 + pul + fiberli somun: akü kutusu – tepsi',4); bolt(c,'z',28,-1,BB,12,**BH); washer(c,'z',27,28,BB,10,5.3); nut(c,'z',17,22,BB,8,5)
c=group('c26','C26 M5×8 bombe başlı: arka sensör braketi',2); SS=[(-18,70),(18,70)]; bolt(c,'y',303,-1,SS,8,**BH)
t=group('c27','C27 T somun M5: arka braket, nozul plakası, hortum kelepçesi',7); tnut(t,'x',(-18,18),300,-1,70,'dl'); 
tnut(t,'x',[x for x,_ in NK],-298,1,126,'dl'); tnut(t,'y',(233,),80,-1,-189,'ld')
t.cut('y',290,301,circles(SS,5),'M5 diş'); t.cut('y',-299,-289,circles(NK,5),'M5 diş'); t.cut('z',70,81,circle((-189,233),5),'M5 diş')
c=group('c28','C28 M5×8 bombe başlı: nozul plakası ve hortum kelepçesi',5); bolt(c,'y',-301,1,NK,8,**BH); bolt(c,'z',83,-1,[(-189,233)],8,**BH)
c=group('c48','C48 M8×12 bombe başlı: nozul borusu kelepçesi',2); bolt(c,'y',-298,-1,PK,12,**M8)
M3=dict(d=3,hd=5.7,hh=1.65,sock=2)
c=group('c29','C29 M3×8: arka sensör',2); bolt(c,'y',340,1,LH,8,**M3)
c=group('c30','C30 M3×10: switch tutucu',4); bolt(c,'z',142,-1,HP,10,**M3)
c=Part('c31','C31 M3 pirinç insert: switch tutucu',4,'#c9a13b','360 brass'); c.ext('z',132.5,138.5,circles(HP,4)+' - '+circles(HP,3),'Insert')
c=group('c32','C32 M2×25 + somun: mikro switch',4)
for s in S: bolt(c,'x',s*232.4,-s,[(-291,109),(-281.5,109)],25,1.9,3.5,1.3,None); nut(c,'x',*sx(s,212.4,214),[(-291,109),(-281.5,109)],4,1.8)
c=group('c33','C33 M4×30 ve M4×20: makaralı kol mafsalı ve makara aksı',4)
for s in S: bolt(c,'x',s*240,-s,[PV],30,**M4); bolt(c,'x',s*240,-s,[WH],20,**M4)
c=group('c34','C34 M4 fiberli somun: makaralı kol',4)
for s in S: nut(c,'x',*sx(s,209,214),[PV],7,4); nut(c,'x',*sx(s,221,226),[WH],7,4)
c=group('c35','C35 M4×12 + fiberli somun: vana braketi',2); bolt(c,'z',84,-1,VB,12,**M4); nut(c,'z',75,80,VB,7,4)
c=group('c36','C36 M4×20 kapak vidası: pano',4); bolt(c,'z',191.5,-1,LV,30,4,7,2.4,None)
c=Part('c37','C37 M3 aralık 60 mm (50 + 10): plaket ayağı',6,'#cbb46a','360 brass'); c.ext('z',B0,147.5,hexes(SP,5.5)+' - '+circles(SP,3),'Aralık')
c=group('c38','C38 M3×8: plaket ayakları, alt ve üst',12); bolt(c,'z',84.5+1.7,1,SP,6.3,3,0.02,0.01,None) if False else c.ext('z',84.6,93,circles(SP,3),'Alttan havşa başlı M3'); bolt(c,'z',Z1,-1,SP,6,**M3)
c=Part('c39','C39 M3 aralık 3 mm: BTS7960',12,'#e8e8e4','PA12'); c.ext('z',B0,B0+3,circles(BT4,6)+' - '+circles(BT4,3.2),'Pul')
c=group('c40','C40 M3×12: BTS7960',12); bolt(c,'z',B0+4.6,-1,BT4,7.5,**M3)
c=Part('c41','C41 M3 aralık 10 mm: XL4015, D4184',6,'#cbb46a','360 brass'); c.ext('z',B0,B0+10,hexes(XL4+D42,5)+' - '+circles(XL4+D42,3),'Aralık')
c=group('c42','C42 M3×6: XL4015, D4184 (alt ve üst)',12); bolt(c,'z',B0+11.6,-1,XL4+D42,5,**M3); c.ext('z',84.6,B0+4,circles(XL4+D42,3),'Alttan havşa başlı M3')
c=group('c43','C43 M4: sigorta kutusu 2, şönt 2, GND barası 2, K1 1',7)
bolt(c,'z',B0+28,-1,FB,31,4,7,2.4,None); bolt(c,'z',B0+14,-1,SHH,17,4,7,2.4,None); bolt(c,'z',B0+16,-1,GNH,19,4,7,2.4,None); bolt(c,'z',B0+5,-1,K1H,8,4,7,2.4,None)
c=group('c44','C44 M3×35: K2 soketi',2); bolt(c,'z',B0+30,-1,K2H,33,**M3)
