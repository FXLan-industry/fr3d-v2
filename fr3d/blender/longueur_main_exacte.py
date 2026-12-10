"""FR3DV2-29, passe 2, § 9.2 — longueur de la main de la silhouette, MESURÉE : distance euclidienne du centre du poignet
W_c au sommet de peau le plus distal du majeur, sur les sommets du maillage. Des deux côtés ; le gauche est retenu.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/longueur_main_exacte.py -- \
        --bundle <dossier>/human_base_meshes_bundle.blend [--artefact fr3d/articulations/longueur_main_p1.json]

Écrit la clé `mesure` de l'artefact (les autres clés sont gardées). Rien d'autre n'est modifié.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import numpy as np  # noqa: E402

from fr3d.blender import recalage_main as RM  # noqa: E402

DEBUT = time.time()
DOIGTS5 = ("pouce", "index", "majeur", "annulaire", "auriculaire")
RAYON_SECTION_CM = 6.0           # § 9.2, 2 : points de section à moins de 6 cm de l'axe (le poignet seul)
STATIONS_AXE_CM = (-12.0, -3.0, 0.5)   # § 9.2, 1 : sections qui définissent l'axe de l'avant-bras
FENETRE_MIN_CM = (-12.0, 1.0)    # § 9.2, 3 : fenêtre du minimum du périmètre
PAS_BALAYAGE_CM = 0.05
PRECISION_CM = 1e-4
SEUIL = 1.10                     # § 9.2, 3 : la règle de la source (silhouette.py), 10 % au-dessus du minimum
SENSIBILITE = {"seuil_1_05": {"seuil": 1.05}, "seuil_1_15": {"seuil": 1.15}, "fenetre_moins_10": {"fenetre": (-10.0, 1.0)}}


def journal(msg):
    print(f"[longueur_main {time.time() - DEBUT:7.1f} s] {msg}", flush=True)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", required=True)
    p.add_argument("--artefact", default=str(RACINE / "fr3d/articulations/longueur_main_p1.json"))
    return p.parse_args(argv)


def r4(x):
    return round(float(x), 4)


# ------------------------------------------------------------------------------------------------ géométrie plane
def enveloppe_convexe(q):
    """Chaîne monotone d'Andrew : sommets de l'enveloppe convexe (sens trigonométrique)."""
    pts = sorted(set(map(tuple, np.round(q, 12).tolist())))
    if len(pts) < 3:
        return np.array(pts)

    def croix(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    bas, haut = [], []
    for p in pts:
        while len(bas) >= 2 and croix(bas[-2], bas[-1], p) <= 0:
            bas.pop()
        bas.append(p)
    for p in reversed(pts):
        while len(haut) >= 2 and croix(haut[-2], haut[-1], p) <= 0:
            haut.pop()
        haut.append(p)
    return np.array(bas[:-1] + haut[:-1])


def perimetre_et_centroide(h):
    s = np.roll(h, -1, axis=0)
    per = float(np.linalg.norm(s - h, axis=1).sum())
    cr = h[:, 0] * s[:, 1] - s[:, 0] * h[:, 1]
    A = cr.sum() / 2.0
    cx = ((h[:, 0] + s[:, 0]) * cr).sum() / (6.0 * A)
    cy = ((h[:, 1] + s[:, 1]) * cr).sum() / (6.0 * A)
    return per, np.array([cx, cy]), abs(A)


class Bras:
    """Le maillage autour du poignet d'un côté (x > 0) : arêtes uniques, pour les sections planes exactes."""

    def __init__(self, co, tri, W0):
        t = np.asarray(tri, dtype=np.int64)
        garde = (co[:, 0] > 0) & (np.linalg.norm(co - W0, axis=1) < 25.0)
        tg = t[garde[t].all(axis=1)]
        E = np.concatenate([tg[:, [0, 1]], tg[:, [1, 2]], tg[:, [2, 0]]])
        self.E = np.unique(np.sort(E, axis=1), axis=0)
        self.co = co

    def section(self, O, a):
        """Section exacte par le plan (O, a) : (périmètre convexe, centre de la section en 3D, nombre de points)."""
        co, E = self.co, self.E
        d = (co - O) @ a
        di, dj = d[E[:, 0]], d[E[:, 1]]
        m = (di * dj) < 0
        t = di[m] / (di[m] - dj[m])
        P = co[E[m, 0]] + t[:, None] * (co[E[m, 1]] - co[E[m, 0]])
        rel = P - O
        rad = rel - np.outer(rel @ a, a)
        P = P[np.linalg.norm(rad, axis=1) < RAYON_SECTION_CM]
        e1 = np.cross(a, [0.0, 0.0, 1.0])
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(a, e1)
        q = np.c_[(P - O) @ e1, (P - O) @ e2]
        h = enveloppe_convexe(q)
        per, c2, aire = perimetre_et_centroide(h)
        return per, O + c2[0] * e1 + c2[1] * e2, int(len(P)), aire


# ------------------------------------------------------------------------------------------------ § 9.2
def axe_avant_bras(br, W0, a0):
    """§ 9.2, 1 : droite des moindres carrés par les centres des sections perpendiculaires (deux passes)."""
    a, O0 = a0, W0
    for _ in range(2):
        s0, s1, ds = STATIONS_AXE_CM
        cen = np.array([br.section(O0 + s * a, a)[1] for s in np.arange(s0, s1 + 1e-9, ds)])
        m = cen.mean(0)
        _, _, vt = np.linalg.svd(cen - m)
        a_n = vt[0] if vt[0] @ a > 0 else -vt[0]
        a = a_n / np.linalg.norm(a_n)
        O0 = m + ((W0 - m) @ a) * a       # le poignet de la source projeté sur l'axe : origine des abscisses s
    return a, O0


def poignet(br, O0, a, seuil=SEUIL, fenetre=FENETRE_MIN_CM):
    """§ 9.2, 3 : minimum continu du périmètre sur la fenêtre, puis première abscisse distale à seuil × minimum."""
    per = lambda s: br.section(O0 + s * a, a)[0]  # noqa: E731
    grille = np.arange(fenetre[0], fenetre[1] + 1e-9, PAS_BALAYAGE_CM)
    p = np.array([per(s) for s in grille])
    k = int(np.argmin(p))
    lo, hi = grille[max(k - 1, 0)], grille[min(k + 1, len(grille) - 1)]
    g = (math.sqrt(5) - 1) / 2
    x1, x2 = hi - g * (hi - lo), lo + g * (hi - lo)
    f1, f2 = per(x1), per(x2)
    while hi - lo > PRECISION_CM:
        if f1 < f2:
            hi, x2, f2 = x2, x1, f1
            x1 = hi - g * (hi - lo)
            f1 = per(x1)
        else:
            lo, x1, f1 = x1, x2, f2
            x2 = lo + g * (hi - lo)
            f2 = per(x2)
    s_min = (lo + hi) / 2
    p_min = per(s_min)
    cible = seuil * p_min
    s_prec, s_suiv = s_min, None
    s = s_min
    while s < fenetre[1] + 6.0:
        s += PAS_BALAYAGE_CM
        if per(s) > cible:
            s_suiv = s
            break
        s_prec = s
    if s_suiv is None:
        raise SystemExit("le périmètre ne dépasse jamais le seuil : pas de poignet")
    a_, b_ = s_prec, s_suiv
    while b_ - a_ > PRECISION_CM:
        c_ = (a_ + b_) / 2
        if per(c_) > cible:
            b_ = c_
        else:
            a_ = c_
    s_W = (a_ + b_) / 2
    P, W_c, n, aire = br.section(O0 + s_W * a, a)
    return {"s_min_cm": s_min, "p_min_cm": p_min, "s_W_cm": s_W, "perimetre_W_cm": P, "W_c": W_c,
            "points_section": n, "aire_section_cm2": aire}


def nommer(branches, bouts_ref):
    """Doigt de chaque branche : le bout géodésique le plus proche du bout publié par la passe 1 (§ 6.3), avec le
    contrôle d'un ordre indépendant (pouce = séparation la plus précoce ; doigts longs rangés par distance au pouce)."""
    noms = {}
    for f in DOIGTS5:
        noms[f] = min(branches, key=lambda b: float(np.linalg.norm(b["bout"] - np.array(bouts_ref[f]))))
    pouce = min(branches, key=lambda b: b["separation_cm"])
    autres = sorted([b for b in branches if b is not pouce],
                    key=lambda b: float(np.linalg.norm(b["centroides"][0] - pouce["centroides"][0])))
    ordre = dict(zip(DOIGTS5, [pouce] + autres))
    accord = all(noms[f] is ordre[f] for f in DOIGTS5)
    return noms, accord


def mesurer_cote(co, tri, ds, bouts_ref):
    W0 = np.array(ds["poignet_apose_xyz"], float)
    C0 = np.array(ds["coude_apose_xyz"], float)
    a0 = (W0 - C0) / np.linalg.norm(W0 - C0)
    br = Bras(co, tri, W0)
    # contrôle de reproduction (§ 9.2) : poignet et axe de la source, bout géodésique, comme la passe 1
    b_src, _ = RM.lignes_mediane(co, tri, W0, a0)
    n_src, _ = nommer(b_src, bouts_ref)
    repro = {f: r4(np.linalg.norm(n_src[f]["bout"] - W0)) for f in DOIGTS5}
    a, O0 = axe_avant_bras(br, W0, a0)
    w = poignet(br, O0, a)
    W_c = w["W_c"]
    branches, info = RM.lignes_mediane(co, tri, W_c, a)
    if len(branches) != 5:
        raise SystemExit(f"{len(branches)} branches au lieu de 5 : {info}")
    noms, accord = nommer(branches, bouts_ref)
    doigts = {}
    for f in DOIGTS5:
        sv = noms[f]["sommets"]
        dist = np.linalg.norm(co[sv] - W_c, axis=1)
        i = int(np.argmax(dist))
        doigts[f] = {"corde_cm": r4(dist[i]), "sommet": int(sv[i]), "T": co[sv[i]].round(4).tolist(),
                     "bout_geodesique": noms[f]["bout"].round(4).tolist(),
                     "corde_bout_geodesique_cm": r4(np.linalg.norm(noms[f]["bout"] - W_c)),
                     "sommets_branche": int(len(sv))}
    # contrôle : le sommet le plus loin de W_c sur les cinq branches de doigts est bien celui du majeur
    tout = np.concatenate([noms[f]["sommets"] for f in DOIGTS5])
    i_max = int(tout[np.argmax(np.linalg.norm(co[tout] - W_c, axis=1))])
    sens = {}
    for nom, kw in SENSIBILITE.items():
        x = poignet(br, O0, a, **kw)
        sv = noms["majeur"]["sommets"]
        L = float(np.linalg.norm(co[sv] - x["W_c"], axis=1).max())
        sens[nom] = {"s_W_cm": r4(x["s_W_cm"]), "deplacement_W_c_cm": r4(np.linalg.norm(x["W_c"] - W_c)),
                     "longueur_cm": r4(L), "ecart_longueur_cm": r4(L - doigts["majeur"]["corde_cm"])}
    return {"W_c": W_c.round(4).tolist(), "axe_avant_bras": a.round(6).tolist(),
            "angle_axe_source_deg": r4(math.degrees(math.acos(min(1.0, float(a @ a0))))),
            "poignet": {k: (r4(v) if not isinstance(v, (np.ndarray, int)) else v) for k, v in w.items() if k != "W_c"},
            "distance_W_c_poignet_source_cm": r4(np.linalg.norm(W_c - W0)),
            "longueur_main_cm": doigts["majeur"]["corde_cm"], "T": doigts["majeur"]["T"],
            "sommet_le_plus_loin_des_cinq_doigts": {"indice": i_max, "est_du_majeur": bool(i_max in set(
                noms["majeur"]["sommets"].tolist())), "distance_cm": r4(np.linalg.norm(co[i_max] - W_c))},
            "nommage_concordant": accord, "branches": info, "doigts": doigts,
            "reproduction_passe_1_cordes_cm": repro, "sensibilite": sens}


def main():
    from fr3d.blender import exploration_dummy13 as ex
    a = arguments()
    sc = ex.scene_vide()
    s_obj, _, s_info = ex.silhouette(sc, Path(a.bundle), 2)
    me = s_obj.data
    me.calc_loop_triangles()
    tri = [tuple(t.vertices) for t in me.loop_triangles]
    co = np.array([tuple(v.co) for v in me.vertices])
    journal(f"silhouette : {len(co)} sommets, {len(tri)} triangles")
    ms = json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))
    lp = json.loads((RACINE / "fr3d/articulations/longueurs_phalanges.json").read_text(encoding="utf-8"))
    out = {"section": "docs/FR3DV2-29-longueurs-phalanges.md § 9.2", "silhouette": s_info,
           "script": "fr3d/blender/longueur_main_exacte.py",
           "regle": {"rayon_section_cm": RAYON_SECTION_CM, "stations_axe_cm": STATIONS_AXE_CM,
                     "fenetre_min_cm": FENETRE_MIN_CM, "seuil": SEUIL, "precision_cm": PRECISION_CM}}
    for cote, cle in (("G", "details_silhouette"), ("D", "details_silhouette_cote_droit")):
        c_ = co if cote == "G" else co * np.array([-1.0, 1.0, 1.0])
        bouts = {f: lp["peau"][cote]["doigts"][f]["bout_s"] for f in DOIGTS5}
        out[cote] = mesurer_cote(c_, tri, ms[cle], bouts)
        out[cote]["longueur_main_source_projection_cm"] = r4(ms[cle]["longueur_main_le_long_de_l_axe"])
        journal(f"{cote} : L = {out[cote]['longueur_main_cm']} cm ; W_c {out[cote]['W_c']} ; "
                f"cordes {({f: out[cote]['doigts'][f]['corde_cm'] for f in DOIGTS5})} ; "
                f"reproduction {out[cote]['reproduction_passe_1_cordes_cm']} ; sensibilité {out[cote]['sensibilite']}")
    out["retenu"] = {"cote": "G", "longueur_main_cm": out["G"]["longueur_main_cm"],
                     "ecart_G_moins_D_cm_pour_information": r4(out["G"]["longueur_main_cm"] - out["D"]["longueur_main_cm"])}
    out["duree_s"] = round(time.time() - DEBUT, 1)
    p = Path(a.artefact)
    art = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
    art["mesure"] = out
    p.write_text(json.dumps(art, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    journal(f"écrit {p}")


if __name__ == "__main__":
    main()
