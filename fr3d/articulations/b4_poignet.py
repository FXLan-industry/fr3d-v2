"""B4 — Poignet : croisillon (deux degrés de liberté) + prono-supination DANS l'avant-bras (FR3DV2-4, étape 3).

STATUT PROVISOIRE : le mécanisme est complet et mesuré, Tony le valide sur images.

Deux mécanismes, quatre os, et le coude B3 n'est pas touché :

1. Prono-supination : un MANCHON TOURNANT au milieu de l'avant-bras, d'axe l'axe de l'avant-bras f (celui
   du coude B3 en extension, angle de port compris). L'os `avant_bras` (celui de B3) porte un tourillon
   (`tourillon`) qui prolonge le fût d'avant-bras de B3, une collerette haute et une collerette basse
   (`collerette_*`) et un SECTEUR DE BUTÉE (`secteur_butee`) ; un nouvel os, `radius`, porte le manchon
   (`manchon`) qui tourne sur le tourillon, pris entre les deux collerettes (jeu axial) ; sa chambre et son
   fond (`chambre`, `fond`) enferment la collerette basse ; un ergot (`ergot`) vient sur les deux faces du
   secteur : butées de pronation et de supination. Le coude B3 reste une charnière à un seul degré de
   liberté : aucune de ses pièces ne change (contrôlé : empreintes, angle de port, degrés de liberté).
2. Poignet : un CROISILLON (cardan à axes concourants) au centre du poignet W. Le `radius` porte une chape
   (`joue_radiale`, `joue_cubitale`, `bras_chape_*`, `pont_poignet`) d'axe v ; le croisillon (os `carpe`)
   porte deux paires de tourillons (`axe_v`, `axe_w`) et leurs moyeux (`bloc_v`, `bloc_w`) ; la main
   (os `main`) porte la chape d'axe w (`joue_palmaire`, `joue_dorsale`, `bras_main_*`, `pont_main`) et le
   fût de la main (`col_main`, `fut_main`). Flexion / extension : le croisillon et la main tournent autour
   de v ; inclinaison radiale / cubitale : la main seule tourne autour de w.
   Butées : flexion et extension, deux barres fixes (`butee_flexion`, `butee_extension`, portées par
   `bras_butee_*` dans le plan des joues) que la chape de la main vient toucher ; inclinaisons, deux
   ergots du croisillon (`ergot_radial`, `ergot_cubital`) que le pont de la main vient toucher. Les angles
   des barres sont calculés sur les sommets des pièces mobiles (projection dans le plan de rotation), puis
   la butée est MESURÉE sur les maillages (fr3d.checks.amplitudes).

Repère, côté gauche, bras le long du corps, coude en extension : u = f (vers la main), v = +Y (axe de
flexion : la paume vient en +w), w = (−cos α, 0, −sin α) (normale à la paume, vers le corps ; axe des
inclinaisons : l'inclinaison radiale amène la main côté pouce, −v, vers l'avant). Le côté droit est le
miroir du gauche (CONVENTIONS §2).

Sections : section équivalente du poignet de la silhouette Ø 5,44 cm (artefact
fr3d/exploration/mesures_silhouette.json, `section_poignet_diametre_equivalent`) : la chape fait 4,2 cm de
large (radio-cubital) ; aucune bille recopiée (la bille de poignet de Dummy 13 ferait Ø 7,1 cm à 1,60 m).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from fr3d.articulations import b3_coude as B3
from fr3d.articulations.base import Fiche, Mouvement, Piece
from fr3d.conventions import nom_os, nom_piece
from fr3d.exploration import dummy13 as d13
from fr3d.mesh.maillage import Vec, add, cross, dot, norm, scale, sub, unit
from fr3d.mesh.primitives import cylindre, dans_repere, fleche_corde, oriente, secteur_anneau, tube

FICHE = Fiche(
    code="B4",
    slug="poignet",
    titre="Poignet",
    statut="provisoire",
    os_fixe="avant_bras",
    os_mobile="main",
)

# Raccord à l'ossature de Dummy 13 (scène seulement) :
# - avant-bras : la membrure est coupée à COUPE_AVANT_BRAS_S cm du centre du coude (le long de f), dans sa
#   plage vide de sommets ; tout ce qui est en dessous (membrure basse, bille Ø6 mm) part ;
# - main : coupée au plan local y = COUPE_MAIN_Y (cm de figurine), juste au-dessus de la cuvette (rayon
#   0,29 : la cavité finit à y = 0,29) ; la cuvette part, le pouce et la paume restent.
COUPE_AVANT_BRAS_S = 11.0
COUPE_MAIN_Y = 0.2979
RECOUVREMENT_MAIN = 0.8
# Les bras de chape partent de l'anneau de la joue, pas de son axe : l'alésage reste libre pour le tourillon.
DEPART_BRAS = 0.5


@dataclass(frozen=True)
class Parametres:
    # --- prono-supination (le long de f, s = distance au centre du coude B3, cm)
    rayon_tourillon: float = 0.6
    jeu_radial: float = 0.03
    jeu_axial: float = 0.05
    s_tourillon: tuple = (9.0, 15.6)
    s_collerette_haute: tuple = (11.6, 12.2)
    rayon_collerette_haute: float = 1.4
    s_collerette_basse: tuple = (15.0, 15.6)
    rayon_collerette_basse: float = 1.0
    rayon_manchon: float = 1.1
    secteur_rayons: tuple = (1.15, 1.8)
    s_secteur: tuple = (11.6, 13.4)
    s_ergot: float = 12.9
    rayon_ergot: float = 0.3
    ergot_rayons: tuple = (0.9, 1.6)
    rayon_chambre: float = 1.5
    epaisseur_fond: float = 0.55
    rayon_fut_radius: float = 0.8
    butee_pronation_deg: float = 82.0
    butee_supination_deg: float = 82.0
    # --- croisillon (cm, autour de W)
    rayon_axe: float = 0.3              # tourillons Ø 6 mm
    j0_v: float = 1.6                   # demi-écart des joues de la chape du radius (le long de v)
    epaisseur_joue: float = 0.5
    rayon_joue_v: float = 0.75
    j0_w: float = 0.9                   # demi-écart des joues de la chape de la main (le long de w)
    epaisseur_joue_w: float = 0.45
    rayon_joue_w: float = 0.7
    rayon_bloc: float = 0.55
    depassement_axe: float = 0.15
    distance_pont_poignet: float = 1.9
    rayon_pont_poignet: float = 0.35
    distance_pont_main: float = 1.4
    rayon_pont_main: float = 0.3
    rayon_col_main: float = 0.3
    fin_col_main: float = 2.0
    rayon_fut_main: float = 0.45
    longueur_ergot_inclinaison: float = 1.5
    rayon_ergot_inclinaison: float = 0.2
    distance_butees: float = 2.0
    rayon_butee: float = 0.3
    butee_flexion_deg: float = 82.0
    butee_extension_deg: float = 72.0
    butee_radiale_deg: float = 22.0
    butee_cubitale_deg: float = 32.0
    segments: int = 48

    @property
    def j1_v(self) -> float:
        return self.j0_v + self.epaisseur_joue

    @property
    def j1_w(self) -> float:
        return self.j0_w + self.epaisseur_joue_w

    @property
    def angle_secteur_deg(self) -> float:
        """Écart angulaire ergot / face du secteur au contact (rayon intérieur du secteur)."""
        return math.degrees(math.asin(self.rayon_ergot / self.secteur_rayons[0]))

    def angle_ergot_inclinaison(self, butee_deg: float) -> float:
        """Direction d'un ergot du croisillon pour que le pont de la main le touche à `butee_deg`."""
        k = self.rayon_pont_main + self.rayon_ergot_inclinaison
        return butee_deg + math.degrees(math.asin(k / self.distance_pont_main))


PARAMS = Parametres()

CIBLES = {"flexion": 80.0, "extension": 70.0, "inclinaison_radiale": 20.0, "inclinaison_cubitale": 30.0,
          "pronation": 80.0, "supination": 80.0}


def echelle() -> float:
    return d13.TAILLE_REFERENCE_CM / d13.figurine().hauteur


def repere_gauche() -> dict[str, Vec]:
    """O (centre du coude B3), W (centre du poignet), u, v, w ; e1, e2 : repère direct (e1, e2, u) du manchon."""
    os_ = B3.os_du_module("L")
    O, W = os_["avant_bras"]
    u = unit(sub(W, O))
    al = math.radians(B3.PARAMS.angle_port_deg)
    v = (0.0, 1.0, 0.0)
    w = (-math.cos(al), 0.0, -math.sin(al))
    e1 = scale(w, -1.0)              # l'ergot de prono-supination, côté dorsal / dehors
    e2 = cross(u, e1)
    return {"O": O, "W": W, "u": u, "v": v, "w": w, "e1": e1, "e2": e2}


def centre(cote: str) -> Vec:
    x, y, z = repere_gauche()["W"]
    return (x, y, z) if cote == "L" else (-x, y, z)


def mouvements(p: Parametres = PARAMS) -> list[Mouvement]:
    r = repere_gauche()
    u, v, w = r["u"], r["v"], r["w"]
    neg = lambda a: (-a[0], -a[1], -a[2])  # noqa: E731
    poignet = ("carpe", "main")
    chaine = ("radius", "carpe", "main")
    return [
        Mouvement("flexion", v, CIBLES["flexion"], poignet),
        Mouvement("extension", neg(v), CIBLES["extension"], poignet),
        Mouvement("inclinaison_radiale", w, CIBLES["inclinaison_radiale"], ("main",)),
        Mouvement("inclinaison_cubitale", neg(w), CIBLES["inclinaison_cubitale"], ("main",)),
        Mouvement("pronation", u, CIBLES["pronation"], chaine),
        Mouvement("supination", neg(u), CIBLES["supination"], chaine),
    ]


MOUVEMENTS = mouvements()
PRECISION_AMPLITUDE_DEG = 0.1


def longueur_main() -> float:
    """Centre du poignet -> plan de coupe de la main de Dummy 13, + recouvrement (cm à 1,60 m)."""
    return COUPE_MAIN_Y * echelle() + RECOUVREMENT_MAIN


def _cyl(rayon, a, b, axe, origine, seg):
    return oriente(cylindre(rayon, a, b, seg), axe, origine)


def _pieces_poignet_mobiles(p: Parametres) -> list[tuple[str, str, object]]:
    """Croisillon et chape de la main (os carpe et main) : ce qui tourne en flexion / extension."""
    r = repere_gauche()
    W, u, v, w = r["W"], r["u"], r["v"], r["w"]
    seg = p.segments
    out = [
        ("bloc_v", "carpe", _cyl(p.rayon_bloc, -(p.j0_v - p.jeu_axial), p.j0_v - p.jeu_axial, v, W, seg // 2)),
        ("axe_v", "carpe", _cyl(p.rayon_axe, -(p.j1_v + p.depassement_axe), p.j1_v + p.depassement_axe, v, W, seg // 2)),
        ("bloc_w", "carpe", _cyl(p.rayon_bloc, -(p.j0_w - p.jeu_axial), p.j0_w - p.jeu_axial, w, W, seg // 2)),
        ("axe_w", "carpe", _cyl(p.rayon_axe, -(p.j1_w + p.depassement_axe), p.j1_w + p.depassement_axe, w, W, seg // 2)),
    ]
    for nom, butee, sg in (("ergot_radial", p.butee_radiale_deg, -1.0), ("ergot_cubital", p.butee_cubitale_deg, 1.0)):
        phi = math.radians(p.angle_ergot_inclinaison(butee))
        d = add(scale(u, math.cos(phi)), scale(v, sg * math.sin(phi)))
        out.append((nom, "carpe", _cyl(p.rayon_ergot_inclinaison, 0.0, p.longueur_ergot_inclinaison, d, W, seg // 3)))
    rb = p.rayon_axe + p.jeu_radial
    ep2 = p.epaisseur_joue_w / 2
    out += [
        ("joue_palmaire", "main", oriente(tube(rb, p.rayon_joue_w, p.j0_w, p.j1_w, seg), w, W)),
        ("joue_dorsale", "main", oriente(tube(rb, p.rayon_joue_w, -p.j1_w, -p.j0_w, seg), w, W)),
        ("bras_main_palmaire", "main", _cyl(ep2, DEPART_BRAS, p.distance_pont_main, u, add(W, scale(w, p.j0_w + ep2)), seg // 3)),
        ("bras_main_dorsal", "main", _cyl(ep2, DEPART_BRAS, p.distance_pont_main, u, add(W, scale(w, -(p.j0_w + ep2))), seg // 3)),
        ("pont_main", "main", _cyl(p.rayon_pont_main, -p.j1_w, p.j1_w, w, add(W, scale(u, p.distance_pont_main)), seg // 2)),
        ("col_main", "main", _cyl(p.rayon_col_main, p.distance_pont_main, p.fin_col_main, u, W, seg // 2)),
        ("fut_main", "main", _cyl(p.rayon_fut_main, p.fin_col_main, longueur_main(), u, W, seg // 2)),
    ]
    return out


def angle_barre(p: Parametres, butee_deg: float, sens: float) -> float:
    """Position angulaire (depuis u, vers +w si sens > 0) d'une barre de butée de rayon `rayon_butee` à
    `distance_butees` de l'axe v, pour que les pièces du croisillon et de la main la touchent après
    `butee_deg` de rotation. Calculée sur les SOMMETS des pièces mobiles projetés dans le plan (u, w) :
    contact quand un sommet entre dans le disque de la barre."""
    r = repere_gauche()
    W, u, w = r["W"], r["u"], r["w"]
    d, rb = p.distance_butees, p.rayon_butee
    avance = -math.inf
    for _, _, m in _pieces_poignet_mobiles(p):
        for q in m.sommets:
            a, b = dot(sub(q, W), u), sens * dot(sub(q, W), w)
            rho = math.hypot(a, b)
            if abs(rho - d) > rb or rho == 0.0:
                continue
            c = (rho * rho + d * d - rb * rb) / (2 * rho * d)
            avance = max(avance, math.degrees(math.atan2(b, a)) + math.degrees(math.acos(max(-1.0, min(1.0, c)))))
    if avance == -math.inf:
        raise ValueError("aucune pièce mobile n'atteint le rayon des barres de butée")
    return butee_deg + avance


def _pieces_gauche(p: Parametres) -> list[tuple[str, str, object]]:
    r = repere_gauche()
    O, W, u, v, w, e1, e2 = (r[k] for k in ("O", "W", "u", "v", "w", "e1", "e2"))
    seg = p.segments

    def le_long(s):
        return add(O, scale(u, s))
    out = []
    # --- prono-supination
    out += [
        ("tourillon", "avant_bras", _cyl(p.rayon_tourillon, *p.s_tourillon, u, O, seg // 2)),
        ("collerette_haute", "avant_bras", _cyl(p.rayon_collerette_haute, *p.s_collerette_haute, u, O, seg)),
        ("collerette_basse", "avant_bras", _cyl(p.rayon_collerette_basse, *p.s_collerette_basse, u, O, seg)),
    ]
    g = p.angle_secteur_deg
    sect = secteur_anneau(p.secteur_rayons[0], p.secteur_rayons[1], p.s_secteur[0], p.s_secteur[1],
                          p.butee_pronation_deg + g, 360.0 - (p.butee_supination_deg + g), 2.0)
    out.append(("secteur_butee", "avant_bras", dans_repere(sect, e1, e2, u, O)))
    ra = p.rayon_tourillon + p.jeu_radial
    m0, m1 = p.s_collerette_haute[1] + p.jeu_axial, p.s_collerette_basse[0] - p.jeu_axial
    rc = p.rayon_collerette_basse + p.jeu_axial
    f0 = p.s_collerette_basse[1] + p.jeu_axial
    pont_s = norm(sub(W, O)) - p.distance_pont_poignet
    out += [
        ("manchon", "radius", oriente(tube(ra, p.rayon_manchon, m0, m1, seg), u, O)),
        ("ergot", "radius", _cyl(p.rayon_ergot, p.ergot_rayons[0], p.ergot_rayons[1], e1, le_long(p.s_ergot), seg // 3)),
        ("chambre", "radius", oriente(tube(rc, p.rayon_chambre, m1 - p.jeu_axial, f0, seg), u, O)),
        ("fond", "radius", _cyl(p.rayon_chambre, f0, f0 + p.epaisseur_fond, u, O, seg)),
        ("fut_radius", "radius", _cyl(p.rayon_fut_radius, f0 + p.epaisseur_fond, pont_s, u, O, seg // 2)),
    ]
    # --- chape du radius
    rb = p.rayon_axe + p.jeu_radial
    e2v = p.epaisseur_joue / 2
    out += [
        ("joue_cubitale", "radius", oriente(tube(rb, p.rayon_joue_v, p.j0_v, p.j1_v, seg), v, W)),
        ("joue_radiale", "radius", oriente(tube(rb, p.rayon_joue_v, -p.j1_v, -p.j0_v, seg), v, W)),
        ("pont_poignet", "radius", _cyl(p.rayon_pont_poignet, -p.j1_v, p.j1_v, v,
                                        add(W, scale(u, -p.distance_pont_poignet)), seg // 2)),
    ]
    for cote_joue, sg in (("cubital", 1.0), ("radial", -1.0)):
        c = add(W, scale(v, sg * (p.j0_v + e2v)))
        out.append((f"bras_chape_{cote_joue}", "radius",
                    _cyl(e2v, DEPART_BRAS, p.distance_pont_poignet, scale(u, -1.0), c, seg // 3)))
    for nom, butee, sens in (("flexion", p.butee_flexion_deg, 1.0), ("extension", p.butee_extension_deg, -1.0)):
        psi = math.radians(angle_barre(p, butee, sens))
        d = add(scale(u, math.cos(psi)), scale(w, sens * math.sin(psi)))
        out.append((f"butee_{nom}", "radius", _cyl(p.rayon_butee, -p.j1_v, p.j1_v, v, add(W, scale(d, p.distance_butees)),
                                                   seg // 3)))
        for cote_joue, sg in (("cubital", 1.0), ("radial", -1.0)):
            c = add(W, scale(v, sg * (p.j0_v + e2v)))
            out.append((f"bras_butee_{nom}_{cote_joue}", "radius", _cyl(e2v, DEPART_BRAS, p.distance_butees, d, c, seg // 3)))
    out += _pieces_poignet_mobiles(p)
    return out


def pieces(cote: str, p: Parametres = PARAMS) -> list[Piece]:
    out = []
    for nom, os_, m in _pieces_gauche(p):
        if cote == "R":
            m = m.miroir_x()
        out.append(Piece(nom_piece("sq", "poignet", nom, cote), nom_os(os_, cote), m))
    return sorted(out, key=lambda q: q.nom)


def os_du_module(cote: str) -> dict[str, tuple[Vec, Vec]]:
    """radius (du manchon au poignet), carpe (le croisillon), main (du pont de la main au bout des doigts)."""
    r = repere_gauche()
    O, W, u = r["O"], r["W"], r["u"]
    p = PARAMS
    bout = add(W, scale(u, d13.REPERES["hand-open-left"]["bout_doigts"][1] * echelle()))
    out = {"radius": (add(O, scale(u, p.s_collerette_haute[1] + p.jeu_axial)), W),
           "carpe": (W, add(W, scale(u, p.distance_pont_main))),
           "main": (add(W, scale(u, p.distance_pont_main)), bout)}
    if cote == "R":
        out = {k: ((-a[0], a[1], a[2]), (-b[0], b[1], b[2])) for k, (a, b) in out.items()}
    return out


def controles_propres(cote: str, p: Parametres = PARAMS) -> list[str]:
    erreurs = []
    fl = fleche_corde(p.rayon_axe + p.jeu_radial, p.segments) + fleche_corde(p.rayon_axe, p.segments // 2)
    if p.jeu_radial <= 2.0 * fl:
        erreurs.append(f"jeu radial {p.jeu_radial} cm <= 2 x flèche de corde ({2 * fl:.5f} cm)")
    if p.jeu_radial <= 0.0 or p.jeu_axial <= 0.0:
        erreurs.append("jeu nul : contact dur")
    if p.rayon_joue_w >= p.j0_v:
        erreurs.append("les joues de la main atteignent celles du radius en flexion")
    if p.rayon_joue_v >= p.j0_w:
        erreurs.append("les joues du radius atteignent celles de la main")
    if p.longueur_ergot_inclinaison * math.sin(math.radians(p.angle_ergot_inclinaison(p.butee_cubitale_deg))) \
            + p.rayon_ergot_inclinaison >= p.j0_v:
        erreurs.append("un ergot d'inclinaison atteint une joue du radius")
    if 2 * p.j1_v >= 5.44:
        erreurs.append("chape plus large que le poignet de la silhouette (5,44 cm)")
    if p.secteur_rayons[0] <= p.rayon_manchon or p.ergot_rayons[1] >= p.secteur_rayons[1]:
        erreurs.append("secteur de butée mal placé par rapport au manchon ou à l'ergot")
    if not p.s_collerette_haute[1] < p.s_ergot - p.rayon_ergot and p.s_ergot + p.rayon_ergot < p.s_secteur[1]:
        erreurs.append("l'ergot n'est pas à la hauteur du secteur")
    if 2 * p.secteur_rayons[1] >= 6.0:
        erreurs.append("manchon plus large que l'avant-bras")
    return erreurs
