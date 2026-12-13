"""FR3DV2-39 — combinaison hybride sur papier : soufflet au pli antérieur + lames avec poche ailleurs (sans Blender).

    python docs/FR3DV2-39-bord-lisse-brutes/hybride.py <dossier des preps du pilote> <sortie.json>

Lit, sans rien écrire ailleurs que <sortie.json> :
- docs/FR3DV2-39-chiffrage-architectures-brutes/chiffrage.json (distances bord à bord par ligne et par angle, −1° à
  145°, rayons à l'axe de charnière) — les mesures du chiffrage, reprises telles quelles ;
- fr3d/articulations/epaisseurs_vue.md (épaisseur disponible au-dessus de l'ossature, marge déduite) ;
- les preps du pilote (peau rigide au repos, poids, secteurs) et la cinématique publiée, pour trois mesures neuves :
  la distance bord à bord SUR la frontière soufflet / lames (φ = 78,75° et 303,75°), le secteur 3 (non échantillonné
  au chiffrage), et le creux du pli recalculé (deux chiffres cohabitent).
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

from fr3d.checks import chair_coude as cc  # noqa: E402
from fr3d.checks import chair_deformable as cd  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402

DDL = "B3.L.flexion"
SITES = ("bras.L", "avant_bras.L", "radius.L")
THETAS = np.arange(-1.0, 145.01, 1.0)
SOUFFLET = (14, 15, 0, 1, 2, 3)        # pli antérieur (cd.SECTEURS_PLI)
LAMES = tuple(range(4, 14))             # secteurs 4 à 13
L_BRAS, L_AVB = 26.233, 22.77           # longueurs d'axe publiées (epaisseurs_vue.md)
TILT_MAX_DEG = 5.0                      # basculement admis d'une lame dans son jeu : o ≥ g / tan 5°
SCENARIOS = {
    # t : paroi de lame ; g : jeu entre deux lames (et lame / paroi de poche) ; o : recouvrement minimal par jonction
    "depot (chiffrage)": {"t": 0.10, "g": 0.03, "o": 0.10, "source": "valeurs du dépôt (charniere_compacte, "
                          "jeu_minimal_cm) reprises au chiffrage"},
    "impression FDM": {"t": 0.12, "g": 0.05, "source": "hypothèse d'usage, non mesurée : 3 périmètres de 0,4 mm ; "
                       "jeu de glissement de pièces imprimées séparément 0,4 – 0,5 mm, pris au haut"},
    "carbone": {"t": 0.06, "g": 0.04, "source": "hypothèse d'usage, non mesurée : plaque moulée 0,6 mm ; jeu 0,4 mm "
                "(tolérance d'épaisseur des deux faces + défaut de forme d'une coque moulée)"},
}
for s in SCENARIOS.values():
    s.setdefault("o", s["g"] / math.tan(math.radians(TILT_MAX_DEG)))


def table_epaisseurs():
    """{segment: {t: [16 valeurs ou None]}} depuis la vue générée."""
    txt = (RACINE / "fr3d/articulations/epaisseurs_vue.md").read_text(encoding="utf-8")
    out = {}
    for seg in ("avant_bras.L", "bras.L"):
        bloc = txt.split(f"## {seg}\n", 1)[1].split("\n## ", 1)[0]
        rows = {}
        for ligne in bloc.splitlines():
            m = re.match(r"\| (-?\d\.\d) \|(.*)\|$", ligne)
            if m:
                rows[float(m.group(1))] = [None if v.strip() == "·" else float(v) for v in m.group(2).split("|")]
        out[seg] = rows
    return out


def epaisseur_intervalle(rows, k, t_a, t_b):
    """Épaisseur disponible sur [t_a ; t_b] au secteur k : le MIN des lignes de la table qui encadrent l'intervalle
    (de floor à ceil au pas 0,1 — pas d'interpolation en faveur de l'architecture). -> (min publié, lignes, part hors
    table)."""
    lo_, hi_ = math.floor(round(min(t_a, t_b) * 10, 6)) / 10, math.ceil(round(max(t_a, t_b) * 10, 6)) / 10
    ts = [round(x, 1) for x in np.arange(lo_, hi_ + 1e-9, 0.1)]
    vals = {t: rows.get(t, [None] * 16)[k] for t in ts}
    pub = [v for v in vals.values() if v is not None]
    return (min(pub) if pub else None), vals, [t for t, v in vals.items() if v is None]


def paper(ch_json):
    sect = ch_json["secteurs"]
    ep = table_epaisseurs()
    out = {"scenarios": {k: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items()}
                         for k, v in SCENARIOS.items()}, "lames": {}}
    for nom, sc in SCENARIOS.items():
        t, g, o = sc["t"], sc["g"], sc["o"]
        par = {}
        for k in LAMES:
            s = sect[str(k)]
            ch = np.array(s["corde_par_paire"])           # lignes x angles
            dmin, dmax = ch.min(1), ch.max(1)
            row = {"dmin_pire": float(dmin.min()), "dmax_pire": float(dmax.max()),
                   "dr_cm": abs(s["r_charniere_bord_avb"] - s["r_charniere_bord_bras"])}
            for P in (0.0, 1.0, 2.0, 3.0):                # poche d'un seul côté, longueur P (2p du chiffrage)
                need = np.where(dmin + P > o, (dmax + o) / np.maximum(dmin + P - o, 1e-9), np.inf)
                row[f"n_P{P:g}"] = int(math.ceil(need.max())) if np.isfinite(need.max()) else None
            for n in (3, 4, 5, 6, 8):                     # poche nécessaire à n donné : P ≥ (dmax + o)/n + o − dmin
                row[f"P_requis_n{n}"] = round(float(max(0.0, ((dmax + o) / n + o - dmin).max())), 4)
            par[str(k)] = row
        n_anneau = max(par[str(k)]["n_P2"] for k in LAMES)
        pile = n_anneau * t + (n_anneau + 1) * g
        for k in LAMES:
            row = par[str(k)]
            s = sect[str(k)]
            # poche de 2 cm sous la coque du bras : λ ∈ [λ⁻ − 2 ; λ⁻] -> t_bras ≈ 1 + λ / L_bras (axe de l'avant-bras
            # à 15° de celui du bras : projection approchée, dite) ; sous la coque de l'avant-bras : λ ∈ [λ⁺ ; λ⁺ + 2]
            lo_, hi_ = s["lo"], s["hi"]
            eb, vb, hb = epaisseur_intervalle(ep["bras.L"], k, 1 + (lo_ - 2) / L_BRAS, 1 + lo_ / L_BRAS)
            ea, va, ha = epaisseur_intervalle(ep["avant_bras.L"], k, hi_ / L_AVB, (hi_ + 2) / L_AVB)
            row.update({"pile_cm": round(pile, 4), "pile_plus_dr_cm": round(pile + row["dr_cm"], 4),
                        "poche_bras": {"t": [round(1 + (lo_ - 2) / L_BRAS, 3), round(1 + lo_ / L_BRAS, 3)],
                                       "epaisseur_min_publiee": eb, "lignes": {str(a): b for a, b in vb.items()},
                                       "lignes_hors_table": hb},
                        "poche_avant_bras": {"t": [round(hi_ / L_AVB, 3), round((hi_ + 2) / L_AVB, 3)],
                                             "epaisseur_min_publiee": ea, "lignes": {str(a): b for a, b in va.items()},
                                             "lignes_hors_table": ha}})
            for cote, e in (("bras", eb), ("avant_bras", ea)):
                row[f"rentre_{cote}"] = None if e is None else bool(e >= pile)
                row[f"rentre_{cote}_avec_dr"] = None if e is None else bool(e >= pile + row["dr_cm"])
            # recouvrement au repos par jonction (secteurs 10 – 12, A1) : s⁺/(n + 1) + o
        # si la poche ne rentre pas : P = 0 ; la plage d'angles autour de la référence (17°) où n_anneau lames sans
        # poche couvrent encore le secteur (n·(min d − o) ≥ max d + o, min d > o, sur toutes les lignes)
        TH = np.arange(-1.0, 145.01, 1.0)
        jr = int(np.where(TH == 17.0)[0][0])
        for k in LAMES:
            ch = np.array(sect[str(k)]["corde_par_paire"])

            def ok(a, b_):
                sub = ch[:, a:b_ + 1]
                mn, mx = sub.min(1), sub.max(1)
                return bool(np.all(mn > o) and np.all(n_anneau * (mn - o) >= mx + o))
            if not ok(jr, jr):
                par[str(k)]["sans_poche_couvert"] = None
                continue
            hi_j = jr
            while hi_j + 1 < len(TH) and ok(jr, hi_j + 1):
                hi_j += 1
            lo_j = jr
            while lo_j - 1 >= 0 and ok(lo_j - 1, hi_j):
                lo_j -= 1
            par[str(k)]["sans_poche_couvert"] = [float(TH[lo_j]), float(TH[hi_j])]
        rec = {}
        for k, sp_ in (("10", 1.658), ("11", 0.772), ("12", 0.278)):
            rec[k] = round(sp_ / (n_anneau + 1) + o, 4)
        out["lames"][nom] = {"n_anneau_P2": n_anneau, "pile_cm": round(pile, 4), "par_secteur": par,
                             "recouvrement_repos_par_jonction_cm": rec}
    return out


# ------------------------------------------------------------------------------------------------ géométrie
def geometrie(sortie: Path):
    prep = json.loads((sortie / "prep.json").read_text(encoding="utf-8"))
    rap = json.loads((sortie / "deformable.json").read_text(encoding="utf-8"))
    D = np.load(sortie / "deformable.npz")
    X0, w, kb = D["peau_X"], D["peau_w"], D["peau_kb"]
    b = rap["bande"]
    lo, hi = np.array(b["lo_cm"]), np.array(b["hi_cm"])
    cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
    q_ref = prep["q_ref"]
    T_ref = {s: np.array(cin.monde(s, q_ref), float) for s in SITES}
    lam, phi, sect, rho = cd.coordonnees(cc.appliquer(cc.inv(T_ref["avant_bras.L"]), X0), b["axe"])
    phid = np.degrees(phi)
    site = np.full(len(X0), -1)
    site[w <= 0.0] = 0
    site[w >= 1.0] = 1 + kb[w >= 1.0]
    lam_lo, lam_hi = cd.interp_angle(phi, lo), cd.interp_angle(phi, hi)

    def Ms(th):
        q = dict(q_ref)
        q[DDL] = float(th)
        return [np.array(cin.monde(s, q), float) @ cc.inv(T_ref[s]) for s in SITES]
    MS = {float(t): Ms(t) for t in THETAS}

    def pose(idx, th):
        out = np.empty((len(idx), 3))
        for s in range(3):
            m = site[idx] == s
            if m.any():
                out[m] = cc.appliquer(MS[float(th)][s], X0[idx[m]])
        return out

    def paires(phi_c, demi, tol):
        dp = (phid - phi_c + 180) % 360 - 180
        dans = np.abs(dp) <= demi
        A = np.where(dans & (site == 0) & (np.abs(lam - lam_lo) <= tol))[0]
        B = np.where(dans & (site >= 1) & (np.abs(lam - lam_hi) <= tol))[0]
        if not len(A) or not len(B):
            return None, dp
        # une ligne par case de 0,5° : le sommet le plus extérieur
        def ext(I):
            cases = np.round(dp[I] / 0.5).astype(int)
            return np.array([I[cases == c][np.argmax(rho[I[cases == c]])] for c in np.unique(cases)])
        A, B = ext(A), ext(B)
        return np.array([(i, B[np.argmin(np.abs(dp[B] - dp[i]))]) for i in A]), dp

    def mesure(phi_c, demi=2.0, tol=0.3):
        pr, dp = paires(phi_c, demi, tol)
        if pr is None:
            return None
        ch = np.array([np.linalg.norm(pose(pr[:, 1], th) - X0[pr[:, 0]], axis=1) for th in THETAS])   # angles x lignes
        med = np.median(ch, 1)
        return {"phi_deg": phi_c, "demi_fenetre_deg": demi, "tol_cm": tol, "lignes": int(len(pr)),
                "lambda_bras": [round(float(x), 3) for x in lam[pr[:, 0]]],
                "lambda_avant_bras": [round(float(x), 3) for x in lam[pr[:, 1]]],
                "d_m1": round(float(med[0]), 3), "d_ref": round(float(med[THETAS == 17.0][0]), 3),
                "d_145": round(float(med[-1]), 3), "d_min": round(float(ch.min()), 3),
                "th_min": float(THETAS[int(np.argmin(ch.min(1)))]), "d_max": round(float(ch.max()), 3),
                "th_max": float(THETAS[int(np.argmax(ch.max(1)))]),
                "max_sur_min_pire_ligne": round(float((ch.max(0) / ch.min(0)).max()), 3),
                "d_par_10deg": {f"{t:g}": round(float(med[THETAS == t][0]), 3) for t in
                                (-1.0, 9.0, 17.0, 29.0, 39.0, 49.0, 59.0, 69.0, 79.0, 89.0, 99.0, 109.0, 119.0, 129.0,
                                 139.0, 145.0)}}

    out = {"frontiere": {}, "secteur_3": None, "creux_du_pli": {}, "meridien_contre_axe": {}}
    pas = 360 / cd.N_SECTEURS
    # le plan méridien de la frontière (contient l'axe de l'avant-bras et la direction φ_f) : quel angle avec l'axe de
    # charnière ω ? 0° : ω est dans le plan (une lame qui tourne autour de ω en sort) ; 90° : plan ⟂ ω (une lame qui
    # tourne autour de ω y reste)
    ch_json = json.loads((RACINE / "docs/FR3DV2-39-chiffrage-architectures-brutes/chiffrage.json")
                         .read_text(encoding="utf-8"))
    om = np.array(ch_json["charniere"]["omega"])
    _P0, u, _L, e1, e2 = cd.repere(b["axe"])
    Rw = T_ref["avant_bras.L"][:3, :3]
    for nom, phi_f in (("3|4", 3.5 * pas), ("13|14", 13.5 * pas), ("4 (centre)", 4 * pas), ("12 (centre)", 12 * pas),
                       ("0 (centre)", 0.0), ("8 (centre)", 8 * pas)):
        f = math.radians(phi_f)
        nrm = Rw @ np.cross(u, math.cos(f) * e1 + math.sin(f) * e2)
        nrm /= np.linalg.norm(nrm)
        out["meridien_contre_axe"][nom] = round(math.degrees(math.asin(min(1.0, abs(float(nrm @ om))))), 2)
    for nom, phi_f in (("3|4 (médial)", 3.5 * pas), ("13|14 (latéral-avant)", 13.5 * pas)):
        r = {"sur_la_frontiere": mesure(phi_f, 2.0, 0.3)}
        for dphi in (-5.625, 5.625):
            r[f"a_{dphi:+g}deg"] = mesure(phi_f + dphi, 2.0, 0.3)
        if r["sur_la_frontiere"] is None:
            r["sur_la_frontiere_tol_0.6"] = mesure(phi_f, 2.8, 0.6)
        out["frontiere"][nom] = r
    # secteur 3 : au chiffrage, aucun sommet rigide à λ⁻ = −12,67 ± 0,6 dans le cœur ; ici la limite interpolée en φ
    for demi, tol in ((5.625, 0.3), (5.625, 0.6), (11.25, 0.6)):
        m = mesure(3 * pas, demi, tol)
        if m is not None:
            out["secteur_3"] = m
            break
    # creux du pli : plus courte distance entre peau rigide du bras et peau rigide posée de l'avant-bras, secteurs du
    # pli ; (i) comme le script du chiffrage (toute la peau rigide du bras au-dessus de λ⁻min − 1), (ii) restreinte aux
    # bords de coque (|λ − λ±(φ)| ≤ 1 cm)
    ant = np.isin(sect, SOUFFLET)
    iA = np.where(ant & (site == 0) & (lam > lo.min() - 1))[0]
    iB = np.where(ant & (site >= 1))[0]
    iA2 = iA[np.abs(lam[iA] - lam_lo[iA]) <= 1.0]
    iB2 = iB[np.abs(lam[iB] - lam_hi[iB]) <= 1.0]
    for th in (120.0, 130.0, 135.0, 140.0, 145.0):
        r = {}
        for cle, (A, B) in (("toute_la_peau_rigide", (iA, iB)), ("bords_de_coque_1cm", (iA2, iB2))):
            xb = pose(B, th)
            best = (np.inf, -1, -1)
            for s0 in range(0, len(A), 2000):
                xa = X0[A[s0:s0 + 2000]]
                d2 = ((xa[:, None, :] - xb[None, :, :]) ** 2).sum(-1)
                i, j = np.unravel_index(int(np.argmin(d2)), d2.shape)
                if d2[i, j] < best[0] ** 2:
                    best = (float(np.sqrt(d2[i, j])), A[s0 + i], B[j])
            d, ia, ib = best
            r[cle] = {"d_cm": round(d, 4), "secteur_bras": int(sect[ia]), "lambda_bras": round(float(lam[ia]), 2),
                      "secteur_avant_bras": int(sect[ib]), "lambda_avant_bras": round(float(lam[ib]), 2)}
        out["creux_du_pli"][f"{th:g}"] = r
    return out


def main():
    sortie, cible = Path(sys.argv[1]), Path(sys.argv[2])
    ch_json = json.loads((RACINE / "docs/FR3DV2-39-chiffrage-architectures-brutes/chiffrage.json")
                         .read_text(encoding="utf-8"))
    res = {"papier": paper(ch_json), "geometrie": geometrie(sortie)}
    cible.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("écrit", cible)


if __name__ == "__main__":
    main()
