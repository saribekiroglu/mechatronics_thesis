import sys,re,json,subprocess
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import geo,data
from openpyxl import Workbook
from openpyxl.styles import *
from openpyxl.utils import get_column_letter as L
from openpyxl.drawing.image import Image
R=os.environ.get('CIZIM_KLASORU','.')+'/'
OUT=sys.argv[1]
mass={}
for f in ('/tmp/b.txt','/tmp/facts.txt'):
    for m in re.finditer(r'PARTS "(\w+)".*?\| "([\d.]+) (k?g)"',open(f).read()): mass[m[1]]=float(m[2])*(1000 if m[3]=='kg' else 1)
P={p.id:p for p in geo.PARTS}
rows={r[0]:r for r in data.al(data.T)}; civ={r[0]:r for r in data.al(data.CIV)}
GR=[('m','Şasi'),('t','Palet ve tahrik'),('f','Fırça'),('s','Su'),('a','Akü'),('p','Pano ve elektrik malzemesi'),('e','Kartlar ve sensörler'),('k','Kenar algılama mekaniği'),('r','Direnç, kondansatör, diyot')]
miss=[i for i in P if i not in rows and i not in civ]+[i for i in list(rows)+list(civ) if i not in P]; assert not miss,miss
F='Calibri'; HB=PatternFill('solid',fgColor='1F3A5F'); SB=PatternFill('solid',fgColor='DCE6F1')
DC={'KESİN':'E2F0D9','VARSAYIM':'FFF2CC','ÖNERİ':'DDEBF7','AÇIK':'F8CBAD'}
thin=Side(style='thin',color='D0D5DB'); BD=Border(bottom=thin)
wb=Workbook()
def sheet(t,head,w,title,sub=None):
    ws=wb.create_sheet(t); ws.sheet_view.showGridLines=False
    ws['A1']=title; ws['A1'].font=Font(name=F,size=15,bold=True,color='1F3A5F')
    if sub: ws['A2']=sub; ws['A2'].font=Font(name=F,size=10,color='555555')
    for i,h in enumerate(head,1):
        c=ws.cell(4,i,h); c.font=Font(name=F,bold=True,color='FFFFFF'); c.fill=HB; c.alignment=Alignment(vertical='center',wrap_text=True); ws.column_dimensions[L(i)].width=w[i-1]
    ws.row_dimensions[4].height=24; ws.freeze_panes='C5'
    ws.page_setup.orientation='landscape'; ws.page_setup.fitToWidth=1; ws.page_setup.fitToHeight=0; ws.sheet_properties.pageSetUpPr.fitToPage=True; ws.print_title_rows='4:4'
    ws._w=w; return ws
def add(ws,vals,dcol=None,bold=False,fill=None):
    r=ws.max_row+1
    n=1
    for i,v in enumerate(vals,1):
        c=ws.cell(r,i,v if v!='' else None); c.font=Font(name=F,size=10,bold=bold); c.alignment=Alignment(vertical='top',wrap_text=True,horizontal='center' if isinstance(v,(int,float)) else None); c.border=BD
        if fill: c.fill=fill
        if isinstance(v,str) and v[:1]!='=': n=max(n,sum(-(-max(len(x),1)//max(int(ws._w[i-1]*1.05),1)) for x in v.split('\n')))
        if dcol==i and v in DC: c.fill=PatternFill('solid',fgColor=DC[v])
    ws.row_dimensions[r].height=13.5*n+3
    return r
H=['Kod','Parça','Robotta','Yedek','Özellik','Nerede','Nasıl bağlı','Temin','Durum','Kaynak ve not','Kütle (g)']
W=[7,38,15,12,40,40,40,11,12,36,9]
ws=sheet('Parça listesi',H,W,'GES temizleme robotu Rev5: parça listesi','Kodlar 3B çizimdeki kodlarla aynı. Cıvatalar ayrı sayfada. Kütleler çizimden, tartılmadı.')
ad=lambda p:p.ad.split(' ',1)[1]
def yed(y): return int(y) if y.isdigit() else y
mr=[]
for k,g in GR:
    add(ws,[None,g]+[None]*9,bold=True,fill=SB)
    for i,r in rows.items():
        if i[0]!=k: continue
        _,oz,ne,na,te,du,ka,ye=r; p=P[i]
        q=add(ws,[i.upper(),ad(p),p.adet,yed(ye) if ye!='0' else '',oz,ne,na,te,du,ka,round(mass[i],1 if mass[i]<100 else 0)],9); mr.append(q)
add(ws,[None,'Kablo, su ve sarf (çizimde yok)']+[None]*9,bold=True,fill=SB)
for i,a,q,oz,ne,na,te,du,ka in data.X: add(ws,[i.upper(),a,int(q) if q.isdigit() else q,'',oz,ne,na,te,du,ka,''],9)
last=ws.max_row; ws.auto_filter.ref=f'A4:K{last}'
# civata
wc=sheet('Cıvata ve somun',['Kod','Parça ve kullanıldığı yer','Adet','Standart ve not','Kütle (g)'],[7,62,9,62,10],'Cıvata, somun, pul ve ara parçalar','Adetler çizimden sayıldı. Siparişte en az %10 fazla al.')
for p in geo.PARTS:
    if p.id in civ: add(wc,[p.id.upper(),ad(p),p.adet,civ[p.id][1],round(mass[p.id],1)])
cl=wc.max_row
# siparis ozeti
S=[('M5×8 bombe başlı',['c01','c03','c05','c07','c09','c26','c28'],{}),('M5×8 havşa başlı',['c45'],{}),('M5×10 bombe başlı',['c46'],{}),('M5×12 bombe başlı',['c25'],{}),('M5×20 havşa başlı',['c11'],{}),('M5×20 inox',['c24'],{}),('M5×25 havşa başlı',['c15'],{}),('M5×50 bombe başlı',['c12'],{}),('M5 T somun (kanal 6)',['c02','c04','c06','c08','c10','c27'],{}),('M5 fiberli somun',['c13','c16','c24','c25'],{}),('M5 pul',['c05','c46','c14','c24','c25'],{}),('M5 contalı pul',['c24'],{}),
('M8×55 bombe başlı',['c19'],{}),('M8×50 bombe başlı',['c22'],{}),('M8×12 bombe başlı',['c48'],{}),('M8 fiberli somun',['c20'],{}),('M8 pul',['c21'],{}),
('M4×10 bombe başlı',['c17'],{}),('M4×12 bombe başlı',['c35'],{}),('M4×16 bombe başlı',['c18'],{}),('M4×20 setuskur',['c23'],{}),('M4×30 bombe başlı',None,2),('M4×20 bombe başlı (makara aksı)',None,2),('M4 fiberli somun (kol ve vana)',['c34','c35'],{}),('M4×40, M4×25, M4×12 (pano içi, somunlu)',['c43'],{}),
('M3×8 bombe başlı (sensör ve plaket üstü)',None,8),('M3×8 havşa başlı (plaket altı)',None,6),('M3×6 bombe başlı',None,6),('M3×6 havşa başlı',None,6),('M3×10 bombe başlı',['c30'],{}),('M3×12 bombe başlı, pul ve somunlu',['c40'],{}),('M3×35 silindir başlı',['c44'],{}),('M3 pirinç insert',['c31'],{}),('M3 aralık 60 mm',['c37'],{}),('M3 aralık 10 mm',['c41'],{}),('M3 aralık 3 mm',['c39'],{}),('M2×25 + somun',['c32'],{}),('M4 somun DIN 934 (kasnak)',['c47'],{})]
add(wc,['']*5); add(wc,[None,'Boya göre toplam (sipariş için)',None,'Nereden',None],bold=True,fill=SB)
import openpyxl
rr={wc.cell(q,1).value:q for q in range(5,cl+1)}
for a,ks,n in S:
    if ks: q=add(wc,['',a,'='+'+'.join(f'C{rr[k.upper()]}' for k in ks),', '.join(k.upper() for k in ks),'']); wc.cell(q,3).alignment=Alignment(horizontal='center',vertical='top')
    else: add(wc,['',a,n,{'M4×30':'C33','M4×20':'C33'}.get(a[:5],'C29, C38' if 'sensör' in a else 'C38' if 'plaket' in a else 'C42'),''])
# kablolar
kb=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kablo.json'))); allk=[k for k in kb if k[0]<'2']+[list(k) for k in data.K2]+[k for k in kb if k[0]>='2']
assert len(allk)==88
wk=sheet('Kablolar',['No','Nereden','Nereye','Kablo','Not'],[7,34,40,32,70],'Kablo bağlantıları: 88 satır','Emir’in nihai raporundan aynen alındı.')
for k in allk: add(wk,k)
add(wk,['']*5); add(wk,['','Enkoderli motorun 6 pinli soketi (her palet motorunda)','','',''],bold=True,fill=SB)
for j,e in enumerate(data.ENC): add(wk,[e[0] if j else '',e[2] if j else 'İşi',e[3],e[1],'' if j else 'Renkler bir üreticinin kataloğundan. Alınan motorda kontrol et.'],bold=j==0)
wp=sheet('ESP32 pinleri',['Pin','Sinyal','Yön','Nereye'],[14,24,12,60],'ESP32 pin tablosu','18 sinyal kesin (elektrik raporu, Blok 5). Enkoder pinleri açık.')
for g in data.GP: q=add(wp,g); 
for q in range(5,wp.max_row+1):
    if wp.cell(q,1).value=='Belirsiz':
        for i in range(1,5): wp.cell(q,i).fill=PatternFill('solid',fgColor=DC['AÇIK'])
wd=sheet('Robot dışı',['Malzeme','Adet','Özellik','Ne için','Kaynak'],[36,9,46,40,26],'Robotun üstünde olmayan malzeme')
for d in data.DIS: add(wd,d)
wa=sheet('Açık konular',['Tür','Konu','Durum','Kim'],[16,38,95,14],'Listeyi yaparken çıkan konular')
for d in data.ACIK: add(wa,d)
wl=sheet('Mağaza linkleri',['Kod','Parça','Adet','Mağaza','Birim (TL, KDV dahil)','Tutar (TL)','Durum','Link','Not'],[13,36,11,20,14,12,22,60,58],'Emir’in listesinde olmayan parçaların linkleri','31.12.2026 ve 01.01.2027’de arandı. Fiyat ve stok değişebilir; kargo dahil değil.')
for k,a,n,m,f,d,u,o in data.LINK:
    q=add(wl,[k,a,n,m,f,'',d,u,o])
    if f!='': wl.cell(q,6,f'=C{q}*E{q}'); wl.cell(q,5).number_format=wl.cell(q,6).number_format='#,##0.00'
    if u: wl.cell(q,8).hyperlink=u; wl.cell(q,8).font=Font(name=F,size=10,color='0563C1',underline='single')
ql=wl.max_row; q=add(wl,['','Fiyatı görülenlerin toplamı','','','','','','',''],bold=True,fill=SB); wl.cell(q,6,f'=SUM(F5:F{ql})').number_format='#,##0.00'; wl.cell(q,6).font=Font(name=F,size=10,bold=True)
wi=wb.create_sheet('Çizimler'); wi.sheet_view.showGridLines=False
wi['A1']='Robotun çizimi'; wi['A1'].font=Font(name=F,size=15,bold=True,color='1F3A5F')
r=3
for t,f in (('Bütün robot','look.png'),('Kabuk ve palet kayışları kaldırılmış hâli','d.png'),('Pano içi: üst kat','a.png'),('Pano içi: alt kat','b.png')):
    wi.cell(r,1,t).font=Font(name=F,bold=True,size=12); im=Image(R+f); im.width,im.height=960,720; wi.add_image(im,f'A{r+1}'); r+=39
# ozet
from openpyxl.worksheet.properties import PageSetupProperties
w0=wb['Sheet']; w0.sheet_properties.pageSetUpPr=PageSetupProperties(fitToPage=True); w0.title='Özet'; w0.sheet_view.showGridLines=False
for c,w in zip('ABC',(34,14,70)): w0.column_dimensions[c].width=w
def put(r,v,b=False,sz=11):
    for i,x in enumerate(v,1):
        c=w0.cell(r,i,x); c.font=Font(name=F,size=sz,bold=b); c.alignment=Alignment(wrap_text=True,vertical='top',horizontal='left')
w0['A1']='GES temizleme robotu Rev5: malzeme listesi'; w0['A1'].font=Font(name=F,size=16,bold=True,color='1F3A5F')
w0['A2']='01.01.2027. Elektrik tarafı Emir’in alım listesinden, mekanik tarafı Rev5 çiziminden.'
PL="'Parça listesi'!"; CV="'Cıvata ve somun'!"
D=[('Kalem (çizilen parça)',f"=COUNT({PL}K5:K{last})",'Cıvatalar hariç'),('Cıvata ve ara parça kalemi',f"=COUNT({CV}E5:E{cl})",''),('Parça toplamı, adet',f"=SUMPRODUCT(ISNUMBER({PL}K5:K{last})*1,{PL}C5:C{last})" if 0 else f"=SUMIFS({PL}C5:C{last},{PL}K5:K{last},\">0\")",'Çizilen parçalar, yedekler hariç'),('Cıvata, somun, pul, adet',f"=SUM({CV}C5:C{cl})",'Pul ve somunuyla yazılan setler tek sayıldı'),('Çizimdeki kütle (kg)',f"=ROUND((SUM({PL}K5:K{last})+SUM({CV}E5:E{cl}))/1000,1)",'Kablo, hortum, yay ve üst kapak yok. Tartılmadı')]
w0.page_setup.orientation='landscape'; w0.page_setup.fitToWidth=1; w0.page_setup.fitToHeight=0; w0.sheet_properties.pageSetUpPr.fitToPage=True
r=4; put(r,('Sayılar','',''),True,12)
for d in D: r+=1; put(r,d)
r+=2; put(r,('Durum','Kalem','Anlamı'),True,12)
for k,a in (('KESİN','Raporda, çizimde veya Emir’in listesinde var'),('VARSAYIM','Yazılı ama henüz doğrulanmadı veya karar aşamasında'),('ÖNERİ','Tasarımda eksikti, robot çalışsın diye ben ekledim. Onay bekliyor'),('AÇIK','Tipi veya ölçüsü seçilmedi')):
    r+=1; put(r,(k,f'=COUNTIF({PL}I5:I{last},A{r})',a)); w0.cell(r,1).fill=PatternFill('solid',fgColor=DC[k])
r+=2; put(r,('Temin','Kalem',''),True,12)
for k,a in (('Elde','Emir’in elindeki kartlar'),('Alınacak','Satın alınacak'),('İmal','Kesim, büküm, torna'),('3B baskı','PETG veya TPU')): r+=1; put(r,(k,f'=COUNTIF({PL}H5:H{last},A{r})',a))
r+=2; put(r,('3B çizim','',''),True,12); r+=1
w0.cell(r,1,'https://claude.ai/artifact/AUSs7RfHDakWgr2mWS46Z1').hyperlink='https://claude.ai/artifact/AUSs7RfHDakWgr2mWS46Z1'; w0.cell(r,1).font=Font(name=F,color='0563C1',underline='single'); w0.cell(r,1).alignment=Alignment(wrap_text=False)
wb._sheets=[wb[n] for n in ('Özet','Parça listesi','Cıvata ve somun','Mağaza linkleri','Kablolar','ESP32 pinleri','Açık konular','Robot dışı','Çizimler')]; wb.active=0
for s_ in wb: s_.sheet_view.tabSelected=(s_.title=='Özet')
wb.save(OUT)
