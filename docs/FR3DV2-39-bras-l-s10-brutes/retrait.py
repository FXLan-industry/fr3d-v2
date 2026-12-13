"""FR3DV2-39 — publish the bras.L carve for sector 10 and measure what it moves in the published numbers (no Blender).

    python docs/FR3DV2-39-bras-l-s10-brutes/retrait.py <out>/mesure_s10.json <scratch dir>

1. Reads mesure_s10.json (Blender measure, docs/FR3DV2-39-bras-l-s10-brutes/mesure_s10.py) and keeps the retained
   scenario RETENU (least invasive form that hosts the pocket in impression AND carbone, with delta r).
2. Writes docs/FR3DV2-39-bras-l-s10-brutes/retrait_bras_s10.json (NOT under fr3d/articulations: the carve does not
   free the pocket, so nothing is applied to the published artefacts): the carve (definition, bras.L nodes removed, avant_bras.L nodes
   gained, map cells that move on both segments, bone clearance over the flexion sweep).
3. Applies the moved map cells to a COPY of fr3d/articulations/enveloppes.json under <scratch>, reruns the unchanged
   deficit.py and chiffre_s10.py there, and writes docs/FR3DV2-39-bras-l-s10-brutes/blast_radius.json: every number of
   deficit.json that changes (before / after), in particular the delta-r step of sectors 4, 5 and 13.
The published enveloppes.json is NOT rewritten (it is the product of fr3d/blender/enveloppes.py; see the note).
"""
from __future__ import annotations

import copy
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
RETENU = "impression+dr"
ICI = Path(__file__).resolve().parent


def flat(x, prefix=""):
    out = {}
    if isinstance(x, dict):
        for k, v in x.items():
            out.update(flat(v, f"{prefix}/{k}"))
    elif isinstance(x, list) and x and all(isinstance(v, (dict, list)) for v in x):
        for i, v in enumerate(x):
            out.update(flat(v, f"{prefix}[{i}]"))
    else:
        out[prefix] = x
    return out


def run_scripts(root: Path, tag: str) -> dict:
    out = {}
    for name in ("deficit", "chiffre_s10"):
        src = RACINE / "docs/FR3DV2-39-deficit-redessin-brutes" / f"{name}.py"
        dst_dir = root / "docs/FR3DV2-39-deficit-redessin-brutes"
        dst_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, dst_dir / f"{name}.py")
        res = dst_dir / f"{name}.json"
        p = subprocess.run([sys.executable, str(dst_dir / f"{name}.py"), str(res)], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        out[name] = {"stdout": (p.stdout or "").strip().splitlines()[:3], "code": p.returncode,
                     "stderr": (p.stderr or "").strip().splitlines()[-3:],
                     "json": json.loads(res.read_text("utf-8")) if res.is_file() else None}
    return out


def main():
    mesure = json.loads(Path(sys.argv[1]).read_text("utf-8"))
    scratch = Path(sys.argv[2])
    sc = mesure["scenarios"][RETENU]
    ok_imp = sc["empreinte"]["deficit_residuel_cm"] == 0.0
    ok_carb = mesure["scenarios"]["carbone+dr"]["empreinte"]["deficit_residuel_cm"] == 0.0

    # ---- the published carve
    rows = sc["empreinte"]["rayons"]
    art = {
        "ticket": "FR3DV2-39", "objet": "retrait de bras.L au secteur 10 de l'avant-bras (poche de 2 cm)",
        "script": "docs/FR3DV2-39-bras-l-s10-brutes/mesure_s10.py (Blender, cache enveloppes.py --mode prep) + retrait.py",
        "scenario_retenu": RETENU, "forme": sc["forme"], "profondeur_cm": sc["profondeur_requise_cm"],
        "definition": {
            "repere": "avant_bras.L, os au repos (repère squelette) ; axe = carte publiée d'avant_bras.L (B3 -> B4), "
                      "secteur 0 et sens de rotation de la carte",
            "lambda_cm": mesure["empreinte"]["lambda_cm"], "phi_deg": mesure["empreinte"]["phi_deg"],
            "bande_radiale": "(r_os, r_os + profondeur] sur chaque rayon, r_os = dernier échantillon d'os du rayon "
                             "(comme la carte) ; dans la silhouette à la pose de référence",
            "r_os_par_rayon": "voir poche.rayons[].r_os",
            "degagement_os_bras_min_cm": mesure["clearance_os_bras_cm"],
            "regle": "dans Z, l'appartenance d'un nœud d'avant_bras.L ne compare plus d_bras − d_avant_bras au seuil "
                     "2 m : elle exige d_os_bras ≥ 2 m (0,35 cm) à toute flexion −1° → 145° ; bras.L perd tout nœud que "
                     "la flexion amène dans Z. Toutes les autres paires, seuils, poids et butées sont inchangés.",
        },
        "bras_L": {k: sc["bras_L"][k] for k in ("noeuds_gabarit_publie", "noeuds_retires", "volume_retire_cm3",
                                                "volume_avant_cm3", "volume_apres_cm3", "cases_de_carte_qui_bougent",
                                                "noeuds_retires_liste")},
        "avant_bras_L": sc["avant_bras_L"],
        "poche": {k: sc["empreinte"][k] for k in ("place_avant_cm", "place_apres_cm", "deficit_avant_cm",
                                                  "deficit_residuel_cm", "rayons", "rayons_loges", "rayons_non_loges")},
        "loge_impression": ok_imp, "loge_carbone": ok_carb,
        "degagement_os_bras": sc["degagement_os_bras"],
    }
    for nom_s, s_ in mesure["scenarios"].items():
        art.setdefault("longueur_logee_par_scenario", {})[nom_s] = longueur_logee(s_)
        e_ = s_["empreinte"]
        art.setdefault("scenarios_resume", {})[nom_s] = {
            "forme": s_["forme"], "profondeur_cm": s_["profondeur_requise_cm"], "R_star_cm": s_["R_star_cm"],
            **{k: e_[k] for k in ("place_avant_cm", "place_apres_cm", "deficit_avant_cm", "deficit_residuel_cm",
                                  "rayons_loges", "rayons_non_loges")},
            "bras_L_noeuds_retires": s_["bras_L"]["noeuds_retires"], "bras_L_volume_retire_cm3": s_["bras_L"]["volume_retire_cm3"],
            "bras_L_cases": [(c["t"], c["secteur"], c["avant_cm"], c["apres_cm"]) for c in s_["bras_L"]["cases_de_carte_qui_bougent"]],
            "avant_bras_L_cases": [(c["t"], c["secteur"], c["avant_cm"], c["apres_cm"])
                                   for c in s_["avant_bras_L"]["cases_de_carte_fenetre"] if c["bouge"]],
            "avant_bras_L_noeuds_gagnes": s_["avant_bras_L"]["noeuds_gagnes"],
            "degagement_os_bras_min_cm": s_["degagement_os_bras"]["min_cm"],
            "degagement_os_bras_min_135_145_cm": s_["degagement_os_bras"]["min_135_145_cm"]}
    art["bras_L"]["plages_retirees"] = rle(art["bras_L"].pop("noeuds_retires_liste"))
    art["avant_bras_L"] = dict(art["avant_bras_L"])
    art["avant_bras_L"]["plages_gagnees"] = rle(art["avant_bras_L"].pop("noeuds_gagnes_liste"))
    (ICI / "retrait_bras_s10.json").write_text(
        json.dumps(art, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- blast radius on the published numbers: before (unchanged copy) / after (moved cells applied)
    env = json.loads((RACINE / "fr3d/articulations/enveloppes.json").read_text("utf-8"))
    env2 = copy.deepcopy(env)
    st = [round(-0.2 + 0.1 * i, 1) for i in range(15)]
    applied = []
    for seg, cells in (("bras.L", sc["bras_L"]["cases_de_carte_qui_bougent"]),
                       ("avant_bras.L", [c for c in sc["avant_bras_L"]["cases_de_carte_fenetre"] if c["bouge"]])):
        c = env2["segments"][seg]["carte"]
        for x in cells:
            i, j = st.index(x["t"]), x["secteur"]
            old = c["epaisseur_cm"][i][j]
            c["epaisseur_cm"][i][j] = x["apres_cm"]
            c["cause"][i][j] = "retrait s10" if seg == "bras.L" else "bras.L (retrait s10 : os de bras.L)"
            applied.append({"segment": seg, "t": x["t"], "secteur": j, "publie_cm": old, "apres_cm": x["apres_cm"]})
    res = {}
    for tag, e in (("avant", env), ("apres", env2)):
        root = scratch / tag
        (root / "fr3d/articulations").mkdir(parents=True, exist_ok=True)
        (root / "docs/FR3DV2-39-chiffrage-architectures-brutes").mkdir(parents=True, exist_ok=True)
        shutil.copy(RACINE / "docs/FR3DV2-39-chiffrage-architectures-brutes/chiffrage.json",
                    root / "docs/FR3DV2-39-chiffrage-architectures-brutes/chiffrage.json")
        (root / "fr3d/articulations/enveloppes.json").write_text(json.dumps(e, ensure_ascii=False), encoding="utf-8")
        # chiffre_s10 reads deficit.json of the same tree: run deficit first (run_scripts does)
        res[tag] = run_scripts(root, tag)
    diffs = {}
    for name in ("deficit", "chiffre_s10"):
        a, b = flat(res["avant"][name]["json"]), flat(res["apres"][name]["json"])
        diffs[name] = {k: {"avant": a.get(k), "apres": b.get(k)} for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)}
    published = json.loads((RACINE / "docs/FR3DV2-39-deficit-redessin-brutes/deficit.json").read_text("utf-8"))
    same_as_published = flat(res["avant"]["deficit"]["json"]) == flat(published)
    out = {"cases_appliquees_a_la_copie": applied, "deficit_avant_identique_au_publie": same_as_published,
           "sorties": {t: {n: {"code": v["code"], "stdout": v["stdout"], "stderr": v["stderr"]} for n, v in r.items()}
                       for t, r in res.items()},
           "valeurs_qui_bougent": diffs}
    (ICI / "blast_radius.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("loge impression", ok_imp, "carbone", ok_carb, "; cells applied", len(applied),
          "; deficit before == published:", same_as_published,
          "; values that move:", {n: len(d) for n, d in diffs.items()})


def longueur_logee(s):
    """Along lambda (0.05 cm steps), the stations where EVERY phi ray of the sector lodges the required depth, before
    and after the carve: their extent and the longest contiguous run (length = steps x 0.05 cm)."""
    need = s["profondeur_requise_cm"]
    rows = [r for r in s["empreinte"]["rayons"] if not r.get("hors_ossature")]
    lams = sorted({r["lambda"] for r in rows})
    out = {}
    for key in ("avant_cm", "apres_cm"):
        ok = [all(r[key] + 1e-9 >= need for r in rows if r["lambda"] == la) for la in lams]
        best, cur, start, best_rng = 0, 0, None, None
        for la, o in zip(lams, ok):
            if o:
                cur, start = cur + 1, (start if cur else la)
                if cur > best:
                    best, best_rng = cur, [start, la]
            else:
                cur = 0
        out[key.split("_")[0]] = {"plus_longue_plage_lambda": best_rng,
                                  "longueur_cm": round(max(0, best - 1) * 0.05, 2) if best else 0.0,
                                  "min_sur_phi_par_lambda": {str(la): min(r[key] for r in rows if r["lambda"] == la)
                                                             for la in lams if abs(la * 4 - round(la * 4)) < 1e-6}}
    return out


def rle(noeuds):
    sys.path.insert(0, str(RACINE))
    from fr3d.checks import enveloppes as ce
    return ce.rle([tuple(n) for n in noeuds])


if __name__ == "__main__":
    main()
