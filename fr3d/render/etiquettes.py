"""Étiquettes de planche : placer des libellés dans les marges, reliés à leur point — en Python pur.

Le script Blender projette les points (pixels de l'image, origine en haut à gauche) et mesure la
largeur réelle de chaque texte ; ce module décide où va chaque libellé. Règles :

- un libellé ne recouvre jamais un point (articulation) : il va dans la marge, à gauche ou à
  droite de la figure, et un trait le relie à son point ;
- deux libellés d'une même marge ne se chevauchent pas ;
- tout échec est bruyant (`EtiquetageImpossible`) : une planche illisible n'est pas rendue.

`placer` range les libellés en colonnes dans les marges de la figure ; `placer_autour` les pose librement
autour de leur cible (cercle d'articulation), hors des cercles, hors de la silhouette (`Masque`) et des
autres libellés, avec un trait qui s'arrête au bord du cercle.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


class EtiquetageImpossible(ValueError):
    pass


@dataclass(frozen=True)
class Etiquette:
    cle: str
    texte: str
    point: tuple          # (x, y) pixels
    cote: str             # "gauche" | "droite" (marge de l'image)
    boite: tuple          # (x0, y0, x1, y1) pixels
    trait: tuple          # ((x, y), (x, y)) du bord du libellé vers le point


def placer(points: list[dict], largeur_img: int, hauteur_img: int, figure_x: tuple, hauteur_ligne: float,
           ecart_marge: float = 30.0, rayon_point: float = 8.0, autres_points=()) -> list[Etiquette]:
    """points : [{"cle", "texte", "x", "y", "largeur", "cote" (facultatif)}].

    `figure_x` = (x min, x max) occupés par la figure : les libellés vont au-delà, à `ecart_marge`.
    `autres_points` : points à ne pas recouvrir, en plus de ceux qu'on étiquette.
    """
    milieu = (figure_x[0] + figure_x[1]) / 2

    def haut(p):  # hauteur de la boîte d'un libellé (une ou plusieurs lignes)
        return hauteur_ligne * (1 + 1.25 * (p.get("lignes", 1) - 1)) + 10
    out = []
    for cote in ("gauche", "droite"):
        grp = sorted((p for p in points if p.get("cote", "gauche" if p["x"] < milieu else "droite") == cote),
                     key=lambda p: (p["y"], p["cle"]))
        ys = []
        for i, p in enumerate(grp):
            mini = ys[-1] + (haut(grp[i - 1]) + haut(p)) / 2 + 8 if ys else p["y"]
            ys.append(max(p["y"], mini))
        # si la colonne déborde en bas, on remonte tout le bloc
        if ys and ys[-1] + haut(grp[-1]) / 2 > hauteur_img - 10:
            ys[-1] = hauteur_img - 10 - haut(grp[-1]) / 2
            for i in range(len(ys) - 2, -1, -1):
                ys[i] = min(ys[i], ys[i + 1] - (haut(grp[i]) + haut(grp[i + 1])) / 2 - 8)
        if ys and ys[0] - haut(grp[0]) / 2 < 10:
            raise EtiquetageImpossible(f"marge {cote} trop courte pour {len(ys)} libellés")
        for p, y in zip(grp, ys):
            w = p["largeur"] + 16
            h = haut(p)
            if cote == "gauche":
                x1 = figure_x[0] - ecart_marge
                x0 = x1 - w
                bord = (x1, y)
            else:
                x0 = figure_x[1] + ecart_marge
                x1 = x0 + w
                bord = (x0, y)
            if x0 < 5 or x1 > largeur_img - 5:
                raise EtiquetageImpossible(f"libellé {p['cle']!r} hors de l'image ({x0:.0f}..{x1:.0f})")
            out.append(Etiquette(p["cle"], p["texte"], (p["x"], p["y"]), cote, (x0, y - h / 2, x1, y + h / 2),
                                 (bord, _avant_point(bord, (p["x"], p["y"]), rayon_point + 4))))
    verifier(out, [e.point for e in out] + list(autres_points), rayon_point)
    return out


class Masque:
    """Occupation de l'image par la figure (silhouette des corps), sur une grille grossière.

    `cases[j][i]` vrai si le pixel (i, j) de l'image réduite (facteur `echelle` : 1 case = `echelle` px de
    l'image maître) est couvert. Requête en O(1) par table de sommes cumulées."""

    def __init__(self, cases, echelle: float):
        self.echelle = echelle
        self.nj, self.ni = len(cases), len(cases[0]) if cases else 0
        s = [[0] * (self.ni + 1) for _ in range(self.nj + 1)]
        for j in range(self.nj):
            ligne, acc = cases[j], 0
            sj, sj1 = s[j], s[j + 1]
            for i in range(self.ni):
                acc += 1 if ligne[i] else 0
                sj1[i + 1] = sj[i + 1] + acc
        self.s = s

    def occupe(self, boite, marge: float = 0.0) -> bool:
        e = self.echelle
        i0 = max(0, int((boite[0] - marge) // e))
        j0 = max(0, int((boite[1] - marge) // e))
        i1 = min(self.ni, int(-(-(boite[2] + marge) // e)))
        j1 = min(self.nj, int(-(-(boite[3] + marge) // e)))
        if i1 <= i0 or j1 <= j0:
            return False
        s = self.s
        return s[j1][i1] - s[j0][i1] - s[j1][i0] + s[j0][i0] > 0


def _segment_coupe_disque(a, b, c, r) -> bool:
    dx, dy = b[0] - a[0], b[1] - a[1]
    n2 = dx * dx + dy * dy
    t = 0.0 if n2 == 0 else max(0.0, min(1.0, ((c[0] - a[0]) * dx + (c[1] - a[1]) * dy) / n2))
    qx, qy = a[0] + t * dx, a[1] + t * dy
    return (qx - c[0]) ** 2 + (qy - c[1]) ** 2 < r * r


def _segment_coupe_boite(a, b, boite) -> bool:
    """Liang-Barsky : le segment [a, b] traverse-t-il l'intérieur de la boîte ?"""
    x0, y0, x1, y1 = boite
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, a[0] - x0), (dx, x1 - a[0]), (-dy, a[1] - y0), (dy, y1 - a[1])):
        if p == 0:
            if q <= 0:
                return False
        else:
            t = q / p
            if p < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 >= t1:
                return False
    return True


def _bord_vers(boite, cible):
    """Point du bord de la boîte le plus proche de la cible (départ du trait)."""
    return (min(max(cible[0], boite[0]), boite[2]), min(max(cible[1], boite[1]), boite[3]))


def placer_autour(demandes: list[dict], largeur_img: int, hauteur_img: int, hauteur_ligne: float, cercles=(),
                  obstacles=(), masque: Masque | None = None, ecart: float = 8.0, marge_figure: float = 10.0,
                  distance_max: float = 900.0, masque_traits: Masque | None = None,
                  retrait_trait: float = 6.0) -> list[Etiquette]:
    """Place chaque libellé près de sa cible, hors des cercles, hors de la figure, sans chevaucher les autres.

    demandes : [{"cle", "texte", "largeur" (px du texte), "lignes", "cible" (x, y), "rayon" (rayon du cercle
    autour de la cible, ou du point), "cote" ("gauche" | "droite" | None : côté préféré)}], placées dans
    l'ordre. `cercles` : [((x, y), r)] — disques où rien ne s'écrit (cercles d'articulation) ; `obstacles` :
    boîtes déjà dessinées (titres, légende). Le trait part du bord du libellé et s'arrête au bord du cercle
    (ou du point), dans la direction de son centre : rien n'est tracé sur l'articulation.
    Lève `EtiquetageImpossible` (avec la valeur) si un libellé ne tient nulle part dans le cadre.
    `masque_traits` (facultatif) : parties que le trait ne doit JAMAIS traverser (tronc, bassin, cuisses),
    hors des `retrait_trait` derniers px avant le cercle — une règle, pas une pénalité.
    """
    places: list[Etiquette] = []
    boites = [tuple(b) for b in obstacles]
    angles = sorted({a for k in range(0, 181, 15) for a in (k, -k)}, key=abs)
    for d in demandes:
        lignes = d.get("lignes", 1)
        W = d["largeur"] + 16
        H = hauteur_ligne * (1 + 1.25 * (lignes - 1)) + 12
        cx, cy = d["cible"]
        r = d["rayon"]
        dedans = [(c, rr) for c, rr in cercles if (c[0] - cx) ** 2 + (c[1] - cy) ** 2 <= rr * rr]
        meilleur = None
        for dist in [r + 30 + 20 * k for k in range(int((distance_max - r) // 20))]:
            if meilleur and dist > meilleur[0]:
                break
            for cote in ("droite", "gauche"):
                s = 1 if cote == "droite" else -1
                for a in angles:
                    ux, uy = s * math.cos(math.radians(a)), math.sin(math.radians(a))
                    px, py = cx + ux * dist, cy + uy * dist
                    # la boîte touche le point d'ancrage par le bord tourné vers la cible, centrée ou décalée
                    if abs(ux) >= 0.5:
                        x0 = px if ux > 0 else px - W
                        cands = [(x0, py - H / 2), (x0, py - H + 6), (x0, py - 6)]
                    else:
                        y0 = py if uy > 0 else py - H
                        cands = [(px - W / 2, y0), (px - W + 12, y0), (px - 12, y0)]
                    cout0 = dist + 4.0 * abs(a) + (60.0 if d.get("cote") and d["cote"] != cote else 0.0)
                    for n, (x0, y0) in enumerate(cands):
                        b = (x0, y0, x0 + W, y0 + H)
                        cout = cout0 + 15.0 * n
                        if meilleur and cout >= meilleur[0]:
                            continue
                        res = _essayer(b, cx, cy, r, cercles, dedans, boites, places, masque, largeur_img,
                                       hauteur_img, ecart, marge_figure)
                        if res is None:
                            continue
                        if masque_traits is not None and _trait_sur(res[0], masque_traits, retrait_trait) > 0:
                            continue
                        cout += res[1]
                        if meilleur is None or cout < meilleur[0]:
                            meilleur = (cout, b, cote, res[0])
        if meilleur is None:
            raise EtiquetageImpossible(f"libellé {d['cle']!r} (« {d['texte']} ») : aucune place hors des cercles "
                                       f"et de la figure dans le cadre {largeur_img} x {hauteur_img}")
        _, b, cote, trait = meilleur
        e = Etiquette(d["cle"], d["texte"], (cx, cy), cote, b, trait)
        places.append(e)
        boites.append(b)
    return places


def _essayer(b, cx, cy, r, cercles, dedans, boites, places, masque, largeur_img, hauteur_img, ecart, marge_figure):
    """(trait, pénalité) si la boîte `b` est admissible, None sinon. Pénalité : longueur du trait posée sur la
    figure (un trait qui barre le torse se lit mal)."""
    if b[0] < 10 or b[1] < 10 or b[2] > largeur_img - 10 or b[3] > hauteur_img - 10:
        return None
    if any(recouvre(b, c, rr + ecart) for c, rr in cercles):
        return None
    if any(not (b[2] + ecart <= o[0] or o[2] + ecart <= b[0] or b[3] + ecart <= o[1] or o[3] + ecart <= b[1])
           for o in boites):
        return None
    if masque is not None and masque.occupe(b, marge_figure):
        return None
    bord = _bord_vers(b, (cx, cy))
    bout = _avant_point(bord, (cx, cy), r)
    if any(_segment_coupe_disque(bord, bout, c, rr) for c, rr in cercles if (c, rr) not in dedans):
        return None
    if any(_segment_coupe_boite(bord, bout, o) for o in boites):
        return None
    if any(_segment_coupe_segment(bord, bout, *e.trait) for e in places):
        return None
    penalite = 0.0
    if masque is not None:
        n = max(1, int(math.dist(bord, bout) // 8))
        for k in range(n):
            t = (k + 0.5) / n
            x, y = bord[0] + t * (bout[0] - bord[0]), bord[1] + t * (bout[1] - bord[1])
            if masque.occupe((x - 1, y - 1, x + 1, y + 1)):
                penalite += 8 * 5.0
    return (bord, bout), penalite


def _trait_sur(trait, masque: Masque, retrait: float) -> float:
    from fr3d.render.mise_en_page import trait_sur_figure_px
    return trait_sur_figure_px(trait[0], trait[1], masque.occupe, retrait)


def _segment_coupe_segment(a, b, c, d) -> bool:
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return (o(a, b, c) * o(a, b, d) < 0) and (o(c, d, a) * o(c, d, b) < 0)


def _avant_point(a, b, retrait):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = (dx * dx + dy * dy) ** 0.5
    if n <= retrait:
        return a
    return (b[0] - dx / n * retrait, b[1] - dy / n * retrait)


def recouvre(boite, point, rayon) -> bool:
    x0, y0, x1, y1 = boite
    cx = min(max(point[0], x0), x1)
    cy = min(max(point[1], y0), y1)
    return (cx - point[0]) ** 2 + (cy - point[1]) ** 2 <= rayon ** 2


def verifier(etiquettes, points, rayon_point):
    """Aucun libellé ne recouvre un point ; aucun libellé n'en chevauche un autre."""
    for e in etiquettes:
        for p in points:
            if recouvre(e.boite, p, rayon_point + 2):
                raise EtiquetageImpossible(f"le libellé {e.cle!r} recouvre le point {p}")
    for i, a in enumerate(etiquettes):
        for b in etiquettes[:i]:
            if not (a.boite[2] <= b.boite[0] or b.boite[2] <= a.boite[0]
                    or a.boite[3] <= b.boite[1] or b.boite[3] <= a.boite[1]):
                raise EtiquetageImpossible(f"libellés {a.cle!r} et {b.cle!r} superposés")
