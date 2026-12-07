"""C4 — Orteils : une charnière métatarso-phalangienne (MTP) sur l'axe transverse des 1re et 2e têtes (FR3DV2-4, étape 6).

STATUT PROVISOIRE : le mécanisme est complet et mesuré, Tony le valide sur images.

Axe (décision 4 de la critique, tranchée). L'axe est l'AXE TRANSVERSE qui passe par les têtes des 1er et 2e
métatarsiens (Bojsen-Møller 1979, J Anat 129:165–176, « high gear ») : dans le repère du squelette, parallèle à X, à
la position (y, z) de la tête du 1er métatarsien — `fr3d.articulations.c3_cheville.tete_metatarsiens`, le bout de la
barre `avant_pied` de C3. L'axe oblique des têtes 2 à 5 (« low gear ») n'est PAS construit : dette écrite
(docs/modules/C4-orteils.md). La ligne de coupe des coques suit cet axe transverse.

Tête des métatarsiens : la mesure sur la silhouette est « non mesurable » (protocole et décision :
docs/FR3DV2-4-etape6-c4.md, artefact fr3d/exploration/mesures_pied.json) ; la position reste l'hypothèse source de C3
(73 % de la longueur du pied depuis le talon, z = 1,8 cm), contrôlée par le build.

Amplitudes (décision 5) :
- `extension` (les orteils montent) : cible 60°, butée à 61° — environ 1° de marge, comme C3 (51° pour 50°). 45° est
  le MINIMUM FONCTIONNEL de la marche, pas l'amplitude humaine : il n'est pas la cible ;
- `flexion` (les orteils descendent) : BUTÉE EXPLICITE à 0° (cible 0°, butée au jeu de 0,5°, comme l'extension du
  genou C2). Pied levé, rien ne retient l'orteil : sans cette butée il passerait sous la semelle.

Pièces (mâle / femelle) — C3 n'est pas modifié :
- pied (fixe), MÂLE : un tenon plein (`tenon`) centré sur l'axe, où entre la barre `avant_pied` de C3 (même os, le
  recouvrement est voulu), l'axe (`axe`) qui le traverse, et la butée (`pont_butee`) : une traverse parallèle à
  l'axe, à `distance_pont` de l'axe, relevée de 35° au-dessus de la barre `avant_pied` et portée par un bras
  (`bras_pont`) dans le plan médian du tenon. Posée sur la barre, le bec de flexion pointait vers le sol à
  l'extension 61° pied à plat (0,09 cm au-dessus de z = 0, mesuré dans la scène) : une coque serait passée dessous ;
- orteils (mobile), FEMELLE : deux joues percées (`joue_laterale`, `joue_mediale`) qui tournent sur l'axe de part et
  d'autre du tenon (jeu axial), une traverse avant (`pont_avant`) qui les réunit devant le tenon, la barre des
  phalanges (`phalanges`) jusqu'au bout des orteils, et quatre becs (`bec_extension_*`, `bec_flexion_*`), un par joue
  et par sens, qui viennent sur `pont_butee`.
Emboîtement : les joues sont enfilées sur l'axe et prises de part et d'autre du tenon : elles ne peuvent que tourner.
Chaque butée porte sur une surface dédiée (becs contre `pont_butee`), jamais sur l'axe.

Inclinaison du pied au repos (décision 8) : `INCLINAISON_PIED_REPOS_DEG` = 0 — repos pied à plat, talon à 0. Un talon
plus haut se règle par ce paramètre, sans reconstruire l'articulation : `pose_talon(alpha)` donne la pose (flexion
plantaire de la cheville et extension des orteils de alpha, le pied pivote sur la tête des métatarsiens qui reste au
sol) et `hauteur_talon(alpha)` le talon atteint.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from fr3d.articulations import c3_cheville as C3
from fr3d.articulations import jambe as J
from fr3d.articulations.base import Fiche, Mouvement, Piece
from fr3d.conventions import nom_os, nom_piece
from fr3d.mesh.maillage import Vec, add, cross, dot, norm, scale, sub, unit
from fr3d.mesh.primitives import cylindre, fleche_corde, oriente, sphere, tube

FICHE = Fiche(
    code="C4",
    slug="orteils",
    titre="Orteils",
    statut="provisoire",
    os_fixe="pied",
    os_mobile="orteils",
)

AXE = (1.0, 0.0, 0.0)                 # axe transverse des 1re et 2e têtes, côté gauche (décision 4)
INCLINAISON_PIED_REPOS_DEG = 0.0      # décision 8 : repos pied à plat, talon à 0 (paramètre documenté)
CIBLE_EXTENSION_DEG = 60.0            # décision 5
MINIMUM_FONCTIONNEL_MARCHE_DEG = 45.0  # décision 5 : minimum de la marche, PAS la cible


@dataclass(frozen=True)
class Parametres:
    rayon_axe: float = 0.25
    jeu_radial: float = 0.03
    jeu_axial: float = 0.05
    largeur_tenon: float = 1.6         # > Ø de la barre avant_pied de C3 (1,2 cm) : elle y entre
    rayon_tenon: float = 0.9
    epaisseur_joue: float = 0.5
    rayon_joue: float = 1.1            # bas des joues à 0,7 cm du sol au repos (tête à z = 1,8)
    depassement_axe: float = 0.1
    distance_pont: float = 1.7         # pont_butee, derrière l'axe
    angle_pont_deg: float = -35.0      # position du pont depuis la barre avant_pied (négatif = vers le haut) : posé
    #                                    sur la barre (0°), le bec de flexion pointait vers le sol à l'extension
    #                                    61° pied à plat (0,09 cm du sol) ; relevé de 35°, il en reste à 0,47 cm
    rayon_pont: float = 0.4
    rayon_bras_pont: float = 0.3       # bras du pont, dans le plan médian du tenon (entre les joues)
    rayon_bec: float = 0.22
    distance_pont_avant: float = 1.5   # pont_avant, devant l'axe, vers le bout des orteils
    rayon_pont_avant: float = 0.4
    rayon_phalanges: float = 0.45
    # bout des orteils (centre du bout de la barre, cm, repère squelette, côté gauche) : silhouette mesurée
    # (mesures_pied.json, profil à 0,92 L : dessous 0,14, dessus 2,00 cm -> milieu ≈ 1,0) ; le bout reste 0,45 cm
    # derrière le bout des orteils de la silhouette (y −22,91) une fois le rayon de la barre compté
    bout_orteils_y: float = -22.0
    bout_orteils_z: float = 1.0
    butee_extension_deg: float = 61.0  # cible 60° + ~1° (comme C3 : 51° pour 50°)
    butee_flexion_deg: float = 0.5     # butée explicite à 0° : le jeu de la butée (comme l'extension de C2)
    segments: int = 48

    @property
    def r_alesage(self) -> float:
        return self.rayon_axe + self.jeu_radial

    @property
    def j0(self) -> float:
        return self.largeur_tenon / 2 + self.jeu_axial

    @property
    def j1(self) -> float:
        return self.j0 + self.epaisseur_joue


PARAMS = Parametres()


def mouvements(p: Parametres = PARAMS) -> list[Mouvement]:
    return [
        # extension : les orteils montent (comme la flexion dorsale de C3 : autour de −X, côté gauche)
        Mouvement("extension", (-AXE[0], -AXE[1], -AXE[2]), CIBLE_EXTENSION_DEG),
        # flexion : les orteils descendent ; cible 0° — la butée explicite
        Mouvement("flexion", AXE, 0.0),
    ]


MOUVEMENTS = mouvements()
PRECISION_AMPLITUDE_DEG = 0.1
PAS_AMPLITUDE_DEG = 2.0


def centre(cote: str) -> Vec:
    """Centre de la MTP : la tête du 1er métatarsien (bout de la barre avant_pied de C3), sur l'axe transverse."""
    return C3.tete_metatarsiens(cote)


def bout_orteils(cote: str = "L", p: Parametres = PARAMS) -> Vec:
    x = J.cheville("L")[0]
    return J._miroir((x, p.bout_orteils_y, p.bout_orteils_z), cote)


def repere(p: Parametres = PARAMS) -> dict:
    """e1 : de la tête vers le noeud de C3, le long de la barre avant_pied (le pont est là) ; e2 = k_ext × e1 : sens
    où l'extension fait tourner un vecteur des orteils ; t : vers le bout des orteils."""
    M = centre("L")
    v = sub(C3.noeud("L"), M)
    e1 = unit(sub(v, scale(AXE, dot(v, AXE))))   # dans le plan perpendiculaire à l'axe
    k_ext = MOUVEMENTS[0].axe_gauche
    e2 = cross(k_ext, e1)
    return {"e1": e1, "e2": e2, "t": unit(sub(bout_orteils("L", p), M)), "k": AXE}


def _polaire(phi_deg: float, r: dict) -> Vec:
    t = math.radians(phi_deg)
    return add(scale(r["e1"], math.cos(t)), scale(r["e2"], math.sin(t)))


def angle_bec(p: Parametres, butee_deg: float) -> float:
    return math.degrees(math.asin((p.rayon_pont + p.rayon_bec) / p.distance_pont)) + butee_deg


def _barre(a: Vec, b: Vec, r: float, seg: int):
    v = sub(b, a)
    return oriente(cylindre(r, 0.0, norm(v), seg), v, a)


def _pieces_gauche(p: Parametres) -> list[tuple[str, str, object]]:
    M = centre("L")
    r = repere(p)
    k, e1, t = r["k"], r["e1"], r["t"]
    seg = p.segments
    xa = p.j1 + p.depassement_axe
    dp = _polaire(p.angle_pont_deg, r)
    pont = add(M, scale(dp, p.distance_pont))
    pont_av = add(M, scale(t, p.distance_pont_avant))
    out = [
        # --- pied (fixe), mâle
        ("axe", "pied", oriente(cylindre(p.rayon_axe, -xa, xa, seg), k, M)),
        ("tenon", "pied", oriente(cylindre(p.rayon_tenon, -p.largeur_tenon / 2, p.largeur_tenon / 2, seg), k, M)),
        ("pont_butee", "pied", oriente(cylindre(p.rayon_pont, -p.j1, p.j1, seg // 2), k, pont)),
        ("bras_pont", "pied", oriente(cylindre(p.rayon_bras_pont, p.rayon_tenon - 0.2, p.distance_pont, seg // 2), dp, M)),
        # --- orteils (mobile), femelle
        ("joue_laterale", "orteils", oriente(tube(p.r_alesage, p.rayon_joue, p.j0, p.j1, seg), k, M)),
        ("joue_mediale", "orteils", oriente(tube(p.r_alesage, p.rayon_joue, -p.j1, -p.j0, seg), k, M)),
        ("pont_avant", "orteils", oriente(cylindre(p.rayon_pont_avant, -p.j1, p.j1, seg // 2), k, pont_av)),
        ("phalanges", "orteils", _barre(pont_av, bout_orteils("L", p), p.rayon_phalanges, seg // 2)),
        ("bout", "orteils", sphere(p.rayon_phalanges, seg // 2, seg // 4).translate(bout_orteils("L", p))),
    ]
    # becs : un par joue et par sens. L'extension fait tourner un vecteur des orteils de e1 vers e2 : le bec qui
    # arrête l'extension est posé du côté −e2 du pont (il y revient après `butee_extension_deg`), celui de la flexion
    # du côté +e2.
    x_bec = (p.j0 + p.j1) / 2
    debut = p.rayon_joue - 0.15
    for sens, phi in (("extension", p.angle_pont_deg - angle_bec(p, p.butee_extension_deg)),
                      ("flexion", p.angle_pont_deg + angle_bec(p, p.butee_flexion_deg))):
        d = _polaire(phi, r)
        for cote_joue, sg in (("laterale", 1.0), ("mediale", -1.0)):
            c = add(M, scale(k, sg * x_bec))
            out.append((f"bec_{sens}_{cote_joue}", "orteils", oriente(cylindre(p.rayon_bec, debut, p.distance_pont, seg // 2), d, c)))
    return out


def pieces(cote: str, p: Parametres = PARAMS) -> list[Piece]:
    out = []
    for nom, os_, m in _pieces_gauche(p):
        if cote == "R":
            m = m.miroir_x()
        out.append(Piece(nom_piece("sq", "orteils", nom, cote), nom_os(os_, cote), m))
    return sorted(out, key=lambda q: q.nom)


def os_du_module(cote: str) -> dict[str, tuple[Vec, Vec]]:
    return {"orteils": (centre(cote), bout_orteils(cote))}


# ----------------------------------------------------------------------------------- talon (décision 8)
def pose_talon(alpha_deg: float) -> dict:
    """Talon levé de alpha : la cheville en flexion plantaire de alpha, les orteils en extension de alpha (ils restent
    à plat), le pied pivote sur la tête des métatarsiens qui reste au sol (la jambe reste verticale)."""
    if alpha_deg == 0:
        return {}
    return {"cheville": [("flexion_plantaire", alpha_deg)], "orteils": [("extension", alpha_deg)]}


def hauteur_talon(alpha_deg: float, cote: str = "L") -> float:
    """Élévation du talon de C3 (cm) quand le pied pivote de alpha sur la tête des métatarsiens restée au sol."""
    M, T = centre(cote), C3.talon(cote)
    d = math.hypot(T[1] - M[1], T[2] - M[2])
    a0 = math.atan2(T[2] - M[2], T[1] - M[1])
    return d * math.sin(a0 + math.radians(alpha_deg)) - (T[2] - M[2])


# ----------------------------------------------------------------------------------- contrôles
def controles_propres(cote: str, p: Parametres = PARAMS) -> list[str]:
    erreurs = []
    fl = fleche_corde(p.r_alesage, p.segments) + fleche_corde(p.rayon_axe, p.segments)
    if p.jeu_radial <= 2.0 * fl:
        erreurs.append(f"jeu radial {p.jeu_radial} cm <= 2 x flèche de corde ({2 * fl:.5f} cm)")
    if p.jeu_axial <= 0.0 or p.jeu_radial <= 0.0:
        erreurs.append("jeu nul : contact dur")
    if p.largeur_tenon <= 2 * C3.PARAMS.rayon_barre:
        erreurs.append(f"tenon ({p.largeur_tenon} cm) plus étroit que la barre avant_pied de C3 (Ø {2 * C3.PARAMS.rayon_barre})")
    if p.rayon_tenon >= p.rayon_joue:
        erreurs.append("tenon plus grand que les joues")
    if p.distance_pont - p.rayon_pont <= p.rayon_joue + p.jeu_axial:
        erreurs.append("pont de butée dans la course des joues")
    if p.distance_pont_avant - p.rayon_pont_avant <= p.rayon_tenon + p.jeu_axial:
        erreurs.append("pont avant dans la course du tenon")
    if 2 * p.rayon_bec > p.epaisseur_joue:
        erreurs.append("bec plus épais que la joue qui le porte")
    if not CIBLE_EXTENSION_DEG < p.butee_extension_deg <= CIBLE_EXTENSION_DEG + 2.0:
        erreurs.append(f"butée d'extension {p.butee_extension_deg}° : hors de ]60 ; 62°] (cible 60°, ~1° de marge)")
    if not 0.0 < p.butee_flexion_deg <= 1.0:
        erreurs.append(f"butée de flexion {p.butee_flexion_deg}° : hors de ]0 ; 1°] (butée explicite à 0°, au jeu près)")
    if abs(dot(AXE, (0.0, 1.0, 0.0))) > 1e-12 or abs(dot(AXE, (0.0, 0.0, 1.0))) > 1e-12:
        erreurs.append("axe de la MTP non transverse (décision 4 : parallèle à X)")
    M = centre("L")
    if M[2] - p.rayon_joue <= 0.0 or M[2] - p.rayon_tenon <= 0.0:
        erreurs.append("joues ou tenon sous le sol au repos")
    if p.bout_orteils_z - p.rayon_phalanges <= 0.0:
        erreurs.append("barre des phalanges sous le sol au repos")
    if INCLINAISON_PIED_REPOS_DEG != 0.0:
        erreurs.append("repos : pied à plat, talon à 0 (décision 8) ; un talon se règle par pose_talon")
    return erreurs
