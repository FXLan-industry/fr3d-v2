"""C1 — Hanche : une rotule (trois degrés de liberté) à coque ajourée (FR3DV2-4, étape 5, PR B).

STATUT PROVISOIRE : le mécanisme est complet et mesuré, Tony le valide sur images.

Principe. Le mécanisme de l'épaule B2, réglé pour une hanche. Une rotule à cotyle plein ne porte pas une flexion de
120° ET une extension de 20° : un cotyle qui retient sa tête couvre plus d'une demi-sphère, le col qui en sort ne
balaie qu'un cône de moins de 90° d'ouverture, or flexion + extension font 140° dans le plan de profil. On inverse
donc la rotule et on AJOURE la coque :

- mâle, fixe (os bassin) : la bille (`rotule`), centrée sur le centre de hanche, portée par une tige (`tige`)
  horizontale dirigée vers le dedans (−X côté gauche), qui rejoint la barre de bassin de Dummy 13 (coupée) ;
- femelle, mobile (os fémur) : une coque sphérique creuse autour de la bille, en cinq pièces (`coque_*`), percée de
  LUMIÈRES où passe la tige ; le fût du fémur (`fut_femur`) en part vers le genou et entre dans la cuisse de Dummy 13.

Dans le repère de la coque, fléchir ou étendre la hanche est une rotation autour de la tige : aucune lumière, deux
BUTÉES fixes placées en dedans de la coque (`butee_flexion`, `butee_extension`, portées par `bras_butee_*`)
arrêtent le fût. L'abduction fait monter la tige dans une lumière méridienne qui s'arrête à la butée (`coque_haut`
sous la calotte `coque_pole`) ; l'adduction la fait descendre dans la même lumière, sous l'équateur (`coque_bas`) ;
les rotations la font glisser le long de l'équateur, dans une lumière dont les deux fins sont les butées de rotation
interne et externe (`coque_bande`). Le reste de la coque — calotte haute, fond (`coque_fond`), et tout le pourtour
hors des lumières — RETIENT la bille : aucune translation au-delà du jeu (mesuré).

Toutes les parois des lumières sont des surfaces exactes (cônes de sommet le centre, demi-plans par l'axe de la
coque) : le jeu tige / paroi est le même tout le long d'un mouvement, le jeu bille / coque est radial et constant.

Repère. L'axe polaire de la coque est l'AXE MÉCANIQUE du membre (centre de hanche -> centre de cheville, incliné de
3,2° en profil, le bas en arrière) : les rotations interne et externe tournent autour de lui. Flexion et extension
autour de X (horizontal, la tige), abduction et adduction autour de l'axe perpendiculaire aux deux.

Amplitudes (FR3DV2-4) : flexion 120°, extension 20°, abduction 45°, rotation interne 35°, externe 45°. L'adduction
n'a pas de cible dans la feuille de route : « à mesurer ». Protocole (écrit, pas implicite) : l'AUTRE JAMBE EST FIXÉE
AU REPOS (debout) ; la butée d'adduction est posée avant le premier contact avec elle, mesuré dans la scène
(fr3d/articulations/mesures_c1_c3.json), comme la rotation interne d'épaule l'est avant le tronc.

Centre : y = −9,70 cm, MEILLEURE ESTIMATION à ± 1,59 cm (PR A, fr3d/exploration/mesures_pivot_photos.json).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from fr3d.articulations import jambe as J
from fr3d.articulations.base import Fiche, Mouvement, Piece
from fr3d.conventions import nom_os, nom_piece
from fr3d.mesh.maillage import Maillage, Vec, add, appliquer, rotation, scale
from fr3d.mesh.primitives import calotte, cylindre, fleche_corde, oriente, secteur_coque, sphere

FICHE = Fiche(
    code="C1",
    slug="hanche",
    titre="Hanche",
    statut="provisoire",
    os_fixe="bassin",
    os_mobile="femur",
)

SECTION_CUISSE_CM = 16.246   # mesures_silhouette.json, section_cuisse_profondeur (côté gauche)


@dataclass(frozen=True)
class Parametres:
    rayon_rotule: float = 2.3          # bille Ø 4,6 cm
    jeu_radial: float = 0.03           # 0,3 mm bille / coque, constant
    epaisseur_coque: float = 0.6       # coque Ø 5,86 cm (cuisse : 16,25 cm de profondeur)
    rayon_tige: float = 0.7            # tige Ø 14 mm
    jeu_lumiere: float = 0.05          # 0,5 mm tige / paroi de lumière
    demi_angle_meridien_deg: float = 30.0   # lumière méridienne (abduction / adduction), demi-ouverture en azimut
    # butées (degrés) : chaque paroi est placée pour que le contact ait lieu à cet angle
    butee_flexion_deg: float = 121.0
    butee_extension_deg: float = 21.0
    butee_abduction_deg: float = 46.0
    # adduction : « à mesurer » (pas de cible) ; butée posée avant le contact avec l'autre jambe au repos (scène)
    butee_adduction_deg: float = 9.0
    butee_rotation_interne_deg: float = 36.0
    butee_rotation_externe_deg: float = 46.0
    rayon_fut: float = 1.1             # fût du fémur Ø 22 mm (la cuisse de Dummy 13 fait 3,66 cm d'épaisseur)
    distance_butees: float = 5.5       # des butées de flexion / extension à l'axe de la tige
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
        return self.r_int + self.epaisseur_coque

    @property
    def gamma_deg(self) -> float:
        """Écart angulaire tige / paroi au contact (la tige touche une paroi au rayon intérieur de la coque)."""
        return math.degrees(math.asin(self.rayon_tige / self.r_int))

    @property
    def beta_deg(self) -> float:
        """Demi-ouverture de la lumière équatoriale : jeu `jeu_lumiere` au rayon intérieur."""
        return math.degrees(math.asin((self.rayon_tige + self.jeu_lumiere) / self.r_int))

    @property
    def theta_pole(self) -> float:
        """Haut de la lumière méridienne : la tige y arrive à la butée d'abduction."""
        return 90.0 - self.butee_abduction_deg - self.gamma_deg

    @property
    def theta_bande_haut(self) -> float:
        return 90.0 - self.beta_deg

    @property
    def theta_bande_bas(self) -> float:
        return 90.0 + self.beta_deg

    @property
    def theta_fond(self) -> float:
        """Bas de la lumière méridienne : la tige y arrive à la butée d'adduction."""
        return 90.0 + self.butee_adduction_deg + self.gamma_deg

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

# Amplitudes visées (FR3DV2-4) ; l'adduction n'en a pas : None = « à mesurer »
CIBLES = {"flexion": 120.0, "extension": 20.0, "abduction": 45.0, "adduction": None, "rotation_interne": 35.0,
          "rotation_externe": 45.0}


def inclinaison_deg() -> float:
    """Inclinaison de l'axe mécanique (hanche -> cheville) sur la verticale, en profil (le bas en arrière, +Y)."""
    return J.inclinaison_profil_deg(J.hanche("L"), J.cheville("L"))


def _R():
    """Repère de la coque -> monde : rotation autour de X qui amène −Z local sur l'axe mécanique."""
    return rotation((1.0, 0.0, 0.0), inclinaison_deg())


def vers_monde(v: Vec) -> Vec:
    return appliquer(_R(), v)


def mouvements(p: Parametres = PARAMS) -> list[Mouvement]:
    """Axes côté gauche, dans le repère monde (repère de la coque incliné) ; sens positif = mouvement nommé."""
    m = [("flexion", (-1.0, 0.0, 0.0)), ("extension", (1.0, 0.0, 0.0)), ("abduction", (0.0, -1.0, 0.0)),
         ("adduction", (0.0, 1.0, 0.0)), ("rotation_interne", (0.0, 0.0, -1.0)), ("rotation_externe", (0.0, 0.0, 1.0))]
    # l'adduction n'a pas de cible : on la mesure, et la « cible » du contrôle d'amplitude est 0 (aucun écart inventé)
    return [Mouvement(n, vers_monde(a), CIBLES[n] if CIBLES[n] is not None else 0.0) for n, a in m]


MOUVEMENTS = mouvements()
ANGLE_MAX_DEG = 180.0
PAS_AMPLITUDE_DEG = 3.0
PRECISION_AMPLITUDE_DEG = 0.1


def centre(cote: str) -> Vec:
    return J.hanche(cote)


def direction_fut(cote: str = "L") -> Vec:
    """Direction du fût du fémur : du centre de hanche au centre du genou."""
    return J.direction(J.hanche(cote), J.genou(cote))


def longueur_fut() -> float:
    return J.longueur_jusqu_au_moignon(J.hanche("L"), direction_fut("L"), J.moignon_cuisse_haut())


def longueur_tige() -> float:
    """Centre de hanche -> bout de la barre de bassin coupée, + recouvrement (le long de −X)."""
    return J.hanche("L")[0] - J.bout_bassin()[0] + J.RECOUVREMENT


def _direction_butee(phi_deg: float) -> Vec:
    """Repère de la coque : direction du fût après une flexion de phi (0 = bas, 90 = devant, 180 = haut)."""
    t = math.radians(phi_deg)
    return (0.0, -math.sin(t), -math.cos(t))


def _pieces_locales(p: Parametres) -> list[tuple[str, str, Maillage]]:
    """Pièces dans le repère de la coque (centre à l'origine, axe polaire +Z)."""
    ri, re_ = p.r_int, p.r_ext
    pas = p.pas_coque_deg
    d = p.demi_angle_meridien_deg
    th_p, th_h, th_b, th_f = p.theta_pole, p.theta_bande_haut, p.theta_bande_bas, p.theta_fond
    out = [
        # --- femelle, mobile : coque ajourée (azimut ψ depuis +X vers +Y ; −X = 180°, la tige au repos)
        ("coque_pole", "femur", oriente(calotte(ri, re_, th_p, 4 * p.segments // 3, max(6, int(th_p / pas))),
                                        (0.0, 0.0, -1.0), (0.0, 0.0, 0.0))),
        ("coque_haut", "femur", secteur_coque(ri, re_, th_p, th_h, 180.0 + d, 540.0 - d, pas)),
        ("coque_bande", "femur", secteur_coque(ri, re_, th_h, th_b, p.psi_rotation_interne,
                                               p.psi_rotation_externe + 360.0, pas)),
        ("coque_bas", "femur", secteur_coque(ri, re_, th_b, th_f, 180.0 + d, 540.0 - d, pas)),
        ("coque_fond", "femur", calotte(ri, re_, 180.0 - th_f, 4 * p.segments // 3, max(8, int((180.0 - th_f) / pas)))),
        # --- mâle, fixe : bille et tige
        ("rotule", "bassin", sphere(p.rayon_rotule, p.segments, p.segments // 2)),
        ("tige", "bassin", oriente(cylindre(p.rayon_tige, 0.0, longueur_tige(), p.segments // 2), (-1.0, 0.0, 0.0),
                                   (0.0, 0.0, 0.0))),
    ]
    # --- butées de flexion et d'extension : en dedans de la coque, dans le plan sagittal du centre
    xb = -(re_ + p.recul_bras_butee)
    for nom, phi in (("flexion", p.butee_flexion_deg + p.decalage_butee_deg),
                     ("extension", -(p.butee_extension_deg + p.decalage_butee_deg))):
        u = _direction_butee(phi)
        base = (xb, 0.0, 0.0)
        out.append((f"bras_butee_{nom}", "bassin",
                    oriente(cylindre(p.rayon_bras_butee, 0.0, p.distance_butees, p.segments // 3), u, base)))
        c = add(base, scale(u, p.distance_butees))
        out.append((f"butee_{nom}", "bassin",
                    oriente(cylindre(p.rayon_butee, -p.rayon_bras_butee, -xb + p.rayon_fut + 0.3, p.segments // 3),
                            (1.0, 0.0, 0.0), c)))
    return out


def _pieces_gauche(p: Parametres) -> list[tuple[str, str, Maillage]]:
    O = centre("L")
    R = _R()
    out = [(n, o, m.transforme(R).translate(O)) for n, o, m in _pieces_locales(p)]
    # le fût suit le fémur (hanche -> genou), pas l'axe mécanique : il part du fond de la coque
    u = direction_fut("L")
    out.append(("fut_femur", "femur", oriente(cylindre(p.rayon_fut, p.r_int + 0.05, longueur_fut(), p.segments // 2),
                                              u, O)))
    return out


def pieces(cote: str, p: Parametres = PARAMS) -> list[Piece]:
    """Le côté gauche est construit, le droit est son miroir par le plan X = 0."""
    out = []
    for nom, os_, m in _pieces_gauche(p):
        if cote == "R":
            m = m.miroir_x()
        out.append(Piece(nom_piece("sq", "hanche", nom, cote), nom_os(os_, None if os_ == "bassin" else cote), m))
    return sorted(out, key=lambda q: q.nom)


def os_du_module(cote: str) -> dict[str, tuple[Vec, Vec]]:
    """Le fémur, du centre de hanche au centre du genou (cm à 1,60 m)."""
    return {"femur": (J.hanche(cote), J.genou(cote))}


def controles_propres(cote: str, p: Parametres = PARAMS) -> list[str]:
    erreurs = []
    fl = fleche_corde(p.rayon_rotule, p.segments) + fleche_corde(p.r_int, int(360 / p.pas_coque_deg))
    if p.jeu_radial <= 2.0 * fl:
        erreurs.append(f"jeu radial {p.jeu_radial} cm <= 2 x flèche de corde ({2 * fl:.5f} cm)")
    if p.jeu_radial <= 0.0 or p.jeu_lumiere <= 0.0:
        erreurs.append("jeu nul : contact dur")
    if not 0.0 < p.theta_pole < p.theta_bande_haut:
        erreurs.append(f"lumière d'abduction hors de la calotte (θ pôle {p.theta_pole:.1f}°)")
    if not p.theta_bande_bas < p.theta_fond < 180.0 - 30.0:
        erreurs.append(f"le fond ne retient plus la bille (θ fond {p.theta_fond:.1f}°)")
    if not (180.0 - p.demi_angle_meridien_deg > p.psi_rotation_externe
            and 180.0 + p.demi_angle_meridien_deg < p.psi_rotation_interne):
        erreurs.append("la lumière méridienne déborde la lumière équatoriale")
    if p.demi_angle_meridien_deg <= p.beta_deg:
        erreurs.append("lumière méridienne plus étroite que la tige")
    # sections au diamètre du membre : la coque reste dans la moitié de la profondeur de la cuisse
    if 2 * p.r_ext > SECTION_CUISSE_CM / 2:
        erreurs.append(f"coque Ø {2 * p.r_ext:.2f} cm > moitié de la cuisse de la silhouette ({SECTION_CUISSE_CM / 2:.2f})")
    hx, _ = J.demi_section("cuisse")
    if p.rayon_fut >= hx:
        erreurs.append(f"fût du fémur (r {p.rayon_fut}) plus épais que la cuisse de Dummy 13 (demi-épaisseur {hx:.2f})")
    if not J.fut_dans_membrure(centre("L"), direction_fut("L"), J.moignon_cuisse_haut(), p.rayon_fut, "cuisse"):
        erreurs.append("le fût du fémur sort de la cuisse de Dummy 13")
    if p.distance_butees - p.rayon_butee <= p.r_ext:
        erreurs.append("butées dans la coque")
    if J.hanche("L")[0] - p.r_ext <= J.bout_bassin()[0]:
        erreurs.append("la coque touche la barre de bassin coupée")
    if longueur_fut() <= p.r_int + 1.0:
        erreurs.append("le fût du fémur ne sort pas de la coque avant la cuisse")
    return erreurs
