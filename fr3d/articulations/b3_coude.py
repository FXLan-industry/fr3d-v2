"""B3 — Coude : une charnière pure, un seul degré de liberté, axe incliné (FR3DV2-4).

STATUT PROVISOIRE : le mécanisme est complet et mesuré, Tony le valide sur images.

Principe (décision de Tony, 7 décembre 2026). Un coude humain est une charnière pure dont l'axe
est OBLIQUE : c'est l'obliquité qui donne l'angle de port en extension (l'avant-bras s'écarte du
corps) et qui ramène l'avant-bras devant le bras quand on plie. Pas de rotule : elle autoriserait
des mouvements qu'un coude ne fait pas.

Géométrie, côté gauche (+X), bras le long du corps, en extension complète :
- axe du bras        a = +Z (vers l'épaule) ;
- axe de l'avant-bras f = (sin α, 0, −cos α) : écarté de α = ANGLE_PORT_COUDE_DEG dans le plan
  frontal (angle de port, vers l'extérieur) ;
- axe de la charnière k = (cos β, 0, sin β) : dans le plan frontal, extrémité latérale relevée de
  β = PART_HUMERALE × α sur la perpendiculaire au bras, donc de α − β sur la perpendiculaire à
  l'avant-bras. Les deux inclinaisons s'additionnent : β + (α − β) = α. C'est la seule façon
  d'obtenir l'angle de port avec une charnière plane.
  La répartition n'est pas libre : à parts égales (β = α/2), l'avant-bras plié à fond se replie
  exactement sur le bras et la main finit en dehors de l'épaule (+0,6 cm mesuré à 145°) ; avec
  PART_HUMERALE = 0,75 l'angle de port passe de 15° de valgus en extension à ~7,5° de varus plié
  à fond, comme le coude humain (Morrey & Chao 1976 : l'angle de port décroît avec la flexion),
  et la main arrive devant l'épaule, en dedans.

Pièces (mâle / femelle) :
- femelle, os humérus : chape = deux joues percées (`joue_laterale`, `joue_mediale`) portées par
  deux bras de chape dans leur plan (`bras_chape_*`), réunis par un pont (`pont`) d'où part le fût
  du bras (`fut_bras`) ; l'axe (`axe`, goupille) est ajusté serré dans les joues ;
- mâle, os avant-bras : tenon percé (`tenon`) qui tourne sur l'axe avec un jeu radial, entre les
  joues avec un jeu axial ; il porte le fût de l'avant-bras (`fut_avant_bras`) et le bec
  olécranien (`bec`).
Emboîtement : le tenon est pris entre les deux joues et enfilé sur la goupille : il ne peut ni
glisser le long de l'axe (jeu axial), ni s'incliner (jeu radial + joues), seulement tourner.

Butées : en flexion, le fût de l'avant-bras vient sur le pont (`butee_flexion_deg`, réglable :
la position du pont en découle) ; en extension, le bec olécranien vient sur le pont après
`butee_extension_deg` (pas d'hyperextension au-delà).

Sections : proportionnées au coude de la silhouette (profondeur mesurée 6,41 cm, artefact
fr3d/exploration/mesures_silhouette.json, `section_coude_profondeur`), pas recopiées de Dummy 13
(son clip en C fait 11,3 cm à 1,60 m). Les membrures de Dummy 13 sont coupées au-dessus et
au-dessous de leur ancien œil de charnière (plans locaux COUPE_OEIL, dans des plages vides de
sommets) ; les fûts du module font la jonction et entrent de RECOUVREMENT dans le moignon.

Le module se pose sur l'ossature retenue (Dummy 13 réglée, fr3d/exploration/dummy13.py) : centre
= milieu des deux axes de l'ancien clip, bras le long du corps. Le côté droit est le miroir du
gauche (CONVENTIONS §2).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from fr3d.articulations.base import Fiche, Mouvement, Piece
from fr3d.conventions import nom_os, nom_piece
from fr3d.exploration import dummy13 as d13
from fr3d.mesh.maillage import Vec, add, cross, dot, scale, sub, unit
from fr3d.mesh.primitives import cylindre, fleche_corde, oriente, tube

FICHE = Fiche(
    code="B3",
    slug="coude",
    titre="Coude",
    statut="provisoire",
    os_fixe="humerus",
    os_mobile="avant_bras",
)

# --- Les deux paramètres de conception, en degrés (décision de Tony : 15° par défaut) -------------
ANGLE_PORT_COUDE_DEG = 15.0   # angle de port en extension complète, plan frontal
PART_HUMERALE = 0.75          # part de l'obliquité portée par l'humérus (β = 0,75 α = 11,25°)

# --- Raccord à l'ossature de Dummy 13 (cm de FIGURINE, repère local des membrures) ----------------
# L'œil fait r 0,25 autour de y = 0. Plages vides de sommets mesurées sur les STL :
#  - avant-bras y ∈ ]−0,50 ; −0,25[ : on coupe au milieu, y = −0,375 (l'œil part, la membrure reste) ;
#  - bras y ∈ ]0,25 ; 0,50[ puis ]0,50 ; 0,65[ : couper à 0,375 laisse les deux membrures se toucher à
#    140,9° (D) / 141,5° (G), avant la butée du module (mesuré, scène FR3DV2-4) ; on coupe à 0,575, au
#    milieu de la seconde plage : 2,4 cm de membrure de plus remplacés par le fût, 145° libres.
COUPE_OEIL = {"bras": 0.575, "avant_bras": 0.375}
# Longueur (cm à 1,60 m) dont chaque fût dépasse le plan de coupe dans le moignon de Dummy 13. Le haut de
# l'avant-bras est une fourche (deux plaques de 1 mm, la fente de l'ancien clip) jusqu'à y = −0,50 : le
# fût passe entre les plaques et entre de 0,5 cm dans la membrure pleine (y = −0,545).
RECOUVREMENT = {"bras": 0.5, "avant_bras": 2.0}


@dataclass(frozen=True)
class Parametres:
    angle_port_deg: float = ANGLE_PORT_COUDE_DEG
    part_humerale: float = PART_HUMERALE
    rayon_axe: float = 0.5           # goupille Ø10 mm
    jeu_radial: float = 0.03         # 0,3 mm entre alésage du tenon et goupille
    jeu_axial: float = 0.05          # 0,5 mm entre chaque face du tenon et sa joue
    largeur_tenon: float = 2.4       # le long de l'axe
    rayon_tenon: float = 1.8         # = rayon des joues : Ø3,6 cm < profondeur du coude 6,41 cm
    epaisseur_joue: float = 0.8
    depassement_axe: float = 0.15    # la goupille dépasse de chaque joue
    rayon_pont: float = 0.8
    rayon_fut_bras: float = 0.8
    rayon_fut_avant_bras: float = 0.8
    rayon_bec: float = 0.45
    butee_flexion_deg: float = 145.0   # réglable : fixe la position du pont
    butee_extension_deg: float = 1.0   # hyperextension tolérée avant que le bec touche le pont
    segments: int = 64

    @property
    def beta_deg(self) -> float:
        """Inclinaison de l'axe sur la perpendiculaire au bras."""
        return self.part_humerale * self.angle_port_deg

    @property
    def largeur_chape(self) -> float:
        return self.largeur_tenon + 2 * (self.jeu_axial + self.epaisseur_joue)

    @property
    def distance_pont(self) -> float:
        """Distance axe -> pont telle que le fût de l'avant-bras touche le pont à la butée de flexion."""
        phi = math.radians(180.0 - self.butee_flexion_deg)
        return (self.rayon_pont + self.rayon_fut_avant_bras) / math.sin(phi)


PARAMS = Parametres()


@dataclass(frozen=True)
class AmincissementJoue:
    """FR3DV2-39, secteur 10 du coude (PR #53, décision de Pepper du 14/12/2026) : amincissement LOCAL de la joue
    latérale, par sa face latérale (celle qui regarde le couloir de la bouche des lames ; la face médiale, côté tenon,
    n'est pas touchée : jeu axial inchangé). Matière retirée là où

        s > j1 − profondeur · c_ρ(ρ) · c_α(α)

    s le long de k depuis le centre, ρ la distance à l'axe, α l'angle autour de k compté de e1 vers e2 (axes_gauche) ;
    c_ρ : 0 jusqu'à rho_debut, rampe cosinus jusqu'à 1 à rho_plein, 1 jusqu'au bord ; c_α : 1 sur `arc_deg` (l'arc
    de la joue que la fenêtre de la bouche balaie sur la course −1° → 145°, + 15° de chaque côté), rampe cosinus à 0 sur
    `rampe_deg` au-delà. Mesure : docs/FR3DV2-39-s10-v1-036.md, brutes v1_joue_T036.json (`arc`). Hors de la bande
    ρ ≥ rho_debut et hors de l'arc et de ses rampes, la joue est celle de `Parametres` (pas d'amincissement global).
    Ce n'est PAS un champ de `Parametres` : les butées, la charnière et l'empreinte des scènes Blender n'en dépendent
    pas (la joue n'intervient dans aucune butée ; la matière est seulement retirée)."""
    profondeur_cm: float = 0.36
    rho_debut_cm: float = 1.40
    rho_plein_cm: float = 1.60
    arc_deg: tuple[float, float] = (-319.352, -41.394)
    rampe_deg: float = 10.0
    pas_deg: float = 1.0           # maillage : pas angulaire (la joue ronde garde `segments`)
    pas_rampe_rho: int = 8         # maillage : nœuds de la rampe en ρ


AMINCISSEMENT_JOUE = AmincissementJoue()


def _rampe_cos(u: float) -> float:
    u = min(max(u, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * u)


def profondeur_amincissement(rho: float, alpha_deg: float, a: AmincissementJoue = AMINCISSEMENT_JOUE) -> float:
    """Profondeur retirée sur la face latérale de la joue au point (ρ, α), cm."""
    a0, a1 = a.arc_deg
    mid, half = (a0 + a1) / 2, (a1 - a0) / 2
    d = abs(((alpha_deg - mid) + 540.0) % 360.0 - 180.0)
    c_ang = 1.0 - _rampe_cos((d - half) / a.rampe_deg)
    c_rho = _rampe_cos((rho - a.rho_debut_cm) / (a.rho_plein_cm - a.rho_debut_cm))
    return a.profondeur_cm * c_rho * c_ang


def joue_laterale_amincie(p: Parametres = PARAMS, a: AmincissementJoue = AMINCISSEMENT_JOUE):
    """Maillage fermé de la joue latérale amincie, côté gauche, au repère du monde (extension) : le profil méridien
    (r_axe, j0) → (r_tenon, j0) → (r_tenon, j1 − D) → face latérale amincie → (rho_debut, j1) → (r_axe, j1), balayé
    autour de k au pas `pas_deg`."""
    from fr3d.mesh.maillage import Maillage
    O = centre_gauche()
    ax = axes_gauche(p)
    k, e1, e2 = ax["k"], ax["e1"], ax["e2"]
    j0 = p.largeur_tenon / 2 + p.jeu_axial
    j1 = j0 + p.epaisseur_joue
    r0, r1 = p.rayon_axe, p.rayon_tenon
    n_rampe = max(2, a.pas_rampe_rho)
    rhos = [r1, a.rho_plein_cm] + [a.rho_plein_cm - (a.rho_plein_cm - a.rho_debut_cm) * i / n_rampe
                                    for i in range(1, n_rampe + 1)]
    n_a = int(round(360.0 / a.pas_deg))
    sommets = []
    profil_n = None
    for j in range(n_a):
        al = 360.0 * j / n_a - 180.0
        t = math.radians(al)
        d = add(scale(e1, math.cos(t)), scale(e2, math.sin(t)))
        prof = [(r0, j0), (r1, j0)] + [(r, j1 - profondeur_amincissement(r, al, a)) for r in rhos] + [(r0, j1)]
        profil_n = len(prof)
        for r, s in prof:
            sommets.append(add(O, add(scale(k, s), scale(d, r))))

    def idx(i, j):
        return (j % n_a) * profil_n + (i % profil_n)

    faces = [(idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)) for j in range(n_a) for i in range(profil_n)]
    m = Maillage(tuple(sommets), tuple(faces))
    if m.volume() < 0:
        m = Maillage(m.sommets, tuple(tuple(reversed(f)) for f in m.faces))
    return m


def echelle() -> float:
    return d13.TAILLE_REFERENCE_CM / d13.figurine().hauteur


def centre_gauche() -> Vec:
    """Centre de la charnière, côté gauche : milieu de l'ancien clip de Dummy 13, cm à 1,60 m."""
    return tuple(c * echelle() for c in d13.figurine().reperes["coude"])


def centre(cote: str) -> Vec:
    x, y, z = centre_gauche()
    return (x, y, z) if cote == "L" else (-x, y, z)


def longueur_fut(segment: str) -> float:
    """Axe de la charnière -> plan de coupe de la membrure de Dummy 13 ("bras" ou "avant_bras"), cm."""
    return (d13.ENTRAXE_CHARNIERE / 2 + COUPE_OEIL[segment]) * echelle()


# --- Axes, côté gauche -----------------------------------------------------------------------------
def axes_gauche(p: Parametres = PARAMS) -> dict[str, Vec]:
    """a (bras), f (avant-bras en extension), k (charnière), e1 / e2 : base du plan de rotation."""
    al, be = math.radians(p.angle_port_deg), math.radians(p.beta_deg)
    a = (0.0, 0.0, 1.0)
    f = (math.sin(al), 0.0, -math.cos(al))
    k = (math.cos(be), 0.0, math.sin(be))
    e1 = unit(sub(a, scale(k, dot(a, k))))   # a projeté dans le plan de rotation : le pont est là
    e2 = cross(k, e1)                         # vers l'avant (−Y) : sens de la flexion
    return {"a": a, "f": f, "k": k, "e1": e1, "e2": e2}


def _axe_flexion_gauche(p: Parametres = PARAMS) -> Vec:
    k = axes_gauche(p)["k"]
    return (-k[0], -k[1], -k[2])  # main droite autour de −k : l'avant-bras passe devant (−Y)


def mouvements(p: Parametres = PARAMS) -> list[Mouvement]:
    kf = _axe_flexion_gauche(p)
    return [
        Mouvement("flexion", kf, 145.0),                                  # FR3DV2-4 : 0–145°
        Mouvement("hyperextension", (-kf[0], -kf[1], -kf[2]), 0.0),       # « sans hyperextension »
    ]


MOUVEMENTS = mouvements()
PRECISION_AMPLITUDE_DEG = 0.1  # la butée d'extension est de l'ordre du degré : on la mesure au dixième


def _polaire(p: Parametres, phi_deg: float) -> Vec:
    ax = axes_gauche(p)
    t = math.radians(phi_deg)
    return add(scale(ax["e1"], math.cos(t)), scale(ax["e2"], math.sin(t)))


def angle_bec_deg(p: Parametres = PARAMS) -> float:
    """Position angulaire du bec (négatif = en arrière du pont) : il touche le pont après
    `butee_extension_deg` d'hyperextension."""
    return -(math.degrees(math.asin((p.rayon_pont + p.rayon_bec) / p.distance_pont)) + p.butee_extension_deg)


def _pieces_gauche(p: Parametres, amincissement: AmincissementJoue | None = AMINCISSEMENT_JOUE
                   ) -> list[tuple[str, str, object]]:
    O = centre_gauche()
    ax = axes_gauche(p)
    a, f, k, e1 = ax["a"], ax["f"], ax["k"], ax["e1"]
    seg = p.segments
    demi_t = p.largeur_tenon / 2
    j0, j1 = demi_t + p.jeu_axial, demi_t + p.jeu_axial + p.epaisseur_joue
    dp = p.distance_pont
    L_b, L_ab = (longueur_fut(k) + RECOUVREMENT[k] for k in ("bras", "avant_bras"))
    pont_c = add(O, scale(e1, dp))
    out = [
        # --- femelle : humérus
        ("axe", "humerus", oriente(cylindre(p.rayon_axe, -(j1 + p.depassement_axe), j1 + p.depassement_axe, seg), k, O)),
        # FR3DV2-39 secteur 10 (#53) : joue latérale amincie localement par sa face latérale (AMINCISSEMENT_JOUE)
        ("joue_laterale", "humerus", joue_laterale_amincie(p, amincissement) if amincissement is not None
         else oriente(tube(p.rayon_axe, p.rayon_tenon, j0, j1, seg), k, O)),
        ("joue_mediale", "humerus", oriente(tube(p.rayon_axe, p.rayon_tenon, -j1, -j0, seg), k, O)),
        ("pont", "humerus", oriente(cylindre(p.rayon_pont, -j1, j1, seg // 2), k, pont_c)),
        ("fut_bras", "humerus", oriente(cylindre(p.rayon_fut_bras, 0.0, L_b - dp, seg // 2), a, pont_c)),
    ]
    # bras de chape : dans l'épaisseur de chaque joue (plan perpendiculaire à k), du centre au pont
    r_bc = p.epaisseur_joue / 2
    for nom, sg in (("bras_chape_lateral", 1.0), ("bras_chape_medial", -1.0)):
        c = add(O, scale(k, sg * (j0 + r_bc)))
        out.append((nom, "humerus", oriente(cylindre(r_bc, 0.0, dp, seg // 2), e1, c)))
    # --- mâle : avant-bras
    r_al = p.rayon_axe + p.jeu_radial
    out += [
        ("tenon", "avant_bras", oriente(tube(r_al, p.rayon_tenon, -demi_t, demi_t, seg), k, O)),
        ("fut_avant_bras", "avant_bras",
         oriente(cylindre(p.rayon_fut_avant_bras, r_al + 0.25, L_ab, seg // 2), f, O)),
        ("bec", "avant_bras",
         oriente(cylindre(p.rayon_bec, r_al + 0.25, dp, seg // 2), _polaire(p, angle_bec_deg(p)), O)),
    ]
    return out


def pieces(cote: str, p: Parametres = PARAMS, amincissement: AmincissementJoue | None = AMINCISSEMENT_JOUE
           ) -> list[Piece]:
    """Le côté gauche est construit, le droit est son miroir par le plan X = 0. `amincissement=None` : la joue
    latérale pleine de `Parametres` (ce que les scènes gelées d'avant FR3DV2-39 ont vu)."""
    out = []
    for nom, os_, m in _pieces_gauche(p, amincissement):
        if cote == "R":
            m = m.miroir_x()
        out.append(Piece(nom_piece("sq", "coude", nom, cote), nom_os(os_, cote), m))
    return sorted(out, key=lambda q: q.nom)


def os_du_module(cote: str) -> dict[str, tuple[Vec, Vec]]:
    """Têtes et queues des deux os, au repos (extension), cm à 1,60 m."""
    s = echelle()
    r = d13.figurine().reperes
    sg = 1.0 if cote == "L" else -1.0
    ep = (sg * r["epaule"][0] * s, r["epaule"][1] * s, r["epaule"][2] * s)
    O = centre(cote)
    ax = axes_gauche()
    f = ax["f"] if cote == "L" else (-ax["f"][0], ax["f"][1], ax["f"][2])
    poignet = add(O, scale(f, (r["coude"][2] - r["poignet"][2]) * s))
    return {"humerus": (ep, O), "avant_bras": (O, poignet)}


def controles_propres(cote: str, p: Parametres = PARAMS) -> list[str]:
    erreurs = []
    fl = fleche_corde(p.rayon_axe + p.jeu_radial, p.segments) + fleche_corde(p.rayon_axe, p.segments)
    if p.jeu_radial <= 2.0 * fl:
        erreurs.append(f"jeu radial {p.jeu_radial} cm <= 2 x flèche de corde ({2 * fl:.5f} cm)")
    if p.jeu_axial <= 0.0 or p.jeu_radial <= 0.0:
        erreurs.append("jeu nul : contact dur")
    if not 0.0 < p.part_humerale < 1.0 or p.angle_port_deg <= 0.0:
        erreurs.append("axe non incliné sur l'une des deux pièces : l'angle de port ne vient pas de l'obliquité")
    dp = p.distance_pont
    if dp - p.rayon_pont <= p.rayon_tenon + p.jeu_axial:
        erreurs.append(f"pont à {dp:.3f} cm : il coupe la course du tenon (r {p.rayon_tenon})")
    if p.rayon_fut_avant_bras + p.jeu_axial >= p.largeur_tenon / 2 + p.jeu_axial:
        erreurs.append("fût d'avant-bras plus large que le tenon : il frotterait sur les joues")
    if 2 * p.rayon_tenon >= 6.41:
        erreurs.append("charnière plus profonde que le coude de la silhouette (6,41 cm)")
    if longueur_fut("bras") <= dp + p.rayon_pont:
        erreurs.append("le fût du bras ne sort pas du pont avant la coupe de la membrure")
    return erreurs
