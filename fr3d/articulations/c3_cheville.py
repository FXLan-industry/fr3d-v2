"""C3 — Cheville : deux charnières EN SÉRIE, talo-crurale puis sous-talienne (FR3DV2-4, étape 5, PR B).

STATUT LIVRÉ (`livre`) : jugé par **Pepper** le 2026-12-08 (« tant qu'on est sur l'ossature, il n'y a pas
d'esthétique à juger, seulement la cohérence et la capacité de mouvement » ; Pepper valide l'ossature, Tony sera
sollicité au moment des coques). La décision repose sur la course mesurée (docs/FR3DV2-4-passe-pied.md § 3.1) : la
cheville tient le talon de référence de 4 cm, et 5 cm, avec de la réserve (37,2° / 33,6° restants avant la butée de
flexion plantaire à 51°). Aucune amplitude sous sa cible : aucun écart déclaré. Reste OUVERT (un statut `livre` ne le
referme pas) : le besoin de flexion plantaire du pré-envol, « à mesurer » (aucune source lue dans le dépôt).

Choix (tranché) : deux axes en série, PAS un cardan. Un cardan (croisillon, deux axes concourants comme le poignet B4)
ferait tourner le pied en inversion autour du centre de la cheville, sous les malléoles : le pied pivoterait autour
d'un point trop haut et trop en avant. La cheville humaine a deux axes distincts, l'un sous l'autre : la talo-crurale
(flexion dorsale / plantaire, axe transversal entre les malléoles) puis la sous-talienne (inversion / éversion), plus
bas et OBLIQUE. On les construit tels quels, dans cet ordre :

1. tibia -> talus : charnière talo-crurale, axe X (horizontal, transversal) au centre de cheville ; mouvements
   `flexion_dorsale` (20°) et `flexion_plantaire` (50°) ;
2. talus -> pied : charnière sous-talienne, sous la première (`DESCENTE_SOUS_TALIENNE`), d'axe OBLIQUE : 42° au-dessus
   de l'horizontale (vers l'avant) et 23° en dedans de l'axe du pied (Inman 1976, *The Joints of the Ankle* : 41 ± 9°
   et 23 ± 11°) ; mouvements `inversion` et `eversion` (20° chacun) autour de cet axe.
L'obliquité est contrôlée (angles relus sur l'axe construit). Inverser l'ordre (sous-talienne au-dessus) ferait
basculer l'axe d'inversion avec la flexion plantaire autrement que chez l'humain : il n'est pas retenu.

Pièces :
- tibia (fixe) : chape talo-crurale (`joue_laterale`, `joue_mediale`, `bras_chape_*`, `pont_butee`), son axe
  (`axe_tc`) et le fût du tibia (`fut_tibia`) qui entre dans le tibia de Dummy 13 ;
- talus : tenon talo-crural (`tenon_tc`), deux becs de butée (`bec_dorsal`, `bec_plantaire`), le col (`col_talus`)
  qui descend à la chape sous-talienne : pont (`pont_st`), deux joues (`joue_st_avant`, `joue_st_arriere`) et leurs
  bras (`bras_joue_st_*`), et l'axe sous-talien (`axe_st`) ;
- pied : bague sous-talienne (`bague_st`) sur l'axe, entre les joues, deux becs (`bec_inversion`, `bec_eversion`)
  vers le pont sous-talien, une patte (`patte`) et deux barres jusqu'au talon (`talon`) et à la tête des métatarsiens
  (`avant_pied`), où C4 (orteils, étape 6) pose son axe.
Chaque butée porte sur une surface dédiée : becs contre ponts, jamais l'axe.

Sections : la chape fait Ø 3,2 cm pour une cheville de 7,19 cm de profondeur (mesures_silhouette.json,
`section_cheville_profondeur`).

Asymétrie mesurée (écrite, pas lissée) : la cheville de la silhouette est à 8,25 cm à gauche et 8,50 cm à droite, sur
un repère en plateau de 0,7 cm ; l'ossature est à 8,27 cm des deux côtés (pièce commune, miroir). Écart −0,02 / +0,23
cm, dans le plateau : la pièce commune tient. Voir docs/modules/C3-cheville.md.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from fr3d.articulations import jambe as J
from fr3d.articulations.base import Fiche, Mouvement, Piece
from fr3d.conventions import nom_os, nom_piece
from fr3d.mesh.maillage import Vec, add, cross, dot, norm, scale, sub, unit
from fr3d.mesh.primitives import cylindre, fleche_corde, oriente, sphere, tube

FICHE = Fiche(
    code="C3",
    slug="cheville",
    titre="Cheville",
    statut="livre",  # jugé par Pepper le 2026-12-08 (ossature : cohérence et mouvement) ; pré-envol encore à mesurer
    os_fixe="tibia",
    os_mobile="talus",
)

SECTION_CHEVILLE_CM = 7.193         # mesures_silhouette.json, section_cheville_profondeur (côté gauche)
AXE_TC = (1.0, 0.0, 0.0)            # talo-crurale, côté gauche
ELEVATION_ST_DEG = 42.0             # sous-talienne : au-dessus de l'horizontale, vers l'avant (Inman 1976)
DEVIATION_ST_DEG = 23.0             # sous-talienne : en dedans de l'axe du pied (Inman 1976)
DESCENTE_SOUS_TALIENNE = (0.0, 0.3, -3.5)   # centre sous-talien depuis le centre talo-crural (cm) : dessous, un peu derrière


@dataclass(frozen=True)
class Parametres:
    # --- talo-crurale
    rayon_axe_tc: float = 0.45
    jeu_radial: float = 0.03
    jeu_axial: float = 0.05
    largeur_tenon_tc: float = 2.2
    rayon_tenon_tc: float = 1.6       # Ø 3,2 cm < profondeur de cheville 7,19 cm
    epaisseur_joue: float = 0.6
    depassement_axe: float = 0.15
    distance_pont_tc: float = 2.6
    rayon_pont_tc: float = 0.6
    rayon_bec_tc: float = 0.4
    rayon_fut_tibia: float = 1.0
    butee_dorsale_deg: float = 21.0
    butee_plantaire_deg: float = 51.0
    # --- sous-talienne
    rayon_axe_st: float = 0.4
    longueur_bague: float = 2.0
    rayon_bague: float = 1.0
    epaisseur_joue_st: float = 0.5
    rayon_joue_st: float = 0.8
    distance_pont_st: float = 2.2
    rayon_pont_st: float = 0.45
    rayon_bec_st: float = 0.35
    rayon_col: float = 0.5
    distance_col: float = 2.2          # coude du col, au-dessus de l'axe sous-talien
    butee_inversion_deg: float = 21.0
    butee_eversion_deg: float = 21.0
    # --- pied (barres jusqu'aux repères ; C4 orteils non construit)
    rayon_patte: float = 0.6
    longueur_patte: float = 0.8
    rayon_barre: float = 0.6
    # repères du pied (cm, repère squelette), sur le pied de la silhouette mesuré dans la scène (scene_jambes.py,
    # `pied_silhouette` : talon y +0,04, bout des orteils y −22,91, longueur 22,94 cm, côté gauche) :
    talon_y: float = -1.46             # talon : 1,5 cm devant l'arrière du talon de la silhouette (la barre y reste)
    talon_z: float = 2.2
    tete_metatarsiens_y: float = -16.71  # tête des métatarsiens : 73 % de la longueur du pied depuis le talon ;
    tete_metatarsiens_z: float = 1.8     # non mesurable sur la silhouette (étape 6, mesures_pied.json) : hypothèse
    segments: int = 48

    @property
    def r_al_tc(self) -> float:
        return self.rayon_axe_tc + self.jeu_radial

    @property
    def r_al_st(self) -> float:
        return self.rayon_axe_st + self.jeu_radial

    @property
    def j0(self) -> float:
        return self.largeur_tenon_tc / 2 + self.jeu_axial

    @property
    def j1(self) -> float:
        return self.j0 + self.epaisseur_joue

    @property
    def s0(self) -> float:
        """Demi-écart des joues sous-taliennes, le long de l'axe."""
        return self.longueur_bague / 2 + self.jeu_axial


PARAMS = Parametres()


def centre(cote: str) -> Vec:
    """Centre talo-crural (le centre de cheville)."""
    return J.cheville(cote)


def centre_sous_talien(cote: str) -> Vec:
    c = J.cheville(cote)
    return add(c, DESCENTE_SOUS_TALIENNE)


def axe_sous_talien_gauche() -> Vec:
    """Direction de l'axe sous-talien, côté gauche : vers l'avant (−Y), en haut (+Z), en dedans (−X)."""
    e, d = math.radians(ELEVATION_ST_DEG), math.radians(DEVIATION_ST_DEG)
    return (-math.cos(e) * math.sin(d), -math.cos(e) * math.cos(d), math.sin(e))


def obliquite_deg(u: Vec | None = None) -> dict[str, float]:
    """Angles relus sur l'axe : élévation sur l'horizontale, déviation en dedans de l'axe du pied (−Y)."""
    u = u or axe_sous_talien_gauche()
    return {"elevation_deg": math.degrees(math.asin(u[2])),
            "deviation_en_dedans_deg": math.degrees(math.atan2(-u[0], -u[1]))}


def mouvements(p: Parametres = PARAMS) -> list[Mouvement]:
    u = axe_sous_talien_gauche()
    return [
        # flexion dorsale : les orteils montent ; autour de −X (côté gauche) ; talus et pied tournent
        Mouvement("flexion_dorsale", (-1.0, 0.0, 0.0), 20.0, ("talus", "pied")),
        Mouvement("flexion_plantaire", (1.0, 0.0, 0.0), 50.0, ("talus", "pied")),
        # inversion : la plante se tourne en dedans (bord médial qui monte) ; autour de −u ; le pied seul
        Mouvement("inversion", (-u[0], -u[1], -u[2]), 20.0, ("pied",)),
        Mouvement("eversion", u, 20.0, ("pied",)),
    ]


MOUVEMENTS = mouvements()
PRECISION_AMPLITUDE_DEG = 0.1


def centre_mouvement(nom: str, cote: str) -> Vec:
    """Deux axes en série : la talo-crurale tourne autour du centre de cheville, la sous-talienne autour de son
    centre (lu par fr3d.checks.amplitudes)."""
    return centre_sous_talien(cote) if nom in ("inversion", "eversion") else centre(cote)


def _repere_tc():
    """e1 : vers le genou (le long du tibia) ; e2 = X × e1 (la flexion plantaire fait passer un vecteur du talus qui
    pointe vers le haut de e1 vers e2)."""
    e1 = J.direction(J.cheville("L"), J.genou("L"))
    return {"e1": e1, "e2": cross(AXE_TC, e1)}


def _polaire(phi_deg: float, r: dict) -> Vec:
    t = math.radians(phi_deg)
    return add(scale(r["e1"], math.cos(t)), scale(r["e2"], math.sin(t)))


def angle_bec(rayons: float, distance: float, butee: float) -> float:
    return math.degrees(math.asin(rayons / distance)) + butee


def _perpendiculaire(v: Vec, u: Vec) -> Vec:
    return unit(sub(v, scale(u, dot(v, u))))


def _repere_st():
    """Autour de l'axe sous-talien u : e1 = direction du pont (en DEHORS, ⟂ u : le dessous reste au pied, le dessus
    à la talo-crurale), e2 = u × e1 (sens où l'éversion fait tourner un vecteur du pied), bas = direction de la patte
    du pied (vers le sol, ⟂ u)."""
    u = axe_sous_talien_gauche()
    e1 = _perpendiculaire((0.0, 0.0, -1.0), u)
    return {"u": u, "e1": e1, "e2": cross(u, e1)}


def longueur_fut_tibia() -> float:
    return J.longueur_jusqu_au_moignon(J.cheville("L"), _repere_tc()["e1"], J.moignon_tibia_bas())


def talon(cote: str = "L") -> Vec:
    x = J.cheville("L")[0]
    return J._miroir((x, PARAMS.talon_y, PARAMS.talon_z), cote)


def tete_metatarsiens(cote: str = "L") -> Vec:
    x = J.cheville("L")[0]
    return J._miroir((x, PARAMS.tete_metatarsiens_y, PARAMS.tete_metatarsiens_z), cote)


def noeud(cote: str = "L", p: "Parametres" = None) -> Vec:
    """Le noeud du pied, d'où partent les barres `talon` et `avant_pied` (au bout de la patte, sous le pont sous-talien).
    Lu par C4 : la barre `avant_pied` va du noeud à la tête des métatarsiens, l'axe de C4."""
    p = p or PARAMS
    bas = _repere_st()["e1"]
    n = add(centre_sous_talien("L"), scale(bas, p.distance_pont_st + p.longueur_patte))
    return J._miroir(n, cote)


def _barre(a: Vec, b: Vec, r: float, seg: int):
    v = sub(b, a)
    return oriente(cylindre(r, 0.0, norm(v), seg), v, a)


def _pieces_gauche(p: Parametres) -> list[tuple[str, str, object]]:
    O = J.cheville("L")
    seg = p.segments
    k = AXE_TC
    rt = _repere_tc()
    e1 = rt["e1"]
    xa = p.j1 + p.depassement_axe
    dp = p.distance_pont_tc
    pont_c = add(O, scale(e1, dp))
    out = [
        # --- tibia : chape talo-crurale et fût
        ("axe_tc", "tibia", oriente(cylindre(p.rayon_axe_tc, -xa, xa, seg), k, O)),
        ("joue_laterale", "tibia", oriente(tube(p.rayon_axe_tc, p.rayon_tenon_tc, p.j0, p.j1, seg), k, O)),
        ("joue_mediale", "tibia", oriente(tube(p.rayon_axe_tc, p.rayon_tenon_tc, -p.j1, -p.j0, seg), k, O)),
        ("pont_butee", "tibia", oriente(cylindre(p.rayon_pont_tc, -p.j1, p.j1, seg // 2), k, pont_c)),
        ("fut_tibia", "tibia", oriente(cylindre(p.rayon_fut_tibia, 0.0, longueur_fut_tibia() - dp, seg // 2), e1, pont_c)),
    ]
    r_bc = p.epaisseur_joue / 2
    for nom, sg in (("bras_chape_lateral", 1.0), ("bras_chape_medial", -1.0)):
        c = add(O, scale(k, sg * (p.j0 + r_bc)))
        out.append((nom, "tibia", oriente(cylindre(r_bc, 0.0, dp, seg // 2), e1, c)))
    # --- talus : tenon, becs (flexion plantaire : le bec arrière revient sur le pont ; dorsale : le bec avant)
    #     la flexion plantaire (autour de +X) fait passer un vecteur vertical du talus vers l'AVANT (e2 = X × e1) :
    #     le bec qui arrête la flexion dorsale est devant le pont (angle +), celui qui arrête la plantaire derrière (−)
    phi_d = angle_bec(p.rayon_pont_tc + p.rayon_bec_tc, dp, p.butee_dorsale_deg)
    phi_p = angle_bec(p.rayon_pont_tc + p.rayon_bec_tc, dp, p.butee_plantaire_deg)
    out += [
        ("tenon_tc", "talus", oriente(tube(p.r_al_tc, p.rayon_tenon_tc, -p.largeur_tenon_tc / 2, p.largeur_tenon_tc / 2, seg), k, O)),
        ("bec_dorsal", "talus", oriente(cylindre(p.rayon_bec_tc, p.r_al_tc + 0.25, dp, seg // 2), _polaire(phi_d, rt), O)),
        ("bec_plantaire", "talus", oriente(cylindre(p.rayon_bec_tc, p.r_al_tc + 0.25, dp, seg // 2), _polaire(-phi_p, rt), O)),
    ]
    # --- sous-talienne : le TALUS porte le tenon (`tenon_st`) et les becs ; le PIED porte la chape (axe, joues aux
    #     deux bouts du tenon, bras, pont SOUS l'axe) d'où partent la patte, le talon et l'avant-pied. Le col du talus
    #     descend du tenon talo-crural et entre dans le tenon sous-talien par le dessus (même os) ; le dessous est au pied.
    Q = centre_sous_talien("L")
    rs = _repere_st()
    u, bas = rs["u"], rs["e1"]
    ds = p.distance_pont_st
    pont_st = add(Q, scale(bas, ds))
    s1 = p.s0 + p.epaisseur_joue_st
    haut = scale(bas, -1.0)
    depart = add(O, scale(e1, -(p.r_al_tc + p.rayon_col + 0.1)))
    arrivee = add(Q, scale(haut, (p.r_al_st + p.rayon_bague) / 2))
    # l'éversion fait tourner le pied autour de +u : son pont passe de e1 vers e2 = u × e1 ; il rencontre le bec du
    # talus posé du côté +e2 (butée d'éversion) ; l'inversion, celui du côté −e2
    phi_i = angle_bec(p.rayon_pont_st + p.rayon_bec_st, ds, p.butee_inversion_deg)
    phi_e = angle_bec(p.rayon_pont_st + p.rayon_bec_st, ds, p.butee_eversion_deg)
    # les becs s'arrêtent au point de contact avec le pont (au-delà, ils viendraient sur la patte du pied)
    lb = math.sqrt(ds ** 2 - (p.rayon_pont_st + p.rayon_bec_st) ** 2) - 0.05
    out += [
        ("tenon_st", "talus", oriente(tube(p.r_al_st, p.rayon_bague, -p.longueur_bague / 2, p.longueur_bague / 2, seg), u, Q)),
        # le col en deux tronçons : du tenon talo-crural à un coude au-dessus du tenon sous-talien, puis radialement
        # dans sa paroi (il n'entre ni dans l'alésage ni dans les joues du pied)
        ("col_talus", "talus", _barre(depart, add(Q, scale(haut, p.distance_col)), p.rayon_col, seg // 2)),
        ("col_talus_bas", "talus", _barre(add(Q, scale(haut, p.distance_col)), arrivee, p.rayon_col, seg // 2)),
        ("coude_col", "talus", sphere(p.rayon_col, seg // 2, seg // 4).translate(add(Q, scale(haut, p.distance_col)))),
        ("bec_eversion", "talus", oriente(cylindre(p.rayon_bec_st, p.r_al_st + 0.2, lb, seg // 2), _polaire(phi_e, rs), Q)),
        ("bec_inversion", "talus", oriente(cylindre(p.rayon_bec_st, p.r_al_st + 0.2, lb, seg // 2), _polaire(-phi_i, rs), Q)),
        ("axe_st", "pied", oriente(cylindre(p.rayon_axe_st, -s1 - 0.1, s1 + 0.1, seg), u, Q)),
        ("joue_st_avant", "pied", oriente(cylindre(p.rayon_joue_st, p.s0, s1, seg), u, Q)),
        ("joue_st_arriere", "pied", oriente(cylindre(p.rayon_joue_st, -s1, -p.s0, seg), u, Q)),
        ("pont_st", "pied", oriente(cylindre(p.rayon_pont_st, -s1, s1, seg // 2), u, pont_st)),
    ]
    for nom, sg in (("bras_joue_st_avant", 1.0), ("bras_joue_st_arriere", -1.0)):
        c = add(Q, scale(u, sg * (p.s0 + p.epaisseur_joue_st / 2)))
        out.append((nom, "pied", oriente(cylindre(p.epaisseur_joue_st / 2, 0.0, ds, seg // 2), bas, c)))
    nd = add(pont_st, scale(bas, p.longueur_patte))   # la patte prolonge le rayon du pont, vers le sol (= noeud())
    out += [
        ("patte", "pied", _barre(pont_st, nd, p.rayon_patte, seg // 2)),
        ("noeud", "pied", sphere(p.rayon_barre + 0.1, seg // 2, seg // 4).translate(nd)),
        ("talon", "pied", _barre(nd, talon("L"), p.rayon_barre, seg // 2)),
        ("avant_pied", "pied", _barre(nd, tete_metatarsiens("L"), p.rayon_barre, seg // 2)),
    ]
    return out


def pieces(cote: str, p: Parametres = PARAMS) -> list[Piece]:
    out = []
    for nom, os_, m in _pieces_gauche(p):
        if cote == "R":
            m = m.miroir_x()
        out.append(Piece(nom_piece("sq", "cheville", nom, cote), nom_os(os_, cote), m))
    return sorted(out, key=lambda q: q.nom)


def os_du_module(cote: str) -> dict[str, tuple[Vec, Vec]]:
    return {"talus": (centre(cote), centre_sous_talien(cote)),
            "pied": (centre_sous_talien(cote), tete_metatarsiens(cote))}


def controles_propres(cote: str, p: Parametres = PARAMS) -> list[str]:
    erreurs = []
    for nom, r_al, r_ax in (("talo-crurale", p.r_al_tc, p.rayon_axe_tc), ("sous-talienne", p.r_al_st, p.rayon_axe_st)):
        fl = fleche_corde(r_al, p.segments) + fleche_corde(r_ax, p.segments)
        if p.jeu_radial <= 2.0 * fl:
            erreurs.append(f"{nom} : jeu radial {p.jeu_radial} cm <= 2 x flèche de corde ({2 * fl:.5f} cm)")
    if p.jeu_axial <= 0.0 or p.jeu_radial <= 0.0:
        erreurs.append("jeu nul : contact dur")
    if p.distance_pont_tc - p.rayon_pont_tc <= p.rayon_tenon_tc + p.jeu_axial:
        erreurs.append("pont talo-crural dans la course du tenon")
    if p.distance_pont_st - p.rayon_pont_st <= p.rayon_bague + p.jeu_axial:
        erreurs.append("pont sous-talien dans la course de la bague")
    if p.rayon_joue_st <= p.r_al_st or p.rayon_joue_st >= p.distance_pont_st:
        erreurs.append("joues sous-taliennes mal proportionnées")
    if 2 * p.rayon_tenon_tc > SECTION_CHEVILLE_CM / 2:
        erreurs.append(f"chape Ø {2 * p.rayon_tenon_tc} cm > moitié de la profondeur de cheville ({SECTION_CHEVILLE_CM / 2:.2f})")
    o = obliquite_deg()
    if abs(o["elevation_deg"] - ELEVATION_ST_DEG) > 1e-6 or abs(o["deviation_en_dedans_deg"] - DEVIATION_ST_DEG) > 1e-6:
        erreurs.append(f"axe sous-talien : obliquité relue {o}")
    if centre_sous_talien("L")[2] >= centre("L")[2]:
        erreurs.append("la sous-talienne n'est pas sous la talo-crurale (ordre des axes)")
    if not J.fut_dans_membrure(J.cheville("L"), _repere_tc()["e1"], J.moignon_tibia_bas(), p.rayon_fut_tibia, "tibia"):
        erreurs.append("le fût du tibia sort du tibia de Dummy 13")
    return erreurs
