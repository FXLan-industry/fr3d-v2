"""Contrôle de la mise en page d'une planche, en Python pur (sans Blender).

Le script de rendu relève, au fil du dessin (`Calque2D`, fr3d/blender/rendu_exploration.py), chaque cercle
d'articulation (centre, rayon extérieur, pixels de l'image maître), la boîte englobante des glyphes de chaque
texte et chaque plaque opaque (fond blanc d'un libellé). Il les écrit dans `mise_en_page.json`, à côté des PNG.

Règles (FR3DV2-4, retour de Tony du 2026-12-07 : « un texte avec un fond blanc écrit par-dessus ») :
- un cercle d'articulation reste vide : aucune boîte de texte, aucune plaque n'intersecte son disque
  (marge 0 : toucher le disque compte) ;
- aucune boîte n'en chevauche une autre (texte contre texte, plaque contre plaque ; un texte sur sa propre
  plaque est la règle, pas un chevauchement) ;
- tout tient dans le cadre.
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


def controler(page: dict) -> list[str]:
    """Erreurs de mise en page d'une planche (liste vide = conforme)."""
    err = []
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
