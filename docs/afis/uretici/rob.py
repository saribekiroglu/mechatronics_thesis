import bpy,pickle,math,random,numpy as np
from mathutils import Vector,Matrix
K=0.001
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global root; root=bpy.data.objects.new('root',None); bpy.context.scene.collection.objects.link(root); return root
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]+[1]
MC={}
def mat(col,metal=0,rough=.5,coat=0,bevel=0,trans=0,emit=0,noise=0,name=None):
    k=(col,metal,rough,coat,bevel,trans,emit,noise)
    if k in MC:
        try: MC[k].name; return MC[k]
        except ReferenceError: pass
    m=bpy.data.materials.new('m'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(col); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat
    if trans: b.inputs['Transmission Weight'].default_value=trans; b.inputs['IOR'].default_value=1.33
    if emit: b.inputs['Emission Color'].default_value=lin(col); b.inputs['Emission Strength'].default_value=emit
    if bevel:
        n=nt.nodes.new('ShaderNodeBevel'); n.samples=4; n.inputs['Radius'].default_value=bevel*K; nt.links.new(n.outputs[0],b.inputs['Normal'])
    if noise:
        t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=60; r=nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=rough-noise; r.inputs['To Max'].default_value=rough+noise
        nt.links.new(t.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Roughness'])
    MC[k]=m; return m
def obj(name,v,f,m,smooth=True,parent=None,scale=K):
    me=bpy.data.meshes.new(name); v=np.asarray(v,np.float32)*scale; f=np.asarray(f,np.int32); n=f.shape[1]
    me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,n,dtype=np.int32)); me.update(calc_edges=True); me.validate()
    if smooth:
        me.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); me.set_sharp_from_angle(angle=math.radians(32))
    me.materials.append(m); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.parent=parent or root; return o
ALU={'#aebccb','#d3d7db','#c9ccd0','#d9b56a','#b9bec4','#b4bac1','#dfe3e6','#e3e6e8','#8d939a','#c3cad2','#c98a63'}
def pmat(i,c):
    g=i[0]
    if i=='p01': return mat('#e4e7e9',0,.42,0,1.2)
    if i=='p02': return mat('#f1f3f4',0,.38,0,1.5)
    if i in('e11',): return mat('#c4cace',1,.3,0,.8)
    if g=='m' and i not in('m11',) or i=='f03' or i in('k01','k05','s02','s05','s09'):
        col={'m06':'#c9ced3','m03':'#dadde0','m04':'#dadde0','m05':'#dadde0','f03':'#d5d8db'}.get(i,'#bfc5cc')
        return mat(col,1,.36,0,.5,noise=.06)
    if g=='c' and c in('#c9ccd0',): return mat('#cfd2d5',1,.25)
    if c in('#cbb46a','#c9a13b','#c7a33c','#d9b44a','#b87333','#c79a4b'): return mat(c,1,.3)
    if c in ALU and i[0] in 'tfcs' : return mat('#d2d6d9',1,.28)
    if i=='t10': return mat('#17191b',0,.7)
    if i=='t11': return mat('#2b2f33',0,.62)
    if i in('t01','f01'): return mat('#3a4046' if c=='#6d747c' else c,.6,.4,0,.6)
    if i=='s03': return mat('#2f74c0',.7,.3)
    if i=='a02': return mat('#3a424b',0,.45,0,1)
    if i=='a03': return mat('#454e58',0,.42,0,1)
    if i=='p19': return mat(c,0,.28,.4,1.2)
    if c in('#30d158','#ff3b30'): return mat(c,0,.3,emit=2.5)
    return mat(c,0,.42,0,.3)
def robot(hide=(),offs={},only=None,bristle=True,parent=None):
    R=[]
    for i,c,v,f,_ in pickle.load(open('robot.pkl','rb')):
        if len(f)==0 or i in hide or (only and i not in only): continue
        if i=='f04' and bristle:
            o=brush(parent)
        else: o=obj(i,v,f,pmat(i,c),parent=parent)
        d=offs.get(i) 
        if d: o.location=Vector(d)*K
        R.append(o)
    return R
def brush(parent=None,n=42000,y=-235,z=45):
    rng=np.random.default_rng(1); x=rng.uniform(-225,225,n)
    # sarmal demet: aci x'e gore kumelenir
    k=rng.integers(0,14,n); a=2*np.pi*k/14+x/225*2.6+rng.normal(0,.10,n)
    r0=24; r1=rng.uniform(42,45.3,n); bend=rng.normal(0,.05,n); dx=rng.normal(0,1.6,n)
    w=.42
    def P(r,a,xx): return np.stack([xx,y+r*np.cos(a),z+r*np.sin(a)],1)
    V=[]
    for s in(0,2.094,4.189):
        V.append(P(r0,a+math.cos(s)*w/r0,x+math.sin(s)*w)); V.append(P(r1,a+bend+math.cos(s)*w*.8/r1,x+dx+math.sin(s)*w*.8))
    V=np.stack(V,1).reshape(-1,3); b=np.arange(n)[:,None]*6
    F=np.concatenate([b+np.array([[0,1,3,2]]),b+np.array([[2,3,5,4]]),b+np.array([[4,5,1,0]])])
    o=obj('firca',V,F,mat('#1fa97c',0,.45),smooth=False,parent=parent)
    t=np.linspace(0,2*np.pi,65)[:-1]; c=[(X,y+25*np.cos(q),z+25*np.sin(q)) for X in(-225,225) for q in t]
    c+=[(-225,y,z),(225,y,z)]; f=[(i,(i+1)%64,64+(i+1)%64) for i in range(64)]+[(i,64+(i+1)%64,64+i) for i in range(64)]+[(128,(i+1)%64,i) for i in range(64)]+[(129,64+i,64+(i+1)%64) for i in range(64)]
    q=obj('govde',c,f,mat('#12704f',0,.5),parent=parent); q.parent=o; return o
def tube(pts,r,m,parent=None,cyc=False):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r*K; cu.bevel_resolution=6; cu.resolution_u=24
    s=cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for b,p in zip(s.bezier_points,pts): b.co=Vector(p)*K; b.handle_left_type=b.handle_right_type='AUTO'
    cu.materials.append(m); o=bpy.data.objects.new('t',cu); bpy.context.scene.collection.objects.link(o); o.parent=parent or root; return o
def hoses(tail=True,parent=None,end=None):
    m=mat('#1d5fae',0,.35,.3)
    tube([(3,-140,102),(28,-150,104),(40,-180,108),(30,-225,109),(0,-262,108)],4.5,m,parent)
    tube([(-189,236,97),(-176,150,104),(-160,60,104),(-158,-90,104),(-120,-138,102),(-72,-140,102)],6.5,m,parent)
    if tail: tube([(-189,300,97),(-189,360,92),(-200,450,40),(-225,560,9)]+(end or [(-280,800,8),(-250,1200,8),(-330,1700,8),(-300,2400,8)]),8,m,parent)
# ---------- panel
PW,PL=1134,2278   # y boyunca en, x boyunca boy
def panelmat(mode='trail',dust='#b08a5a',edge=-250,strips=((-225,225),),amt=.86,fade=1):
    """Hucre deseni + toz. Nesne koordinati = metre. Toz maskesi: temiz serit disinda"""
    m=bpy.data.materials.new('panel'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']
    def nd(t,**k):
        n=N.new(t)
        for a,v in k.items(): setattr(n,a,v)
        return n
    def M(op,a,b_=None,c=None):
        n=nd('ShaderNodeMath',operation=op)
        for i,x in enumerate((a,b_,c)):
            if x is None: continue
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: L.new(x,n.inputs[i])
        return n.outputs[0]
    g=nd('ShaderNodeNewGeometry'); tc=nd('ShaderNodeTexCoord'); tc.object=root
    sp=nd('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sp.inputs[0]); X,Y=sp.outputs[0],sp.outputs[1]
    uv=nd('ShaderNodeUVMap'); su=nd('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0],su.inputs[0]); U,V=su.outputs[0],su.outputs[1] # mm/1000 modul ici
    # U: en (y) 0..1.134 ; V: boy 0..2.278
    def lines(c,p,off,w): # periyodik cizgi: |frac-0.5|
        f=M('FRACT',M('DIVIDE',M('SUBTRACT',c,off),p)); d=M('MULTIPLY',M('SUBTRACT',.5,M('ABSOLUTE',M('SUBTRACT',f,.5))),p)
        return M('LESS_THAN',d,w)
    mx,my=.021,.030
    cu=(1.134-2*mx)/6; cv=(2.278-2*my)/24
    gap=M('MAXIMUM',lines(U,cu,mx,.0014),lines(V,cv,my,.0010))
    mid=M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',V,1.139)),.008)
    out=M('MAXIMUM',M('MAXIMUM',M('LESS_THAN',U,mx),M('GREATER_THAN',U,1.134-mx)),M('MAXIMUM',M('LESS_THAN',V,my),M('GREATER_THAN',V,2.278-my)))
    gap=M('MAXIMUM',M('MAXIMUM',gap,mid),out)
    bus=lines(U,cu/10,mx+cu/20,.00045)
    col=nd('ShaderNodeMix',data_type='RGBA'); col.inputs[6].default_value=lin('#0b1c3f'); col.inputs[7].default_value=lin('#8d9bb0'); L.new(M('MULTIPLY',bus,.75),col.inputs[0])
    col2=nd('ShaderNodeMix',data_type='RGBA'); L.new(col.outputs[2],col2.inputs[6]); col2.inputs[7].default_value=lin('#c9d3de'); L.new(gap,col2.inputs[0])
    # toz
    def noise(s,det=6,rough=.6):
        n=nd('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=rough; L.new(tc.outputs['Object'],n.inputs['Vector']); return n.outputs[0]
    n1=noise(3.2); n2=noise(38,4); n3=noise(900,2)
    wob=M('MULTIPLY',M('SUBTRACT',noise(14,3),.5),.022)
    clean=None
    for a,c,*e in strips:
        ed=e[0] if e else edge
        # kenar yumusak gecis
        def ss(x,lo,w): 
            n=nd('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); L.new(x,n.inputs[0]); n.inputs[1].default_value=lo-w; n.inputs[2].default_value=lo+w; return n.outputs[0]
        xx=M('ADD',X,wob)
        s=M('MULTIPLY',ss(xx,a*K,.006),M('SUBTRACT',1,ss(xx,c*K,.006)))
        s=M('MULTIPLY',s,ss(M('ADD',Y,wob),ed*K,.008))
        clean=s if clean is None else M('MAXIMUM',clean,s)
    dustv=M('MULTIPLY',M('ADD',M('ADD',.16,M('MULTIPLY',n1,1.15)),M('MULTIPLY',M('SUBTRACT',n2,.5),.75)),amt)
    dustv=M('MULTIPLY',dustv,M('ADD',.82,M('MULTIPLY',n3,.35)))
    dm=M('MINIMUM',M('MAXIMUM',dustv,0),.97)
    if clean is None: clean=0
    if mode=='dirty': mask=dm
    elif mode=='clean': mask=M('MULTIPLY',dm,0.0)
    else: mask=M('MULTIPLY',dm,M('SUBTRACT',1,clean))
    c3=nd('ShaderNodeMix',data_type='RGBA'); L.new(mask,c3.inputs[0]); L.new(col2.outputs[2],c3.inputs[6])
    dc=nd('ShaderNodeMix',data_type='RGBA'); L.new(n1,dc.inputs[0]); dc.inputs[6].default_value=lin(dust); d2=lin(dust); dc.inputs[7].default_value=[min(1,x*1.5) for x in d2[:3]]+[1]; L.new(dc.outputs[2],c3.inputs[7])
    L.new(c3.outputs[2],b.inputs['Base Color'])
    b.inputs['Specular IOR Level'].default_value=.5
    L.new(M('ADD',.06,M('MULTIPLY',mask,.85)),b.inputs['Roughness'])
    L.new(M('MULTIPLY',M('SUBTRACT',1,mask),.9),b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value=.03
    return m
def panels(ix,iy,m,gap=20,origin=(0,0),shift=(0,0,0)):
    """modul merkezleri: x = origin + i*(PL+gap), y = origin + j*(PW+gap)"""
    fr=mat('#c4c9ce',1,.35)
    V=[];F=[];UV=[];FV=[];FF=[]
    def box(x0,y0,z0,x1,y1,z1):
        n=len(FV); FV.extend([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)])
        FF.extend([[n+a for a in q] for q in((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))])
    for i in ix:
        for j in iy:
            cx=origin[0]+i*(PL+gap); cy=origin[1]+j*(PW+gap); x0,x1=cx-PL/2,cx+PL/2; y0,y1=cy-PW/2,cy+PW/2
            n=len(V); V+= [(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)]; F.append((n,n+1,n+2,n+3)); UV+=[(0,0),(0,PL*K),(PW*K,PL*K),(PW*K,0)]
            f=11; t=1.2
            box(x0,y0,-35,x0+f,y1,t); box(x1-f,y0,-35,x1,y1,t); box(x0+f,y0,-35,x1-f,y0+f,t); box(x0+f,y1-f,-35,x1-f,y1,t)
    o=obj('cam',V,F,m,smooth=False); u=o.data.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array(UV,np.float32).ravel())
    q=obj('cerceve',FV,FF,fr,smooth=False); q.location=o.location=Vector(shift)*K; return o
def drops(pos,r,m,name='d'):
    """pos Nx3, r N : ikosahedron kureler tek agda"""
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); v0=np.array([v.co[:] for v in bm.verts]); f0=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    sc=np.asarray(r); sc=sc[:,None,None]*np.ones((1,1,3)) if sc.ndim==1 else sc[:,None,:]
    V=(v0[None]*sc+np.asarray(pos)[:,None]).reshape(-1,3); F=(f0[None]+np.arange(len(pos))[:,None,None]*len(v0)).reshape(-1,3)
    return obj(name,V,F,m)
def water(n=9000,wet=1500,wetbox=(-225,225,-200,900),seed=2,splash=True):
    m=mat('#eaf6ff',0,.03,trans=1); rng=np.random.default_rng(seed)
    q=rng.integers(0,4,n); x0=np.array([-168.75,-56.25,56.25,168.75])[q]; t=rng.uniform(.02,1,n)**.7
    th=rng.uniform(-47,47,n)*np.pi/180; z=89*(1-t); x=x0+np.tan(th)*89*t; y=-288+rng.normal(0,1.2+5*t)+t*12
    drops(np.stack([x,y,z+1],1),np.clip(rng.lognormal(-.75,.4,n),.2,1.5)*(.45+.5*t),m,'sprey')
    if splash:
        k=n//5; x=rng.uniform(-240,240,k); a=rng.exponential(22,k); drops(np.stack([x,-285-rng.exponential(28,k)+10,2+a*rng.uniform(0,1,k)],1),np.clip(rng.lognormal(-.3,.5,k),.3,2.4),m,'sicrama')
    if wet:
        x=rng.uniform(wetbox[0],wetbox[1],wet); y=wetbox[2]+(wetbox[3]-wetbox[2])*rng.uniform(0,1,wet)**1.5
        r=np.clip(rng.lognormal(.35,.55,wet),.6,5); drops(np.stack([x,y,np.full(wet,.1)],1),np.stack([r,r*rng.uniform(.8,1.3,wet),r*.38],1),m,'damla')
    # ince sis perdesi
    mm=bpy.data.materials.new('sis'); mm.use_nodes=True; nt=mm.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(1,1,1,1); b.inputs['Roughness'].default_value=1
    at=nt.nodes.new('ShaderNodeUVMap'); s=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(at.outputs[0],s.inputs[0]); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1
    mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(70,1.5,1); nt.links.new(at.outputs[0],mp.inputs[0]); nt.links.new(mp.outputs[0],no.inputs[0])
    mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; nt.links.new(no.outputs[0],mu.inputs[0]); mu.inputs[1].default_value=.07
    nt.links.new(mu.outputs[0],b.inputs['Alpha'])
    for xx in(-168.75,-56.25,56.25,168.75):
        o=obj('fan',[(xx-2,-288,89),(xx+2,-288,89),(xx+95,-278,1),(xx-95,-278,1)],[(0,1,2,3)],mm,smooth=False); u=o.data.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array([.45,1,.55,1,1,0,0,0],np.float32))
def cam(pos,look,lens=50,ortho=None,fstop=None,focus=None,local=True,shift=(0,0),up=None):
    bpy.context.view_layer.update(); W=root.matrix_world if local else Matrix()
    p=W@(Vector(pos)*K); l=W@(Vector(look)*K); c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.scene.collection.objects.link(o)
    d=l-p; q=d.to_track_quat('-Z','Y'); o.rotation_euler=q.to_euler(); o.location=p
    if up is not None:
        z=-d.normalized(); x=Vector(up).cross(z).normalized(); y=z.cross(x); o.rotation_euler=Matrix((x,y,z)).transposed().to_euler()
    c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.sensor_width=36; c.clip_end=5000; c.clip_start=.01; c.shift_x,c.shift_y=shift
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho*K
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=((W@(Vector(focus or look)*K))-p).length
    bpy.context.scene.camera=o; return o
def area(pos,look,size,power,col='#ffffff',local=False):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.size=size*K; l.color=lin(col)[:3]; o=bpy.data.objects.new('a',l); bpy.context.scene.collection.objects.link(o)
    o.location=Vector(pos)*K; o.rotation_euler=(Vector(look)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); return o
def sun(dirv,power,col='#ffffff',angle=.5):
    l=bpy.data.lights.new('s','SUN'); l.energy=power; l.color=lin(col)[:3]; l.angle=math.radians(angle); o=bpy.data.objects.new('s',l); bpy.context.scene.collection.objects.link(o); o.rotation_euler=(-Vector(dirv)).to_track_quat('-Z','Y').to_euler(); return o
def world(col='#ffffff',s=1):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=lin(col); b.inputs[1].default_value=s; return w
def render(out,w,h,spp=48,transp=False,look='AgX',contrast='None',exp=0):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=spp; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.max_bounces=8; s.cycles.transmission_bounces=6; s.cycles.caustics_reflective=s.cycles.caustics_refractive=False; s.cycles.sample_clamp_indirect=5
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.film_transparent=transp; s.view_settings.view_transform=look
    try: s.view_settings.look=contrast
    except Exception as e: print(e)
    s.view_settings.exposure=exp; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA' if transp else 'RGB'; s.render.filepath=out
    s.render.use_persistent_data=False
    import time; t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',out,w,h,round(time.time()-t,1),'s')
