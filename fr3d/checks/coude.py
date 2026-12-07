"""Contrôles du coude à axe incliné (FR3DV2-4, premier chantier) — six contrôles, tous mesurés.

1. angle de port en extension complète, mesuré sur les maillages des deux fûts (axe principal des
   sommets), projeté dans le plan frontal : 15,0° ± 0,5°, des deux côtés ;
2. symétrie du miroir : .L et .R à 0,1° près ;
3. un seul degré de liberté : autour de l'axe mesuré de la goupille, le tenon tourne librement ;
   les cinq autres mouvements élémentaires (deux bascules, trois translations) sont bloqués par
   les surfaces de la charnière, au jeu près, qui est mesuré ; l'axe est incliné et son
   inclinaison est mesurée sur la goupille ;
4. jeu de fonctionnement tenon / goupille (radial) et tenon / joues (axial), mesuré tous les
   `PAS_JEU_DEG` de l'extension à la butée de flexion : jamais nul, jamais de collision, constant
   à la flèche de corde près ;
5. en flexion maximale, le centroïde (volume) de la main est devant le centre d'épaule (−Y) et
   son |x| est en dedans de celui de l'épaule ;
6. jeu main–hanche os contre os, bras le long du corps : distance minimale réelle entre maillages,
   mesurée dans la scène Blender (artefact), ≥ 2,0 cm des deux côtés.

Chaque fonction `controle_*` renvoie une liste d'erreurs (vide = conforme) ; les fonctions de
mesure renvoient les valeurs, qui sont imprimées par le build et versionnées dans l'artefact.
"""
from __future__ import annotations

import math
from dataclasses import replace

from fr3d.checks.collisions import collision
from fr3d.checks.distances import angle_deg, angle_frontal_deg, axe_principal, centroide_volume, distance_min
from fr3d.conventions import nom_piece
from fr3d.exploration import dummy13 as d13
from fr3d.mesh.maillage import Vec, add, appliquer, cross, rotation, scale, sub, unit

CIBLE_ANGLE_PORT_DEG = 15.0        # décision de Tony
TOLERANCE_ANGLE_PORT_DEG = 0.5
TOLERANCE_SYMETRIE_DEG = 0.1
JEU_MAIN_HANCHE_MIN_CM = d13.JEU_MAIN_HANCHE_MIN_CM  # 2,0 cm
PAS_JEU_DEG = 5.0
BASCULE_TEST_DEG = 3.0             # au-delà du jeu angulaire : doit toucher
TRANSLATION_TEST_CM = 0.2          # au-delà des jeux : doit toucher
ROTATION_LIBRE_TEST_DEG = 10.0     # autour de l'axe : ne doit pas toucher
POSE_TEST_DEG = 60.0               # pose où l'on teste les degrés de liberté (loin des butées)
CONTACT = -1.0                     # convention de l'artefact Blender : maillages sécants


def _piece(module, cote, nom):
    cible = nom_piece("sq", module.FICHE.slug, nom, cote)
    for p in module.pieces(cote):
        if p.nom == cible:
            return p
    raise KeyError(cible)


def _mobile(module, cote) -> str:
    from fr3d.conventions import nom_os
    return nom_os(module.FICHE.os_mobile, cote)


# --------------------------------------------------------------------------------- 1 et 2
def angle_de_port(module, cote: str) -> dict:
    """Angle bras / avant-bras dans le plan frontal, mesuré sur les sommets des deux fûts."""
    a = axe_principal(_piece(module, cote, "fut_bras").maillage.sommets)
    f = axe_principal(_piece(module, cote, "fut_avant_bras").maillage.sommets)
    return {"axe_bras": a, "axe_avant_bras": f, "angle_port_deg": angle_frontal_deg(a, f),
            # le sens (axes orientés vers le haut) : en descendant, l'avant-bras s'écarte du corps
            "vers_l_exterieur": (a[0] - f[0]) * (1.0 if cote == "L" else -1.0) > 0}


def controle_angle_port(mesures: dict) -> list[str]:
    out = []
    for c in ("L", "R"):
        m = mesures[c]
        e = m["angle_port_deg"] - CIBLE_ANGLE_PORT_DEG
        if abs(e) > TOLERANCE_ANGLE_PORT_DEG:
            out.append(f"{c} : angle de port mesuré {m['angle_port_deg']:.3f}° hors de "
                       f"{CIBLE_ANGLE_PORT_DEG}° ± {TOLERANCE_ANGLE_PORT_DEG}°")
        if not m["vers_l_exterieur"]:
            out.append(f"{c} : l'avant-bras s'écarte vers le corps (varus), pas vers l'extérieur")
    return out


def controle_symetrie(mesures: dict) -> list[str]:
    d = abs(mesures["L"]["angle_port_deg"] - mesures["R"]["angle_port_deg"])
    return [] if d <= TOLERANCE_SYMETRIE_DEG else [f"L et R diffèrent de {d:.3f}° > {TOLERANCE_SYMETRIE_DEG}°"]


# --------------------------------------------------------------------------------- 3
def inclinaison_axe(module, cote: str) -> dict:
    """Axe de la goupille mesuré sur ses sommets ; inclinaisons sur les perpendiculaires aux fûts."""
    k = axe_principal(_piece(module, cote, "axe").maillage.sommets)
    a = axe_principal(_piece(module, cote, "fut_bras").maillage.sommets)
    f = axe_principal(_piece(module, cote, "fut_avant_bras").maillage.sommets)
    rot = [m for m in module.MOUVEMENTS if m.nom == "flexion"][0].axe(cote)
    return {"axe_goupille": k,
            "inclinaison_sur_bras_deg": abs(90.0 - angle_deg(k, a)),
            "inclinaison_sur_avant_bras_deg": abs(90.0 - angle_deg(k, f)),
            "ecart_axe_rotation_deg": min(angle_deg(k, rot), 180.0 - angle_deg(k, rot))}


def _perpendiculaires(k: Vec) -> tuple[Vec, Vec]:
    ref = (0.0, 1.0, 0.0) if abs(k[1]) < 0.9 else (1.0, 0.0, 0.0)
    u1 = unit(cross(k, ref))
    return u1, unit(cross(k, u1))


def _touche(fixes, mobiles, transfo) -> bool:
    return any(collision(transfo(m), f) for m in mobiles for f in fixes)


def _jeu_mesure(fixes, mobiles, transfo_de, borne, precision) -> float | None:
    """Plus grande amplitude sans contact, ou None si libre jusqu'à `borne`."""
    if not _touche(fixes, mobiles, transfo_de(borne)):
        return None
    lo, hi = 0.0, borne
    while hi - lo > precision:
        mi = (lo + hi) / 2
        if _touche(fixes, mobiles, transfo_de(mi)):
            hi = mi
        else:
            lo = mi
    return round(lo, 4)


def degres_de_liberte(fixes, mobiles, centre: Vec, axe: Vec, pose_deg: float = 0.0) -> dict:
    """Mouvements élémentaires des pièces mobiles autour d'un axe donné : libres ou bloqués.

    `fixes` / `mobiles` : maillages des surfaces porteuses. Les mobiles sont d'abord posés à
    `pose_deg` autour de l'axe. Renvoie, pour chaque mouvement, le jeu mesuré (None = libre).
    """
    k = unit(axe)
    u1, u2 = _perpendiculaires(k)
    mob = [m.tourne(k, pose_deg, centre) for m in mobiles]

    def rot(ax):
        return lambda t: (lambda m: m.tourne(ax, t, centre))

    def tr(ax):
        return lambda t: (lambda m: m.translate(scale(ax, t)))
    out = {}
    for nom, transfo, borne, prec in (
            ("rotation autour de l'axe +", rot(k), ROTATION_LIBRE_TEST_DEG, 0.05),
            ("rotation autour de l'axe −", rot(scale(k, -1.0)), ROTATION_LIBRE_TEST_DEG, 0.05),
            ("bascule u1 +", rot(u1), BASCULE_TEST_DEG, 0.01), ("bascule u1 −", rot(scale(u1, -1.0)), BASCULE_TEST_DEG, 0.01),
            ("bascule u2 +", rot(u2), BASCULE_TEST_DEG, 0.01), ("bascule u2 −", rot(scale(u2, -1.0)), BASCULE_TEST_DEG, 0.01),
            ("translation axe +", tr(k), TRANSLATION_TEST_CM, 0.001), ("translation axe −", tr(scale(k, -1.0)), TRANSLATION_TEST_CM, 0.001),
            ("translation u1 +", tr(u1), TRANSLATION_TEST_CM, 0.001), ("translation u1 −", tr(scale(u1, -1.0)), TRANSLATION_TEST_CM, 0.001),
            ("translation u2 +", tr(u2), TRANSLATION_TEST_CM, 0.001), ("translation u2 −", tr(scale(u2, -1.0)), TRANSLATION_TEST_CM, 0.001)):
        out[nom] = _jeu_mesure(fixes, mob, transfo, borne, prec)
    return out


def controle_un_ddl(ddl: dict, incl: dict, beta_attendu: float, alpha_moins_beta_attendu: float) -> list[str]:
    out = []
    for nom, jeu in sorted(ddl.items()):
        libre = jeu is None
        if nom.startswith("rotation autour de l'axe") and not libre:
            out.append(f"{nom} : bloquée à {jeu}° (la charnière ne tourne pas)")
        if not nom.startswith("rotation autour de l'axe") and libre:
            out.append(f"{nom} : libre au-delà du test — plus d'un degré de liberté")
    if incl["ecart_axe_rotation_deg"] > 0.1:
        out.append(f"la goupille est à {incl['ecart_axe_rotation_deg']:.3f}° de l'axe de rotation déclaré")
    if incl["inclinaison_sur_bras_deg"] < 0.5:
        out.append("axe non incliné : perpendiculaire au bras")
    for cle, att in (("inclinaison_sur_bras_deg", beta_attendu), ("inclinaison_sur_avant_bras_deg", alpha_moins_beta_attendu)):
        if abs(incl[cle] - att) > 0.1:
            out.append(f"{cle} mesurée {incl[cle]:.3f}° != {att:.3f}° écrite")
    return out


# --------------------------------------------------------------------------------- 4
def jeux_fonctionnement(module, cote: str, butee_deg: float, pas_deg: float = PAS_JEU_DEG) -> dict:
    """Distances minimales tenon / goupille et tenon / joues, de 0° à la butée de flexion."""
    c = module.centre(cote)
    axe = [m for m in module.MOUVEMENTS if m.nom == "flexion"][0].axe(cote)
    tenon = _piece(module, cote, "tenon").maillage
    paires = {"radial": [_piece(module, cote, "axe").maillage],
              "axial": [_piece(module, cote, "joue_laterale").maillage, _piece(module, cote, "joue_mediale").maillage]}
    angles = [round(i * pas_deg, 6) for i in range(int(butee_deg // pas_deg) + 1)] + [round(butee_deg, 6)]
    out = {"angles_deg": sorted(set(angles))}
    for nom, fixes in paires.items():
        ds, contacts = [], []
        for t in out["angles_deg"]:
            m = tenon.tourne(axe, t, c)
            ds.append(min(distance_min(m, f)[0] for f in fixes))
            if any(collision(m, f) for f in fixes):
                contacts.append(t)
        out[nom] = {"min_cm": round(min(ds), 5), "max_cm": round(max(ds), 5), "collisions_deg": contacts}
    return out


def controle_jeu(jeux: dict, tolerance_constance: float) -> list[str]:
    out = []
    for nom in ("radial", "axial"):
        j = jeux[nom]
        if j["collisions_deg"]:
            out.append(f"jeu {nom} : contact dur à {j['collisions_deg']}°")
        if not j["min_cm"] > 1e-4:
            out.append(f"jeu {nom} nul ({j['min_cm']} cm)")
        if j["max_cm"] - j["min_cm"] > tolerance_constance:
            out.append(f"jeu {nom} non constant : {j['min_cm']}..{j['max_cm']} cm (tolérance {tolerance_constance})")
    return out


# --------------------------------------------------------------------------------- 5
def axe_port(cote: str) -> Vec:
    """Rotation qui écarte l'avant-bras vers l'extérieur dans le plan frontal (vecteur axial)."""
    return (0.0, -1.0, 0.0) if cote == "L" else (0.0, 1.0, 0.0)


def main_en_flexion(module, cote: str, flexion_deg: float, angle_port_deg: float | None = None) -> dict:
    """Centroïde de la main (repère relevé sur hand-open, volume) et centre d'épaule, après la pose :
    bras le long du corps, avant-bras écarté de l'angle de port, puis plié autour de l'axe."""
    if angle_port_deg is None:
        angle_port_deg = module.PARAMS.angle_port_deg
    s = d13.TAILLE_REFERENCE_CM / d13.figurine().hauteur
    P = {p.instance: p for p in d13.placements()}
    main = "hand-open-left" if cote == "L" else "hand-open-right"
    h = scale(P[f"D13_hand.{cote}"].vers_monde(d13.REPERES[main]["centroide"]), s)
    ep = scale(P[f"D13_shoulder.{cote}"].repere_monde("cuvette"), s)
    o = module.centre(cote)
    h = add(appliquer(rotation(axe_port(cote), angle_port_deg), sub(h, o)), o)
    axe = [m for m in module.MOUVEMENTS if m.nom == "flexion"][0].axe(cote)
    h = add(appliquer(rotation(axe, flexion_deg), sub(h, o)), o)
    return {"centroide_main": h, "centre_epaule": ep, "flexion_deg": flexion_deg,
            "en_avant_cm": ep[1] - h[1], "en_dedans_cm": abs(ep[0]) - abs(h[0])}


def controle_main_devant_epaule(m: dict, cote: str) -> list[str]:
    out = []
    if not m["en_avant_cm"] > 0:
        out.append(f"{cote} : main {-m['en_avant_cm']:.2f} cm DERRIÈRE l'épaule (y)")
    if not m["en_dedans_cm"] > 0:
        out.append(f"{cote} : main {-m['en_dedans_cm']:.2f} cm EN DEHORS de l'épaule (|x|)")
    return out


# --------------------------------------------------------------------------------- 6
def controle_jeu_main_hanche(jeux: dict, minimum: float = JEU_MAIN_HANCHE_MIN_CM) -> list[str]:
    """`jeux` = {"L": cm, "R": cm} mesurés dans la scène ; CONTACT (−1) = maillages sécants."""
    out = []
    for c in ("L", "R"):
        v = jeux[c]
        if v is None or v <= CONTACT + 1e-9:
            out.append(f"{c} : contact main / hanche (os contre os)")
        elif v < minimum:
            out.append(f"{c} : jeu main–hanche {v:.2f} cm < {minimum} cm")
    return out


def variante(module, **changements):
    """Le même module avec d'autres paramètres (tests « sans le correctif »)."""
    import types
    p = replace(module.PARAMS, **changements)
    v = types.SimpleNamespace(**{k: getattr(module, k) for k in ("FICHE", "centre")})
    v.PARAMS = p
    v.MOUVEMENTS = module.mouvements(p)
    v.pieces = lambda cote: module.pieces(cote, p)
    return v


# --------------------------------------------------------------------------------- tout
ARTEFACT = "fr3d/articulations/mesures_b3_coude.json"


def parametres_de(module) -> dict:
    from dataclasses import asdict
    out = {k: (round(v, 6) if isinstance(v, float) else v) for k, v in asdict(module.PARAMS).items()}
    for k in ("COUPE_OEIL", "RECOUVREMENT"):
        if hasattr(module, k):
            out[k.lower()] = getattr(module, k)
    return out


def controle_artefact_ossature(artefact: dict, reglages: d13.Reglages = d13.REGLAGES) -> list[str]:
    """Le jeu main–hanche dépend de l'ossature (hauteur de hanche, FR3DV2-4 longueurs) : l'artefact doit avoir
    été mesuré sur les réglages courants, sinon son jeu ne vaut plus."""
    if artefact.get("ossature", {}).get("reglages") != d13.reglages_dict(reglages):
        return [f"artefact {ARTEFACT} périmé : réglages de l'ossature changés (hanche, fémur…), relancer la scène"]
    return []


def _cm(v: float) -> str:
    return "contact" if v <= CONTACT else f"{v:.2f} cm"


def controler(module, flexion_max_deg: float, artefact: dict | None) -> list[tuple[str, list[str], list[str]]]:
    """Les six contrôles. Renvoie [(titre, lignes de mesure, erreurs)] dans l'ordre du ticket.

    `flexion_max_deg` : butée de flexion du module, mesurée par fr3d.checks.amplitudes.
    `artefact` : mesures de la scène Blender (ARTEFACT), ou None s'il manque.
    """
    from fr3d.mesh.primitives import fleche_corde
    p = module.PARAMS
    flex = [x for x in module.MOUVEMENTS if x.nom == "flexion"][0]
    out = []
    ap = {c: angle_de_port(module, c) for c in ("L", "R")}
    out.append(("1. angle de port mesuré sur les fûts, extension complète",
                [f"{c} : {ap[c]['angle_port_deg']:.3f}° (cible {CIBLE_ANGLE_PORT_DEG}° ± {TOLERANCE_ANGLE_PORT_DEG}°)"
                 for c in ("L", "R")], controle_angle_port(ap)))
    d = abs(ap["L"]["angle_port_deg"] - ap["R"]["angle_port_deg"])
    out.append(("2. symétrie du miroir", [f"|L − R| = {d:.4f}° (tolérance {TOLERANCE_SYMETRIE_DEG}°)"],
                controle_symetrie(ap)))

    lignes, err = [], []
    for c in ("L", "R"):
        inc = inclinaison_axe(module, c)
        surf = [_piece(module, c, n).maillage for n in ("axe", "joue_laterale", "joue_mediale")]
        ddl = degres_de_liberte(surf, [_piece(module, c, "tenon").maillage], module.centre(c), flex.axe(c),
                                POSE_TEST_DEG)
        jeu = {g: max((v or 0.0) for k, v in ddl.items() if k.startswith(g))
               for g in ("bascule", "translation axe", "translation u")}
        lignes.append(f"{c} : goupille inclinée de {inc['inclinaison_sur_bras_deg']:.3f}° sur la perpendiculaire au "
                      f"bras, {inc['inclinaison_sur_avant_bras_deg']:.3f}° sur celle de l'avant-bras, à "
                      f"{inc['ecart_axe_rotation_deg']:.3f}° de l'axe de rotation")
        lignes.append(f"{c} : rotation autour de l'axe libre (±{ROTATION_LIBRE_TEST_DEG}° autour de {POSE_TEST_DEG}°) ; "
                      f"bloqués au jeu près : bascules {jeu['bascule']:.2f}°, translation axiale "
                      f"{jeu['translation axe']:.4f} cm, radiale {jeu['translation u']:.4f} cm")
        err += [f"{c} : {e}" for e in controle_un_ddl(ddl, inc, p.beta_deg, p.angle_port_deg - p.beta_deg)]
    out.append(("3. un seul degré de liberté, axe incliné mesuré sur la goupille", lignes, err))

    tol = 2 * (fleche_corde(p.rayon_axe + p.jeu_radial, p.segments) + fleche_corde(p.rayon_axe, p.segments)) + 1e-4
    lignes, err = [], []
    for c in ("L", "R"):
        j = jeux_fonctionnement(module, c, flexion_max_deg)
        lignes.append(f"{c} : radial {j['radial']['min_cm']}..{j['radial']['max_cm']} cm, axial "
                      f"{j['axial']['min_cm']}..{j['axial']['max_cm']} cm, de 0° à {flexion_max_deg}° "
                      f"tous les {PAS_JEU_DEG:.0f}° (constance à {tol:.4f} cm)")
        err += [f"{c} : {e}" for e in controle_jeu(j, tol)]
    out.append(("4. jeu de fonctionnement constant, jamais nul", lignes, err))

    lignes, err = [], []
    for c in ("L", "R"):
        mm = main_en_flexion(module, c, flexion_max_deg)
        lignes.append(f"{c} (module seul, butée {flexion_max_deg}°) : main {mm['en_avant_cm']:.2f} cm devant "
                      f"l'épaule, {mm['en_dedans_cm']:.2f} cm en dedans")
        err += controle_main_devant_epaule(mm, c)
    if artefact is None:
        err.append(f"artefact de scène absent ({ARTEFACT}) : lancer fr3d/blender/scene_coude.py")
    else:
        if artefact.get("parametres") != parametres_de(module):
            err.append(f"artefact {ARTEFACT} périmé : paramètres du module changés, relancer la scène")
        err += controle_artefact_ossature(artefact)
        for c in ("L", "R"):
            fm = artefact["flexion_max"][c]
            lignes.append(f"{c} (scène, première butée à {fm['flexion_deg']}° : {fm['premier_contact']}) : main "
                          f"{fm['en_avant_cm']:.2f} cm devant, {fm['en_dedans_cm']:.2f} cm en dedans")
            err += controle_main_devant_epaule(fm, c)
    out.append(("5. flexion maximale : la main devant l'épaule", lignes, err))

    if artefact is None:
        out.append(("6. jeu main–hanche os contre os", [], ["artefact de scène absent"]))
    else:
        jm = artefact["jeu_main_hanche"]["coude"]
        j = {c: jm[c]["jeu_main_hanche_cm"] for c in ("L", "R")}
        out.append(("6. jeu main–hanche os contre os, bras le long du corps",
                    [f"{c} : {_cm(j[c])} (cible ≥ {JEU_MAIN_HANCHE_MIN_CM} cm ; plus proche : "
                     f"{jm[c]['piece_la_plus_proche']})" for c in ("L", "R")], controle_jeu_main_hanche(j)))
    return out
