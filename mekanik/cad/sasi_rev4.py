"""Rev-4 şasi – parametrik CadQuery modeli (STEP çıktısı SolidWorks'te açılır).
Çalıştır: pip install cadquery ; python sasi_rev4.py  ->  sasi_rev4.step

Eksenler: X = en (600), Y = boy / yürüme yönü (ön = +Y, yokuş yukarı), Z = camdan yukarı (cam z = 0).
Yerleşim: paletler şasinin dışında, yan kirişlerin yanında; fırça orta arkada iki travers arasındaki açık bölmede.
Tüm ölçüler mm. 'VARSAYIM' yazanlar CAD'de / satın alınan parçayla doğrulanacak.
"""
import cadquery as cq

# ---- zarf ve Rev-4 girdileri ----
EN, BOY = 600.0, 500.0
C_AKS = 425.0                 # kasnak ekseni (hesaplar_rev4.py; HTD 1000-5M) VARSAYIM
PALET_B = 25.0                # kayış genişliği (karar #1)
KASNAK_B = 31.0               # flanşlı kasnak genişliği VARSAYIM
R_HATVE = 30*5/(2*3.141592653589793)   # 23,87 mm
R_DIS = 29.0                  # kayış sırtı + 3 mm silikon dahil dış yarıçap VARSAYIM
FIRCA_L, FIRCA_D = 400.0, 90.0
FIRCA_Y = -150.0              # fırça ekseni: orta arka

# ---- şasi ----
P = 20.0                      # 20x20 sigma profil
PLK_T = 3.0                   # aks plakası kalınlığı (BOM: 3 mm Al levha)
BOSLUK = 2.5                  # plaka - kasnak boşluğu
Z_AKS = R_DIS                 # aks yüksekliği
Z_KIRIS = 62.0                # profil alt yüzü (palet üstü 58 mm + 4 mm)
PALET_X = EN/2 - 0.5 - KASNAK_B/2                    # palet merkez hattı (284 mm)
PLK_X = PALET_X - KASNAK_B/2 - BOSLUK - PLK_T        # plaka iç yüzü = kiriş dış yüzü (263 mm)
KIRIS_X = PLK_X - P/2                                # yan kiriş merkezi (253 mm)
TRV_L = 2*(KIRIS_X - P/2)                            # travers boyu (486 mm)
TRV_Y = [BOY/2 - P/2, 80.0, -80.0, -(BOY/2 - P/2)]   # ön, orta, fırça önü, arka
PLK_W, PLK_ZALT = 70.0, 10.0                         # aks plakası: genişlik, alt kenar yüksekliği
KFL_ARALIK, KFL_D = 36.0, 5.2                        # KFL08 cıvata aralığı / delik VARSAYIM (parçadan ölç)
TABLA_T = 1.5                                        # üst tabla (batarya + pano), orta ve fırça önü travers arası
PROFIL_KG_M = 0.45                                   # 20x20 profil birim kütlesi VARSAYIM (satıcıdan doğrula)


def profil(L):
    """20x20 profil, Z boyunca L uzunlukta; 4 kanal + merkez delik (basitleştirilmiş kesit)."""
    s = cq.Workplane('XY').rect(P, P).extrude(L).edges('|Z').fillet(1.0)
    for a in (0, 90, 180, 270):
        k = cq.Workplane('XY').center(P/2 - 2.75, 0).rect(5.5, 6.2).extrude(L).rotate((0, 0, 0), (0, 0, 1), a)
        s = s.cut(k)
    return s.cut(cq.Workplane('XY').circle(2.1).extrude(L))


def yan_kiris(x):
    return profil(BOY).rotate((0, 0, 0), (1, 0, 0), -90).translate((x, -BOY/2, Z_KIRIS + P/2))


def travers(y):
    return profil(TRV_L).rotate((0, 0, 0), (0, 1, 0), 90).translate((-TRV_L/2, y, Z_KIRIS + P/2))


def aks_plakasi(sx, y):
    """Yan kirişin dış yüzüne T-somunla bağlanan aks plakası; kanalda kayarak kayış gergisi verir."""
    h = Z_KIRIS + P - PLK_ZALT
    p = (cq.Workplane('YZ').center(y, PLK_ZALT + h/2).rect(PLK_W, h).extrude(PLK_T)
         .edges('|X').fillet(4.0))
    delik = (cq.Workplane('YZ')
             .pushPoints([(y, Z_AKS)]).circle(6.0)                                                  # Ø12 aks boşluğu
             .pushPoints([(y - KFL_ARALIK/2, Z_AKS), (y + KFL_ARALIK/2, Z_AKS)]).circle(KFL_D/2)    # KFL08
             .pushPoints([(y - 22, Z_KIRIS + P/2), (y + 22, Z_KIRIS + P/2)]).circle(2.65)           # M5 T-somun
             .extrude(PLK_T))
    p = p.cut(delik).translate((PLK_X, 0, 0))
    return p if sx > 0 else p.mirror('YZ')


def tabla():
    """Batarya + pano tablası: orta traversten fırça önü traversine (ağırlık orta arkada)."""
    y0, y1 = TRV_Y[2] - P/2, TRV_Y[1] + P/2
    t = cq.Workplane('XY').workplane(offset=Z_KIRIS + P).center(0, (y0 + y1)/2).rect(TRV_L, y1 - y0).extrude(TABLA_T)
    pts = [(x, y) for y in TRV_Y[1:3] for x in (-200, 0, 200)]
    return t.cut(cq.Workplane('XY').workplane(offset=Z_KIRIS + P).pushPoints(pts).circle(2.65).extrude(TABLA_T))


def silindir_x(d, L, x0, y, z):
    return cq.Workplane('YZ').center(y, z).circle(d/2).extrude(L).translate((x0, 0, 0))


def montaj(referans=True):
    a = cq.Assembly(name='sasi_rev4')
    al = cq.Color(0.75, 0.77, 0.80)
    for i, sx in enumerate((-1, 1)):
        a.add(yan_kiris(sx*KIRIS_X), name='yan_kiris_%d' % (i + 1), color=al)
    for i, y in enumerate(TRV_Y):
        a.add(travers(y), name='travers_%d' % (i + 1), color=al)
    n = 1
    for sx in (-1, 1):
        for y in (C_AKS/2, -C_AKS/2):
            a.add(aks_plakasi(sx, y), name='aks_plakasi_%d' % n, color=cq.Color(0.55, 0.60, 0.70)); n += 1
    a.add(tabla(), name='tabla', color=cq.Color(0.85, 0.85, 0.88))
    if referans:                       # yalnız yer tutucu: kasnaklar ve fırça
        gri, yesil = cq.Color(0.3, 0.3, 0.3), cq.Color(0.2, 0.65, 0.5)
        n = 1
        for sx in (-1, 1):
            for y in (C_AKS/2, -C_AKS/2):
                a.add(silindir_x(2*R_DIS, KASNAK_B, sx*PALET_X - KASNAK_B/2, y, Z_AKS),
                      name='REF_kasnak_%d' % n, color=gri); n += 1
        a.add(silindir_x(FIRCA_D, FIRCA_L, -FIRCA_L/2, FIRCA_Y, FIRCA_D/2), name='REF_firca', color=yesil)
    return a


if __name__ == '__main__':
    a = montaj()
    a.export('sasi_rev4.step')
    bb = a.toCompound().BoundingBox()
    print('Zarf (referanslar dahil): %.1f x %.1f x %.1f mm' % (bb.xlen, bb.ylen, bb.zlen))
    print('Yan kiriş 2 x %.0f mm, travers 4 x %.0f mm, toplam profil %.2f m' % (BOY, TRV_L, (2*BOY + 4*TRV_L)/1000))
    print('İç net genişlik %.0f mm; fırça bölmesi Y = %.0f .. %.0f mm' % (TRV_L, TRV_Y[3] + P/2, TRV_Y[2] - P/2))
    rho = 2.70e-6
    v = lambda on: sum(a.objects[k].obj.val().Volume() for k in a.objects if k.startswith(on))
    m_profil = (2*BOY + 4*TRV_L)/1000*PROFIL_KG_M
    m_plaka, m_tabla = v('aks')*rho, v('tabla')*rho
    print('Kütle: profil %.2f + aks plakaları %.2f + tabla %.2f = %.2f kg (köşebent ve cıvatalar hariç)' %
          (m_profil, m_plaka, m_tabla, m_profil + m_plaka + m_tabla))
