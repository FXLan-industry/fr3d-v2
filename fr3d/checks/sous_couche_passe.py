"""FR3DV2-24, phase 2, § 9.2 de docs/FR3DV2-24-sous-couche.md — la passe Blender de la sous-couche : la partie SANS
Blender (numpy seul), partagée par le script Blender (fr3d/blender/sous_couche.py), le lanceur
(fr3d/blender/sous_couche_lancer.py) et les tests.

Une zone = un paramètre (`--zone coude.L`, `genou.L`, `aine.L`, `aisselle.L`) : la paire, le segment distal, les
niveaux, les poses de la grille et celles de la table sont LUS (zones_sous_couche, cache du balayage,
temoins_dans_zones.json), jamais recopiés.

Ce qui est ici :
- les poses de la passe (`poses_de_la_passe`) : la grille de la paire aux niveaux 2 et 3 (cache de la phase 1, poses
  évaluées, niveaux emboîtés : le niveau k = les poses des niveaux ≤ k) et les poses de la table
  (`temoins_dans_zones.json`, `poses_par_zone[zone]`), chacune avec son `q` tel qu'il est publié ;
- la complétion d'une pose de grille (`completer_pose_grille`) : les DDL de J à leur valeur (absent = 0, comme la
  cinématique), TOUS les autres à la pose de référence — la position relative de A et B ne dépend que de J et le reste
  du corps est là où la silhouette a été posée. Une pose de la table est prise telle quelle (son jeu dépend de la pose
  complète, § 9.2) ;
- les poids (§ 3) : Laplacien cotangent, fonction harmonique avec w = 1 / 0 sur les bandes, gradient conjugué ;
- le skinning par quaternions duaux (§ 3, point 3) ;
- la mesure du secteur de chaque sommet sur l'axe de la carte du segment distal (§ 9.1 bis, contrainte 5) ;
- l'assemblage de l'artefact `fr3d/articulations/sous_couche_<zone>.json` depuis les résultats par pose.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[2]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from fr3d.checks import enveloppes as ce  # noqa: E402

R = ce.REGLE
ARTEFACT_ZONES = RACINE / "fr3d/articulations/zones_sous_couche.json"
ARTEFACT_TEMOINS = RACINE / "fr3d/articulations/temoins_dans_zones.json"
ARTEFACT_SECTIONS = RACINE / "fr3d/articulations/sections_charnieres.json"
NIVEAUX = (2, 3)      # § 4 : niveaux 2 (pas ≤ 6°) puis 3 (pas ≤ 3°), les mêmes que la phase 1
TOL_PARTITION = 1e-9  # M1
PORTEE_M2_CM = 4.0    # au-delà, la distance exacte n'est pas cherchée (M2 est publié « ≥ 4 cm »)
# contrainte 5 (§ 6) : les secteurs étroits nommés par Pepper, par zone (numéros de la carte du segment distal)
SECTEURS_ETROITS = {"coude.L": (12, 11), "genou.L": (3, 13)}


def artefact(zone: str) -> Path:
    return RACINE / f"fr3d/articulations/sous_couche_{zone.split('.')[0]}.json"


def e_min_cm() -> float:
    """`e_min` (§ 2.4) : LU dans sections_charnieres.json (revision2.marge_cm), jamais recopié."""
    return float(json.loads(ARTEFACT_SECTIONS.read_text(encoding="utf-8"))["revision2"]["marge_cm"])


def nom_fichier(cle: str) -> str:
    return cle.replace(" / ", "__").replace(".", "_")


# ------------------------------------------------------------------------------------------------ poses
def poses_grille(dossier_cache, cle: str, k: int) -> list[dict]:
    """Les poses évaluées de la paire aux niveaux ≤ k, dans l'ordre du cache (fichiers de résultats de la phase 1)."""
    res = Path(dossier_cache) / "resultats"
    out = []
    for kk in range(k + 1):
        fs = sorted(res.glob(f"{nom_fichier(cle)}__k{kk}__t*.json"), key=lambda p: int(p.stem.rsplit("__t", 1)[1]))
        if not fs:
            raise SystemExit(f"{cle} : niveau {kk} absent du cache {dossier_cache}")
        for f in fs:
            out += json.loads(f.read_text(encoding="utf-8"))["poses"]
    return out


def zone_publiee(zone: str) -> dict:
    z = json.loads(ARTEFACT_ZONES.read_text(encoding="utf-8"))
    if z.get("lecture_publiee") != "attribuee":
        raise SystemExit("zones_sous_couche.json : la lecture publiée n'est plus « attribuee »")
    return z["zones"][zone]


def poses_table(zone: str) -> dict:
    return json.loads(ARTEFACT_TEMOINS.read_text(encoding="utf-8"))["poses_par_zone"][zone]


def pieces_d_entree(entree: str) -> list[str]:
    """« module/côté/mouvement/P / Q » -> [P, Q] (les trois premiers champs sont séparés par « / » sans espace)."""
    paire = entree.split("/", 3)[3]
    out = paire.split(" / ")
    if len(out) != 2:
        raise ValueError(f"entrée de table illisible : {entree}")
    return out


def poses_de_la_passe(dossier_cache, zone: str) -> list[dict]:
    """Les tâches de pose : la grille au niveau 2, puis au niveau 3 (chaque niveau compte toutes ses poses, comme le
    plan de la passe), puis la table. Chaque tâche : {id, origine, niveau, q (publié), ddl_J}."""
    zp = zone_publiee(zone)
    cle, ddl_j = zp["paire"], zp["ddl"]
    out = []
    for k in NIVEAUX:
        for n, q in enumerate(poses_grille(dossier_cache, cle, k)):
            out.append({"id": f"k{k}_{n:05d}", "origine": "grille", "niveau": k, "q": q, "ddl_J": ddl_j})
    pt = poses_table(zone)
    for n, p in enumerate(pt["poses"]):
        out.append({"id": f"table_{n:03d}", "origine": "table", "niveau": None, "q": p["q"], "ddl_J": ddl_j,
                    "mouvements": p["mouvements"], "entrees": [
                        {"entree": e["entree"], "jeu_cm": e["jeu_cm"], "m6_au_verdict": e["m6_au_verdict"],
                         "pieces": pieces_d_entree(e["entree"]),
                         "temoins": [{"piece": t["piece"], "site": t["site"], "dans_la_zone": t.get("dans_la_zone")}
                                     for t in e["temoins_sur_A_ou_B"]]} for e in p["entrees"]]})
    return out


def completer_pose_grille(q: dict, ddl_j: list[str], q_ref: dict) -> dict:
    """Pose de grille complète : J tel que publié (absent = 0), le reste du corps à la pose de référence."""
    out = {i: v for i, v in q_ref.items() if i not in ddl_j}
    out.update({i: float(q.get(i, 0.0)) for i in ddl_j})
    return out


def pose_complete(tache: dict, q_ref: dict) -> dict:
    if tache["origine"] == "grille":
        return completer_pose_grille(tache["q"], tache["ddl_J"], q_ref)
    return dict(tache["q"])


# ------------------------------------------------------------------------------------------------ maillage
def aretes(faces: np.ndarray) -> np.ndarray:
    e = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    e.sort(axis=1)
    return np.unique(e, axis=0)


def composantes(n: int, e: np.ndarray, actifs: np.ndarray) -> np.ndarray:
    """Étiquette de composante connexe (union-find) des sommets `actifs` par les arêtes `e` ; −1 ailleurs."""
    parent = np.arange(n)

    def trouve(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in e[actifs[e[:, 0]] & actifs[e[:, 1]]].tolist():
        ra, rb = trouve(a), trouve(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    out = np.full(n, -1, np.int64)
    for v in np.nonzero(actifs)[0].tolist():
        out[v] = trouve(v)
    return out


def dijkstra_bande(co: np.ndarray, e: np.ndarray, sources: np.ndarray, admis: np.ndarray, rayon: float,
                   depuis_le_bord: bool = False) -> np.ndarray:
    """Distance géodésique (le long des arêtes) depuis les `sources`, limitée à `rayon`, en ne traversant que des
    sommets `admis` ; inf ailleurs. `depuis_le_bord` : la distance part du BORD de l'ensemble des sources (le milieu
    de chaque arête source / non-source, à h / 2 près comme le gabarit) et non des sommets sources : un sommet hors
    source voisin d'une source part de la moitié de l'arête qui les joint ; les sources restent à 0."""
    import heapq
    n = len(co)
    L = np.linalg.norm(co[e[:, 0]] - co[e[:, 1]], axis=1)
    adj = [[] for _ in range(n)]
    for (a, b), l in zip(e.tolist(), L.tolist()):
        adj[a].append((b, l))
        adj[b].append((a, l))
    d = np.full(n, np.inf)
    tas = []
    for s in np.nonzero(sources)[0].tolist():
        d[s] = 0.0
        if not depuis_le_bord:
            tas.append((0.0, s))
            continue
        for w, l in adj[s]:
            if not sources[w] and admis[w] and l / 2 <= rayon + 1e-9 and l / 2 < d[w]:
                d[w] = l / 2
                tas.append((l / 2, w))
    heapq.heapify(tas)
    while tas:
        x, v = heapq.heappop(tas)
        if x > d[v]:
            continue
        for w, l in adj[v]:
            y = x + l
            if y <= rayon + 1e-9 and y < d[w] and admis[w]:
                d[w] = y
                heapq.heappush(tas, (y, w))
    return d


def topologie(faces: np.ndarray, n: int) -> dict:
    """Euler, bords (boucles d'arêtes de bord) — l'anneau attendu : χ = 0, 2 bords."""
    e = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    es = np.sort(e, axis=1)
    u, c = np.unique(es, axis=0, return_counts=True)
    bord = u[c == 1]
    non_manifold = int((c > 2).sum())
    utilises = np.unique(faces)
    # boucles de bord
    adj = {}
    for a, b in bord.tolist():
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    vus, boucles = set(), []
    for s in adj:
        if s in vus:
            continue
        pile, taille = [s], 0
        vus.add(s)
        while pile:
            v = pile.pop()
            taille += 1
            for w in adj[v]:
                if w not in vus:
                    vus.add(w)
                    pile.append(w)
        boucles.append(taille)
    return {"sommets": int(len(utilises)), "aretes": int(len(u)), "faces": int(len(faces)),
            "euler": int(len(utilises) - len(u) + len(faces)), "aretes_non_manifold": non_manifold,
            "bords": len(boucles), "sommets_par_bord": sorted(boucles, reverse=True)}


def cot_opposes(co: np.ndarray, faces: np.ndarray) -> dict:
    """{(i, j) trié : [cot de l'angle opposé dans chaque face incidente]}."""
    out = {}
    for f in faces.tolist():
        for k in range(3):
            i, j, o = f[k], f[(k + 1) % 3], f[(k + 2) % 3]
            u, v = co[i] - co[o], co[j] - co[o]
            c = float(np.dot(u, v) / max(np.linalg.norm(np.cross(u, v)), 1e-30))
            out.setdefault((min(i, j), max(i, j)), []).append(c)
    return out


def bascules_delaunay(co: np.ndarray, faces: np.ndarray, iter_max: int = 100000) -> tuple[np.ndarray, dict]:
    """Bascule d'arêtes jusqu'à la condition de Delaunay (cot α + cot β ≥ 0 sur toute arête intérieure) : la
    triangulation de Delaunay est celle dont les poids cotangents sont positifs, donc la fonction harmonique discrète
    reste dans [0 ; 1] (principe du maximum). Les sommets ne bougent pas ; seule la connectivité change (une arête
    n'est basculée que si la nouvelle n'existe pas déjà). -> (faces, diagnostic)."""
    F = [list(f) for f in faces.tolist()]

    def cot(i, j, o):
        u, v = co[i] - co[o], co[j] - co[o]
        return float(np.dot(u, v) / max(np.linalg.norm(np.cross(u, v)), 1e-30))
    bascules = 0
    for _passe in range(200):
        aretes_f = {}
        for fi, f in enumerate(F):
            for k in range(3):
                aretes_f.setdefault((min(f[k], f[(k + 1) % 3]), max(f[k], f[(k + 1) % 3])), []).append(fi)
        touchees, change, nouvelles = set(), False, set()
        for (i, j), fs in aretes_f.items():
            if len(fs) != 2 or fs[0] in touchees or fs[1] in touchees:
                continue
            f1, f2 = F[fs[0]], F[fs[1]]
            o1 = next(v for v in f1 if v not in (i, j))
            o2 = next(v for v in f2 if v not in (i, j))
            nouvelle = (min(o1, o2), max(o1, o2))
            if cot(i, j, o1) + cot(i, j, o2) >= -1e-12 or nouvelle in aretes_f or nouvelle in nouvelles:
                continue
            nouvelles.add(nouvelle)
            # orientation conservée : f1 contient (a, b, o1) dans son sens
            k = f1.index(o1)
            a, b = f1[(k + 1) % 3], f1[(k + 2) % 3]
            F[fs[0]], F[fs[1]] = [o1, a, o2], [o2, b, o1]
            touchees.update(fs)
            bascules += 1
            change = True
            if bascules >= iter_max:
                break
        if not change or bascules >= iter_max:
            break
    Fn = np.array(F, np.int64)
    W = cot_opposes(co, Fn)
    neg = sum(1 for v in W.values() if len(v) == 2 and sum(v) < -1e-12)
    return Fn, {"bascules": bascules, "aretes_interieures_non_delaunay_apres": neg}


def laplacien_cotangent(co: np.ndarray, faces: np.ndarray):
    """(I, J, W) : poids cotangents w_ij = (cot α + cot β) / 2 par arête (symétriques, sans diagonale)."""
    I, J, W = [], [], []
    for k in range(3):
        i, j, o = faces[:, k], faces[:, (k + 1) % 3], faces[:, (k + 2) % 3]
        u, v = co[i] - co[o], co[j] - co[o]
        cot = np.einsum("ij,ij->i", u, v) / np.maximum(np.linalg.norm(np.cross(u, v), axis=1), 1e-30)
        I += [i, j]
        J += [j, i]
        W += [cot / 2, cot / 2]
    return np.concatenate(I), np.concatenate(J), np.concatenate(W)


def poids_harmoniques(co: np.ndarray, faces: np.ndarray, fixe: np.ndarray, valeur: np.ndarray,
                      tol: float = 1e-13, iter_max: int = 200000) -> tuple[np.ndarray, dict]:
    """§ 3 : w harmonique (Laplacien cotangent) sur les sommets libres, Dirichlet `valeur` sur `fixe`. Gradient
    conjugué préconditionné (Jacobi) sur L_ff w_f = −L_fb w_b, en float64. -> (w, diagnostic)."""
    n = len(co)
    I, J, W = laplacien_cotangent(co, faces)
    diag = np.bincount(I, weights=W, minlength=n)       # L = D − A (L_ii = Σ_j w_ij)
    libre = ~fixe
    idx = np.full(n, -1)
    idx[libre] = np.arange(libre.sum())
    w = np.where(fixe, valeur, 0.0).astype(np.float64)
    ff = libre[I] & libre[J]
    fb = libre[I] & fixe[J]
    If, Jf, Wf = idx[I[ff]], idx[J[ff]], W[ff]
    nf = int(libre.sum())
    b = np.bincount(idx[I[fb]], weights=W[fb] * w[J[fb]], minlength=nf)   # −L_fb w_b = Σ w_ij w_j
    d = diag[libre]

    def A(x):
        return d * x - np.bincount(If, weights=Wf * x[Jf], minlength=nf)
    x = np.zeros(nf)
    r = b - A(x)
    z = r / d
    p = z.copy()
    rz = r @ z
    nb = math.sqrt(b @ b) or 1.0
    it = 0
    while it < iter_max and math.sqrt(r @ r) > tol * nb:
        Ap = A(p)
        a = rz / (p @ Ap)
        x += a * p
        r -= a * Ap
        z = r / d
        rz2 = r @ z
        p = z + (rz2 / rz) * p
        rz = rz2
        it += 1
    w[libre] = x
    res = float(np.abs(b - A(x)).max()) if nf else 0.0
    return w, {"iterations": it, "residu_max": res, "cotangentes_negatives": int((W < 0).sum() // 2),
               "sommets_libres": nf}


# ------------------------------------------------------------------------------------------------ quaternions duaux
def quat_de_matrice(Rm: np.ndarray) -> np.ndarray:
    """(w, x, y, z) d'une rotation 3×3."""
    t = np.trace(Rm)
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        q = [0.25 * s, (Rm[2, 1] - Rm[1, 2]) / s, (Rm[0, 2] - Rm[2, 0]) / s, (Rm[1, 0] - Rm[0, 1]) / s]
    elif Rm[0, 0] > Rm[1, 1] and Rm[0, 0] > Rm[2, 2]:
        s = math.sqrt(1.0 + Rm[0, 0] - Rm[1, 1] - Rm[2, 2]) * 2
        q = [(Rm[2, 1] - Rm[1, 2]) / s, 0.25 * s, (Rm[0, 1] + Rm[1, 0]) / s, (Rm[0, 2] + Rm[2, 0]) / s]
    elif Rm[1, 1] > Rm[2, 2]:
        s = math.sqrt(1.0 + Rm[1, 1] - Rm[0, 0] - Rm[2, 2]) * 2
        q = [(Rm[0, 2] - Rm[2, 0]) / s, (Rm[0, 1] + Rm[1, 0]) / s, 0.25 * s, (Rm[1, 2] + Rm[2, 1]) / s]
    else:
        s = math.sqrt(1.0 + Rm[2, 2] - Rm[0, 0] - Rm[1, 1]) * 2
        q = [(Rm[1, 0] - Rm[0, 1]) / s, (Rm[0, 2] + Rm[2, 0]) / s, (Rm[1, 2] + Rm[2, 1]) / s, 0.25 * s]
    q = np.array(q)
    return q / np.linalg.norm(q)


def qmul(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Produit de Hamilton, a et b de forme (..., 4)."""
    aw, ax, ay, az = np.moveaxis(a, -1, 0)
    bw, bx, by, bz = np.moveaxis(b, -1, 0)
    return np.stack([aw * bw - ax * bx - ay * by - az * bz, aw * bx + ax * bw + ay * bz - az * by,
                     aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw], -1)


def dq_de_matrice(M: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Quaternion dual unitaire (réel, dual) d'une transformation rigide 4×4."""
    r = quat_de_matrice(M[:3, :3])
    t = np.array([0.0, *M[:3, 3]])
    return r, 0.5 * qmul(t, r)


def dqs(P: np.ndarray, poids: np.ndarray, Ms: list[np.ndarray]) -> np.ndarray:
    """Skinning par quaternions duaux : P (n, 3) au repos, poids (n, k) (somme 1), Ms k transformations rigides.
    Signes alignés sur le premier os (antipodes), mélange, normalisation par la norme de la partie réelle."""
    dq = [dq_de_matrice(M) for M in Ms]
    r0 = dq[0][0]
    br = np.zeros((len(P), 4))
    bd = np.zeros((len(P), 4))
    for j, (r, d) in enumerate(dq):
        s = 1.0 if float(np.dot(r, r0)) >= 0 else -1.0
        br += poids[:, j:j + 1] * s * r
        bd += poids[:, j:j + 1] * s * d
    nr = np.linalg.norm(br, axis=1, keepdims=True)
    br, bd = br / nr, bd / nr
    w, v = br[:, :1], br[:, 1:]
    dw, dv = bd[:, :1], bd[:, 1:]
    t = 2.0 * (w * dv - dw * v + np.cross(v, dv))
    # rotation de P par br : P + 2 v × (v × P + w P)
    return P + 2.0 * np.cross(v, np.cross(v, P) + w * P) + t


# ------------------------------------------------------------------------------------------------ secteurs
def secteurs(points_distal: np.ndarray, axe) -> tuple[np.ndarray, np.ndarray]:
    """(secteur, s) de points dans le repère de l'os distal au repos, sur l'axe de sa carte (mêmes 16 secteurs, même
    secteur 0, même sens que zones_sous_couche.anneau)."""
    from fr3d.checks.zones_sous_couche import repere_axe
    P0, u, _L, e1, e2 = repere_axe(axe)
    x = points_distal - P0
    s = x @ u
    r = x - np.outer(s, u)
    n = R["secteurs"]
    j = np.rint(np.arctan2(r @ e2, r @ e1) / (2 * math.pi / n)).astype(int) % n
    return j, s


# ------------------------------------------------------------------------------------------------ extrapolation
# poses par zone (plan validé, docs/FR3DV2-24-sous-couche.md § 9.2 ; grille niveaux 2 et 3 + table) : le nombre de
# poses de chaque zone est celui que la passe évaluera ; le coût par pose est mesuré sur le coude
POSES_PAR_ZONE_PLAN = {"coude.L": 105, "genou.L": 82, "aine.L": 45961, "aisselle.L": 339354}


def extrapoler(cout_par_pose_s: float, sommets_coude: int, sommets_zones: dict | None = None,
               processus: int = 8) -> dict:
    """Durée extrapolée par zone à `processus` processus : poses × coût par pose (× rapport des sommets si connu) /
    processus. Sans nombre de sommets connu pour une zone, le coût par pose du coude est pris tel quel (dit)."""
    out = {}
    for z, n in POSES_PAR_ZONE_PLAN.items():
        f = 1.0
        if sommets_zones and z in sommets_zones and sommets_zones[z]:
            f = sommets_zones[z] / sommets_coude
        cpu = n * cout_par_pose_s * f
        out[z] = {"poses": n, "facteur_sommets": round(f, 3), "cpu_total_s": round(cpu, 1),
                  "duree_a_%d_processus_s" % processus: round(cpu / processus, 1),
                  "duree_a_%d_processus_h" % processus: round(cpu / processus / 3600, 3)}
    return out
