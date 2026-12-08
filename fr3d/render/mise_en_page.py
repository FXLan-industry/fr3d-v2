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
- un cercle désigne une articulation : son rayon ne dépasse pas 1,6 × le rayon nominal (`rayon_ref`) ;
- un trait de renvoi reste court et direct : pas plus long que la moitié de la distance entre le cercle (ou le
  point) qu'il désigne et le bord du cadre, mesurée dans sa direction ; et il ne traverse aucun polygone du corps
  relevé (tronc, cuisses : enveloppes convexes projetées des pièces de l'ossature) ;
- si le script de rendu a relevé l'enveloppe de la figure (`enveloppe`, FR3DV2-4 étape 4) : aucune boîte
  d'annotation (texte, plaque) sur la figure projetée ni à moins de la marge de garde (silhouette comprise).
"""
from __future__ import annotations

import math

FACTEUR_RAYON_MAX = 1.6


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
    env = page.get("enveloppe")
    if env is not None:
        err += env["boites_sur_figure"]
    return err + controler_cercles(page) + controler_traits(page) + controler_encarts(page)


SEUIL_PX_WEB = 12.0   # sur le -web.jpg de 1 600 px : en dessous, une pièce ne se lit pas sur un téléphone


def controler_encarts(page: dict) -> list[str]:
    """Encarts (FR3DV2-4 étape 6) : une copie agrandie d'une zone (le pied) posée dans la marge grise, à échelle fixe.
    Chaque encart : dans le cadre ; hors de la figure (garde comprise, relevé sur le masque d'AVANT l'encart) ; sa plus
    petite pièce à lire (le diamètre des phalanges) au-delà de SEUIL_PX_WEB px dans l'image -web."""
    err = []
    w, h = page["largeur_px"], page["hauteur_px"]
    for e in page.get("encarts", []):
        b = e["boite"]
        nom = f"encart « {e.get('nom', '?')} » ×{e.get('facteur')}"
        if b[0] < 0 or b[1] < 0 or b[2] > w or b[3] > h:
            err.append(f"{nom} sort du cadre ({w} x {h}) : {[round(v) for v in b]}")
        if e.get("sur_figure"):
            err.append(f"{nom} : sur la figure (ou à moins de la garde) — il doit rester dans la marge grise")
        # étape 7 (mains) : la pièce la plus fine se nomme (`piece_fine`, `piece_fine_px_web`) ; étape 6 : les orteils
        piece = e.get("piece_fine", "orteils")
        px = e.get("piece_fine_px_web", e.get("orteils_px_web", 0.0))
        if not px > SEUIL_PX_WEB:
            err.append(f"{nom} : {piece} {px} px dans l'image -web, pas au-delà de {SEUIL_PX_WEB} px")
    return err


def controler_temoins(page: dict) -> list[str]:
    """Planche de repos du bras (FR3DV2-4 étape 8, passe 9) : le cercle entoure l'espace dont l'étiquette donne la
    valeur. Chaque relevé de `temoins` ({cercle: indice, points: les deux points témoins de la distance mesurée,
    projetés}) doit avoir ses deux points dans le disque de son cercle. Une page qui déclare des témoins sans cercle,
    ou un cercle de rôle « espace bras-corps » sans témoins, est une erreur."""
    err = []
    cercles = page["cercles"]
    vus = set()
    for t in page.get("temoins", []):
        i = t["cercle"]
        if not 0 <= i < len(cercles):
            err.append(f"témoins {t.get('corps')} {t.get('cote')} : cercle #{i} absent")
            continue
        vus.add(i)
        c = cercles[i]
        for p in t["points"]:
            d = math.dist(p, c["centre"])
            if d > c["rayon"]:
                err.append(f"témoins {t.get('corps')} {t.get('cote')} : point ({p[0]:.0f}, {p[1]:.0f}) à {d:.0f} px du "
                           f"centre du cercle #{i}, hors du rayon {c['rayon']:.0f} px : le cercle n'entoure pas l'espace "
                           "mesuré")
    for i, c in enumerate(cercles):
        if c.get("role") == "espace bras-corps" and i not in vus:
            err.append(f"cercle #{i} (espace bras-corps) sans témoins relevés")
    return err


def boites_sur_figure(page: dict, occupe, garde: float) -> list[str]:
    """Boîtes (textes, plaques) qui touchent la figure projetée, garde comprise. `occupe(boite, marge)` : le
    masque de la figure (fr3d.render.etiquettes.Masque.occupe), rendu au même passage que la planche."""
    out = []
    for t in page["textes"]:
        if occupe(t["boite"], garde):
            out.append(f"texte « {t['texte'].replace(chr(10), ' / ')} » à moins de {garde:.0f} px de la figure")
    for p in page["plaques"]:
        if occupe(p, garde):
            out.append(f"plaque {[round(v) for v in p]} à moins de {garde:.0f} px de la figure")
    return out


def controler_cercles(page: dict) -> list[str]:
    """Aucun cercle au-delà de 1,6 × le rayon nominal : un cercle plus grand entoure le corps, plus l'articulation."""
    ref = page.get("rayon_ref")
    if ref is None:
        return ["rayon nominal des cercles (rayon_ref) non relevé"]
    return [f"cercle #{i} ({c['centre'][0]:.0f}, {c['centre'][1]:.0f}) : rayon {c['rayon']:.0f} px > "
            f"{FACTEUR_RAYON_MAX} × {ref:.0f} = {FACTEUR_RAYON_MAX * ref:.0f} px"
            for i, c in enumerate(page["cercles"]) if c["rayon"] > FACTEUR_RAYON_MAX * ref + 1e-6]


def distance_au_cadre(centre, direction, w, h) -> float:
    """Distance du centre au bord du cadre, le long de la direction (vecteur non nul)."""
    dx, dy = direction
    t = math.inf
    if dx > 0:
        t = min(t, (w - centre[0]) / dx)
    elif dx < 0:
        t = min(t, -centre[0] / dx)
    if dy > 0:
        t = min(t, (h - centre[1]) / dy)
    elif dy < 0:
        t = min(t, -centre[1] / dy)
    return t * math.hypot(dx, dy)


def longueur_max_trait(centre, rayon, de, w, h) -> float:
    """Moitié de la distance entre le bord du cercle et le bord du cadre, dans la direction du libellé."""
    d = (de[0] - centre[0], de[1] - centre[1])
    if d == (0, 0):
        return 0.0
    n = math.hypot(*d)
    return (distance_au_cadre(centre, (d[0] / n, d[1] / n), w, h) - rayon) / 2


def dans_polygone(p, poly) -> bool:
    """Point à l'intérieur d'un polygone simple (lancer de rayon, règle pair-impair ; robuste aux sommets presque
    alignés que l'arrondi des coordonnées produit sur une enveloppe convexe)."""
    x, y = p
    dedans = False
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            dedans = not dedans
    return dedans


def segment_traverse(a, b, poly) -> bool:
    """Le segment [a, b] passe-t-il par l'intérieur du polygone ? (une extrémité dedans, ou un bord coupé)"""
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    if max(a[0], b[0]) < min(xs) or min(a[0], b[0]) > max(xs) or max(a[1], b[1]) < min(ys) or min(a[1], b[1]) > max(ys):
        return False
    if dans_polygone(a, poly) or dans_polygone(b, poly):
        return True

    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    n = len(poly)
    for i in range(n):
        c, d = poly[i], poly[(i + 1) % n]
        if o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0:
            return True
    return False


def controler_traits(page: dict) -> list[str]:
    """Traits de renvoi courts (≤ moitié de la distance cercle → bord du cadre) et qui ne traversent pas le corps."""
    err = []
    w, h = page["largeur_px"], page["hauteur_px"]
    if "traits" not in page or "polygones" not in page:
        return ["traits de renvoi ou polygones du corps non relevés"]
    for t in page["traits"]:
        if t["rayon"] <= 0:  # flèche vers une pièce : le cercle d'articulation qui la contient tient lieu de cible
            autour = [c for c in page["cercles"] if math.dist(c["centre"], t["a"]) < c["rayon"]]
            if autour:
                c = min(autour, key=lambda c: math.dist(c["centre"], t["a"]))
                t = dict(t, centre=c["centre"], rayon=c["rayon"])
        de, a = hors_disque(t["de"], t["a"], t["centre"], t["rayon"])
        nom = t["texte"].replace("\n", " ")
        lg = math.dist(de, a)
        mx = longueur_max_trait(t["centre"], t["rayon"], t["de"], w, h)
        if lg > mx + 0.5:
            err.append(f"trait de « {nom} » : {lg:.0f} px > {mx:.0f} px (moitié de la distance cercle → bord "
                       f"du cadre)")
        for p in page["polygones"]:
            if lg > 0 and segment_traverse(de, a, p["points"]):
                err.append(f"trait de « {nom} » traverse {p['nom']}")
    return err


def hors_disque(de, a, centre, rayon):
    """Partie du trait [de, a] située hors du disque (centre, rayon) qu'il désigne : à l'intérieur du cercle
    d'articulation, le trait est la pointe d'une flèche vers une pièce, pas un renvoi qui barre le corps."""
    if rayon <= 0 or math.dist(de, centre) <= rayon:
        return de, (a if rayon <= 0 else de)
    if math.dist(a, centre) >= rayon:
        return de, a
    dx, dy = a[0] - de[0], a[1] - de[1]
    fx, fy = de[0] - centre[0], de[1] - centre[1]
    A, B, C = dx * dx + dy * dy, 2 * (fx * dx + fy * dy), fx * fx + fy * fy - rayon * rayon
    t = (-B - math.sqrt(max(0.0, B * B - 4 * A * C))) / (2 * A)
    return de, (de[0] + t * dx, de[1] + t * dy)


def enveloppe_convexe(points) -> list:
    """Enveloppe convexe (chaîne monotone d'Andrew), sens trigonométrique, sans points alignés."""
    pts = sorted(set((float(x), float(y)) for x, y in points))
    if len(pts) < 3:
        return pts

    def croix(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    bas, haut = [], []
    for p in pts:
        while len(bas) >= 2 and croix(bas[-2], bas[-1], p) <= 0:
            bas.pop()
        bas.append(p)
    for p in reversed(pts):
        while len(haut) >= 2 and croix(haut[-2], haut[-1], p) <= 0:
            haut.pop()
        haut.append(p)
    return bas[:-1] + haut[:-1]
