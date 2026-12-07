"""Contrôle de la mise en page d'une planche, en Python pur (sans Blender).

Le script de rendu relève, au fil du dessin (`Calque2D`, fr3d/blender/rendu_exploration.py), chaque cercle
d'articulation (centre, rayon extérieur, pixels de l'image maître), la boîte englobante des glyphes de chaque
texte et chaque plaque opaque (fond blanc d'un libellé). Il les écrit dans `mise_en_page.json`, à côté des PNG.

Règles (FR3DV2-4, retour de Tony du 2026-12-07 : « un texte avec un fond blanc écrit par-dessus ») :
- un cercle d'articulation reste vide : aucune boîte de texte, aucune plaque n'intersecte son disque
  (marge 0 : toucher le disque compte) ;
- aucune boîte n'en chevauche une autre (texte contre texte, plaque contre plaque ; un texte sur sa propre
  plaque est la règle, pas un chevauchement) ;
- tout tient dans le cadre ;
- si le script de rendu a relevé l'enveloppe du modèle (`enveloppe`, FR3DV2-4 étape 4, docs/PUBLIER.md §3bis) :
  aucune boîte sur la figure ni à moins de la garde, aucun trait posé sur le tronc, le bassin ou les cuisses ;
  et (`r_cercle_px`) aucun cercle de rayon supérieur à PLAFOND_RAYON x R_CERCLE.
"""
from __future__ import annotations


def coupe_disque(boite, centre, rayon) -> bool:
    """La boîte (x0, y0, x1, y1) intersecte-t-elle le disque fermé (centre, rayon) ?"""
    x0, y0, x1, y1 = boite
    qx = min(max(centre[0], x0), x1)
    qy = min(max(centre[1], y0), y1)
    return (qx - centre[0]) ** 2 + (qy - centre[1]) ** 2 <= rayon ** 2


def chevauche(a, b) -> bool:
    """Intérieurs des deux boîtes sécants (des boîtes qui se touchent par un bord ne se chevauchent pas)."""
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


PLAFOND_RAYON = 1.6       # rayon d'un cercle d'articulation <= 1,6 x R_CERCLE de la planche (`r_cercle_px`)


def boites_sur_figure(page: dict, occupe, garde: float) -> list[str]:
    """Boîtes (textes, plaques) qui touchent l'enveloppe projetée du modèle, garde comprise. `occupe(boite,
    marge)` : le masque de la figure (fr3d.render.etiquettes.Masque.occupe)."""
    out = []
    for t in page["textes"]:
        if occupe(t["boite"], garde):
            out.append(f"texte « {t['texte'].replace(chr(10), ' / ')} » à moins de {garde:.0f} px de la figure")
    for p in page["plaques"]:
        if occupe(p, garde):
            out.append(f"plaque {[round(v) for v in p]} à moins de {garde:.0f} px de la figure")
    return out


def trait_sur_figure_px(a, b, occupe, retrait: float, pas: float = 4.0) -> float:
    """Longueur (px) du trait [a, b] posée sur la figure, hors des `retrait` derniers px avant b (le bord du
    cercle, qui entoure une articulation posée sur la figure)."""
    L = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
    utile = L - retrait
    if utile <= 0:
        return 0.0
    n = max(1, int(utile // pas))
    tot = 0.0
    for k in range(n):
        t = (k + 0.5) * utile / n / L
        x, y = a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
        if occupe((x - 0.5, y - 0.5, x + 0.5, y + 0.5)):
            tot += utile / n
    return tot


def controler(page: dict) -> list[str]:
    """Erreurs de mise en page d'une planche (liste vide = conforme).

    Si la page porte les relevés d'enveloppe (`enveloppe` : écrits par le script de rendu avec le masque de la
    figure), ils sont contrôlés aussi : aucune boîte sur la figure ni à moins de la garde, aucun trait posé sur
    la figure (hors des derniers px avant le cercle), aucun cercle plus grand que PLAFOND_RAYON x R_CERCLE."""
    err = []
    env = page.get("enveloppe")
    if env is not None:
        err += env["boites_sur_figure"]
        err += [f"trait « {t['cle']} » posé sur la figure sur {t['px_sur_figure']:.0f} px" for t in env["traits"]
                if t["px_sur_figure"] > 0]
    if page.get("r_cercle_px"):
        for c in page["cercles"]:
            if c["rayon"] > PLAFOND_RAYON * page["r_cercle_px"] + 0.5:
                err.append(f"cercle {c.get('role', '')} ({c['centre'][0]:.0f}, {c['centre'][1]:.0f}) de rayon "
                           f"{c['rayon']:.0f} px > {PLAFOND_RAYON} x {page['r_cercle_px']} px")
    textes = [(t["texte"].replace("\n", " / "), t["boite"]) for t in page["textes"]]
    plaques = [(f"plaque {[round(v) for v in p]}", p) for p in page["plaques"]]
    for i, c in enumerate(page["cercles"]):
        nom = f"cercle {c.get('role', '')} #{i} ({c['centre'][0]:.0f}, {c['centre'][1]:.0f}) r {c['rayon']:.0f}"
        for t, b in textes:
            if coupe_disque(b, c["centre"], c["rayon"]):
                err.append(f"texte « {t} » sur le {nom}")
        for t, b in plaques:
            if coupe_disque(b, c["centre"], c["rayon"]):
                err.append(f"{t} (fond opaque) sur le {nom}")
    for groupe in (textes, plaques):
        for i, (ta, a) in enumerate(groupe):
            for tb, b in groupe[:i]:
                if chevauche(a, b):
                    err.append(f"« {ta} » chevauche « {tb} »")
    w, h = page["largeur_px"], page["hauteur_px"]
    for t, b in textes + plaques:
        if b[0] < 0 or b[1] < 0 or b[2] > w or b[3] > h:
            err.append(f"« {t} » sort du cadre ({w} x {h}) : {[round(v) for v in b]}")
    return err
