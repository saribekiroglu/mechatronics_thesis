import json,geo
LID=["p02","c36","p19","p20","p21","p22","p23"]; PL=["p24","p25","p26","e01","e02","e07","e08","e09","e10","r06","r07","r08","r09","r11"]
def R(n,parts,note,**k): return dict(name=n,parts=parts.split(),note=note,value="{parts.mass as mass}",zoom=True,**k)
rows=[
R("1 Şasi","m01 m02 m03 m04 m05 m06 m07 m08 m09 m10 m11 m12 c01 c45 c02 c03 c04 c05 c46 c06 c07 c08 c09 c10 c11 c12 c13 c14","2 yan kiriş ve 3 travers köşebentlerle çerçeve olur. İç plakalar kirişe vidalanır, dış plakalar ara borularla tutulur.",look="home"),
R("2 Palet tahriki","t01 t02 t03 t04 t06 c15 c16 c17 c23 c47","Motor mili kaplinle tahrik miline, mil de arka kasnağa bağlanır. Sağ ve sol aynıdır.",look=[1,1,0.6],hide=["m02","t10","t11","a02","a03"]),
R("3 Palet ve avara","t05 t07 t08 t09 t10 t11 c19 c20 c21","Kayış arkadaki tahrik ve öndeki avara kasnağını sarar. Avara aksı yarıkta kayar, kayış böyle gerilir.",look="right",hide=["m02"]),
R("4 Fırça","f01 f02 f03 f04 f05 f06 f07 f08 f09 f10 f11 t02 c18 c22","Motor iç plakada durur, hareketi kayışla fırça miline verir. Kollar fırçayı yukarı aşağı oynatır. Yay daha seçilmedi.",look=[1,-1,0.5]),
R("5 Su","s01 s02 s03 s04 s05 s06 s07 s08 s09 s10 s11 c35 c28 c48","Hortum arkadan girer, vanadan geçer, fırçanın önündeki 4 nozula gider. Aradaki hortumlar çizilmedi.",look=[0.4,-1,0.8]),
R("6 Akü","a01 a02 a03 a04 a05 a06 a07 a08 c25","İki 12 V akü seri bağlanıp 24 V eder. 30 A ana sigorta kutunun içindedir. Kutu 90° çevrildi, tepsi genişletildi.",look=[0.6,1,1],hide=["a03"]),
R("7 Güç hattı","p08 p09 p10 p11 p12 p13 p14 p15 p16 p17 r03 r10 r13","Akü, Q1 kesici, K1 rölesi, şönt, sigortalar sırasıyla gider. K2 acil stop ve mühürleme rölesidir.",look=[0.3,-0.4,1],hide=LID+PL),
R("8 Motor sürücüler","e03 e04 e05 e06 r12 r01 r02 r04 r05 c39 c40 c41 c42","U5 fırça, U3 sol palet, U4 sağ palet. Önlerinde 5 V dönüştürücü ve vana kartı var. Plaketin altında kalırlar.",look=[0.3,-1,0.9],hide=LID+PL),
R("9 Beyin kartı","p24 p25 p26 p18 e01 e02 e07 e08 e09 e10 r06 r07 r08 r09 r11 c37 c38","60 mm ayaklar üstündeki plakette ESP32, akım ölçer, eğim sensörü, optokuplör ve buzzer durur.",look="top",hide=LID),
R("10 Pano kutusu","p01 p02 p03 p04 p05 p06 p07 p19 p20 p21 p22 p23 c24 c36 c43 c44","250×200×110 kutu. Kapakta acil stop, start ve 3 LED, yanlarda kablo rakorları.",look=[0.8,-1,0.9]),
R("11 Ön kenar algılama","e12 k01 k02 k03 k04 c30 c31 c32 c33 c34","Cam varken kolun pimi switch'i basılı tutar. Panel bitince makara düşer, switch bırakılır ve robot durur. Sağda ve solda birer tane.",look=[1,-1,0.3]),
R("12 Arka kenar algılama","e11 k05 c26 c27 c29","Lazer sensör aşağı bakar, panel bitince robotu durdurur. Braket onu paletin ≈60 mm gerisinde tutar.",look=[0.3,1,0.3]),
]
used=set(q for r in rows for q in r['parts'])
print('turda olmayan:',[p.id for p in geo.PARTS if p.id not in used])
json.dump({"title":"Bölüm bölüm","about":"Satıra bas, o bölümün parçaları ve görevi çıksın","show":"model","format":"4.163","headline":"12 bölüm, 157 kalem","note":"Bir satıra bas, robotun o kısmını göstersin.","look":"home","rows":rows},open(geo.__file__.replace('gen/geo.py','4cb744db-6e65-47a6-9365-be8b1866b19c/project/bolumler.tab.txt'),'w'),ensure_ascii=False,indent=1)
