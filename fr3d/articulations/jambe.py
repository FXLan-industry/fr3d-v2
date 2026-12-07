"""La jambe (FR3DV2-4, étape 5, PR B) : centres de hanche, de genou et de cheville, et ce qui les relie à Dummy 13.

Ce fichier n'est pas un module d'articulation (pas de FICHE) : il porte les repères communs à C1, C2 et C3, en cm,
repère squelette, côté gauche (+X) ; le côté droit est le miroir.

Profondeur (y). Toute l'ossature de Dummy 13 était dans le plan y = −6,62 cm (talons). La PR A a avancé la hanche à
y = −9,70 cm (meilleure estimation, ± 1,59 cm : fr3d/exploration/mesures_pivot_photos.json). Le genou et la cheville
mesurés sur la silhouette sont à −7,51 et −5,63 cm (fr3d/exploration/mesures_silhouette.json, `genou_xyz`,
`cheville_xyz`) : ce sont les LIAISONS qui résorbent l'écart — les membrures de Dummy 13 (cuisse, tibia) ne bougent
pas, les centres de C2 et C3 sont posés aux points mesurés et les fûts des modules rejoignent les moignons :

- cheville (C3) : y = la cheville mesurée (−5,63 cm), hauteur de l'ossature (8,27 cm) ;
- genou (C2) : sur la ligne hanche–cheville à la hauteur du genou, puis RECULÉ de `RECUL_AXE_GENOU_CM` (2,5 mm) —
  l'axe de la charnière passe derrière la ligne de charge : c'est ce qui fait tenir l'extension (géométriquement :
  la chaîne n'a pas d'effort, voir docs/modules/C2-genou.md).

Hauteurs (z) : celles de l'ossature, inchangées (hanche 81,14, genou 42,00, cheville 8,27 cm). La cheville mesurée
est asymétrique (8,25 cm à gauche, 8,50 cm à droite, repère en plateau de 0,7 cm) : la pièce est commune (miroir),
écrit dans docs/modules/C3-cheville.md.

Raccord à Dummy 13 (scène seulement) : la cuisse et le tibia de Dummy 13 sont gardés, coupés à leurs deux bouts dans
des plages vides de sommets (relevées sur les STL), et le bassin perd ses deux billes latérales ; la pièce de hanche,
le clip de genou et la pièce de cheville de Dummy 13 ne sont plus montés.
"""
from __future__ import annotations

import math

from fr3d.exploration import dummy13 as d13
from fr3d.mesh.maillage import Vec, add, scale, sub, unit

RECUL_AXE_GENOU_CM = 0.25          # 2,5 mm derrière la ligne hanche–cheville (décision FR3DV2-4, étape 5 : 2 à 3 mm)
Y_GENOU_SILHOUETTE_CM = -7.5140    # mesures_silhouette.json, details_silhouette.genou_xyz[1] (côté gauche)
Y_CHEVILLE_SILHOUETTE_CM = -5.6298  # mesures_silhouette.json, details_silhouette.cheville_xyz[1] (côté gauche)
Z_CHEVILLE_SILHOUETTE_CM = {"L": 8.25, "R": 8.50}   # hauteur_cheville, côté gauche / côté droit (miroir du nuage)

# Plans de coupe des membrures de Dummy 13 (cm de FIGURINE, axe local, coordonnées d'origine avant étirement) :
# plages vides de sommets relevées sur les STL (frame-thigh-2x : y ∈ ]0,50 ; 1,45[ et ]1,7449 ; 1,96[ ;
# frame-shin-2x : y ∈ ]−2,35 ; −0,50[ ; frame-hips : x ∈ ]0,40 ; 0,5402[). Le script refuse un plan qui porte un sommet.
COUPE_CUISSE = {"bas": 0.60, "haut": 1.85}        # on garde 0,60 < y < 1,85 : l'œil de genou et la fenêtre de hanche partent
COUPE_TIBIA = {"haut": -0.60, "bas": -2.20}       # on garde −2,20 < y < −0,60 : l'œil de genou et la bille de cheville partent
COUPE_BASSIN_X = 0.47                             # on garde |x| < 0,47 : les deux billes de hanche (Ø 7,1 cm à 1,60 m) partent
RECOUVREMENT = 1.0                                # cm à 1,60 m dont un fût entre dans un moignon de Dummy 13


def echelle() -> float:
    return d13.TAILLE_REFERENCE_CM / d13.figurine().hauteur


def _sg(cote: str) -> float:
    return 1.0 if cote == "L" else -1.0


def _miroir(p: Vec, cote: str) -> Vec:
    return (_sg(cote) * p[0], p[1], p[2])


def hanche_gauche() -> Vec:
    """Centre de hanche de l'ossature (PR A : y = −9,70 cm), cm à 1,60 m."""
    return tuple(c * echelle() for c in d13.figurine().reperes["hanche"])


def cheville_gauche() -> Vec:
    x, _, z = (c * echelle() for c in d13.figurine().reperes["cheville"])
    return (x, Y_CHEVILLE_SILHOUETTE_CM, z)


def ligne_hanche_cheville_y(z: float) -> float:
    """y de la droite hanche–cheville (vue de profil) à la hauteur z."""
    h, c = hanche_gauche(), cheville_gauche()
    t = (z - c[2]) / (h[2] - c[2])
    return c[1] + t * (h[1] - c[1])


def genou_gauche() -> Vec:
    x, _, z = (c * echelle() for c in d13.figurine().reperes["genou"])
    return (x, ligne_hanche_cheville_y(z) + RECUL_AXE_GENOU_CM, z)


def hanche(cote: str) -> Vec:
    return _miroir(hanche_gauche(), cote)


def genou(cote: str) -> Vec:
    return _miroir(genou_gauche(), cote)


def cheville(cote: str) -> Vec:
    return _miroir(cheville_gauche(), cote)


def distance_signee_genou_ligne() -> float:
    """Distance signée (cm) de l'axe du genou à la ligne hanche–cheville, dans le plan de profil, perpendiculairement
    à la ligne ; positive = derrière (+Y)."""
    h, c, g = hanche_gauche(), cheville_gauche(), genou_gauche()
    d = unit((0.0, h[1] - c[1], h[2] - c[2]))
    n = (0.0, d[2], -d[1])          # normale à la ligne dans le plan YZ ; orientée vers +Y
    if n[1] < 0:
        n = (0.0, -n[1], -n[2])
    v = (0.0, g[1] - c[1], g[2] - c[2])
    return v[1] * n[1] + v[2] * n[2]


def direction(a: Vec, b: Vec) -> Vec:
    return unit(sub(b, a))


def axe_mecanique(cote: str = "L") -> Vec:
    """Direction hanche -> cheville (vers le bas)."""
    return direction(hanche(cote), cheville(cote))


def inclinaison_profil_deg(a: Vec, b: Vec) -> float:
    """Angle (degrés) de la droite a -> b avec la verticale, vue de profil (positif : le bas est derrière, +Y)."""
    return math.degrees(math.atan2(b[1] - a[1], a[2] - b[2]))


# --- moignons de Dummy 13 : où les fûts des modules entrent ----------------------------------------------------
def _placement(nom: str):
    return {p.instance: p for p in d13.placements()}[nom]


def point_membrure(nom: str, y_local: float) -> Vec:
    """Point de l'axe d'une membrure de Dummy 13 posée (côté gauche), à l'ordonnée locale d'ORIGINE y_local (avant
    étirement), cm à 1,60 m."""
    p = _placement(nom)
    x, _, z = d13.REPERES[p.piece]["œil"] if "œil" in d13.REPERES[p.piece] else (0.0, 0.0, 0.25)
    A, t = p.affine()
    loc = (x, d13.etirer_y(y_local, p.etir), z)
    q = tuple(sum(A[i][k] * loc[k] for k in range(3)) + t[i] for i in range(3))
    return tuple(c * echelle() for c in q)


def moignon_cuisse_haut() -> Vec:
    return point_membrure("D13_thigh.L", COUPE_CUISSE["haut"])


def moignon_cuisse_bas() -> Vec:
    return point_membrure("D13_thigh.L", COUPE_CUISSE["bas"])


def moignon_tibia_haut() -> Vec:
    return point_membrure("D13_shin.L", COUPE_TIBIA["haut"])


def moignon_tibia_bas() -> Vec:
    return point_membrure("D13_shin.L", COUPE_TIBIA["bas"])


def bout_bassin() -> Vec:
    """Bout de la barre de bassin de Dummy 13 coupée, côté gauche (cm à 1,60 m)."""
    b = hanche_gauche()
    return (COUPE_BASSIN_X * echelle(), b[1], b[2])


def longueur_jusqu_au_moignon(origine: Vec, axe: Vec, moignon: Vec) -> float:
    """Longueur d'un fût qui part de `origine` le long de `axe` et entre de RECOUVREMENT au-delà du plan de coupe
    (projection du moignon sur l'axe)."""
    v = sub(moignon, origine)
    return sum(v[k] * axe[k] for k in range(3)) + RECOUVREMENT


def ecart_au_moignon(origine: Vec, axe: Vec, moignon: Vec) -> float:
    """Distance (cm) du point du moignon à l'axe du fût : le fût doit rester dans la membrure de Dummy 13."""
    v = sub(moignon, origine)
    s = sum(v[k] * axe[k] for k in range(3))
    w = sub(v, scale(axe, s))
    return math.sqrt(sum(x * x for x in w))


def fut_dans_membrure(origine: Vec, axe: Vec, moignon: Vec, rayon: float, membrure: str) -> bool:
    """Le fût (rayon `rayon`) reste dans la section de la membrure de Dummy 13 au plan de coupe : écart en x et en y
    entre l'axe du fût et l'axe de la membrure, plus le rayon, sous la demi-section (épaisseur en x, largeur en y)."""
    v = sub(moignon, origine)
    s = sum(v[k] * axe[k] for k in range(3))
    w = sub(v, scale(axe, s))
    hx, hy = demi_section(membrure)
    return abs(w[0]) + rayon < hx and abs(w[1]) + rayon < hy


SECTION_MEMBRURE = {   # demi-sections (x, y) des membrures de Dummy 13 à 1,60 m, cm (dummy13.SECTIONS : épaisseur en X)
    "cuisse": (d13.SECTIONS["cuisse"][1] / 2, d13.SECTIONS["cuisse"][0] / 2),
    "tibia": (d13.SECTIONS["tibia"][1] / 2, d13.SECTIONS["tibia"][0] / 2),
}


def demi_section(membrure: str) -> tuple[float, float]:
    x, y = SECTION_MEMBRURE[membrure]
    return (x * echelle(), y * echelle())


def point(p: Vec, axe: Vec, t: float) -> Vec:
    return add(p, scale(axe, t))
