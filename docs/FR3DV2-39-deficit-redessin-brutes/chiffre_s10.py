"""FR3DV2-39 — how much would the forearm envelope need locally at sector 10 to host the 2 cm pocket, without touching
bras.L. Paper computation, read-only, no Blender, nothing applied.

    python docs/FR3DV2-39-deficit-redessin-brutes/chiffre_s10.py docs/FR3DV2-39-deficit-redessin-brutes/chiffre_s10.json

Reads only:
- fr3d/articulations/enveloppes.json (published map: thickness, r_in, limiting cause, margin);
- docs/FR3DV2-39-deficit-redessin-brutes/deficit.json (pocket position and required depths, same branch).

Per map cell along the ray of sector 10 from the forearm axis:
- r_obstacle = r_in + thickness + margin : radius where the limiting cause starts;
- r_needed   = r_in + required depth + margin : radius the pocket wall would have to reach;
- deficit    = r_needed - r_obstacle (= required depth - thickness).
If the cause is the silhouette, pushing the forearm silhouette out by `deficit` adds the room. If the cause is another
segment (bras.L), the room between r_obstacle and r_needed belongs to that segment's envelope: moving the forearm
silhouette adds nothing, the deficit can only be taken from bras.L.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
K = 10
STATIONS = [round(-0.2 + 0.1 * i, 1) for i in range(15)]


def main():
    out_path = Path(sys.argv[1])
    env = json.loads((ROOT / "fr3d/articulations/enveloppes.json").read_text("utf-8"))
    dfc = json.loads((ROOT / "docs/FR3DV2-39-deficit-redessin-brutes/deficit.json").read_text("utf-8"))
    seg = env["segments"]["avant_bras.L"]
    carte, marge = seg["carte"], seg["marge_cm"]
    arm = env["segments"]["bras.L"]
    side = dfc["poche"][str(K)]["cotes"]["avant_bras.L"]["P=2"]
    needs = {n: v["profondeur_requise_cm"] for n, v in side["besoins"].items()}

    def cell(s, ts):
        i = STATIONS.index(round(ts, 1))
        c = s["carte"]
        return c["epaisseur_cm"][i][K], c["r_in_cm"][i][K], c["cause"][i][K]

    def r_sil(s, ts):
        e, r, cause = cell(s, ts)
        return None if e is None or cause != "silhouette" else round(r + e + s["marge_cm"], 3)

    cells = []
    for c in side["cellules"]:
        e, r, cause = cell(seg, c["station_t"])
        assert (e, r, cause) == (c["epaisseur_cm"], c["r_in_cm"], c["cause"]), "deficit.json and enveloppes.json differ"
        r_obs = round(r + e + marge, 4)
        per = {}
        for n, need in needs.items():
            d = max(0.0, need - e)
            per[n] = {"required_depth_cm": need, "deficit_cm": round(d, 4), "r_needed_cm": round(r + need + marge, 4),
                      "silhouette_push_that_helps_cm": (round(d, 4) if cause == "silhouette" else 0.0),
                      "taken_from_bras_L_cm": (round(d, 4) if cause == "bras.L" else 0.0)}
        ds = [v["deficit_cm"] for v in per.values()]
        cells.append({"station_t": c["station_t"], "lambda": c["lambda"], "length_cm": c["longueur_cm"],
                      "thickness_cm": e, "r_in_cm": r, "cause": cause, "r_obstacle_cm": r_obs,
                      "deficit_min_cm": min(ds), "deficit_max_cm": max(ds), "per_scenario": per})

    enc = side["encadrement_min_cm"]
    enc_d = {n: round(max(0.0, need - enc), 4) for n, need in needs.items()}

    # published silhouette radii next to the pocket (the forearm map does not publish the silhouette at t 0.0 / 0.1,
    # sector 10, because the cause there is bras.L)
    neigh = {"avant_bras.L t=0.2 s10": r_sil(seg, 0.2), "avant_bras.L t=0.3 s10": r_sil(seg, 0.3),
             "bras.L t=1.0 s10": r_sil(arm, 1.0), "bras.L t=0.9 s10": r_sil(arm, 0.9)}
    r_needed_max = max(v["r_needed_cm"] for c in cells for v in c["per_scenario"].values())
    below_all = all(v is not None and r_needed_max < v for v in neigh.values())

    res = {"sector": K, "phi_deg": [K * 22.5 - 11.25, K * 22.5 + 11.25],
           "pocket_lambda": side["lambda"], "pocket_t": side["t"], "margin_cm": marge,
           "required_depth_cm": needs, "cells": cells,
           "reading_cell_by_cell": {"deficit_min_cm": min(c["deficit_min_cm"] for c in cells),
                                    "deficit_max_cm": max(c["deficit_max_cm"] for c in cells)},
           "reading_bracketing": {"min_thickness_cm": enc, "deficit_cm": enc_d,
                                  "deficit_min_cm": min(enc_d.values()), "deficit_max_cm": max(enc_d.values()),
                                  "length_cm": 2.0},
           "causes": sorted({c["cause"] for c in cells}),
           "silhouette_push_that_helps_cm": max(v["silhouette_push_that_helps_cm"] for c in cells
                                                for v in c["per_scenario"].values()),
           "neighbour_silhouette_radii_cm": neigh, "r_needed_max_cm": r_needed_max,
           "r_needed_below_all_neighbour_silhouettes": below_all,
           "mediolateral_component": round(abs(math.sin(math.radians(K * 22.5))), 4),
           "elbow_width_cm": dfc["option_a_largeur_coude"]["bras.L t=1.0"]["largeur_cm"]}
    ok = (res["silhouette_push_that_helps_cm"] == 0.0 and res["causes"] == ["bras.L"]
          and abs(res["reading_bracketing"]["deficit_max_cm"] - 1.0989) < 1e-3
          and abs(res["reading_bracketing"]["deficit_min_cm"] - 0.42) < 1e-3)
    res["check_matches_deficit_note"] = ok
    out_path.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("written", out_path, "- check:", "OK" if ok else "MISMATCH")
    for c in cells:
        print(f"t {c['station_t']}: lambda {c['lambda']} ({c['length_cm']} cm) e {c['thickness_cm']} cause {c['cause']}"
              f" r_obs {c['r_obstacle_cm']} deficit {c['deficit_min_cm']}-{c['deficit_max_cm']}")
    print("bracketing deficit", res["reading_bracketing"]["deficit_min_cm"], "-", res["reading_bracketing"]["deficit_max_cm"])
    print("silhouette push that helps", res["silhouette_push_that_helps_cm"], "; r_needed_max", r_needed_max,
          "; neighbours", neigh, "; below all", below_all)


if __name__ == "__main__":
    main()
