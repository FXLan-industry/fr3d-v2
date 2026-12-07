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
- os `pouce_mc` (le métacarpien du pouce, tourne sur `pouce_cmc_axe` : l'opposition), `pouce_p1`, `pouce_p2`.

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
cible avec l'IPP. Pouce : opposition (rotation du métacarpien autour de `AXE_OPPOSITION`) et flexion couplée MCP / IP
(IP = 80/60 de la MCP, choix de conception).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

from fr3d.articulations import b4_poignet as B4
from fr3d.articulations.base import Fiche, Mouvement, Piece
from fr3d.conventions import nom_os, nom_piece
from fr3d.mesh.maillage import Maillage, Vec, add, appliquer, cross, dot, norm, rotation, scale, sub, unit
from fr3d.mesh.primitives import cylindre, dans_repere, fleche_corde, oriente, sphere, tube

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

# Longueurs des segments en fraction de la longueur de la main (centre à centre ; p3 jusqu'au bout du doigt) :
# Buchholz, Armstrong & Goldstein 1992, Ergonomics 35(3):261-273, tableau des coefficients de longueur.
# (métacarpien, p1, p2, p3) ; pouce : (métacarpien, p1, p2)
SEGMENTS_BUCHHOLZ = {
    "pouce": (0.251, 0.196, 0.158),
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


@dataclass(frozen=True)
class Parametres:
    # --- protocole (§ 1) : longueur pli du poignet -> bout du majeur, silhouette (mesures_silhouette.json)
    longueur_main: float = 17.2333
    # --- paume (os main) : plaque ; ses cotes sont celles de l'OSSATURE, sous les plafonds de peau du § 1
    # le long de u depuis W. À 2,2 cm (juste après le col de la main de B4), la paume s'approchait des joues du radius
    # aux inclinaisons du poignet (0,71 / 0,45 cm, contre 0,91 / 0,66 pour le col de B4) : reculée à 2,7 cm, la paire la
    # plus proche redevient celle de B4 et les jeux du poignet ne changent pas.
    debut_paume: float = 2.7
    epaisseur_paume: float = 1.2        # le long de w
    entraxe_doigts: float = 1.75        # le long de v ; index en −1,5 entraxe, auriculaire en +1,5
    rayon_mc: float = 0.28              # métacarpiens (barres de la paume aux charnières MCP)
    # --- phalanges : rayon du corps (p1, p2, p3)
    rayons: tuple = (0.28, 0.25, 0.22)
    charniere: Charniere = field(default_factory=Charniere)
    # --- butées dessinées (cible + 0,5° : la mesure tombe dans [cible, cible + 1°]) ; extension : 0,5° (le jeu)
    butee_flexion: tuple = (("mcp", 90.5), ("ipp", 100.5), ("ipd", 70.5))
    butee_extension_deg: float = 0.5
    # --- pouce
    cmc: tuple = (2.6, -3.7, 1.0)        # centre de l'opposition (u, v, w depuis W)
    angle_pouce_repos_deg: float = 60.0  # métacarpien du pouce, depuis u vers −v, dans le plan de la paume
    inclinaison_flexion_pouce_deg: float = 45.0  # plan de flexion du pouce : à 45° entre le plan de la paume et +w
    rayon_axe_cmc: float = 0.18
    rayon_manchon_cmc: float = 0.40
    longueur_manchon_cmc: float = 1.0
    butee_pouce: tuple = (("pouce_mcp", 60.5), ("pouce_ip", 80.5))
    axe_opposition: tuple = (1.0, 0.0, 0.5)   # (u, v, w) : axe de l'opposition, par la CMC, incliné vers la paume
    segments: int = 16

    def butee(self, joint: str) -> float:
        return dict(self.butee_flexion + self.butee_pouce)[joint]

    def longueurs(self, doigt: str) -> tuple:
        return tuple(k * self.longueur_main for k in SEGMENTS_BUCHHOLZ[doigt])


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
    """Le majeur finit à longueur_main ; les autres MCP se placent par la différence des métacarpiens (Buchholz)."""
    m = p.longueurs("majeur")
    u_maj = p.longueur_main - (m[1] + m[2] + m[3])
    return u_maj + (p.longueurs(doigt)[0] - m[0])


def centres_doigt(doigt: str, p: Parametres = PARAMS) -> dict:
    """Centres au repos (repère squelette, côté gauche) : mcp, ipp, ipd, bout (bout du doigt, extrémité)."""
    L = p.longueurs(doigt)
    u0, v0 = u_mcp(doigt, p), v_doigt(doigt, p)
    return {"mcp": local((u0, v0, 0.0)), "ipp": local((u0 + L[1], v0, 0.0)), "ipd": local((u0 + L[1] + L[2], v0, 0.0)),
            "bout": local((u0 + L[1] + L[2] + L[3], v0, 0.0))}


def repere_pouce(p: Parametres = PARAMS) -> dict:
    """Pouce au repos : C (centre de l'opposition), t (le long du pouce), n (sens de la flexion : vers les doigts,
    dans le plan de la paume au repos), k (axe de flexion, t -> n), a (axe de l'opposition)."""
    b = math.radians(p.angle_pouce_repos_deg)
    t = direction((math.cos(b), -math.sin(b), 0.0))
    g = math.radians(p.inclinaison_flexion_pouce_deg)
    n = direction((math.sin(b) * math.cos(g), math.cos(b) * math.cos(g), math.sin(g)))
    return {"C": local(p.cmc), "t": t, "n": n, "k": unit(cross(t, n)), "a": direction(p.axe_opposition)}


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

    pose : {"doigts": {doigt: t_ipp} | ou {doigt: {"mcp": a, "ipp": b, "ipd": c}} (angles libres, mesures),
            "pouce": {"opposition": α, "flexion": β} ou {"opposition": α, "pouce_mcp": a, "pouce_ip": b}}.
    """
    pose = pose or {}
    r = repere()
    k = r["v"]
    out = {"main": Rigide()}
    for d in DOIGTS:
        x = (pose.get("doigts") or {}).get(d, 0.0)
        ang = x if isinstance(x, dict) else angles_doigt(x)
        c = centres_doigt(d, p)
        T = Rigide()
        for j, ph in zip(JOINTS, PHALANGES):
            T = T.apres(rot(c[j], k, ang.get(j, 0.0)))
            out[f"{d}_{ph}"] = T
    pp = pose.get("pouce") or {}
    rp, cp = repere_pouce(p), centres_pouce(p)
    ang = angles_pouce(pp["flexion"]) if "flexion" in pp else {j: pp.get(j, 0.0) for j in ("pouce_mcp", "pouce_ip")}
    T = rot(rp["C"], rp["a"], pp.get("opposition", 0.0))
    out["pouce_mc"] = T
    T = T.apres(rot(cp["pouce_mcp"], rp["k"], ang["pouce_mcp"]))
    out["pouce_p1"] = T
    out["pouce_p2"] = T.apres(rot(cp["pouce_ip"], rp["k"], ang["pouce_ip"]))
    if cote == "R":
        out = {n: T.miroir() for n, T in out.items()}
    return out


# ----------------------------------------------------------------------------------------------- géométrie
def _barre(a: Vec, b: Vec, r: float, seg: int) -> Maillage:
    v = sub(b, a)
    return oriente(cylindre(r, 0.0, norm(v), seg), v, a)


def boite(centre: Vec, ex: Vec, ey: Vec, ez: Vec, dx: float, dy: float, dz: float) -> Maillage:
    """Pavé de demi-côtés (dx, dy, dz) dans le repère orthonormé direct (ex, ey, ez), normales sortantes."""
    s = tuple((x * dx, y * dy, z * dz) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1))
    # indices : (x, y, z) -> 4 x + 2 y + z avec -1 -> 0, 1 -> 1
    f = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
    return dans_repere(Maillage(s, f), ex, ey, ez, centre)


def _polaire(e1: Vec, e2: Vec, phi_deg: float) -> Vec:
    t = math.radians(phi_deg)
    return add(scale(e1, math.cos(t)), scale(e2, math.sin(t)))


def charniere(prefixe: str, J: Vec, a: Vec, n: Vec, k: Vec, ch: Charniere, butee_flexion: float,
              butee_extension: float, os_a: str, os_b: str, seg: int) -> list[tuple[str, str, Maillage]]:
    """Charnière d'axe k en J ; a = direction du segment distal au repos, n = où la flexion l'amène (rotation autour
    de k : a -> n). Pièces femelles sur os_a, mâles sur os_b."""
    e1, e2 = scale(a, -1.0), scale(n, -1.0)   # la flexion tourne e1 vers e2 ; le pont est en e1
    dp = ch.distance_pont
    xa = ch.j1 + ch.depassement_axe
    pont = add(J, scale(e1, dp))
    out = [
        (f"{prefixe}_axe", os_a, oriente(cylindre(ch.rayon_axe, -xa, xa, seg), k, J)),
        (f"{prefixe}_joue_c", os_a, oriente(cylindre(dp, ch.j0, ch.j1, seg * 2), k, J)),
        (f"{prefixe}_joue_r", os_a, oriente(cylindre(dp, -ch.j1, -ch.j0, seg * 2), k, J)),
        (f"{prefixe}_pont", os_a, oriente(cylindre(ch.rayon_pont, -ch.j1, ch.j1, seg), k, pont)),
        (f"{prefixe}_tenon", os_b, oriente(tube(ch.rayon_axe + ch.jeu_radial, ch.rayon_tenon, -ch.largeur_tenon / 2,
                                                 ch.largeur_tenon / 2, seg * 2), k, J)),
    ]
    debut = ch.rayon_tenon - 0.05
    for sens, phi in (("flexion", -(butee_flexion + ch.angle_bec)), ("extension", butee_extension + ch.angle_bec)):
        d = _polaire(e1, e2, phi)
        out.append((f"{prefixe}_bec_{sens}", os_b, oriente(cylindre(ch.rayon_bec, debut, dp, seg), d, J)))
    return out


def _pieces_gauche(p: Parametres) -> list[tuple[str, str, Maillage]]:
    r = repere()
    u, v, w = r["u"], r["v"], r["w"]
    ch, seg = p.charniere, p.segments
    dp = ch.distance_pont
    out = []
    # --- paume : plaque de debut_paume au pont MCP le plus proche (auriculaire), largeur des quatre chapes
    fin = min(u_mcp(d, p) for d in DOIGTS) - dp
    demi_v = 1.5 * p.entraxe_doigts + ch.j1
    centre = local(((p.debut_paume + fin) / 2, 0.0, 0.0))
    # (u, v, w) est indirect (u x v = -w) : le repère direct est (u, v, -w)
    out.append(("paume", "main", boite(centre, u, v, scale(w, -1.0), (fin - p.debut_paume) / 2, demi_v,
                                       p.epaisseur_paume / 2)))
    for d in DOIGTS:
        c = centres_doigt(d, p)
        mc_debut = local((fin - 0.3, v_doigt(d, p), 0.0))
        out.append((f"{d}_mc", "main", _barre(mc_debut, add(c["mcp"], scale(u, -dp)), p.rayon_mc, seg)))
        os_prec = "main"
        noms = ("mcp", "ipp", "ipd")
        for i, (j, ph) in enumerate(zip(noms, PHALANGES)):
            os_ph = f"{d}_{ph}"
            out += charniere(f"{d}_{j}", c[j], u, w, v, ch, p.butee(j), p.butee_extension_deg, os_prec, os_ph, seg)
            debut = add(c[j], scale(u, ch.rayon_tenon - 0.02))
            rr = p.rayons[i]
            if ph == "p3":
                bout = add(c["bout"], scale(u, -rr))
                out.append((f"{d}_{ph}", os_ph, _barre(debut, bout, rr, seg)))
                out.append((f"{d}_bout", os_ph, sphere(rr, seg, seg // 2).translate(bout)))
            else:
                suivant = c[noms[i + 1]]
                out.append((f"{d}_{ph}", os_ph, _barre(debut, add(suivant, scale(u, -dp)), rr, seg)))
            os_prec = os_ph
    # --- pouce : opposition (os pouce_mc sur l'axe de la paume), puis MCP et IP
    rp, cp = repere_pouce(p), centres_pouce(p)
    C, a, t, n, k = rp["C"], rp["a"], rp["t"], rp["n"], rp["k"]
    lm = p.longueur_manchon_cmc
    out += [
        ("pouce_cmc_axe", "main", oriente(cylindre(p.rayon_axe_cmc, -lm / 2 - 0.15, lm / 2 + 0.85, seg), a, C)),
        # le bras relie le bout de l'axe à la paume (il entre dans la plaque)
        ("pouce_cmc_bras", "main", _barre(add(C, scale(a, lm / 2 + 0.65)),
                                          local((dot(sub(add(C, scale(a, lm / 2 + 0.65)), r["W"]), u), -3.0, 0.0)),
                                          0.2, seg)),
        ("pouce_cmc_manchon", "pouce_mc", oriente(tube(p.rayon_axe_cmc + ch.jeu_radial, p.rayon_manchon_cmc,
                                                       -lm / 2, lm / 2, seg * 2), a, C)),
    ]
    # le métacarpien part du manchon sans approcher l'axe (distance à l'axe >= rayon de l'axe + jeu + son rayon)
    s_mc = (p.rayon_axe_cmc + ch.jeu_radial + p.rayon_mc + 0.05) / math.sin(math.radians(p.angle_pouce_repos_deg))
    out.append(("pouce_mc", "pouce_mc", _barre(add(C, scale(t, s_mc)),
                                               add(cp["pouce_mcp"], scale(t, -dp)), p.rayon_mc, seg)))
    out += charniere("pouce_mcp", cp["pouce_mcp"], t, n, k, ch, p.butee("pouce_mcp"), p.butee_extension_deg,
                     "pouce_mc", "pouce_p1", seg)
    out.append(("pouce_p1", "pouce_p1", _barre(add(cp["pouce_mcp"], scale(t, ch.rayon_tenon - 0.02)),
                                               add(cp["pouce_ip"], scale(t, -dp)), p.rayons[0], seg)))
    out += charniere("pouce_ip", cp["pouce_ip"], t, n, k, ch, p.butee("pouce_ip"), p.butee_extension_deg,
                     "pouce_p1", "pouce_p2", seg)
    rr = p.rayons[1]
    bout = add(cp["bout"], scale(t, -rr))
    out.append(("pouce_p2", "pouce_p2", _barre(add(cp["pouce_ip"], scale(t, ch.rayon_tenon - 0.02)), bout, rr, seg)))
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
        out[f"{d}_p1"] = (c["mcp"], c["ipp"], "main")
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
    out += [Mouvement("pouce_opposition", repere_pouce()["a"], 0.0, POUCE_OS),
            Mouvement("pouce_flexion", repere_pouce()["k"], CIBLES_POUCE["pouce_mcp"], POUCE_OS[1:])]
    return out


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
