import copy,sys,hashlib
from pptx import Presentation
from pptx.util import Mm,Pt
from pptx.dml.color import RGBColor as C
from pptx.enum.text import PP_ALIGN as AL, MSO_ANCHOR as AN
from pptx.enum.shapes import MSO_SHAPE as SH
from PIL import Image,ImageDraw
BLUE=C(0,0x70,0xc0); INK=C(0x14,0x21,0x3a); WH=C(255,255,255)
SRC={'A':'fin/A.png','C':'fin/C.png','D1':'fin/D1.png','D2':'fin/D2.png','D3':'fin/D3.png','D4':'fin/D4.png','D5':'fin/D5.png','sim':'web/a/sim.jpg','sch':'web/a/sch.jpg','hyd':'web/a/hyd.jpg','app':'web/a/app.jpg'}
TITLE='Otonom Güneş Paneli Temizleme Robotu'
NAMES='Muhammed Emir Tokaç (öğrenci no), Yusuf Taha Sarıbekiroğlu (öğrenci no),\nYusuf Serdar Yalçıner (öğrenci no) ve Barış Berker Arslan (öğrenci no)'
MAIL='e-posta@kocaeli.edu.tr     Danışman: Doç. Dr. Öznur Küçüksarı'
OZET='Panelde biriken toz elektrik üretimini düşürüyor. Panelin üzerinde kendi yürüyen, su ve fırçayla temizleyen, kenara gelince duran paletli bir robot tasarladık.'
LIT=['Bursa’daki çatı santrallerinde kirlenme kaybı %5–17 [1].','Su ile fırçalamak invertör çıkışını ≈%9,1 artırmış [2].','Nem tozu cama yapıştırıyor, kuru fırça yetmiyor [3].','Islak camda kayma sorun [4], bu yüzden palet seçtik.']
MEK='Alüminyum şasi, iki palet, 45 cm rulo fırça. 3B modelde ≈14 kg.'
ELK='24 V akü, ESP32 ve üç motor sürücü. Acil stop, motorların gücünü röleyle keser.'
SU='Damacana ve pompa yerde durur. Robotta yalnız vana ve 4 nozul var.'
YAZ='Yol planı Webots’ta denendi. Robot telefondan izlenecek (ekran demo verisi).'
SON=['Afişteki robot 3B modeldir. Devre şeması ve parça listesi de hazır, prototipin yapımına geçiliyor.','Simülasyonda 15° panelin %88,8’i 26 dakikada temizlendi (robotun kaymadığı kabul edildi).','Sırada ıslak camda tutunma testi ve robotun montajı var.']
REF=['[1] Uykan vd., 2025. Sustainability 17(17):8038.','[2] Özdemir ve Gökrem, 2025. Gaziosmanpaşa Bilimsel Araştırma Dergisi 14(1):107–120.','[3] Najmi ve Rachid, 2023. Energies 16(24):7960.','[4] Yang vd., 2023. Applied Sciences 13(12):6967.']
HD={'Yapılan Çalışma-1':'Yapılan Çalışma-1: Mekanik','Yapılan Çalışma-2':'Yapılan Çalışma-2: Elektrik ve Elektronik','Yapılan Çalışma-3':'Yapılan Çalışma-3: Su Sistemi','Yapılan Çalışma-4':'Yapılan Çalışma-4: Yazılım ve Uygulama'}
class P:
    def __init__(s,n): 
        s.n=n; s.pr=Presentation('tpl/t.pptx'); s.sl=s.pr.slides[0]; s.h={}
        for q in s.sl.shapes:
            if not q.has_text_frame: continue
            t=q.text_frame.text.strip()
            if t.startswith('Sualtı'): s.set(q,TITLE)
            elif t.startswith('Gürkan'):
                ps=q.text_frame.paragraphs; l=NAMES.split('\n'); s.setp(ps[0],l[0]); np=copy.deepcopy(ps[0]._p); ps[0]._p.addnext(np); ps=q.text_frame.paragraphs; s.setp(ps[1],l[1]); s.setp(ps[2],MAIL)
                for k in(0,1):
                    for r in ps[k].runs: r.font.size=Pt(20)
                for r in ps[2].runs:
                    r.font.size=Pt(17)
                    for e in r._r.rPr.findall('{http://schemas.openxmlformats.org/drawingml/2006/main}hlinkClick'): r._r.rPr.remove(e)
                    r.font.color.rgb=INK; r.font.underline=False
                q.top=Mm(91)
            elif t in HD or t in('Giriş ve Literatür','Sonuçlar','Referanslar') or t.startswith('Özet'):
                k=t; s.h[k.split(' /')[0]]=q
                if t in HD: s.set(q,HD[t])
                if t.startswith('Özet'): pass
                else:
                    L=t in('Giriş ve Literatür','Yapılan Çalışma-1','Sonuçlar'); q.left=Mm(24 if L else 258); q.width=Mm(218 if L else 222)
        for q in s.sl.shapes:
            if q.has_text_frame and q.text_frame.text.strip()==TITLE: q.top=Mm(74)
    def setp(s,p,t):
        r=p.runs; r[0].text=t
        for x in r[1:]: x._r.getparent().remove(x._r)
    def set(s,q,t): s.setp(q.text_frame.paragraphs[0],t)
    def head(s,k,y,col=None,x=None,w=None):
        q=s.h[k]; q.top=Mm(y)
        if x is not None: q.left=Mm(x); q.width=Mm(w)
        if col is not None:
            for r in q.text_frame.paragraphs[0].runs: r.font.color.rgb=col
    def txt(s,x,y,w,h,t,sz=20,col=INK,bold=False,al='l',bullet=False,anc='t',gap=5):
        b=s.sl.shapes.add_textbox(Mm(x),Mm(y),Mm(w),Mm(h)); f=b.text_frame; f.word_wrap=True; f.margin_left=f.margin_right=f.margin_top=f.margin_bottom=0
        f.vertical_anchor={'t':AN.TOP,'m':AN.MIDDLE}[anc]
        for i,l in enumerate([t] if isinstance(t,str) else t):
            p=f.paragraphs[0] if i==0 else f.add_paragraph(); p.alignment={'l':AL.LEFT,'c':AL.CENTER}[al]; p.space_after=Pt(gap)
            if bullet:
                pp=p._p.get_or_add_pPr(); pp.set('marL','260000'); pp.set('indent','-260000')
                from lxml import etree; e=etree.SubElement(pp,'{http://schemas.openxmlformats.org/drawingml/2006/main}buChar'); e.set('char','•')
            r=p.add_run(); r.text=l; r.font.size=Pt(sz); r.font.name='Arial'; r.font.bold=bold; r.font.color.rgb=col
        return b
    def rect(s,x,y,w,h,col,adj=.1,back=True):
        q=s.sl.shapes.add_shape(SH.ROUNDED_RECTANGLE,Mm(x),Mm(y),Mm(w),Mm(h)); q.adjustments[0]=adj; q.fill.solid(); q.fill.fore_color.rgb=col; q.line.fill.background()
        if back: s.back(q)
        return q
    def back(s,q): t=s.sl.shapes._spTree; t.remove(q._element); t.insert(2,q._element)
    def pic(s,n,x,y,w,h,fx=.5,fy=.5,z=1,dpi=220,frame=None):
        """kutuyu dolduracak sekilde kirp; z>1 yaklastirir"""
        im=Image.open(SRC[n]).convert('RGB'); a=w/h; W,H=im.size
        cw,ch=(W,W/a) if W/a<=H else (H*a,H); cw/=z; ch/=z
        x0=(W-cw)*fx; y0=(H-ch)*fy; im=im.crop((round(x0),round(y0),round(x0+cw),round(y0+ch)))
        t=round(w/25.4*dpi)
        if im.width>t: im=im.resize((t,round(t/a)),Image.LANCZOS)
        if frame: # cerceve kosesine uyan beyaz koseler
            m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,im.width-1,im.height-1),frame/w*im.width,fill=255); im=Image.composite(im,Image.new('RGB',im.size,'#fff'),m)
        f=f'okul/img/{s.n}_{n}_{hashlib.md5(repr((x,y,w,h)).encode()).hexdigest()[:5]}.jpg'; im.save(f,quality=92,subsampling=0)
        q=s.sl.shapes.add_picture(f,Mm(x),Mm(y),Mm(w),Mm(h)); q.name=n
        if frame: s.back(q)
        else: q.line.color.rgb=C(0xc9,0xd6,0xe4); q.line.width=Pt(1)
        return q
    def common(s,col=INK):
        s.txt(29,617,208,66,SON,20,bullet=True,gap=5); s.txt(262,617,214,66,REF,17.5,gap=5)
    def ozet(s,w=300,num=True):
        q=s.h['Özet']; q.left=Mm(29); q.width=Mm(110); q.top=Mm(130)
        from pptx.enum.text import PP_ALIGN; q.text_frame.paragraphs[0].alignment=PP_ALIGN.LEFT
        s.txt(31.5,146,w,38,OZET,24)
        if num:
            for x,a,b in((345,'%5–17','kirlenme kaybı [1]'),(412,'≈%9,1','sulu fırçanın kazancı [2]')):
                s.txt(x,137,64,20,a,46,BLUE,True,'c'); s.txt(x,160,64,18,b,17,INK,False,'c')
    def save(s): s.pr.save(f'okul/{s.n}.pptx')
def sag(p,v=1):
    p.head('Yapılan Çalışma-2',201)
    if v==1: p.pic('D3',260,216,109,98,.45,.4); p.pic('sch',373,216,106,98,0,0)
    if v==2: p.pic('sch',260,216,219,98,0,0)
    if v==3: p.pic('D3',260,216,219,98,.5,.42)
    p.txt(262,318,214,18,ELK,19)
    p.head('Yapılan Çalışma-3',342); (p.pic('hyd',260,357,115,72,1,.05,1.115),p.pic('D1',379,357,100,72,.6,.7)) if v==2 else (p.pic('D1',260,357,100,72,.6,.7),p.pic('hyd',364,357,115,72,1,.05,1.115)); p.txt(262,433,214,18,SU,19)
    p.head('Yapılan Çalışma-4',457); (p.pic('app',260,472,67,92,.5,0),p.pic('sim',331,472,148,92,.5,.5)) if v==2 else (p.pic('sim',260,472,148,92,.5,.5),p.pic('app',412,472,67,92,.5,0)); p.txt(262,568,214,18,YAZ,19)
RAD=19
# 1
p=P('1_Gunesin_onunu_aciyoruz'); p.ozet(); p.common()
p.pic('A',26,216,214,138,.4,.56); p.head('Giriş ve Literatür',201); p.txt(29,360,208,58,LIT,21,bullet=True,gap=4)
p.head('Yapılan Çalışma-1',416); p.pic('D2',26,431,105,104,.45,.6); p.pic('D4',135,431,105,104,.6,.5); p.txt(29,541,208,20,MEK,19)
sag(p); p.save()
# 2
p=P('2_Icinde_ne_var'); p.ozet(); p.common()
p.rect(20,196,226,394,C(0xff,0xdf,0x85),RAD/226)
p.head('Giriş ve Literatür',201); p.txt(31,218,206,56,LIT,21,bullet=True,gap=4); p.head('Yapılan Çalışma-1',275)
im=Image.open('fin/B.png'); bb=im.getbbox(); im=im.crop(bb); im=im.resize((1900,1900*im.height//im.width),Image.LANCZOS); im.save('okul/img/B.png'); BX,BY,BW=29,306,208; BH=BW*im.height/im.width
p.sl.shapes.add_picture('okul/img/B.png',Mm(BX),Mm(BY),Mm(BW),Mm(BH)); print('B',bb,BH,BY+BH)
OW,OH=2700,3024
def call(t,fx,fy,tx,ty,w,al):
    X=BX+(fx*OW-bb[0])/(bb[2]-bb[0])*BW; Y=BY+(fy*OH-bb[1])/(bb[3]-bb[1])*BH
    c=p.sl.shapes.add_connector(1,Mm(X),Mm(Y),Mm(tx),Mm(ty)); c.line.color.rgb=INK; c.line.width=Pt(1.5)
    d=p.sl.shapes.add_shape(SH.OVAL,Mm(X-1.2),Mm(Y-1.2),Mm(2.4),Mm(2.4)); d.fill.solid(); d.fill.fore_color.rgb=INK; d.line.fill.background()
    b=p.txt(tx+1.5 if al=='l' else tx-w-1.5,ty-3.5,w,8,t,17,INK,True); 
    if al=='r': b.text_frame.paragraphs[0].alignment=AL.RIGHT
call('Pano',.43,.20,92,304,60,'r'); call('ESP32 ve sürücüler',.43,.385,88,338,66,'r'); call('Alüminyum şasi',.36,.575,72,378,50,'r')
call('2 × 12 V akü',.735,.335,201,352,38,'l'); call('Arka sensör',.745,.475,196,392,42,'l'); call('Palet',.80,.66,212,424,26,'l')
call('Ön sensör',.437,.775,160,538,50,'l'); call('Rulo fırça',.215,.845,66,548,40,'r')
p.txt(32,568,202,18,MEK,19,al='c'); sag(p,2); p.save()
# 3
p=P('3_Tozu_sil_gunesi_al'); p.ozet(); p.common()
p.pic('C',20.3,196.3,225.4,393.4,.5,1,frame=RAD)
q=p.rect(28,214,210,54,C(0xf7,0xea,0xd3),.12,False); p.head('Giriş ve Literatür',201,INK); p.txt(35,220,198,58,LIT,21,bullet=True,gap=4)
p.rect(60,532,146,48,C(0x0b,0x1e,0x3b),.14,False); p.sl.shapes._spTree.append(p.h['Yapılan Çalışma-1']._element); p.head('Yapılan Çalışma-1',535,WH,63,140); p.txt(68,552,130,26,MEK,19,WH,al='c'); sag(p,3); p.save()
# 4
p=P('4_Mozaik'); p.ozet(238,False); p.common()
p.pic('D5',282,130,196,55,.9,.6,1.05)
p.head('Giriş ve Literatür',201)
for x,a,b in((28,'%5–17','kirlenme kaybı [1]'),(136,'≈%9,1','sulu fırçanın kazancı [2]')):
    p.rect(x,218,102,40,C(0xe6,0xf1,0xfa),.12,False); p.txt(x,222,102,20,a,46,BLUE,True,'c'); p.txt(x,244,102,12,b,18,INK,False,'c')
p.txt(29,263,208,26,LIT[2:],20.5,bullet=True,gap=4)
p.head('Yapılan Çalışma-1',291); p.pic('A',26,306,214,112,.35,.6); p.pic('D2',26,422,105,68,.4,.6); p.pic('D4',135,422,105,68,.6,.5); p.pic('C',26,494,105,70,.5,.33); p.pic('D1',135,494,105,70,.95,.7,1.9); p.txt(29,568,208,18,MEK,20,al='c')
p.head('Yapılan Çalışma-2',201); p.pic('D3',260,216,219,86,.5,.42); p.pic('sch',260,306,219,54,0,.02,1.5); p.txt(262,364,214,18,ELK,19)
p.head('Yapılan Çalışma-3',382); p.pic('D1',260,397,92,66,.5,.7); p.pic('hyd',356,397,123,66,1,.5,1.3); p.txt(262,467,214,10,SU,16.5)
p.head('Yapılan Çalışma-4',476); p.pic('sim',260,491,148,76,.5,.35); p.pic('app',412,491,67,76,.5,0); p.txt(262,571,214,16,YAZ,16.5); p.save()
