"""FR3DV2-26, § 8 — recalage DIAGNOSTIC de B5 sur la main de la silhouette (docs/FR3DV2-26-main-doigts.md § 8).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/recalage_main.py -- \
        --bundle <dossier>/human_base_meshes_bundle.blend --cache <out/enveloppes de FR3DV2-24> \
        --peau <sortie de la passe 2 : out/surface/r1_doigts_L> [--peau-main <out/surface/r1_main_L>] \
        --sortie fr3d/articulations/recalage_main_b5.json

Mesure seulement : rien n'est déplacé dans le dépôt (ni pose de référence, ni B5, ni silhouette). Les points de peau sont
ceux de la passe 2 (§ 7), relus. Étape 1 : repère rigide du poignet (Kabsch sur W + 4 MCP). Étape 2 : angles des doigts
dans les butées admissibles de B5. Distances signées (positives hors du corps) au maillage de la silhouette, à trois états.

FR3DV2-26 § 10 : l'axe d'opposition n'existe plus. Le pouce a la CMC en selle à deux axes (`pouce_cmc_flexion`,
`pouce_cmc_abduction`, depuis la position neutre) et chaque doigt long a l'écartement à la MCP (`<doigt>_ecart`) : ce sont
des degrés de liberté de placement, ajustés à l'étape 2 dans leurs butées (`fr3d.checks.main.domaines`, la même table que
`controle_pince_dans_butees`). L'état « avant » reste la pose de référence telle quelle, pièces dans leur pose de
construction (le pouce y est hors des butées de la CMC, § 10.3) : c'est l'état du § 7.4, reproduit.
"""
from __future__ import annotations

import argparse
import heapq
import json
import math
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import numpy as np  # noqa: E402

from fr3d.articulations import b4_poignet as B4  # noqa: E402
from fr3d.articulations import b5_main as B5  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402
from fr3d.checks import main as cm  # noqa: E402

DEBUT = time.time()
SEUIL_RESIDU_CM = 0.22          # rayon de la phalange distale (§ 8.4)
SEUIL_ANGLE_PLACEMENT_DEG = 5.0  # § 8.4, « les deux »
BANDE_CM, PAS_BANDE_CM = 0.5, 0.25   # bandes géodésiques (§ 8.2) : 0,5 cm de large, tous les 0,25 cm
PROXIMAL_CM = 2.0                # axe proximal du doigt : 2 premiers cm de la branche
LONGUEUR_MIN_BRANCHE_CM = 2.5    # une branche plus courte n'est pas un doigt (bosse du maillage)
DOIGTS5 = ("pouce", "index", "majeur", "annulaire", "auriculaire")
PH = {"pouce": ("mc", "p1", "p2"), **{d: ("p1", "p2", "p3") for d in B5.DOIGTS}}
ELARGI_FLEXION = (-45.0, 135.0)   # § 8.3 : charnières de flexion (MCP, IPP, IPD ; MCP et IP du pouce), inchangé
MARGE_ELARGI_DEG = 45.0          # § 10.5 : CMC (deux axes) et écartement, domaine admissible ± 45° (même ordre que
                                 # la marge des flexions : 44,5° au-delà de la butée d'extension et de la MCP)
DDL_PLACEMENT = ("pouce_cmc_flexion", "pouce_cmc_abduction") + tuple(f"{d}_ecart" for d in B5.DOIGTS)


def elargi(nom, lo, hi):
    """Domaine élargi de la recherche « hors butée » (§ 8.3, § 10.5)."""
    if nom in DDL_PLACEMENT or nom.endswith("_arche"):
        return lo - MARGE_ELARGI_DEG, hi + MARGE_ELARGI_DEG
    return ELARGI_FLEXION


def angles_avant():
    """Angles de l'état « avant » (pièces dans leur pose de construction) : 0 partout, sauf la CMC du pouce, dont la pose
    de construction est, en angles des axes obliques du § 10.9, à `cmc_de_construction_lue` du neutre (direction du
    métacarpien seulement : avec des axes décalés, la base ne revient pas exactement ; pour la lecture du déplacement)."""
    fe, aa = B5.cmc_de_construction_lue()
    return {"pouce_cmc_flexion": fe, "pouce_cmc_abduction": aa}


def journal(msg):
    print(f"[recalage {time.time() - DEBUT:7.1f} s] {msg}", flush=True)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", required=True)
    p.add_argument("--cache", required=True)
    p.add_argument("--peau", required=True, help="préfixe de la sortie de la passe 2 (doigts.L) : .npz et .json")
    p.add_argument("--peau-main", help="préfixe de la sortie de la passe 2 (main.L), pour lecture de l'étape 1")
    p.add_argument("--sortie", required=True)
    p.add_argument("--arche-obliquite", type=float, default=None,
                   help="FR3DV2-27 M4, LECTURE : l'arche virtuelle (fr3d.checks.mesure_arche) de l'annulaire et de "
                        "l'auriculaire, articulation de plus à l'étape 2, axe d'obliquité β (degrés)")
    p.add_argument("--arche-centre", default="buchholz", help="centre de CMC de l'arche : buchholz | barre")
    p.add_argument("--sans-pronation", action="store_true",
                   help="comparaison seulement (§ 11) : CMC à deux axes, pronation couplée mise à 0")
    p.add_argument("--pronation-par-flexion", type=float,
                   help="comparaison seulement (§ 10.8) : pente kf de la loi de couplage (le signe essayé), ka inchangé")
    return p.parse_args(argv)


# ------------------------------------------------------------------------------------------------ distances
class Silhouette:
    def __init__(self, co, tri):
        from mathutils.bvhtree import BVHTree
        self.co, self.tri = co, tri
        self.bvh = BVHTree.FromPolygons(co.tolist(), tri)

    def distance(self, X, parite=True):
        """Distance au maillage, signée : + hors du corps. Signe par parité (vote 2/3, § 8.1) ou, en optimisation
        seulement, par la normale du plus proche point."""
        from mathutils import Vector
        from fr3d.blender.enveloppes import point_dedans
        out = np.empty(len(X))
        for i, x in enumerate(X.tolist()):
            co, n, _, d = self.bvh.find_nearest(Vector(x), 1e9)
            if parite:
                out[i] = -d if point_dedans(self.bvh, x) else d
            else:
                out[i] = d if (Vector(x) - co).dot(n) >= 0 else -d
        return out


def stats(d):
    if not len(d):
        return None
    return {"n": int(len(d)), "hors_du_corps": int((d > 0).sum()), "moyenne": round(float(d.mean()), 4),
            "mediane": round(float(np.median(d)), 4), "p95": round(float(np.percentile(d, 95)), 4),
            "max": round(float(d.max()), 4)}


def tableau(d, doigt, ph):
    out = {}
    for f in DOIGTS5:
        m = doigt == f
        out[f] = {"tout": stats(d[m]), **{p: stats(d[m & (ph == p)]) for p in PH[f]}}
    out["tous"] = stats(d)
    return out


# ------------------------------------------------------------------------------------------------ os de B5
def os_des_pieces(noms):
    """Nom de pièce (FR2_sq_main_<nom>.L) -> os de B5 (b5_main._pieces_gauche)."""
    par_nom = {n: o for n, o, _ in B5._pieces_gauche(B5.PARAMS)}
    out = []
    for n in noms:
        court = n.replace("FR2_sq_main_", "").rsplit(".", 1)[0]
        if court not in par_nom:
            raise SystemExit(f"pièce inconnue de B5 : {n}")
        out.append(par_nom[court])
    return out


def doigt_phalange(os_):
    if os_.startswith("pouce"):
        return "pouce", os_.split("_", 1)[1]
    d, p = os_.rsplit("_", 1)
    return d, p


def m4(rig):
    M = np.eye(4)
    M[:3, :3] = np.array(rig.R)
    M[:3, 3] = rig.t
    return M


def pose_b5(angles):
    """angles : {articulation: degrés} -> {os: 4×4} (repère squelette), angles libres (§ 8.3), écartement à la MCP et
    CMC du pouce à deux axes depuis le neutre (§ 10). FR3DV2-27 M4 (lecture, `ARCHE`) : l'angle `<doigt>_arche` des
    doigts de `DOIGTS_ARCHE` pose l'arche virtuelle de `fr3d.checks.mesure_arche` sur la chaîne du doigt."""
    T = B5.transformations(pose_de(angles))
    if ARCHE is not None:
        from fr3d.checks import mesure_arche as ma
        for d in DOIGTS_ARCHE:
            R = ma.rigide_arche(d, ARCHE["obliquite"], angles.get(f"{d}_arche", 0.0), ARCHE["centre"])
            for ph in B5.PHALANGES:
                T[f"{d}_{ph}"] = R.apres(T[f"{d}_{ph}"])
    return {o: m4(r) for o, r in T.items()}


ARCHE = None                                  # FR3DV2-27 M4 : {"obliquite", "centre"} si --arche-obliquite
DOIGTS_ARCHE = ("annulaire", "auriculaire")
DOMAINE_ARCHE_DEG = (0.0, 45.0)               # domaine « admissible » de lecture = la grille de M2 (pas de butée écrite)


def pose_de(angles):
    """{articulation: degrés} -> pose de B5 (`b5_main.transformations`)."""
    return {"doigts": {d: {**{j: angles.get(f"{d}_{j}", 0.0) for j in B5.JOINTS}, "ecart": angles.get(f"{d}_ecart", 0.0)}
                       for d in B5.DOIGTS},
            "pouce": {"cmc_flexion": angles.get("pouce_cmc_flexion", 0.0),
                      "cmc_abduction": angles.get("pouce_cmc_abduction", 0.0),
                      "pouce_mcp": angles.get("pouce_mcp", 0.0), "pouce_ip": angles.get("pouce_ip", 0.0)}}


def hors_des_butees(angles, p=B5.PARAMS):
    """Angles de la pose rendue hors de leur domaine admissible (relus de la pose, comme `controle_pince_dans_butees`)."""
    dom = cm.domaines(p)
    return [f"{k} = {a:.3f}° hors de [{dom[k][0]} ; {dom[k][1]}]°"
            for k, a in sorted(cm.angles_de_pose(pose_de(angles)).items()) if not dom[k][0] - 1e-9 <= a <= dom[k][1] + 1e-9]


def appliquer(M, P):
    return P @ M[:3, :3].T + M[:3, 3]


# ------------------------------------------------------------------------------------------------ main de la silhouette
def lignes_mediane(co, tri, W_s, axe):
    """§ 8.2 : main gauche au-delà du plan du poignet, distance géodésique depuis l'anneau du poignet, bandes, composantes,
    branches. Renvoie les branches (centroïdes, bout, niveau de séparation)."""
    x = (co - W_s) @ axe
    reg = (co[:, 0] > 0) & (x > -0.5) & (np.linalg.norm(co - W_s, axis=1) < 30.0)
    idx = np.nonzero(reg)[0]
    loc = -np.ones(len(co), np.int64)
    loc[idx] = np.arange(len(idx))
    voisins = [dict() for _ in idx]
    t = np.asarray(tri)
    for a, b in ((0, 1), (1, 2), (2, 0)):
        for i, j in zip(t[:, a].tolist(), t[:, b].tolist()):
            li, lj = loc[i], loc[j]
            if li >= 0 and lj >= 0:
                L = float(np.linalg.norm(co[i] - co[j]))
                voisins[li][lj] = L
                voisins[lj][li] = L
    pts = co[idx]
    xs = x[idx]
    source = np.nonzero((np.abs(xs) < 0.3) & (np.linalg.norm(pts - W_s, axis=1) < 6.0))[0]
    g = np.full(len(idx), np.inf)
    h = []
    for s in source.tolist():
        g[s] = 0.0
        h.append((0.0, s))
    heapq.heapify(h)
    while h:
        dd, u = heapq.heappop(h)
        if dd > g[u]:
            continue
        for v, L in voisins[u].items():
            if dd + L < g[v]:
                g[v] = dd + L
                heapq.heappush(h, (dd + L, v))
    atteint = np.isfinite(g) & (xs > 0)
    gmax = float(g[atteint].max())
    niveaux = []   # par niveau : liste de (ensemble de sommets, centroïde)
    k = 0
    while k * PAS_BANDE_CM < gmax:
        s0 = k * PAS_BANDE_CM
        dans = np.nonzero(atteint & (g >= s0) & (g < s0 + BANDE_CM))[0]
        ens = set(dans.tolist())
        vus, comps = set(), []
        for v0 in dans.tolist():
            if v0 in vus:
                continue
            pile, comp = [v0], []
            vus.add(v0)
            while pile:
                u = pile.pop()
                comp.append(u)
                for v in voisins[u]:
                    if v in ens and v not in vus:
                        vus.add(v)
                        pile.append(v)
            comps.append((set(comp), pts[comp].mean(0)))
        niveaux.append(comps)
        k += 1
    # chemins : chaque composante a pour parent la composante du niveau précédent qui partage le plus de sommets
    parent = {}
    for k in range(1, len(niveaux)):
        for j, (c, _) in enumerate(niveaux[k]):
            best = max(range(len(niveaux[k - 1])), key=lambda i: len(c & niveaux[k - 1][i][0]), default=None)
            if best is not None and len(c & niveaux[k - 1][best][0]):
                parent[(k, j)] = (k - 1, best)
    a_enfant = set(parent.values())
    feuilles = [(k, j) for k in range(len(niveaux)) for j in range(len(niveaux[k])) if (k, j) not in a_enfant and k > 0]
    chemins = {}
    for f in feuilles:
        ch, n = [f], f
        while n in parent:
            n = parent[n]
            ch.append(n)
        chemins[f] = ch[::-1]
    # séparation : premier nœud du chemin qui n'appartient à aucun autre chemin
    partage = {}
    for f, ch in chemins.items():
        for n in ch:
            partage[n] = partage.get(n, 0) + 1
    branches = []
    for f, ch in chemins.items():
        propres = [n for n in ch if partage[n] == 1]
        if not propres:
            continue
        cen = np.array([niveaux[k][j][1] for k, j in propres])
        long_ = float(np.linalg.norm(np.diff(cen, axis=0), axis=1).sum()) if len(cen) > 1 else 0.0
        sommets = set().union(*[niveaux[k][j][0] for k, j in propres])
        sv = np.array(sorted(sommets))
        bout = pts[sv[np.argmax(g[sv])]]
        branches.append({"separation_cm": propres[0][0] * PAS_BANDE_CM, "centroides": cen, "bout": bout,
                         "longueur_cm": long_, "g_bout_cm": float(g[sv].max()),
                         "sommets": idx[sv]})   # FR3DV2-29 § 9.2 : indices (maillage) des sommets de la branche
    info = {"sommets_main": int(len(idx)), "sommets_source": int(len(source)), "geodesique_max_cm": round(gmax, 3),
            "niveaux": len(niveaux), "branches_brutes": [round(b["longueur_cm"], 2) for b in branches]}
    branches = [b for b in branches if b["longueur_cm"] >= LONGUEUR_MIN_BRANCHE_CM]
    return branches, info


def axe_proximal(cen):
    arc = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(cen, axis=0), axis=1))])
    q = cen[arc <= PROXIMAL_CM]
    if len(q) < 3:
        q = cen[:3]
    c = q.mean(0)
    _, _, vt = np.linalg.svd(q - c)
    d = vt[0]
    if (cen[-1] - cen[0]) @ d < 0:
        d = -d
    return c, d


def sphere_droite(c, d, W, r):
    """Point de la droite c + s d à la distance r de W, solution distale (s maximal)."""
    o = c - W
    b = o @ d
    disc = b * b - (o @ o - r * r)
    if disc < 0:
        raise SystemExit(f"l'axe proximal ne coupe pas la sphère de rayon {r:.3f} autour de W_s")
    s = -b + math.sqrt(disc)
    return c + s * d


def kabsch(A, B):
    ca, cb = A.mean(0), B.mean(0)
    H = (A - ca).T @ (B - cb)
    U, _, Vt = np.linalg.svd(H)
    D = np.diag([1.0, 1.0, np.sign(np.linalg.det(Vt.T @ U.T))])
    R = Vt.T @ D @ U.T
    t = cb - R @ ca
    return R, t


def angle_axe(R):
    a = math.degrees(math.acos(max(-1.0, min(1.0, (np.trace(R) - 1) / 2))))
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
    n = np.linalg.norm(v)
    return a, (v / n if n > 1e-12 else np.zeros(3))


# ------------------------------------------------------------------------------------------------ calcul
def main():
    from mathutils import Vector  # noqa: F401
    from fr3d.blender import exploration_dummy13 as ex
    a = arguments()
    global ARCHE
    if a.arche_obliquite is not None:
        ARCHE = {"obliquite": a.arche_obliquite, "centre": a.arche_centre}
        journal(f"FR3DV2-27 M4 (lecture) : arche virtuelle sur {DOIGTS_ARCHE}, {ARCHE}, domaine {DOMAINE_ARCHE_DEG}°")
    if a.sans_pronation:   # comparaison (§ 11) : la loi de couplage annulée, la CMC redevient à deux axes seuls
        B5.pronation_cmc = lambda flexion, abduction, p=None: 0.0
    kf = B5.PARAMS.pronation_par_flexion
    if a.pronation_par_flexion is not None and not a.sans_pronation:   # § 10.8 : l'essai des deux signes
        kf = a.pronation_par_flexion
        B5.pronation_cmc = lambda flexion, abduction, p=None: kf * flexion + B5.PARAMS.pronation_par_abduction * abduction
    journal(f"pronation couplée : {'ANNULÉE (comparaison)' if a.sans_pronation else f'kf = {kf}, ka = {B5.PARAMS.pronation_par_abduction}'}"
            f" ; neutre de la CMC {B5.PARAMS.pouce_neutre_radial_deg}° radial / {B5.PARAMS.pouce_neutre_palmaire_deg}° palmaire")
    sc = ex.scene_vide()
    s_obj, _, s_info = ex.silhouette(sc, Path(a.bundle), 2)
    me = s_obj.data
    me.calc_loop_triangles()
    tri = [tuple(t.vertices) for t in me.loop_triangles]
    co = np.array([tuple(v.co) for v in me.vertices])
    sil = Silhouette(co, tri)
    journal(f"silhouette : {len(co)} sommets, {len(tri)} triangles")

    meta = json.loads((Path(a.cache) / "cache.json").read_text(encoding="utf-8"))
    q_ref = meta["ref"]["q"]
    cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
    T_ref = np.array(cin.monde("doigts.L", q_ref), float)
    T_main = np.array(cin.monde("main.L", q_ref), float)
    ecart_sites = float(np.abs(T_ref - T_main).max())
    ds = json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))["details_silhouette"]
    W_s = np.array(ds["poignet_apose_xyz"], float)
    C_s = np.array(ds["coude_apose_xyz"], float)
    axe = (W_s - C_s) / np.linalg.norm(W_s - C_s)

    z = np.load(a.peau + ".npz", allow_pickle=True)
    jp = json.loads(Path(a.peau + ".json").read_text(encoding="utf-8"))
    P, piece = z["P"].astype(float), z["piece"]
    os_p = np.array(os_des_pieces(jp["noms_pieces"]))[piece]
    dp = np.array([doigt_phalange(o) for o in os_p])
    doigt, ph = dp[:, 0], dp[:, 1]
    journal(f"peau des doigts : {len(P)} points, os {sorted(set(os_p.tolist()))}")

    # ---------------- état « avant » : la pose de référence telle quelle
    rep = B5.repere()
    W_sq = np.array(rep["W"], float)
    mcp_sq = {d: np.array(B5.centres_doigt(d)["mcp"], float) for d in B5.DOIGTS}
    X0 = appliquer(T_ref, P)
    t0 = time.time()
    d_avant = sil.distance(X0)
    journal(f"avant : {stats(d_avant)} ({time.time() - t0:.0f} s)")

    # ---------------- main de la silhouette, branches, MCP_s
    branches, info_br = lignes_mediane(co, tri, W_s, axe)
    journal(f"branches : {info_br} ; gardées {[round(b['longueur_cm'], 2) for b in branches]}")
    if len(branches) != 5:
        raise SystemExit(f"{len(branches)} branches de doigts au lieu de 5 : {info_br}")
    pouce = min(branches, key=lambda b: b["separation_cm"])
    autres = [b for b in branches if b is not pouce]
    v_monde = T_ref[:3, :3] @ np.array(rep["v"], float)
    autres.sort(key=lambda b: float(b["centroides"][0] @ v_monde))   # côté −v (pouce, radial) d'abord
    sil_doigts = {"pouce": pouce, **dict(zip(B5.DOIGTS, autres))}
    W_ref = appliquer(T_ref, W_sq[None])[0]
    MCP_ref = {d: appliquer(T_ref, mcp_sq[d][None])[0] for d in B5.DOIGTS}
    MCP_s, desc_sil = {}, {}
    for d in DOIGTS5:
        b = sil_doigts[d]
        c, u = axe_proximal(b["centroides"])
        e = {"separation_geodesique_cm": round(b["separation_cm"], 3), "longueur_branche_cm": round(b["longueur_cm"], 3),
             "bout": [round(float(x), 4) for x in b["bout"]], "axe_proximal": {"point": c.round(4).tolist(),
                                                                                "direction": u.round(5).tolist()}}
        if d != "pouce":
            r = float(np.linalg.norm(MCP_ref[d] - W_ref))
            m = sphere_droite(c, u, W_s, r)
            MCP_s[d] = m
            cen = b["centroides"]
            L_sil = float(np.linalg.norm(cen[0] - m) + np.linalg.norm(np.diff(cen, axis=0), axis=1).sum()
                          + np.linalg.norm(b["bout"] - cen[-1]))
            Lb = B5.PARAMS.longueurs(d)
            e.update({"MCP_s": m.round(4).tolist(), "W_MCP_cm": round(r, 4),
                      "longueur_MCP_bout_silhouette_cm": round(L_sil, 3),
                      "longueur_MCP_bout_B5_cm": round(Lb[1] + Lb[2] + Lb[3], 3)})
        desc_sil[d] = e

    # ---------------- étape 1 : Kabsch sur W + 4 MCP
    A = np.array([W_ref] + [MCP_ref[d] for d in B5.DOIGTS])
    Bp = np.array([W_s] + [MCP_s[d] for d in B5.DOIGTS])
    Rg, tg = kabsch(A, Bp)
    G = np.eye(4)
    G[:3, :3], G[:3, 3] = Rg, tg
    res_pts = np.linalg.norm(A @ Rg.T + tg - Bp, axis=1)
    ang, ax = angle_axe(Rg)
    R_main = T_ref[:3, :3] @ np.column_stack([rep["u"], rep["v"], rep["w"]])   # colonnes u, v, w (monde)
    rv = math.radians(ang) * ax
    comp = {n: round(math.degrees(float(rv @ R_main[:, i])), 3) for i, n in enumerate(("autour_de_u", "autour_de_v",
                                                                                         "autour_de_w"))}
    ddls = cin.ddls
    b4 = {k: [ddls[k]["lo"], ddls[k]["hi"]] for k in ("B4.L.pronation", "B4.L.flexion", "B4.L.inclinaison") if k in ddls}
    X1 = appliquer(G @ T_ref, P)
    t0 = time.time()
    d_rigide = sil.distance(X1)
    journal(f"rigide : angle {ang:.2f}°, translation {np.linalg.norm(W_s - W_ref):.3f} ; {stats(d_rigide)} "
            f"({time.time() - t0:.0f} s)")
    rigide = {"methode": "Kabsch (SVD, sans échelle, poids égaux) sur 5 points appariés",
              "points": ["W ↔ W_s"] + [f"MCP {d} ↔ MCP_s({d})" for d in B5.DOIGTS],
              "R": Rg.round(6).tolist(), "t_cm": tg.round(4).tolist(), "angle_deg": round(ang, 3),
              "axe_monde": ax.round(5).tolist(), "rotation_dans_le_repere_de_la_main_deg": comp,
              "lecture_B4": {"note": "u ~ pronation, v ~ flexion, w ~ inclinaison (petits angles) ; pour lecture",
                             "butees_B4_deg": b4},
              "translation_de_W_cm": round(float(np.linalg.norm(Rg @ W_ref + tg - W_ref)), 4),
              "residus_points_cm": dict(zip(["W"] + list(B5.DOIGTS), [round(float(r), 4) for r in res_pts])),
              "W_ref": W_ref.round(4).tolist(), "W_s": W_s.round(4).tolist(),
              "MCP_ref": {d: MCP_ref[d].round(4).tolist() for d in B5.DOIGTS}}

    # ---------------- étape 2 : angles, dans les butées
    p = B5.PARAMS
    dom = cm.domaines(p)   # butées de B5 : flexions, écartement à la MCP, CMC à deux axes (§ 10)
    joints = [("pouce", "pouce_cmc_flexion", dom["pouce_cmc_flexion"], B5.POUCE_OS),
              ("pouce", "pouce_cmc_abduction", dom["pouce_cmc_abduction"], B5.POUCE_OS),
              ("pouce", "pouce_mcp", dom["pouce_mcp"], ("pouce_p1", "pouce_p2")),
              ("pouce", "pouce_ip", dom["pouce_ip"], ("pouce_p2",))]
    for d in B5.DOIGTS:
        if ARCHE is not None and d in DOIGTS_ARCHE:   # FR3DV2-27 M4 : l'arche, articulation de plus (lecture)
            joints.append((d, f"{d}_arche", DOMAINE_ARCHE_DEG, tuple(f"{d}_{ph}" for ph in B5.PHALANGES)))
        joints.append((d, f"{d}_ecart", dom[f"{d}_ecart"], tuple(f"{d}_{ph}" for ph in B5.PHALANGES)))
        for j in B5.JOINTS:
            joints.append((d, f"{d}_{j}", dom[f"{d}_{j}"], B5.os_aval(B5.os_du_joint(f"{d}_{j}"))))
    avant_ang = angles_avant()
    sous = np.zeros(len(P), bool)
    sous[::3] = True
    angles = {}
    notes = {}
    M_ref = G @ T_ref

    def critere(nom, val, os_portes):
        ang_ = dict(angles)
        ang_[nom] = val
        Tb = pose_b5(ang_)
        tot, n = 0.0, 0
        for o in os_portes:
            m = sous & (os_p == o)
            if m.any():
                dd = sil.distance(appliquer(M_ref @ Tb[o], P[m]), parite=False)
                tot += float(dd.sum())
                n += int(m.sum())
        return tot / max(n, 1)

    def chercher(nom, lo, hi, os_portes):
        grille = np.arange(lo, hi + 1e-9, 2.0)
        if grille[-1] < hi:
            grille = np.append(grille, hi)
        vals = [critere(nom, float(v), os_portes) for v in grille]
        b = float(grille[int(np.argmin(vals))])
        fin = np.clip(np.arange(b - 2.0, b + 2.0 + 1e-9, 0.25), lo, hi)
        vf = [critere(nom, float(v), os_portes) for v in fin]
        i = int(np.argmin(vf))
        return float(fin[i]), float(vf[i])

    t0 = time.time()
    for cycle in range(2):
        for d, nom, (lo, hi), os_portes in joints:
            v, c = chercher(nom, lo, hi, os_portes)
            elo, ehi = elargi(nom, lo, hi)
            ve, cel = chercher(nom, elo, ehi, os_portes)
            angles[nom] = v
            notes[nom] = {"domaine_admissible_deg": [lo, hi], "domaine_elargi_deg": [elo, ehi],
                          "avant_deg": round(avant_ang.get(nom, 0.0), 3), "retenu_deg": round(v, 2),
                          "critere_cm": round(c, 4), "meilleur_elargi_deg": round(ve, 2),
                          "critere_elargi_cm": round(cel, 4),
                          "hors_butee": bool(not (lo - 1e-9 <= ve <= hi + 1e-9) and cel < c - 1e-6),
                          "bord_elargi": bool(abs(ve - elo) < 1e-9 or abs(ve - ehi) < 1e-9)}
        journal(f"angles, cycle {cycle + 1} ({time.time() - t0:.0f} s) : { {k: round(v, 2) for k, v in angles.items()} }")
    hors = hors_des_butees(angles, p)
    if hors:   # le mécanisme de recherche garantit le domaine ; ceci le vérifie sur la pose rendue, relue
        raise SystemExit(f"angles rendus hors des butées de B5 : {hors}")
    Tb = pose_b5(angles)
    X2 = np.empty_like(P)
    for o in set(os_p.tolist()):
        m = os_p == o
        X2[m] = appliquer(M_ref @ Tb[o], P[m])
    t0 = time.time()
    d_angles = sil.distance(X2)
    journal(f"angles : {stats(d_angles)} ({time.time() - t0:.0f} s)")

    # ---------------- bouts, tiers, couplage
    bouts = {}
    for d in DOIGTS5:
        o = "pouce_p2" if d == "pouce" else f"{d}_p3"
        c = B5.centres_pouce() if d == "pouce" else B5.centres_doigt(d)
        x = appliquer(M_ref @ Tb[o], np.array([c["bout"]], float))
        bouts[d] = round(float(sil.distance(x)[0]), 4)
    tiers = {}
    for o in sorted(set(os_p.tolist())):
        tete, queue, _ = B5.os_du_module("L")[o]
        tete, queue = np.array(tete), np.array(queue)
        m = os_p == o
        s = ((P[m] - tete) @ (queue - tete)) / float((queue - tete) @ (queue - tete))
        dd = d_angles[m]
        tiers[o] = {n: {"n": int(k.sum()), "hors": int((dd[k] > 0).sum()),
                        "p95": round(float(np.percentile(dd[k], 95)), 4) if k.any() else None}
                    for n, k in (("proximal", s < 1 / 3), ("milieu", (s >= 1 / 3) & (s < 2 / 3)), ("distal", s >= 2 / 3))}
    couplage = {d: {"ipd_sur_ipp": (round(angles[f"{d}_ipd"] / angles[f"{d}_ipp"], 3) if abs(angles[f"{d}_ipp"]) > 1
                                    else None),
                    "mcp_sur_ipp": (round(angles[f"{d}_mcp"] / angles[f"{d}_ipp"], 3) if abs(angles[f"{d}_ipp"]) > 1
                                    else None)} for d in B5.DOIGTS}

    # ---------------- paume (main.L), pour lecture de l'étape 1
    paume = None
    if a.peau_main:
        zm = np.load(a.peau_main + ".npz", allow_pickle=True)
        Pm = zm["P"].astype(float)
        paume = {"avant": stats(sil.distance(appliquer(T_ref, Pm))), "apres_rigide": stats(sil.distance(appliquer(G @ T_ref, Pm)))}

    # ---------------- FR3DV2-27 M4 (lecture) : l'arche retenue, l'axe des métacarpiens, la peau de la paume du rayon
    lecture_arche = None
    if ARCHE is not None:
        from fr3d.checks import mesure_arche as ma
        lecture_arche = {"obliquite_deg": ARCHE["obliquite"], "centre": ARCHE["centre"],
                         "domaine_deg": list(DOMAINE_ARCHE_DEG), "doigts": {}}
        for d in DOIGTS_ARCHE:
            a_d = angles.get(f"{d}_arche", 0.0)
            R0 = ma.rigide_arche(d, ARCHE["obliquite"], a_d, ARCHE["centre"])
            du = R0.vecteur(rep["u"])
            e = {"angle_retenu_deg": round(a_d, 2), "note": notes.get(f"{d}_arche"),
                 # axe du métacarpien posé (base -> MCP), dans le repère de la main de B5 (u, v, w)
                 "axe_metacarpien_uvw": {k: round(float(np.dot(du, rep[k])), 5) for k in ("u", "v", "w")},
                 "axe_metacarpien_vers_w_deg": round(math.degrees(math.asin(max(-1.0, min(1.0, float(np.dot(du, rep["w"])))))), 3),
                 "axe_metacarpien_vers_moins_v_deg": round(math.degrees(math.asin(max(-1.0, min(1.0, -float(np.dot(du, rep["v"])))))), 3)}
            if a.peau_main:
                jm = json.loads(Path(a.peau_main + ".json").read_text(encoding="utf-8"))
                courts = [n.replace("FR2_sq_main_", "").rsplit(".", 1)[0] for n in jm["noms_pieces"]]
                sel = np.array([c == f"{d}_mc" or c.startswith(f"{d}_mcp_") for c in courts])[zm["piece"]]
                if sel.any():
                    Ps = Pm[sel]
                    e["peau_paume_du_rayon"] = {
                        "pieces": f"{d}_mc, {d}_mcp_* (os main)",
                        "a_0_apres_rigide": stats(sil.distance(appliquer(G @ T_ref, Ps))),
                        "a_retenu_apres_rigide": stats(sil.distance(appliquer(G @ T_ref @ m4(R0), Ps)))}
            lecture_arche["doigts"][d] = e

    # ---------------- résidu et verdict (§ 8.4)
    tab = {"avant": tableau(d_avant, doigt, ph), "apres_rigide": tableau(d_rigide, doigt, ph),
           "apres_angles": tableau(d_angles, doigt, ph)}

    def residu(t):
        r = [(t[f][p_]["p95"], f, p_) for f in DOIGTS5 for p_ in PH[f] if t[f][p_]]
        return max(r)

    r_av, r_ri, r_an = residu(tab["avant"]), residu(tab["apres_rigide"]), residu(tab["apres_angles"])
    # « bougé » = depuis l'état avant (pose de construction des pièces : CMC à cmc_de_construction, le reste à 0)
    deplacement = {k: v - avant_ang.get(k, 0.0) for k, v in angles.items()}
    bouges = {k: v for k, v in deplacement.items() if abs(v) > 0.5}
    placement_present = (r_av[0] - r_an[0] >= SEUIL_RESIDU_CM) and (
        any(abs(v) > SEUIL_ANGLE_PLACEMENT_DEG for v in deplacement.values()) or ang >= SEUIL_ANGLE_PLACEMENT_DEG
        or float(np.linalg.norm(tg + Rg @ W_ref - W_ref)) >= SEUIL_RESIDU_CM)
    au_dessus = [(f, p_, tab["apres_angles"][f][p_]["p95"]) for f in DOIGTS5 for p_ in PH[f]
                 if tab["apres_angles"][f][p_] and tab["apres_angles"][f][p_]["p95"] >= SEUIL_RESIDU_CM]
    if r_an[0] < SEUIL_RESIDU_CM:
        branche = "placement"
    elif placement_present:
        branche = "les deux"
    else:
        branche = "dimension"
    verdict = {"branche": branche, "seuil_cm": SEUIL_RESIDU_CM,
               "residu_main_cm": {"avant": r_av[0], "apres_rigide": r_ri[0], "apres_angles": r_an[0]},
               "phalange_du_residu": {"avant": f"{r_av[1]} {r_av[2]}", "apres_rigide": f"{r_ri[1]} {r_ri[2]}",
                                      "apres_angles": f"{r_an[1]} {r_an[2]}"},
               "baisse_du_residu_cm": round(r_av[0] - r_an[0], 4), "placement_present": bool(placement_present),
               "phalanges_au_dessus_du_seuil": [{"doigt": f, "phalange": p_, "p95_cm": v} for f, p_, v in au_dessus],
               # § 10.5 : la remesure demandée par « les deux » (§ 9.6) ; lecture binaire au seuil (Pepper)
               "lecture_de_la_remesure": ("placement" if r_an[0] <= SEUIL_RESIDU_CM
                                          else "longueurs, phalange par phalange")}
    journal(f"verdict : {verdict}")
    art = {"ticket": "FR3DV2-26",
           "section": "docs/FR3DV2-26-main-doigts.md § 8 et § 10 (méthode), § 11 (chiffres ; § 9 : la passe sans "
                      "écartement ni CMC à deux axes)",
           "nature": "mesure diagnostique : rien n'est modifié (pose de référence, longueurs de B5, silhouette, "
                     "contrôles) ; degrés de liberté de placement : CMC du pouce à deux axes, écartement à la MCP",
           "cote": "L", "points": {"source": "sortie de la passe 2 (§ 7), doigts.L, δ_s 0,1 cm, graine 26",
                                   "n": int(len(P)), "signe": "+ hors du corps (parité 3 axes, vote 2/3)"},
           "silhouette": {"info": s_info, "main": info_br, "doigts": desc_sil},
           "pose_de_reference": {"q": q_ref, "ecart_T_doigts_T_main": ecart_sites},
           "etape1_rigide": rigide,
           "etape2_angles": {"ordre": [n for _, n, _, _ in joints], "cycles": 2,
                             "critere": "moyenne de la distance signée (signe par la normale, sous-échantillon 1/3)",
                             "depart": "pose vide de B5 (pouce au neutre, doigts à 0)",
                             "etat_avant": {k: round(v, 3) for k, v in avant_ang.items()},
                             "domaine_elargi": {"flexions": list(ELARGI_FLEXION),
                                                "cmc_et_ecartement": f"admissible ± {MARGE_ELARGI_DEG}°"},
                             "articulations": notes,
                             "bougees_plus_de_0_5_deg_depuis_avant": {k: round(v, 2) for k, v in bouges.items()},
                             "angles_hors_des_butees_de_B5": hors,
                             # § 10.7 : la pronation n'est pas ajustée, elle suit la CMC (loi de couplage)
                             "pronation_couplee": {
                                 "annulee_pour_comparaison": bool(a.sans_pronation),
                                 "loi": "psi = kf * cmc_flexion + ka * cmc_abduction",
                                 "kf": kf, "ka": p.pronation_par_abduction,
                                 "neutre_cmc_deg": {"radial": p.pouce_neutre_radial_deg,
                                                    "palmaire": p.pouce_neutre_palmaire_deg},
                                 "psi_retenue_deg": round(B5.pronation_cmc(angles.get("pouce_cmc_flexion", 0.0),
                                                                           angles.get("pouce_cmc_abduction", 0.0), p), 3),
                                 "psi_max_sur_les_butees_deg": round(B5.pronation_max(p), 3)},
                             "couplage_B5_observe": couplage},
           "distances_cm": tab, "bout_des_doigts_apres_angles_cm": bouts, "tiers_par_os_apres_angles": tiers,
           "paume_main_L": paume, **({"arche_FR3DV2_27_M4": lecture_arche} if lecture_arche else {}),
           "verdict": verdict, "duree_s": round(time.time() - DEBUT, 1)}
    Path(a.sortie).write_text(json.dumps(art, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    journal(f"écrit {a.sortie}")


if __name__ == "__main__":
    main()
