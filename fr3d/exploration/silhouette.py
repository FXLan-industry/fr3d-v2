"""Mesure de la silhouette de référence directement sur ses sommets — en Python pur.

Entrée : les sommets (x, y, z) en cm, repère du projet (Z en haut, regard -Y, +X = gauche),
pieds au sol. Sortie : les repères de la grille d'analyse (mêmes clés que
fr3d.exploration.dummy13.mesures_figurine), chacun avec une méthode écrite ci-dessous.

Une peau ne montre pas les centres articulaires : les repères articulaires sont des
**repères cutanés** (acromion, étranglements, renflements). La méthode de chacun est
dans `METHODES` et dans docs/EXPLORATION-DUMMY13.md ; ce sont des estimations à ±1 cm.

Aucun sommet n'est désigné par son indice : on travaille par tranches horizontales et
par grappes de coordonnées (CONVENTIONS §6).
"""
from __future__ import annotations

import bisect
import math

Vec = tuple[float, float, float]

ECART_GRAPPE = 1.5   # cm : deux grappes d'une tranche sont séparées par au moins ce vide en X
DEMI_TRANCHE = 0.4   # cm


class Nuage:
    def __init__(self, sommets):
        pts = sorted(((float(x), float(y), float(z)) for x, y, z in sommets), key=lambda p: (p[2], p[0], p[1]))
        if not pts:
            raise ValueError("nuage vide")
        self.pts = pts
        self.zs = [p[2] for p in pts]
        self.zmin, self.zmax = self.zs[0], self.zs[-1]

    def tranche(self, z: float, demi: float = DEMI_TRANCHE) -> list[Vec]:
        a = bisect.bisect_left(self.zs, z - demi)
        b = bisect.bisect_right(self.zs, z + demi)
        return self.pts[a:b]


def grappes_x(pts: list[Vec], ecart: float = ECART_GRAPPE) -> list[list[Vec]]:
    """Découpe une tranche en grappes séparées en X par un vide d'au moins `ecart` cm."""
    if not pts:
        return []
    s = sorted(pts)
    out, cur = [], [s[0]]
    for p in s[1:]:
        if p[0] - cur[-1][0] > ecart:
            out.append(cur)
            cur = []
        cur.append(p)
    out.append(cur)
    return out


def boite(pts: list[Vec]):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


def perimetre_convexe(pts: list[Vec]) -> float:
    """Périmètre de l'enveloppe convexe (X, Y) d'une tranche — tour de mètre ruban."""
    P = sorted({(round(p[0], 4), round(p[1], 4)) for p in pts})
    if len(P) < 3:
        return 0.0

    def croix(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    bas, haut = [], []
    for p in P:
        while len(bas) >= 2 and croix(bas[-2], bas[-1], p) <= 0:
            bas.pop()
        bas.append(p)
    for p in reversed(P):
        while len(haut) >= 2 and croix(haut[-2], haut[-1], p) <= 0:
            haut.pop()
        haut.append(p)
    env = bas[:-1] + haut[:-1]
    return math.fsum(math.dist(env[i - 1], env[i]) for i in range(len(env)))


def _plage(a: float, b: float, pas: float) -> list[float]:
    n = int(math.floor((b - a) / pas))
    return [a + i * pas for i in range(n + 1)]


def _grappe_torse(pts):
    for g in grappes_x(pts):
        if g[0][0] <= 0.0 <= g[-1][0]:
            return g
    return None


def _grappe_mediane_gauche(pts, xmin=0.0):
    """La grappe côté gauche (+X) la plus proche du plan médian : la jambe, pas la main."""
    gs = [g for g in grappes_x([p for p in pts if p[0] > xmin])]
    return gs[0] if gs else None


def largeur_corps(pts) -> float:
    """Largeur en X du corps dans une tranche, mains et bras détachés exclus.

    Le corps = la grappe qui traverse le plan médian (torse), sinon la grappe la plus médiane de
    chaque côté (les deux jambes). Les grappes plus latérales (bras, mains) ne comptent pas.
    """
    gs = grappes_x(pts)
    t = [g for g in gs if g[0][0] <= 0.0 <= g[-1][0]]
    if t:
        return t[0][-1][0] - t[0][0][0]
    gauche = [g for g in gs if g[0][0] > 0.0]
    droite = [g for g in gs if g[-1][0] < 0.0]
    if not gauche or not droite:
        return 0.0
    return gauche[0][-1][0] - droite[-1][0][0]


def droite_moindres_carres(zs, xs):
    """x = a + p (z - mz) ; renvoie (mz, a, p, résidu)."""
    mz, mx = math.fsum(zs) / len(zs), math.fsum(xs) / len(xs)
    szz = math.fsum((z - mz) ** 2 for z in zs)
    p = math.fsum((z - mz) * (x - mx) for z, x in zip(zs, xs)) / szz if szz else 0.0
    r = math.fsum((x - mx - p * (z - mz)) ** 2 for z, x in zip(zs, xs))
    return mz, mx, p, r


def cassure(profil: dict, z0: float, z1: float, marge: int = 6) -> float:
    """Hauteur où un axe x(z) se casse : deux droites, somme des résidus minimale."""
    zz = sorted(z for z in profil if z0 <= z <= z1)
    if len(zz) < 2 * marge + 1:
        raise ValueError(f"profil trop court entre {z0} et {z1}")
    xs = [profil[z] for z in zz]
    return min((droite_moindres_carres(zz[:i], xs[:i])[3] + droite_moindres_carres(zz[i:], xs[i:])[3], zz[i])
               for i in range(marge, len(zz) - marge))[1]


def maxima_locaux(profil: dict, z0: float, z1: float, rayon: int = 2) -> list[float]:
    zz = sorted(profil)
    out = []
    for i in range(rayon, len(zz) - rayon):
        z = zz[i]
        if z0 <= z <= z1 and all(profil[z] >= profil[zz[j]] for j in range(i - rayon, i + rayon + 1)):
            out.append(z)
    return out


def angle_frontal(a, b) -> float:
    """Angle (degrés) du segment a -> b avec la verticale descendante, projeté dans le plan frontal (X, Z).

    Positif quand b est plus loin du plan médian que a (bras écarté vers l'extérieur).
    """
    dx = abs(b[0]) - abs(a[0])
    dz = a[2] - b[2]
    return math.degrees(math.atan2(dx, dz))


def profil_sagittal(N: Nuage, z0: float, z1: float, pas: float, demi: float = DEMI_TRANCHE) -> dict:
    """Contour de la vue de PROFIL, côté +X, entre z0 et z1 : {z: (y avant, y arrière)}.

    Pour chaque tranche, la grappe qui traverse le plan médian (le tronc ; les mains, détachées, n'en
    font pas partie), réduite à sa moitié x >= 0 ; y avant = y minimal (regard -Y), y arrière = y maximal.
    """
    out = {}
    for z in _plage(z0, z1, pas):
        g = _grappe_torse(N.tranche(z, demi))
        if not g:
            continue
        ys = [p[1] for p in g if p[0] >= 0.0]
        if ys:
            out[z] = (min(ys), max(ys))
    return out


def centre_hanche(N: Nuage, entrejambe: float, genou_xyz, cheville_xyz, H: float, pas: float) -> dict:
    """Centre de hanche mesuré sur les sommets : hauteur en vue de profil, abscisse en vue de face.

    Vue de PROFIL — hauteur. Au-dessus de l'entrejambe, le contour avant est celui de la cuisse, qui
    recule en montant, puis celui du bas-ventre, qui avance : le point le plus en arrière de ce contour
    (y avant maximal) entre l'entrejambe et 10 % de H au-dessus est le **pli de l'aine**, le pli de
    flexion de la hanche, qui se forme au-dessus de l'articulation. Le centre de hanche est pris à sa
    hauteur, sans décalage ajouté (aucune valeur de table). Contrôle indépendant, non utilisé dans la
    valeur : le sommet de la fesse (y arrière maximal) dans la même fenêtre.

    Vue de FACE — abscisse. L'axe mécanique du membre inférieur passe par les centres de hanche, de
    genou et de cheville ; on prolonge la droite cheville -> genou (centres des tranches de jambe,
    plan frontal, déjà mesurés) jusqu'à la hauteur du pli : son x est l'abscisse du centre de hanche.

    Égalités : en cas d'égalité de y, la tranche la plus basse l'emporte (clé stable).
    """
    prof = profil_sagittal(N, entrejambe + pas, entrejambe + 0.10 * H, pas)
    if len(prof) < 5:
        raise ValueError("contour de profil introuvable au-dessus de l'entrejambe")
    z_pli = max(prof, key=lambda z: (prof[z][0], -z))
    z_fesse = max(prof, key=lambda z: (prof[z][1], -z))
    (gx, _, gz), (cx, _, cz) = genou_xyz, cheville_xyz
    x = gx + (gx - cx) * (z_pli - gz) / (gz - cz)
    return {"z": z_pli, "x": x, "y_pli": prof[z_pli][0], "z_sommet_fesse": z_fesse, "y_sommet_fesse": prof[z_fesse][1],
            "contour_profil": {round(z, 4): [round(a, 4), round(b, 4)] for z, (a, b) in sorted(prof.items())}}


def profondeur_hanche(N: Nuage, z_hanche: float, x_hanche: float, genou_yz, cheville_yz, demi_bande: float = 1.5,
                      demi: float = DEMI_TRANCHE) -> dict:
    """Profondeur (y) du centre de hanche, mesurée sur les sommets — FR3DV2-4, colonne.

    Méthode retenue (vue de PROFIL, la même construction que l'abscisse en vue de face) : l'axe mécanique du
    membre inférieur passe par les centres de cheville, de genou et de hanche ; on prolonge la droite cheville ->
    genou (centres des tranches de jambe, y = milieu de l'étendue avant-arrière, déjà mesurés) jusqu'à la hauteur
    du pli de l'aine : son y est la profondeur du centre de hanche. Aucune valeur de table.

    Ce qui situe ce point (sortie, pas entrée) : la bande sagittale de la silhouette qui passe par l'abscisse du
    centre (|x - x_hanche| <= demi_bande), tranche de ± demi autour de la hauteur du pli : y avant (le pli de
    l'aine, repère de surface), y arrière (la fesse), épaisseur du bassin, et la position du centre dans cette
    épaisseur (0 = pli, 1 = fesse). Deux contrôles indépendants, non utilisés dans la valeur : le milieu de
    l'épaisseur, et l'axe des tranches de cuisse (centres en y, de 6 % de H au-dessus du genou à 2 % de H sous
    l'entrejambe) prolongé jusqu'au pli.
    """
    (gy, gz), (cy, cz) = genou_yz, cheville_yz
    y = gy + (gy - cy) * (z_hanche - gz) / (gz - cz)
    bande = [p for p in N.tranche(z_hanche, demi) if abs(p[0] - x_hanche) <= demi_bande]
    if len(bande) < 4:
        raise ValueError("bande sagittale vide à la hauteur du pli")
    y_av, y_ar = min(p[1] for p in bande), max(p[1] for p in bande)
    return {"y": y, "y_avant_pli": y_av, "y_arriere_fesse": y_ar, "epaisseur": y_ar - y_av,
            "position_dans_l_epaisseur": (y - y_av) / (y_ar - y_av), "derriere_le_pli": y - y_av,
            "controle_milieu_epaisseur": (y_av + y_ar) / 2}


def axe_cuisse_profil(N: Nuage, z_hanche: float, z_genou: float, entrejambe: float, H: float, pas: float) -> dict:
    """Contrôle de la profondeur de hanche : droite des centres (y) des tranches de cuisse prolongée au pli."""
    zs, ys = [], []
    for z in _plage(z_genou + 0.06 * H, entrejambe - 0.02 * H, pas):
        g = _grappe_mediane_gauche(N.tranche(z))
        if g:
            yy = [p[1] for p in g]
            zs.append(z)
            ys.append((min(yy) + max(yy)) / 2)
    mz, my, pente, _ = droite_moindres_carres(zs, ys)
    return {"y": my + pente * (z_hanche - mz), "pente": pente, "tranches": len(zs)}


SAUT_SEIN_CM_PAR_CM = 2.0   # croissance du périmètre au-delà de laquelle la tranche entre dans le sein
FENETRE_SEIN_CM = 1.0       # la croissance est prise sur 1 cm de hauteur (le maillage est plus lâche que 0,5 cm)


def base_thorax(N: Nuage, aisselle: float, H: float, pas: float, demi: float = DEMI_TRANCHE, marge: int = 4) -> dict:
    """Hauteur de la base du thorax, mesurée sur les sommets — FR3DV2-4, colonne.

    Périmètre du tronc (enveloppe convexe de la tranche qui traverse le plan médian : tour de mètre ruban,
    les deux côtés et la profondeur à la fois). Il est minimal à la taille ; entre la taille et les côtes, le
    tronc n'a pas d'os, il se creuse en courbe ; au-dessus, la cage thoracique le porte et le périmètre croît
    en droite (le cône des côtes). La base du thorax est la **cassure** de ce périmètre : deux droites aux
    moindres carrés, somme des résidus minimale (`cassure`, la méthode du genou), entre la taille et le début
    du sein. Taille = périmètre minimal entre 58 % et 70 % de H (la définition de `tour_taille`) ; début du
    sein = première tranche au-dessus de la taille où le périmètre croît de plus de SAUT_SEIN_CM_PAR_CM par cm,
    mesuré sur FENETRE_SEIN_CM de hauteur (le cône des côtes croît de 1,1 cm par cm, le sein de plus de 3).

    Pourquoi le périmètre et pas le contour latéral : la silhouette n'est pas symétrique ; le contour gauche
    casse à 103,8 cm, le droit à 109,8 cm (sa pente change sous le sein). Le périmètre moyenne les deux côtés.
    """
    per = {}
    for z in _plage(0.58 * H, aisselle, pas):
        g = _grappe_torse(N.tranche(z, demi))
        if g:
            per[round(z, 4)] = perimetre_convexe(g)
    zz = sorted(per)
    taille = min((z for z in zz if z <= 0.70 * H), key=lambda z: (per[z], z))
    sein = None
    for a in zz:
        b = min(zz, key=lambda z: abs(z - (a + FENETRE_SEIN_CM)))
        if a > taille and b > a and (per[b] - per[a]) / (b - a) > SAUT_SEIN_CM_PAR_CM:
            sein = a
            break
    if sein is None:
        raise ValueError("début du sein introuvable : le périmètre ne bondit pas sous l'aisselle")
    z = cassure(per, taille, sein, marge)
    return {"z": z, "z_taille": taille, "perimetre_taille": per[taille], "z_debut_sein": sein,
            "perimetre": {k: round(v, 4) for k, v in sorted(per.items()) if taille - 1.0 <= k <= sein + 1.0}}


def axe_cou(N: Nuage, acromion: float, menton: float, pas: float, demi: float = DEMI_TRANCHE) -> dict:
    """Axe du cou en vue de profil, mesuré sur les sommets — FR3DV2-4, étape 4 (pivot de tête).

    Le cou est la tranche la plus étroite du corps entre l'épaule et le menton : périmètre convexe minimal de la
    grappe qui traverse le plan médian, entre la hauteur de l'acromion et celle du menton (à égalité, la plus
    basse). Dans cette tranche, avant = gorge, arrière = nuque ; l'axe du cou est au milieu (y)."""
    best = None
    for z in _plage(acromion, menton, pas):
        g = _grappe_torse(N.tranche(z, demi))
        if not g:
            continue
        p = perimetre_convexe(g)
        if best is None or p < best[0] - 1e-12:
            best = (p, z, g)
    if best is None:
        raise ValueError("cou introuvable entre l'acromion et le menton")
    p, z, g = best
    ys = [q[1] for q in g]
    return {"z": z, "perimetre": p, "y_gorge": min(ys), "y_nuque": max(ys), "y_axe": (min(ys) + max(ys)) / 2,
            "epaisseur": max(ys) - min(ys)}


def contour_lateral_cassure(N: Nuage, z0: float, z1: float, pas: float, signe: float = 1.0,
                            demi: float = DEMI_TRANCHE, marge: int = 4) -> float:
    """Contrôle (information) : cassure du contour latéral d'un côté (signe +1 gauche, -1 droit)."""
    lat = {}
    for z in _plage(z0, z1, pas):
        g = _grappe_torse(N.tranche(z, demi))
        if g:
            lat[round(z, 4)] = max(signe * p[0] for p in g)
    return cassure(lat, z0, z1, marge)


def largeur_frontale_segment(pts, a, b, distance: float, demi: float = DEMI_TRANCHE, rayon: float = 6.0) -> dict:
    """Largeur d'un segment de membre dans le plan FRONTAL, perpendiculairement à son axe.

    `a` -> `b` : l'axe du segment (centres mesurés, cm) ; on coupe le membre par le plan perpendiculaire
    à l'axe à `distance` de `a`, on garde les sommets à moins de `demi` de ce plan et à moins de
    `rayon` de l'axe (le membre seul, pas le tronc ni l'autre segment), et l'on mesure leur étendue
    selon la direction du plan frontal perpendiculaire à l'axe (largeur médio-latérale, celle que
    montre la vue de face) et selon y (profondeur, information).
    """
    d = [b[i] - a[i] for i in range(3)]
    n = math.sqrt(sum(c * c for c in d))
    t = [c / n for c in d]
    # direction frontale perpendiculaire à l'axe : t x Y, normalisée
    u = [t[1] * 0.0 - t[2] * 1.0, t[2] * 0.0 - t[0] * 0.0, t[0] * 1.0 - t[1] * 0.0]
    nu = math.sqrt(sum(c * c for c in u))
    u = [c / nu for c in u]
    c0 = [a[i] + t[i] * distance for i in range(3)]
    us, ys = [], []
    for p in pts:
        q = [p[i] - c0[i] for i in range(3)]
        h = sum(q[i] * t[i] for i in range(3))
        if abs(h) > demi:
            continue
        r = [q[i] - h * t[i] for i in range(3)]
        if math.sqrt(sum(c * c for c in r)) > rayon:
            continue
        us.append(sum(r[i] * u[i] for i in range(3)))
        ys.append(p[1])
    if len(us) < 8:
        raise ValueError("trop peu de sommets dans la coupe du segment")
    return {"largeur_frontale": max(us) - min(us), "profondeur_y": max(ys) - min(ys), "centre": c0,
            "sommets": len(us)}


METHODES = {
    "hauteur": "z max - z min des sommets",
    "hauteur_tete": "sommet - dessous du menton",
    "hauteur_menton": "plan médian (|x| < 1 cm) : point le plus bas situé à plus de 2 cm en avant de la gorge",
    "hauteur_epaule": "sur l'axe du bras (droite des centres de tranche), un rayon de bras sous l'acromion",
    "hauteur_coude": "milieu entre renflement de l'avant-bras et creux au-dessus du coude (périmètres), "
                     "ramené bras pendant : épaule - longueur du bras",
    "hauteur_poignet": "bout distal de l'étranglement de l'avant-bras (périmètre < 1,10 x min.), ramené bras pendant",
    "hauteur_hanche": "vue de profil : pli de l'aine = point le plus en arrière du contour avant (cuisse puis "
                      "bas-ventre), entre l'entrejambe et +10 % de H ; aucun décalage ajouté",
    "hauteur_genou": "cassure de l'axe frontal de la jambe (valgus physiologique)",
    "hauteur_cheville": "malléole : renflement local de la largeur de jambe au-dessus du pied",
    "longueur_femur": "centre de hanche -> genou",
    "longueur_tibia": "genou -> cheville",
    "longueur_bras": "centre d'épaule -> coude, le long de l'axe",
    "longueur_avant_bras": "coude -> poignet, le long de l'axe",
    "ecart_centres_hanches": "vue de face : 2 x l'abscisse du centre de hanche, droite cheville -> genou (axe "
                             "mécanique) prolongée jusqu'à la hauteur du pli de l'aine",
    "ecart_centres_epaules": "2 x l'abscisse du centre d'épaule",
    "largeur_epaules": "largeur du corps 3 % de H sous l'acromion (deltoïdes)",
    "largeur_bassin": "largeur max. du corps de -3 % à +10 % de H autour de l'entrejambe",
    "tour_taille": "périmètre convexe minimal du torse entre 58 % et 70 % de H",
    "epaisseur_cuisse": "largeur max. de la cuisse entre -6 % et -1 % de H sous l'entrejambe",
    "epaisseur_bras": "largeur du bras 4 % de H sous l'aisselle, x cos(inclinaison du bras)",
}


def mesurer(sommets, pas: float = 0.25) -> dict:
    """Repères de la grille (cm) et détails de contrôle. Méthode de chaque repère : METHODES."""
    N = Nuage(sommets)
    H = N.zmax - N.zmin
    sol = N.zmin

    # --- entrejambe : point le plus bas du plan médian au-dessus de 30 % de H
    entrejambe = min(p[2] for p in N.pts if abs(p[0]) < 0.75 and p[2] > sol + 0.3 * H)

    # --- jambe gauche, tranche par tranche : largeur X, centre X
    jambe_l, jambe_d, jambe_cx, jambe_cy = {}, {}, {}, {}
    for z in _plage(sol + 0.5, entrejambe - 0.5, pas):
        g = _grappe_mediane_gauche(N.tranche(z))
        if g:
            x0, x1, y0, y1 = boite(g)
            jambe_l[round(z, 4)] = x1 - x0
            jambe_d[round(z, 4)] = y1 - y0
            jambe_cx[round(z, 4)] = (x0 + x1) / 2
            jambe_cy[round(z, 4)] = (y0 + y1) / 2

    etranglement = min((w, z) for z, w in jambe_l.items() if sol + 0.04 * H <= z <= sol + 0.12 * H)[1]
    malleoles = maxima_locaux(jambe_l, sol + 0.03 * H, etranglement)
    if not malleoles:
        raise ValueError("malléole introuvable : aucun renflement au-dessus du pied")
    cheville = max(malleoles, key=lambda z: jambe_l[z])
    genou = cassure(jambe_cx, cheville + 0.04 * H, entrejambe - 0.04 * H)

    # --- bassin et cuisses
    bassin = max((largeur_corps(N.tranche(z)), z) for z in _plage(entrejambe - 0.03 * H, entrejambe + 0.10 * H, pas))
    zc = entrejambe - 0.03 * H
    gs = grappes_x(N.tranche(zc))
    g_g = [g for g in gs if g[0][0] > 0.0]
    g_d = [g for g in gs if g[-1][0] < 0.0]
    entraxe_cuisses = (g_g[0][0][0] + g_g[0][-1][0]) / 2 - (g_d[-1][0][0] + g_d[-1][-1][0]) / 2
    hanche = centre_hanche(N, entrejambe, (jambe_cx[genou], 0.0, genou), (jambe_cx[cheville], 0.0, cheville), H, pas)
    ecart_hanches = 2 * hanche["x"]
    epaisseur_cuisse = max(w for z, w in jambe_l.items() if entrejambe - 0.06 * H <= z <= entrejambe - 0.01 * H)

    # --- bras gauche : aisselle = première hauteur, en descendant, où le bras se détache du torse
    aisselle = None
    for z in reversed(_plage(entrejambe, sol + 0.85 * H, pas)):
        gs = [g for g in grappes_x(N.tranche(z)) if g[-1][0] > 0]
        if len(gs) >= 2 and gs[0][0][0] <= 0.0:
            aisselle = z
            break
    if aisselle is None:
        raise ValueError("bras non séparé du torse : pose non reconnue (A-pose attendue)")
    # suivi du bras vers le bas : la grappe la plus proche du centre précédent
    bras = {}
    z = aisselle - pas
    prec = None
    while z > sol + 0.2 * H:
        gs = [g for g in grappes_x(N.tranche(z)) if g[-1][0] > 0]
        cand = gs[1:] if len(gs) >= 2 else []
        if prec is not None:
            cand = [g for g in cand if abs((g[0][0] + g[-1][0]) / 2 - prec) < 3.0]
        if not cand:
            break
        g = cand[-1] if prec is None else min(cand, key=lambda g: abs((g[0][0] + g[-1][0]) / 2 - prec))
        x0, x1, y0, y1 = boite(g)
        bras[round(z, 4)] = {"l": x1 - x0, "d": y1 - y0, "cx": (x0 + x1) / 2, "cy": (y0 + y1) / 2,
                             "per": perimetre_convexe(g)}
        prec = (x0 + x1) / 2
        z -= pas
    bout_doigts = min(bras)
    haut = sorted(z for z in bras if z >= aisselle - 0.12 * H)
    mz, mx, pente, _ = droite_moindres_carres(haut, [bras[z]["cx"] for z in haut])
    inclinaison = math.atan(abs(pente))
    epaisseur_bras = bras[min(bras, key=lambda z: abs(z - (aisselle - 0.04 * H)))]["l"] * math.cos(inclinaison)
    x_axe = lambda z: mx + pente * (z - mz)  # noqa: E731
    # acromion : sommet de l'épaule à l'aplomb de l'axe du bras pris à l'aisselle
    acromion = max(p[2] for p in N.pts if abs(p[0] - x_axe(aisselle)) < 1.0 and aisselle < p[2] < sol + 0.9 * H)
    z_epaule = acromion - epaisseur_bras / 2
    c_epaule = (x_axe(z_epaule), bras[min(bras, key=lambda z: abs(z - aisselle))]["cy"], z_epaule)
    largeur_epaules = largeur_corps(N.tranche(acromion - 0.03 * H))
    # poignet : bout distal de l'étranglement de l'avant-bras (périmètre à moins de 10 % du minimum),
    # là où la main commence à s'élargir
    p_min, z_min = min((bras[z]["per"], z) for z in bras if bout_doigts + 0.05 * H <= z <= bout_doigts + 0.20 * H)
    poignet = z_min
    for z in sorted((z for z in bras if z < z_min), reverse=True):
        if bras[z]["per"] > 1.10 * p_min:
            break
        poignet = z
    # coude : milieu entre le renflement de l'avant-bras et l'étranglement au-dessus du coude
    z_ventre = max((bras[z]["per"], z) for z in bras if z_min + 4.0 <= z <= z_min + 0.12 * H)[1]
    z_creux = min((bras[z]["per"], z) for z in bras if z_ventre <= z <= aisselle - 3.0)[1]
    coude = min(bras, key=lambda z: abs(z - (z_ventre + z_creux) / 2))
    c_coude = (bras[coude]["cx"], bras[coude]["cy"], coude)
    c_poignet = (bras[poignet]["cx"], bras[poignet]["cy"], poignet)
    long_bras = math.dist(c_epaule, c_coude)
    long_avant_bras = math.dist(c_coude, c_poignet)

    # --- tête : menton = dessous du menton sur le plan médian, en avant de la gorge
    tete = [p for p in N.pts if abs(p[0]) < 1.0 and sol + 0.78 * H < p[2]]
    profil = {}
    for p in tete:
        k = round(p[2] * 2) / 2
        profil[k] = min(profil.get(k, p[1]), p[1])
    gorge = max((z for z in profil if sol + 0.80 * H <= z <= sol + 0.88 * H), key=lambda z: profil[z])
    menton = min(p[2] for p in tete if p[2] > gorge and p[1] < profil[gorge] - 2.0)

    # --- tour de taille : périmètre convexe minimal du torse entre 58 % et 70 % de H
    tours = []
    for z in _plage(sol + 0.58 * H, sol + 0.70 * H, pas):
        g = _grappe_torse(N.tranche(z, 0.5))
        if g and g[-1][0] - g[0][0] > 0.05 * H:
            tours.append((perimetre_convexe(g), z))
    tour_taille = min(tours)

    rel = lambda v: v - sol  # noqa: E731
    mesures = {
        "hauteur": H,
        "hauteur_tete": N.zmax - menton,
        "hauteur_menton": rel(menton),
        "hauteur_epaule": rel(z_epaule),
        "hauteur_coude": rel(z_epaule) - long_bras,
        "hauteur_poignet": rel(z_epaule) - long_bras - long_avant_bras,
        "hauteur_hanche": rel(hanche["z"]),
        "hauteur_genou": rel(genou),
        "hauteur_cheville": rel(cheville),
        "longueur_femur": hanche["z"] - genou,
        "longueur_tibia": genou - cheville,
        "longueur_bras": long_bras,
        "longueur_avant_bras": long_avant_bras,
        "ecart_centres_hanches": ecart_hanches,
        "ecart_centres_epaules": 2 * c_epaule[0],
        "largeur_epaules": largeur_epaules,
        "largeur_bassin": bassin[0],
        "tour_taille": tour_taille[0],
        "epaisseur_cuisse": epaisseur_cuisse,
        "epaisseur_bras": epaisseur_bras,
    }
    details = {
        "entrejambe": rel(entrejambe),
        "hanche_xyz": [hanche["x"], hanche["y_pli"], rel(hanche["z"])],
        "hanche_y_pli_aine": hanche["y_pli"],
        "hanche_sommet_fesse_z": rel(hanche["z_sommet_fesse"]),
        "hanche_sommet_fesse_y": hanche["y_sommet_fesse"],
        "hanche_contour_profil": {round(rel(z), 4): v for z, v in hanche["contour_profil"].items()},
        "entraxe_cuisses_sous_entrejambe": entraxe_cuisses,
        "largeur_bassin_z": rel(bassin[1]),
        "aisselle": rel(aisselle),
        "acromion": rel(acromion),
        "gorge": rel(gorge),
        "etranglement_cheville": rel(etranglement),
        "section_poignet_diametre_equivalent": p_min / math.pi,
        "section_coude_profondeur": bras[coude]["d"],
        "section_bras_profondeur": bras[min(bras, key=lambda z: abs(z - (aisselle - 0.04 * H)))]["d"],
        "section_genou_profondeur": jambe_d[genou],
        "section_cheville_profondeur": jambe_d[etranglement],
        "section_cuisse_profondeur": jambe_d[min(jambe_d, key=lambda z: abs(z - (entrejambe - 0.03 * H)))],
        "coude_z_apose": rel(coude),
        "avant_bras_renflement_z_apose": rel(z_ventre),
        "bras_creux_z_apose": rel(z_creux),
        "longueur_main_le_long_de_l_axe": (poignet - bout_doigts) / math.cos(inclinaison),
        "poignet_z_apose": rel(poignet),
        "bout_doigts_z_apose": rel(bout_doigts),
        "inclinaison_bras_deg": math.degrees(inclinaison),
        "tour_taille_z": rel(tour_taille[1]),
        # positions réelles (A-pose de la silhouette), cm, repère du nuage fourni
        "epaule_apose_xyz": [c_epaule[0], c_epaule[1], rel(c_epaule[2])],
        "coude_apose_xyz": [c_coude[0], c_coude[1], rel(c_coude[2])],
        "poignet_apose_xyz": [c_poignet[0], c_poignet[1], rel(c_poignet[2])],
        "genou_xyz": [jambe_cx[genou], jambe_cy[genou], rel(genou)],
        "cheville_xyz": [jambe_cx[cheville], jambe_cy[cheville], rel(cheville)],
        # angle de chaque segment avec la verticale, dans le plan frontal (X, Z), vers l'extérieur
        "angle_bras_frontal_deg": angle_frontal(c_epaule, c_coude),
        "angle_avant_bras_frontal_deg": angle_frontal(c_coude, c_poignet),
        "angle_epaule_poignet_frontal_deg": angle_frontal(c_epaule, c_poignet),
    }
    return {"mesures": mesures, "details": details}


