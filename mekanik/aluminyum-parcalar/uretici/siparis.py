# Alüminyum sipariş listesi (fiyatlar 01.01.2027'de mağaza sayfalarından okundu)
import sys
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
wb=Workbook(); ws=wb.active; ws.title='Sipariş listesi'
HD=PatternFill('solid',fgColor='17496B'); SEC=PatternFill('solid',fgColor='DCE8F0'); INP=PatternFill('solid',fgColor='FFF6D6')
S=Side(style='thin',color='B8C0C6'); BR=Border(S,S,S,S); W=Alignment(wrap_text=True,vertical='top')
def row(w,r,v,head=0,bold=0):
    for i,x in enumerate(v,1):
        c=w.cell(r,i,x); c.alignment=W; c.border=BR; c.font=Font(name='Calibri',size=10.5,bold=bool(head or bold),color='FFFFFF' if head else '000000')
        if head: c.fill=HD
def sec(w,r,t,n):
    w.merge_cells(start_row=r,start_column=1,end_row=r,end_column=n); c=w.cell(r,1,t); c.font=Font(name='Calibri',size=12,bold=True,color='17496B'); c.fill=SEC; c.alignment=Alignment(vertical='center',wrap_text=True); w.row_dimensions[r].height=22
def link(c,u,t): c.value=t; c.hyperlink=u; c.font=Font(name='Calibri',size=10.5,color='0563C1',underline='single')
N=9
ws['A1']='Alüminyum sipariş listesi'; ws['A1'].font=Font(name='Calibri',size=16,bold=True,color='17496B')
ws.merge_cells('A2:I2'); ws['A2']='GES robotu Rev5. Fiyatlar 01.01.2027’de mağaza sayfalarından okundu, sipariş anında değişmiş olabilir. Ağırlıklar hesap, tartılmadı.'; ws['A2'].alignment=W; ws.row_dimensions[2].height=18
sec(ws,4,'1. ŞİMDİ SİPARİŞ ET',N)
H=['Malzeme','Ölçü','Kesim boyları','Miktar (m)','Birim fiyat, KDV dahil (TL/m)','Tutar, KDV dahil (TL)','Ağırlık (kg)','Nereden','Not']
row(ws,5,H,1)
row(ws,6,['Sigma profil (M03, M04, M05)','20×20, kanal 6','480 mm × 2\n358 mm × 3\n398 mm × 1','=(2*480+3*358+398)/1000',269.40,'=D6*E6','=D6*0.386','','Satıcı mm ölçüsünde kesiyor. Sipariş notuna yaz: “358’lik üç parça birbirine eşit olsun, ±0,2 mm.” Toleransı sayfada yazmıyor.'])
link(ws['H6'],'https://www.cnc-marketi.com/urun/20x20-sigma-profil-6-kanal','CNC Marketi')
row(ws,7,['Kargo (profil)','','','','',150,'','CNC Marketi','3.600 TL altı siparişte sayfada yazan kargo ücreti'])
row(ws,8,['Dolu çubuk Ø10 (M09 ara boru)','6082, 50 cm','35 mm × 6, iç delik 5,5',0.5,'teyit et','','=D8*PI()/4*1*2.7/10','','Önce tornacıya sor, parça kutusundan çıkabilir. Listede 120 TL + KDV yazıyor, hangi boyun fiyatı olduğu belli değil.'])
link(ws['H8'],'https://www.sanayideposu.com/urun/10-mm-aluminyum-cubuk','Sanayi Deposu')
row(ws,9,['Dolu çubuk Ø12 (T09, F10 burç)','6082, 50 cm','17 mm × 2, 25 mm × 1, iç delik 8,5',0.5,'teyit et','','=D9*PI()/4*1.44*2.7/10','','Aynısı. Listede 136 TL + KDV yazıyor; 25 cm, 50 cm ve 1 m seçenekleri var.'])
link(ws['H9'],'https://www.sanayideposu.com/urun/12-mm-aluminyum-cubuk','Sanayi Deposu')
row(ws,10,['Fiyatı belli olanların toplamı','','','','','=SUM(F6:F7)','=SUM(G6:G9)','','Çubuk, torna ve diş işçiliği hariç'],bold=1)
ws.merge_cells('A11:I11'); ws['A11']='Diş konusu: bu profilin orta deliği Ø5, yani M6’ya göre. Bizim M05’in iki ucunda M5 cıvata var, doğrudan M5 diş tutmaz. Tornacıya “iki uca M5 Helicoil (yay dişli burç) tak” de. M6’ya geçme: M6 havşa başı 3 mm saca tam gömülmez.'; ws['A11'].alignment=W; ws['A11'].fill=INP; ws.row_dimensions[11].height=34
sec(ws,13,'2. ÖLÇÜMDEN SONRA, TEK LAZER SİPARİŞİ (sacı lazerci versin)',N)
row(ws,14,['Sac (Al 5754-H111)','Kalınlık (mm)','Parçalar','En az sac, en (mm)','En az sac, boy (mm)','Fireyle ağırlık (kg)','Parçaların net ağırlığı (kg)','Nereden','Kesmeden önce ölçülecek'],1)
D=[('3 mm sac',3,'M01 × 2, M02 × 2, M08 × 2',630,420,.900,'Motorlar, KFL08 yatak, F688ZZ rulman. S05 de eklenirse sac 630 × 480 olur.'),
('1,5 mm sac',1.5,'M06, M12',420,420,.586,'Elektrik panosu'),('2 mm sac',2,'M07',340,230,.331,'Akü kutusu'),('5 mm sac',5,'F03 × 2',140,80,.062,'F688ZZ rulman')]
for i,(a,t,p,x,y,n,o) in enumerate(D):
    r=15+i; row(ws,r,[a,t,p,x,y,f'=B{r}*D{r}*E{r}*2.7/1000000',n,'',o])
link(ws['H15'],'https://www.sactory.com/lazer-kesim','Sactory'); link(ws['H16'],'https://www.lazerfiyat.com/','Lazerfiyat')
ws['H17']='veya mahalledeki lazerci'; ws['H18']='(üçünden teklif al)'
row(ws,19,['Sac toplamı','','','','','=SUM(F15:F18)','=SUM(G15:G18)','','Tutar yazmadım: dosyayı yükleyip teklif almadan belli olmaz.'],bold=1)
ws.merge_cells('A20:I20'); ws['A20']='Teklif için Lazerciye_gonder.zip yeterli. Teklifi şimdi alabilirsin, ama kesim onayını ölçüler tutunca ver. Sactory 5754 ve büküm yapıyor, en az adet şartı yok. Lazerfiyat’ta en az sipariş 1.000 TL + KDV; sitedeki örnek kargo 265 TL. Havşayı iki sayfada da görmedim, onu tornacı açar.'; ws['A20'].alignment=W; ws['A20'].fill=INP; ws.row_dimensions[20].height=48
for r,h in {5:32,6:62,7:32,8:62,9:48,10:20,14:32,15:48,16:20,17:32,18:20,19:32}.items(): ws.row_dimensions[r].height=h
for c,w in zip('ABCDEFGHI',(31,17,29,13,17,15,14,20,50)): ws.column_dimensions[c].width=w
for r in range(6,11): ws[f'D{r}'].number_format='0.000'; ws[f'E{r}'].number_format='#,##0.00'; ws[f'F{r}'].number_format='#,##0'; ws[f'G{r}'].number_format='0.00'
for r in range(15,20): ws[f'F{r}'].number_format='0.00'; ws[f'G{r}'].number_format='0.00'
# ---- karşılaştırma
k=wb.create_sheet('Sacı kendin alırsan')
k['A1']='Sacı kendin alırsan ne tutar?'; k['A1'].font=Font(name='Calibri',size=16,bold=True,color='17496B')
k.merge_cells('A2:G2'); k['A2']='Önermiyorum: kesim ve büküm parası bunun üstüne gelir, sacın çoğu artar.'
sec(k,4,'Küçük parça sac (Metal Depom). Alaşım yazmıyor, 5754 olduğunu sormadan alma.',7)
row(k,5,['Sac','Alınacak boy (mm)','Fiyat, KDV hariç (TL)','Fiyat, KDV dahil (TL)','Ağırlık (kg)','Bizim net ihtiyaç (kg)','Link'],1)
u='https://www.metaldepom.com/'
for i,(a,t,x,y,p,n,l) in enumerate([('3 mm',3,500,1000,3604.86,.900,'3-mm-aluminyum-levha-sac-plaka-500x1000-mm-2523'),('1,5 mm',1.5,500,1000,1798,.586,'1.5-mm-aluminyum-levha-sac-plaka-500x1000-mm-2513'),('2 mm',2,250,1000,1195.71,.331,'2-mm-aluminyum-levha-sac-plaka-250x1000-mm-2515')]):
    r=6+i; row(k,r,[a,f'{x} × {y}',p,f'=C{r}*1.2',t*x*y*2.7e-6,n,'']); link(k[f'G{r}'],u+l,'Metal Depom')
row(k,9,['5 mm','140 × 80 yeter','bulamadım','',.1512,.062,'Lazercinin artığından çıkar'])
row(k,10,['Toplam (5 mm’nin fiyatı hariç)','','=SUM(C6:C8)','=SUM(D6:D8)','=SUM(E6:E9)','=SUM(F6:F9)',''],bold=1)
sec(k,12,'Tam tabaka 1000 × 2000 mm, 5754 (Alüminyum Reyonu). KDV dahil mi, sayfada yazmıyor.',7)
row(k,13,['Sac','Kilo fiyatı (TL)','Tabaka ağırlığı (kg)','Tabaka fiyatı (TL)','','','Link'],1)
for i,(a,w,l) in enumerate([('1,5 mm',8.03,'1-5-mm-aluminyum-levha-duz-5754-alasim-1000x2000-mm'),('2 mm',10.71,'2-mm-aluminyum-levha-duz-5754-alasim-1000x2000-mm')]):
    r=14+i; row(k,r,[a,228.81,w,f'=B{r}*C{r}','','','']); link(k[f'G{r}'],'https://aluminyumreyonu.com/'+l,'Alüminyum Reyonu')
row(k,16,['3 mm',177.49,'','','','','Yalnız 1050 alaşımı var, yumuşak, bize uymuyor'])
link(k['G16'],'https://aluminyumreyonu.com/3-mm-aluminyum-levha-duz-1050-alasim','Yalnız 1050 var, bize uymuyor')
sec(k,18,'Baktığım diğer profil ve çubuk satıcıları',7)
row(k,19,['Ürün','Satıcı','Fiyat','Neden ikinci sırada','','','Link'],1)
for i,(a,b,c,d,l) in enumerate([('20×20 sigma','Otomasyoncu (Ankara)','273,41 TL/m, KDV dahil','Kesim ücretsiz yazıyor, yedek satıcı olarak iyi. Orta deliği ve stok yazmıyor.','https://www.otomasyoncu.net/urun/20x20-sigma-profil-kanal-6'),
('20×20 sigma','Depodan Malzeme','51,69 TL + KDV, birimi yazmıyor','Metre fiyatı mı belli değil, sor. Kesim ±0,2 mm, istenirse diş de açıyor. Orta delik M6.','https://www.depodanmalzeme.com/20x20-sigma-profil-6-kanal'),
('Ø10 çubuk, 1 m','Metal Depom','529,33 TL + KDV','Pahalı, stok kritik yazıyor','https://www.metaldepom.com/aluminyum-cubuk-10-mm-1-metre-2546'),
('Ø10 / Ø12 çubuk','Metal Deposu','294 / 421,20 TL','En az 5 ve 3 boy satıyor','https://metaldeposu.com/urun/aluminyum-cubuk-cap-10-mm/')]):
    r=20+i; row(k,r,[a,b,c,d,'','','']); k.merge_cells(start_row=r,start_column=4,end_row=r,end_column=6); link(k[f'G{r}'],l,'Sayfayı aç'); k.row_dimensions[r].height=34
k.merge_cells('D19:F19')
for c,w in zip('ABCDEFG',(29,23,24,22,16,20,32)): k.column_dimensions[c].width=w
for r in (5,13): k.row_dimensions[r].height=32
for r in (6,7,8,10,14,15):
    for c in 'CD': k[f'{c}{r}'].number_format='#,##0.00'
for r in range(6,11):
    for c in 'EF': k[f'{c}{r}'].number_format='0.00'
for w in (ws,k):
    w.sheet_view.showGridLines=False; w.page_setup.orientation='landscape'; w.page_setup.paperSize=9; w.page_setup.fitToWidth=1; w.page_setup.fitToHeight=0; w.sheet_properties.pageSetUpPr.fitToPage=True
wb.save(sys.argv[1])
