from solid import *
import re, os, datetime
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm as U
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
for n,f in(('S','DejaVuSans'),('B','DejaVuSans-Bold')): pdfmetrics.registerFont(TTFont(n,f'/usr/share/fonts/truetype/dejavu/{f}.ttf'))
W,Hh=420,297
def tr(v,d=1):
    s=f'{v:.{d}f}'.rstrip('0').rstrip('.') if d else f'{v:.0f}'
    return s.replace('.',',')
class Sheet:
    def __init__(s,path): s.c=canvas.Canvas(path,pagesize=(W*U,Hh*U)); s.c.setAuthor('GES robotu Rev5'); s.c.setTitle('GES robotu Rev5, alüminyum parçalar')
    def lw(s,w,col=(0,0,0),dash=None): s.c.setLineWidth(w*U); s.c.setStrokeColorRGB(*col); s.c.setDash(*( [[x*U for x in dash]] if dash else []))
    def line(s,x0,y0,x1,y1): s.c.line(x0*U,y0*U,x1*U,y1*U)
    def text(s,x,y,t,h=3,f='S',al='l',rot=0,col=(0,0,0)):
        c=s.c; c.saveState(); c.setFillColorRGB(*col); c.translate(x*U,y*U); c.rotate(rot); c.setFont(f,h*1.35*U)
        {'l':c.drawString,'c':c.drawCentredString,'r':c.drawRightString}[al](0,0,t); c.restoreState()
    def width(s,t,h,f='S'): return pdfmetrics.stringWidth(t,f,h*1.35)
    def wrap(s,t,h,w,f='S'):
        out=[];cur=''
        for q in t.split():
            if s.width(cur+' '+q,h,f)>w and cur: out.append(cur);cur=q
            else: cur=(cur+' '+q).strip()
        return out+[cur]
    def para(s,x,y,t,h,w,f='S',col=(0,0,0),lead=1.55):
        for l in s.wrap(t,h,w,f): s.text(x,y,l,h,f,col=col); y-=h*lead
        return y
    def poly(s,P,close=True):
        q=s.c.beginPath(); q.moveTo(P[0][0]*U,P[0][1]*U); [q.lineTo(a*U,b*U) for a,b in P[1:]]; close and q.close(); s.c.drawPath(q)
    def circ(s,x,y,r): s.c.circle(x*U,y*U,r*U)
    def slot(s,x0,y0,x1,y1,w): # yatay
        if x0>x1:x0,x1=x1,x0
        s.c.roundRect((x0-w/2)*U,(y0-w/2)*U,(x1-x0+w)*U,w*U,w/2*U)
    def arrow(s,x,y,a):
        s.c.setFillColorRGB(0,0,0); P=[(x,y)]+[(x-2.4*math.cos(a+e),y-2.4*math.sin(a+e)) for e in(.16,-.16)]
        q=s.c.beginPath(); q.moveTo(P[0][0]*U,P[0][1]*U); [q.lineTo(m*U,n*U) for m,n in P[1:]]; q.close(); s.c.drawPath(q,fill=1,stroke=0)
    def hdim(s,x0,x1,yo,y,t):
        s.lw(.13); s.line(x0,yo,x0,y+(1.5 if y>yo else -1.5)); s.line(x1,yo,x1,y+(1.5 if y>yo else -1.5))
        if x1-x0>=9: s.line(x0,y,x1,y); s.arrow(x0,y,math.pi); s.arrow(x1,y,0); s.text((x0+x1)/2,y+.9,t,3,al='c')
        else: s.line(x0-5,y,x1+5,y); s.arrow(x0,y,0); s.arrow(x1,y,math.pi); s.text(x1+6,y-1,t,3)
    def vdim(s,y0,y1,xo,x,t):
        s.lw(.13); d=1.5 if x>xo else -1.5; s.line(xo,y0,x+d,y0); s.line(xo,y1,x+d,y1)
        if y1-y0>=9: s.line(x,y0,x,y1); s.arrow(x,y0,-math.pi/2); s.arrow(x,y1,math.pi/2); s.text(x-.9,(y0+y1)/2,t,3,al='c',rot=90)
        else: s.line(x,y0-5,x,y1+5); s.arrow(x,y0,math.pi/2); s.arrow(x,y1,-math.pi/2); s.text(x+(1.5 if d>0 else -1.5),(y0+y1)/2-1,t,3,al='l' if d>0 else 'r')
    def spread(s,v,g=4.3):
        q=list(v)
        for _ in range(400):
            for i in range(len(q)-1):
                if q[i+1]-q[i]<g-1e-6: m=(q[i]+q[i+1])/2; q[i],q[i+1]=m-g/2,m+g/2
        return q
    def ordx(s,vals,ox,k,ya,yb):
        """alt/ust koordinat olculeri"""
        vals=sorted(set(round(v,2) for v in vals)); L=s.spread([ox+k*v for v in vals]); d=1 if yb>ya else -1
        s.lw(.13)
        for v,l in zip(vals,L):
            x=ox+k*v; s.line(x,ya,x,ya+d*3); s.line(x,ya+d*3,l,ya+d*7); s.line(l,ya+d*7,l,yb); s.text(l+1.1,yb+d*.8,tr(v,2),2.8,al='l' if d>0 else 'r',rot=90)
    def ordy(s,vals,oy,k,xa,xb):
        vals=sorted(set(round(v,2) for v in vals)); L=s.spread([oy+k*v for v in vals]); d=1 if xb>xa else -1
        s.lw(.13)
        for v,l in zip(vals,L):
            y=oy+k*v; s.line(xa,y,xa+d*3,y); s.line(xa+d*3,y,xa+d*7,l); s.line(xa+d*7,l,xb,l); s.text(xb+d*.8,l-1.1,tr(v,2),2.8,al='l' if d>0 else 'r')
    def frame(s,no,ad,mal,adet,olcek,grup,col):
        s.text(13,12.5,'Çizimden cetvelle ölçü almayın, yazan ölçü geçerlidir.',2.4,col=(.35,.35,.35)); s.lw(.5); s.c.rect(10*U,10*U,400*U,277*U); x,y=230,10
        s.c.rect(x*U,y*U,180*U,38*U); s.lw(.2)
        for a in(12,24): s.line(x,y+a,x+180,y+a)
        s.line(x+128,y,x+128,y+38); s.line(x+64,y,x+64,y+24)
        s.text(x+3,y+29,ad,5,'B'); s.text(x+131,y+28,no,7,'B')
        def cell(a,b,l,t,h=3.3,f='B'): s.text(x+a,y+b+7.6,l,2.1,col=(.35,.35,.35)); s.text(x+a,y+b+2.4,t,h,f)
        cell(3,12,'MALZEME',mal,3 if len(mal)<24 else 2.5); cell(67,12,'ADET',adet,3.2 if len(adet)<24 else 2.4); cell(131,12,'ÖLÇEK',olcek)
        cell(3,0,'TOLERANS (yazılmayan)','ISO 2768-m, ölçüler mm',2.6); cell(67,0,'PROJE','GES robotu, Rev5',2.8); cell(131,0,'TARİH','01.01.2027' if no in('S05','M07') else '31.12.2026')
        s.c.setFillColorRGB(*col); s.c.rect(10*U,280*U,400*U,7*U,fill=1,stroke=0); s.text(13,281.9,grup,3.2,'B',col=(1,1,1))
    def iso(s,b,x,y,w,h,flat=False):
        v=b.val(); O0=cq.Vector(0,0,0)
        if flat: v=v.rotate(O0,cq.Vector(0,0,1),25).rotate(O0,cq.Vector(1,0,0),-55)
        else: v=v.rotate(O0,cq.Vector(1,0,0),90).rotate(O0,cq.Vector(0,0,1),-35).rotate(O0,cq.Vector(1,0,0),-60)
        svg=cq.exporters.getSVG(v,{'projectionDir':(0,0,1),'showAxes':False,'showHidden':False})
        L=[]
        for d in re.findall(r'<path d="([^"]+)"',svg):
            P=[tuple(map(float,q.split(','))) for q in re.findall(r'-?[\d.eE+-]+,-?[\d.eE+-]+',d)]
            if len(P)>1:L.append(P)
        X=[p[0] for q in L for p in q];Y=[p[1] for q in L for p in q]; k=min(w/(max(X)-min(X)),h/(max(Y)-min(Y)))
        cx,cy=(max(X)+min(X))/2,(max(Y)+min(Y))/2; s.lw(.2)
        for P in L: s.poly([(x+(a-cx)*k,y+(b_-cy)*k) for a,b_ in P],False)
    def notes(s,x,y,w,items,h=2.9):
        s.text(x,y,'NOTLAR',3.2,'B'); y-=6
        for i,t in enumerate(items,1): s.text(x,y,f'{i}.',h); y=s.para(x+6,y,t,h,w-6)-1.2
        return y
def groups(p):
    g={}
    for x,y,D_,Dl,nt in p.holes: g.setdefault((D_,nt),[]).append((x,y))
    return {chr(65+i):(k,v) for i,(k,v) in enumerate(g.items())}
def holes(s,p,ox,oy,k,laser=False):
    s.lw(.35)
    for (l,((D_,nt),v)) in groups(p).items():
        for x,y in v:
            X,Y=ox+k*x,oy+k*y; s.lw(.35); s.circ(X,Y,D_/2*k)
            if (x,y) in [(round(a,9),b) for a,b in getattr(p,'csk',[])] or any(math.hypot(x-a,y-b)<.01 for a,b in getattr(p,'csk',[])): s.lw(.2); s.circ(X,Y,5.2*k)
            r=D_/2*k+1.6; s.lw(.09,(.3,.3,.3),(2,.6,.4,.6)); s.line(X-r,Y,X+r,Y); s.line(X,Y-r,X,Y+r)
            o=max(D_/2,5.2 if any(math.hypot(x-a,y-b)<.01 for a,b in getattr(p,'csk',[])) else 0)*k*.72+.7; s.text(X+o,Y+o,l,2.7,'B',col=(.75,.1,.1))
    for q in p.slots: s.lw(.35); s.slot(ox+k*q[0],oy+k*q[1],ox+k*q[2],oy+k*q[3],q[4]*k)
def table(s,p,x,y,w):
    s.text(x,y,'DELİK TABLOSU  (X, Y: sol alt köşeden, delik merkezine'+(', AÇINIMDA' if p.kind=='bent' else '')+')',3,'B'); y-=3
    cw=[8,11,16]; s.lw(.2); y0=y; s.line(x,y,x+w,y); y-=4.4
    for a,t in zip((1.5,9.5,20.5,36.5,36.5+(w-36)*.56),('Kod','Adet','Çap','X ; Y','Açıklama')): s.text(x+a,y,t,2.5,'B')
    y-=1.8; s.line(x,y,x+w,y)
    a1=36.5; a2=36.5+(w-36)*.56
    for l,((D_,nt),v) in groups(p).items():
        A=s.wrap('   '.join(f'({tr(a,2)} ; {tr(b,2)})'.replace(' ','\u00a0') for a,b in v).replace('   ',' '),2.5,a2-a1-2); B=s.wrap(nt,2.5,w-a2-1); y-=4.2; yy=y
        s.text(x+1.5,y,l,2.8,'B',col=(.75,.1,.1)); s.text(x+9.5,y,str(len(v)),2.6); s.text(x+20.5,y,'Ø'+tr(D_,1),2.8,'B')
        for i,t in enumerate(A): s.text(x+a1,yy-i*3.9,t,2.5)
        for i,t in enumerate(B): s.text(x+a2,yy-i*3.9,t,2.5)
        y=yy-(max(len(A),len(B))-1)*3.9-1.8; s.line(x,y,x+w,y)
    for q in p.slots:
        y-=4.2; s.text(x+1.5,y,'Yarık' if q[4]<20 else 'Pencere',2.5,'B'); s.text(x+20.5,y,f'{tr(abs(q[2]-q[0])+q[4])} × {tr(q[4])}',2.6,'B'); s.text(x+a1+8,y,f'merkez ({tr((q[0]+q[2])/2,2)} ; {tr(q[1],2)}), uçlar R{tr(q[4]/2,2)}',2.5); s.text(x+a2,y,q[5],2.5); y-=1.8; s.line(x,y,x+w,y)
    return y
def page_flat(s,p,k,ox,oy,ks,grup,col,adet,notes,iso=(330,125,60,55),tw=205,ny=None):
    s.frame(p.id,p.ad,p.mal,adet,ks,grup,col)
    if getattr(p,'stad',0):
        L=p.stad[0]+24;h=24; s.lw(.5); s.slot(ox+12*k,oy+12*k,ox+(12+p.stad[0])*k,oy+12*k,24*k); s.hdim(ox+12*k,ox+(12+p.stad[0])*k,oy+12*k,oy-10,tr(p.stad[0],2)); s.text(ox+L*k+22,oy+10,'R12 (iki uç)',3)
        xs=[];ys_=[]
    else:
        X=[a for a,_ in p.outline];Y=[b for _,b in p.outline]; L,h=max(X),max(Y); s.lw(.5); s.poly([(ox+k*a,oy+k*b) for a,b in p.outline]); xs,ys_=X,Y
    holes(s,p,ox,oy,k)
    s.hdim(ox,ox+L*k,oy+h*k,oy+h*k+(24 if len(xs)>4 else 12),tr(L,2)); s.vdim(oy,oy+h*k,ox+L*k,ox+L*k+(26 if len(xs)>4 else 12),tr(h,2))
    if len(xs)>4: s.ordx([v for v in xs if 0<v<L],ox,k,oy+h*k,oy+h*k+12); s.ordy([v for v in ys_ if 0<v<h],oy,k,ox+L*k,ox+L*k+12)
    if xs:
        s.ordx([0]+[a for a,*_ in p.holes]+[(q[0]+q[2])/2 for q in p.slots],ox,k,oy,oy-14); s.ordy([0]+[b for _,b,*_ in p.holes]+[q[1] for q in p.slots],oy,k,ox,ox-13)
    s.lw(.6,(.75,.1,.1)); s.line(ox-3,oy,ox+5,oy); s.line(ox,oy-3,ox,oy+5)
    table(s,p,14,p.ty if hasattr(p,'ty') else 130,tw)
    s.iso(solid(p),*iso,flat=True); s.notes(232,ny or 100,175,notes)
def page_bent(s,p,ks_,kf,sx,sy,fx,fy,ks,grup,col,adet,notes,dims,iso=(330,125,60,50),ty=112,ny=98):
    s.frame(p.id,p.ad,p.mal,adet,ks,grup,col)
    P,r=p.section(); mx=min(a for a,_ in P);my=min(b for _,b in P); Mx=max(a for a,_ in P);My=max(b for _,b in P)
    T=lambda a,b:(sx+(a-mx)*ks_,sy+(b-my)*ks_)
    # yuvarlatilmis kesit
    n=len(P);Q=[]
    for i in range(n):
        if not r[i]: Q.append(P[i]);continue
        a,c,b=P[i-1],P[i],P[(i+1)%n]; u=[(a[0]-c[0])/math.dist(a,c),(a[1]-c[1])/math.dist(a,c)];v=[(b[0]-c[0])/math.dist(b,c),(b[1]-c[1])/math.dist(b,c)]
        o=(c[0]+(u[0]+v[0])*r[i],c[1]+(u[1]+v[1])*r[i])
        for j in range(9): t=j/8*math.pi/2; Q.append((o[0]-v[0]*r[i]*math.cos(t)-u[0]*r[i]*math.sin(t),o[1]-v[1]*r[i]*math.cos(t)-u[1]*r[i]*math.sin(t)))
    s.lw(.45); s.c.setFillColorRGB(.86,.89,.92); q=s.c.beginPath(); q.moveTo(*[z*U for z in T(*Q[0])]); [q.lineTo(*[z*U for z in T(*e)]) for e in Q[1:]]; q.close(); s.c.drawPath(q,fill=1)
    s.text(sx,sy+(My-my)*ks_+22,'BİTMİŞ ÖLÇÜLER (yandan, dıştan dışa)',3.2,'B')
    for d in dims:
        if d[0]=='h': a,_=T(d[1],0);b,_=T(d[2],0); yo=T(0,d[3])[1]; s.hdim(a,b,yo,(T(0,My)[1] if d[4]>0 else T(0,my)[1])+d[4],tr(d[2]-d[1]))
        else: _,a=T(0,d[1]);_,b=T(0,d[2]); xo=T(d[3],0)[0]; s.vdim(a,b,xo,(T(Mx,0)[0] if d[4]>0 else T(mx,0)[0])+d[4],tr(d[2]-d[1]))
    s.text(sx,sy-22,f'Sac {tr(p.t)} mm, iç büküm R{tr(p.R)}, bütün bükümler 90°',2.8); s.text(sx,sy-27,f'Parça genişliği (kâğıda dik): {tr(p.width)} mm',2.8)
    # acinim
    s.text(fx,fy+p.L*kf+15,'AÇINIM (kesim şekli)',3.2,'B'); s.lw(.5); s.poly([(fx+a*kf,fy+b*kf) for a,b in p.outline])
    for a,b in p.bends:
        y=fy+(a+b)/2*kf; s.lw(.25,(.1,.3,.75),(5,1,1,1)); s.line(fx-2,y,fx+p.width*kf+2,y)
        i=p.bends.index((a,b)); left=(p.inner[i]!=(p.side==1)); s.text(fx+p.width*kf/2,y+.8,('SOL: yukarı, SAĞ: aşağı' if p.width>40 else 'not 2') if getattr(p,'pair',0) else ('yukarı 90°' if left else 'aşağı 90°'),2.3,al='c',col=(.1,.3,.75))
    holes(s,p,fx,fy,kf)
    for i_,d_,w_ in getattr(p,'bcsk',[]): s.lw(.2); s.circ(fx+w_*kf,fy+(p.start[i_]+d_)*kf,5.2*kf)
    s.hdim(fx,fx+p.width*kf,fy+p.L*kf,fy+p.L*kf+8,tr(p.width)); s.vdim(fy,fy+p.L*kf,fx+p.width*kf,fx+p.width*kf+30,tr(p.L,1))
    s.ordy([(a+b)/2 for a,b in p.bends],fy,kf,fx+p.width*kf,fx+p.width*kf+11); s.text(fx+p.width*kf+4,fy-5,'mavi: büküm ekseni',2.6,col=(.1,.3,.75))
    s.ordx([0]+[a for a,*_ in p.holes],fx,kf,fy,fy-12); s.ordy([0]+[b for _,b,*_ in p.holes],fy,kf,fx,fx-11)
    table(s,p,14,ty,205); s.iso(solid(p),*iso); s.notes(232,ny,175,notes)
