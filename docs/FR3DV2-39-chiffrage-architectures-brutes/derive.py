"""Derived paper numbers from chiffrage.json (no geometry here, only arithmetic on measured edge distances)."""
import json, math, sys
import numpy as np

r = json.load(open(sys.argv[1], encoding="utf-8"))
TH = np.arange(-1.0, 145.01, 1.0)
REF = r["REF"]
# fr3d/articulations/epaisseurs_vue.md (generated from enveloppes.json): available thickness above the bone, margin deducted
AVB_T01 = [0.00, 0.00, 0.00, 0.10, 0.30, 0.45, 0.55, 1.00, 1.55, 0.65, 0.40, 0.25, 0.15, 0.05, 0.00, 0.00]
BRAS_T10 = [0.00, 0.00, 0.45, 0.40, 0.40, 0.25, 0.05, 0.00, 0.00, 0.00, 0.95, 1.95, 2.90, 2.55, 1.20, 0.00]
T_LAME, JEU = 0.10, 0.03   # repo: charniere_compacte paroi 0.1 cm ; jeu_minimal_cm 0.03

print("=== a. lames: n >= (dmax + o) / (Lmax - o), Lmax = dmin + 2p (p = tuck under each shell) ; worst pair, -1..145")
out = {"a": {}, "b": {}, "c": {}}
for k, s in r["secteurs"].items():
    if s.get("vide"):
        print(k, "vide"); continue
    ch = np.array(s["corde_par_paire"])  # pairs x thetas
    dmin_p, dmax_p = ch.min(1), ch.max(1)
    rowd = {"dmin": float(dmin_p.min()), "dmax": float(dmax_p.max()), "W": s["W"],
            "dr_charniere": abs(s["r_charniere_bord_avb"] - s["r_charniere_bord_bras"])}
    for o in (0.1, 0.2):
        for p in (0.0, 1.0, 2.0):
            Lmax = dmin_p + 2 * p
            need = np.where(Lmax > o, (dmax_p + o) / np.maximum(Lmax - o, 1e-9), np.inf)
            n = math.ceil(need.max()) if np.isfinite(need.max()) else None
            rowd[f"n_o{o}_p{p}"] = n
    e_cons = min(AVB_T01[int(k)], BRAS_T10[int(k)]); e_opt = max(AVB_T01[int(k)], BRAS_T10[int(k)])
    rowd["e_dispo_cons"], rowd["e_dispo_opt"] = e_cons, e_opt
    n_max = int(math.floor((e_opt + JEU) / (T_LAME + JEU)))
    rowd["n_max_epaisseur_opt"] = n_max
    rowd["n_max_epaisseur_cons"] = int(math.floor((e_cons + JEU) / (T_LAME + JEU)))
    # reachable flexion from -1 with n_max lames, o = 0.1, no tuck
    th_ok = None
    if n_max >= 1:
        for j in range(len(TH)):
            sub = ch[:, : j + 1]
            ok = np.all(n_max * (sub.min(1) - 0.1) >= sub.max(1) + 0.1)
            if ok:
                th_ok = float(TH[j])
            else:
                break
    rowd["theta_max_n_max_o0.1"] = th_ok
    # same but only from the reference (ignoring extension) to see the flexion limit
    jr = int(np.where(TH == REF)[0][0]); th_f = None
    if n_max >= 1:
        for j in range(jr, len(TH)):
            sub = ch[:, jr: j + 1]
            if np.all(n_max * (sub.min(1) - 0.1) >= sub.max(1) + 0.1):
                th_f = float(TH[j])
            else:
                break
    rowd["theta_max_depuis_ref"] = th_f
    out["a"][k] = rowd
    print(k, {kk: (round(v, 2) if isinstance(v, float) else v) for kk, v in rowd.items()})

print("=== b. anterior bellows (chord between shell edges)")
for k in ("14", "15", "0", "1", "2", "3"):
    s = r["secteurs"].get(k, {})
    if s.get("vide"):
        print(k, "vide"); continue
    ch = np.array(s["corde_par_paire"])
    Lmax, Lmin = ch.max(), ch.min()
    Lm1, L145 = np.median(ch[:, 0]), np.median(ch[:, -1])
    comp = 1 - Lmin / Lmax
    # pleat design: wall t=0.1, compressed pitch >= 2t + jeu ; extended flank opening <= 0.9 * 2h
    pc = 2 * T_LAME + JEU
    n = int(Lmin // pc)
    h = Lmax / n / (2 * 0.9) if n else None
    out["b"][k] = dict(Lmax=float(Lmax), Lmin=float(Lmin), L_m1=float(Lm1), L_145=float(L145), compression=float(comp),
                       n_plis_max=n, profondeur_pli_min=h, e_dispo=[AVB_T01[int(k)], BRAS_T10[int(k)]])
    print(k, {kk: (round(v, 3) if isinstance(v, float) else v) for kk, v in out["b"][k].items()})
print("crease gap rigid skin", r["b_pli_ecart_min_peau_rigide_cm"], r["b_effectifs"])

print("=== c. forearm edge moved distally (arm edge fixed), -1..135, pre-tensioned skin ratio max/min")
pl = r["plafonds"][1]
for k, rows in r["c_deplacement"].items():
    if not rows:
        print(k, "no rows"); continue
    first = rows[0]
    best_in = min((x for x in rows if x["lam_b"] <= pl), key=lambda x: x["ratio_pire"], default=None)
    best_all = min(rows, key=lambda x: x["ratio_pire"])
    need = {}
    for eps in (0.5, 1.0):
        cand = [x for x in rows if x["ratio_pire"] <= 1 + eps]
        need[eps] = (cand[0]["lam_b"], cand[0]["r_charniere"]) if cand else None
    thmax = {}
    for eps in ("0.5", "1.0"):
        v = [(x["theta_max_eps"][eps] or -99, x["lam_b"]) for x in rows if x["lam_b"] <= pl]
        thmax[eps] = max(v) if v else None
    out["c"][k] = dict(hi=first["lam_b"], ratio_actuel=first["ratio_pire"], best_dans_plafond=(best_in["lam_b"], best_in["ratio_pire"]) if best_in else None,
                       best_partout=(best_all["lam_b"], best_all["ratio_pire"]), lam_pour_eps=need, theta_max_dans_plafond=thmax,
                       r_charniere_actuel=first["r_charniere"])
    print(k, out["c"][k])
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), indent=1)
