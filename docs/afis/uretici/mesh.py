import sys,re,math,pickle,numpy as np
sys.path.insert(0,'gen')
import core, manifold3d as m3
from manifold3d import CrossSection as CS, Manifold as M, JoinType
m3.set_circular_segments(0) if hasattr(m3,'set_circular_segments') else None
def seg(d): return max(16,min(128,int(d*3)))
class Sh:
    def __init__(s,c): s.c=c
    def __add__(a,b): return Sh(a.c+b.c)
    def __sub__(a,b): return Sh(a.c-b.c)
def circle(d,center=(0,0)): return Sh(CS.circle(d/2,seg(d)).translate(center))
def rnd(c,r):
    if not r: return c
    return c.offset(-r,JoinType.Miter,4).offset(r,JoinType.Round,2,48)
def rect(w,h,center=(0,0),corner=0): return Sh(rnd(CS.square((w,h),True),min(corner,min(w,h)/2-.01)).translate(center))
def polygon(p,corner=0):
    p=np.array(p,float); x,y=p.T
    if (x*np.roll(y,-1)-y*np.roll(x,-1)).sum()<0: p=p[::-1]
    return Sh(rnd(CS([p]),corner))
def slot(from_,to,width,end_width=None):
    e=end_width or width
    return Sh(CS.batch_hull([CS.circle(width/2,seg(width)).translate(from_),CS.circle(e/2,seg(e)).translate(to)]))
def ngon(n,across,center=(0,0)): return Sh(CS.circle(across/2/math.cos(math.pi/n),n).translate(center))
def repeat(s,at): return Sh(CS.batch_boolean([s.c.translate(p) for p in at],m3.OpType.Add))
env=dict(circle=circle,rect=rect,polygon=polygon,slot=slot,ngon=ngon,repeat=repeat)
def ev(x):
    x=re.sub(r'(\d) mm',r'\1',x); x=x.replace('from:','from_:'); x=re.sub(r'(\w+): ',r'\1=',x)
    return eval(x,env).c
def solid(ax,a,b,x):
    c=ev(x); m=c.extrude(b-a).translate((0,0,a))
    # (u,v,w)->: z:(x,y,z) x:(y,z | x) y:(x,z | y)
    if ax=='x': m=m.transform(np.array([[0,0,1,0],[1,0,0,0],[0,1,0,0]],float))
    if ax=='y': m=m.transform(np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0]],float))
    if ax=='y': pass
    return m
P=core.Part
def ext(s,ax,a,b,e,not_='',renk=None):
    a,b=min(a,b),max(a,b); s.__dict__.setdefault('g',[]).append([solid(ax,a,b,e),renk or s.renk,not_]); return s
def cut(s,ax,a,b,e,not_=''):
    a,b=min(a,b),max(a,b); k=solid(ax,a,b,e)
    for g in s.g: g[0]=g[0]-k
    return s
P.ext=ext;P.cut=cut
import geo
out=[]
for p in geo.PARTS:
    by={}
    for m,c,n in p.g: by.setdefault(c,[]).append(m)
    for c,l in by.items():
        m=M.batch_boolean(l,m3.OpType.Add); me=m.to_mesh()
        out.append((p.id,c,np.array(me.vert_properties)[:,:3],np.array(me.tri_verts),m.volume()))
pickle.dump(out,open('robot.pkl','wb'))
v=np.vstack([o[2] for o in out]); print(len(out),sum(len(o[3]) for o in out),v.min(0),v.max(0), [o[0] for o in out if o[4]<=0])
