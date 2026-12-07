"""Recoupement indépendant de la profondeur du centre de hanche sur les planches de marche de profil (FR3DV2-4,
étape 5, PR A).

Pourquoi. La profondeur (y) du centre de hanche n'est connue qu'à ± 1,6 cm : trois constructions sur la
silhouette donnent −11,19 (axe des tranches de cuisse), −9,70 (axe cheville -> genou prolongé, retenue) et −8,01 cm
(milieu de l'épaisseur du bassin) — docs/FR3DV2-4-colonne-cou.md §1.1. Ce module en ajoute une quatrième, d'une
autre source : les deux planches de référence de profil en marche (ref-01, ref-03), où la sculpture marque la
hanche d'un ANNEAU DORÉ sur la cuisse, sous la bande de hanche.

Ce qu'on relève (aucune cote : references/README.md interdit de relever une cote sur ces sculptures) : une
POSITION RELATIVE. À la hauteur du centre de l'anneau, le corps va du contour avant au contour arrière ; t = (avant
-> anneau) / (avant -> arrière), 0 = contour avant, 1 = contour arrière. On reporte t dans l'épaisseur du bassin
de la silhouette à la hauteur de la hanche (pli de l'aine y_avant -> fesse y_arriere, mêmes valeurs que la méthode
retenue) : y = y_avant + t (y_arriere − y_avant).

Mesure sur les pixels (numpy + Pillow, hors CI : le build relit l'artefact versionné, empreintes des images
comprises) :
1. anneau : cercle ajusté sur les pixels dorés (R − B > SEUIL_OR_RB, R > SEUIL_OR_R) dans une fenêtre de
   recherche nommée par planche — le centre et le rayon qui maximisent la part de la circonférence dorée ;
2. corps : rangée du centre de l'anneau, pixels plus clairs que le fond (SEUIL_FOND), trous de moins de
   FUSION_PX comblés (veinures dorées, joints) ; le segment qui contient l'anneau est le corps ;
3. contour libre : sur ± RANGEES_CONTROLE rangées, chaque bord du segment ne saute pas de plus de SAUT_MAX_PX
   d'une rangée à la suivante. Un saut = un autre membre (bras, autre jambe) collé au contour : la planche ne
   donne pas de contour du corps à cette hauteur, elle est ÉCARTÉE (et dite) ;
4. sensibilité : t pour plusieurs seuils de fond et de fusion, écrite ; une planche n'est RETENUE que si son
   contour est libre ET si l'étendue de sa sensibilité (en cm, reportée dans le bassin) ne dépasse pas la
   tolérance de concordance (1 cm) : une mesure qui bouge plus que la tolérance qu'on lui applique ne peut pas
   « tomber à moins de 1 cm » d'une valeur.

La règle de décision est celle de Tony (FR3DV2-4, GO de la PR A), appliquée telle quelle par `decider` :
- si la méthode indépendante tombe à moins de 1 cm de l'une des trois valeurs, on retient la moyenne des valeurs
  concordantes (la valeur indépendante et celles des trois qui sont à moins de 1 cm d'elle) ;
- sinon on garde −9,70 cm (axe cheville -> genou) et l'incertitude est écrite ;
- si la correction retenue est inférieure à l'incertitude finale, on ne déplace pas la jambe.

    python -m fr3d.exploration.pivot_photos            # mesure et affiche
    python -m fr3d.exploration.pivot_photos --versionner   # + écrit l'artefact ARTEFACT
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
ARTEFACT = "fr3d/exploration/mesures_pivot_photos.json"
ARTEFACT_SILHOUETTE = "fr3d/articulations/mesures_a1_a4.json"   # les trois constructions et l'épaisseur du bassin

# planche, sens de la marche (+1 : le personnage regarde vers +x de l'image), fenêtre de recherche de l'anneau
# (x0, y0, x1, y1 en pixels de l'image d'origine 1152 × 1728 — elle délimite la zone, elle ne fixe pas le centre)
PLANCHES = (
    ("references/ref-01-profil-droit-marche.jpg", +1, (500, 680, 610, 780)),
    ("references/ref-03-profil-gauche-marche.jpg", -1, (530, 680, 640, 790)),
)
SEUIL_OR_RB = 35        # niveaux (0-255) : R − B d'un pixel doré
SEUIL_OR_R = 90
RAYONS_PX = (12, 45)    # rayons d'anneau essayés
SEUIL_FOND = 22         # le fond (noir étoilé) est sous ce niveau de gris
FUSION_PX = 4           # trou comblé dans une rangée (veinure, joint) : moins de FUSION_PX pixels
RANGEES_CONTROLE = 20   # contour libre : ± rangées autour de l'anneau
SAUT_MAX_PX = 3         # ... saut maximal d'un bord d'une rangée à la suivante
SENSIBILITE = {"seuils_fond": (15, 22, 30), "fusions_px": (2, 4, 6, 8)}

TOLERANCE_CONCORDANCE_CM = 1.0   # règle de Tony
METHODE_ACTUELLE = "axe cheville -> genou prolongé"


# --------------------------------------------------------------------------------- décision (Python pur)
def trois_constructions(art_a1_a4: dict) -> dict:
    """Les trois constructions de la profondeur, côté gauche (retenu), cm, de l'artefact de l'étape 4."""
    L = art_a1_a4["silhouette"]["cotes"]["L"]
    return {"axe des tranches de cuisse": L["controle_axe_cuisse"]["y"],
            METHODE_ACTUELLE: L["profondeur_hanche"]["y"],
            "milieu de l'épaisseur": L["profondeur_hanche"]["controle_milieu_epaisseur"]}


def bande_bassin(art_a1_a4: dict) -> tuple[float, float]:
    """(y du contour avant = pli de l'aine, y du contour arrière = fesse) à la hauteur de la hanche, côté gauche."""
    p = art_a1_a4["silhouette"]["cotes"]["L"]["profondeur_hanche"]
    return p["y_avant_pli"], p["y_arriere_fesse"]


def vers_y(t: float, bande: tuple[float, float]) -> float:
    return bande[0] + t * (bande[1] - bande[0])


def decider(trois: dict, y_independant: float | None, y_ossature: float,
            tolerance: float = TOLERANCE_CONCORDANCE_CM) -> dict:
    """La règle de décision de Tony, telle quelle. `y_independant` None = la méthode indépendante n'a rien donné."""
    valeurs = list(trois.values())
    incertitude = (max(valeurs) - min(valeurs)) / 2          # demi-étendue des trois constructions
    concordantes = {} if y_independant is None else {k: v for k, v in trois.items()
                                                      if abs(v - y_independant) < tolerance}
    if concordantes:
        retenues = list(concordantes.values()) + [y_independant]
        y = math.fsum(retenues) / len(retenues)
        # l'incertitude finale reste celle de toutes les constructions, la nouvelle comprise
        tout = valeurs + [y_independant]
        incertitude = (max(tout) - min(tout)) / 2
        regle = (f"méthode indépendante à moins de {tolerance} cm de : {', '.join(sorted(concordantes))} -> "
                 f"moyenne des valeurs concordantes")
    else:
        y = trois[METHODE_ACTUELLE]
        regle = ("méthode indépendante sans résultat" if y_independant is None else
                 f"méthode indépendante à plus de {tolerance} cm des trois valeurs") + \
            f" -> on garde la méthode actuelle ({METHODE_ACTUELLE})"
    correction = y - y_ossature
    return {"y_retenu_cm": y, "incertitude_cm": incertitude, "correction_cm": correction,
            "deplacer_la_jambe": abs(correction) >= incertitude, "regle": regle,
            "concordantes": concordantes, "y_independant_cm": y_independant}


# --------------------------------------------------------------------------------- pixels (numpy + Pillow)
def _image(chemin: Path):
    import numpy as np
    from PIL import Image
    return np.asarray(Image.open(chemin).convert("RGB")).astype(float)


def anneau(rgb, fenetre) -> dict:
    """Cercle doré ajusté dans la fenêtre : (cx, cy, r) qui maximise la part dorée de la circonférence."""
    import numpy as np
    R, B = rgb[..., 0], rgb[..., 2]
    or_ = (R - B > SEUIL_OR_RB) & (R > SEUIL_OR_R)
    x0, y0, x1, y1 = fenetre
    cy, cx = np.mgrid[y0:y1, x0:x1]
    a = np.linspace(0.0, 2 * math.pi, 120, endpoint=False)
    meilleur = (-1.0, None)
    for r in range(*RAYONS_PX):
        xs = np.rint(cx[..., None] + r * np.cos(a)).astype(int)
        ys = np.rint(cy[..., None] + r * np.sin(a)).astype(int)
        part = or_[ys, xs].mean(-1)
        i = np.unravel_index(int(np.argmax(part)), part.shape)
        if part[i] > meilleur[0]:
            meilleur = (float(part[i]), (int(cx[i]), int(cy[i]), r))
    (x, y, r) = meilleur[1]
    return {"cx": x, "cy": y, "r": r, "part_doree": round(meilleur[0], 4)}


def segments(rangee, seuil: float, fusion: int) -> list[tuple[int, int]]:
    """Segments [a, b) plus clairs que le fond, trous de moins de `fusion` pixels comblés, segments ≥ 6 px."""
    import numpy as np
    m = rangee > seuil
    d = np.diff(np.r_[0, m.astype(int), 0])
    deb, fin = np.where(d == 1)[0], np.where(d == -1)[0]
    out: list[list[int]] = []
    for a, b in zip(deb, fin):
        if out and a - out[-1][1] < fusion:
            out[-1][1] = int(b)
        else:
            out.append([int(a), int(b)])
    return [(a, b) for a, b in out if b - a >= 6]


def corps_a(gris, y: int, x: int, seuil: float, fusion: int) -> tuple[int, int] | None:
    for a, b in segments(gris[y], seuil, fusion):
        if a <= x < b:
            return a, b
    return None


def mesurer_planche(chemin: Path, sens: int, fenetre) -> dict:
    rgb = _image(chemin)
    gris = rgb.mean(-1)
    an = anneau(rgb, fenetre)
    x, y = an["cx"], an["cy"]

    def t_de(seg):
        a, b = seg
        avant, arriere = (b - 1, a) if sens > 0 else (a, b - 1)
        return (avant - x) / (avant - arriere) if sens > 0 else (x - avant) / (arriere - avant)
    seg = corps_a(gris, y, x, SEUIL_FOND, FUSION_PX)
    bords = []
    for k in range(-RANGEES_CONTROLE, RANGEES_CONTROLE + 1):
        bords.append(corps_a(gris, y + k, x, SEUIL_FOND, FUSION_PX))
    sauts = [max(abs(p[0] - q[0]), abs(p[1] - q[1])) for p, q in zip(bords, bords[1:]) if p and q]
    trous = sum(b is None for b in bords)
    saut_max = max(sauts) if sauts else None
    libre = seg is not None and trous == 0 and saut_max is not None and saut_max <= SAUT_MAX_PX
    sens_t = {}
    for s in SENSIBILITE["seuils_fond"]:
        for f in SENSIBILITE["fusions_px"]:
            sg = corps_a(gris, y, x, s, f)
            sens_t[f"fond {s} / fusion {f} px"] = None if sg is None else round(t_de(sg), 4)
    return {"planche": chemin.relative_to(RACINE).as_posix(), "sha256": hashlib.sha256(chemin.read_bytes()).hexdigest(),
            "sens_de_marche": "+x" if sens > 0 else "-x", "fenetre_px": list(fenetre), "anneau_px": an,
            "corps_px": None if seg is None else list(seg), "t": None if seg is None else round(t_de(seg), 4),
            "contour_libre": libre, "saut_max_px": saut_max, "rangees_sans_corps": trous,
            "sensibilite_t": sens_t}


def mesurer() -> dict:
    art = json.loads((RACINE / ARTEFACT_SILHOUETTE).read_text(encoding="utf-8"))
    bande = bande_bassin(art)
    planches = [mesurer_planche(RACINE / p, s, f) for p, s, f in PLANCHES]
    for p in planches:
        p["y_cm"] = None if p["t"] is None else round(vers_y(p["t"], bande), 4)
        vals = [v for v in p["sensibilite_t"].values() if v is not None]
        p["sensibilite_y_cm"] = [round(vers_y(min(vals), bande), 2), round(vers_y(max(vals), bande), 2)] if vals else None
        p["sensibilite_etendue_cm"] = None if not vals else round(abs(vers_y(max(vals), bande) - vers_y(min(vals), bande)), 2)
        # une planche ne compte que si elle mesure mieux que la tolérance de concordance qu'on va lui appliquer
        p["retenue"] = bool(p["contour_libre"] and p["y_cm"] is not None and p["sensibilite_etendue_cm"] is not None
                            and p["sensibilite_etendue_cm"] <= TOLERANCE_CONCORDANCE_CM)
    retenues = [p["y_cm"] for p in planches if p["retenue"]]
    return {"methode": "anneau doré de hanche, position relative dans l'épaisseur du corps, reportée dans l'épaisseur "
                       "du bassin de la silhouette (aucune cote relevée sur les planches)",
            "reglages": {"seuil_or_rb": SEUIL_OR_RB, "seuil_or_r": SEUIL_OR_R, "rayons_px": list(RAYONS_PX),
                         "seuil_fond": SEUIL_FOND, "fusion_px": FUSION_PX, "rangees_controle": RANGEES_CONTROLE,
                         "saut_max_px": SAUT_MAX_PX},
            "bande_bassin_silhouette_cm": {"y_avant_pli": bande[0], "y_arriere_fesse": bande[1]},
            "planches": planches,
            "y_independant_cm": round(math.fsum(retenues) / len(retenues), 4) if retenues else None,
            "planches_retenues": [p["planche"] for p in planches if p["retenue"]]}


def main(argv: list[str]) -> int:
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8")
    m = mesurer()
    texte = json.dumps(m, indent=2, ensure_ascii=False) + "\n"
    print(texte)
    if "--versionner" in argv:
        (RACINE / ARTEFACT).write_text(texte, encoding="utf-8")
        print(f"écrit : {ARTEFACT}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
