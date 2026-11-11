"""Rev-4: gövde 500 x 600 mm (karar #20), tek rulo fırça (boyu parametre), kuru tırman / ıslak in.
Yöntem Rev-3 ile aynı (hesaplar_rev3.py, BOM v2 Hesaplar); farklar aşağıda 'REV4' ile işaretli.
Çalıştır: python hesaplar_rev4.py

REV4 varsayımları (CAD ile doğrulanacak):
 - 500 mm = boy (hareket yönü), 600 mm = en. Fırça paletlerin arasında, en fazla ~500 mm.
 - Kasnak ekseni C = 425 mm (500 mm boya sığan standart HTD 1000-5M kayış); Rev-3'te 520 mm idi.
 - Şasi profili: 2x500 + 2x560 + 2 travers x560 = 3,24 m  -> Rev-3 ile aynı boy, kütle değişmedi.
 - Fırça bastırma kuvveti boyla orantılı: Rev-3'teki 20 N / 470 mm = 42,6 N/m korunur.
 - Fırça ve nozul çubuğu kütlesi boyla ölçeklenir (sabit + doğrusal pay, tahmini).
 - Palet normal kuvveti = N - Fn (fırça yayı robotu camdan kaldırır; Rev-3 bunu ihmal ediyordu).
 - Keyence sensörler (karar #13; 0,6-0,7 kg, 5-6 W) KEYENCE=True ile hesaba dahil.
 - Motor kütle/tork/akım değerleri microdcmotors.com ürün sayfaları, 10.11.2026.
"""
import math

g = 9.81
th = math.radians(20); s, c = math.sin(th), math.cos(th)
KGFCM = 0.0980665                      # 1 kgf·cm = 0,0980665 N·m

# ---- geometri (REV4) ----
BOY, EN = 0.500, 0.600                 # m
C_AKS = 0.425                          # kasnak ekseni, m (varsayım)
PALET_B = 0.025                        # HTD 5M 25 mm
r = 30*5/(2*math.pi)/1000              # kasnak hatve yarıçapı (30 diş, 5M)
r_b = 0.045                            # fırça yarıçapı
H_CG = 0.070

# ---- Rev-3'ten değişmeyen girdiler ----
SF = 2; C_RR = 0.03; ACC = 0.2; MU_B = 0.4
ETA_P = 0.85; ETA_M = 0.35; ETA_K = 0.95; I_KAYIS = 2      # fırça kayışı 40T/20T
V = 0.15                               # m/s
FH_YON, FH_YONSUZ = 9.3, 22.8          # hortum çekme: yönetimli / yönetimsiz 15 m
MU_KURU, MU_ISLAK = 0.8, 0.4
FN_PER_M = 20/0.47                     # N/m
E_BAT, DOD, V_NOM = 153.6, 0.8, 12.8   # Wh, -, V
BMS_SUREKLI, BMS_TEPE = 30, 45         # A (BOM satır 38)
KEYENCE = True
KEYENCE_M, KEYENCE_P = 0.65, 5.5       # kg, W (AGENTS.md açık riskler: 0,6-0,7 kg, 5-6 W)

# ---- motor adayları (12 V; satıcı tablosu, 10.11.2026) ----
# n0/nr: boşta / yükte devir [rpm]; Tr: sürekli (önerilen/nominal) tork; Tm: anlık; Ts: stall [kgf·cm]
# I0/Ir/Is: boşta / sürekli yükte / stall akımı üst sınırları [A]; m: kütle [kg]
MOTORS = {
    '31ZY-EN': dict(ad='NFP-5840-31ZY-EN 12 V "1280" 106:1', m=0.350, n0=75, nr=56,
                    Tr=5.0, Tm=15.0, Ts=25.0, I0=0.35, Ir=1.6, Is=7.0),
    '555-EN':  dict(ad='NFP-5840-555-EN 12 V 108:1', m=0.435, n0=72, nr=50,
                    Tr=15.0, Tm=None, Ts=40.0, I0=0.65, Ir=6.0, Is=14.0),
}
# Çelişki kontrolü için: Rev-3'ün kullandığı eski değer (BOM v2, 28.09.2026)
REV3_IDDIA = dict(ad='31ZY-EN Rev-3/BOM değeri (100:1)', nr=60, Tr=16.0, Ir=1.6)


def makul_mu(mt):
    """Satıcı değerinin fiziksel tutarlılığı: nominal noktada mil gücü / elektrik gücü."""
    p_out = mt['Tr']*KGFCM*mt['nr']*2*math.pi/60
    p_in = 12.0*mt['Ir']
    return p_out, p_in, p_out/p_in


def kutle(L, motor):
    k = L/0.47                          # Rev-3 fırça boyuna oran
    rows = [
        ('Şasi (20x20 profil 3,24 m, köşebent, bağlantılar)', 1.60),
        ('3 x motor (%s)' % motor, 3*MOTORS[motor]['m']),
        ('2 x palet modülü (Rev-3 değeri; kayış kısaldı, muhafazakâr)', 1.30),
        ('Batarya 12,8 V 12 Ah LiFePO4', 1.50),
        ('Fırça + yaylı taşıyıcı + kapak + kayış (0,30 sabit + 0,60 x L/470)', 0.30 + 0.60*k),
        ('Elektronik kutusu', 0.85),
        ('Sensörler, E-stop, IR, braket, kablo', 0.45),
        ('Robot üstü su sistemi (0,35 sabit + 0,30 x L/470)', 0.35 + 0.30*k),
    ]
    if KEYENCE:
        rows.append(('Keyence sensörler (karar #13)', KEYENCE_M))
    return rows, sum(x[1] for x in rows)


def akim(mt, T):
    """Satıcı akım üst sınırlarından doğrusal akım-tork tahmini [A]."""
    return mt['I0'] + (mt['Ir'] - mt['I0'])*T/mt['Tr']


def hesapla(L, motor):
    mt = MOTORS[motor]
    rows, m = kutle(L, motor)
    W = m*g; Fs = W*s; N = W*c
    Fn = FN_PER_M*L; Ff = Fn*MU_B
    Np = N - Fn                                        # REV4: palete kalan normal kuvvet
    Frr = C_RR*Np; Fa = m*ACC
    Ftop = Fs + Frr + Fa + Ff + FH_YON
    Ftop15 = Ftop - FH_YON + FH_YONSUZ
    tq = lambda F: F/2*r/ETA_P/KGFCM                   # motor başına, SF'siz [kgf·cm]
    T_op, T_op15 = tq(Ftop), tq(Ftop15)
    T_tas, T_tas15 = SF*T_op, SF*T_op15
    Tf = Fn*MU_B*r_b                                   # fırça sürtünme torku [N·m]
    Tb_op = Tf*I_KAYIS/ETA_K/KGFCM; Tb_tas = SF*Tb_op  # fırça motoru [kgf·cm]
    # çekiş
    cek_kuru = MU_KURU*Np/Ftop; cek_islak = MU_ISLAK*Np/Ftop
    mu_ger = Ftop/Np
    mu_inis = (Fs - Ff)/Np; inis_islak = MU_ISLAK/mu_inis          # ıslak iniş, fırça yerde
    inis_islak_kalkik = MU_ISLAK/(Fs/N)                            # fırça kalkık (en kötü)
    # güç - Rev-3 yöntemi (eta_m = 0,35)
    P_surus = Ftop*V/(ETA_P*ETA_M)
    P_firca = Tf*(120*2*math.pi/60)/(ETA_K*ETA_M)
    P_elek = (3 + 1 + 0.5 + 1)/0.9 + (KEYENCE_P if KEYENCE else 0)
    P_ort = P_surus + P_firca + P_elek
    t_rev3 = E_BAT*DOD/P_ort
    # güç - satıcı akım tablosundan (üst sınır akımlar -> süre alt sınırı)
    I_tir = 2*akim(mt, T_op) + akim(mt, Tb_op)         # sürekli tırmanış + fırça
    I_in = 2*mt['I0'] + akim(mt, Tb_op)                # iniş: sürüş motorları boşta akımı
    P_tir = V_NOM*I_tir + P_elek; P_in = V_NOM*I_in + P_elek
    t_tir = E_BAT*DOD/P_tir
    t_5050 = E_BAT*DOD/((P_tir + P_in)/2)
    I_tepe = 3*mt['Is'] + P_elek/V_NOM
    # hız (yük altında) ve alan
    n_yuk = mt['n0'] - (mt['n0'] - mt['nr'])*T_op/mt['Tr']
    v_yuk = n_yuk*2*math.pi/60*r
    alan = L*0.9*V*3600*0.85                           # m²/saat
    return dict(L=L, motor=motor, rows=rows, m=m, N=N, Np=Np, Fs=Fs, Fn=Fn, Ff=Ff, Ftop=Ftop,
                Ftop15=Ftop15, T_op=T_op, T_tas=T_tas, T_op15=T_op15, T_tas15=T_tas15,
                Tb_op=Tb_op, Tb_tas=Tb_tas, cek_kuru=cek_kuru, cek_islak=cek_islak, mu_ger=mu_ger,
                inis_islak=inis_islak, inis_islak_kalkik=inis_islak_kalkik,
                P_ort=P_ort, t_rev3=t_rev3, P_tir=P_tir, t_tir=t_tir, t_5050=t_5050,
                I_tir=I_tir, I_tepe=I_tepe, n_yuk=n_yuk, v_yuk=v_yuk, alan=alan,
                tutma=Fs/2*r/KGFCM,
                devrilme_boy=math.degrees(math.atan(C_AKS/2/H_CG)),
                devrilme_en=math.degrees(math.atan((EN - PALET_B)/2/H_CG)),
                p_temas=Np/(2*C_AKS*PALET_B))


SATIRLAR = [
    ('Kütle [kg]', 'm', 2), ('Fırça bastırma Fn [N]', 'Fn', 1), ('Palet normal kuvveti N-Fn [N]', 'Np', 1),
    ('Toplam çekiş kuvveti Ftop [N]', 'Ftop', 1),
    ('Çekiş oranı, kuru tırmanış (mu=0,8)', 'cek_kuru', 2), ('Çekiş oranı, ıslak tırmanış (mu=0,4)', 'cek_islak', 2),
    ('Tırmanış için gereken mu', 'mu_ger', 2),
    ('Islak iniş oranı (fırça yerde)', 'inis_islak', 2), ('Islak iniş oranı (fırça kalkık)', 'inis_islak_kalkik', 2),
    ('Sürüş torku, çalışma (SF yok) [kgf·cm]', 'T_op', 1), ('Sürüş torku, tasarım (SF=2) [kgf·cm]', 'T_tas', 1),
    ('  yönetimsiz hortumda (SF=2) [kgf·cm]', 'T_tas15', 1),
    ('Fırça motoru torku, çalışma [kgf·cm]', 'Tb_op', 1), ('Fırça motoru torku, tasarım (SF=2) [kgf·cm]', 'Tb_tas', 1),
    ('Enerjisiz tutma torku [kgf·cm]', 'tutma', 1),
    ('Ortalama güç, Rev-3 yöntemi [W]', 'P_ort', 1), ('Batarya süresi, Rev-3 yöntemi [saat]', 't_rev3', 2),
    ('Güç, satıcı akım tablosu, sürekli tırmanış [W]', 'P_tir', 1),
    ('Batarya süresi, satıcı akımı, sürekli tırmanış [saat]', 't_tir', 2),
    ('Batarya süresi, satıcı akımı, %50 tırmanış/%50 iniş [saat]', 't_5050', 2),
    ('Tepe akım 3 x stall + elektronik [A]', 'I_tepe', 1),
    ('Yük altında hız [m/s]', 'v_yuk', 3), ('Temizlik hızı [m²/saat]', 'alan', 0),
]

if __name__ == '__main__':
    BOYLAR = (0.30, 0.40, 0.50)
    print('== Satıcı tork değerlerinin tutarlılığı (nominal noktada mil gücü / elektrik gücü) ==')
    for mt in (REV3_IDDIA, MOTORS['31ZY-EN'], MOTORS['555-EN']):
        po, pi, e = makul_mu(mt)
        print('  %-38s %4.1f kgf·cm @ %2d rpm, %.1f A -> %4.1f W / %4.1f W = %%%2.0f' %
              (mt['ad'], mt['Tr'], mt['nr'], mt['Ir'], po, pi, 100*e))
    for motor in MOTORS:
        R = [hesapla(L, motor) for L in BOYLAR]
        print('\n== Motor: %s ==' % MOTORS[motor]['ad'])
        print('Kütle bütçesi [kg]%42s' % '' + ''.join('%9d mm' % (L*1000) for L in BOYLAR))
        for i, (ad, _) in enumerate(R[0]['rows']):
            print('  %-58s' % ad + ''.join('%12.2f' % x['rows'][i][1] for x in R))
        print('  %-58s' % 'TOPLAM (hedef <= 10 kg)' + ''.join('%12.2f' % x['m'] for x in R))
        print()
        for ad, k, nd in SATIRLAR:
            print('  %-58s' % ad + ''.join('%12.*f' % (nd, x[k]) for x in R))
        mt = MOTORS[motor]
        print('  Motor: sürekli %.0f, anlık %s, stall %.0f kgf·cm' % (mt['Tr'], mt['Tm'] or '-', mt['Ts']))
        print('  %-58s' % 'Sürekli tork / çalışma torku (sürüş)' + ''.join('%12.2f' % (mt['Tr']/x['T_op']) for x in R))
        print('  %-58s' % 'Sürekli tork / tasarım torku SF=2 (sürüş)' + ''.join('%12.2f' % (mt['Tr']/x['T_tas']) for x in R))
        print('  %-58s' % 'Sürekli tork / tasarım torku SF=2 (fırça)' + ''.join('%12.2f' % (mt['Tr']/x['Tb_tas']) for x in R))
        print('  %-58s' % 'Stall / çalışma torku (sürüş)' + ''.join('%12.2f' % (mt['Ts']/x['T_op']) for x in R))
    x = hesapla(0.40, '555-EN')
    print('\nGeometri: devrilme açısı boyuna %.0f°, enine %.0f°; palet temas basıncı %.1f kPa (C=%.0f mm)' %
          (x['devrilme_boy'], x['devrilme_en'], x['p_temas']/1000, C_AKS*1000))
    print('BMS: %d A sürekli / %d A tepe; ana sigorta 20 A (BOM v2)' % (BMS_SUREKLI, BMS_TEPE))
