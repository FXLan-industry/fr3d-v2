"""FR3DV2-39 bord rigide lissé — pré-contrôle numpy, SANS Blender et SANS contact ni os (ARAP seul, même maillage, même
coupe, même continuation) : la rampe est-elle bien posée, la référence reste-t-elle exacte, et que devient le det J
du secteur 13 jusqu'à 25° (flexion) et 2° (extension) ? A1 § 3 : à ces angles, le det sans contrainte est celui d'A1.

    python docs/FR3DV2-39-bord-lisse-brutes/precontrole_numpy.py <dossier des preps du pilote> [h_cm ...]
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

from fr3d.checks import chair_a1 as a1  # noqa: E402
from fr3d.checks import chair_coude as cc  # noqa: E402
from fr3d.checks import chair_deformable as cd  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402

DDL = "B3.L.flexion"
SITES = ("bras.L", "avant_bras.L", "radius.L")
SITES_B = ("avant_bras.L", "radius.L")


def main():
    sortie = Path(sys.argv[1])
    hs = [float(x) for x in sys.argv[2:]] or [0.0, 0.25, 0.5]
    prep = json.loads((sortie / "prep.json").read_text(encoding="utf-8"))
    rap = json.loads((sortie / "deformable.json").read_text(encoding="utf-8"))
    d = np.load(sortie / "deformable.npz", allow_pickle=False)
    X0, T0 = d["peau_X"], d["peau_T"].astype(np.int64)
    w0, kb0, s0 = d["peau_w"], d["peau_kb"], d["peau_secteur"]
    c = a1.decouper_volets(T0, w0, s0)
    o = c["orig"]
    V0, T = X0[o], c["T"]
    w, kb, sect = w0[o], kb0[o], s0[o]
    n = len(V0)
    libre, _ex = a1.libres_ancres(n, T, a1.libres_de_base(w, c["volet"]))
    cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
    q_ref = prep["q_ref"]
    T_ref = {s: np.array(cin.monde(s, q_ref), float) for s in SITES}

    def Mq(angle):
        q = dict(q_ref)
        q[DDL] = float(angle)
        return {s: np.array(cin.monde(s, q), float) @ cc.inv(T_ref[s]) for s in SITES}

    def dqs(M, idx):
        Y = np.empty((len(idx), 3))
        for k, s in enumerate(SITES_B):
            m = kb[idx] == k
            if m.any():
                Y[m] = cd.deformer(V0[idx][m], w[idx][m], M["bras.L"], M[s])
        return Y

    def rigide(M, cote):
        Y = cc.appliquer(M["bras.L"], V0)
        for k, s in enumerate(SITES_B):
            m = (cote == 1) & (kb == k)
            if m.any():
                Y[m] = cc.appliquer(M[s], V0[m])
        return Y

    b = rap["bande"]
    lo, hi = np.array(b["lo_cm"]), np.array(b["hi_cm"])
    lam, phi, _sc, rho = cd.coordonnees(cc.appliquer(cc.inv(T_ref["avant_bras.L"]), V0), b["axe"])
    # contrôle de la carte : w recalculé = w du pilote
    w_re = cd.smoothstep((lam - cd.interp_angle(phi, lo)) / (cd.interp_angle(phi, hi) - cd.interp_angle(phi, lo)))
    out = {"w_recalcule_ecart_max": float(np.abs(w_re - w).max()), "libres": int(libre.sum()), "variantes": {}}
    print("écart w recalculé / pilote", out["w_recalcule_ecart_max"], flush=True)
    tw = w[T].mean(1)
    tkb = (kb[T].mean(1) > 0.5).astype(int)
    tsect = sect[T[:, 0]]
    ref = float(q_ref[DDL])
    for h in hs:
        t0 = time.perf_counter()
        rampe = None if h <= 0 else a1.rampe_bord(lam, phi, rho, lo, hi, c["volet"], libre, h)
        arap = a1.ARAP(V0, T, libre, kappa=None if rampe is None else rampe["kappa"])
        v = {"inverse_s": round(time.perf_counter() - t0, 1)}
        if rampe is not None:
            k = rampe["kappa"]
            v["rampe"] = {"sommets": int((k > 0).sum()), "kappa_ge_1": int((k >= 1).sum()),
                          "secteur_13": int(((k > 0) & (sect == 13)).sum()),
                          "delta_min_libres_cm": float(rampe["delta"][libre].min()),
                          "delta_mediane_libres_cm": float(np.median(rampe["delta"][libre]))}
        for sens, bout in (("flexion", 26), ("extension", 1)):
            X = V0.copy()
            Mp = Mq(ref)
            pas = 1 if bout > ref else -1
            res = []
            for ang in [ref] + list(range(int(ref) + pas if pas > 0 else int(np.ceil(ref)) - 1, bout + pas, pas)):
                M = Mq(ang)
                X = a1.transport(X, w, Mp, M, kb, SITES_B)
                fx = ~libre
                X[fx] = dqs(M, np.nonzero(fx)[0])
                cible = None if rampe is None else rigide(M, rampe["cote"])
                for _ in range(a1.ITER_MAX):
                    X = arap.pas_global(X, arap.rotations(X), cible)
                det = a1.det_triangles(X, V0, T, a1.rotations_dqs(tw, tkb, M, SITES_B))
                m13 = tsect == 13
                res.append({"angle": ang, "det_min": round(float(det.min()), 4),
                            "secteur": int(tsect[int(np.argmin(det))]),
                            "det_min_13": round(float(det[m13].min()), 4), "neg": int((det <= 0).sum()),
                            "neg_13": int((det[m13] <= 0).sum()),
                            "ecart_repos_max": float(np.linalg.norm(X - V0, axis=1).max()) if ang == ref else None})
                Mp = M
            v[sens] = res
            print(h, sens, [(r["angle"], r["det_min_13"], r["det_min"], r["secteur"]) for r in res], flush=True)
        out["variantes"][f"{h:g}"] = v
    f = Path(__file__).with_name("precontrole_numpy.json")
    f.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("écrit", f)


if __name__ == "__main__":
    main()
