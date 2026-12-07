"""Étiquettes de planche : placer des libellés dans les marges, reliés à leur point — en Python pur.

Le script Blender projette les points (pixels de l'image, origine en haut à gauche) et mesure la
largeur réelle de chaque texte ; ce module décide où va chaque libellé. Règles :

- un libellé ne recouvre jamais un point (articulation) : il va dans la marge, à gauche ou à
  droite de la figure, et un trait le relie à son point ;
- deux libellés d'une même marge ne se chevauchent pas ;
- tout échec est bruyant (`EtiquetageImpossible`) : une planche illisible n'est pas rendue.
"""
from __future__ import annotations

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
