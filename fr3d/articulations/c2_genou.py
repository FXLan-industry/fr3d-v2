"""C2 — Genou : une charnière, un seul degré de liberté, axe derrière la ligne de charge (FR3DV2-4, étape 5, PR B).

STATUT PROVISOIRE : le mécanisme est complet et mesuré, Tony le valide sur images.

Principe. Une charnière pure (pas de rotule) : le tibia tourne autour d'un axe horizontal, perpendiculaire au plan de
profil, posé 2,5 mm DERRIÈRE la ligne hanche–cheville (`jambe.RECUL_AXE_GENOU_CM`, distance signée contrôlée). Une
charge qui passe par la hanche et la cheville passe donc DEVANT l'axe : elle pousse le genou en extension, et la
butée d'extension la reprend — c'est ce qui fait tenir la jambe tendue, comme chez l'humain. Ici « tenir » est
GÉOMÉTRIQUE : la chaîne n'a pas d'effort (aucune masse, aucun couple), on vérifie la position de l'axe, pas un
équilibre.

« Charnière + vis » (feuille de route) : TRANCHÉ — la vis est une VIS DE SERRAGE, pas une rotation axiale du tibia.
L'axe de la charnière est une vis à épaulement (`vis_axe`, `tete_vis`, `ecrou`) qui serre les joues : elle règle la
friction qui fait tenir une pose. Une rotation axiale du tibia en flexion serait un second degré de liberté ; la
décision de l'étape 5 est « un degré de liberté » — elle n'est pas construite.

Valgus : une charnière n'a pas de valgus. On le mesure sur l'AXE de la charnière : son écart à l'horizontale, et son
écart à la perpendiculaire de l'axe mécanique (hanche -> cheville), tous deux 0° par construction (contrôlés). L'angle
visible des cuisses (genoux rapprochés) est renvoyé aux COQUES, pas au squelette.

Pièces (mâle / femelle) :
- femelle, os fémur : chape = deux joues (`joue_laterale`, `joue_mediale`) portées par deux bras (`bras_chape_*`),
  réunis par la butée (`pont_butee`) d'où part le fût du fémur (`fut_femur`) vers la cuisse de Dummy 13 ; la vis
  (`vis_axe`, `tete_vis` côté latéral, `ecrou` côté médial) traverse les joues ;
- mâle, os tibia : tenon percé (`tenon`) qui tourne sur la vis avec un jeu radial, entre les joues avec un jeu axial ;
  il porte le fût du tibia (`fut_tibia`) vers le tibia de Dummy 13 et le bec d'extension (`bec`).
Emboîtement : le tenon est pris entre les deux joues et enfilé sur la vis : il ne peut que tourner.

Butées, chacune sur une SURFACE DÉDIÉE (jamais l'axe) : en flexion, le fût du tibia vient sur `pont_butee` à
`butee_flexion_deg` ; en extension, le bec vient sur `pont_butee` à `butee_extension_deg` au-delà du repos — le jeu
de la butée, pas une hyperextension (la jambe debout est déjà en butée « géométrique », axe derrière la ligne).

Sections : proportionnées au genou de la silhouette (profondeur 10,82 cm, mesures_silhouette.json,
`section_genou_profondeur`), pas recopiées de Dummy 13 (son clip double fait 11,3 cm de haut à 1,60 m).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from fr3d.articulations import jambe as J
from fr3d.articulations.base import Fiche, Mouvement, Piece
from fr3d.conventions import nom_os, nom_piece
from fr3d.mesh.maillage import Vec, add, cross, dot, scale
from fr3d.mesh.primitives import cylindre, fleche_corde, oriente, tube

FICHE = Fiche(
    code="C2",
    slug="genou",
    titre="Genou",
    statut="provisoire",
    os_fixe="femur",
    os_mobile="tibia",
)

SECTION_GENOU_CM = 10.824   # mesures_silhouette.json, section_genou_profondeur (côté gauche)
AXE = (1.0, 0.0, 0.0)       # axe de la charnière, côté gauche : horizontal, perpendiculaire au plan de profil


@dataclass(frozen=True)
class Parametres:
    rayon_axe: float = 0.6            # vis Ø 12 mm
    jeu_radial: float = 0.03          # 0,3 mm alésage du tenon / vis
    jeu_axial: float = 0.05           # 0,5 mm entre chaque face du tenon et sa joue
    largeur_tenon: float = 3.0
    rayon_tenon: float = 2.0          # Ø 4,0 cm < profondeur du genou 10,82 cm
    epaisseur_joue: float = 0.9
    depassement_vis: float = 0.15
    rayon_tete_vis: float = 1.0
    epaisseur_tete_vis: float = 0.4
    rayon_ecrou: float = 0.95
    epaisseur_ecrou: float = 0.5
    rayon_pont: float = 1.0
    rayon_fut_femur: float = 1.2
    rayon_fut_tibia: float = 1.2
    rayon_bec: float = 0.5
    butee_flexion_deg: float = 141.0   # cible 0–140° (FR3DV2-4)
    butee_extension_deg: float = 0.5   # le jeu de la butée d'extension, au-delà du repos (aucune hyperextension visée)
    segments: int = 64

    @property
    def j0(self) -> float:
        return self.largeur_tenon / 2 + self.jeu_axial

    @property
    def j1(self) -> float:
        return self.j0 + self.epaisseur_joue

    @property
    def r_alesage(self) -> float:
        return self.rayon_axe + self.jeu_radial


PARAMS = Parametres()


def centre(cote: str) -> Vec:
    return J.genou(cote)


def directions(cote: str = "L") -> dict[str, Vec]:
    """a : vers la hanche (fémur) ; f : vers la cheville (tibia) ; e1 = a ; e2 = X × a (sens où la flexion fait
    passer un vecteur du tibia qui pointe vers le haut)."""
    a = J.direction(J.genou(cote), J.hanche(cote))
    f = J.direction(J.genou(cote), J.cheville(cote))
    e2 = cross(AXE, a)
    return {"a": a, "f": f, "e1": a, "e2": e2}


def _angle_polaire(v: Vec, d: dict) -> float:
    """Angle (degrés, 0..360) d'un vecteur du plan de profil, depuis e1 vers e2."""
    return math.degrees(math.atan2(dot(v, d["e2"]), dot(v, d["e1"]))) % 360.0


def _polaire(phi_deg: float, d: dict) -> Vec:
    t = math.radians(phi_deg)
    return add(scale(d["e1"], math.cos(t)), scale(d["e2"], math.sin(t)))


def angle_tibia_deg() -> float:
    """Position angulaire du tibia au repos (≈ 179,2° : la jambe debout, axe derrière la ligne, est 0,8° au-delà de
    l'alignement fémur / tibia)."""
    return _angle_polaire(directions()["f"], directions())


def distance_pont(p: Parametres = PARAMS) -> float:
    """Distance axe -> pont telle que le fût du tibia touche le pont à la butée de flexion : la flexion fait tourner
    le tibia de φ_f vers 360° (le pont est à 0°)."""
    reste = 360.0 - angle_tibia_deg() - p.butee_flexion_deg
    return (p.rayon_pont + p.rayon_fut_tibia) / math.sin(math.radians(reste))


def angle_bec_deg(p: Parametres = PARAMS) -> float:
    """Le bec est devant le pont (sens de la flexion) : l'hyperextension le ramène sur le pont après
    `butee_extension_deg`."""
    return math.degrees(math.asin((p.rayon_pont + p.rayon_bec) / distance_pont(p))) + p.butee_extension_deg


def mouvements(p: Parametres = PARAMS) -> list[Mouvement]:
    return [
        Mouvement("flexion", AXE, 140.0),                     # le tibia part en arrière (+Y)
        Mouvement("extension", (-AXE[0], -AXE[1], -AXE[2]), 0.0),   # « pas d'hyperextension »
    ]


MOUVEMENTS = mouvements()
PRECISION_AMPLITUDE_DEG = 0.1


def longueur_fut(segment: str) -> float:
    d = directions()
    if segment == "femur":
        return J.longueur_jusqu_au_moignon(J.genou("L"), d["a"], J.moignon_cuisse_bas())
    return J.longueur_jusqu_au_moignon(J.genou("L"), d["f"], J.moignon_tibia_haut())


def _pieces_gauche(p: Parametres) -> list[tuple[str, str, object]]:
    O = J.genou("L")
    d = directions()
    k, a, f = AXE, d["a"], d["f"]
    seg = p.segments
    j0, j1 = p.j0, p.j1
    dp = distance_pont(p)
    pont_c = add(O, scale(a, dp))
    xv = j1 + p.depassement_vis
    out = [
        # --- femelle : fémur
        ("vis_axe", "femur", oriente(cylindre(p.rayon_axe, -xv, xv, seg), k, O)),
        ("tete_vis", "femur", oriente(cylindre(p.rayon_tete_vis, j1, j1 + p.epaisseur_tete_vis, seg), k, O)),
        ("ecrou", "femur", oriente(cylindre(p.rayon_ecrou, -j1 - p.epaisseur_ecrou, -j1, 6), k, O)),
        ("joue_laterale", "femur", oriente(tube(p.rayon_axe, p.rayon_tenon, j0, j1, seg), k, O)),
        ("joue_mediale", "femur", oriente(tube(p.rayon_axe, p.rayon_tenon, -j1, -j0, seg), k, O)),
        ("pont_butee", "femur", oriente(cylindre(p.rayon_pont, -j1, j1, seg // 2), k, pont_c)),
        ("fut_femur", "femur", oriente(cylindre(p.rayon_fut_femur, 0.0, longueur_fut("femur") - dp, seg // 2), a, pont_c)),
    ]
    r_bc = p.epaisseur_joue / 2
    for nom, sg in (("bras_chape_lateral", 1.0), ("bras_chape_medial", -1.0)):
        c = add(O, scale(k, sg * (j0 + r_bc)))
        out.append((nom, "femur", oriente(cylindre(r_bc, 0.0, dp, seg // 2), a, c)))
    # --- mâle : tibia
    out += [
        ("tenon", "tibia", oriente(tube(p.r_alesage, p.rayon_tenon, -p.largeur_tenon / 2, p.largeur_tenon / 2, seg), k, O)),
        ("fut_tibia", "tibia", oriente(cylindre(p.rayon_fut_tibia, p.r_alesage + 0.25, longueur_fut("tibia"), seg // 2), f, O)),
        ("bec", "tibia", oriente(cylindre(p.rayon_bec, p.r_alesage + 0.25, dp, seg // 2), _polaire(angle_bec_deg(p), d), O)),
    ]
    return out


def pieces(cote: str, p: Parametres = PARAMS) -> list[Piece]:
    out = []
    for nom, os_, m in _pieces_gauche(p):
        if cote == "R":
            m = m.miroir_x()
        out.append(Piece(nom_piece("sq", "genou", nom, cote), nom_os(os_, cote), m))
    return sorted(out, key=lambda q: q.nom)


def os_du_module(cote: str) -> dict[str, tuple[Vec, Vec]]:
    return {"tibia": (J.genou(cote), J.cheville(cote))}


def valgus_deg() -> dict[str, float]:
    """Le valgus mesuré sur l'axe de la charnière : écart à l'horizontale et à la perpendiculaire de l'axe
    mécanique (degrés). Une charnière n'a pas de valgus : les deux valent 0 par construction."""
    k = AXE
    m = J.axe_mecanique("L")
    return {"axe_horizontale_deg": abs(math.degrees(math.asin(max(-1.0, min(1.0, k[2]))))),
            "axe_perpendiculaire_axe_mecanique_deg": abs(math.degrees(math.asin(max(-1.0, min(1.0, dot(k, m))))))}


def controles_propres(cote: str, p: Parametres = PARAMS) -> list[str]:
    erreurs = []
    fl = fleche_corde(p.r_alesage, p.segments) + fleche_corde(p.rayon_axe, p.segments)
    if p.jeu_radial <= 2.0 * fl:
        erreurs.append(f"jeu radial {p.jeu_radial} cm <= 2 x flèche de corde ({2 * fl:.5f} cm)")
    if p.jeu_axial <= 0.0 or p.jeu_radial <= 0.0:
        erreurs.append("jeu nul : contact dur")
    dp = distance_pont(p)
    if dp - p.rayon_pont <= p.rayon_tenon + p.jeu_axial:
        erreurs.append(f"pont à {dp:.3f} cm : il coupe la course du tenon (r {p.rayon_tenon})")
    if p.rayon_fut_tibia >= p.largeur_tenon / 2:
        erreurs.append("fût du tibia plus large que le tenon : il frotterait sur les joues")
    if 2 * p.rayon_tenon > SECTION_GENOU_CM / 2:
        erreurs.append(f"charnière Ø {2 * p.rayon_tenon} cm > moitié de la profondeur du genou ({SECTION_GENOU_CM / 2:.2f})")
    if not 0.0 < p.butee_extension_deg <= 1.0:
        erreurs.append(f"butée d'extension {p.butee_extension_deg}° : hors de ]0 ; 1°] (jeu de butée, pas d'hyperextension)")
    ds = J.distance_signee_genou_ligne()
    if not 0.2 <= ds <= 0.3:
        erreurs.append(f"axe du genou à {ds:+.4f} cm de la ligne hanche–cheville (attendu 0,2 à 0,3 cm derrière)")
    v = valgus_deg()
    if max(v.values()) > 1e-6:
        erreurs.append(f"axe de charnière incliné : {v}")
    for seg, moignon, membrure, r in (("femur", J.moignon_cuisse_bas(), "cuisse", p.rayon_fut_femur),
                                      ("tibia", J.moignon_tibia_haut(), "tibia", p.rayon_fut_tibia)):
        d = directions()["a" if seg == "femur" else "f"]
        if not J.fut_dans_membrure(J.genou("L"), d, moignon, r, membrure):
            erreurs.append(f"le fût du {seg} sort de la membrure de Dummy 13")
    if longueur_fut("femur") <= dp + p.rayon_pont:
        erreurs.append("le fût du fémur ne sort pas du pont avant la cuisse")
    return erreurs
