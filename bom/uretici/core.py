import re,math
PARTS=[]
def n(v):
    s=f"{v:.3f}".rstrip('0').rstrip('.')
    return '0' if s in('-0','') else s
def mm(v): 
    s=n(v); return s if s=='0' else s+' mm'
def pt(p): return '['+', '.join(mm(c) for c in p)+']'
def pts(l): return '['+', '.join(pt(p) for p in l)+']'
def circle(c,d): return f"circle(d: {mm(d)}, center: {pt(c)})"
def rect(u0,v0,u1,v1,r=0):
    c=f", corner: {mm(r)}" if r else ''
    return f"rect({mm(u1-u0)}, {mm(v1-v0)}, center: {pt(((u0+u1)/2,(v0+v1)/2))}{c})"
def poly(l,r=0): return f"polygon({pts(l)}"+(f", corner: {mm(r)}" if r else '')+")"
def slot(a,b,w): return f"slot(from: {pt(a)}, to: {pt(b)}, width: {mm(w)})"
def many(shape,at): return f"repeat({shape}, at: {pts(at)})"
def circles(l,d): return many(f"circle(d: {mm(d)})",l)
def hexes(l,af): return many(f"ngon(6, across: {mm(af)})",l)
def rects(l,w,h): return many(f"rect({mm(w)}, {mm(h)})",l)
class Part:
    def __init__(s,id,ad,adet=1,renk='#9aa0a6',mal=None,mass=None,made='bought',rev=None):
        s.id=id;s.ad=ad;s.adet=adet;s.renk=renk;s.mal=mal;s.mass=mass;s.made=made;s.rev=rev;s.f=[];s.k=0;s.cf=[]
        PARTS.append(s)
    def _pl(s,ax,o):
        return {'z':f"xy({mm(o)})",'x':f"yz({mm(o)})",'y':f"xz({mm(-o)})"}[ax] if abs(o)>1e-9 else {'z':'xy','x':'yz','y':'xz'}[ax]
    def ext(s,ax,a,b,expr,not_='Gövde',renk=None):
        a,b=min(a,b),max(a,b); s.k+=1; k=s.k
        start=b if ax=='y' else a
        s.f.append(f"  // {not_}\n  sketch s{k} on {s._pl(ax,start)} {{ o = {expr} }}\n  f{k} = extrude(s{k}, {mm(b-a)})")
        if renk: s.cf.append(f'  color f{k} "{renk}"')
        return s
    def cut(s,ax,a,b,expr,not_='Boşluk'):
        # a..b araligini keser: cut extrude'un tersine gider
        a,b=min(a,b),max(a,b); s.k+=1;k=s.k
        start=a if ax=='y' else b
        s.f.append(f"  // {not_}\n  sketch s{k} on {s._pl(ax,start)} {{ o = {expr} }}\n  f{k} = cut(s{k}, depth: {mm(b-a)})")
        return s
    def box(s,x0,y0,z0,x1,y1,z1,r=0,not_='Gövde',renk=None): return s.ext('z',z0,z1,rect(x0,y0,x1,y1,r),not_,renk)
    def text(s):
        L=[f'partdown 3',f'part "{s.ad}" {{']
        if s.made=='bought': L.append(f'  bought')
        else: L.append(f'  made by {s.made}')
        if s.mal: L.append(f'  material "{s.mal}"' if s.mal[-1]!=')' else f'  material {s.mal}')
        if s.mass: L.append(f'  mass {n(s.mass)} g')
        L.append(f'  color "{s.renk}"')
        L+=s.f+s.cf
        o,z=(s.rev[0],s.rev[1]) if s.rev else ((0,0,0),(0,0,1))
        L.append(f"  frame o = place(origin: {pt(o)}, z: [{z[0]}, {z[1]}, {z[2]}])")
        L.append('}')
        return '\n'.join(L)+'\n'
def bolt(p,ax,seat,sg,at,L,d,hd,hh,sock,csk=False,not_='Cıvata'):
    """seat: bas alti konumu, sg: govdenin gittigi yon (+1/-1)"""
    p.ext(ax,seat,seat+sg*L,circles(at,d),not_+' gövdesi')
    if csk: p.ext(ax,seat,seat+sg*hh,circles(at,hd-1.6),not_+' havşa başı')
    else: p.ext(ax,seat-sg*hh,seat,circles(at,hd)+(' - '+hexes(at,sock) if sock else ''),not_+' başı')
def nut(p,ax,a,b,at,af,d,not_='Somun'):
    p.ext(ax,a,b,f"{hexes(at,af)} - {circles(at,d)}",not_)
def washer(p,ax,a,b,at,D,d,not_='Pul'):
    p.ext(ax,a,b,f"{circles(at,D)} - {circles(at,d)}",not_)
def sigma(c,core=4.2):
    cx,cy=c
    def q(rot):
        P=[(-3.1,10.5),(-3.1,8.2),(-5.5,8.2),(-5.5,6.5),(-2.5,3.8),(2.5,3.8),(5.5,6.5),(5.5,8.2),(3.1,8.2),(3.1,10.5)]
        r=[(1,0,0,1),(0,-1,1,0),(-1,0,0,-1),(0,1,-1,0)][rot]
        return [(cx+r[0]*x+r[1]*y,cy+r[2]*x+r[3]*y) for x,y in P]
    return rect(cx-10,cy-10,cx+10,cy+10,0.8)+''.join(' - '+poly(q(i)) for i in range(4))+' - '+circle(c,core)
def tnut(p,pax,length_at,face,sg,c,ax_order):
    """pax: profil ekseni, face: kanal yuzu konumu, sg: icine giden yon, c: kanal ortasi (diger eksen)."""
    a=[(-5,1.9),(5,1.9),(5,3.3),(2.4,5.3),(-2.4,5.3),(-5,3.3)]
    P=[]
    for t,dp in a:
        depth=face+sg*dp; lat=c+t
        P.append((lat,depth) if ax_order=='ld' else (depth,lat))
    for L in length_at: p.ext(pax,L-5,L+5,poly(P),'T somun')
def res(p,ax,c,L=6.3,d=2.4,lead=12,not_='Direnç'):
    x,y,z=c
    m={'x':((y,z),x),'y':((x,z),y),'z':((x,y),z)}[ax]
    p.ext(ax,m[1]-L/2,m[1]+L/2,circle(m[0],d),not_+' gövdesi')
    p.ext(ax,m[1]-lead/2,m[1]+lead/2,circle(m[0],0.7),not_+' bacakları')
