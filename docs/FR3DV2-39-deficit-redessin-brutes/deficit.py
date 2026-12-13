"""FR3DV2-39 — déficit de place de la poche (secteurs 10 – 12) et de la marche Δr (4, 5, 13), puis deux options de
redessin chiffrées sur papier (sans Blender, rien n'est appliqué).

    python docs/FR3DV2-39-deficit-redessin-brutes/deficit.py <sortie.json>

Lit seulement des artefacts publiés sur `main` :
- docs/FR3DV2-39-chiffrage-architectures-brutes/chiffrage.json : bords de bande λ⁻ (`lo`) / λ⁺ (`hi`), distances bord à
  bord par ligne et par angle (−1° → 145°), rayons des bords à l'axe de charnière ω (→ Δr) ;
- fr3d/articulations/enveloppes.json : la carte publiée case par case (épaisseur disponible, r_in, cause de la limite).

Hypothèses reprises sans changement de la note hybride (commit 887f534, docs/FR3DV2-39-bord-lisse-hybride.md § 2.3 –
2.4) : jeux t / g / o des trois scénarios, n = 3 (dépôt) / 4 (impression, carbone), poche d'un seul côté, cote λ ramenée
sur l'axe du segment (t = 1 + λ / 26,233 au bras, t = λ / 22,77 à l'avant-bras).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[2]
L = {"bras.L": 26.233, "avant_bras.L": 22.77}
STATIONS = [round(-0.2 + 0.1 * i, 1) for i in range(15)]
PAS_SECTEUR = 22.5
TILT = 5.0
SCEN = {"depot": {"t": 0.10, "g": 0.03, "o": 0.10, "n": 3},
        "impression": {"t": 0.12, "g": 0.05, "n": 4},
        "carbone": {"t": 0.06, "g": 0.04, "n": 4}}
for s in SCEN.values():
    s.setdefault("o", s["g"] / math.tan(math.radians(TILT)))
    s["pile"] = s["n"] * s["t"] + (s["n"] + 1) * s["g"]
P_INSCRIT = 2.0                        # poche inscrite dans FR3DV2-24
PAS_PLI = 0.23                         # pas comprimé d'un pli, 2t + g (chiffrage b)
OUVERTURE_MAX = 0.9                    # flancs ouverts à 90 % au plus (chiffrage b)
ANGLE_OMEGA_AXE = 86.24995556537539    # chiffrage.json → charniere.angle_axe_avant_bras_deg


def t_de(seg, lam):
    return 1 + lam / L[seg] if seg == "bras.L" else lam / L[seg]


def lam_de(seg, t):
    return (t - 1) * L[seg] if seg == "bras.L" else t * L[seg]


class Carte:
    def __init__(self, env):
        self.seg = env["segments"]
        self.marge = {k: v.get("marge_cm") for k, v in self.seg.items()}

    def case(self, seg, ts, k):
        c = self.seg[seg]["carte"]
        i = STATIONS.index(round(ts, 1))
        return c["epaisseur_cm"][i][k], c["r_in_cm"][i][k], c["cause"][i][k]

    def r_out(self, seg, ts, k):
        """Rayon de la silhouette déduit, r_in + épaisseur + marge — seulement où la cause est la silhouette."""
        e, r, cause = self.case(seg, ts, k)
        if e is None or cause != "silhouette":
            return None
        return round(r + e + self.marge[seg], 3)

    def cellules(self, seg, k, t_a, t_b):
        """Découpe [t_a ; t_b] en cases de la station la plus proche. Une case n'est étendue au-delà de sa station que
        si la station voisine est publiée : au bout de la carte, ce qui dépasse est « hors carte »."""
        t_a, t_b = min(t_a, t_b), max(t_a, t_b)
        out, couvert = [], 0.0
        for ts in STATIONS:
            e, r, cause = self.case(seg, ts, k)
            lo_c, hi_c = ts - 0.05, ts + 0.05
            if e is not None:
                if ts - 0.1 < -0.25 or self.case(seg, round(ts - 0.1, 1), k)[0] is None:
                    lo_c = ts
                if ts + 0.1 > 1.25 or self.case(seg, round(ts + 0.1, 1), k)[0] is None:
                    hi_c = ts
            a, b = max(lo_c, t_a), min(hi_c, t_b)
            if b - a <= 1e-9:
                continue
            couvert += b - a
            out.append({"station_t": ts, "t": [round(a, 4), round(b, 4)],
                        "lambda": sorted([round(lam_de(seg, a), 3), round(lam_de(seg, b), 3)]),
                        "longueur_cm": round((b - a) * L[seg], 3), "epaisseur_cm": e, "r_in_cm": r, "cause": cause})
        # parts non couvertes par aucune case (entre une station publiée et une station « · »)
        trou = (t_b - t_a) - couvert
        if trou * L[seg] > 1e-3:
            out.append({"station_t": None, "t": None, "lambda": None, "longueur_cm": round(trou * L[seg], 3),
                        "epaisseur_cm": None, "r_in_cm": None, "cause": "hors carte"})
        return out

    def encadrement_min(self, seg, k, t_a, t_b):
        """Convention de la note hybride : min des stations de floor(t_a) à ceil(t_b) au pas 0,1."""
        lo_ = math.floor(round(min(t_a, t_b) * 10, 6)) / 10
        hi_ = math.ceil(round(max(t_a, t_b) * 10, 6)) / 10
        vals = []
        for ts in np.arange(lo_, hi_ + 1e-9, 0.1):
            ts = round(float(ts), 1)
            if ts in STATIONS:
                e = self.case(seg, ts, k)[0]
                if e is not None:
                    vals.append(e)
        return min(vals) if vals else None


def lignes(sect, k):
    ch = np.array(sect[str(k)]["corde_par_paire"])   # lignes x angles
    return ch.min(1), ch.max(1)


def p_requis(sect, k, sc):
    dmin, dmax = lignes(sect, k)
    n, o = sc["n"], sc["o"]
    return float(max(0.0, ((dmax + o) / n + o - dmin).max()))


def deficit_cote(carte, sect, k, seg, P, besoins):
    s = sect[str(k)]
    if seg == "bras.L":
        lam_a, lam_b = s["lo"] - P, s["lo"]
    else:
        lam_a, lam_b = s["hi"], s["hi"] + P
    ta, tb = t_de(seg, lam_a), t_de(seg, lam_b)
    cells = carte.cellules(seg, k, ta, tb)
    enc = carte.encadrement_min(seg, k, ta, tb)
    res = {"segment": seg, "lambda": [round(lam_a, 3), round(lam_b, 3)], "t": [round(ta, 4), round(tb, 4)],
           "cellules": cells, "encadrement_min_cm": enc, "besoins": {}}
    hors = sum(c["longueur_cm"] for c in cells if c["epaisseur_cm"] is None)
    for nom, need in besoins.items():
        par_case = [max(0.0, need - c["epaisseur_cm"]) for c in cells if c["epaisseur_cm"] is not None]
        court = [c for c in cells if c["epaisseur_cm"] is not None and need - c["epaisseur_cm"] > 1e-9]
        res["besoins"][nom] = {
            "profondeur_requise_cm": round(need, 4),
            "deficit_encadrement_cm": None if enc is None else round(max(0.0, need - enc), 4),
            "deficit_case_max_cm": round(max(par_case), 4) if par_case else None,
            "longueur_en_deficit_cm": round(sum(c["longueur_cm"] for c in court), 3),
            "lambda_en_deficit": [c["lambda"] for c in court],
            "causes_en_deficit": sorted({c["cause"] for c in court}),
            "longueur_hors_carte_cm": round(hors, 3)}
    # lecture croisée de la part hors carte dans la carte de l'autre segment (indicative)
    autre = "avant_bras.L" if seg == "bras.L" else "bras.L"
    croise = []
    lam_lo, lam_hi = min(lam_a, lam_b), max(lam_a, lam_b)
    # part hors carte au-delà du coude (λ = 0, bout de l'axe du bras / début de l'axe de l'avant-bras) : relue dans la
    # carte de l'autre segment
    if hors > 1e-3:
        la, lb = (max(lam_lo, 0.0), lam_hi) if seg == "bras.L" else (lam_lo, min(lam_hi, 0.0))
        if lb > la:
            croise = carte.cellules(autre, k, t_de(autre, la), t_de(autre, lb))
    res["lecture_croisee_hors_carte"] = {"segment": autre, "cellules": croise,
                                         "statut": "indicatif : épaisseur au-dessus de l'ossature de l'AUTRE segment, "
                                                   "à la pose de référence ; pas une mesure de la poche"}
    return res


def phi_centre(k):
    return k * PAS_SECTEUR


def angle_meridien_omega(phi_deg):
    """Angle entre le plan méridien φ et ω. Forme fermée : ω fait 86,25° avec l'axe de l'avant-bras et sa projection
    tombe dans le méridien des secteurs 4 / 12 (angle 0° publié) ; vérifiée contre les quatre valeurs de hybride.json."""
    return math.degrees(math.asin(min(1.0, math.sin(math.radians(ANGLE_OMEGA_AXE)) *
                                      abs(math.cos(math.radians(phi_deg))))))


def main():
    cible = Path(sys.argv[1])
    ch = json.loads((RACINE / "docs/FR3DV2-39-chiffrage-architectures-brutes/chiffrage.json").read_text("utf-8"))
    env = json.loads((RACINE / "fr3d/articulations/enveloppes.json").read_text("utf-8"))
    sect = ch["secteurs"]
    carte = Carte(env)
    out = {"scenarios": {k: {kk: round(vv, 4) for kk, vv in v.items()} for k, v in SCEN.items()},
           "poche_inscrite_cm": P_INSCRIT, "poche": {}, "marche": {}, "option_a": {}, "option_b": {},
           "controle": {}}

    # ---------------------------------------------------------------- 1. poche 10 – 12
    for k in (10, 11, 12):
        s = sect[str(k)]
        dr = abs(s["r_charniere_bord_avb"] - s["r_charniere_bord_bras"])
        dmin, dmax = lignes(sect, k)
        row = {"phi_deg": [phi_centre(k) - 11.25, phi_centre(k) + 11.25], "lo": s["lo"], "hi": s["hi"],
               "dr_cm": round(dr, 4), "d_min_pire": round(float(dmin.min()), 4), "d_max_pire": round(float(dmax.max()), 4),
               "P_requis": {n: round(p_requis(sect, k, sc), 4) for n, sc in SCEN.items()}, "cotes": {}}
        besoins = {}
        for n, sc in SCEN.items():
            besoins[f"{n}_pile"] = sc["pile"]
            besoins[f"{n}_pile+dr"] = sc["pile"] + dr
        for seg in ("bras.L", "avant_bras.L"):
            row["cotes"][seg] = {"P=2": deficit_cote(carte, sect, k, seg, P_INSCRIT, besoins),
                                 "P=requis_impression": deficit_cote(carte, sect, k, seg, row["P_requis"]["impression"],
                                                                     besoins),
                                 "P=requis_carbone": deficit_cote(carte, sect, k, seg, row["P_requis"]["carbone"],
                                                                  besoins)}
        out["poche"][str(k)] = row

    # ---------------------------------------------------------------- 1 bis. marche Δr 4, 5, 13
    for k in (4, 5, 13):
        s = sect[str(k)]
        dr = abs(s["r_charniere_bord_avb"] - s["r_charniere_bord_bras"])
        haut = "avant_bras.L" if s["r_charniere_bord_avb"] > s["r_charniere_bord_bras"] else "bras.L"
        besoins = {"dr_seul": dr}
        for n, sc in SCEN.items():
            besoins[f"{n}_pile+dr"] = sc["pile"] + dr
        out["marche"][str(k)] = {
            "phi_deg": [phi_centre(k) - 11.25, phi_centre(k) + 11.25], "lo": s["lo"], "hi": s["hi"],
            "r_bord_bras": round(s["r_charniere_bord_bras"], 4), "r_bord_avb": round(s["r_charniere_bord_avb"], 4),
            "dr_cm": round(dr, 4), "bord_le_plus_loin_de_omega": haut,
            "cotes": {seg: deficit_cote(carte, sect, k, seg, P_INSCRIT, besoins) for seg in ("bras.L", "avant_bras.L")}}

    # ---------------------------------------------------------------- 2a. élargir l'enveloppe
    for k in (10, 11, 12):
        phi = math.radians(phi_centre(k))
        a = {"composante_largeur_mediolaterale": round(abs(math.sin(phi)), 4),
             "composante_avant_arriere": round(abs(math.cos(phi)), 4), "cotes": {}}
        for seg in ("bras.L", "avant_bras.L"):
            d = out["poche"][str(k)]["cotes"][seg]["P=2"]
            cases = []
            for c in d["cellules"]:
                if c["epaisseur_cm"] is None:
                    continue
                ts = c["station_t"]
                voisins = {f"{v:+.1f}": carte.r_out(seg, round(ts + v, 1), k)
                           for v in (-0.2, -0.1, 0.1, 0.2) if -0.2 <= round(ts + v, 1) <= 1.2}
                cases.append({"station_t": ts, "lambda": c["lambda"], "longueur_cm": c["longueur_cm"],
                              "epaisseur_cm": c["epaisseur_cm"], "cause": c["cause"],
                              "r_silhouette_cm": carte.r_out(seg, ts, k), "r_silhouette_voisins_cm": voisins,
                              "ajout_requis_cm": {b: round(max(0.0, v["profondeur_requise_cm"] - c["epaisseur_cm"]), 4)
                                                  for b, v in d["besoins"].items()},
                              "elargir_agit": c["cause"] == "silhouette"})
            a["cotes"][seg] = cases
        out["option_a"][str(k)] = a
    # largeur du coude (médio-latérale) là où les deux côtés sont limités par la silhouette
    larg = {}
    for seg, ts in (("bras.L", 0.9), ("bras.L", 1.0), ("avant_bras.L", 0.2), ("avant_bras.L", 0.3),
                    ("avant_bras.L", 0.4)):
        rm, rl = carte.r_out(seg, ts, 4), carte.r_out(seg, ts, 12)
        larg[f"{seg} t={ts}"] = {"r_medial_s4": rm, "r_lateral_s12": rl,
                                 "largeur_cm": None if rm is None or rl is None else round(rm + rl, 3)}
    out["option_a_largeur_coude"] = larg

    # ---------------------------------------------------------------- 2b. soufflet prolongé
    for k in (10, 11, 12, 13):
        s = sect[str(k)]
        dmin, dmax = lignes(sect, k)
        mn, mx = float(dmin.min()), float(dmax.max())
        n_plis = int(math.floor(mn / PAS_PLI + 1e-9))
        prof = mx / (2 * OUVERTURE_MAX * n_plis) if n_plis else None
        sous_bande = {}
        for seg in ("bras.L", "avant_bras.L"):
            cells = carte.cellules(seg, k, t_de(seg, s["lo"]), t_de(seg, s["hi"]))
            vals = [c["epaisseur_cm"] for c in cells if c["epaisseur_cm"] is not None]
            sous_bande[seg] = {"cellules": cells, "min_cm": min(vals) if vals else None}
        pub = [v["min_cm"] for v in sous_bande.values() if v["min_cm"] is not None]
        creux = max(pub) if pub else None    # le meilleur des deux lectures (la plus favorable au soufflet)
        corde = s["corde"]
        out["option_b"][str(k)] = {
            "d_min_pire": round(mn, 4), "d_max_pire": round(mx, 4), "angle_min": corde["th_min"],
            "angle_max": corde["th_max"], "compression": round(1 - mn / mx, 4), "n_plis": n_plis,
            "profondeur_pli_cm": None if prof is None else round(prof, 4),
            "longueur_developpee_cm": None if prof is None else round(2 * prof * n_plis, 4),
            "bande_lambda": [s["lo"], s["hi"]], "epaisseur_sous_bande": sous_bande,
            "epaisseur_sous_bande_retenue_cm": creux,
            "deficit_profondeur_cm": None if prof is None or creux is None else round(max(0.0, prof - creux), 4)}
    front = {}
    for nom, phi in (("3|4", 3.5), ("13|14", 13.5), ("4", 4.0), ("12", 12.0), ("0", 0.0), ("8", 8.0),
                     ("9|10", 9.5), ("12|13", 12.5)):
        front[nom] = round(angle_meridien_omega(phi * PAS_SECTEUR), 2)
    out["option_b_meridiens_contre_omega_deg"] = front

    # ---------------------------------------------------------------- contrôles de cohérence
    publies = {"3|4": 11.23, "13|14": 33.67, "4": 0.0, "12": 0.0, "0": 86.25, "8": 86.25}
    out["controle"]["meridiens_vs_hybride_json"] = {k: [front[k], v] for k, v in publies.items()}
    pub_P = {"10": (1.5842, 1.4414), "11": (1.7627, 1.6198), "12": (1.6419, 1.499)}    # hybride.json, n = 4
    out["controle"]["P_requis_vs_hybride_json"] = {
        k: [[out["poche"][k]["P_requis"]["impression"], out["poche"][k]["P_requis"]["carbone"]], list(v)]
        for k, v in pub_P.items()}
    pub_enc = {("10", "bras.L"): 0.95, ("10", "avant_bras.L"): 0.0, ("11", "bras.L"): 1.95,
               ("11", "avant_bras.L"): 2.8, ("12", "bras.L"): 2.9, ("12", "avant_bras.L"): 0.9}
    out["controle"]["encadrement_vs_hybride_json"] = {
        f"{k}/{seg}": [out["poche"][k]["cotes"][seg]["P=2"]["encadrement_min_cm"], v] for (k, seg), v in pub_enc.items()}
    ok = (all(abs(a - b) < 0.01 for a, b in out["controle"]["meridiens_vs_hybride_json"].values())
          and all(abs(a[0] - b[0]) < 1e-3 and abs(a[1] - b[1]) < 1e-3
                  for a, b in out["controle"]["P_requis_vs_hybride_json"].values())
          and all(a == b for a, b in out["controle"]["encadrement_vs_hybride_json"].values()))
    out["controle"]["tout_concorde"] = ok
    cible.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("écrit", cible, "— contrôles :", "OK" if ok else "ÉCART")


if __name__ == "__main__":
    main()
