"""FR3DV2-29 (docs/FR3DV2-29-longueurs-phalanges.md § 1, § 2.1) — longueurs des phalanges de B5, centre articulaire à
centre articulaire, lues sur les PIÈCES MONTÉES (pas sur les paramètres), des deux côtés, avec la preuve de leur
indépendance à la pose. Python pur.

Rien n'est modifié dans B5 : les propositions de correction (§ 5) se calculent sur une copie des paramètres.
"""
from __future__ import annotations

import math

from fr3d.articulations import b4_poignet as B4
from fr3d.articulations import b5_main as B5

SEUIL_CM = 0.10                 # § 2.4 : seuil de calibrage des dimensions
TOLERANCE_INVARIANCE_CM = 1e-6  # § 1 : |L(repos) − L(essai)| maximal admis
DOIGTS5 = ("pouce",) + B5.DOIGTS
PIECES_DOIGT = {"pouce": ("mc", "p1", "p2"), **{d: ("p1", "p2", "p3") for d in B5.DOIGTS}}

# § 1 : la pose d'essai de l'invariance (dans les butées admissibles de B5)
POSE_ESSAI = {"doigts": {d: {"mcp": 45.0, "ipp": 45.0, "ipd": 45.0, "ecart": 10.0} for d in B5.DOIGTS},
              "pouce": {"cmc_flexion": 10.0, "cmc_abduction": 10.0, "pouce_mcp": 30.0, "pouce_ip": 30.0}}


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _norm(a):
    return math.sqrt(sum(x * x for x in a))


def _centroide(pts):
    n = len(pts)
    return tuple(sum(p[i] for p in pts) / n for i in range(3))


def _pieces_montees(cote: str, pose: dict | None, p: B5.Parametres = B5.PARAMS) -> dict:
    """{nom court de pièce: sommets portés par la pose} ; pose None = le repos (`transformations_repos`)."""
    T = B5.transformations_repos(p, cote) if pose is None else B5.transformations(pose, p, cote)
    out = {}
    for pc in B5.pieces(cote, p):
        court = pc.nom.replace("FR2_sq_main_", "").rsplit(".", 1)[0]
        out[court] = [T[B5.os_de_piece(pc)].point(q) for q in pc.maillage.sommets]
    return out


def centres(cote: str = "L", pose: dict | None = None, p: B5.Parametres = B5.PARAMS) -> dict:
    """Centres articulaires lus sur les sommets des pièces montées (§ 1) : {doigt: {articulation: point}}, et "W"."""
    m = _pieces_montees(cote, pose, p)
    W = B4.repere_gauche()["W"]
    out = {"W": W if cote == "L" else (-W[0], W[1], W[2])}
    for d in DOIGTS5:
        if d == "pouce":
            noms = (("cmc", "pouce_cmc_manchon"), ("mcp", "pouce_mcp_axe"), ("ip", "pouce_ip_axe"))
            bout, dernier = "pouce_bout", "ip"
        else:
            noms = tuple((j, f"{d}_{j}_axe") for j in B5.JOINTS)
            bout, dernier = f"{d}_bout", "ipd"
        c = {j: _centroide(m[n]) for j, n in noms}
        s = _centroide(m[bout])
        r = max(_norm(_sub(q, s)) for q in m[bout])
        ax = _sub(s, c[dernier])
        ax = tuple(x / _norm(ax) for x in ax)
        c["bout"] = tuple(s[i] + r * ax[i] for i in range(3))
        out[d] = c
    return out


def longueurs(cote: str = "L", pose: dict | None = None, p: B5.Parametres = B5.PARAMS) -> dict:
    """{doigt: {pièce: longueur (cm)}} centre à centre (§ 1), plus `rayon_paume` |W → MCP| (CMC pour le pouce)."""
    c = centres(cote, pose, p)
    W = c["W"]
    out = {}
    for d in DOIGTS5:
        k = c[d]
        if d == "pouce":
            chaine = ("cmc", "mcp", "ip", "bout")
            base = k["cmc"]
        else:
            chaine = ("mcp", "ipp", "ipd", "bout")
            base = k["mcp"]
        L = {ph: _norm(_sub(k[b], k[a])) for ph, a, b in zip(PIECES_DOIGT[d], chaine[:-1], chaine[1:])}
        L["rayon_paume"] = _norm(_sub(base, W))
        out[d] = L
    return out


def reference_source(p: B5.Parametres = B5.PARAMS) -> dict:
    """§ 2.1 : k × longueur_main (Buchholz × longueur de la main de la silhouette), et le métacarpien de construction."""
    out = {}
    for d in DOIGTS5:
        L = p.longueurs(d)
        if d == "pouce":
            out[d] = dict(zip(PIECES_DOIGT[d], L))
            out[d]["rayon_paume"] = _norm(p.cmc)   # (u, v, w) orthonormé : |W → C|
        else:
            out[d] = dict(zip(PIECES_DOIGT[d], L[1:]))
            u0, v0 = B5.u_mcp(d, p), B5.v_doigt(d, p)
            out[d]["rayon_paume"] = math.hypot(u0, v0)
            out[d]["mc_construction"] = L[0]
            out[d]["u_cmc_implicite"] = u0 - L[0]
    return out


def portee(L: dict) -> dict:
    """§ 2.3 : portée maximale de B5 par doigt, |W → base| + somme des pièces du doigt (majorant de la corde W → bout)."""
    return {d: L[d]["rayon_paume"] + sum(L[d][ph] for ph in PIECES_DOIGT[d]) for d in DOIGTS5}


def proposition(facteurs: dict | None = None, longueur_main: float | None = None,
                p: B5.Parametres = B5.PARAMS) -> tuple:
    """§ 5 : (longueur de main, coefficients de Buchholz) d'une proposition, SANS rien écrire dans B5.

    - `longueur_main` seule : toute la main change d'échelle (correction de la source) ;
    - `facteurs` {doigt: λ} : les PHALANGES du doigt (pouce : p1, p2) multipliées par λ, MCP et CMC fixes. Comme B5 fait
      finir le majeur à `longueur_main`, allonger le majeur allonge la main : L' = L + (λ_majeur − 1) × Σ phalanges du
      majeur ; les coefficients sont ramenés à L' pour que toutes les autres longueurs (métacarpiens, donc MCP) restent
      celles d'aujourd'hui."""
    L = p.longueur_main
    if facteurs is None:
        return (longueur_main or L), dict(B5.SEGMENTS_BUCHHOLZ)
    f = {d: facteurs.get(d, 1.0) for d in DOIGTS5}
    Lp = L + (f["majeur"] - 1.0) * sum(B5.SEGMENTS_BUCHHOLZ["majeur"][1:]) * L
    seg = {}
    for d, k in B5.SEGMENTS_BUCHHOLZ.items():
        seg[d] = (k[0] * L / Lp,) + tuple(x * f[d] * L / Lp for x in k[1:])
    return Lp, seg


def mesurer(p: B5.Parametres = B5.PARAMS) -> dict:
    """Le tableau du § 1 / § 2.1 : longueurs G et D au repos, à la pose d'essai, invariance, référence source, écarts."""
    Lg, Ld = longueurs("L", None, p), longueurs("R", None, p)
    Eg, Ed = longueurs("L", POSE_ESSAI, p), longueurs("R", POSE_ESSAI, p)
    ref = reference_source(p)
    lignes, inv_max = [], 0.0
    for d in DOIGTS5:
        for ph in PIECES_DOIGT[d] + ("rayon_paume",):
            inv = max(abs(Lg[d][ph] - Eg[d][ph]), abs(Ld[d][ph] - Ed[d][ph]))
            # |W → CMC| du pouce n'est pas une longueur d'os : les axes de la CMC sont décalés (Hollister, FR3DV2-26
            # § 10.9), la base du métacarpien se déplace avec la CMC. Publié, exclu du critère d'invariance.
            depend_de_la_pose = d == "pouce" and ph == "rayon_paume"
            if not depend_de_la_pose:
                inv_max = max(inv_max, inv)
            e = Lg[d][ph] - ref[d][ph]
            lignes.append({"doigt": d, "piece": ph, "mesure_G_cm": Lg[d][ph], "mesure_D_cm": Ld[d][ph],
                           "reference_source_cm": ref[d][ph], "ecart_source_cm": e,
                           "ecart_G_moins_D_cm": Lg[d][ph] - Ld[d][ph], "invariance_pose_cm": inv,
                           "depend_de_la_pose": depend_de_la_pose,
                           "au_dessus_du_seuil": abs(e) >= SEUIL_CM})
    return {"lignes": lignes, "portee_B5_cm": {"G": portee(Lg), "D": portee(Ld)},
            "invariance_max_cm": inv_max, "invariance_tenue": inv_max <= TOLERANCE_INVARIANCE_CM,
            "metacarpiens_construction": {d: {"mc_construction_cm": ref[d]["mc_construction"],
                                              "u_cmc_implicite_cm": ref[d]["u_cmc_implicite"]} for d in B5.DOIGTS}}
