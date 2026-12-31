"""Rev5 3B baski parcalari (CadQuery). Olculer bom/uretici/geo.py'den; baski icin eklenen paylar asagida.
Calistir: python3 parcalar.py <cikti_klasoru>"""
import cadquery as cq, math, sys, os
OUT=sys.argv[1]
MIL=8.2; RULMAN=22.1          # baski payli: nominal 8 ve 22
Z=40; H=31.0; FL=1.5; FD=67.0
OR=(Z*5/math.pi-2*0.5715)/2   # 62.52/2
# HTD 5M kasnak disi (acik kaynak parametrik kasnak profili): derinlik 2.199, genislik 3.781
HTD=[(-1.89036,-.75),(-1.89036,0),(-1.741168,.02669),(-1.61387,.100806),(-1.518984,.21342),(-1.467026,.3556),(-1.427162,.960967),(-1.398568,1.089602),(-1.359437,1.213531),(-1.310296,1.332296),(-1.251672,1.445441),(-1.184092,1.552509),(-1.108081,1.653042),(-1.024167,1.746585),(-.932877,1.832681),(-.834736,1.910872),(-.730271,1.980701),(-.62001,2.041713),(-.504478,2.09345),(-.384202,2.135455),(-.259708,2.167271),(-.131524,2.188443),(0,2.198511)]
HTD=HTD+[(-x,y) for x,y in reversed(HTD[:-1])]
EK=0.2                        # dis genisligine baski payi
k=(3.781+EK)/3.781; R0=math.sqrt(OR**2-((3.781+EK)/2)**2)
def disli(z0,z1,idx):
    """Dis profili acilmis disk: 2B'de (shapely) kesilir, bir kerede uzatilir."""
    from shapely.geometry import Point,Polygon
    from shapely.ops import unary_union
    G=[]
    for i in idx:
        a=2*math.pi*i/Z; c,s=math.cos(a),math.sin(a)
        G.append(Polygon([((R0-y)*c-(x*k)*s,(R0-y)*s+(x*k)*c) for x,y in HTD]))
    p=Point(0,0).buffer(OR,quad_segs=90).difference(unary_union(G)).simplify(.002)
    return cq.Workplane('XY',origin=(0,0,z0)).polyline(list(p.exterior.coords)[:-1]).close().extrude(z1-z0)
def cyl(d,z0,z1): return cq.Workplane('XY',origin=(0,0,z0)).circle(d/2).extrude(z1-z0)
def kasnak():
    b=disli(0,H,range(Z))
    b=b.union(cyl(FD,0,FL))
    # ust flans: alti 45 derece, desteksiz basilir
    r=FD/2
    # koni yalniz dis ustunun disina ciksin: kayis araligina girmesin
    f2=cq.Workplane('XZ').polyline([(0,H),(r,H),(r,H-.5),(OR,H-.5-(r-OR)),(OR,H-FL),(0,H-FL)]).close().revolve(360,(0,0,0),(0,1,0))
    return b.union(f2)
def t06():
    b=kasnak().cut(cyl(MIL,-1,H+1))
    for s in(1,-1):
        b=b.cut(cq.Workplane('YZ').center(0,H/2).circle(2.2).extrude(s*40))
        x0,x1=sorted((s*9.5,s*13.1))           # M4 DIN934 somun yuvasi 7,3 x 3,6
        b=b.cut(cq.Workplane('XY').box(x1-x0,7.3,H,centered=False).translate((x0,-3.65,H/2-4.2)))
    return b
def t07():
    return kasnak().cut(cyl(19.5,-1,H+1)).cut(cyl(RULMAN,-1,7.0)).cut(cyl(RULMAN,H-7.0,H+1))
def f11(): return cyl(8,0,5).cut(cyl(4.5,-1,6))
def d1():  # dis denemesi: 13 dislik yay
    a=disli(0,10,range(-6,7))
    a=a.cut(cyl(2*OR-14,-1,11))
    h=math.radians(6.5*9); q=60
    return a.intersect(cq.Workplane('XY').polyline([(0,0),(q*math.cos(h),-q*math.sin(h)),(q,-q*math.sin(h)),(q,q*math.sin(h)),(q*math.cos(h),q*math.sin(h))]).close().extrude(10))
def d2():  # delik denemesi
    b=cq.Workplane('XY').box(88,48,7,centered=False).edges('|Z').fillet(4)
    for i,d in enumerate((22.0,22.1,22.2)): 
        b=b.cut(cyl(d,-1,8).translate((15+29*i,31,0)))
        b=b.cut(cq.Workplane('XY',origin=(15+29*i,16.2,6.4)).text(f'{d:.1f}',5.5,1,kind='bold'))
    for i,d in enumerate((8.1,8.2,8.3)):
        b=b.cut(cyl(d,-1,8).translate((8+18*i,7,0)))
        b=b.cut(cq.Workplane('XY',origin=(8+18*i+8.4,7,6.4)).text(f'{d:.1f}',4,1,kind='bold'))
    b=b.cut(cq.Workplane('XY').box(3.6,7.3,9,centered=False).translate((66,3,-1)))  # M4 somun yuvasi
    return b
# --- tasarim karari bekleyenler: olculer geo.py ile bire bir
# +x tarafi robotun SOL tarafi. Koordinat: (y,z); PV mafsal, WH teker, PG switch pimi
PV,WH,PG=(-252,104),(-302,25),(-279.5,94.5)
def yzc(c,d,z0,z1): return cyl(d,z0,z1).translate((c[0],c[1],0))
def yarik(a,b,d,h):
    L=math.dist(a,b); return cq.Workplane('XY').slot2D(L+d,d).extrude(h).rotate((0,0,0),(0,0,1),math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))).translate(((a[0]+b[0])/2,(a[1]+b[1])/2,0))
def k02(s):   # arka yuzu (x=214) tablada
    b=cq.Workplane('XY').polyline([(-299,139),(-244,139),(-244,96),(-276,96),(-276,78),(-299,78)]).close().extrude(12)
    b=b.union(yzc(PV,14.8,0,21.6)).union(cq.Workplane('XY').box(10,6,9.5,centered=False).translate((-283,78,11.5))).cut(yzc(PV,4.2,-1,23))
    for y in(-291,-281.5): b=b.cut(yarik((y,107),(y,111),2.3,13))
    for y in(-295,-287): b=b.cut(cq.Workplane('XZ',origin=(y,140,6)).circle(2).extrude(11))
    b=b.translate((299,-78,0)); return b if s>0 else b.mirror('YZ')
def k03(s):   # dis yuzu (x=240) tablada, pim yukari
    b=yarik(PV,WH,12,4).union(yarik(PV,PG,8,4)).union(yzc(PG,8,0,13)).cut(yzc(PV,4.2,-1,5)).cut(yzc(WH,4.2,-1,5)).translate((280,-60,0))
    return b if s<0 else b.mirror('YZ')
def k04(): return cyl(50,0,8).cut(cyl(4.2,-1,9))
def stl(s,f):
    import trimesh, numpy as np
    if 'kasnagi' in f:   # kasnak agi dogrudan manifold ile kurulur (OCC agi dis kenarlarinda acik kaliyor); hacim STEP ile karsilastirilir
        from shapely.geometry import Polygon
        C=trimesh.creation; T=trimesh.transformations
        def cy(d,z0,z1): c=C.cylinder(d/2,z1-z0,sections=180); c.apply_translation((0,0,(z0+z1)/2)); return c
        w=disli(0,1,range(Z)).faces('<Z').wires().val(); L=[e.startPoint().toTuple()[:2] for e in w.Edges()]
        L=sorted(L,key=lambda q:math.atan2(q[1],q[0]))
        g=C.extrude_polygon(Polygon(L),H)
        r=FD/2; fl=C.revolve(np.array([(0,H-FL),(OR,H-FL),(OR,H-.5-(r-OR)),(r,H-.5),(r,H),(0,H)]),sections=180)
        fl.fix_normals(); m=trimesh.boolean.union([g,cy(FD,0,FL),fl],engine='manifold')
        if 'T06' in f:
            K=[cy(MIL,-1,H+1)]
            for q in(1,-1):
                c=C.cylinder(2.2,40,sections=64); c.apply_transform(T.rotation_matrix(math.pi/2,[0,1,0])); c.apply_translation((q*20,0,H/2)); K.append(c)
                b=C.box((3.6,7.3,H)); b.apply_translation((q*11.3,0,H-4.2)); K.append(b)
        else: K=[cy(19.5,-1,H+1),cy(RULMAN,-1,7),cy(RULMAN,H-7,H+1)]
        m=trimesh.boolean.difference([m]+K,engine='manifold')
        assert m.is_watertight and abs(m.volume/s.Volume()-1)<.003,(m.volume,s.Volume()); m.export(f); return
    for tol in(.01,.008,.012,.015,.02):   # ince dilim ucgen acik kenar birakirsa toleransi degistir
        v,t=s.tessellate(tol,.1); m=trimesh.Trimesh([p.toTuple() for p in v],t); m.merge_vertices(digits_vertex=4); m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices()
        if m.is_watertight and m.is_winding_consistent and m.volume>0: m.export(f); return
    raise SystemExit('kapali ag olmadi '+f)
P={'1_DENEME_PETG':dict(D1_dis_denemesi=d1(),D2_delik_denemesi=d2()),
'2_BAS_PETG':dict(T06_tahrik_kasnagi=t06(),T07_avara_kasnagi=t07(),F11_ara_halka=f11()),
'3_BEKLE':dict(K02_switch_tutucu_sol=k02(1),K02_switch_tutucu_sag=k02(-1),K03_makarali_kol_sol=k03(1),K03_makarali_kol_sag=k03(-1),K04_makara=k04())}
for d,q in P.items():
    if len(sys.argv)>2 and sys.argv[2] not in d: continue
    os.makedirs(f'{OUT}/{d}/model',exist_ok=True)
    for n,w in q.items():
        s=w.val() if w.solids().size()==1 else w.combine().val(); bb=s.BoundingBox()
        assert w.solids().size()==1 and s.isValid(),(n,w.solids().size())
        cq.exporters.export(w,f'{OUT}/{d}/model/{n}.step'); stl(s,f'{OUT}/{d}/model/{n}.stl')
        print(d,n,f'{bb.xlen:.2f}x{bb.ylen:.2f}x{bb.zlen:.2f} V={s.Volume()/1000:.1f}cm3')
