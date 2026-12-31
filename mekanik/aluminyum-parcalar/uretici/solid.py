from parts import *
import cadquery as cq
def solid(p,left=False):
    if p.kind=='flat':
        if getattr(p,'stad',0): b=cq.Workplane().center(12+p.stad[0]/2,12).slot2D(p.stad[0]+24,24).extrude(p.t)
        else: b=cq.Workplane().polyline(p.outline).close().extrude(p.t)
        for x,y,d,_,_ in p.holes: b=b.cut(cq.Workplane().center(x,y).circle(d/2).extrude(p.t))
        for x0,y0,x1,y1,w,_ in p.slots: b=b.cut(cq.Workplane().center((x0+x1)/2,(y0+y1)/2).slot2D(abs(x1-x0)+w,w).extrude(p.t))
        for x,y in getattr(p,'csk',[]):
            r=5.2; c=cq.Solid.makeCone(0,r,r,cq.Vector(x,y,(p.t-r) if not left else r),cq.Vector(0,0,1 if not left else -1)); b=b.cut(cq.Workplane(obj=c))
        return b
    pts,r=p.section()
    b=cq.Workplane('XY').polyline(pts).close().extrude(p.width)
    es=b.edges('|Z').vals()
    for (x,y),q in zip(pts,r):
        if q:
            e=min(b.edges('|Z').vals(),key=lambda e:math.hypot(e.Center().x-x,e.Center().y-y)); b=b.newObject([e]).fillet(q)
    for i,d,w,D_,_,_ in p.bh:
        a,c=p.path[i],p.path[i+1]; L=math.dist(a,c); u=((c[0]-a[0])/L,(c[1]-a[1])/L); n=(-u[1]*p.side,u[0]*p.side)
        o=(a[0]+u[0]*d-n[0]*1,a[1]+u[1]*d-n[1]*1,w)
        b=b.cut(cq.Workplane(obj=cq.Solid.makeCylinder(D_/2,p.t+2,cq.Vector(*o),cq.Vector(n[0],n[1],0))))
    for i,d,w in getattr(p,'bcsk',[]):
        a,c=p.path[i],p.path[i+1]; L=math.dist(a,c); u=((c[0]-a[0])/L,(c[1]-a[1])/L); n=(-u[1]*p.side,u[0]*p.side); r=5.2; q=p.t-r
        b=b.cut(cq.Workplane(obj=cq.Solid.makeCone(0,r,r,cq.Vector(a[0]+u[0]*d+n[0]*q,a[1]+u[1]*d+n[1]*q,w),cq.Vector(n[0],n[1],0))))
    return b.mirror('YZ') if left else b
