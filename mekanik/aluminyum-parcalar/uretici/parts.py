# Aluminyum parca tanimlari. Olculer geo.py'den okunur (mm).
import sys, math
sys.dont_write_bytecode=True
import os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../bom/uretici'))
import geo
from core import PARTS
G={p.id:p for p in PARTS}
K=0.42
RHO=2.70e-6
class Flat:
    kind='flat'
    def __init__(s,id,ad,adet,t,outline,holes,slots=(),**k):
        s.id,s.ad,s.adet,s.t,s.outline,s.holes,s.slots=id,ad,adet,t,outline,holes,slots; s.__dict__.update(k)
class Bent:
    """path: sac yuzunun keskin koseli hatti; side=+1 kalinlik hattin solunda, -1 saginda. holes: (seg, mesafe, en, cap, lazer capi, not)"""
    kind='bent'
    def __init__(s,id,ad,adet,t,path,side,width,holes,**k):
        s.id,s.ad,s.adet,s.t,s.path,s.side,s.width,s.bh=id,ad,adet,t,path,side,width,holes; s.R=t; s.__dict__.update(k)
        P=path; n=len(P)-1; s.BA=math.pi/2*(s.R+K*t)
        seg=[math.dist(P[i],P[i+1]) for i in range(n)]
        s.inner=[]
        for i in range(1,n):
            ax,ay=P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]; bx,by=P[i+1][0]-P[i][0],P[i+1][1]-P[i][1]
            turn=1 if ax*by-ay*bx>0 else -1
            s.inner.append(turn!=side)      # hat bukumun ic yuzunde mi
        sb=[0]+[s.R if q else s.R+t for q in s.inner]+[0]
        s.seg=seg; s.start=[]; v=0; s.bends=[]
        for i in range(n):
            s.start.append(v-sb[i])          # p_i noktasinin acinimdaki yeri
            v+=seg[i]-sb[i]-sb[i+1]
            if i<n-1: s.bends.append((v,v+s.BA)); v+=s.BA
        s.L=v
        s.outline=[(0,0),(width,0),(width,v),(0,v)]
        s.holes=[(w,s.start[i]+d,D,Dl,nt) for i,d,w,D,Dl,nt in holes]; s.slots=()
    def section(s):
        P=s.path;t=s.t;sd=s.side;n=len(P)
        def nrm(a,b):
            L=math.dist(a,b);return (-(b[1]-a[1])/L*sd*t,(b[0]-a[0])/L*sd*t)
        N=[nrm(P[i],P[i+1]) for i in range(n-1)]
        B=[(P[0][0]+N[0][0],P[0][1]+N[0][1])]+[(P[i][0]+N[i-1][0]+N[i][0],P[i][1]+N[i-1][1]+N[i][1]) for i in range(1,n-1)]+[(P[-1][0]+N[-1][0],P[-1][1]+N[-1][1])]
        r=[0]+[s.R if q else s.R+t for q in s.inner]+[0]; rb=[0]+[s.R+t if q else s.R for q in s.inner]+[0]
        return P+B[::-1], r+rb[::-1]
def H(x,y,D,Dl=None,nt=''): return (x,y,D,Dl or D,nt)
def uniq(l): return sorted(set((round(a,4),round(b,4)) for a,b in l))
ALM3='Al 5754-H111, 3 mm'
# --- duz saclar: M01/M02 resimde sag taraf on, x=296-y / 276-y, y=z-14
f1=lambda y,z:(296-y,z-14)
f2=lambda y,z:(276-y,z-14)
AB=geo.AB
m01=Flat('M01','İç yan plaka',2,3,[f1(*p) for p in geo.IN],
 [H(*f1(254,36),16,nt='tahrik mili geçer (boşluklu)')]+[H(*f1(y,36),5.2,nt='yatak KFL08, HAVŞA Ø10,4×90°') for y in(272,236)]
 +[H(*f1(*p),5.5,nt='ara boru') for p in AB]+[H(*f1(*p),5.5,nt='yan kiriş') for p in geo.PL[:4]]+[H(*f1(*geo.PL[4]),5.5,nt='yan kiriş, HAVŞA Ø10,4×90°')]
 +[H(*f1(-190,126),12,nt='fırça motoru mili'),H(*f1(-288,126),6.5,nt='ön bar')]+[H(*f1(*p),4.5,nt='fırça motoru, gerçek motorla doğrula') for p in geo.FH],
 [(*f1(-138,36),*f1(-154,36),8.5,'kayış gergi yarığı'),(*f1(140,36),*f1(84,36),28,'pencere'),(*f1(24,36),*f1(-32,36),28,'pencere')],
 csk=[f1(272,36),f1(236,36),f1(-160,70)],mal=ALM3,geo='m01')
m02=Flat('M02','Dış yan plaka',2,3,[f2(*p) for p in geo.OUT],
 [H(*f2(254,36),16,15.5,'RULMAN YUVASI: lazer Ø15,5, sonra Ø16 H7 rayba')]+[H(*f2(*p),5.5,nt='ara boru') for p in AB],
 [(*f2(-138,36),*f2(-154,36),8.5,'kayış gergi yarığı'),(*f2(140,36),*f2(84,36),28,'pencere'),(*f2(24,36),*f2(-32,36),28,'pencere')],mal=ALM3,geo='m02')
f6=lambda x,y:(x+198,94-y)
m06=Flat('M06','Üst tabla',1,1.5,[f6(*p) for p in[(-198,94),(198,94),(198,-180),(-198,-180)]],
 [H(*f6(*p),5.5,nt='çerçeve') for p in geo.TB]+[H(*f6(*p),5.5,nt='elektrik panosu') for p in geo.PB]+[H(*f6(*p),4.5,nt='vana braketi') for p in geo.VB]+[H(*f6(s*150,60),32,nt='kablo geçişi') for s in(1,-1)],mal='Al 5754-H111, 1,5 mm',geo='m06')
D=math.dist((-190,126),(-235,45))
f03=Flat('F03','Fırça kolu',2,5,None,[H(12,12,16,15.5,'RULMAN YUVASI: lazer Ø15,5, sonra Ø16 H7 rayba'),H(12+D,12,16,15.5,'RULMAN YUVASI: lazer Ø15,5, sonra Ø16 H7 rayba')],stad=(D,24),mal='Al 5754-H111, 5 mm',geo='f03')
# --- bukumlu
pre='lazerde Ø3 ön delik, BÜKÜMDEN SONRA aç'
m08=Bent('M08','Motor braketi',2,3,[(160,14),(160,60),(199,60)],-1,58,
 [(0,22,42,14,14,'motor mili')]+[(0,z-14,y-212,4.5,3 if z>40 else 4.5,'motor, '+(pre if z>40 else 'M4')) for y,z in geo.MH]+[(1,29,y-212,5.5,5.5,'yan kiriş') for y in(226,256)],mal=ALM3,geo='m08',pair=True)
ys=uniq((y,0) for _,y in geo.TT)
m07=Bent('M07','Akü tepsisi',1,2,[(299,82),(275,82),(275,24),(120,24),(120,82),(96,82)],-1 if False else 1,196,
 [((0,299-y) if y>200 else (4,120-y))+(x+98,5.5,5.5,'travers') for x,y in geo.TT]+[(2,275-y,x+98,5.5,5.5,'akü kutusu') for x,y in geo.BB],mal='Al 5754-H111, 2 mm',geo='m07')
m12=Bent('M12','Sıçrama perdesi',1,1.5,[(-160,83),(-178.5,83),(-178.5,170),(-195,170)],1,320,
 [(0,10,x+160,5.5,5.5,'tabla') for x in(90,-90)]+[(1,25,200,20,20,'hortum')],mal='Al 5754-H111, 1,5 mm',geo='m12')
k05=Bent('K05','Arka sensör braketi',1,3,[(300,61),(300,82),(340,82),(340,112)],-1,52,
 [(0,9,x+26,5.5,3,'travers, '+pre) for x in(-18,18)]+[(2,z-82,x+26,3.4,3,'sensör M3, '+pre) for x,z in geo.LH],mal=ALM3,geo='k05')
s05=Flat('S05','Nozul borusu taşıyıcı plakası',2,3,[(0,0),(50,0),(50,52),(0,52)],
 [H(25+d,10,5.5,nt='ön bar') for d in(-16,16)]+[H(25,39,8.5,nt='boru kelepçesi, M8')],mal=ALM3,geo='s05')
k01=Bent('K01','Ön sensör braketi',2,3,[(202,116),(202,142),(238,142)],-1,20,
 [(0,10,11,5.5,5.5,'ön bar, HAVŞA Ø10,4×90° (bükümün iç tarafından)')]+[(1,18,y+299,3.4,3.4,'switch tutucu') for y in(-295,-287)],mal=ALM3,geo='k01',pair=True,bcsk=[(0,10,11)])
FL=[m01,m02,m06,f03,s05]; BN=[m08,m12,m07,k05,k01]
GRUP2=[m01,m02,m06,f03,m08,m12]; BEK=[m07,k01,k05,s05]
