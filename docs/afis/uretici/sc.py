import sys,rob; from rob import *
name=sys.argv[1]; W=int(sys.argv[2]); SPP=int(sys.argv[3]); out=f'/home/user/p/r_{name}.png'
rob.reset(); 
def sky(el,rot,st=1,sun=True,ssize=.545,**k):
    w=world(); nt=w.node_tree; s=nt.nodes.new('ShaderNodeTexSky')
    s.sun_elevation=math.radians(el); s.sun_rotation=math.radians(rot); s.sun_disc=sun; s.sun_size=math.radians(ssize)
    for a,v in k.items():
        try: setattr(s,a,v)
        except Exception as e: print(a,e)
    nt.links.new(s.outputs[0],nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value=st
def ground(z,c1='#8d7a52',c2='#6d6f3a'):
    m=mat(c1,0,.95); nt=m.node_tree; b=nt.nodes['Principled BSDF']; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.35; n.inputs['Detail'].default_value=8
    tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],n.inputs['Vector']); x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=lin(c1); x.inputs[7].default_value=lin(c2)
    r=nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.4; r.inputs[2].default_value=.6; nt.links.new(n.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],x.inputs[0]); nt.links.new(x.outputs[2],b.inputs['Base Color'])
    o=obj('yer',[(-4e6,-4e6,z),(4e6,-4e6,z),(4e6,4e6,z),(-4e6,4e6,z)],[(0,1,2,3)],m,smooth=False); o.parent=None; return o
R2=math.sqrt(2)
if name=='A':
    rob.root.rotation_euler=(0,math.radians(15),0)
    robot(); hoses(True); water(9000,1400,(-222,222,-190,1500))
    panels((0,1),range(-4,16),panelmat(edge=-262,amt=.9,dust='#a98d68'),origin=(-560,-200))
    far=panelmat('dirty',amt=.35)
    for k in range(1,7):
        for s in(-1,1): panels((0,1),range(-2,40),far,origin=(-560,-200),shift=(s*k*7000*math.cos(math.radians(15)),0,s*k*7000*math.sin(math.radians(15))))
    ground(-1700)
    sky(float(sys.argv[4]) if len(sys.argv)>4 else 7,float(sys.argv[5]) if len(sys.argv)>5 else 150,float(sys.argv[6]) if len(sys.argv)>6 else .16)
    area((-500,-2200,900),(0,-200,80),1200,34,'#ffe0bd',)
    cam((640,-1480,660),(-78,80,175),47,fstop=9,focus=(60,-200,80))
    render(out,W,round(W*R2),SPP,exp=.0,contrast='AgX - Medium High Contrast')
if name=='B':
    G=lambda s:s.split(); O={}
    def put(ids,d): 
        for i in G(ids): O[i]=d
    put('p02 p19 p20 p21 p22 p23 c36',(0,0,560))
    put('p24 p25 p26 p18 e01 e02 e07 e08 e09 e10 r05 r06 r07 r08 r09 r11',(0,0,440))
    put('e03 e04 e05 e06 r12 r01 r02 r03 r04 r10 r13 p03 p08 p09 p10 p11 p12 p13 p14 p15 p16 p17 c37 c38 c39 c40 c41 c42 c43 c44',(0,0,340))
    put('p01 p04 p05 p06 p07 c24',(0,0,215))
    put('a01 a02 a03 a04 a05 a06 a07 a08 c25',(0,110,300)); O['a03']=(0,110,390)
    put('m06 m11 m12 c05 c46 s01 s02 c35',(0,0,110)); put('s08 s09',(0,0,110))
    put('f04 f05 f07 f09',(0,-170,-170)); put('f03',(0,-85,-85)); put('f08',(75,-60,-40)); 
    put('s03 s04 s05 s06 s07',(0,-150,60)); put('k01 k02 k03 k04 e12 c30 c31 c32 c33 c34',(0,-150,-20)); put('e11 k05 c26 c27 c29',(0,150,0))
    H=G('c28')
    robot(hide=H); 
    # iki yana ayrilan parcalar x isaretine gore
    import pickle
    for o in list(bpy.data.objects):
        i=o.name.split('.')[0]
        if i in O: o.location=Vector(O[i])*K
        elif i=='firca': o.location=Vector(O['f04'])*K
    def side(ids,dx,dz=0,dy=0):
        for o in list(bpy.data.objects):
            if o.name.split('.')[0] in G(ids) and o.type=='MESH':
                v=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); v[:,0]+=np.sign(v[:,0])*dx*K; v[:,2]+=dz*K; o.data.vertices.foreach_set('co',v.ravel()); o.data.update()
    side('m02 c12',185,-10); side('t05 t06 t07 t08 t09 t10 t11 c19 c23 c47 m09 c14',85,-10)
    world('#ffffff',.55); area((-1500,-1500,2200),(0,0,200),1200,120); area((1800,-600,900),(0,0,200),900,45); area((0,1800,1500),(0,0,300),900,50)
    cam((2600,-3300,2500),(0,10,255),100,ortho=1440)
    render(out,W,round(W*1.12),SPP,transp=True,look='AgX',contrast='AgX - Medium High Contrast')
if name=='C':
    robot(); hoses(True,end=[(-205,700,8),(-150,1000,8),(-170,1400,8),(-120,2000,8)]); water(9000,2200,(-222,222,-190,1100))
    panels((0,),range(-3,4),panelmat(edge=-262,amt=1.05,dust='#b99468'),origin=(300,330))
    world('#cfe0f5',.55); sun((-.55,-.5,1),3.6,'#fff0d8',1.0)
    cam((0,60,4000),(0,60,0),50,ortho=1560,up=(0,-1,0))
    render(out,W,round(W*R2),SPP,contrast='AgX - Medium High Contrast')
if name[0]=='D':
    rob.root.rotation_euler=(0,math.radians(12),0)
    k=name[1]; asp=float(sys.argv[4]); ox,oy=(-560,-200)
    if k=='4': oy=-262+30-PW/2+0  # panel kenari fircanin hemen onunde
    hid=()
    if k=='3': hid=('p02','c36','p19','p20','p21','p22','p23')
    robot(hide=hid); hoses(True)
    if k!='4': water(12000,1600,(-222,222,-190,900))
    if k=='4':
        # kenar: y=-262 oncesi bosluk
        panels((0,),range(0,8),panelmat('clean'),origin=(-560,-322+PW/2))
    else: panels((0,1,-1),range(-4,10),panelmat(edge=-262,amt=.92,dust='#ad9068'),origin=(ox,oy))
    ground(-1500)
    sky(28,{'1':215,'2':200,'3':200,'4':160,'5':215}[k],.12)
    area((900,-1500,1100),(0,-150,80),900,22,'#ffffff')
    c={'1':dict(pos=(430,-640,150),look=(70,-250,55),lens=50,fstop=8,focus=(120,-270,50)),
       '2':dict(pos=(800,-480,230),look=(225,60,40),lens=70,fstop=9,focus=(238,30,40)),
       '3':dict(pos=(330,-420,720),look=(0,-5,110),lens=55),
       '4':dict(pos=(610,-690,170),look=(212,-262,55),lens=74,fstop=11,focus=(228,-290,50)),
       '5':dict(pos=(1000,1230,800),look=(30,60,90),lens=66,shift=(-.15,.03))}[k]
    cam(**c); render(out,W,round(W/asp),SPP,contrast='AgX - Medium High Contrast',exp=-.35 if k=='5' else 0)
