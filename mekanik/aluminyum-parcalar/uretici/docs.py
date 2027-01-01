from draw import Sheet,U,tr
import math
from reportlab.platypus import *
from reportlab.lib.styles import ParagraphStyle as PS
from reportlab.lib import colors as C
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
pdfmetrics.registerFontFamily('S',normal='S',bold='B',italic='S',boldItalic='B')
O='/home/user/al/out/'
B=PS('b',fontName='S',fontSize=9.4,leading=13,spaceAfter=4); H1=PS('h1',fontName='B',fontSize=17,leading=22,spaceAfter=6); H2=PS('h2',fontName='B',fontSize=12.5,leading=17,spaceBefore=8,spaceAfter=4,textColor=C.HexColor('#17496b'),keepWithNext=1)
T_=PS('t',fontName='S',fontSize=8.4,leading=11.2); TH=PS('th',fontName='B',fontSize=8.4,leading=11,textColor=C.white); M=PS('m',fontName='S',fontSize=9.2,leading=13.4,backColor=C.HexColor('#eef4ee'),borderPadding=7,spaceBefore=8,spaceAfter=12,leftIndent=6,rightIndent=6); L=PS('l',parent=B,leftIndent=13,bulletIndent=2,spaceAfter=3)
P=lambda t,s=B:Paragraph(t,s)
def tab(rows,w,head='#17496b'):
    t=Table([[P(x,TH) for x in rows[0]]]+[[P(x,T_) for x in r] for r in rows[1:]],colWidths=[x*U for x in w],repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),C.HexColor(head)),('GRID',(0,0),(-1,-1),.4,C.HexColor('#b8c0c6')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),4)])); return t
def li(*x): return [Paragraph(t,L,bulletText='•') for t in x]
def foot(c,d): c.setFont('S',7.5); c.setFillGray(.4); c.drawString(18*U,9*U,'GES robotu Rev5, alüminyum parçalar, 01.01.2027'); c.drawRightString(192*U,9*U,str(d.page))
def doc(f,t,S): SimpleDocTemplate(O+f,pagesize=A4,leftMargin=18*U,rightMargin=18*U,topMargin=11*U,bottomMargin=13*U,title=t,author='GES robotu').build(S,onFirstPage=foot,onLaterPages=foot)
# ================= MALZEME =================
doc('2_Alinacak_malzeme_listesi.pdf','Alınacak malzeme listesi',[P('Alınacak malzeme listesi',H1),
P('Yalnız alüminyum parçalar için. Cıvata, motor ve elektrik ana listede (Excel). Fiyat ve mağaza linkleri 5_Aluminyum_siparis_listesi.xlsx dosyasında.'),
P('A. Hemen al (1. tur)',H2),
tab([['Malzeme','Ne kadar','Ne için','Alırken bak'],
['20×20 sigma profil, kanal 6','Net 2432 mm. Kesilmiş altı parça yeter, boy satıyorlarsa 3 m','M03 (2 × 480), M04 (3 × 358), M05 (1 × 398)','<b>Ortadaki göbek deliğini sor.</b> Ø4,2 ise doğrudan M5 diş açılır. Baktığım mağazalarda Ø5 (M6’ya göre), o zaman iki uca M5 Helicoil takılır'],
['Alüminyum boru Ø10 × 2 (iç Ø6) veya dolu Ø10 çubuk','0,5 m. Net 210 mm','M09 ara boru, 6 × 35','Dolu çubuk alırsan tornacı Ø5,5 deler'],
['Alüminyum boru Ø12 × 1,5 (iç Ø9) veya dolu Ø12 çubuk','0,5 m. Net 59 mm','T09 (2 × 17), F10 (1 × 25)','Tornacının parça kutusundan da çıkar, önce sor']],[45,37,44,48]),
P('B. Sacı kendin alma, lazerciye bırak (2. tur)',H2),
P('Lazerci sacı kendi stoğundan keser, sen yalnız parçanın parasını verirsin. Kendin alırsan tam tabaka almak zorunda kalabilirsin. Yine de malzeme senden istenirse:'),
tab([['Sac (Al 5754-H111)','En az parça','Çıkacak parçalar','Net ağırlık'],
['3 mm','630 × 420 mm (S05 de girerse 630 × 480)','M01 × 2, M02 × 2, M08 × 2','0,90 kg'],['1,5 mm','420 × 420 mm','M06, M12','0,59 kg'],['5 mm','140 × 80 mm','F03 × 2','0,06 kg'],['2 mm','340 × 230 mm','M07','0,33 kg']],[42,36,60,36]),
P('Hepsi 5754-H111 olsun. H111 bükümde çatlama riski düşük olan hâlidir. Bulunmazsa ne diyeceğin rehberde yazıyor.'),
P('C. Saclar kesilmeden önce eline alman gerekenler',H2),
P('Delikler bu parçalara göre. Çizim katalog ölçüsüyle yapıldı, satıcıdan satıcıya değişebilir. Ölçüp öyle kestireceğiz.'),
tab([['Parça','Adet','Neyi ölçeceksin','Çizimdeki değer','Etkilediği parça'],
['5840-31ZY palet motoru','2','4 montaj deliğinin aralığı, milin yeri, mil çapı','46 × 28 mm, M4, mil Ø8','M08'],
['5840-31ZY fırça motoru','1','Aynısı','46 × 28 mm, M4, mil Ø8','M01'],
['KFL08 flanşlı yatak','2','İki delik arası','36 mm, Ø5 cıvata','M01'],
['F688ZZ rulman','6','Dış çap','Ø16','M02, F03'],
['Elektrik panosu','1','Dış taban ölçüsü','250 × 200 mm','M06'],
['Nozul gövdesi ve 1/2 inç M8 somunlu kelepçe','1 + 1','Gövdenin tuttuğu boru çapı, ağzın boru eksenine uzaklığı, kelepçenin M8 somunu','Boru Ø20, ağız 65 mm aşağıda','S05 (bekliyor)'],
['Akü kutusu','1','Dış taban ölçüsü','190 × 150 mm, kulak ve çıkıntı dahil','M07']],[38,15,47,42,32]),
P('D. Alüminyum değil ama aynı tornacıya yaptırılır',H2),
tab([['Malzeme','Ne kadar','Kesim'],['Ø8 krom kaplı mil (h6)','1 m. Net 641 mm','T04 tahrik mili 2 × 64 mm, F05 fırça mili 1 × 482 mm. F02 (31 mm) fırça kasnağı seçilince kesilir']],[50,40,84]),
P('T04’ü palet motoru ve kaplin eline gelmeden kestirme. Mil sertse demir testeresi kesmez, taşlama diski ister.'),
P('E. Bunları şimdi alma',H2)]+li('<b>S05 nozul borusu plakası (2 adet):</b> nozul gövdesi ve kelepçe ölçülünce lazer siparişine eklenir. Nozul borusu (S03) artık PVC, ustaya gitmiyor.','<b>S02 vana braketi:</b> vana eline gelince ölçüsü belli olur.','<b>S09 hortum kelepçesi:</b> yaptırma. Hortum çapı belli olunca lastikli P kelepçe almak daha kolay, önerim bu.','<b>M10 köşebent (8 adet):</b> yaptırılmıyor, 20×20 profil için hazır alınıyor.'))
# ================= REHBER =================
doc('3_Kestirme_ve_ustaya_anlatma_rehberi.pdf','Kestirme rehberi',[P('Kestirme ve ustaya anlatma rehberi',H1),
P('Üç dükkâna gideceksin: <b>sigma profilci</b>, <b>tornacı</b> ve <b>lazer kesim + abkant büküm</b> yapan yer. Dosyalar buna göre ayrıldı.'),
P('Sıra',H2),
tab([['Adım','Ne yapacaksın','Dosya'],
['1. Şimdi','Profili kestir, M05’in iki ucuna diş açtır. Ara boruları tornacıya ver.','1_profil_ve_boru'],
['2. Aynı anda','Motorları, KFL08 yatağı, F688ZZ rulmanı, panoyu, akü kutusunu, bir nozul gövdesini ve kelepçesini sipariş et.','Malzeme listesi, C bölümü'],
['3. Parçalar gelince','Şablonu <b>%100 ölçekle</b> yazdır, 100 mm çizgisini cetvelle kontrol et, motoru ve yatağı üstüne koy. Kumpasla da ölç. Tutmayan ölçüyü bana yaz, çizimi ve DXF’i yenileyeyim.','4_Olcu_sablonu'],
['4. Hepsi tutunca','Bütün sacı <b>tek siparişte</b> lazerciye ver. Tek tek gönderirsen her seferinde ayrı açılış parası istenebilir. O güne kadar karar çıkarsa bekleyen parçaları da aynı siparişe ekleriz.','2_lazer_ve_bukum'],
['5. Saclar gelince','Rulman yuvalarını tornacıya raybalat, havşaları açtır.','Aynı PDF, M01, M02, F03']],[28,104,42]),
P('1. Sigma profilci',H2),
P('Bu mesajı at, yanına <b>Profil_ve_boru_cizimleri.pdf</b> ekle:'),
P('Merhaba, 20×20 sigma profil (kanal 6) lazım. Kesim boyları: 480 mm 2 adet, 358 mm 3 adet, 398 mm 1 adet. Tolerans ±0,2 mm, uçlar 90° dik. 398’lik parçanın iki ucuna göbek deliğinden M5 diş açılacak, 20 mm derin. Profilin göbek deliği kaç mm? 4,2 ise M5 diş, 5 ise M5 Helicoil istiyorum. Fiyat ve süre yazar mısınız?',M),
P('Diş açmıyorlarsa sorun değil, tornacı açar. 358’lik üç parça birbirine eşit çıkmazsa çerçeve gönyesiz olur, onu özellikle söyle.'),
P('2. Tornacı',H2),
P('Merhaba, küçük alüminyum burçlar var, resmi ekte. Ø10 dış, 5,5 iç, 35 mm boy 6 adet. Ø12 dış, 8,5 iç, 17 mm 2 adet ve 25 mm 1 adet. Boylar ±0,1, alınlar dik. Hazır borudan kesebilirsiniz. Sonra 6 adet lazer kesim sac getireceğim: 4’ünde Ø15,5 delikler Ø16 H7 raybalanacak (toplam 6 delik), 2’sinde M5 havşa açılacak (toplam 6 havşa). Bunları da yapar mısınız?',M),
P('Raybalanacak delik toplam 6 tane: M02’lerde birer, F03’lerde ikişer. <b>Rulmanı yanında götür</b>, orada denesin. Havşa toplam 6 tane: iki M01’de üçer. 16 rayba yoksa lazerciden deliği doğrudan Ø16 iste (DXF’i değiştiririm), gevşek kalırsa rulman yapıştırıcısıyla tutturulur.'),
P('3. Lazer kesim ve abkant',H2),
P('Bu mesajı at, <b>Lazerciye_gonder.zip</b> dosyasını ekle:'),
P('Merhaba, alüminyum lazer kesim ve büküm yaptıracağım. Malzeme Al 5754-H111, sizden. 3 mm: M01 2 adet, M02 2 adet, M08 2 adet (bükümlü, 1 sağ 1 sol). 1,5 mm: M06 1 adet, M12 1 adet (bükümlü). 2 mm: M07 1 adet (4 bükümlü). 5 mm: F03 2 adet. DXF’ler 1:1 ve mm. KESIM katmanı kesilecek, BUKUM_KESME katmanı yalnız büküm çizgisi, kesilmeyecek. İç büküm radyüsü sac kalınlığı kadar. Bitmiş ölçüler PDF’te. Çapak alma dahil fiyat ve süre yazar mısınız?',M),
P('Yüz yüze anlatırken üstünde duracağın dört şey:')]+li(
'<b>M08 sağ ve sol.</b> Kesimi aynı, büküm yönü ters. Aynı yöne bükülürse biri çöpe gider. En kolay anlatım: “İkisi birbirinin aynadaki hâli.”',
'<b>M08’de bükümün dibindeki iki delik.</b> Lazerde Ø3 açılıyor, bükümden sonra Ø4,5’e matkapla büyütülüyor. Önceden tam açılırsa bükerken yamulur.',
'<b>M12’nin büküm yönü.</b> Hortum deliği ortada değil, ters bükülürse delik yanlış tarafa gelir. Resimde “yukarı / aşağı” yazıyor.',
'<b>Büküm payı.</b> Açınımı ben hesapladım. Usta “bizim payımız farklı” derse haklıdır, bitmiş ölçü tutsun yeter.')+[
P('Ustanın sorabilecekleri',H2),
tab([['Soru','Cevabın'],
['“5754 yok, 1050 versem?”','M06 ve M12 için olur. M01, M02, M07, M08, F03 için olmaz, yumuşak kalır.'],
['“6061 veya 6082 var?”','Düz parçalar (M01, M02, F03, M06) için olur. Bükülenler (M07, M08, M12) için olmaz, T6 bükerken çatlayabilir.'],
['“5754 ama H22?”','Olur. Daha sert olduğu için iç büküm radyüsünü kalınlığın 1,5 katı yapsın. O zaman açınımı da kendisi düzeltsin.'],
['“Tolerans ne?”','Yazılmayan her yer ISO 2768-m. Rulman yuvası Ø16 H7, burç boyları ±0,1, profil boyları ±0,2.'],
['“STEP var mı, SolidWorks’te açılıyor mu?”','Var, zip’te. STEP dosyası SolidWorks’te doğrudan açılır.'],
['“Yüzey işlemi, eloksal?”','Gerek yok, çapak alınsın yeter. Eloksal istersen raybadan önce yaptırma, delik ölçüsü değişir.']],[58,116]),
P('Teslim alırken kumpasla bak',H2),
tab([['Parça','Bakılacak ölçü'],
['M03, M04, M05','480 / 358 / 398. Üç M04’ü yan yana koy, uçları aynı hizada olsun. M05’in ucuna M5 cıvatayı elle tak'],
['M09','35,0. Altısını masaya dik koy, üstlerine cetvel yatır, sallanmasın'],
['M01','596 × 132. İki plakayı üst üste koy, bütün delikler karşılıklı gelsin. Havşalar <b>dış</b> yüzlerde olacak'],
['M02','448 × 44. M01’in üstüne koy: 3 ara boru deliği ve gergi yarığı çakışsın'],
['M06','396 × 274'],
['F03','Delik arası 92,66. İki kolu üst üste koy, delikler aynı olsun. Rulman elle bastırınca sıkı girsin'],
['M08','46 yükseklik, 39 kulak, 58 genişlik. İkisini yan yana koy, ayna gibi dursunlar. Motoru üstüne tak'],
['M12','88,5 yükseklik, 320 genişlik, ayak 20, dudak 16,5'],
['M07','196 genişlik, 203 toplam boy, 60 derinlik. Akü kutusu içine rahat otursun']],[32,142]),
P('Kestirmeden önce karar bekleyenler',H2),
P('Bunlar <b>BEKLEYEN_kestirme</b> klasöründe, kırmızı başlıkla. Ustaya verme.')]+li(
'<b>K01 ve K05 sensör braketleri:</b> kenar sensörü düzeni (karar #25) kesinleşmedi.',
'<b>S05 nozul borusu plakası:</b> artık düz sac, 3 mm. Bir nozul gövdesi ve kelepçe alıp ölçünce lazer siparişine ekleriz.')+[
P('M12 sıçrama perdesi benim önerim. İstemezsen lazerciye verirken listeden çıkar. T09 ve F10 burçları da öneri, Rev5 çiziminde yoktu.'),
P('Fırça yayının bağlanacağı yer de belli değil. Yay seçilince M01 ve F03’e birer delik gerekebilir, sonradan matkapla açılır.'),
P('Eski SolidWorks dosyalarını (repodaki R5-01 … R5-11) ustaya verme, ölçüleri bu çizimlerle aynı değil.'),
P('H111 ve H22 için büküm radyüsü kaynağı: color-metal.ro/en/determining-minimum-bending-radius. Dayanım hesabı yapılmadı, ölçüler bilgisayardaki montajdan geliyor.',PS('k',parent=B,fontSize=7.8,leading=11,textColor=C.HexColor('#555555')))])
# ================= SABLON =================
from reportlab.pdfgen import canvas
s=Sheet(O+'4_Olcu_sablonu_1e1_A4.pdf'); s.c.setPageSize(A4)
s.text(15,280,'Ölçü şablonu, 1:1',5,'B'); s.para(15,272,'Yazdırırken “Gerçek boyut” veya “%100” seç, “sayfaya sığdır” kapalı olsun. Aşağıdaki çizgi cetvelle tam 100 mm çıkmalı. Çıkmıyorsa bu sayfayı kullanma.',3,180)
s.lw(.3); s.line(15,254,115,254); [s.line(15+10*i,252,15+10*i,256) for i in range(11)]; s.text(118,253,'100 mm',3.2,'B')
def cr(x,y,d): s.lw(.25); s.circ(x,y,d/2); s.lw(.12); s.line(x-d/2-2,y,x+d/2+2,y); s.line(x,y-d/2-2,x,y+d/2+2)
x,y=70,205; s.text(15,236,'1. Motor 5840-31ZY (3 motor için de aynı)',3.6,'B'); s.lw(.3); s.c.rect((x-42)*U,(y-20)*U,58*U,40*U)
[cr(x+a,y+b,4.5) for a in(-36,10) for b in(-14,14)]; cr(x,y,8)
s.hdim(x-36,x+10,y-14,y-27,'46'); s.vdim(y-14,y+14,x+10,x+26,'28'); s.para(112,222,'Motorun redüktör yüzünü kâğıda koy. 4 vida deliği ve mil aynı anda çakışmalı. Mil ortada değil: yakın iki deliğe 10 mm, uzak ikisine 36 mm.',3,82)
s.text(112,192,'Ölçtüğüm: ....... × .......   mil Ø .......',3)
y=140; s.text(15,160,'2. KFL08 yatak',3.6,'B'); s.lw(.3); s.slot(x-10.5,y,x+10.5,y,27); cr(x-18,y,5.2);cr(x+18,y,5.2);cr(x,y,8); s.hdim(x-18,x+18,y,y-20,'36'); s.para(112,148,'Yatağı üstüne koy, iki cıvata deliği çakışmalı. Gövde şekli yaklaşıktır, önemli olan delik arası.',3,82); s.text(112,130,'Ölçtüğüm: .......',3)
y=85; s.text(15,103,'3. F688ZZ rulman',3.6,'B'); cr(x,y,16); s.text(x+11,y-1,'Ø16',3.2); s.para(112,92,'Dış çapını kumpasla ölç (flanşı değil, gövdeyi). Ø16 çıkmalı. Kâğıt bunun için yeterince hassas değil.',3,82); s.text(112,75,'Ölçtüğüm: .......',3)
s.text(15,55,'4. Kutular',3.6,'B'); s.text(15,47,'Elektrik panosu dış taban (çizimde 250 × 200):  ....... × .......',3); s.text(15,39,'Akü kutusu dış taban (çizimde 190 × 150 × 120):  ....... × ....... × .......',3); s.text(15,31,'Nozul gövdesi:  boru Ø .......   ağız, boru ekseninden ....... mm aşağıda (çizimde Ø20 ve 65)',3); s.text(15,21,'Farklı çıkan ölçüyü yaz, çizim ve DXF ona göre yenilensin.',3,'B')
s.c.showPage(); s.c.save()
