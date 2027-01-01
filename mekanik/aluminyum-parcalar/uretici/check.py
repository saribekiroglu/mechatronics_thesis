from parts import *
import re
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
from shapely import affinity
num=lambda s:float(s.replace(' mm',''))
def P2(s): return [tuple(float(v) for v in re.findall(r'-?[\d.]+',q)) for q in re.findall(r'\[([^\[\]]+)\]',s)]
def shape(e):
    # ust duzey ' - ' ve ' + ' ile bol
    out=[];d=0;cur='';op='+';i=0
    while i<len(e):
        c=e[i]
        if c in'([':d+=1
        if c in')]':d-=1
        if d==0 and e[i:i+3] in(' - ',' + '): out.append((op,cur));op=e[i+1];cur='';i+=3;continue
        cur+=c;i+=1
    out.append((op,cur)); r=None
    for op,x in out:
        s=prim(x); r=s if r is None else (r.union(s) if op=='+' else r.difference(s))
    return r
def prim(x):
    x=x.strip()
    if x.startswith('repeat('):
        b,at=x[7:-1].split(', at: '); s=prim(b); return unary_union([affinity.translate(s,*p) for p in P2(at)])
    if x.startswith('circle'):
        c=P2(x); c=c[0] if c else (0,0); return Point(c).buffer(float(re.search(r'd: ([\d.]+)',x)[1])/2,64)
    if x.startswith('rect'):
        w,h=map(float,re.match(r'rect\(([\d.]+) mm, ([\d.]+) mm',x).groups()); c=P2(x)[0]; return box(c[0]-w/2,c[1]-h/2,c[0]+w/2,c[1]+h/2)
    if x.startswith('polygon'): return Polygon(P2(x))
    if x.startswith('slot'):
        a,b=P2(x)[:2]; w=float(re.search(r'width: ([\d.]+)',x)[1]); return LineString([a,b]).buffer(w/2,64)
    raise Exception(x)
def mine(p,final=True):
    s=LineString([(12,12),(12+p.stad[0],12)]).buffer(12,64) if getattr(p,'stad',0) else Polygon(p.outline)
    for x,y,D_,Dl,_ in p.holes: s=s.difference(Point(x,y).buffer((D_ if final else Dl)/2,64))
    for q in p.slots: s=s.difference(LineString([q[:2],q[2:4]]).buffer(q[4]/2,64))
    return s
if __name__=='__main__':
    print('acinim M07',m07.L,'(elle 312.84)')
    for p in FL:
        if p.geo=='s05': continue
        e=re.search(r'o = (.*) }',G[p.geo].f[0])[1]; g=shape(e); m=mine(p)
        # simetri farki: geo'yu parca eksenine tasi
        if p.geo=='m01': g2=affinity.affine_transform(g,[-1,0,0,1,296,-14])
        elif p.geo=='m02': g2=affinity.affine_transform(g,[-1,0,0,1,276,-14])
        elif p.geo=='m06': g2=affinity.affine_transform(g,[1,0,0,-1,198,94])
        else: g2=None
        print(p.id,'alan',round(g.area,2),round(m.area,2),'fark', round(g2.symmetric_difference(m).area,3) if g2 is not None else '')
    import geo   # S05 rects() biciminde yazili, dogrudan degerlerle karsilastir
    g5=sorted((round(x-112.5+25,2),z-116,5.5) for x,z in geo.NK if x>0)+[(25,geo.PK[0][1]-116,8.5)]
    print('S05 delik', [q[:3] for q in s05.holes]==[(float(a),b,e) for a,b,e in g5], g5)
    for p in BN:
        e=re.search(r'o = (.*) }',G[p.geo].f[0])[1]; g=shape(e); pts,_=p.section(); m=Polygon(pts); x,y=g.bounds[0],0
        print(p.id,'kesit',round(g.area,2),round(m.area,2),'fark',round(g.symmetric_difference(m).area,3),'bounds',g.bounds,m.bounds,'acinim %.2f x %g'%(p.L,p.width))
        for h in p.holes:
            for a,b in p.bends:
                d=max(a-h[1],h[1]-b)-h[2]/2
                if d<p.t*2: print('   bukume yakin delik',h,'mesafe %.2f'%d)
