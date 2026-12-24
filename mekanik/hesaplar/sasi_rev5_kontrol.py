"""Rev5 şasi kontrolleri: kütle SolidWorks'ten, eğim/devrilme/kiriş hesabı elle doğrulanabilir formüllerle."""
import math
g=9.81; m=12.137                      # kg, ROBOT_YERLESIM_REV5
zc,yc=-59.1,75.3                      # ağırlık merkezi: ön(+)/arka(-) ekseni ve yükseklik, mm
z_on,z_arka=146.0,-254.0              # ön / arka kasnak ekseni = temas boyunun uçları, mm
pal=219.5; b=25.0                     # palet merkez hattı ve genişliği, mm
def boyuna(a, yon):                   # yon=+1: burun yokuş yukarı
    kay=yc*math.tan(math.radians(a))  # AM izdüşümünün yokuş aşağı kayması
    z=zc-yon*kay
    return z, z_on-z, z-z_arka        # öne pay, arkaya pay
for a in (0,15,20):
    for yon,ad in ((1,'burun yukarı'),(-1,'burun aşağı')):
        z,p1,p2=boyuna(a,yon); print(f'{a:2d}° {ad}: AM izi {z:6.1f}, ön kasnağa pay {p1:5.1f}, arka kasnağa pay {p2:5.1f} mm')
print('Boyuna devrilme açısı arkaya %.0f°, öne %.0f°; yanal %.0f°'%(
  math.degrees(math.atan((zc-z_arka)/yc)),math.degrees(math.atan((z_on-zc)/yc)),math.degrees(math.atan((pal-6.4)/yc))))
N=m*g*math.cos(math.radians(15)); print('15° normal kuvvet %.1f N, temas basıncı %.1f kPa'%(N,N/(2*400*b)*1000))
# yan kiriş: tüm ağırlığın yarısı orta noktada, mesnet 400 mm, 3g darbe; 20x20 profil I (kesitten)
def Ikare(a): return a**4/12
I=Ikare(20)
for (cx,cy) in ((7.25,0),(-7.25,0)): I-=5.5*6.2**3/12
for cy in (7.25,-7.25): I-=6.2*5.5**3/12+6.2*5.5*cy**2
I-=math.pi*4.2**4/64
F=3*m*g/2; M=F*400/4; s=M*10/I; d=F*400**3/(48*70000*I)
print(f'Yan kiriş I={I:.0f} mm4, 3g: M={M/1000:.1f} N·m, gerilme {s:.1f} MPa, sehim {d:.2f} mm, 6063-T5 akma ~145 MPa -> k={145/s:.1f}')
# burun plakası: fırça bastırma tepkisi + ön bar + sensör, 3 mm x 40 mm konsol, 106 mm
Fb=(0.55+0.19)*g*3/2+30; M=Fb*106; s=M/(3*40**2/6); print(f'Burun plakası: {Fb:.0f} N -> {s:.0f} MPa')
r=32; n=23.87; v=2*math.pi*r/1000*n/60; print(f'v={v:.3f} m/s; 450 mm fırça brüt {v*0.45*3600:.1f} m²/sa, x0,7={v*0.45*3600*0.7:.1f}; 0,5 L/dk -> {30/(v*0.45*3600):.3f} L/m²; 168/40={168/40:.1f} sa')
