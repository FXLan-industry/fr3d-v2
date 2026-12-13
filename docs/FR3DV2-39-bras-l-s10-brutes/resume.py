"""FR3DV2-39 — short summary of mesure_s10.json (and pieces_s10.json if present). python resume.py <out dir>"""
import json
import sys
from collections import Counter
from pathlib import Path

o = Path(sys.argv[1])
m = json.loads((o / "mesure_s10.json").read_text("utf-8"))
print("reproduction max gap", m["reproduction"]["ecart_max_cm_hors_prudence"])
for n, s in m["scenarios"].items():
    e = s["empreinte"]
    rows = [r for r in e["rayons"] if not r.get("hors_ossature")]
    print(f"== {n} [{s['forme']}] need {s['profondeur_requise_cm']} R* {s['R_star_cm']} rays {len(e['rayons'])} "
          f"(hors ossature {e['rayons_hors_ossature']})")
    print("   before", e["place_avant_cm"], "after", e["place_apres_cm"], "| deficit before", e["deficit_avant_cm"],
          "residual", e["deficit_residuel_cm"], "| lodged", e["rayons_loges"], "not", e["rayons_non_loges"])
    print("   causes after (not lodged)", Counter(r["cause_apres"] for r in rows if r["apres_cm"] + 1e-9 < s["profondeur_requise_cm"]))
    # lodged footprint by lambda
    lam = sorted({r["lambda"] for r in rows})
    ok_l = [l for l in lam if all(r["apres_cm"] + 1e-9 >= s["profondeur_requise_cm"] for r in rows if r["lambda"] == l)]
    print("   lambdas fully lodged:", (min(ok_l), max(ok_l), len(ok_l)) if ok_l else None, "of", len(lam))
    av = {l: min(r["avant_cm"] for r in rows if r["lambda"] == l) for l in lam}
    ap = {l: min(r["apres_cm"] for r in rows if r["lambda"] == l) for l in lam}
    print("   min over phi, before/after, every 0.25 cm:",
          [(l, av[l], ap[l]) for l in lam if abs(l * 4 - round(l * 4)) < 1e-6])
    b = s["bras_L"]
    print("   bras.L removed", b["noeuds_retires"], b["volume_retire_cm3"], "cm3; first contact", b["angle_premier_contact_deg"],
          "; map cells", [(c["t"], c["secteur"], c["avant_cm"], c["apres_cm"], c["angle_premier_contact_deg"]) for c in b["cases_de_carte_qui_bougent"]])
    a = s["avant_bras_L"]
    print("   forearm cells moved", [(c["t"], c["secteur"], c["avant_cm"], c["apres_cm"], c["cause_apres"])
                                   for c in a["cases_de_carte_fenetre"] if c["bouge"]], "gained", a["noeuds_gagnes"],
          "in Z not clear", a["noeuds_dans_Z_non_degages"])
    d = s["degagement_os_bras"]
    print("   bone clearance min", d["min_cm"], "at", d["angle_du_min_deg"], "; 135-145", d["min_135_145_cm"], "at",
          d["angle_du_min_135_145_deg"])
    print("   per 5 deg", d["par_angle_tous_les_5deg"])
p = o / "pieces_s10.json"
if p.is_file():
    pc = json.loads(p.read_text("utf-8"))
    print("pieces bras.L", pc["pieces_bras_L"])
    for n, s in pc["scenarios"].items():
        print("==", n, "angles under 2 m", s["angles_sous_2m"][:1], s["angles_sous_2m"][-1:], len(s["angles_sous_2m"]),
              "min 135-145", s["min_135_145"])
        for k, v in s["pieces_sous_2m"].items():
            print("  ", k, {x: v[x] for x in v})
