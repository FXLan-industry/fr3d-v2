"""B5 — Main : paume et phalanges en primitives, un degré de liberté par doigt, deux pour le pouce (FR3DV2-4, étape 7).

STATUT PROVISOIRE : main MÉCANIQUE provisoire. La forme fine viendra avec FR3DV2-16, qui gardera L'INTERFACE de ce
module — les os, les axes, les longueurs — et changera les volumes.

Pourquoi ce module remplace la main de Dummy 13 (décision de l'étape 7) : `hand-open` est un seul maillage d'un
tenant, 18,05 cm du centre du poignet au bout des doigts et 9,81 cm d'épaisseur à 1,60 m, contre 17,23 cm de
longueur mesurée sur la silhouette. Le protocole de mesure (docs/FR3DV2-4-etape7-b5.md § 1, commité avant tout
chiffre) dit ce qui est contrôlé ; `fr3d.checks.main` le contrôle.

Repère (côté gauche) : celui du poignet B4 au centre W — u vers le bout des doigts, v = +Y (côté cubital, petit
doigt), w = normale à la paume côté palmaire. La flexion des doigts tourne autour de +v et amène u vers +w (même
sens que la flexion du poignet). Le pouce est côté −v (radial), vers l'avant.

Pièces (une pièce = un os, chaque phalange est une pièce séparée et nommée) :
- os `main` (celui de B4) : la paume (`paume`, une plaque), un métacarpien par doigt (`<doigt>_mc`) qui porte la
  charnière MCP ; le support du pouce (`pouce_cmc_axe`, `pouce_cmc_bras`) ;
- os `<doigt>_p1`, `<doigt>_p2`, `<doigt>_p3` (index, majeur, annulaire, auriculaire) : une phalange par os
  (`<doigt>_p1`…), son tenon sur l'axe de la charnière du côté proximal, et, sauf p3, la chape de la charnière
  suivante ;
- os `pouce_mc` (le métacarpien du pouce, sur la CMC en selle à deux axes, FR3DV2-26 § 10 ; les pièces `pouce_cmc_*`
  restent dans leur axe de construction : le cardan est une dette), `pouce_p1`, `pouce_p2`.

Charnière (MCP, IPP, IPD ; MCP et IP du pouce) — même dessin partout, paramétré par doigt :
- côté proximal (os A), FEMELLE : un axe (`*_axe`) perpendiculaire au doigt, deux joues (`*_joue_r`, `*_joue_c`,
  disques pleins de part et d'autre du tenon, jeu axial), un pont (`*_pont`, une traverse derrière l'axe, où arrive le
  corps de la phalange A) ;
- côté distal (os B), MÂLE : un tenon percé (`*_tenon`) enfilé sur l'axe entre les joues (jeu radial), deux becs
  (`*_bec_flexion`, `*_bec_extension`) dans le plan du tenon, qui viennent sur le pont : chaque butée porte sur une
  surface dédiée, jamais sur l'axe. Emboîtement : le tenon est pris sur l'axe entre les deux joues ; il ne peut que
  tourner.

Couplage (un degré de liberté par doigt) : le paramètre est l'angle de l'IPP, t ; IPD = 0,70 t (couplage tendineux,
Rijpkema & Girard 1991 — le rapport 0,70 est aussi celui des cibles 70° / 100° : les deux butées arrivent ensemble) ;
MCP = 0,90 t, un CHOIX DE CONCEPTION (aucun couplage anatomique fixe entre MCP et IPP) : 90° / 100°, la MCP arrive à sa
cible avec l'IPP. Écartement des doigts à la MCP (abduction / adduction, axe ±w, butées ±, FR3DV2-26 § 10). Pouce : CMC
en selle (flexion-extension + abduction-adduction depuis la position neutre, butées de Cooney et al. 1981 ; plus d'axe
d'opposition ; § 10.9 : les deux axes obliques et décalés d'après Hollister et al. 1992, relu dans Santos & Valero-Cuevas
2006, et l'orientation axiale du métacarpien estimée par la pulpe) et flexion couplée MCP / IP (IP = 80/60 de la MCP,
choix de conception).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, fields, replace

from fr3d.articulations import b4_poignet as B4
from fr3d.articulations.base import Fiche, Mouvement, Piece
from fr3d.conventions import nom_os, nom_piece
from fr3d.mesh.maillage import Maillage, Vec, add, appliquer, cross, dot, norm, rotation, scale, sub, unit
from fr3d.mesh.primitives import (cylindre, dans_repere, enveloppe_convexe, fleche_corde, oriente, prisme, revolution,
                                  sphere, tube)

FICHE = Fiche(
    code="B5",
    slug="main",
    titre="Main",
    statut="provisoire",
    os_fixe="main",
    os_mobile="majeur_p1",
)

DOIGTS = ("index", "majeur", "annulaire", "auriculaire")
PHALANGES = ("p1", "p2", "p3")
JOINTS = ("mcp", "ipp", "ipd")
POUCE_OS = ("pouce_mc", "pouce_p1", "pouce_p2")

# --- cibles (docs/FR3DV2-4-etape7-b5.md § 3) : amplitudes ACTIVES, AMA Guides ; extension : butée à 0° (décision)
CIBLES_FLEXION = {"mcp": 90.0, "ipp": 100.0, "ipd": 70.0}
CIBLES_POUCE = {"pouce_mcp": 60.0, "pouce_ip": 80.0}
TOLERANCE_DEPASSEMENT_DEG = 1.0      # comme C4 : 61° pour 60°
# --- couplage (un DDL par doigt) : rapports à l'angle de l'IPP
RAPPORT_IPD_IPP = 0.70               # Rijpkema & Girard 1991 (couplage tendineux), = 70/100
RAPPORT_MCP_IPP = 0.90               # CHOIX DE CONCEPTION, pas un couplage anatomique : 90/100
RAPPORT_IP_MCP_POUCE = 80.0 / 60.0   # CHOIX DE CONCEPTION : les deux butées du pouce arrivent ensemble
# FR3DV2-26 : angles du pouce dans la POSE DE REPOS (degrés), SOURCE UNIQUE, lue par `transformations` (valeurs par
# défaut de la pose vide), par `transformations_repos` et par le test qui vérifie chaque scène qui monte la main
# (tests/test_pose_repos_pouce.py). CMC au neutre mesuré (§ 10.8) : flexion et abduction nulles, donc rotation axiale
# conjointe nulle (FR3DV2-27 § 16.3) ; MCP et IP en extension (0°). Ce n'est PAS la pose de construction des pièces (§ 10).
ANGLES_REPOS_POUCE = {"cmc_flexion": 0.0, "cmc_abduction": 0.0, "pouce_mcp": 0.0, "pouce_ip": 0.0}

# Longueurs des segments en fraction de la longueur de la main (centre à centre ; p3 jusqu'au bout du doigt) :
# Buchholz, Armstrong & Goldstein 1992, Ergonomics 35(3):261-273, tableau des coefficients de longueur.
# (métacarpien, p1, p2, p3) ; pouce : (métacarpien, p1, p2)
# FR3DV2-27 § 30 (décision de Tony : la proportion du pouce est corrigée) : la LIGNE DU POUCE n'est plus celle de
# Buchholz (0,251 / 0,196 / 0,158, CMC -> bout 11,00 cm, rapport P1+P2 / P2+P3 de l'index 1,475) mais celle de
# Cao Y, Yang X, Lim Z, Jung H, Park D, You H, Appl. Sci. 2021 ; 11(13) : 5857, doi:10.3390/app11135857, tableau 2
# (longueurs centre à centre, A × HL, 15 mains d'hommes au scanner) : métacarpien 0,233 ± 0,002, phalange proximale
# 0,179 ± 0,002, phalange distale 0,137 ± 0,002 — CMC -> bout 9,98 cm (−1,02 cm). Répartition du raccourcissement
# = celle de Cao, segment par segment (MC1 −0,018 HL = −0,327 cm, P1 −0,017 HL = −0,309 cm, P2 −0,021 HL =
# −0,382 cm) : ni uniforme ni au hasard. SOURCE : « Cao 2021 + mesure photo Tony, pouce collé ». Le nom du
# dictionnaire est gardé (lu par `longueurs_phalanges.proposition` et ses tests) ; les quatre doigts restent Buchholz.
SEGMENTS_POUCE_BUCHHOLZ_1992 = (0.251, 0.196, 0.158)   # historique (voie abandonnée, § 30)
SEGMENTS_POUCE_CAO_2021 = (0.233, 0.179, 0.137)
SOURCE_PROPORTION_POUCE = "Cao 2021 + mesure photo Tony, pouce collé"
SEGMENTS_BUCHHOLZ = {
    "pouce": SEGMENTS_POUCE_CAO_2021,
    "index": (0.374, 0.265, 0.143, 0.097),
    "majeur": (0.373, 0.277, 0.170, 0.108),
    "annulaire": (0.336, 0.259, 0.165, 0.107),
    "auriculaire": (0.295, 0.206, 0.117, 0.093),
}


@dataclass(frozen=True)
class Charniere:
    """Cotes d'une charnière de doigt (cm)."""
    rayon_axe: float = 0.10
    jeu_radial: float = 0.03
    jeu_axial: float = 0.05
    rayon_tenon: float = 0.30
    largeur_tenon: float = 0.60
    epaisseur_joue: float = 0.20
    depassement_axe: float = 0.05
    rayon_pont: float = 0.28
    rayon_bec: float = 0.10

    @property
    def j0(self) -> float:
        return self.largeur_tenon / 2 + self.jeu_axial

    @property
    def j1(self) -> float:
        return self.j0 + self.epaisseur_joue

    @property
    def distance_pont(self) -> float:
        """Centre du pont, derrière l'axe : le tenon tourne sans jamais l'atteindre (jeu axial gardé)."""
        return self.rayon_tenon + self.jeu_axial + self.rayon_pont

    @property
    def angle_bec(self) -> float:
        """Écart angulaire bec / pont au contact (bec radial, pont parallèle à l'axe) — comme C4."""
        return math.degrees(math.asin((self.rayon_pont + self.rayon_bec) / self.distance_pont))

    def a_l_echelle(self, s: float) -> "Charniere":
        """FR3DV2-30 § 15 : la même charnière, homothétique de rapport s (centre J) : TOUTES les cotes × s — axe,
        jeux, tenon, joues, pont, becs. angle_bec est un rapport de longueurs : il ne change pas (les butées non plus).
        s = 1 : la charnière elle-même."""
        if s == 1.0:
            return self
        if not 0.0 < s <= 1.0:
            raise ValueError(f"échelle {s} hors de ]0 ; 1] (FR3DV2-30 § 15)")
        return Charniere(**{f.name: getattr(self, f.name) * s for f in fields(self)})


# FR3DV2-30 § 15 : garde-fou de la mise à l'échelle — aucune pièce sous cette épaisseur (cm)
PLANCHER_EPAISSEUR_CM = 0.10
# FR3DV2-30 § 18 (règle de Pepper) : le JEU MINIMAL entre deux pièces en mouvement relatif (0,03 cm) est un PARAMÈTRE
# DE CHARNIÈRE, `Parametres.jeu_minimal_cm` (FR3DV2-30, empreinte : plus de constante de module, la géométrie le lit
# dans les paramètres comme le reste, et l'empreinte d'enveloppes.json avec eux). La RÈGLE que le contrôle applique
# (son seuil) est écrite dans le contrôle, `fr3d.checks.jeux.JEU_MINIMAL_CM` ; un test exige que les deux coïncident.


def rayon_alesage(ch, jeu_minimal: float) -> float:
    """§ 18 : rayon de l'alésage de la pièce mobile (tenon, lame) autour de l'axe — le jeu radial n'y descend jamais
    sous `jeu_minimal` (`Parametres.jeu_minimal_cm`). Une charnière mise à l'échelle (§ 15) a un jeu radial dessiné de
    0,03·s : l'alésage est agrandi (retrait de matière sur la pièce mobile, à l'intérieur) ; l'axe, son rayon et les
    dehors ne bougent pas."""
    return ch.rayon_axe + max(ch.jeu_radial, jeu_minimal)
# ce qui, dans une charnière, est rattaché aux os en dehors des pièces : la phalange distale entre dans le tenon de
# 0,02 cm (`_pieces_gauche`) et les becs partent à 0,05 cm sous le rayon du tenon ; homothétiques eux aussi
ENTREE_PHALANGE_TENON_CM = 0.02
RETRAIT_BEC_CM = 0.05


@dataclass(frozen=True)
class CharniereCompacte:
    """FR3DV2-30 § 16 : la CHARNIÈRE COMPACTE — une chape à axe traversant, propre à la famille distale (les quatre IPD
    et l'IPP de l'auriculaire). Ce n'est pas une échelle : un autre dessin, dimensionné pièce par pièce (cm).

    Ce qui change par rapport à `Charniere` (le dessin homothétique) :
    - le TENON large (0,60 cm, dans lequel la phalange distale entre ENTRE les joues) devient une LAME mince
      (`largeur_lame`), un disque percé autour de l'axe ; la phalange distale, plus large que la lame, s'y attache
      AU-DELÀ du disque des joues (rayon `rayon_joue` + `jeu_phalange`) : elle ne passe plus entre les joues ;
    - les JOUES ne sont plus des disques de rayon `distance_pont` : chacune est l'enveloppe convexe, dans le plan de
      flexion, du cercle de rayon `rayon_joue` autour de l'axe (paroi `paroi_joue` autour de l'axe), du cercle du
      pont et du cercle où s'arrête la phalange proximale (`fin_proximale`) — un bras qui porte l'axe et le pont ;
    - le PONT et les BECS gardent leur principe (le bec bute sur le pont, `angle_bec` = asin((rayon_pont + rayon_bec)
      / distance_pont), les becs posés à butée + angle_bec) : les butées et les amplitudes sont celles de B5 par
      construction, quel que soit le dessin ; `angle_pont_deg` tourne le pont (et les becs avec lui) autour de l'axe,
      depuis −a vers le dos (−n) — les butées n'en dépendent pas (elles sont relatives au pont).
    Ce qui ne change pas : J, k, a, n (l'axe et le plan de flexion), les centres des articulations (les longueurs),
    les butées, les amplitudes, les noms des pièces (axe, joue_c, joue_r, pont, tenon, bec_flexion, bec_extension)."""
    # pièces au plancher (PLANCHER_EPAISSEUR_CM) : axe, lame, joue, paroi de joue, pont, becs — Ø ou épaisseur 0,10
    rayon_axe: float = 0.05
    # jeux et angle du pont : retenus par la mesure, règle `SC.compacte_retenue` (doc § 17) — les jeux de B5 (0,03 /
    # 0,05) ne font tenir la famille à aucun angle (au mieux +0,0035 cm, pont à 35°) ; le jeu unique 0,03 (le plus
    # petit jeu dessiné de B5) la fait tenir de 30 à 35° ; 35° a la plus grande marge minimale (0,0085 cm)
    jeu_radial: float = 0.03            # axe / alésage de la lame
    jeu_axial: float = 0.03             # lame / joues (le long de l'axe) ; lame / pont (radial)
    largeur_lame: float = 0.10          # le « tenon » : largeur le long de l'axe
    epaisseur_joue: float = 0.10
    paroi_joue: float = 0.10            # anneau de joue autour de l'axe : rayon_joue = rayon_axe + paroi_joue
    jeu_phalange: float = 0.03          # phalange distale / disque des joues (radial)
    entree_phalange: float = 0.02       # la phalange distale entre dans la lame de cette profondeur
    rayon_pont: float = 0.05
    rayon_bec: float = 0.05
    angle_pont_deg: float = 35.0        # pont tourné de −a vers −n (le dos), autour de k
    depassement_axe: float = 0.0

    @property
    def j0(self) -> float:
        return self.largeur_lame / 2 + self.jeu_axial

    @property
    def j1(self) -> float:
        return self.j0 + self.epaisseur_joue

    @property
    def largeur_tenon(self) -> float:
        return self.largeur_lame

    @property
    def rayon_joue(self) -> float:
        return self.rayon_axe + self.paroi_joue

    @property
    def rayon_tenon(self) -> float:
        """Rayon de la lame : la phalange distale y entre (entree_phalange) en restant à jeu_phalange des joues."""
        return self.rayon_joue + self.jeu_phalange + self.entree_phalange

    @property
    def distance_pont(self) -> float:
        return self.rayon_tenon + self.jeu_axial + self.rayon_pont

    @property
    def angle_bec(self) -> float:
        return math.degrees(math.asin((self.rayon_pont + self.rayon_bec) / self.distance_pont))

    @property
    def portee_becs(self) -> float:
        """Le plus loin de J qu'un bec atteigne (le coin de son extrémité), quel que soit l'angle : il balaie la lame."""
        return math.hypot(self.distance_pont, self.rayon_bec)

    @property
    def fin_proximale(self) -> float:
        """Où s'arrête la phalange proximale, le long de −a depuis J : au-delà de la portée des becs, d'un jeu axial.
        Le pont étant tourné (angle_pont), le bec de flexion passe par −a en balayant : la phalange proximale (un
        cylindre plein) doit rester hors de son disque. Les joues se prolongent jusqu'à elle (`charniere_compacte`)."""
        return self.portee_becs + self.jeu_axial

    def a_l_echelle(self, s: float) -> "CharniereCompacte":
        """Homothétie de rapport s centrée sur J (comme `Charniere.a_l_echelle`) ; l'angle du pont ne change pas."""
        if s == 1.0:
            return self
        if not 0.0 < s <= 1.0:
            raise ValueError(f"échelle {s} hors de ]0 ; 1] (FR3DV2-30 § 15)")
        return CharniereCompacte(**{f.name: getattr(self, f.name) * (1.0 if f.name == "angle_pont_deg" else s)
                                    for f in fields(self)})


def epaisseurs_pieces(ch, s: float = 1.0, jeu_minimal: float | None = None) -> dict:
    """FR3DV2-30 § 15 : l'épaisseur de chaque pièce de la charnière à l'échelle s (cm) — la plus petite cote à travers
    la pièce : joue (épaisseur), paroi du tenon (rayon du tenon − alésage), largeur du tenon, diamètres de l'axe, du pont
    et des becs. Le garde-fou compare leur minimum à PLANCHER_EPAISSEUR_CM. § 16 : la charnière compacte ajoute la
    paroi de la joue autour de l'axe (`paroi_joue`). § 18 : la paroi du tenon est lue à l'alésage réel
    (`rayon_alesage`, jeu radial au moins `jeu_minimal` ; None : celui de PARAMS)."""
    c = ch.a_l_echelle(s)
    jm = PARAMS.jeu_minimal_cm if jeu_minimal is None else jeu_minimal
    out = {"joue": c.epaisseur_joue, "paroi_tenon": c.rayon_tenon - rayon_alesage(c, jm),
           "largeur_tenon": c.largeur_tenon, "axe": 2.0 * c.rayon_axe, "pont": 2.0 * c.rayon_pont,
           "bec": 2.0 * c.rayon_bec}
    if isinstance(c, CharniereCompacte):
        out["paroi_joue"] = c.paroi_joue
    return out


# FR3DV2-30 (étape 1, empreinte générique) : un PARAMÈTRE DE CHARNIÈRE se déclare À SA DÉFINITION, dans `Parametres`,
# par `champ_de_charniere(...)` (marque `CHAMP_CHARNIERE` dans les métadonnées du champ) ; un champ dont la valeur est une
# structure (dataclass, comme `Charniere`) y entre aussi, d'office et récursivement. L'empreinte d'enveloppes.json
# (`fr3d.checks.enveloppes.empreinte_charnieres`) se construit par introspection de ces champs : il n'y a AUCUNE liste
# de champs à tenir à jour. Ce qu'est un paramètre de charnière ne dépend pas de cette marque : c'est un champ dont le
# changement change la forme d'une charnière dans son propre repère (les pièces que `charniere` construit) ; le test
# `test_tout_champ_de_charniere_entre_dans_l_empreinte` le vérifie champ par champ (`champs_hors_empreinte`) et échoue
# sur un champ non marqué. `neutre` : la valeur d'une entrée de table qui vaut une entrée absente (congé 0, échelle 1).
CHAMP_CHARNIERE = "parametre_de_charniere"


def champ_de_charniere(defaut=None, *, fabrique=None, neutre=None):
    md = {CHAMP_CHARNIERE: True, "neutre": neutre}
    if fabrique is not None:
        return field(default_factory=fabrique, metadata=md)
    return field(default=defaut, metadata=md)


@dataclass(frozen=True)
class Parametres:
    # --- protocole (§ 1) : longueur centre du poignet -> bout du majeur de la silhouette, côté gauche (côté source).
    # FR3DV2-29 passe 2 (P1, docs/FR3DV2-29-longueurs-phalanges.md § 9.2, § 9.3) : la DISTANCE MESURÉE sur les sommets
    # du maillage (`fr3d/blender/longueur_main_exacte.py` -> longueur_main_p1.json, `mesure.retenu`), arrondie à 1e-4 cm,
    # remplace la projection 17,2333 (`longueur_main_le_long_de_l_axe` de mesures_silhouette.json : (z poignet − z bout)
    # / cos 21,8°, sur des tranches de 0,25 cm). SEUL endroit où la valeur est écrite ; test `test_longueur_main_mesuree`.
    longueur_main: float = 18.1831
    # --- paume (os main) : plaque ; ses cotes sont celles de l'OSSATURE, sous les plafonds de peau du § 1
    # le long de u depuis W. À 2,2 cm (juste après le col de la main de B4), la paume s'approchait des joues du radius
    # aux inclinaisons du poignet (0,71 / 0,45 cm, contre 0,91 / 0,66 pour le col de B4) : reculée à 2,7 cm, la paire la
    # plus proche redevient celle de B4 et les jeux du poignet ne changent pas.
    debut_paume: float = 2.7
    epaisseur_paume: float = 1.2        # le long de w
    # FR3DV2-27 § 18.3 (repris de e89bd2b au § 27.2) : la paume en trois zones. Pli entre zones (le long de u, au
    # milieu des entraxes 3 | 4 et 4 | 5). Éminence thénar : barre sur le 1ᵉʳ métacarpien, côté palmaire.
    # PAS DE SOURCE pour ces cotes : ossature (consigne), pas anatomie.
    pli_paume_cm: float = 0.3
    rayon_thenar_cm: float = 0.35
    thenar_debut_mc: float = 0.25
    thenar_fraction_mc: float = 0.5
    # FR3DV2-27 § 27.2 : la zone centrale est DÉCOUPÉE au coin radial-proximal (chanfrein u'/a + v'/b = 1 depuis le coin
    # (debut_paume, −demi-largeur)) pour que le manchon de la CMC du pouce ne la touche plus, sur tout le domaine du pouce
    # (abduction 43°), B5 seul, pivot mobile et modèle du § 24, aux trois longueurs. Chanfrein minimal mesuré
    # (sommets du manchon dans la tranche de la plaque, grille 13 × 16) : a = 1,32, b = 1,39 cm ; retenu avec une marge
    # d'échantillonnage de ~0,1 cm. Ossature, pas de source.
    chanfrein_paume_u_cm: float = 1.45
    chanfrein_paume_v_cm: float = 1.50
    entraxe_doigts: float = 1.75       # le long de v ; index en −1,5 entraxe, auriculaire en +1,5
    rayon_mc: float = 0.28              # métacarpiens (barres de la paume aux charnières MCP)
    # --- phalanges : rayon du corps (p1, p2, p3). Paramètre de charnière depuis les méplats (§ 18, FR3DV2-30 empreinte) :
    # le rayon de la phalange porte le méplat (section tronquée à rayon − profondeur) et celui de la phalange
    # proximale fixe la portée du méplat palmaire (`retraits_de`) — l'oracle (`champs_hors_empreinte`) le nomme.
    rayons: tuple = champ_de_charniere((0.28, 0.25, 0.22))
    charniere: Charniere = champ_de_charniere(fabrique=Charniere)
    # --- butées dessinées (cible + 0,5° : la mesure tombe dans [cible, cible + 1°]) ; extension : 0,5° (le jeu)
    # (paramètres de charnière : les becs sont posés à butée + angle_bec)
    butee_flexion: tuple = champ_de_charniere((("mcp", 90.5), ("ipp", 100.5), ("ipd", 70.5)))
    butee_extension_deg: float = champ_de_charniere(0.5)
    # --- pouce
    # centre de la CMC du pouce (u, v, w depuis W) : les deux axes y passent. FR3DV2-27 § 30 : u ABAISSÉ de 0,60 cm
    # (2,6 -> 2,0) = 0,110 × longueur de main (18,1831 cm) depuis le pli du poignet, Cao 2021 tableau 3 (C = 0,110 ±
    # 0,003, IC 95 % 0,104-0,116 -> 1,89-2,11 cm). SOURCE : « Cao 2021 + mesure photo Tony, pouce collé ». v, w inchangés.
    # FR3DV2-27 § 34 (clôture) — « mesure photo Tony, gabarit index de l'autre main » (l'index posé de la CMC 1 à la
    # MCP 2) : sur les centres articulaires, dist(C, MCP 2) = 6,284 cm contre index MCP 2 -> pointe 9,183 cm, rapport
    # 0,684 (hors ±10 %). Le recul unique vers 1,0 (−2,955 cm le long de u : C à u = −0,955, derrière le pli du poignet)
    # fait tomber le recouvrement pouce / auriculaire à 0 / 88 : REJETÉ, C inchangé. Constat documenté, pas une cible.
    cmc: tuple = (2.0, -3.7, 1.0)
    # pose de CONSTRUCTION des pièces du pouce (pose de liaison, « bind pose ») : le métacarpien à 60° de u vers −v dans
    # le plan de la paume. Ce N'EST PLUS le repos (FR3DV2-26, § 10) : le repos est la position neutre ci-dessous.
    angle_pouce_repos_deg: float = 60.0  # (nom gardé : pièces inchangées) angle de construction du métacarpien
    inclinaison_flexion_pouce_deg: float = 45.0  # plan de flexion MCP / IP du pouce : à 45° entre paume et +w (inchangé)
    rayon_axe_cmc: float = 0.18
    rayon_manchon_cmc: float = 0.40
    longueur_manchon_cmc: float = 1.0
    butee_pouce: tuple = champ_de_charniere((("pouce_mcp", 60.5), ("pouce_ip", 80.5)))
    # --- FR3DV2-26 § 10 : CMC du pouce en selle, deux axes (flexion-extension, abduction-adduction), plus d'axe
    # d'opposition : l'opposition est leur combinaison. Position neutre (le repos) : angles du métacarpien du pouce
    # depuis u (axe du 2e métacarpien) : abduction radiale (dans le plan de la paume, vers −v) et abduction palmaire
    # (vers +w). FR3DV2-26 § 10.8 : MESURÉE dans le maillage de la silhouette (sa pose de construction),
    # `fr3d.checks.neutre_cmc.mesurer` → 37,65° / 23,79°, arrondie au dixième (test `test_neutre_mesure`). Remplace
    # (15°, 30°), un choix de conception non sourcé.
    # FR3DV2-27 § 31.1 (décision de Pepper) : REMESURÉ dans la géométrie du § 30 (C abaissé à u = 2,0, MC1 de Cao
    # 2021) — la mesure dépend de C et de la longueur de MC1 : 31,70° / 22,34° (géométrie de la mesure, 17,2333 cm),
    # arrondie au dixième. Était 37,6 / 23,8 (géométrie d'avant le § 30, voie abandonnée).
    pouce_neutre_radial_deg: float = 31.7
    pouce_neutre_palmaire_deg: float = 22.3
    # butées de la CMC depuis la position neutre (degrés). Flexion-extension : arc de Cooney et al. 1981 (53°), partagé
    # également (§ 10.8) ; répartition : PAS DE SOURCE (FR3DV2-27 § 13.3).
    # HYPOTHÈSE EXPLICITE HYP-PARTAGE-FE (FR3DV2-27 § 26.5) : flexion 26,5° / extension 26,5° depuis le neutre. Cherchée
    # sans succès (aucune mesure os-à-os de la flexion et de l'extension SÉPARÉES depuis un neutre n'a été ouverte) ; la
    # plus proche, Serra López et al. 2021 (J Hand Surg Glob Online 3(4):190-194, PMC8991865, tableau 2 : extension
    # max 58,4°, flexion max 39,9°, capteur au bout du pouce, pas l'os) n'est pas une mesure de la CMC. Valeur inchangée.
    # Abduction-adduction : ARC de Cooney WP, Lucca MJ, Chao EYS, Linscheid RL, J Bone Joint Surg Am 1981 ; 63(9) :
    # 1371-1381, doi:10.2106/00004623-198163090-00002, PMID 7320028, résumé : « 42 degrees of abduction-adduction »
    # (FR3DV2-27 § 13.2). Répartition : PAS DE SOURCE (§ 13.3), calibrée sur la pince par la règle de FR3DV2-26 § 10.10
    # (A = A0 + 5°, A0 = la plus petite butée où la pince sans marge est en face aux trois longueurs ; adduction = 42 − A
    # ≥ 7,5°). FR3DV2-27 § 17.1 : la règle REFAITE SANS LOI DE COUPLAGE, sur les axes de Crisco ci-dessous (H2 = 0°,
    # hypothèse) — `fr3d.checks.mesure_partage_abduction` : A0 = 20° ; sensibilité H2 : +30° -> A0 16°, −30° -> aucune
    # pince jusqu'à 30°. FR3DV2-27 § 18.1 : la règle STRICTE est appliquée — A = A0 + 5 = 25°, adduction 42 − 25 = 17°
    # (test `test_partage_abduction_25_17_regle_stricte_sans_loi`, retiré au § 34.4 : règle abandonnée). L'ancien 27 / 15° venait de A0 = 22° mesuré avec la
    # loi ψ = 0,5·φ + 0,5·α et les axes de Hollister (FR3DV2-26 § 10.12) : n'est plus une justification.
    # FR3DV2-27 § 27.1 (DÉCISION DE PEPPER, construction) : ABDUCTION 43° depuis le neutre (était 25°). Origine du
    # chiffre : la pose 2 du § 26.2 (pulpe du pouce contre la pulpe de l'annulaire, photo de profil) touche à +18° sur
    # la butée de 25° — 43° est la valeur qui donne ce contact dans B5 (P1 à 55°, l'angle de la photo). ATTENTION :
    # Cooney 1981 ne publie PAS 43° depuis un neutre ; il publie un ARC de 42° d'abduction-adduction. Avec l'adduction
    # inchangée (17°), l'arc de B5 vaut 43 + 17 = 60° (> 42° de Cooney). La règle A0 + 5 du § 18.1 (25°) n'est plus
    # appliquée. Adduction, flexion, extension : inchangées.
    # FR3DV2-27 § 28.1 — SOURCE DE L'ABDUCTION 43° (écrite telle que décidée) :
    #   « mesure photo Tony, arc publié 42° (Cooney 1981) dépassé »
    # Ce n'est pas une valeur de Cooney. L'adduction (17°) n'est PAS réduite : la pose 1 en a besoin. Arc de B5 : 60°.
    # HYP-PARTAGE-FE (rappel, historique) : le partage 26,5 / 26,5 était une HYPOTHÈSE NON SOURCÉE — remplacé au § 32.1.
    # FR3DV2-27 § 32.1 (DÉCISION DE PEPPER) : partage flexion / extension 35 / 18 PARTOUT (était 26,5 / 26,5), arc de
    # Cooney (53°) inchangé. Motif donné par Pepper (consigne, paraphrasée) : la flexion l'emporte nettement sur
    # l'extension (anatomie). NB : la consigne dit « MCP du pouce » ; le 35 / 18 chiffré au § 31.4 est celui de la CMC 1.
    # SOURCE DE LA RÉPARTITION : décision de Pepper (aucune mesure os-à-os publiée de la répartition, cf. ci-dessus).
    # FR3DV2-27 § 34 (clôture) — VALEURS RETENUES : flexion / extension 35 / 18, abduction 43° / adduction 17° (arc 60°),
    # pose 1 = LIMITE CONNUE (3,503 cm, à revoir avec les coques). Voie abandonnée : paliers d'adduction (arc 65-75°,
    # branche `fr3dv2-27-explo-adduction`, non fusionnée) — ≈ 90° d'arc nécessaires sous 0,3 cm, non tenable.
    butees_cmc: tuple = (("flexion", 35.0), ("extension", 18.0), ("abduction", 43.0), ("adduction", 17.0))
    SOURCE_PARTAGE_FE_CMC = "décision de Pepper (FR3DV2-27 § 32), 35 / 18, arc de Cooney 1981 (53°) inchangé"
    SOURCE_ABDUCTION_CMC = "mesure photo Tony, arc publié 42° (Cooney 1981) dépassé"
    # FR3DV2-27 § 28.2 : MC5 EST UN OS DE B5 (`auriculaire_mc`, parent `main`, porte la p1 de l'auriculaire) — trois
    # degrés de liberté à sa CMC, par le centre de CMC (base du métacarpien, `centre_cmc_rayon`) : flexion (autour de +v,
    # tête vers la paume), rotation axiale (autour de −u, face palmaire vers le pouce), abduction (autour de +w, tête vers
    # le pouce), composées dans cet ordre (`rigide_cmc_rayon`). Butées depuis la main à plat (degrés) :
    # - flexion 14,67 et rotation 27,30 : Buffi JH, Crisco JJ, Murray WM, J Biomech 2013 ; 46(12) : 2104-2108, tableau 1
    #   (étendues, 7 postures, 1 sujet) ;
    # - abduction : Buffi publie une étendue de 11,37° ; dans B5 elle est LIMITÉE AU CONTACT — la valeur maximale sans
    #   pénétration (bande de paume de MC5 contre celle de MC4, fixe), flexion et rotation à leurs butées, mesurée
    #   (`fr3d.checks.limite_abduction_cmc5`, § 28.3). Pas une préférence de réglage ; pas zéro. Mesure (dichotomie
    #   0,001°, toutes les paires d'os) : dernier angle propre 4,1277°, premier contact 4,1284° (`paume_annulaire /
    #   paume_auriculaire`, la première et la seule paire qui touche jusqu'à 11,37°) ; retenu 4,12° (arrondi au
    #   centième inférieur). Au-delà : 0,0141 cm à 5,7°, 0,0225 à 6°, 0,1064 à 8°, 0,3138 cm à 11,37°.
    # MC4 reste fixe (pas d'os, flexion 7,65 et rotation 8,44 de Buffi non ouvertes).
    butees_cmc5: tuple = (("flexion", 14.67), ("rotation", 27.30), ("abduction", 4.12))
    # FR3DV2-27 § 16.3 : PLUS DE LOI DE COUPLAGE. La rotation axiale du 1ᵉʳ métacarpien n'est ni un degré de liberté ni
    # une loi : c'est la rotation CONJOINTE produite par les deux axes publiés de Crisco 2015 (ci-dessous), dont
    # l'élévation hors du plan articulaire du trapèze porte le couplage publié — flexion ET abduction -> rotation
    # interne, extension et adduction -> externe (Envelope : « A positive ele angle … indicates coupling with internal
    # rotation » ; « can be computed as the product of θ and sin(ele) »). Elle est LUE sur la pose
    # (`rotation_axiale_trapeze`), dans le repère du trapèze.
    # Borne de la rotation axiale, dans le repère du trapèze : PAS DE SOURCE (§ 16.2) — l'Envelope 2015 (Crisco JJ,
    # Patel T, Halilaj E, Moore DC, J Biomech Eng 2015 ; 137(10) : 101002, doi:10.1115/1.4031117, PMC4574857) ne publie
    # ni maximum ni arc de rotation interne-externe : seulement θ (« ranged from 1.5 deg to 77 deg », Results, fig. 4)
    # et ele (pics « approximately −30 deg » et « 45 deg », Results, fig. 5 ; tableau 1 : harmonique d'amplitude
    # 36,566°). None = aucune butée de rotation axiale. L'arc de 17° de Cooney et al. 1981 (« 17 degrees of axial
    # rotation », résumé) est mesuré par rapport au 3ᵉ MÉTACARPIEN : il ne borne pas une rotation lue par rapport au
    # trapèze ; il reste cité (doc § 13.2, § 16.2), il n'est plus une butée.
    butee_rotation_axiale_deg: float | None = None
    # --- FR3DV2-27 § 16.3 : les axes de la CMC du pouce sont ceux de Crisco JJ, Halilaj E, Moore DC, Patel T, Weiss AP,
    # Ladd AL, J Hand Surg Am 2015 ; 40(2) : 289-296, doi:10.1016/j.jhsa.2014.10.062, PMC4306611, Results (moyennes),
    # dans le repère du trapèze de Halilaj 2013 (X volaire, Y proximal, Z radial ; azimut depuis +X vers +Z, élévation
    # hors du plan X-Z). FE : « 63° … radial to the dorsal (-X) » -> azimut 117°, « elevated … 21° … proximal » ; point
    # « 3.1 mm … proximal and 2.1 mm … dorsal ». AA : « 4° from the volar (X) … in the ulnar direction » -> azimut −4°,
    # « elevated … 25° … distal » -> −25° ; point « 9.2 mm … distal and 0.6 mm … ulnar ». Positions en mm (X, Y, Z).
    axe_crisco_fe: tuple = (117.0, 21.0, (-2.1, 3.1, 0.0))
    axe_crisco_aa: tuple = (-4.0, -25.0, (0.0, -9.2, -0.6))
    # Pose du repère du trapèze dans la main — HYPOTHÈSES (aucune source ne la donne ; doc § 15.2, § 16.3) :
    # H1 (hypothèse) : au neutre, le repère du trapèze coïncide avec celui du 1ᵉʳ métacarpien (neutre de Halilaj 2013,
    #   « the axes of the two segment coordinate systems are aligned ») et Y_TPM = −t_neutre.
    #   Remplacée par : une mesure du repère du trapèze et de l'axe du 1ᵉʳ métacarpien au neutre clinique dans un même
    #   examen (scanners du groupe de Crisco).
    # H2 (hypothèse) : Z_TPM (radial) dans le plan (t_neutre, w), côté +w ; `trapeze_torsion_deg` = torsion de plus
    #   autour de Y, 0 = H2 (sensibilité ±30° : FE entre 45 et 71° de −w, § 16.4).
    #   Remplacée par : la pose du trapèze par rapport à la paume (2ᵉ ou 3ᵉ métacarpien) — ticket à part.
    # H3 (hypothèse) : l'origine du repère du trapèze (point de selle) est C (`cmc`).
    #   Remplacée par : la position du point de selle par rapport à la base du 1ᵉʳ métacarpien de B5.
    # H4 (hypothèse) : les positions en mm valent pour une main de `longueur_main_axes_crisco` cm et suivent l'échelle
    #   de la main (Crisco normalise par la racine cubique du volume du trapèze sans donner la taille de référence).
    #   Remplacée par : la taille de référence de la normalisation de Crisco 2015.
    trapeze_torsion_deg: float = 0.0
    longueur_main_axes_crisco: float = 18.1831
    # --- FR3DV2-26 § 10.9 (HISTORIQUE depuis FR3DV2-27 § 16.3 : `axes_cmc_hollister`, plus les axes de B5) : les deux
    # axes de la CMC OBLIQUES et DÉCALÉS (non concourants), d'après Hollister et al.
    # 1992 relu dans Santos & Valero-Cuevas 2006 (le texte de Hollister n'a pas pu être lu : source secondaire).
    # torsion de Denavit-Hartenberg de l'axe FE (dans le trapèze) à l'axe AA (dans la base du métacarpien), autour de
    # leur normale commune orientée vers le distal, dans la convention de B5 (main gauche, abduction > 0) : −100°, soit
    # 80° entre les deux droites (Santos 2006, tableau II, z1 -> z2 : α ≈ −80° dans leur convention, main droite,
    # adduction > 0 ; conversion au § 10.9). −90° = les deux axes orthogonaux du § 10.
    cmc_torsion_deg: float = -100.0
    # longueur de la normale commune entre les deux axes, en fraction de la longueur du métacarpien : 1,26 cm pour un
    # métacarpien de 5,29 cm (Santos 2006, tableaux I et II) -> 0,238 ; 0 = axes concourants
    cmc_decalage_rel: float = 0.238
    # position de l'axe AA le long du métacarpien depuis sa base (C) : l/L = 0,125 (Hollister 1992, Santos tableau I)
    cmc_aa_depuis_base_rel: float = 0.125
    # orientation axiale du métacarpien au neutre (rotation autour de son axe propre, > 0 = interne), ESTIMÉE par la
    # pulpe du pouce de la silhouette (§ 10.9, `fr3d.checks.orientation_axiale_cmc`) : une constante de la pose neutre
    # (passage construction -> neutre), pas un degré de liberté ni une loi. 0 = l'orientation implicite du § 10.8. Estimation 19,06° (incertitude
    # de lecture ±2,5°), arrondie au dixième (test `test_orientation_axiale_estimee`). FR3DV2-27 § 31.1 : réestimée
    # dans la géométrie du § 30 AVEC le neutre remesuré : 21,05° (±2,66) -> 21,0 (était 19,1 ; 18,85 avec l'ancien
    # neutre, § 30.4 — l'estimation dépend du neutre, pas d'elle-même).
    pouce_orientation_axiale_deg: float = 21.0
    # écartement des doigts à la MCP (abduction / adduction de part et d'autre de l'axe du majeur), butées ± (Pepper)
    butees_ecartement: tuple = (("index", 20.0), ("majeur", 10.0), ("annulaire", 15.0), ("auriculaire", 20.0))
    # FR3DV2-29 passe 2, § 9.5 : correction AU NIVEAU DU DOIGT ENTIER du déficit résiduel après P1 (> 0,10 cm) : un
    # facteur unique sur les trois phalanges du doigt = (longueur du doigt sur la peau) / (somme de ses phalanges), donc la
    # répartition entre phalanges reste celle de Buchholz (la peau ne donne aucune référence par phalange) ; le
    # métacarpien, la MCP et la paume ne bougent pas (`u_mcp` lit les rapports de Buchholz seuls). Relatif à
    # `longueur_main` : il suit les × 0,9 / 1,1 de la pince. Valeur : longueur_main_p1.json, `residuels.apres_P1`,
    # `facteur_doigt_entier`, arrondi à 1e-6 ; test `test_facteur_doigt_entier_mesure`.
    facteurs_doigts: tuple = (("auriculaire", 1.078172),)
    # FR3DV2-30 § 8 (point 2, Pepper) : congé de l'arête extérieure des joues (entre la face cylindrique r =
    # distance_pont et la face extérieure |x_k| = j1), UN RAYON PAR CHARNIÈRE (cm), le même des deux côtés ; absent = 0 =
    # la joue cylindrique d'avant, à l'identique. Rayon ≤ epaisseur_joue (le congé maximal, § 8.2 : au-delà on réduirait
    # la joue dans le plan de flexion). Valeurs : sections_charnieres.json, `revision2.selection` (le plus petit rayon au
    # pas de 0,01 cm qui fait tenir la charnière des deux côtés, sinon le maximum) ; test `test_conges_retenus`.
    # Retenu (§ 8.5) : 0,20 cm (le congé maximal) sur les 13 charnières qui ne tiennent pas même au maximum ; la MCP du
    # pouce tient sans congé (0). FR3DV2-30 § 17 : les cinq charnières de la famille distale (quatre IPD, IPP de
    # l'auriculaire) portent la charnière compacte, qui n'a pas de congé : leurs entrées sont retirées (8 restent).
    conges_joues: tuple = champ_de_charniere(
        (("annulaire_ipp", 0.2), ("annulaire_mcp", 0.2), ("auriculaire_mcp", 0.2),
         ("index_ipp", 0.2), ("index_mcp", 0.2),
         ("majeur_ipp", 0.2), ("majeur_mcp", 0.2), ("pouce_ip", 0.2)), neutre=0.0)
    # FR3DV2-30 § 14 : la RÉDUCTION DANS LES AXES (`reductions_axes`, 3c04730) est ABANDONNÉE et retirée (§ 14.8) : elle
    # ne règle pas le coin de joue, le bec bute sur le pont à 0,5025 cm (la butée disparaîtrait), et sur e_w les becs
    # inclinés ne rendent qu'une partie de la réduction. Les charnières sont revenues à leurs cotes d'avant (6ff8e2f).
    # FR3DV2-30 (Pepper, mise à l'échelle homothétique) : FACTEUR D'ÉCHELLE s PAR CHARNIÈRE, le même à gauche et à
    # droite ; absent = 1 = la charnière dessinée par `charniere`, à l'identique. Valeurs, origine et règle : étapes 3 à 5
    # (docs/FR3DV2-30-sections-charnieres.md § 15). Paramètre de charnière : il entre dans l'empreinte par construction.
    # - Ce que s fait : homothétie CENTRÉE SUR J de toutes les pièces de la charnière (`charniere(echelle=s)`) ; elle ne
    #   touche NI l'axe de flexion (J, k), NI les butées (angle_bec invariant), NI les longueurs, NI les amplitudes.
    # - Origine : sections_charnieres.json, `echelle.<famille>.charnieres.<nom>` (fr3d/blender/echelle_charnieres.py) —
    #   le plus grand s, le même des deux côtés, qui garde la marge (0,21 cm) dans toutes les directions θ ;
    #   dichotomie au 0,001, ARRONDI AU 0,01 INFÉRIEUR (fr3d.checks.sections_charnieres.echelle_retenue), verdict à la
    #   mesure. Plancher : aucune pièce sous PLANCHER_EPAISSEUR_CM (s >= 0,588) — sinon non appliqué, présenté.
    # - Famille IPP + IP du pouce (étape 3, § 15.2) : index 0,74 (s* 0,746), majeur 0,81 (0,817), annulaire 0,74
    #   (0,748), pouce IP 0,82 (0,820). IPP de l'auriculaire : s* 0,576 -> 0,57, SOUS LE PLANCHER (paroi du tenon
    #   0,097 cm) : NON appliquée, présentée à Pepper.
    # - IPD (étape 4, § 15.3) : toutes sous le plancher (s 0,51 / 0,53 / 0,45 / 0,33) : AUCUNE appliquée.
    # - MCP (étape 5, § 15.4) : annulaire 0,87 (s* 0,876). Auriculaire : PROVISOIRE, le facteur de l'annulaire — sa
    #   peau n'est pas lisible sous la commissure (P1 non lisible, § 13.3), et un doigt plus fin ne peut pas exiger une
    #   charnière plus grande que son voisin. Majeur : tient (rien). Index : 0,012 cm, accepté par Pepper comme dans le
    #   bruit (rien).
    # Test : test_echelles_retenues.
    echelles_charnieres: tuple = champ_de_charniere((("annulaire_ipp", 0.74), ("annulaire_mcp", 0.87),
                                                     ("auriculaire_mcp", 0.87), ("index_ipp", 0.74),
                                                     ("majeur_ipp", 0.81), ("pouce_ip", 0.82)), neutre=1.0)
    # FR3DV2-30 § 16 : la CHARNIÈRE COMPACTE (chape à axe traversant, `CharniereCompacte`) — ses cotes, une seule fois
    # pour toutes les charnières qui la portent, et la table des charnières qui la portent (`(nom, True)` ; absent ou
    # False = le dessin de `charniere`). Paramètres de charnière : ils entrent dans l'empreinte par construction. Une
    # charnière compacte n'a pas de congé de joue (refusé par `controles_propres`) ; une échelle s'y appliquerait comme
    # à l'autre dessin (homothétie centrée sur J), mais aucune n'est posée. Valeurs, choix et mesures : doc § 16.
    charniere_compacte: CharniereCompacte = champ_de_charniere(fabrique=CharniereCompacte)
    # § 17 : la famille distale (SC.FAMILLE_COMPACTE) — les quatre IPD et l'IPP de l'auriculaire ; leurs congés de joue
    # sont retirés de `conges_joues` (la compacte n'en a pas). Test : test_compactes_retenues.
    charnieres_compactes: tuple = champ_de_charniere(
        (("annulaire_ipd", True), ("auriculaire_ipd", True), ("auriculaire_ipp", True), ("index_ipd", True),
         ("majeur_ipd", True)), neutre=False)
    segments: int = champ_de_charniere(16)   # résolution des maillages, charnières comprises
    # FR3DV2-30 § 18 (règle de Pepper, jeu minimal 0,03 cm) : RETRAITS LOCAUX SUR LA PHALANGE DISTALE d'une charnière
    # (la pièce mobile) — (charnière, face, profondeur en cm). Rien d'autre ne bouge : ni s, ni l'axe, ni les butées, ni
    # les longueurs, ni les pièces de la charnière. Le retrait est un MÉPLAT : la section de la phalange est tronquée à
    # (rayon − profondeur) sur la face dite, depuis le début de la phalange jusqu'à la portée de la pièce fixe plus le
    # jeu minimal (`portee_retrait`), puis un chanfrein à 45° rend la section ronde.
    # - « laterale » : les deux faces le long de l'axe de flexion (vers les joues c et r) ; profondeur = rayon −
    #   (j0·s − 0,03), exacte (les joues sont planes) ; portée : le rayon des joues (distance_pont·s) ;
    # - « palmaire » : la face vers n (celle que la flexion amène contre la phalange proximale) ; portée : le bord de
    #   la phalange proximale (hypot(fin de la proximale, son rayon)) ; profondeur lue à la mesure (§ 18.3).
    # Table de paires (« <charnière>/<face> », profondeur), au format des autres tables. PARAMÈTRE DE CHARNIÈRE
    # (FR3DV2-30, empreinte) : le méplat est la forme de la phalange mobile au droit de la charnière, dans son repère ;
    # l'oracle de l'empreinte (`signature_charnieres`) la lit sur la phalange construite. Valeurs et mesures : doc § 18 ;
    # test `test_retraits_phalanges`.
    retraits_phalanges: tuple = champ_de_charniere((("annulaire_ipp/laterale", 0.021), ("annulaire_mcp/laterale", 0.0055),
                                                    ("auriculaire_ipp/palmaire", 0.0219),
                                                    ("auriculaire_mcp/laterale", 0.0055),
                                                    ("index_ipp/laterale", 0.021)))
    # FR3DV2-30 § 18 (règle de Pepper) : JEU MINIMAL entre deux pièces en mouvement relatif, sur toute l'amplitude (cm) —
    # le plus petit jeu dessiné de B5 (son jeu radial) et le jeu unique de la charnière compacte. La géométrie le lit
    # ICI : l'alésage de la pièce mobile (`rayon_alesage`) et la portée des méplats (`portee_retrait`). Ce n'est PAS
    # `fr3d.checks.main.PLANCHER_CM` (0,001 cm), qui est un détecteur de contact. Le seuil du contrôle est la règle,
    # `fr3d.checks.jeux.JEU_MINIMAL_CM` (test `test_le_parametre_est_la_regle`).
    jeu_minimal_cm: float = champ_de_charniere(0.03)

    def retraits_lus(self) -> list[tuple[str, str, float]]:
        """§ 18 : [(charnière, face, profondeur)] lus dans `retraits_phalanges`."""
        return [(*k.split("/", 1), x) for k, x in self.retraits_phalanges]

    def butee(self, joint: str) -> float:
        return dict(self.butee_flexion + self.butee_pouce)[joint]

    def conge_joue(self, charniere: str) -> float:
        """FR3DV2-30 § 8 : rayon du congé des joues de la charnière `<doigt>_<articulation>` (0 : pas de congé)."""
        return dict(self.conges_joues).get(charniere, 0.0)

    def echelle_charniere(self, charniere: str) -> float:
        """FR3DV2-30 § 15 : facteur d'échelle de la charnière `<doigt>_<articulation>` (1 : la charnière dessinée)."""
        return dict(self.echelles_charnieres).get(charniere, 1.0)

    def retraits(self, charniere: str) -> list[tuple[str, float]]:
        """FR3DV2-30 § 18 : [(face, profondeur)] des retraits sur la phalange distale de la charnière."""
        return [(f, x) for n, f, x in self.retraits_lus() if n == charniere]

    def compacte(self, charniere: str):
        """FR3DV2-30 § 16 : la `CharniereCompacte` si la charnière `<doigt>_<articulation>` la porte, sinon None."""
        return self.charniere_compacte if dict(self.charnieres_compactes).get(charniere, False) else None

    def dessin(self, charniere: str):
        """Les cotes de la charnière telle qu'elle est DESSINÉE (avant échelle) : compacte (§ 16) ou `charniere`."""
        return self.compacte(charniere) or self.charniere

    def butee_cmc(self, sens: str) -> float:
        return dict(self.butees_cmc)[sens]

    def butee_cmc5(self, sens: str) -> float:
        return dict(self.butees_cmc5)[sens]

    def butee_ecartement(self, doigt: str) -> float:
        return dict(self.butees_ecartement)[doigt]

    def longueurs_buchholz(self, doigt: str) -> tuple:
        """Les longueurs de Buchholz seules (k × longueur_main), sans la correction du doigt entier."""
        return tuple(k * self.longueur_main for k in SEGMENTS_BUCHHOLZ[doigt])

    def facteur_doigt(self, doigt: str) -> float:
        return dict(self.facteurs_doigts).get(doigt, 1.0)

    def longueurs(self, doigt: str) -> tuple:
        """(métacarpien, phalanges…) : Buchholz × longueur_main, phalanges × le facteur du doigt entier (§ 9.5)."""
        L = self.longueurs_buchholz(doigt)
        f = self.facteur_doigt(doigt)
        return (L[0],) + tuple(x * f for x in L[1:])


PARAMS = Parametres()


# ----------------------------------------------------------------------------------------------- repère
def repere() -> dict:
    r = B4.repere_gauche()
    return {"W": r["W"], "u": r["u"], "v": r["v"], "w": r["w"]}


def local(uvw: tuple) -> Vec:
    """Point (u, v, w) du repère de la main -> repère squelette, côté gauche."""
    r = repere()
    return add(r["W"], add(scale(r["u"], uvw[0]), add(scale(r["v"], uvw[1]), scale(r["w"], uvw[2]))))


def direction(uvw: tuple) -> Vec:
    r = repere()
    return unit(add(scale(r["u"], uvw[0]), add(scale(r["v"], uvw[1]), scale(r["w"], uvw[2]))))


def v_doigt(doigt: str, p: Parametres = PARAMS) -> float:
    return (DOIGTS.index(doigt) - 1.5) * p.entraxe_doigts


def u_mcp(doigt: str, p: Parametres = PARAMS) -> float:
    """Le majeur finit à longueur_main ; les autres MCP se placent par la différence des métacarpiens (Buchholz).
    FR3DV2-29 § 9.5 : sur les rapports de Buchholz SEULS — corriger un doigt entier ne déplace aucune MCP."""
    m = p.longueurs_buchholz("majeur")
    u_maj = p.longueur_main - (m[1] + m[2] + m[3])
    return u_maj + (p.longueurs(doigt)[0] - m[0])


def centres_doigt(doigt: str, p: Parametres = PARAMS) -> dict:
    """Centres au repos (repère squelette, côté gauche) : mcp, ipp, ipd, bout (bout du doigt, extrémité)."""
    L = p.longueurs(doigt)
    u0, v0 = u_mcp(doigt, p), v_doigt(doigt, p)
    return {"mcp": local((u0, v0, 0.0)), "ipp": local((u0 + L[1], v0, 0.0)), "ipd": local((u0 + L[1] + L[2], v0, 0.0)),
            "bout": local((u0 + L[1] + L[2] + L[3], v0, 0.0))}


# FR3DV2-27 § 28.2 : les rayons dont le MÉTACARPIEN est un os de B5 (mobile à sa CMC). Seul MC5 ; MC4 reste fixe.
OS_MC_MOBILES = ("auriculaire",)
SENS_CMC5 = ("flexion", "rotation", "abduction")


def os_du_rayon(doigt: str) -> tuple[str, ...]:
    """Les os de B5 du rayon, du proximal au distal : `<d>_mc` (s'il est mobile), puis les trois phalanges."""
    return ((f"{doigt}_mc",) if doigt in OS_MC_MOBILES else ()) + tuple(f"{doigt}_{ph}" for ph in PHALANGES)


def os_porteur_mcp(doigt: str) -> str:
    """L'os qui porte les femelles de la MCP du doigt (et que la p1 partage par l'axe) : `<d>_mc` ou `main`."""
    return f"{doigt}_mc" if doigt in OS_MC_MOBILES else "main"


def centre_cmc_rayon(doigt: str, p: Parametres = PARAMS) -> Vec:
    """Centre de CMC (Buchholz) : base du métacarpien (u = u_mcp − L_mc, v = v_doigt, w = 0)."""
    return local((u_mcp(doigt, p) - p.longueurs(doigt)[0], v_doigt(doigt, p), 0.0))


def rigide_cmc_rayon(doigt: str, flexion: float, rotation: float, abduction: float,
                     p: Parametres = PARAMS) -> "Rigide":
    """Le métacarpien à sa CMC (§ 28.2) : rotation axiale (autour de −u), puis flexion (autour de +v), puis abduction
    (autour de +w, > 0 : la tête part vers −v, le pouce), toutes par le centre de CMC. Identique à l'arche de
    `fr3d.checks.arche_flexion.rigide_rayon` (flexion, rotation, deviation)."""
    r = repere()
    C = centre_cmc_rayon(doigt, p)
    R = rot(C, r["v"], flexion).apres(rot(C, direction((-1.0, 0.0, 0.0)), rotation))
    return rot(C, r["w"], abduction).apres(R) if abduction else R


# Axe des PIÈCES de la CMC (cylindre, manchon, bras) dans la pose de construction : c'était l'axe de l'opposition.
# FR3DV2-26 § 10 : ce n'est plus un degré de liberté (la CMC est en selle, deux axes) ; la géométrie des pièces est
# gardée telle quelle — sa réalisation mécanique en cardan est une dette (§ 10.6).
AXE_PIECES_CMC = (1.0, 0.0, 0.5)


def repere_pouce(p: Parametres = PARAMS) -> dict:
    """Pouce dans la pose de CONSTRUCTION des pièces : C (centre de la CMC), t (le long du pouce), n (sens de la
    flexion MCP / IP : vers les doigts), k (axe de flexion MCP / IP, t -> n), a (axe des pièces de la CMC)."""
    b = math.radians(p.angle_pouce_repos_deg)
    t = direction((math.cos(b), -math.sin(b), 0.0))
    g = math.radians(p.inclinaison_flexion_pouce_deg)
    n = direction((math.sin(b) * math.cos(g), math.cos(b) * math.cos(g), math.sin(g)))
    return {"C": local(p.cmc), "t": t, "n": n, "k": unit(cross(t, n)), "a": direction(AXE_PIECES_CMC)}


def t_neutre(p: Parametres = PARAMS) -> Vec:
    """Direction du métacarpien du pouce au repos (neutre mesuré, § 10.8) : abduction radiale ρ (vers −v) et palmaire π
    (vers +w) depuis u."""
    rr, pp = math.radians(p.pouce_neutre_radial_deg), math.radians(p.pouce_neutre_palmaire_deg)
    return direction((math.cos(pp) * math.cos(rr), -math.cos(pp) * math.sin(rr), math.sin(pp)))


def repere_trapeze(p: Parametres = PARAMS) -> dict:
    """Le repère du trapèze de Halilaj 2013 (X volaire, Y proximal, Z radial, origine au point de selle) posé dans la
    main par les HYPOTHÈSES H1-H3 (`Parametres`, doc § 16.3) ; `p.trapeze_torsion_deg` tourne Z autour de Y (0 = H2).
    Le repère posé est indirect dans B5, main gauche (`main_droite` = faux)."""
    r = repere()
    t_n = t_neutre(p)
    Y = scale(t_n, -1.0)                                                   # H1
    Z = unit(sub(r["w"], scale(t_n, dot(r["w"], t_n))))                    # H2
    if p.trapeze_torsion_deg:
        Z = unit(appliquer(rotation(Y, p.trapeze_torsion_deg), Z))
    X = unit(cross(Y, Z))
    if dot(X, r["v"]) < 0.0:
        X = scale(X, -1.0)
    return {"O": local(p.cmc), "X": X, "Y": Y, "Z": Z, "main_droite": dot(cross(X, Y), Z) > 0.0}   # H3 : O = C


def droite_crisco(axe: tuple, T: dict) -> Vec:
    """Direction unitaire (repère squelette) d'un axe publié (azimut, élévation, …) dans le repère du trapèze `T`."""
    az, el = math.radians(axe[0]), math.radians(axe[1])
    return unit(add(scale(T["X"], math.cos(el) * math.cos(az)),
                    add(scale(T["Z"], math.cos(el) * math.sin(az)), scale(T["Y"], math.sin(el)))))


def axes_cmc(p: Parametres = PARAMS) -> dict:
    """CMC du pouce en selle : les axes de Crisco 2015 (FR3DV2-27 § 16.3) posés dans la main sous H1-H4, et le
    métacarpien en position NEUTRE. Mêmes clés que les axes d'avant (`axes_cmc_hollister`) :
    - `C`, `t_neutre` : centre de la base du métacarpien, direction du métacarpien au neutre ;
    - `fe`, `P_fe` : axe de flexion-extension (dans le trapèze, fixe), signé pour que la flexion > 0 amène le
      métacarpien vers X_TPM (volaire, +v) ;
    - `aa`, `P_aa` : axe d'abduction-adduction au neutre (porté par le métacarpien), signé pour que l'abduction > 0
      l'amène vers Z_TPM (+w : abduction palmaire) ;
    - `n` : fe × aa normé. Positions : mm du repère du trapèze -> cm, à l'échelle de la main (H4)."""
    T = repere_trapeze(p)
    t_n = t_neutre(p)
    ech = 0.1 * p.longueur_main / p.longueur_main_axes_crisco
    out = {"C": local(p.cmc), "t_neutre": t_n}
    for nom, ax, cible in (("fe", p.axe_crisco_fe, T["X"]), ("aa", p.axe_crisco_aa, T["Z"])):
        d = droite_crisco(ax, T)
        q = ax[2]
        P = add(T["O"], add(scale(T["X"], q[0] * ech), add(scale(T["Y"], q[1] * ech), scale(T["Z"], q[2] * ech))))
        if dot(sub(appliquer(rotation(d, 1.0), t_n), t_n), cible) < 0.0:
            d = scale(d, -1.0)
        out[nom], out[f"P_{nom}"] = d, P
    out["n"] = unit(cross(out["fe"], out["aa"]))
    return out


def rotation_axiale_trapeze(R: Rigide, p: Parametres = PARAMS) -> dict:
    """La rotation du 1ᵉʳ métacarpien (Rigide `R`, depuis le neutre) lue dans le repère articulaire de Halilaj 2013 :
    séquence ZYX, Z = flexion-extension (trapèze), Y flottant = rotation interne-externe, X = abduction-adduction,
    repères alignés au neutre (H1-H2). > 0 = rotation INTERNE (pulpe vers les doigts), étalonné sur une rotation pure
    autour de t_neutre (le repère posé dans une main gauche est indirect). Degrés."""
    T = repere_trapeze(p)
    B = [T["X"], T["Y"], T["Z"]]

    def lire(Rm):
        M = [[dot(B[i], appliquer(Rm, B[j])) for j in range(3)] for i in range(3)]
        b = math.degrees(math.asin(max(-1.0, min(1.0, -M[2][0]))))
        a = math.degrees(math.atan2(M[1][0], M[0][0]))
        c = math.degrees(math.atan2(M[2][1], M[2][2]))
        return a, b, c
    s = 1.0 if lire(rotation(t_neutre(p), 10.0))[1] > 0.0 else -1.0
    a, b, c = lire(R.R)
    return {"z_flexion_deg": round(a, 3), "rotation_interne_deg": round(s * b, 3), "x_abduction_deg": round(c, 3)}


def axes_cmc_hollister(p: Parametres = PARAMS) -> dict:
    """HISTORIQUE (axes de B5 de FR3DV2-26 § 10.9 à FR3DV2-27 § 15 ; remplacés par `axes_cmc`, Crisco 2015, au
    § 16.3) — gardé pour les lectures comparatives (`fr3d.checks.axes_crisco`, `axes_cmc_pouce`).
    CMC du pouce en selle (FR3DV2-26 § 10, § 10.9) : axes et métacarpien en position NEUTRE.

    - `C` : centre de la base du métacarpien (`Parametres.cmc`) ; `t_neutre` : direction du métacarpien au neutre ;
    - `fe`, `P_fe` : axe de flexion-extension, fixe dans la paume (dans le trapèze), direction −w (normale à la paume) :
      flexion > 0 amène le métacarpien vers +v (à travers la paume, côté cubital) ; extension < 0 ;
    - `aa`, `P_aa` : axe d'abduction-adduction AU NEUTRE, porté par le métacarpien (dans sa base) : abduction > 0 éloigne
      le métacarpien de la paume (abduction palmaire) ; adduction < 0 ;
    - `n` : leur normale commune, orientée du trapèze vers le métacarpien (la composante de t_neutre perpendiculaire à
      fe). § 10.9 (Hollister et al. 1992, par Santos & Valero-Cuevas 2006) : `aa` = fe tourné de `cmc_torsion_deg`
      autour de n (−90° = orthogonaux, le § 10) ; `P_aa` sur l'axe du métacarpien à `cmc_aa_depuis_base_rel` × L_mc de C ;
      `P_fe` = P_aa − `cmc_decalage_rel` × L_mc × n (les deux axes sont à cette distance l'un de l'autre, non
      concourants ; 0 = concourants)."""
    r = repere()
    t_n = t_neutre(p)
    fe = scale(r["w"], -1.0)
    n = unit(sub(t_n, scale(fe, dot(t_n, fe))))
    aa = rotation(n, p.cmc_torsion_deg)
    aa = unit(appliquer(aa, fe))
    L_mc = p.longueurs("pouce")[0]
    C = local(p.cmc)
    P_aa = add(C, scale(t_n, p.cmc_aa_depuis_base_rel * L_mc))
    P_fe = sub(P_aa, scale(n, p.cmc_decalage_rel * L_mc))
    return {"C": C, "t_neutre": t_n, "fe": fe, "aa": aa, "n": n, "P_fe": P_fe, "P_aa": P_aa}


def rigide_cmc(flexion: float, abduction: float, p: Parametres = PARAMS, axes: dict | None = None) -> Rigide:
    """Pouce NEUTRE -> pouce à (flexion, abduction) de CMC : abduction autour de l'axe AA porté par le métacarpien (par
    P_aa), puis flexion-extension autour de l'axe FE fixe (par P_fe). Axes obliques et décalés (Crisco 2015, § 16.3) :
    la base du métacarpien se déplace, et la rotation axiale (conjointe) suit de l'élévation des axes — aucune loi.
    `axes` : POUR LECTURE, d'autres axes au format de `axes_cmc` (ex. `axes_cmc_hollister`) ; None = ceux de B5."""
    a = axes if axes is not None else axes_cmc(p)
    return rot(a["P_fe"], a["fe"], flexion).apres(rot(a["P_aa"], a["aa"], abduction))


def rotation_axiale_cmc(flexion: float, abduction: float, p: Parametres = PARAMS) -> float:
    """Rotation axiale TOTALE du 1ᵉʳ métacarpien à (flexion, abduction) de CMC, lue dans le repère du trapèze
    (`rotation_axiale_trapeze`), degrés, > 0 = interne."""
    return float(rotation_axiale_trapeze(rigide_cmc(flexion, abduction, p), p)["rotation_interne_deg"])


def cmc_de_construction(p: Parametres = PARAMS) -> tuple:
    """Angles du PASSAGE de liaison construction -> neutre (§ 10.3, § 10.8), inchangés : le métacarpien de construction
    est dans le plan de la paume à `angle_pouce_repos_deg` de u vers −v ; depuis le neutre, deux rotations par C (autour
    de −w puis de t_neutre × w, l'ancienne paire orthogonale concourante). Ce passage place les pièces au repos ; ce
    n'est PAS la cinématique de la CMC (§ 10.9 : `rigide_cmc`)."""
    return (p.pouce_neutre_radial_deg - p.angle_pouce_repos_deg, -p.pouce_neutre_palmaire_deg)


def passage_construction_neutre(p: Parametres = PARAMS) -> Rigide:
    """Pièces du pouce (pose de construction) -> pouce au NEUTRE (le repos), explicite (§ 10.9) : la direction du
    métacarpien de construction amenée sur t_neutre, base en C, par les deux rotations de `cmc_de_construction` (celles
    du § 10.8, gardées : avec `pouce_orientation_axiale_deg` = 0, le pouce au repos est exactement celui du § 10.8), puis
    l'orientation axiale estimée par la pulpe, autour de t_neutre par C."""
    r = repere()
    C, t_n = local(p.cmc), t_neutre(p)
    fe0, aa0 = cmc_de_construction(p)
    vers_construction = rot(C, scale(r["w"], -1.0), fe0).apres(rot(C, unit(cross(t_n, r["w"])), aa0))
    return rot(C, t_n, p.pouce_orientation_axiale_deg).apres(vers_construction.inverse())


def rigide_pouce(flexion: float, abduction: float, p: Parametres = PARAMS) -> Rigide:
    """Pièces du pouce (pose de construction) -> pouce à (flexion, abduction) de CMC depuis le neutre :
    CMC(φ, α) ∘ passage construction -> neutre. À (0, 0), le pouce est au neutre (la pose vide = le repos)."""
    return rigide_cmc(flexion, abduction, p).apres(passage_construction_neutre(p))


def cmc_de_construction_lue(p: Parametres = PARAMS, iterations: int = 50) -> tuple:
    """POUR LECTURE (recalage, § 10.9) : les angles (flexion, abduction) des axes obliques qui ramènent la DIRECTION du
    métacarpien du neutre à celle de la pose de construction (la position de la base n'est pas exigée : axes décalés).
    Newton à deux inconnues sur les deux composantes transverses."""
    b = math.radians(p.angle_pouce_repos_deg)
    return cmc_lue(direction((math.cos(b), -math.sin(b), 0.0)), p, iterations, cmc_de_construction(p))


def cmc_lue(cible: Vec, p: Parametres = PARAMS, iterations: int = 50, depart: tuple = (0.0, 0.0),
            axes: dict | None = None) -> tuple:
    """POUR LECTURE : les angles (flexion, abduction) de CMC, depuis le neutre, qui amènent la DIRECTION du métacarpien
    de t_neutre sur `cible` (repère squelette, côté gauche). Newton à deux inconnues sur les deux composantes
    transverses, depuis `depart`. `cible` doit être unitaire."""
    a = axes if axes is not None else axes_cmc(p)
    e1 = unit(cross(cible, a["fe"]))
    e2 = unit(cross(cible, e1))
    x = list(depart)

    def f(y):
        d = rigide_cmc(y[0], y[1], p, a).vecteur(a["t_neutre"])
        return (dot(d, e1), dot(d, e2))
    for _ in range(iterations):
        f0 = f(x)
        if math.hypot(*f0) < 1e-12:
            break
        J = [[(f((x[0] + h0, x[1] + h1))[i] - f0[i]) / 1e-4 for (h0, h1) in ((1e-4, 0.0), (0.0, 1e-4))] for i in range(2)]
        det = J[0][0] * J[1][1] - J[0][1] * J[1][0]
        if abs(det) < 1e-14:
            break
        x[0] -= (J[1][1] * f0[0] - J[0][1] * f0[1]) / det
        x[1] -= (-J[1][0] * f0[0] + J[0][0] * f0[1]) / det
    return tuple(x)


def sens_ecartement(doigt: str) -> float:
    """+1 si l'abduction du doigt va vers +v (cubital), −1 vers −v (radial). Abduction = s'éloigner de l'axe du
    majeur ; pour le majeur lui-même, abduction = vers l'index (radiale), adduction = vers l'annulaire (cubitale)."""
    return -1.0 if doigt in ("index", "majeur") else 1.0


def axe_ecartement(doigt: str) -> Vec:
    """Axe de l'écartement à la MCP, fixe dans la paume, ±w : un angle > 0 (abduction) amène u vers sens × v."""
    return scale(repere()["w"], -sens_ecartement(doigt))


def centres_pouce(p: Parametres = PARAMS) -> dict:
    r = repere_pouce(p)
    L = p.longueurs("pouce")
    C, t = r["C"], r["t"]
    return {"cmc": C, "pouce_mcp": add(C, scale(t, L[0])), "pouce_ip": add(C, scale(t, L[0] + L[1])),
            "bout": add(C, scale(t, L[0] + L[1] + L[2]))}


# ----------------------------------------------------------------------------------------------- transformations
@dataclass(frozen=True)
class Rigide:
    R: tuple = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    t: Vec = (0.0, 0.0, 0.0)

    def point(self, q: Vec) -> Vec:
        return add(appliquer(self.R, q), self.t)

    def vecteur(self, q: Vec) -> Vec:
        return appliquer(self.R, q)

    def apres(self, autre: "Rigide") -> "Rigide":
        """self ∘ autre : autre d'abord."""
        R = tuple(tuple(sum(self.R[i][k] * autre.R[k][j] for k in range(3)) for j in range(3)) for i in range(3))
        return Rigide(R, add(appliquer(self.R, autre.t), self.t))

    def maillage(self, m: Maillage) -> Maillage:
        return Maillage(tuple(self.point(q) for q in m.sommets), m.faces, dict(m.meta))

    def inverse(self) -> "Rigide":
        Rt = tuple(tuple(self.R[j][i] for j in range(3)) for i in range(3))
        return Rigide(Rt, scale(appliquer(Rt, self.t), -1.0))

    def matrice4(self) -> tuple:
        """Matrice homogène 4 × 4 (lignes), pour les scènes (numpy / Blender)."""
        return tuple(tuple(self.R[i]) + (self.t[i],) for i in range(3)) + ((0.0, 0.0, 0.0, 1.0),)

    def miroir(self) -> "Rigide":
        """S T S, S = symétrie par X = 0 : la transformation du côté droit."""
        S = (-1.0, 1.0, 1.0)
        R = tuple(tuple(S[i] * self.R[i][j] * S[j] for j in range(3)) for i in range(3))
        return Rigide(R, (-self.t[0], self.t[1], self.t[2]))


def rot(centre: Vec, axe: Vec, angle_deg: float) -> Rigide:
    R = rotation(axe, angle_deg)
    return Rigide(R, sub(centre, appliquer(R, centre)))


# ----------------------------------------------------------------------------------------------- poses
def angles_doigt(t_ipp: float) -> dict:
    """Le degré de liberté d'un doigt : t = angle de l'IPP (degrés, négatif = extension)."""
    return {"mcp": RAPPORT_MCP_IPP * t_ipp, "ipp": t_ipp, "ipd": RAPPORT_IPD_IPP * t_ipp}


def angles_pouce(flexion_mcp: float) -> dict:
    return {"pouce_mcp": flexion_mcp, "pouce_ip": RAPPORT_IP_MCP_POUCE * flexion_mcp}


def transformations(pose: dict | None, p: Parametres = PARAMS, cote: str = "L") -> dict:
    """Transformation de chaque os de la main (repère squelette), l'os `main` fixe.

    pose : {"doigts": {doigt: t_ipp} | ou {doigt: {"mcp": a, "ipp": b, "ipd": c, "ecart": e}} (angles libres),
            "pouce": {"cmc_flexion": φ, "cmc_abduction": α, "flexion": β}
                     ou {"cmc_flexion": φ, "cmc_abduction": α, "pouce_mcp": a, "pouce_ip": b},
            "cmc5": {"flexion": f, "rotation": r, "abduction": d}} (FR3DV2-27 § 28.2, os `auriculaire_mc`, 0 par
    défaut ; les butées `butees_cmc5` bornent la recherche, pas cette fonction).
    `ecart` : écartement à la MCP (abduction > 0, `sens_ecartement`), appliqué avant la flexion (axe fixe dans la
    paume, la flexion tourne autour de l'axe v emporté). Pouce : angles de CMC depuis la position NEUTRE ; la pose
    vide met le pouce au neutre (le repos), pas dans la pose de construction des pièces (§ 10).
    """
    pose = pose or {}
    if "opposition" in (pose.get("pouce") or {}):
        raise ValueError("B5 n'a plus d'axe d'opposition (FR3DV2-26 § 10) : cmc_flexion + cmc_abduction")
    if "pronation" in (pose.get("pouce") or {}):
        raise ValueError("la rotation axiale du pouce n'est pas un degré de liberté : elle suit les axes de la CMC "
                         "(FR3DV2-27 § 16.3)")
    r = repere()
    k = r["v"]
    out = {"main": Rigide()}
    c5 = {s: 0.0 for s in SENS_CMC5}
    c5.update(pose.get("cmc5") or {})
    if set(c5) != set(SENS_CMC5):
        raise ValueError(f"CMC 5 : {sorted(c5)} (attendu {SENS_CMC5})")
    for d in DOIGTS:
        x = (pose.get("doigts") or {}).get(d, 0.0)
        ang = x if isinstance(x, dict) else angles_doigt(x)
        c = centres_doigt(d, p)
        T = Rigide()
        if d in OS_MC_MOBILES:   # § 28.2 : le métacarpien, os de B5 ; la chaîne du doigt le suit
            T = rigide_cmc_rayon(d, c5["flexion"], c5["rotation"], c5["abduction"], p)
            out[f"{d}_mc"] = T
        T = T.apres(rot(c["mcp"], axe_ecartement(d), ang.get("ecart", 0.0)))
        for j, ph in zip(JOINTS, PHALANGES):
            T = T.apres(rot(c[j], k, ang.get(j, 0.0)))
            out[f"{d}_{ph}"] = T
    pp = {**ANGLES_REPOS_POUCE, **(pose.get("pouce") or {})}   # angle non donné : celui de la pose de repos
    rp, cp = repere_pouce(p), centres_pouce(p)
    ang = angles_pouce(pp["flexion"]) if "flexion" in pp else {j: pp[j] for j in ("pouce_mcp", "pouce_ip")}
    T = rigide_pouce(pp["cmc_flexion"], pp["cmc_abduction"], p)
    out["pouce_mc"] = T
    T = T.apres(rot(cp["pouce_mcp"], rp["k"], ang["pouce_mcp"]))
    out["pouce_p1"] = T
    out["pouce_p2"] = T.apres(rot(cp["pouce_ip"], rp["k"], ang["pouce_ip"]))
    if cote == "R":
        out = {n: T.miroir() for n, T in out.items()}
    return out


# FR3DV2-27 § 28.3 : la fonction d'ORIGINE, que les modules d'installation (arche, pivot, éventail) ne remplacent pas
# (ils remplacent l'attribut `transformations` du module) — pour une mesure de B5 seule.
transformations_b5 = transformations


def transformations_repos(p: Parametres = PARAMS, cote: str = "L") -> dict:
    """LA MAIN AU REPOS, source unique (FR3DV2-26) : la transformation de chaque os de B5 qui amène ses pièces de leur
    pose de construction à la pose de repos (`ANGLES_REPOS_POUCE` ; doigts longs : identité ; pouce : passage
    construction -> neutre mesuré). Toute scène qui monte B5 au repos l'appelle — le constructeur commun
    (`scene_colonne_cou.elements_b5`, donc colonne-cou, jambes, orteils, enveloppes, planches), la scène
    épaule-poignet, et la scène des mains pour sa pose vide. Ne pas la recopier."""
    return transformations(None, p, cote)


def os_de_piece(piece: Piece) -> str:
    """L'os de B5 d'une pièce (`main`, `index_p1`, `pouce_mc`…), sans le suffixe de côté."""
    return piece.os.split("_os_")[1][:-2]


def _angle_signe(R: tuple, axe: Vec) -> float:
    """Angle (degrés) d'une rotation R, signé autour de `axe` (unitaire) — exact si R tourne autour de `axe`."""
    s = dot(((R[2][1] - R[1][2]) / 2, (R[0][2] - R[2][0]) / 2, (R[1][0] - R[0][1]) / 2), axe)
    c = (R[0][0] + R[1][1] + R[2][2] - 1.0) / 2
    return math.degrees(math.atan2(s, c))


def angles_pouce_lus(T: dict, p: Parametres = PARAMS, cote: str = "L") -> dict:
    """POUR CONTRÔLE (FR3DV2-26) : les angles du pouce LUS sur les transformations montées `T` ({os: Rigide}, celles
    qu'une scène applique aux pièces de construction), à comparer à `ANGLES_REPOS_POUCE` :
    - `cmc_flexion`, `cmc_abduction` : les angles de CMC qui amènent t_neutre sur la direction montée du métacarpien
      (`cmc_lue`) ;
    - `cmc_rotation_axiale` : ce qui reste de la transformation du métacarpien une fois ces deux angles retirés
      (angle de rigide_pouce(φ, α)⁻¹ ∘ T_mc autour du métacarpien) — l'orientation axiale hors CMC ;
    - `pouce_mcp`, `pouce_ip` : la flexion de p1 sur le métacarpien et de p2 sur p1, autour de l'axe k du pouce.
    Côté droit : les transformations sont ramenées au côté gauche par le miroir (involution)."""
    if cote == "R":
        T = {o: X.miroir() for o, X in T.items()}
    rp = repere_pouce(p)
    mc, p1, p2 = T["pouce_mc"], T["pouce_p1"], T["pouce_p2"]
    phi, alpha = cmc_lue(unit(mc.vecteur(rp["t"])), p)
    reste = rigide_pouce(phi, alpha, p).inverse().apres(mc)
    return {"cmc_flexion": phi, "cmc_abduction": alpha,
            "cmc_rotation_axiale": _angle_signe(reste.R, rp["t"]),   # reste : construction -> construction, autour de t
            "pouce_mcp": _angle_signe(mc.inverse().apres(p1).R, rp["k"]),
            "pouce_ip": _angle_signe(p1.inverse().apres(p2).R, rp["k"])}


# ----------------------------------------------------------------------------------------------- géométrie
def _barre(a: Vec, b: Vec, r: float, seg: int) -> Maillage:
    v = sub(b, a)
    return oriente(cylindre(r, 0.0, norm(v), seg), v, a)


FACES_RETRAIT = ("laterale", "palmaire")


def portee_retrait(portee_piece_fixe: float, jeu_minimal: float) -> float:
    """§ 18 : jusqu'où (distance à J le long de la phalange) le méplat s'étend — la portée de la pièce fixe (le rayon
    des joues, le bord de la phalange proximale) plus le jeu minimal (`Parametres.jeu_minimal_cm`) ; au-delà, la
    phalange est à plus du jeu minimal de la pièce fixe quel que soit l'angle, et le chanfrein peut rendre la section
    ronde."""
    return portee_piece_fixe + jeu_minimal


def _barre_retraits(a: Vec, b: Vec, r: float, seg: int, k: Vec, retraits: list) -> Maillage:
    """FR3DV2-30 § 18 : barre de rayon r de a à b avec des MÉPLATS au départ. `k` : l'axe de flexion (unitaire,
    perpendiculaire à la barre) ; n = k × d (d la direction de la barre) est la face « palmaire ». `retraits` :
    [(face, profondeur, longueur)] — sur [0, longueur] depuis a la section est tronquée à r − profondeur (« laterale » :
    |coordonnée sur k| ; « palmaire » : coordonnée sur n), puis un chanfrein à 45° (sur une longueur = profondeur) rend
    la section ronde. Solide fermé, normales sortantes. Sans retrait : `_barre`."""
    if not retraits:
        return _barre(a, b, r, seg)
    v = sub(b, a)
    L = norm(v)
    d = scale(v, 1.0 / L)
    n = cross(k, d)
    for f, x, lg in retraits:
        if f not in FACES_RETRAIT:
            raise ValueError(f"face de retrait inconnue : {f}")
        if not 0.0 < x < r or lg + x >= L:
            raise ValueError(f"retrait {f} {x} cm sur {lg} cm hors de la barre (rayon {r}, longueur {L:.4f})")
    ts = sorted({0.0, L} | {lg for _, _, lg in retraits} | {lg + x for _, x, lg in retraits})

    def borne(t, x, lg):
        return r - x if t <= lg + 1e-12 else (r - x + (t - lg) if t < lg + x - 1e-12 else math.inf)

    sommets = []
    for t in ts:
        for j in range(seg):
            phi = 2.0 * math.pi * j / seg
            cn, ck = r * math.cos(phi), r * math.sin(phi)
            for f, x, lg in retraits:
                h = borne(t, x, lg)
                if f == "laterale":
                    ck = max(-h, min(h, ck))
                else:
                    cn = min(h, cn)
            sommets.append(add(a, add(scale(d, t), add(scale(n, cn), scale(k, ck)))))
    na = len(ts)
    c0, c1 = len(sommets), len(sommets) + 1
    sommets += [a, b]
    faces = []
    for i in range(na - 1):
        for j in range(seg):
            p, q = i * seg + j, i * seg + (j + 1) % seg
            faces += [(p, q, q + seg), (p, q + seg, p + seg)]
    der = (na - 1) * seg
    faces += [(c0, (j + 1) % seg, j) for j in range(seg)]
    faces += [(c1, der + j, der + (j + 1) % seg) for j in range(seg)]
    m = Maillage(tuple(sommets), tuple(faces))
    if m.volume() < 0:
        m = Maillage(m.sommets, tuple(tuple(reversed(f)) for f in m.faces))
    return m


def boite(centre: Vec, ex: Vec, ey: Vec, ez: Vec, dx: float, dy: float, dz: float) -> Maillage:
    """Pavé de demi-côtés (dx, dy, dz) dans le repère orthonormé direct (ex, ey, ez), normales sortantes."""
    s = tuple((x * dx, y * dy, z * dz) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1))
    # indices : (x, y, z) -> 4 x + 2 y + z avec -1 -> 0, 1 -> 1
    f = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
    return dans_repere(Maillage(s, f), ex, ey, ez, centre)


def _polaire(e1: Vec, e2: Vec, phi_deg: float) -> Vec:
    t = math.radians(phi_deg)
    return add(scale(e1, math.cos(t)), scale(e2, math.sin(t)))


PAS_CONGE = 8   # FR3DV2-30 § 8.1 : pas du quart de cercle du congé des joues


def joue(ch: Charniere, conge: float, cote: int, seg: int) -> Maillage:
    """Joue d'axe +Z entre |z| = j0 (face intérieure, contre le tenon) et j1 (face extérieure), côté cote = +1 / −1.
    FR3DV2-30 § 8.1 : congé de rayon `conge` sur l'arête extérieure (r = distance_pont, |z| = j1) — dans le demi-plan
    méridien, le coin est remplacé par le quart de cercle de centre (dp − conge, j1 − conge). conge = 0 : le cylindre
    d'avant, à l'identique. conge ≤ epaisseur_joue (§ 8.2, le congé maximal)."""
    dp, j0, j1 = ch.distance_pont, ch.j0, ch.j1
    if conge == 0.0:
        return cylindre(dp, j0, j1, seg) if cote > 0 else cylindre(dp, -j1, -j0, seg)
    if not 0.0 < conge <= ch.epaisseur_joue + 1e-12:
        raise ValueError(f"congé de joue {conge} hors de ]0 ; {ch.epaisseur_joue}] (FR3DV2-30 § 8.2)")
    profil = [(0.0, j0), (dp, j0)]
    if conge < ch.epaisseur_joue - 1e-12:
        profil.append((dp, j1 - conge))
    for i in range(1, PAS_CONGE + 1):
        phi = 0.5 * math.pi * i / PAS_CONGE
        profil.append((dp - conge + conge * math.cos(phi), j1 - conge + conge * math.sin(phi)))
    profil.append((0.0, j1))
    if cote < 0:
        profil = [(r, -z) for r, z in profil]
    return revolution(profil, seg)


def charniere(prefixe: str, J: Vec, a: Vec, n: Vec, k: Vec, ch: Charniere, butee_flexion: float,
              butee_extension: float, os_a: str, os_b: str, seg: int,
              conge: float = 0.0, echelle: float = 1.0,
              compacte: CharniereCompacte | None = None, *, jeu_minimal: float) -> list[tuple[str, str, Maillage]]:
    """Charnière d'axe k en J ; a = direction du segment distal au repos, n = où la flexion l'amène (rotation autour
    de k : a -> n). Pièces femelles sur os_a, mâles sur os_b. conge : rayon du congé des joues (FR3DV2-30 § 8).
    echelle : FR3DV2-30 § 15 — homothétie de rapport s CENTRÉE SUR J appliquée à toutes les pièces (cotes de `ch`,
    congé, retrait des becs) ; J, k, a, n (l'axe de flexion et le plan de flexion) et les angles des becs (butée +
    angle_bec, angle_bec invariant) ne bougent pas. s = 1 : à l'identique.
    compacte : FR3DV2-30 § 16 — si donnée, la charnière est dessinée par `charniere_compacte` (ses cotes remplacent
    `ch` ; `conge` n'y a pas de sens et n'est pas lu).
    jeu_minimal : § 18, `Parametres.jeu_minimal_cm` — le jeu radial de l'alésage n'y descend pas (`rayon_alesage`) ;
    obligatoire, nommé : aucune valeur par défaut cachée dans le code."""
    if compacte is not None:
        return charniere_compacte(prefixe, J, a, n, k, compacte.a_l_echelle(echelle), butee_flexion, butee_extension,
                                  os_a, os_b, seg, RETRAIT_BEC_CM * echelle, jeu_minimal=jeu_minimal)
    retrait = RETRAIT_BEC_CM
    if echelle != 1.0:
        ch, conge, retrait = ch.a_l_echelle(echelle), conge * echelle, RETRAIT_BEC_CM * echelle
    e1, e2 = scale(a, -1.0), scale(n, -1.0)   # la flexion tourne e1 vers e2 ; le pont est en e1
    dp = ch.distance_pont
    xa = ch.j1 + ch.depassement_axe
    pont = add(J, scale(e1, dp))
    out = [
        (f"{prefixe}_axe", os_a, oriente(cylindre(ch.rayon_axe, -xa, xa, seg), k, J)),
        (f"{prefixe}_joue_c", os_a, oriente(joue(ch, conge, +1, seg * 2), k, J)),
        (f"{prefixe}_joue_r", os_a, oriente(joue(ch, conge, -1, seg * 2), k, J)),
        (f"{prefixe}_pont", os_a, oriente(cylindre(ch.rayon_pont, -ch.j1, ch.j1, seg), k, pont)),
        (f"{prefixe}_tenon", os_b, oriente(tube(rayon_alesage(ch, jeu_minimal), ch.rayon_tenon, -ch.largeur_tenon / 2,
                                                 ch.largeur_tenon / 2, seg * 2), k, J)),
    ]
    debut = ch.rayon_tenon - retrait
    for sens, phi in (("flexion", -(butee_flexion + ch.angle_bec)), ("extension", butee_extension + ch.angle_bec)):
        d = _polaire(e1, e2, phi)
        out.append((f"{prefixe}_bec_{sens}", os_b, oriente(cylindre(ch.rayon_bec, debut, dp, seg), d, J)))
    return out


def _cercle(c: tuple, r: float, n: int) -> list[tuple[float, float]]:
    return [(c[0] + r * math.cos(2.0 * math.pi * i / n), c[1] + r * math.sin(2.0 * math.pi * i / n)) for i in range(n)]


def charniere_compacte(prefixe: str, J: Vec, a: Vec, n: Vec, k: Vec, cc: CharniereCompacte, butee_flexion: float,
                       butee_extension: float, os_a: str, os_b: str, seg: int,
                       retrait: float = RETRAIT_BEC_CM, *, jeu_minimal: float) -> list[tuple[str, str, Maillage]]:
    """FR3DV2-30 § 16 : la charnière compacte (chape à axe traversant), cotes `cc` (déjà à l'échelle s'il y en a une).
    Repère du plan de flexion : e1 = −a (le pont est de ce côté quand angle_pont = 0), e2 = −n ; (e1, e2, k) est
    direct (a × n = k). Pièces femelles (os_a) : axe traversant, deux joues (prismes sur l'enveloppe convexe du cercle
    de la joue autour de l'axe, du cercle du pont et de celui où s'arrête la phalange proximale), pont ; mâles (os_b) : la lame (« tenon », disque percé de
    largeur `largeur_lame`) et les deux becs, radiaux, dans la lame, de rayon_tenon − retrait à distance_pont, posés à
    angle_pont ∓ (butée + angle_bec) : le bec touche le pont exactement à la butée, comme dans `charniere`."""
    e1, e2 = scale(a, -1.0), scale(n, -1.0)
    beta = cc.angle_pont_deg
    dp = cc.distance_pont
    P2d = (dp * math.cos(math.radians(beta)), dp * math.sin(math.radians(beta)))
    pont = add(J, add(scale(e1, P2d[0]), scale(e2, P2d[1])))
    xa = cc.j1 + cc.depassement_axe
    nj = seg * 2
    # la joue : enveloppe du cercle autour de l'axe, du cercle du pont et d'un cercle de même rayon centré là où
    # s'arrête la phalange proximale (elle s'y rattache, la phalange la recouvre d'un rayon de pont)
    contour = enveloppe_convexe(_cercle((0.0, 0.0), cc.rayon_joue, nj) + _cercle(P2d, cc.rayon_pont, seg)
                                + _cercle((cc.fin_proximale, 0.0), cc.rayon_pont, seg))
    out = [
        (f"{prefixe}_axe", os_a, oriente(cylindre(cc.rayon_axe, -xa, xa, seg), k, J)),
        (f"{prefixe}_joue_c", os_a, dans_repere(prisme(contour, cc.j0, cc.j1), e1, e2, k, J)),
        (f"{prefixe}_joue_r", os_a, dans_repere(prisme(contour, -cc.j1, -cc.j0), e1, e2, k, J)),
        (f"{prefixe}_pont", os_a, oriente(cylindre(cc.rayon_pont, -cc.j1, cc.j1, seg), k, pont)),
        (f"{prefixe}_tenon", os_b, oriente(tube(rayon_alesage(cc, jeu_minimal), cc.rayon_tenon, -cc.largeur_lame / 2,
                                                 cc.largeur_lame / 2, nj), k, J)),
    ]
    debut = cc.rayon_tenon - retrait
    for sens, phi in (("flexion", beta - (butee_flexion + cc.angle_bec)),
                      ("extension", beta + butee_extension + cc.angle_bec)):
        d = _polaire(e1, e2, phi)
        out.append((f"{prefixe}_bec_{sens}", os_b, oriente(cylindre(cc.rayon_bec, debut, dp, seg), d, J)))
    return out


def _pieces_gauche(p: Parametres) -> list[tuple[str, str, Maillage]]:
    r = repere()
    u, v, w = r["u"], r["v"], r["w"]
    ch, seg = p.charniere, p.segments
    dp = ch.distance_pont      # la paume (plaque, largeur des chapes) suit la charnière DESSINÉE, pas son échelle

    # FR3DV2-30 § 15 : ce qui rattache les phalanges à une charnière mise à l'échelle suit la charnière (homothétie
    # centrée sur J) : la phalange proximale s'arrête au centre du pont (J − dp·s), la distale entre dans le tenon
    # (J + (rayon_tenon − 0,02)·s). Les centres J (donc les longueurs des phalanges) ne bougent pas.
    # FR3DV2-30 § 16 : charnière compacte — la proximale s'arrête derrière le pont (`fin_proximale`), la distale entre
    # dans la lame de `entree_phalange` (au-delà du disque des joues)
    def dp_de(nom):
        cc = p.compacte(nom)
        if cc is not None:
            return cc.a_l_echelle(p.echelle_charniere(nom)).fin_proximale
        return ch.a_l_echelle(p.echelle_charniere(nom)).distance_pont

    def entree_de(nom):
        s = p.echelle_charniere(nom)
        cc = p.compacte(nom)
        if cc is not None:
            c = cc.a_l_echelle(s)
            return c.rayon_tenon - c.entree_phalange
        return ch.a_l_echelle(s).rayon_tenon - ENTREE_PHALANGE_TENON_CM * s

    # FR3DV2-30 § 18 : les retraits de la phalange distale de la charnière `nom` — [(face, profondeur, longueur
    # depuis le début de la phalange)] ; r_prox : le rayon de la pièce qui précède (phalange proximale, métacarpien)
    def retraits_de(nom, r_prox):
        out_ = []
        for face, x in p.retraits(nom):
            if face == "laterale":
                if p.compacte(nom) is not None:
                    raise ValueError(f"retrait latéral sur {nom} : la phalange ne passe pas entre les joues (compacte)")
                portee = ch.a_l_echelle(p.echelle_charniere(nom)).distance_pont      # le rayon des joues
            elif face == "palmaire":
                portee = math.hypot(dp_de(nom), r_prox)                              # le bord de la proximale
            else:
                raise ValueError(f"face de retrait inconnue : {face}")
            out_.append((face, x, portee_retrait(portee, p.jeu_minimal_cm) - entree_de(nom)))
        return out_

    out = []
    # --- paume : plaque de debut_paume au pont MCP le plus proche (auriculaire), largeur des quatre chapes.
    # FR3DV2-27 § 18.3 / § 27.2 : TROIS zones (plus de bloc rigide unique), séparées par un pli de `pli_paume_cm` le
    # long de u : `paume` (zone centrale, rayons 2 et 3, fixe ; coin radial-proximal chanfreiné pour le manchon de la
    # CMC du pouce, `chanfrein_paume_*`), `paume_annulaire` et `paume_auriculaire` (une bande par rayon : chacune suit
    # son métacarpien quand l'arche le déplace, `fr3d.checks.arche_flexion`), et l'éminence thénar (`paume_thenar`,
    # ci-dessous, portée par le 1ᵉʳ métacarpien). Les plis sont au milieu des entraxes 3 | 4 et 4 | 5.
    fin = min(u_mcp(d, p) for d in DOIGTS) - dp
    demi_v = 1.5 * p.entraxe_doigts + ch.j1
    g = p.pli_paume_cm / 2
    v34 = (v_doigt("majeur", p) + v_doigt("annulaire", p)) / 2
    v45 = (v_doigt("annulaire", p) + v_doigt("auriculaire", p)) / 2
    h = p.epaisseur_paume / 2
    ca, cb = p.chanfrein_paume_u_cm, p.chanfrein_paume_v_cm
    u0, v0, v1 = p.debut_paume, -demi_v, v34 - g
    # (u, v, w) est indirect (u x v = -w) : le repère direct est (u, v, -w) ; prisme en (u, v), épaisseur le long de w
    contour = [(u0 + ca, v0), (fin, v0), (fin, v1), (u0, v1), (u0, v0 + cb)]
    out.append(("paume", "main", dans_repere(prisme(contour, -h, h), u, v, scale(w, -1.0), r["W"])))
    for nom, a0, a1 in (("paume_annulaire", v34 + g, v45 - g), ("paume_auriculaire", v45 + g, demi_v)):
        centre = local(((p.debut_paume + fin) / 2, (a0 + a1) / 2, 0.0))
        # § 28.2 : la bande de l'auriculaire est portée par l'os de MC5 (elle suit son métacarpien)
        out.append((nom, os_porteur_mcp(nom.split("_", 1)[1]),
                    boite(centre, u, v, scale(w, -1.0), (fin - p.debut_paume) / 2, (a1 - a0) / 2, h)))
    for d in DOIGTS:
        c = centres_doigt(d, p)
        mc_debut = local((fin - 0.3, v_doigt(d, p), 0.0))
        # § 28.2 : barre du métacarpien et femelles de la MCP sur l'os du métacarpien s'il est mobile (MC5), sinon main
        os_prec = os_porteur_mcp(d)
        out.append((f"{d}_mc", os_prec, _barre(mc_debut, add(c["mcp"], scale(u, -dp_de(f"{d}_mcp"))), p.rayon_mc,
                                               seg)))
        noms = ("mcp", "ipp", "ipd")
        for i, (j, ph) in enumerate(zip(noms, PHALANGES)):
            os_ph = f"{d}_{ph}"
            out += charniere(f"{d}_{j}", c[j], u, w, v, ch, p.butee(j), p.butee_extension_deg, os_prec, os_ph, seg,
                             conge=p.conge_joue(f"{d}_{j}"), echelle=p.echelle_charniere(f"{d}_{j}"),
                             compacte=p.compacte(f"{d}_{j}"), jeu_minimal=p.jeu_minimal_cm)
            debut = add(c[j], scale(u, entree_de(f"{d}_{j}")))
            rr = p.rayons[i]
            ret = retraits_de(f"{d}_{j}", p.rayon_mc if i == 0 else p.rayons[i - 1])
            if ph == "p3":
                bout = add(c["bout"], scale(u, -rr))
                out.append((f"{d}_{ph}", os_ph, _barre_retraits(debut, bout, rr, seg, v, ret)))
                out.append((f"{d}_bout", os_ph, sphere(rr, seg, seg // 2).translate(bout)))
            else:
                suivant = c[noms[i + 1]]
                out.append((f"{d}_{ph}", os_ph, _barre_retraits(
                    debut, add(suivant, scale(u, -dp_de(f"{d}_{noms[i + 1]}"))), rr, seg, v, ret)))
            os_prec = os_ph
    # --- pouce : CMC (os pouce_mc ; pièces dans leur axe de construction, cardan = dette § 10.6), puis MCP et IP
    rp, cp = repere_pouce(p), centres_pouce(p)
    C, a, t, n, k = rp["C"], rp["a"], rp["t"], rp["n"], rp["k"]
    lm = p.longueur_manchon_cmc
    # le bras relie le bout de l'axe à la paume (il entre dans la plaque). FR3DV2-27 § 27.2 : la plaque est chanfreinée
    # au coin radial-proximal — le bras va jusqu'au chanfrein et y entre de 0,3 cm (avant : v = −3,0, dans le coin ôté)
    ub = dot(sub(add(C, scale(a, lm / 2 + 0.65)), r["W"]), u)
    vb = max(-3.0, -demi_v + p.chanfrein_paume_v_cm * max(0.0, 1.0 - (ub - p.debut_paume) / p.chanfrein_paume_u_cm)
             + 0.3)
    out += [
        ("pouce_cmc_axe", "main", oriente(cylindre(p.rayon_axe_cmc, -lm / 2 - 0.15, lm / 2 + 0.85, seg), a, C)),
        ("pouce_cmc_bras", "main", _barre(add(C, scale(a, lm / 2 + 0.65)), local((ub, vb, 0.0)), 0.2, seg)),
        ("pouce_cmc_manchon", "pouce_mc", oriente(tube(p.rayon_axe_cmc + ch.jeu_radial, p.rayon_manchon_cmc,
                                                       -lm / 2, lm / 2, seg * 2), a, C)),
    ]
    # le métacarpien part du manchon sans approcher l'axe (distance à l'axe >= rayon de l'axe + jeu + son rayon)
    s_mc = (p.rayon_axe_cmc + ch.jeu_radial + p.rayon_mc + 0.05) / math.sin(math.radians(p.angle_pouce_repos_deg))
    out.append(("pouce_mc", "pouce_mc", _barre(add(C, scale(t, s_mc)),
                                               add(cp["pouce_mcp"], scale(t, -dp_de("pouce_mcp"))), p.rayon_mc, seg)))
    # FR3DV2-27 § 18.3 (repris au § 27.2) : éminence thénar, portée par le 1ᵉʳ métacarpien (os pouce_mc, le suit dans
    # toute la CMC) — une barre parallèle au métacarpien, du côté palmaire (+w ramené perpendiculaire à t), séparée de
    # lui par le jeu minimal : ossature seulement. De `thenar_debut_mc` à `thenar_debut_mc` + `thenar_fraction_mc` du
    # métacarpien ; rayon `rayon_thenar_cm`.
    lmc = norm(sub(add(cp["pouce_mcp"], scale(t, -dp_de("pouce_mcp"))), add(C, scale(t, s_mc))))
    o = unit(sub(w, scale(t, dot(w, t))))
    off = scale(o, p.rayon_mc + p.jeu_minimal_cm + p.rayon_thenar_cm)
    a0 = add(add(C, scale(t, s_mc + p.thenar_debut_mc * lmc)), off)
    out.append(("paume_thenar", "pouce_mc", _barre(a0, add(a0, scale(t, p.thenar_fraction_mc * lmc)),
                                                   p.rayon_thenar_cm, seg)))
    out += charniere("pouce_mcp", cp["pouce_mcp"], t, n, k, ch, p.butee("pouce_mcp"), p.butee_extension_deg,
                     "pouce_mc", "pouce_p1", seg, conge=p.conge_joue("pouce_mcp"),
                     echelle=p.echelle_charniere("pouce_mcp"), compacte=p.compacte("pouce_mcp"),
                     jeu_minimal=p.jeu_minimal_cm)
    out.append(("pouce_p1", "pouce_p1", _barre_retraits(add(cp["pouce_mcp"], scale(t, entree_de("pouce_mcp"))),
                                                        add(cp["pouce_ip"], scale(t, -dp_de("pouce_ip"))), p.rayons[0],
                                                        seg, k, retraits_de("pouce_mcp", p.rayon_mc))))
    out += charniere("pouce_ip", cp["pouce_ip"], t, n, k, ch, p.butee("pouce_ip"), p.butee_extension_deg,
                     "pouce_p1", "pouce_p2", seg, conge=p.conge_joue("pouce_ip"), echelle=p.echelle_charniere("pouce_ip"),
                     compacte=p.compacte("pouce_ip"), jeu_minimal=p.jeu_minimal_cm)
    rr = p.rayons[1]
    bout = add(cp["bout"], scale(t, -rr))
    out.append(("pouce_p2", "pouce_p2", _barre_retraits(add(cp["pouce_ip"], scale(t, entree_de("pouce_ip"))), bout,
                                                        rr, seg, k, retraits_de("pouce_ip", p.rayons[0]))))
    out.append(("pouce_bout", "pouce_p2", sphere(rr, seg, seg // 2).translate(bout)))
    return out


def pieces(cote: str, p: Parametres = PARAMS) -> list[Piece]:
    out = []
    for nom, os_, m in _pieces_gauche(p):
        if cote == "R":
            m = m.miroir_x()
        out.append(Piece(nom_piece("sq", "main", nom, cote), nom_os(os_, cote), m))
    return sorted(out, key=lambda q: q.nom)


def centre(cote: str) -> Vec:
    """Le centre du module : la MCP du majeur (le degré de liberté de référence)."""
    c = centres_doigt("majeur")["mcp"]
    return c if cote == "L" else (-c[0], c[1], c[2])


def os_du_module(cote: str, p: Parametres = PARAMS) -> dict[str, tuple[Vec, Vec, str]]:
    """os -> (tête, queue, parent) ; l'os `main` est celui de B4."""
    out = {}
    for d in DOIGTS:
        c = centres_doigt(d, p)
        if d in OS_MC_MOBILES:   # § 28.2 : l'os du métacarpien, de son centre de CMC à la MCP
            out[f"{d}_mc"] = (centre_cmc_rayon(d, p), c["mcp"], "main")
        out[f"{d}_p1"] = (c["mcp"], c["ipp"], os_porteur_mcp(d))
        out[f"{d}_p2"] = (c["ipp"], c["ipd"], f"{d}_p1")
        out[f"{d}_p3"] = (c["ipd"], c["bout"], f"{d}_p2")
    cp = centres_pouce(p)
    out["pouce_mc"] = (cp["cmc"], cp["pouce_mcp"], "main")
    out["pouce_p1"] = (cp["pouce_mcp"], cp["pouce_ip"], "pouce_mc")
    out["pouce_p2"] = (cp["pouce_ip"], cp["bout"], "pouce_p1")
    if cote == "R":
        m = lambda q: (-q[0], q[1], q[2])  # noqa: E731
        out = {k: (m(a), m(b), par) for k, (a, b, par) in out.items()}
    return out


def os_aval(os_: str) -> tuple[str, ...]:
    """L'os et ceux qu'il porte (la chaîne distale)."""
    if os_.startswith("pouce"):
        return POUCE_OS[POUCE_OS.index(os_):]
    d, ph = os_.rsplit("_", 1)
    if ph == "mc":
        return os_du_rayon(d)
    return tuple(f"{d}_{x}" for x in PHALANGES[PHALANGES.index(ph):])


def os_du_joint(joint: str) -> str:
    """'index_ipp' -> 'index_p2' (l'os distal de la charnière) ; 'pouce_mcp' -> 'pouce_p1' ; 'pouce_cmc' -> 'pouce_mc'."""
    if joint == "pouce_cmc":
        return "pouce_mc"
    if joint == "pouce_mcp":
        return "pouce_p1"
    if joint == "pouce_ip":
        return "pouce_p2"
    d, j = joint.rsplit("_", 1)
    return f"{d}_{PHALANGES[JOINTS.index(j)]}"


def mouvements() -> list[Mouvement]:
    """Les degrés de liberté (documentation ; la mesure est par charnière, `mesurer_amplitudes`) : un par doigt (flexion
    couplée, cible = celle de l'IPP), deux pour le pouce."""
    v = repere()["v"]
    out = [Mouvement(f"{d}_flexion", v, CIBLES_FLEXION["ipp"], tuple(f"{d}_{ph}" for ph in PHALANGES)) for d in DOIGTS]
    out += [Mouvement(f"{d}_ecartement", axe_ecartement(d), PARAMS.butee_ecartement(d),
                      tuple(f"{d}_{ph}" for ph in PHALANGES)) for d in DOIGTS]
    a = axes_cmc()
    out += [Mouvement("pouce_cmc_flexion", a["fe"], PARAMS.butee_cmc("flexion"), POUCE_OS),
            Mouvement("pouce_cmc_abduction", a["aa"], PARAMS.butee_cmc("abduction"), POUCE_OS),
            Mouvement("pouce_flexion", repere_pouce()["k"], CIBLES_POUCE["pouce_mcp"], POUCE_OS[1:])]
    return out


def bornes_pouce(p: Parametres = PARAMS) -> dict:
    """Domaines admissibles des deux angles de CMC (depuis le neutre)."""
    return {"cmc_flexion": (-p.butee_cmc("extension"), p.butee_cmc("flexion")),
            "cmc_abduction": (-p.butee_cmc("adduction"), p.butee_cmc("abduction"))}


MOUVEMENTS = mouvements()
PRECISION_AMPLITUDE_DEG = 0.1


def mesurer_amplitudes(cote: str, precision_deg: float = PRECISION_AMPLITUDE_DEG) -> list:
    """Pour build.py : chaque charnière mesurée seule, en flexion et en extension (fr3d.checks.main)."""
    from fr3d.checks import main as cm
    return cm.mesurer_amplitudes(cote, precision_deg)


def controles_propres(cote: str, p: Parametres = PARAMS) -> list[str]:
    ch = p.charniere
    e = []
    fl = fleche_corde(ch.rayon_axe + ch.jeu_radial, p.segments * 2) + fleche_corde(ch.rayon_axe, p.segments)
    if ch.jeu_radial <= 2.0 * fl:
        e.append(f"jeu radial {ch.jeu_radial} cm <= 2 x flèche de corde ({2 * fl:.5f} cm)")
    if ch.jeu_axial <= 0.0 or ch.jeu_radial <= 0.0:
        e.append("jeu nul : contact dur")
    if max(p.rayons) > ch.largeur_tenon / 2:
        e.append("phalange plus large que le tenon : elle toucherait les joues")
    if ch.rayon_bec > ch.largeur_tenon / 2:
        e.append("bec plus large que le tenon")
    if max(p.rayons) > ch.rayon_pont:
        e.append("phalange plus large que le pont : le bec d'extension la toucherait avant le pont")
    if 2 * ch.j1 >= p.entraxe_doigts:
        e.append(f"chape ({2 * ch.j1:.2f} cm) plus large que l'entraxe des doigts ({p.entraxe_doigts} cm)")
    # FR3DV2-30 § 15 : chaque charnière mise à l'échelle — nom connu, 0 < s ≤ 1, aucune pièce sous le plancher, et la
    # phalange distale (qui passe entre les joues, depuis le tenon) plus étroite que l'écart des joues mis à l'échelle
    connues = {f"{d}_{j}" for d in DOIGTS for j in JOINTS} | {"pouce_mcp", "pouce_ip"}
    for nom, s in p.echelles_charnieres:
        if nom not in connues:
            e.append(f"échelle de {nom} : charnière inconnue")
            continue
        if not 0.0 < s <= 1.0:
            e.append(f"échelle de {nom} {s} hors de ]0 ; 1]")
            continue
        ep = epaisseurs_pieces(p.dessin(nom), s, p.jeu_minimal_cm)
        pire = min(ep, key=ep.get)
        if ep[pire] < PLANCHER_EPAISSEUR_CM - 1e-12:
            e.append(f"échelle de {nom} {s} : {pire} {ep[pire]:.4f} cm sous le plancher {PLANCHER_EPAISSEUR_CM} cm")
        rr = p.rayons[{"mcp": 0, "ipp": 1, "ipd": 2, "ip": 1}[nom.rsplit("_", 1)[1]]]
        if p.compacte(nom) is None and rr >= ch.a_l_echelle(s).j0:
            e.append(f"échelle de {nom} {s} : la phalange distale (rayon {rr}) touche les joues (écart "
                     f"{ch.a_l_echelle(s).j0:.4f} cm)")
    # FR3DV2-30 § 16 : la charnière compacte — table (noms connus, valeurs booléennes), pas de congé, plancher, et
    # l'agencement que son dessin suppose (bec dans la lame, jeux non nuls, phalange proximale hors de portée des becs)
    cc = p.charniere_compacte
    for nom, v in p.charnieres_compactes:
        if nom not in connues:
            e.append(f"charnière compacte {nom} : charnière inconnue")
        if not isinstance(v, bool):
            e.append(f"charnière compacte {nom} : {v!r} n'est pas un booléen")
        if v and p.conge_joue(nom) != 0.0:
            e.append(f"charnière compacte {nom} : congé de joue {p.conge_joue(nom)} (la compacte n'en a pas)")
    if any(v for _, v in p.charnieres_compactes):
        ep = epaisseurs_pieces(cc, 1.0, p.jeu_minimal_cm)
        pire = min(ep, key=ep.get)
        if ep[pire] < PLANCHER_EPAISSEUR_CM - 1e-12:
            e.append(f"charnière compacte : {pire} {ep[pire]:.4f} cm sous le plancher {PLANCHER_EPAISSEUR_CM} cm")
        if min(cc.jeu_radial, cc.jeu_axial, cc.jeu_phalange) <= 0.0:
            e.append("charnière compacte : jeu nul (contact dur)")
        flc = fleche_corde(cc.rayon_axe + cc.jeu_radial, p.segments * 2) + fleche_corde(cc.rayon_axe, p.segments)
        if cc.jeu_radial <= 2.0 * flc:
            e.append(f"charnière compacte : jeu radial {cc.jeu_radial} cm <= 2 x flèche de corde ({2 * flc:.5f} cm)")
        if cc.rayon_bec > cc.largeur_lame / 2 + 1e-12:
            e.append("charnière compacte : bec plus large que la lame (il toucherait les joues)")
        if cc.fin_proximale <= cc.portee_becs:
            e.append("charnière compacte : la phalange proximale est à portée des becs")
        if 2 * cc.j1 >= p.entraxe_doigts:
            e.append(f"charnière compacte ({2 * cc.j1:.2f} cm) plus large que l'entraxe des doigts")
    # FR3DV2-30 § 18 : retraits sur les phalanges — charnière connue, face connue, profondeur > 0, et l'épaisseur
    # restante de la phalange au méplat (latéral : 2·(r − x) ; palmaire : 2·r − x) au-dessus du plancher
    for k_, _ in p.retraits_phalanges:
        if "/" not in k_:
            e.append(f"retrait {k_!r} : clé attendue « <charnière>/<face> »")
    for nom, face, x in (r_ for r_ in p.retraits_lus() if len(r_) == 3):
        if nom not in connues:
            e.append(f"retrait sur {nom} : charnière inconnue")
            continue
        if face not in FACES_RETRAIT:
            e.append(f"retrait sur {nom} : face {face!r} inconnue")
            continue
        rr = p.rayons[{"mcp": 0, "ipp": 1, "ipd": 2, "ip": 1}[nom.rsplit("_", 1)[1]]]
        reste = 2.0 * (rr - x) if face == "laterale" else 2.0 * rr - x
        if not 0.0 < x < rr:
            e.append(f"retrait {face} sur {nom} : profondeur {x} hors de ]0 ; {rr}[")
        elif reste < PLANCHER_EPAISSEUR_CM - 1e-12:
            e.append(f"retrait {face} sur {nom} : {reste:.4f} cm restants, sous le plancher {PLANCHER_EPAISSEUR_CM} cm")
    for j, cible in CIBLES_FLEXION.items():
        if not cible < p.butee(j) <= cible + TOLERANCE_DEPASSEMENT_DEG:
            e.append(f"butée {j} {p.butee(j)}° hors de ]{cible} ; {cible + TOLERANCE_DEPASSEMENT_DEG}]")
    if not 0.0 < p.butee_extension_deg <= TOLERANCE_DEPASSEMENT_DEG:
        e.append("butée d'extension hors de ]0 ; 1°] : pas d'hyperextension (décision)")
    if abs(RAPPORT_IPD_IPP - 0.70) > 1e-12:
        e.append("IPD / IPP différent de 0,70 (Rijpkema & Girard 1991)")
    return e


def avec_longueur(longueur_main: float, p: Parametres = PARAMS) -> Parametres:
    """La même main à une autre longueur (FR3DV2-16 change les longueurs : la pince doit survivre)."""
    return replace(p, longueur_main=longueur_main)
