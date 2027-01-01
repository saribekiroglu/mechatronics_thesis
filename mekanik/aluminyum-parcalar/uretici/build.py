from draw import *
import ezdxf, shutil, sys
O='/home/user/al/out'; shutil.rmtree(O,ignore_errors=True)
D1=O+'/1_USTAYA_VER'; D2=O+'/BEKLEYEN_kestirme'
for d in(D1+'/1_profil_ve_boru',D1+'/2_lazer_ve_bukum/dxf',D1+'/2_lazer_ve_bukum/step',D2+'/dxf',D2+'/step'): os.makedirs(d)
GRN=(.10,.42,.25);BLU=(.10,.30,.55);RED=(.72,.12,.10)
g1='1. TUR: HEMEN YAPTIRILABİLİR'; g2='2. TUR: ALINAN PARÇALAR ÖLÇÜLÜP ONAYLANINCA KESİLECEK'; g3='BEKLİYOR, KESMEYİN. Karar bekleyen taslak'
kk='Keskin kenarlar ve delik ağızları çapaksız olacak (0,3–0,5 mm kırılacak).'
bk='Bitmiş ölçü esastır. Açınım R = sac kalınlığı ve K = 0,42 ile hesaplandı; tezgâhınızın payı farklıysa açınımı siz düzeltin.'
# ---- profil
def sigma(s,cx,cy,k,core=4.2):
    q=lambda rot:[(cx+k*(a*x+b*y),cy+k*(c*x+d*y)) for x,y in[(-3.1,10),(-3.1,8.2),(-5.5,8.2),(-5.5,6.5),(-2.5,3.8),(2.5,3.8),(5.5,6.5),(5.5,8.2),(3.1,8.2),(3.1,10)] for a,b,c,d in[[(1,0,0,1),(0,1,-1,0),(-1,0,0,-1),(0,-1,1,0)][rot]]]
    P=[]
    for i,cor in enumerate([(10,10),(10,-10),(-10,-10),(-10,10)]): P+=q(i)+[(cx+k*cor[0],cy+k*cor[1])]
    s.lw(.4); s.poly(P); s.circ(cx,cy,core/2*k)
def tube(s,x,y,L,d,di,k,name,adet,tol):
    s.lw(.45); s.c.rect(x*U,(y-d/2*k)*U,L*k*U,d*k*U); s.lw(.2,(0,0,0),(2,1)); s.line(x,y+di/2*k,x+L*k,y+di/2*k); s.line(x,y-di/2*k,x+L*k,y-di/2*k); s.lw(.12,(.3,.3,.3),(5,1,1,1)); s.line(x-4,y,x+L*k+4,y)
    s.hdim(x,x+L*k,y-d/2*k,y-d/2*k-9,tr(L)+' '+tol); cx=x+L*k+45; s.lw(.45); s.circ(cx,y,d/2*k); s.circ(cx,y,di/2*k); s.text(cx+d/2*k+5,y+1,f'dış Ø{tr(d)}',3); s.text(cx+d/2*k+5,y-4,f'iç Ø{tr(di)}',3); s.text(x,y+d/2*k+5,name,3.6,'B'); s.text(x+L*k+45,y+d/2*k+5,adet,3.6,'B',al='c')
def profil(s):
    s.frame('P-01','Sigma profil kesim listesi','20×20 sigma, kanal 6','6 parça, listeye bak','1:3 / 2:1',g1,GRN); k=1/3
    y=255
    for no,ad,L,n,nt in(('M03','Yan kiriş',480,2,'iki uç düz kesim, delik yok'),('M04','Travers',358,3,'üçü birbirine eşit olacak (fark en çok 0,1)'),('M05','Ön bar',398,1,'İKİ UÇTA göbek deliğine M5 diş, en az 20 mm derin')):
        s.text(20,y,f'{no}  {ad}',4,'B'); s.text(78,y,f'{n} adet',4,'B'); s.text(108,y,nt,3); yy=y-14; s.lw(.45); s.c.rect(20*U,yy*U,L*k*U,20*k*U); s.lw(.15); [s.line(20,yy+20*k*f,20+L*k,yy+20*k*f) for f in(.345,.655)]
        if no=='M05':
            s.lw(.2,(0,0,0),(1.2,.6))
            for a,b in((20,20+20*k),(20+L*k-20*k,20+L*k)): s.line(a,yy+10*k+.8,b,yy+10*k+.8); s.line(a,yy+10*k-.8,b,yy+10*k-.8)
            s.text(23+L*k,yy+2,'M5 × 20 derin (iki uç)',3,'B')
        s.hdim(20,20+L*k,yy,yy-7,f'{L} ±0,2'); y-=46
    sigma(s,330,215,2.4); s.hdim(330-24,330+24,215-24,215-34,'20'); s.vdim(191,239,306,297,'20'); s.text(330,246,'Kesit',3.4,'B',al='c'); s.lw(.13); s.line(332,217,362,232); s.text(363,231,'göbek deliği Ø4,2',2.9); s.text(363,226.5,'(M5 diş için)',2.9); s.text(363,247,'kanal ağzı 6 mm',2.9); s.lw(.13); s.line(330,239,362,247.5)
    s.notes(232,165,175,['Boylar tam kesilecek. Testere payını siz ekleyin; bitmiş boy yazan ölçüdür.','Uçlar profile dik, 90° ±0,5°. Kesimden sonra çapak alınacak, kanal içinde talaş kalmayacak.','M05: M5 kılavuz için göbek deliği Ø4,2 olmalı. Profilin göbek deliği Ø5 veya daha büyükse M5 diş tutmaz; diş açmadan müşteriye haber verin.','Toplam net boy: 2 × 480 + 3 × 358 + 1 × 398 = 2432 mm. 3 metrelik tek boydan çıkar.'])
    s.text(20,105,'3 m boydan kesim sırası',3.4,'B'); x=20; kk_=190/3000
    s.lw(.3)
    for nm,L in(('M03',480),('M03',480),('M05',398),('M04',358),('M04',358),('M04',358)): s.c.rect(x*U,92*U,L*kk_*U,8*U); s.text(x+L*kk_/2,95,nm,2.7,al='c'); s.text(x+L*kk_/2,87.5,str(L),2.6,al='c'); x+=(L+3)*kk_
    s.c.setFillColorRGB(.88,.88,.88); s.c.rect(x*U,92*U,(210-x)*U,8*U,fill=1); s.text((x+210)/2,95,'artan ≈550',2.5,al='c'); s.text(20,81,'Her kesimde 3 mm testere payı hesaba katıldı.',2.7); s.c.showPage()
def boru(s):
    s.frame('P-02','Ara borular ve burçlar','Alüminyum 6xxx','9 parça, listeye bak','2:1',g1,GRN)
    tube(s,30,240,35,10,5.5,2,'M09  Ara boru','6 adet','±0,1'); tube(s,30,180,17,12,8.5,2,'T09  Avara iç burcu','2 adet','±0,1'); tube(s,30,120,25,12,8.5,2,'F10  Sağ kol burcu','1 adet','±0,1')
    s.notes(232,240,175,['Malzeme: 6061, 6082 veya 6060 alüminyum boru ya da dolu çubuk.','Alınlar eksene dik ve paralel olacak, çapak alınacak.','M09: altısının boyu birbirine eşit olacak (fark en çok 0,1). Boy, iki yan plaka arasındaki mesafeyi belirliyor.','M09 iç çapı Ø5,5–Ø6,2 arasında olabilir (içinden M5 cıvata geçer). Hazır Ø10 × 2 boru (iç Ø6) olur.','T09 ve F10 iç çapı Ø8,4–Ø9 arasında olabilir (içinden M8 geçer). Hazır Ø12 × 1,5 boru (iç Ø9) olur.','T09 rulman iç bileziklerine dayanır. Dış çap Ø12’yi geçmesin.']); s.c.showPage()
A='2 (1 sağ, 1 sol)'
pf=D1+'/1_profil_ve_boru/Profil_ve_boru_cizimleri.pdf'; s=Sheet(pf); profil(s); boru(s); s.c.save()
def lazer(s):
    m01.ty=118; page_flat(s,m01,.5,42,180,'1:2',g2,BLU,A,['Lazer kesimi iki parçada da AYNI. Fark havşada: SAĞ plakada havşa bu bakılan yüzde, SOL plakada arka yüzde.','Havşa: 3 delik (B’nin ikisi ve E). 90°, ağız çapı Ø10,4, M5 havşa başlı cıvata yüzeyle sıfır oturacak.','H delikleri fırça motoruna, B delikleri KFL08 yatağa göre. Kesimden önce gerçek parçayla doğrulanacak.',kk],iso=(320,128,120,26),ny=108); s.c.showPage()
    m02.ty=130; page_flat(s,m02,.5,60,200,'1:2',g2,BLU,'2 (aynı)',['İki parça aynı, sağ sol farkı yok.','A deliği rulman yuvası (F688ZZ, dış Ø16). DXF’te Ø15,5; sonra Ø16 H7 rayba ile açılacak. Rulman elle bastırınca sıkı girmeli.',kk],iso=(330,140,110,40),ny=100); s.c.showPage()
    m06.ty=112; page_flat(s,m06,.4,60,150,'1:2,5',g2,BLU,'1',['Düz sac, büküm yok.','B delikleri elektrik panosuna, C delikleri vana braketine göre. Pano kesimden önce ölçülecek.','D deliklerine kablo bileziği takılacak, kenarı çapaksız olsun.',kk],iso=(335,190,120,70),ny=108); s.c.showPage()
    f03.ty=130; page_flat(s,f03,1,60,195,'1:1',g2,BLU,'2 (aynı)',['İki parça aynı.','Delikler rulman yuvası (F688ZZ, dış Ø16). DXF’te Ø15,5; sonra Ø16 H7 rayba ile açılacak.','İki delik arası 92,66 ±0,1. İki kolda da aynı olmalı.',kk],iso=(330,160,100,55),ny=110); s.c.showPage()
    page_bent(s,m08,1,1,45,185,190,170,'1:1',g2,BLU,A,['Açınım iki parçada da AYNI, büküm yönü ters. Bu görünüşte SOL parçanın kulağı sana doğru (yukarı), SAĞ parçanınki arkaya (aşağı) bükülür. İkisi birbirinin aynadaki hâli. Perspektif SAĞ parçayı gösterir.','Kod C: iki delik büküme çok yakın. Lazerde Ø3 ön delik açılır, BÜKÜMDEN SONRA matkapla Ø4,5 yapılır.','Motor delikleri kesimden önce gerçek motorla doğrulanacak.',bk,kk],[('h',160,199,60,8),('v',14,60,160,-9)],iso=(350,215,70,60),ty=135,ny=112); s.c.showPage()
    page_bent(s,m12,1,.5,45,155,150,176,'1:1 / 1:2',g2,BLU,'1',['Hortum deliği (B) ortada değil, bu yüzden büküm yönü önemli: bu görünüşte ilk büküm arkaya (aşağı), ikinci büküm sana doğru (yukarı).',bk,kk],[('h',-195,-178.5,170,8),('h',-180,-160,81.5,-9),('v',81.5,170,-160,9)],iso=(355,142,80,55),ty=116,ny=100); s.c.showPage()
    page_bent(s,m07,.5,.4,40,205,200,133,'1:2 / 1:2,5',g2,BLU,'1',['Tepsinin içine 190 × 150 mm taban ölçülü akü kutusu oturacak. Kesimden önce gerçek kutuyla doğrulanacak.',bk,kk],[('h',96,299,82,9),('h',118,277,22,-9),('v',22,82,96,-8)],iso=(365,205,75,55),ty=112,ny=98); s.c.showPage()
def bekleyen(s):
    page_bent(s,k01,1,1,45,185,190,178,'1:1',g3,RED,A,['KARAR BEKLİYOR: ön kenar sensörü düzeni (karar #25) kesinleşmedi.','Açınım iki parçada da AYNI, büküm yönü ters: bu görünüşte SOL parçanın kulağı sana doğru, SAĞ parçanınki arkaya bükülür. Perspektif SAĞ parçayı gösterir.','Havşa iki parçada da bükümün İÇ tarafından açılır.',bk,kk],[('h',202,238,142,8),('v',116,142,202,-9)],iso=(350,200,70,60),ty=125,ny=112); s.c.showPage()
    page_bent(s,k05,1,1,45,185,185,170,'1:1',g3,RED,'1',['KARAR BEKLİYOR: arka kenar sensörü düzeni (karar #25) kesinleşmedi.','Delikler büküme yakın. Lazerde Ø3 ön delik açılır, bükümden sonra yazan çapa getirilir.',bk,kk],[('h',300,343,82,8),('v',61,82,300,-9),('v',79,112,343,9)],iso=(355,205,70,65),ty=125,ny=108); s.c.showPage()
    s05.ty=125; page_flat(s,s05,1.5,90,175,'1,5:1',g3,RED,'2 (aynı)',['ÖLÇÜ BEKLİYOR: nozul gövdesi ve M8 somunlu kelepçe alınıp ölçülmeden kesilmeyecek. Ölçü tutarsa 2. tur lazer siparişine eklenecek.','Düz sac, büküm yok. İki parça aynı.',kk],iso=(330,170,90,60),ny=110); s.c.showPage()
for f,fn in((D1+'/2_lazer_ve_bukum/Lazer_ve_bukum_cizimleri.pdf',lazer),(D2+'/Bekleyen_cizimler_KESME.pdf',bekleyen)): s=Sheet(f); fn(s); s.c.save()
# ---- DXF + STEP
def dxf(p,f):
    d=ezdxf.new('R2010'); d.units=4; m=d.modelspace(); d.layers.add('KESIM',color=7); d.layers.add('BUKUM_KESME',color=5); a={'layer':'KESIM'}
    if getattr(p,'stad',0):
        x1=12+p.stad[0]; m.add_line((12,0),(x1,0),a);m.add_line((12,24),(x1,24),a);m.add_arc((12,12),12,90,270,dxfattribs=a);m.add_arc((x1,12),12,270,90,dxfattribs=a)
    else: m.add_lwpolyline(p.outline,close=True,dxfattribs=a)
    for x,y,_,Dl,_ in p.holes: m.add_circle((x,y),Dl/2,a)
    for x0,y0,x1,y1,w,_ in p.slots:
        x0,x1=min(x0,x1),max(x0,x1);r=w/2; m.add_line((x0,y0-r),(x1,y0-r),a);m.add_line((x0,y0+r),(x1,y0+r),a);m.add_arc((x0,y0),r,90,270,dxfattribs=a);m.add_arc((x1,y0),r,270,90,dxfattribs=a)
    if p.kind=='bent':
        for q,w in p.bends: m.add_line((0,(q+w)/2),(p.width,(q+w)/2),{'layer':'BUKUM_KESME'})
    d.saveas(f)
slug=lambda t:t.translate(str.maketrans('çğıöşüİÇĞÖŞÜ ','cgiosuICGOSU_'))
for l,d in((GRUP2,D1+'/2_lazer_ve_bukum'),(BEK,D2)):
    for p in l:
        t=tr(p.t).replace(',','.'); base=f'{p.id}_{slug(p.ad)}_{t}mm_{p.adet}adet'; dxf(p,f'{d}/dxf/{base}.dxf')
        prs=[('SAG',False),('SOL',True)] if p.id in('M01','M08','K01') else [('',False)]
        for sfx,lf in prs:
            # x>0 kesiti (x,z,y) eksenlerinde uzatildigi icin taban hali SAG parcadir
            b=solid(p,lf); v=b.val(); assert v.isValid() and len(b.solids().vals())==1
            cq.exporters.export(b,f'{d}/step/{p.id}_{slug(p.ad)}{"_"+sfx if sfx else ""}.step')
        print(p.id,round(v.Volume()*RHO*1000),'g/adet')
