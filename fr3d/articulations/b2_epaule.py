"""B2 — Épaule : une rotule (trois degrés de liberté) à cuvette ajourée (FR3DV2-4, étape 3).

STATUT LIVRÉ (`livre`) : le 2026-12-08, **Pepper** a tranché l'écart de rotation interne — « 70° est une norme de
population, pas une exigence, et 62° avec l'écart déclaré est acceptable pour notre personnage ». **Tony n'a pas encore
vu de planche de l'épaule** : s'il juge autrement, le statut revient à `provisoire`. Le mécanisme est complet et mesuré.

La rotation interne s'arrête à 62,0° pour une cible de 70° : l'écart est DÉCLARÉ (`ECARTS_DECLARES`), le corps
arrêtant le geste avant 70°. Exiger cette déclaration est un arbitrage technique de Friday (2026-12-08 : un build
échoue sur un chiffre non mesuré ou non déclaré, pas sur « l'anatomie ne va pas assez loin ») ; ce n'est ni un
jugement de design ni une validation de l'épaule.

Principe. Une rotule à cuvette pleine ne peut pas porter les amplitudes d'une épaule : une cuvette qui
retient sa bille couvre plus d'une demi-sphère, donc le col qui en sort ne balaie qu'un cône de moins de
90° — or lever le bras devant (180°), sur le côté (180°) et en arrière (50°) couvre plus d'une
demi-sphère de directions. On inverse donc la rotule et on AJOURE la cuvette :

- mâle, fixe (os clavicule) : la bille (`rotule`), centrée sur le centre d'épaule, portée par une tige
  (`tige`) horizontale dirigée vers le dedans (−X côté gauche), qui rejoint la clavicule de Dummy 13 ;
- femelle, mobile (os humérus) : une coque sphérique creuse autour de la bille (cinq pièces
  `cuvette_*`), percée de LUMIÈRES (fentes) où passe la tige ; le fût du bras (`fut_humerus`) en part.

Dans le repère du bras, lever le bras devant ou en arrière est une rotation autour de la tige : la tige
ne bouge pas dans la coque, aucune lumière n'est nécessaire, et deux BUTÉES fixes placées derrière
l'épaule (`butee_flexion`, `butee_extension`, portées par `bras_butee_*`) arrêtent le fût du bras. Lever
le bras sur le côté fait passer la tige du dedans au dehors par-dessus la bille : une lumière méridienne
(dedans, disque polaire, dehors) dont la fin est la butée d'abduction. Tourner le bras sur son axe fait
glisser la tige le long de l'équateur : une lumière équatoriale dont les deux fins sont les butées de
rotation interne et externe. Le reste de la coque — tout l'hémisphère bas et deux grandes pièces hautes —
RETIENT la bille (emboîtement : aucune translation possible au-delà du jeu, contrôlé).

Toutes les parois des lumières sont des surfaces exactes (cônes de sommet le centre, demi-plans passant
par l'axe du bras) : le jeu tige / paroi est le même tout le long d'un mouvement. Le jeu bille / coque est
radial et constant par construction (deux sphères concentriques), il est mesuré.

Sections : la coque fait Ø 5,26 cm pour un bras de 7,15 cm de profondeur sur la silhouette (artefact
fr3d/exploration/mesures_silhouette.json, `section_bras_profondeur`) ; aucune bille recopiée (la bille de
Dummy 13 ferait Ø 7,1 cm à 1,60 m).

Repère : côté gauche, bras le long du corps, le repère du bras est le repère monde (X dehors, Y arrière,
Z haut), centre = centre d'épaule de l'ossature retenue. Le côté droit est le miroir (CONVENTIONS §2).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from fr3d.articulations.base import EcartDeclare, Fiche, Mouvement, Piece
from fr3d.conventions import nom_os, nom_piece
from fr3d.exploration import dummy13 as d13
from fr3d.mesh.maillage import Vec, add, scale
from fr3d.mesh.primitives import calotte, cylindre, fleche_corde, oriente, secteur_coque, sphere

FICHE = Fiche(
    code="B2",
    slug="epaule",
    titre="Épaule",
    statut="livre",  # écart tranché par Pepper le 2026-12-08 (62° retenu, écart déclaré) ; Tony n'a pas vu B2
    os_fixe="clavicule",
    os_mobile="humerus",
)

# Raccord à l'ossature de Dummy 13 (cm de FIGURINE, repère local des pièces) : plans de coupe dans des plages
# vides de sommets, mesurées sur les STL (fr3d/blender/scene_epaule_poignet.py refuse un plan qui porte un
# sommet). Clavicule : col de la bille, y ∈ ]0,4243 ; 0,4402[ ; bras : fenêtre du pivot, y ∈ ]0,9449 ; 1,16[.
COUPE_CLAVICULE_Y = 0.432     # on garde y < 0,432 (corps de la clavicule) ; la bille Ø6 mm part
COUPE_BRAS_Y = 1.05           # on garde y < 1,05 (membrure) ; la fenêtre du pivot part
RECOUVREMENT = {"tige": 1.0, "bras": 0.5}   # cm à 1,60 m, longueur qui entre dans le moignon de Dummy 13


@dataclass(frozen=True)
class Parametres:
    rayon_rotule: float = 2.0          # bille Ø 4,0 cm
    jeu_radial: float = 0.03           # 0,3 mm bille / coque, constant
    epaisseur_cuvette: float = 0.6
    rayon_tige: float = 0.6            # tige Ø 12 mm
    jeu_lumiere: float = 0.05          # 0,5 mm tige / paroi de lumière
    demi_angle_meridien_deg: float = 30.0   # lumière méridienne (abduction), demi-ouverture en azimut
    colatitude_disque_deg: float = 42.0     # disque polaire ouvert (passage de la tige par-dessus la bille)
    # butées (degrés) : chaque paroi est placée pour que le contact ait lieu à cet angle
    butee_flexion_deg: float = 182.0
    butee_extension_deg: float = 52.0
    butee_abduction_deg: float = 182.0
    # rotation interne : 72° possibles mécaniquement, mais bras au corps et coude à 90°, le membre touche le corps
    # avant 70° (scène de l'étape 3 : 64,7° contre l'abdomen de Dummy 13 ; rejouée contre la chaîne actuelle à
    # l'étape 5 : 65,44°, fr3d/articulations/mesures_b2_b4.json) : la butée est posée avant. Écart déclaré plus bas.
    butee_rotation_interne_deg: float = 62.0
    butee_rotation_externe_deg: float = 92.0
    rayon_fut: float = 0.9             # fût du bras Ø 18 mm
    distance_butees: float = 5.0       # des butées de flexion / extension à l'axe de la tige
    rayon_butee: float = 0.5
    rayon_bras_butee: float = 0.4
    recul_bras_butee: float = 0.35     # plan des bras de butée, en dedans de la coque
    pas_coque_deg: float = 3.0
    segments: int = 48

    @property
    def r_int(self) -> float:
        return self.rayon_rotule + self.jeu_radial

    @property
    def r_ext(self) -> float:
        return self.r_int + self.epaisseur_cuvette

    @property
    def gamma_deg(self) -> float:
        """Écart angulaire tige / paroi au contact : la tige (rayon r) touche une paroi radiale au rayon
        intérieur de la coque."""
        return math.degrees(math.asin(self.rayon_tige / self.r_int))

    @property
    def beta_deg(self) -> float:
        """Demi-ouverture de la lumière équatoriale : jeu `jeu_lumiere` au rayon intérieur."""
        return math.degrees(math.asin((self.rayon_tige + self.jeu_lumiere) / self.r_int))

    @property
    def theta_bande_haut(self) -> float:
        return 90.0 - self.beta_deg

    @property
    def theta_bande_bas(self) -> float:
        """Bas de la lumière équatoriale = fin de la lumière d'abduction (la tige y arrive à la butée)."""
        return max(90.0 + self.beta_deg, self.butee_abduction_deg - 90.0 + self.gamma_deg)

    @property
    def psi_rotation_externe(self) -> float:
        return 180.0 - self.butee_rotation_externe_deg - self.gamma_deg

    @property
    def psi_rotation_interne(self) -> float:
        return 180.0 + self.butee_rotation_interne_deg + self.gamma_deg

    @property
    def decalage_butee_deg(self) -> float:
        return math.degrees(math.asin((self.rayon_fut + self.rayon_butee) / self.distance_butees))


PARAMS = Parametres()

# Valeurs anatomiques visées (FR3DV2-4, étape 3)
CIBLES = {"flexion": 180.0, "extension": 50.0, "abduction": 180.0, "rotation_interne": 70.0,
          "rotation_externe": 90.0}


def mouvements(p: Parametres = PARAMS) -> list[Mouvement]:
    """Axes côté gauche ; sens positif = sens du mouvement nommé (CONVENTIONS §2)."""
    return [
        Mouvement("flexion", (-1.0, 0.0, 0.0), CIBLES["flexion"]),            # bras devant (−Y) puis en haut
        Mouvement("extension", (1.0, 0.0, 0.0), CIBLES["extension"]),         # bras en arrière (+Y)
        Mouvement("abduction", (0.0, -1.0, 0.0), CIBLES["abduction"]),        # bras sur le côté (+X) puis en haut
        Mouvement("rotation_interne", (0.0, 0.0, -1.0), CIBLES["rotation_interne"]),
        Mouvement("rotation_externe", (0.0, 0.0, 1.0), CIBLES["rotation_externe"]),
    ]


MOUVEMENTS = mouvements()
ANGLE_MAX_DEG = 200.0          # on cherche la butée au-delà de 180° : « libre jusqu'à 180° » n'est pas une butée
PAS_AMPLITUDE_DEG = 6.0
PRECISION_AMPLITUDE_DEG = 0.1

# Écart déclaré (FR3DV2-4, arbitrage technique de Friday du 2026-12-08 ; Tony n'a pas jugé B2). Contrôlé par `B2_epaule 2.`
# (fr3d.checks.epaule.controle_ecarts_declares) : butée = butée mesurée, écart = cible − butée, limite du corps relue
# dans l'artefact de scène à `reference`, des deux côtés. Aucune mesure ne change avec cette déclaration.
ECARTS_DECLARES = (
    EcartDeclare(
        mouvement="rotation_interne",
        cible_deg=CIBLES["rotation_interne"],
        butee_deg=61.969,
        ecart_deg=8.031,
        nature_cible="norme de population",
        raison=("70° de rotation interne est une norme de population, pas une exigence fonctionnelle de ce "
                "personnage. Bras au corps et coude à 90°, le corps arrête le geste : le membre rencontre le corps "
                "avant 70°. La butée est posée juste avant ce contact et garde la marge FR3DV2-6 au tronc "
                "(0,42 cm)."),
        reference="fr3d/articulations/mesures_b2_b4.json#/epaule/{cote}/rotation_interne/premiere_collision_corps_deg",
        limite_corps_deg=65.44,
        decide_par="Friday",
        nature_decision="arbitrage technique",
        date="2026-12-08",
    ),
)


def echelle() -> float:
    return d13.TAILLE_REFERENCE_CM / d13.figurine().hauteur


def centre_gauche() -> Vec:
    """Centre d'épaule de l'ossature retenue (bille de clavicule de Dummy 13), cm à 1,60 m."""
    return tuple(c * echelle() for c in d13.figurine().reperes["epaule"])


def centre(cote: str) -> Vec:
    x, y, z = centre_gauche()
    return (x, y, z) if cote == "L" else (-x, y, z)


def longueur_fut() -> float:
    """Centre d'épaule -> plan de coupe de la membrure du bras de Dummy 13 (cm à 1,60 m)."""
    return (d13.REPERES["frame-upper-arm-2x"]["siege_cuvette"][1] - COUPE_BRAS_Y) * echelle()


def longueur_tige() -> float:
    """Centre d'épaule -> plan de coupe de la clavicule, le long de la clavicule (cm à 1,60 m)."""
    return (d13.REPERES["frame-clavicle-2x"]["bille"][1] - COUPE_CLAVICULE_Y) * echelle()


def direction_butee(phi_deg: float) -> Vec:
    """Direction du fût du bras après une flexion de phi (côté gauche) : 0 = bas, 90 = devant, 180 = haut."""
    t = math.radians(phi_deg)
    return (0.0, -math.sin(t), -math.cos(t))


def _pieces_gauche(p: Parametres) -> list[tuple[str, str, object]]:
    O = centre_gauche()
    ri, re_ = p.r_int, p.r_ext
    pas = p.pas_coque_deg
    d = p.demi_angle_meridien_deg
    th_p, th_h, th_b = p.colatitude_disque_deg, p.theta_bande_haut, p.theta_bande_bas
    out = []
    # --- femelle, mobile : coque ajourée (azimut ψ depuis +X vers +Y ; −X = 180°, la tige au repos)
    coques = {
        "cuvette_calotte": calotte(ri, re_, 180.0 - th_b, 4 * p.segments // 3, max(8, int((180.0 - th_b) / pas))),
        "cuvette_haut_arriere": secteur_coque(ri, re_, th_p, th_h, d, 180.0 - d, pas),
        "cuvette_haut_avant": secteur_coque(ri, re_, th_p, th_h, 180.0 + d, 360.0 - d, pas),
        "cuvette_bande_arriere": secteur_coque(ri, re_, th_h, th_b, d, p.psi_rotation_externe, pas),
        "cuvette_bande_avant": secteur_coque(ri, re_, th_h, th_b, p.psi_rotation_interne, 360.0 - d, pas),
    }
    for nom, m in coques.items():
        out.append((nom, "humerus", m.translate(O)))
    h0 = ri + 0.05
    out.append(("fut_humerus", "humerus",
                oriente(cylindre(p.rayon_fut, h0, longueur_fut() + RECOUVREMENT["bras"], p.segments // 2),
                        (0.0, 0.0, -1.0), O)))
    # --- mâle, fixe : bille et tige
    out.append(("rotule", "clavicule", sphere(p.rayon_rotule, p.segments, p.segments // 2).translate(O)))
    L_t = longueur_tige() + RECOUVREMENT["tige"]
    out.append(("tige", "clavicule", oriente(cylindre(p.rayon_tige, 0.0, L_t, p.segments // 2), (-1.0, 0.0, 0.0), O)))
    # --- butées de flexion et d'extension : derrière l'épaule, dans le plan sagittal du centre
    xb = -(re_ + p.recul_bras_butee)
    for nom, phi in (("flexion", p.butee_flexion_deg + p.decalage_butee_deg),
                     ("extension", -(p.butee_extension_deg + p.decalage_butee_deg))):
        u = direction_butee(phi)
        base = add(O, (xb, 0.0, 0.0))
        out.append((f"bras_butee_{nom}", "clavicule",
                    oriente(cylindre(p.rayon_bras_butee, 0.0, p.distance_butees, p.segments // 3), u, base)))
        c = add(base, scale(u, p.distance_butees))
        out.append((f"butee_{nom}", "clavicule",
                    oriente(cylindre(p.rayon_butee, -p.rayon_bras_butee, -xb + p.rayon_fut + 0.3, p.segments // 3),
                            (1.0, 0.0, 0.0), c)))
    return out


def pieces(cote: str, p: Parametres = PARAMS) -> list[Piece]:
    """Le côté gauche est construit, le droit est son miroir par le plan X = 0."""
    out = []
    for nom, os_, m in _pieces_gauche(p):
        if cote == "R":
            m = m.miroir_x()
        out.append(Piece(nom_piece("sq", "epaule", nom, cote), nom_os(os_, cote), m))
    return sorted(out, key=lambda q: q.nom)


def os_du_module(cote: str) -> dict[str, tuple[Vec, Vec]]:
    """La clavicule (de sa rotule de torse au centre d'épaule), cm à 1,60 m. L'humérus est déclaré par B3."""
    s = echelle()
    r = d13.figurine().reperes
    sg = 1.0 if cote == "L" else -1.0
    cl = (sg * r["clavicule"][0] * s, r["clavicule"][1] * s, r["clavicule"][2] * s)
    return {"clavicule": (cl, centre(cote))}


def controles_propres(cote: str, p: Parametres = PARAMS) -> list[str]:
    erreurs = []
    fl = fleche_corde(p.rayon_rotule, p.segments) + fleche_corde(p.r_int, int(360 / p.pas_coque_deg))
    if p.jeu_radial <= 2.0 * fl:
        erreurs.append(f"jeu radial {p.jeu_radial} cm <= 2 x flèche de corde ({2 * fl:.5f} cm)")
    if p.jeu_radial <= 0.0 or p.jeu_lumiere <= 0.0:
        erreurs.append("jeu nul : contact dur")
    if not p.theta_bande_bas < 180.0 - 30.0:
        erreurs.append("la calotte basse ne retient plus la bille (lumière d'abduction trop longue)")
    if not p.demi_angle_meridien_deg < p.psi_rotation_externe < 180.0 < p.psi_rotation_interne < 360.0 - p.demi_angle_meridien_deg:
        erreurs.append("lumière équatoriale incompatible avec les lumières méridiennes")
    if not p.colatitude_disque_deg < p.theta_bande_haut:
        erreurs.append("disque polaire plus grand que les pièces hautes")
    if 2 * p.r_ext >= 7.15:
        erreurs.append("rotule plus large que le bras de la silhouette (7,15 cm)")
    if p.distance_butees - p.rayon_butee <= p.r_ext:
        erreurs.append("butées dans la coque")
    if p.r_ext + p.recul_bras_butee <= p.r_ext:
        erreurs.append("bras de butée sur la coque")
    if longueur_fut() <= p.r_int + 1.0:
        erreurs.append("le fût du bras ne sort pas de la coque avant la membrure")
    return erreurs
