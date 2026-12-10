"""FR3DV2-30 (règle de Pepper, doc § 18) : le JEU MINIMAL entre deux pièces en mouvement relatif.

JEU_MINIMAL_CM = 0,03 cm : le plus petit jeu dessiné de B5 (son jeu radial) et le jeu unique de la charnière compacte.
Il s'applique entre deux pièces EN MOUVEMENT RELATIF l'une par rapport à l'autre, SUR TOUTE L'AMPLITUDE (pas seulement
au repos). Ce n'est PAS `fr3d.checks.main.PLANCHER_CM` (0,001 cm) : celui-ci est un DÉTECTEUR DE CONTACT (précision
float32 de Blender, une distance sous ce seuil compte comme un contact), pas un jeu de conception. Les deux ne se
confondent pas : un jeu de 0,009 cm n'est pas un contact (> 0,001) et il est sous le jeu minimal (< 0,03).

Le contrôle est écrit DEPUIS LA DÉFINITION, sans liste de cas :
- les charnières sont celles que `b5_main.charniere` construit en montant la main (espion, comme
  `fr3d.checks.enveloppes.signature_charnieres`) : une charnière ajoutée demain est balayée sans qu'on touche ici ;
- leurs pièces et leur amplitude sont les arguments de cet appel : l'os proximal (`os_a`), l'os distal (`os_b`), la
  butée de flexion et la butée d'extension DESSINÉES ; l'amplitude balayée est [−extension ; +flexion] ;
- les deux pièces d'une paire sont en mouvement relatif quand la charnière tourne : l'une est portée par l'os distal
  ou un os qu'il porte (`os_aval`), l'autre non ; toutes les pièces de la main entrent, pas seulement la charnière ;
- une seule exclusion, par construction : les SURFACES DE BUTÉE de la charnière balayée (ses becs contre son pont),
  qui se touchent à la butée — c'est la définition de la butée (`controle_butees`), pas un jeu.

La distance est celle des maillages (`fr3d.checks.distances.distance_min`, sommet -> triangle dans les deux sens),
la même que les mesures publiées (§ 15.7, § 17.6). Le seuil est INCLUSIF : 0,03 passe.

Limite de lecture, dite : les maillages sont des polygones inscrits. Sur une surface CONCAVE (l'alésage de la lame ou
du tenon autour de l'axe) la lecture sous-estime le jeu dessiné de la flèche de corde de l'alésage, r·(1 − cos(π/n)) ;
ailleurs (faces planes, cylindres convexes face à face) elle le lit exactement ou le surestime. Selon la phase des
deux polygones, la lecture à l'axe varie donc avec l'angle, entre le jeu dessiné et ce jeu moins la flèche. Le jeu
radial à l'axe est lu sur les PIÈCES, par les rayons de leurs sommets autour de l'axe de flexion (le plus petit de
l'alésage moins le plus grand de l'axe : les sommets sont sur les cercles dessinés), et la paire axe / alésage est
rapportée à part avec sa lecture sur le maillage — la flèche de corde reste couverte par la règle de l'axe déjà en
place dans `controles_propres` (jeu radial > 2 × flèche de corde).
"""
from __future__ import annotations

import math

# LA RÈGLE (Pepper, § 18), le seuil du contrôle. La géométrie de B5 lit son propre paramètre,
# `b5_main.Parametres.jeu_minimal_cm` (alésage, portée des méplats) ; le contrôle ne le lit PAS : un paramètre mis à 0
# ne doit pas rendre le contrôle aveugle. `tests/test_jeu_minimal.py::test_le_parametre_est_la_regle` exige l'égalité.
JEU_MINIMAL_CM = 0.03
# le seuil est inclusif ; cette tolérance absorbe seulement l'arrondi des flottants (un jeu dessiné à 0,03 relu
# 0,029999999999), elle n'est pas un jeu : 1e-9 cm, six ordres sous le détecteur de contact
TOLERANCE_FLOTTANTE_CM = 1e-9
PAS_BALAYAGE_DEG = 5.0      # grille de l'amplitude (bornes comprises), puis affinage autour du minimum
PRECISION_DEG = 0.05
BORNE_CM = 0.10             # au-delà, la distance n'est pas lue (bien au-dessus du jeu minimal)


def charnieres_definies(p=None) -> list[dict]:
    """Les charnières de la main, LUES SUR LEUR CONSTRUCTION (espion de `b5_main.charniere`) : nom (préfixe), os
    proximal et distal, butées dessinées, noms des pièces et des surfaces de butée (becs, pont)."""
    from fr3d.articulations import b5_main as B5
    p = p or B5.PARAMS
    orig = B5.charniere
    out = []

    def espion(prefixe, J, a, n, k, ch, butee_flexion, butee_extension, os_a, os_b, *args, **kw):
        res = orig(prefixe, J, a, n, k, ch, butee_flexion, butee_extension, os_a, os_b, *args, **kw)
        noms = [x[0] for x in res]
        m = {x[0]: x[2] for x in res}
        out.append({"nom": prefixe, "os_a": os_a, "os_b": os_b, "flexion_deg": float(butee_flexion),
                    "extension_deg": float(butee_extension), "pieces": noms,
                    "butee": ({x for x in noms if "_bec_" in x}, {x for x in noms if x.endswith("_pont")}),
                    "echelle": kw.get("echelle", 1.0), "compacte": kw.get("compacte") is not None,
                    # jeu radial à l'axe LU SUR LES PIÈCES : plus petit rayon des sommets de l'alésage (le tenon, ou la
                    # lame) moins le plus grand rayon des sommets de l'axe, autour de la droite (J, k)
                    "jeu_radial_cm": (_rayons(m[f"{prefixe}_tenon"], J, k)[0]
                                      - _rayons(m[f"{prefixe}_axe"], J, k)[1])})
        return res

    B5.charniere = espion
    try:
        B5._pieces_gauche(p)
    finally:
        B5.charniere = orig
    return out


def _rayons(m, J, k) -> tuple[float, float]:
    """(min, max) des distances des sommets de `m` à la droite (J, k), k unitaire."""
    r = []
    for s in m.sommets:
        d = [s[i] - J[i] for i in range(3)]
        t = sum(d[i] * k[i] for i in range(3))
        r.append(math.sqrt(max(0.0, sum(x * x for x in d) - t * t)))
    return min(r), max(r)


def _boite_proche(b1, b2, marge: float) -> bool:
    return all(b1[0][i] - marge <= b2[1][i] and b2[0][i] - marge <= b1[1][i] for i in range(3))


def _court(nom: str) -> str:
    """'FR2_sq_main_index_p2.L' -> 'index_p2'."""
    return nom.split("_main_", 1)[-1].rsplit(".", 1)[0]


def balayer(ch: dict, cote: str = "L", p=None, pas: float = PAS_BALAYAGE_DEG, precision: float = PRECISION_DEG,
            borne: float = BORNE_CM) -> dict:
    """Pour une charnière (`charnieres_definies`) : {(pièce mobile, pièce fixe): (jeu min, angle)} sur l'amplitude
    [−extension ; +flexion], pour chaque paire en mouvement relatif lue à moins de `borne` à un angle de la grille."""
    from fr3d.articulations import b5_main as B5
    from fr3d.checks import distances as D
    from fr3d.checks import main as cm
    from fr3d.conventions import nom_os
    p = p or B5.PARAMS
    pieces = B5.pieces(cote, p)
    aval = {nom_os(o, cote) for o in B5.os_aval(ch["os_b"])}
    becs, ponts = ({f"FR2_sq_main_{x}.{cote}" for x in s} for s in ch["butee"])
    mob = [x for x in pieces if x.os in aval]
    fix = [x for x in pieces if x.os not in aval]
    T0 = B5.transformations(None, p, cote)
    fixes = [(x.nom, T0[B5.os_de_piece(x)].maillage(x.maillage)) for x in fix]
    fixes = [(n, m, m.boite()) for n, m in fixes]

    def mobiles(angle):
        T = B5.transformations(cm._pose_joint(ch["nom"], angle), p, cote)
        return [(x.nom, T[B5.os_de_piece(x)].maillage(x.maillage)) for x in mob]

    def paires(angle, seulement=None):
        out = {}
        for nm, mm in mobiles(angle):
            bm = mm.boite()
            for nf, mf, bf in fixes:
                if seulement is not None and (nm, nf) not in seulement:
                    continue
                if (nm in becs and nf in ponts) or (nf in becs and nm in ponts):
                    continue        # les surfaces de butée de la charnière : au contact à la butée, par définition
                if not _boite_proche(bm, bf, borne):
                    continue
                d = D.distance_min(mm, mf, borne=borne)[0]
                if d < borne:
                    out[(nm, nf)] = d
        return out

    a0, a1 = -ch["extension_deg"], ch["flexion_deg"]
    grille = sorted({a0, a1, 0.0} | {a0 + i * pas for i in range(int((a1 - a0) / pas) + 1)})
    grille = [a for a in grille if a0 - 1e-9 <= a <= a1 + 1e-9]
    lu = {}
    for a in grille:
        for k, d in paires(a).items():
            lu.setdefault(k, []).append((a, d))
    res = {}
    for k, serie in lu.items():
        d, a = min((d, a) for a, d in serie)
        # affinage (section dorée) autour du minimum de la grille, dans l'amplitude
        lo, hi = max(a0, a - pas), min(a1, a + pas)
        g = (math.sqrt(5) - 1) / 2

        def f(x):
            return paires(x, {k}).get(k, math.inf)
        x1, x2 = hi - g * (hi - lo), lo + g * (hi - lo)
        f1, f2 = f(x1), f(x2)
        while hi - lo > precision:
            if f1 <= f2:
                hi, x2, f2 = x2, x1, f1
                x1 = hi - g * (hi - lo)
                f1 = f(x1)
            else:
                lo, x1, f1 = x1, x2, f2
                x2 = lo + g * (hi - lo)
                f2 = f(x2)
        for x, fx in ((x1, f1), (x2, f2)):
            if fx < d:
                d, a = fx, x
        res[k] = (d, a)
    return res


def est_axe_alesage(ch: dict, a: str, b: str) -> bool:
    """La paire axe / alésage de la charnière (son axe contre sa lame ou son tenon) : lue sur les cotes (en tête)."""
    noms = {_court(a), _court(b)}
    return noms == {f"{ch['nom']}_axe", f"{ch['nom']}_tenon"}


def jeux_radiaux_aux_axes(p=None) -> dict:
    """{charnière : jeu radial à l'axe (cm)}, lu sur les pièces (rayons des sommets, `charnieres_definies`) : le jeu
    dessiné, sans la flèche de corde des polygones."""
    return {ch["nom"]: ch["jeu_radial_cm"] for ch in charnieres_definies(p)}


def mesurer(p=None, cotes=("L", "R"), seuil: float = JEU_MINIMAL_CM, **kw) -> dict:
    """Toutes les charnières, tous les côtés : {"paires": [...], "sous_le_seuil": [...], "axes": [...]} ; une ligne
    par (côté, charnière, pièce mobile, pièce fixe) : jeu min, angle (degrés, flexion > 0)."""
    from fr3d.articulations import b5_main as B5
    p = p or B5.PARAMS
    lignes, axes = [], []
    for cote in cotes:
        for ch in charnieres_definies(p):
            lu = {"jeu_cm": None, "angle_deg": None}
            for (a, b), (d, ang) in sorted(balayer(ch, cote, p, **kw).items()):
                x = {"cote": cote, "charniere": ch["nom"], "mobile": _court(a), "fixe": _court(b),
                     "jeu_cm": d, "angle_deg": ang}
                if est_axe_alesage(ch, a, b):
                    lu = x
                else:
                    lignes.append(x)
            # l'axe : une ligne par charnière et par côté, toujours (jeu lu sur les pièces ; le maillage pour info)
            axes.append({"cote": cote, "charniere": ch["nom"], "mobile": f"{ch['nom']}_tenon",
                         "fixe": f"{ch['nom']}_axe", "jeu_cm": lu["jeu_cm"], "angle_deg": lu["angle_deg"],
                         "jeu_dessine_cm": ch["jeu_radial_cm"]})
    sous = [x for x in lignes if not x["jeu_cm"] >= seuil - TOLERANCE_FLOTTANTE_CM]
    sous += [x for x in axes if not x["jeu_dessine_cm"] >= seuil - TOLERANCE_FLOTTANTE_CM]
    return {"paires": lignes, "axes": axes, "sous_le_seuil": sous}


def message(x: dict) -> str:
    if "jeu_dessine_cm" in x:
        return (f"{x['charniere']} ({x['cote']}) : jeu radial {x['jeu_dessine_cm']:.4f} cm < {JEU_MINIMAL_CM} entre "
                f"{x['mobile']} et {x['fixe']}, à tout angle (rotation autour de l'axe)")
    return (f"{x['charniere']} ({x['cote']}) : jeu {x['jeu_cm']:.4f} cm < {JEU_MINIMAL_CM} entre {x['mobile']} et "
            f"{x['fixe']}, à {x['angle_deg']:.2f}°")


def controle_jeu_minimal(p=None, cotes=("L", "R")) -> list[str]:
    """Pour le build et le test : une erreur par paire sous le jeu minimal, nommant la charnière, les deux pièces et
    l'angle."""
    return [message(x) for x in mesurer(p, cotes)["sous_le_seuil"]]
