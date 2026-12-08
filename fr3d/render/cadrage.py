"""Cadre des planches calculé sur l'OSSATURE, jamais sur une pièce provisoire (FR3DV2-4 étape 8, PR C) — Python pur.

Pourquoi : jusqu'à la passe 9, chaque caméra de planche encadrait les sommets des pièces de Dummy 13 montées
(`fr3d_source_ossature`). Quand la main de Dummy 13 est partie (PR B), le cadre de l'épaule est passé de 447,4 à
377,2 cm sans que rien ne le signale, et il a fallu l'élargir de 25 % à la main pour tenir la garde de 12 px. Le jour
où FR3DV2-16 remplace le bassin, la cuisse et le tibia, tous les cadres se replieraient de même.

Règle (`REGLE`, écrite AVANT la mesure, docs/FR3DV2-4-etape8-pr-c.md § 5) :

1. **Points du cadre** : les points de l'ossature du projet, et eux seuls — les sommets posés des pièces des modules
   (`FR2_*` : A1, A4, B2 à B5, C1 à C4) et les extrémités posées des os du squelette (`FR2_os_*`, fr3d/squelette.py :
   la queue de l'os `tete` est le sommet du crâne, 160,00 cm). Un point dont la source est une pièce provisoire
   (préfixe `PROVISOIRES` : Dummy 13) est REFUSÉ ;
2. **Échelle** : l'étendue des points dans le plan de l'image, majorée d'une enveloppe horizontale `ENVELOPPE_CM` de
   chaque côté (les pièces autour des os : thorax, cuisses, tête), puis d'une marge relative `MARGE_RELATIVE` de chaque
   côté ; en hauteur, le corps tient dans la bande laissée libre par le titre (`RESERVE_HAUT_PX`) et la légende
   (`RESERVE_BAS_PX`) ;
3. **Marge minimale, mesurée** : sur l'image, la figure rendue (TOUTES les pièces, provisoires comprises : masque de
   rendu) est à au moins `MARGE_MIN_PX` px du bord de l'image maître. C'est ce qui garantit que l'enveloppe suffit : si
   une pièce provisoire déborde du cadre de l'ossature, la planche est refusée, au lieu d'être recadrée sur elle.

Contrôle (`controler_camera`) : une caméra de planche publiée après la passe 9 porte son bloc `cadre` (source
`ossature`, points nommés, aucune pièce provisoire, marge mesurée >= `MARGE_MIN_PX`) ; sinon le build échoue. Les
planches des passes 1 à 9 (et FR3DV2-15) sont publiées et gelées : leur cadre (pièces de Dummy 13) est écrit
« historique », jamais re-rendu (`PASSES_HISTORIQUES`).
"""
from __future__ import annotations

import math

PROVISOIRES = ("D13_",)        # pièces de Dummy 13 : provisoires (FR3DV2-16 les remplacera)
SOURCE = "ossature"
ENVELOPPE_CM = 14.0            # majoration horizontale de chaque côté (pièces autour des os), vérifiée par MARGE_MIN_PX
MARGE_RELATIVE = 0.04          # de chaque côté, en fraction de l'étendue majorée
MARGE_MIN_PX = 40              # figure rendue -> bord de l'image maître, mesurée sur le masque de rendu
RESERVE_HAUT_PX = 110          # bande du titre (image maître)
RESERVE_BAS_PX = 190           # bande de la légende (quatre lignes)
REGLE = (f"points = sommets posés des pièces FR2_* + extrémités posées des os FR2_os_* (aucune pièce "
         f"{'/'.join(PROVISOIRES)}) ; échelle = étendue + {ENVELOPPE_CM:g} cm de chaque côté (horizontal), + "
         f"{MARGE_RELATIVE:.0%} de chaque côté ; corps dans la bande libre (titre {RESERVE_HAUT_PX} px, légende "
         f"{RESERVE_BAS_PX} px) ; figure rendue (toutes pièces) à >= {MARGE_MIN_PX} px du bord, mesurée sur le masque")

# Passes publiées avant la PR C : cadre sur les pièces de Dummy 13, planches gelées (pas de re-rendu, PUBLIER § 1).
PASSES_HISTORIQUES = ("FR3DV2-15-passe-1", "FR3DV2-15-passe-2", "FR3DV2-15-passe-3") + tuple(
    f"FR3DV2-4-passe-{n}" for n in range(1, 10))


def provisoire(nom: str) -> bool:
    return nom.startswith(PROVISOIRES)


def _unit(v):
    n = math.sqrt(sum(x * x for x in v))
    return tuple(x / n for x in v)


def axes_image(d) -> tuple:
    """(droite, haut) de l'image d'une caméra qui regarde `d`, haut au plus près de +Z (règle des caméras de planche)."""
    f = _unit(d)
    r = _unit((f[1], -f[0], 0.0))          # f × z
    u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    return r, u


def cadre(points: dict, d, resolution: tuple) -> dict:
    """Le cadre d'une caméra orthographique qui regarde `d`, depuis `points` = {source: [(x, y, z), …]} (source = nom de
    la pièce FR2_* ou de l'os FR2_os_*). Lève ValueError si une source est provisoire : le cadre ne peut pas en
    dépendre. Renvoie le bloc `cadre` que l'artefact écrit (échelle, centre monde, étendue, sources)."""
    sources = sorted(points)
    refus = [s for s in sources if provisoire(s)]
    if refus:
        raise ValueError(f"cadre calculé sur des pièces provisoires : {refus[:5]}")
    if not sources:
        raise ValueError("cadre sans point d'ossature")
    r, u = axes_image(d)
    us, vs, cs = [], [], []
    for s in sources:
        for p in points[s]:
            us.append(sum(p[i] * r[i] for i in range(3)))
            vs.append(sum(p[i] * u[i] for i in range(3)))
            cs.append(p)
    w_px, h_px = resolution
    largeur = (max(us) - min(us) + 2 * ENVELOPPE_CM) * (1 + 2 * MARGE_RELATIVE)
    hauteur = (max(vs) - min(vs)) * (1 + 2 * MARGE_RELATIVE)
    k = max(largeur / w_px, hauteur / (h_px - RESERVE_HAUT_PX - RESERVE_BAS_PX))   # cm par pixel
    echelle = k * max(w_px, h_px)   # ortho_scale de Blender (ajustement AUTO) : la plus grande dimension de l'image
    uc = (max(us) + min(us)) / 2
    vc = (max(vs) + min(vs)) / 2 + (RESERVE_BAS_PX - RESERVE_HAUT_PX) * k / 2   # corps centré dans la bande libre
    # centre monde : composante sur (droite, haut) ; la profondeur suit la moyenne des points (sans effet en ortho)
    pm = [sum(c[i] for c in cs) / len(cs) for i in range(3)]
    f = _unit(d)
    prof = sum(pm[i] * f[i] for i in range(3))
    centre = [uc * r[i] + vc * u[i] + prof * f[i] for i in range(3)]
    return {"source": SOURCE, "regle": REGLE, "echelle_cm": round(echelle, 3), "centre": [round(x, 4) for x in centre],
            "etendue_cm": [round(max(us) - min(us), 3), round(max(vs) - min(vs), 3)],
            "points": len(cs), "sources": len(sources),
            "familles": sorted({s.split(".")[0].rsplit("_", 1)[0] if s.startswith("FR2_os_") else
                                "_".join(s.split("_")[:3]) for s in sources}),
            "pieces_provisoires": refus}


# ------------------------------------------------------------------------- scènes vivantes (passe du pied)
# Les cinq scènes vivantes (scene_colonne_cou, scene_epaule_poignet, scene_jambes, scene_orteils, scene_mains) cadraient
# leurs planches sur les sommets de TOUTES les pièces montées, celles de Dummy 13 comprises (dette de la PR C, § 10).
# Depuis la passe du pied, elles gardent leur composition (plusieurs corps côte à côte, part de hauteur, marge de
# largeur : leurs constantes ne changent pas) mais les POINTS du cadre viennent de l'ossature seule :
#   - les sommets posés des pièces des modules (`FR2_*`) : l'enveloppe des os construits ;
#   - des points nommés : le sommet du crâne posé (queue de l'os `tete`, 160,00 cm au repos), seul repère de la
#     hauteur qui ne soit pas porté par une pièce, et ce que la scène désigne (articulation visée, repère de mesure).
# Une source `D13_*` est refusée (ValueError). Les pièces provisoires n'entrent que dans le CONTRÔLE de débord
# (`debord`) : une pièce de Dummy 13 qui sortirait de l'image fait échouer la scène, elle ne recadre jamais.
REGLE_SCENE = ("points = sommets posés des pièces FR2_* + points nommés (sommet du crâne posé, repères de la scène), "
               f"aucune pièce {'/'.join(PROVISOIRES)} ; échelle = max(marge_largeur × étendue horizontale, hauteur / "
               "part_corps × largeur/hauteur de l'image) ; centre = milieu de l'étendue, relevé de 1 % de la hauteur ; "
               "constantes de composition de chaque scène inchangées ; débord des pièces provisoires contrôlé, jamais "
               "cadré")


def cadre_scene(points: dict, d, resolution: tuple, part_corps: float, marge_largeur: float) -> dict:
    """Le cadre d'une caméra de scène vivante, calculé sur l'ossature : `points` = {source: [(x, y, z), …]}, source =
    nom d'une pièce FR2_* ou d'un point nommé (« crane:… », « repere:… »). Même composition que les caméras historiques
    des scènes (part de hauteur `part_corps`, marge de largeur `marge_largeur`), mais aucune source provisoire."""
    sources = sorted(points)
    refus = [s for s in sources if provisoire(s) or provisoire(s.split(":", 1)[-1])]
    if refus:
        raise ValueError(f"cadre calculé sur des pièces provisoires : {refus[:5]}")
    if not sources:
        raise ValueError("cadre sans point d'ossature")
    r, _ = axes_image(d)
    us, zs = [], []
    for s in sources:
        for p in points[s]:
            us.append(sum(p[i] * r[i] for i in range(3)))
            zs.append(p[2])
    w, h = max(us) - min(us), max(zs) - min(zs)
    ratio = resolution[0] / resolution[1]
    echelle = max(marge_largeur * w, h / part_corps * ratio)
    uc = (min(us) + max(us)) / 2
    zc = (min(zs) + max(zs)) / 2 + 0.01 * h
    centre = [uc * r[i] + (zc if i == 2 else 0.0) for i in range(3)]
    nommes = sorted(s for s in sources if ":" in s)
    return {"source": SOURCE, "regle": REGLE_SCENE, "composition": {"part_corps": part_corps,
                                                                     "marge_largeur": marge_largeur},
            "echelle_cm": round(echelle, 3), "centre": [round(x, 4) for x in centre],
            "etendue_cm": [round(w, 3), round(h, 3)], "points": len(us), "sources": len(sources),
            "points_nommes": nommes,
            "familles": sorted({"_".join(s.split("_")[:3]) for s in sources if ":" not in s}),
            "pieces_provisoires": []}


def debord(cadre_: dict, d, resolution: tuple, objets: dict) -> dict:
    """Contrôle (pas un calcul de cadre) : la plus petite marge, en cm du plan des corps et en px de l'image maître,
    entre un sommet de N'IMPORTE QUELLE pièce montée (Dummy 13 comprise) et le bord de l'image ; négative = la pièce
    sort de l'image. `objets` = {nom: [(x, y, z), …]}."""
    r, _ = axes_image(d)
    w_px, h_px = resolution
    k = cadre_["echelle_cm"] / max(w_px, h_px)           # cm par px
    demi_l, demi_h = w_px * k / 2, h_px * k / 2
    c = cadre_["centre"]
    uc = sum(c[i] * r[i] for i in range(3))
    zc = c[2]
    pire = None
    for nom in sorted(objets):
        for p in objets[nom]:
            u = sum(p[i] * r[i] for i in range(3)) - uc
            z = p[2] - zc
            m = min(demi_l - abs(u), demi_h - abs(z))
            if pire is None or m < pire[0]:
                pire = (m, nom)
    return {"marge_min_cm": round(pire[0], 3), "marge_min_px": round(pire[0] / k, 1), "objet": pire[1],
            "provisoire": provisoire(pire[1])}


def marge_figure_px(occupe, echelle: float) -> dict:
    """Marge (px de l'image maître) entre la figure rendue et chaque bord de l'image. `occupe` : masque (lignes du haut
    en bas, booléens) rendu à une résolution réduite ; `echelle` = px maître par px de masque."""
    h = len(occupe)
    w = len(occupe[0]) if h else 0
    lignes = [i for i in range(h) if any(occupe[i])]
    cols = [j for j in range(w) if any(occupe[i][j] for i in lignes)]
    if not lignes:
        return {"gauche": None, "droite": None, "haut": None, "bas": None, "min": None}
    m = {"gauche": cols[0] * echelle, "droite": (w - 1 - cols[-1]) * echelle,
         "haut": lignes[0] * echelle, "bas": (h - 1 - lignes[-1]) * echelle}
    m = {k: round(v, 1) for k, v in m.items()}
    m["min"] = min(m.values())
    return m


def controler_camera(nom: str, cam: dict | None) -> list[str]:
    """Erreurs d'une caméra de planche publiée après la passe 9 : cadre absent, pas calculé sur l'ossature, dépendant
    d'une pièce provisoire, ou figure à moins de MARGE_MIN_PX du bord."""
    if cam is None:
        return [f"{nom} : caméra introuvable"]
    c = cam.get("cadre")
    if not c:
        return [f"{nom} : aucun bloc « cadre » : le cadre n'est pas calculé sur l'ossature (pièces de Dummy 13 ?)"]
    err = []
    if c.get("source") != SOURCE:
        err.append(f"{nom} : cadre calculé sur « {c.get('source')} », pas sur l'ossature")
    if c.get("pieces_provisoires"):
        err.append(f"{nom} : le cadre dépend de pièces provisoires {c['pieces_provisoires'][:5]}")
    if any(f.startswith(PROVISOIRES) for f in c.get("familles", [])):
        err.append(f"{nom} : le cadre cite une famille de pièces provisoire")
    if abs(cam.get("ortho_scale_cm", -1) - c.get("echelle_cm", -2)) > 1e-3:
        err.append(f"{nom} : échelle de la caméra {cam.get('ortho_scale_cm')} ≠ cadre {c.get('echelle_cm')} (recadrée à "
                   "la main ?)")
    m = (c.get("marge_figure_px") or {}).get("min")
    if m is None:
        err.append(f"{nom} : marge de la figure au bord non mesurée")
    elif m < MARGE_MIN_PX:
        err.append(f"{nom} : figure à {m} px du bord (< {MARGE_MIN_PX} px) : l'enveloppe de l'ossature ne suffit pas")
    return err
