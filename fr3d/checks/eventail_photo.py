"""FR3DV2-27 § 24.2 : l'éventail des doigts 2-5 MESURÉ SUR LA PHOTO DE TONY (panneau 1 du montage : main ouverte, paume
face caméra, doigts écartés), confronté au jeu de Moore et Crisco 2007 (`eventail.K_CENTRAL_DEG`, moignons proximaux).

La photo n'a AUCUNE échelle métrique : on mesure des ANGLES, et des longueurs en unités de LA LARGEUR DE PAUME AUX TÊTES
MCP mesurée sur la même photo (bord radial de la MCP de l'index -> bord cubital de la MCP de l'auriculaire, au pli
palmaire distal). Pixels = ceux du PANNEAU D'ORIGINE (le montage découpé sur ses bandes grises, pas une vignette) ;
repères relevés à la main sur un quadrillage de 10 px agrandi × 3 (incertitude de lecture ~ ± 3 px par bord).

Deux estimateurs de l'axe d'un doigt (le chiffre n'a de sens qu'avec ses points) :
- 1, LIGNE MÉDIANE : milieux de trois coupes transversales du doigt (bords gauche / droit à une ordonnée donnée, sur P1,
  P2 et P3), droite des moindres carrés ;
- 2, PULPE -> BASE : du point le plus distal de la pulpe au milieu de la base du doigt (milieu des deux commissures
  qui bordent le doigt ; index : commissure index-majeur et bord radial de la peau au même niveau ; auriculaire :
  commissure annulaire-auriculaire et bord cubital).

Les photos ne sont PAS versées au dépôt (dépôt public, photos de la main de Tony) : seuls les relevés le sont.

    python -m fr3d.checks.eventail_photo [--trace dossier]   (le tracé lit la photo locale si elle est présente)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

MONTAGE = Path(r"C:\ProgramData\Friday\images\c5\c5837a14d7dc910ce12d83ca87b8d901ab2a7025c7d9b749dd46c8c5085dd149.jpg")
# panneaux du montage (x0, y0, x1, y1), bandes grises détectées (gris 204 ± 8 sur > 90 % de la ligne)
PANNEAUX = {1: (6, 49, 485, 1081), 2: (491, 49, 968, 1081), 3: (975, 49, 1452, 1081),
            4: (6, 1133, 485, 2160), 5: (491, 1133, 968, 2160), 6: (975, 1133, 1452, 2160)}
DOIGTS = ("index", "majeur", "annulaire", "auriculaire")

# estimateur 1 : coupes (y, x bord gauche, x bord droit), pixels du panneau 1
COUPES = {"index": ((320, 201.7, 250.0), (380, 205.0, 255.0), (410, 208.0, 275.0)),
          "majeur": ((300, 291.7, 329.3), (360, 286.0, 326.7), (410, 280.0, 324.0)),
          "annulaire": ((320, 376.7, 410.0), (360, 360.0, 400.0), (410, 343.3, 390.0)),
          "auriculaire": ((360, 443.3, 470.0), (400, 426.7, 461.7), (440, 410.0, 450.0))}
# estimateur 2 : (pulpe, base) en pixels du panneau 1
PULPE_BASE = {"index": ((225.0, 280.0), (242.0, 435.0)), "majeur": ((310.0, 280.0), (297.0, 436.0)),
              "annulaire": ((395.0, 302.0), (350.0, 453.5)), "auriculaire": ((456.7, 353.0), (404.0, 470.0))}
# largeur de paume aux têtes MCP : bord radial de la MCP de l'index, bord cubital de la MCP de l'auriculaire
PAUME_MCP = ((211.0, 470.0), (412.0, 500.0))


def _droite_coupes(cs) -> tuple:
    """(x0, y0, s) : x = x0 + s (y − y0), moindres carrés sur les milieux des coupes."""
    pts = [((a + b) / 2, y) for y, a, b in cs]
    my = sum(q[1] for q in pts) / len(pts)
    mx = sum(q[0] for q in pts) / len(pts)
    s = sum((q[1] - my) * (q[0] - mx) for q in pts) / sum((q[1] - my) ** 2 for q in pts)
    return mx, my, s


def _droite_points(a, b) -> tuple:
    return b[0], b[1], (a[0] - b[0]) / (a[1] - b[1])


def droites(estimateur: int) -> dict:
    if estimateur == 1:
        return {d: _droite_coupes(COUPES[d]) for d in DOIGTS}
    return {d: _droite_points(*PULPE_BASE[d]) for d in DOIGTS}


def angle_image(dr: tuple) -> float:
    """Angle (°) de l'axe vers le bout du doigt, depuis la verticale de l'image ; > 0 = vers la droite de l'image
    (main droite paume face caméra : vers l'auriculaire, côté cubital)."""
    return math.degrees(math.atan(-dr[2]))


def _intersection(a: tuple, b: tuple) -> tuple:
    y = (b[0] - b[2] * b[1] - a[0] + a[2] * a[1]) / (a[2] - b[2])
    return a[0] + a[2] * (y - a[1]), y


def mesure(estimateur: int) -> dict:
    D = droites(estimateur)
    W = math.dist(*PAUME_MCP)
    y_mcp = (PAUME_MCP[0][1] + PAUME_MCP[1][1]) / 2
    ang = {d: angle_image(D[d]) for d in DOIGTS}
    paires = {}
    for a, b in zip(DOIGTS, DOIGTS[1:]):
        x, y = _intersection(D[a], D[b])
        paires[f"{a}/{b}"] = {"angle_deg": round(ang[b] - ang[a], 2),
                              "convergence_sous_ligne_mcp_largeurs_paume": round((y - y_mcp) / W, 2)}
    # point de convergence global : moindres carrés des distances aux quatre droites
    S = [[0.0, 0.0], [0.0, 0.0]]
    B = [0.0, 0.0]
    for x0, y0, s in D.values():
        h = math.hypot(1.0, s)
        nx, ny = 1.0 / h, -s / h
        c = nx * x0 + ny * y0
        S[0][0] += nx * nx; S[0][1] += nx * ny; S[1][1] += ny * ny; B[0] += nx * c; B[1] += ny * c
    det = S[0][0] * S[1][1] - S[0][1] ** 2
    cx, cy = (B[0] * S[1][1] - B[1] * S[0][1]) / det, (S[0][0] * B[1] - S[0][1] * B[0]) / det
    xi, yi = _intersection(D["index"], D["auriculaire"])
    ecart = {d: D[d][0] + D[d][2] * (y_mcp - D[d][1]) for d in ("index", "auriculaire")}
    k = ang["auriculaire"] - ang["index"]
    return {"angles_image_deg": {d: round(a, 2) for d, a in ang.items()},
            "angles_vs_majeur_deg": {d: round(-(ang[d] - ang["majeur"]), 2) for d in DOIGTS},
            "proportions_de_k": {d: round(-(ang[d] - ang["majeur"]) / k, 3) for d in DOIGTS},
            "ecart_2_5_deg": round(k, 2), "paires": paires,
            "convergence_globale_sous_ligne_mcp_largeurs_paume": round((cy - y_mcp) / W, 2),
            "convergence_index_auriculaire_sous_ligne_mcp_largeurs_paume": round((yi - y_mcp) / W, 2),
            "ecart_axes_2_5_a_la_ligne_mcp_largeurs_paume": round((ecart["auriculaire"] - ecart["index"]) / W, 3)}


def resultat() -> dict:
    return {"source": "montage de six photos de Tony, panneau 1 (main droite ouverte, paume face caméra, doigts "
                      "écartés activement) ; pixels du panneau d'origine",
            "montage": str(MONTAGE), "panneaux_px": PANNEAUX, "largeur_paume_mcp_px": round(math.dist(*PAUME_MCP), 1),
            "unite": "largeur de paume aux têtes MCP (bord radial MCP2 -> bord cubital MCP5), même photo",
            "estimateur_1_ligne_mediane": mesure(1), "estimateur_2_pulpe_base": mesure(2)}


def tracer(dossier: Path):
    """Panneaux découpés + axes tracés sur le panneau 1 (hors dépôt : photos de Tony)."""
    from PIL import Image, ImageDraw
    im = Image.open(MONTAGE).convert("RGB")
    dossier.mkdir(parents=True, exist_ok=True)
    for n, box in PANNEAUX.items():
        im.crop(box).save(dossier / f"panneau_{n}.png")
    p1 = Image.open(dossier / "panneau_1.png").convert("RGB")
    dr = ImageDraw.Draw(p1)
    for e, coul in ((1, (0, 255, 0)), (2, (255, 0, 255))):
        for x0, y0, s in droites(e).values():
            dr.line([(x0 + s * (150 - y0), 150), (x0 + s * (1000 - y0), 1000)], fill=coul, width=1)
    for d in DOIGTS:
        for y, a, b in COUPES[d]:
            dr.line([(a, y), (b, y)], fill=(255, 0, 0), width=1)
    dr.line([PAUME_MCP[0], PAUME_MCP[1]], fill=(0, 128, 255), width=2)
    p1.save(dossier / "panneau_1_axes.png")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    r = resultat()
    print(json.dumps(r, ensure_ascii=False, indent=1))
    if "--trace" in sys.argv:
        tracer(Path(sys.argv[sys.argv.index("--trace") + 1]))


if __name__ == "__main__":
    main()
