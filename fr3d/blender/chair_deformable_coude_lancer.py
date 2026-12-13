"""FR3DV2-39 — lanceur du pilote coude de la chair déformable (fr3d/blender/chair_deformable_coude.py).

    python fr3d/blender/chair_deformable_coude_lancer.py --sortie <dossier de session> --env-cache <env_cache phase 1> \
        --refs <refs Dummy 13> --bundle <human_base_meshes_bundle.blend> [--processus 8] [--ecrire]

1. `prep_rigide` : la prep de § 9.5 (chair_coude.py --mode prep : scène, grille, faces, peau) — 1 processus ;
2. `prep_deformable` : bande, poids, échantillons, maillage du volume — 1 processus ;
3. `travail` : les poses de la passe du coude (grille k2, k3, table), la référence, le balayage de la flexion au pas de 1°
   (−1 → 145°) ; le volume aux poses extrêmes et tous les 10° ;
4. `affinage` : pas de 0,1° entre les deux degrés qui encadrent chaque seuil (TOL et e_min) ;
5. l'artefact fr3d/articulations/chair_deformable_coude.json (`--ecrire`, jamais par-dessus un fichier existant).
Tous les Blender : BelowNormal, ≤ 8 à la fois, registre <sortie>/lots/<étape>_processus.json (sous_couche_lancer.executer),
vérification qu'aucun PID ne vit encore, écrite dans l'artefact.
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

from fr3d.blender import sous_couche_lancer as sl  # noqa: E402
from fr3d.checks import chair_coude as cc  # noqa: E402
from fr3d.checks import chair_deformable as cd  # noqa: E402
from fr3d.checks import empreinte_b5 as eb  # noqa: E402
from fr3d.checks import sous_couche_passe as sp  # noqa: E402

DDL = "B3.L.flexion"
SCRIPT_RIGIDE = "fr3d/blender/chair_coude.py"
SCRIPT = "fr3d/blender/chair_deformable_coude.py"
SENS = (("A", "B"), ("B", "A"))


def journal(msg):
    print(f"[chair_deformable_lancer {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def executer(script, lots, etiquette, sortie):
    sl.SCRIPT = script
    return sl.executer(lots, etiquette, sortie)


def tache_balayage(q_ref, f, volume=False):
    q = dict(q_ref)
    q[DDL] = round(float(f), 4)
    return {"id": f"b_{int(round(f * 10)):+05d}", "origine": "balayage", "niveau": None, "q": q, "volume": volume}


def lancer_travail(taches, sortie, n, etiquette):
    lots = []
    for i in range(n):
        part = taches[i::n]
        if not part:
            continue
        f = sortie / "lots" / f"{etiquette}_{i}_taches.json"
        f.write_text(json.dumps(part, ensure_ascii=False), encoding="utf-8")
        lots.append(["--mode", "travail", "--sortie", str(sortie), "--taches", str(f)])
    return executer(SCRIPT, lots, etiquette, sortie)


def lire(sortie, tid):
    return json.loads((sortie / "resultats_deformable" / f"{tid}.json").read_text(encoding="utf-8"))


# ------------------------------------------------------------------------------------------------ séries
def cc_maj(r):
    return max(r[f"chair_{g}_dans_{h}"]["majorant_max_cm"] for g, h in SENS)


def cc_min(r):
    return max(r[f"chair_{g}_dans_{h}"]["minorant_max_cm"] for g, h in SENS)


def os_tout(r):
    return max(r[f"chair_{g}_contre_os"]["profondeur_max_cm"] for g in "AB")


def os_hors(r):
    return max(r[f"chair_{g}_contre_os"]["profondeur_max_hors_pieces_a_part_cm"] for g in "AB")


def secteur_maj(r, k):
    v = [r[f"chair_{g}_dans_{h}"]["par_secteur_minorant_majorant_cm"].get(str(k), [-1, -1])[1] for g, h in SENS]
    return max(v)


def secteur_min(r, k):
    v = [r[f"chair_{g}_dans_{h}"]["par_secteur_minorant_majorant_cm"].get(str(k), [-1, -1])[0] for g, h in SENS]
    return max(v)


def pieces_max(r, nom, cle):
    v = [r[f"pieces_dans_chair_{g}"].get(nom, {}).get(cle, 0.0) for g in "AB"]
    v += [r[f"chair_{g}_contre_os"]["par_piece"].get(nom, {}).get("profondeur_max_cm", 0.0) for g in "AB"]
    return max(v)


def series(res, ref, sens, f):
    pts = sorted(((r["flexion_deg"], f(r)) for r in res if (r["flexion_deg"] - ref) * sens >= 0),
                 key=lambda x: sens * x[0])
    return [a for a, _ in pts], [v for _, v in pts]


SERIES = {"chair_chair_majorant": cc_maj, "chair_chair_minorant": cc_min, "chair_os": os_tout,
          "chair_os_hors_pont_et_fut": os_hors}


def seuils(res, ref, e_min):
    out = {}
    for nom, f in SERIES.items():
        for sens, cote in ((1, "flexion"), (-1, "extension")):
            a, v = series(res, ref, sens, f)
            out[f"{nom}_{cote}"] = {"premier_croisement": cc.premier_passage(a, v, cc.TOL_CM),
                                    "depasse_e_min": cc.premier_passage(a, v, e_min)}
    for k in cd.SECTEURS_ETROITS:
        for nom, f in ((f"secteur_{k}_majorant", lambda r, k=k: secteur_maj(r, k)),
                       (f"secteur_{k}_minorant", lambda r, k=k: secteur_min(r, k))):
            a, v = series(res, ref, 1, f)
            out[f"{nom}_flexion"] = {"premier_croisement": cc.premier_passage(a, v, cc.TOL_CM),
                                     "depasse_e_min": cc.premier_passage(a, v, e_min)}
    return out


def ligne(r):
    o = {"id": r["id"], "flexion_deg": r["flexion_deg"]}
    for g, h in SENS:
        c = r[f"chair_{g}_dans_{h}"]
        o[f"{g}_dans_{h}"] = [c["croises_minorant"], c["minorant_max_cm"], c["majorant_max_cm"]]
        c = r[f"chair_{g}_contre_os"]
        o[f"{g}_contre_os"] = [c["croises"], c["profondeur_max_cm"], c["profondeur_max_hors_pieces_a_part_cm"]]
    o["peau_A_B"] = [r["peau_contre_peau"]["paires_A_B"], r["peau_contre_peau"].get("paires_A_B_dans_le_pli", 0)]
    o["L"] = round(r["jacobien"]["L"], 4)
    o["det_min_A_B"] = [r["jacobien"]["det_min"]["A"], r["jacobien"]["det_min"]["B"]]
    return o


def resume(res, e_min):
    if not res:
        return None
    out = {"poses": len(res)}
    r = max(res, key=cc_maj)
    out["chair_chair_majorant_max_cm"] = cc_maj(r)
    out["chair_chair_minorant_a_cette_pose_cm"] = cc_min(r)
    out["pose"], out["flexion_deg"] = r["id"], r["flexion_deg"]
    out["poses_majorant_au_dela_de_e_min"] = sum(1 for x in res if cc_maj(x) > e_min)
    out["poses_minorant_au_dela_de_e_min"] = sum(1 for x in res if cc_min(x) > e_min)
    r = max(res, key=os_tout)
    out["chair_os_max_cm"], out["chair_os_pose"] = os_tout(r), r["id"]
    r = max(res, key=os_hors)
    out["chair_os_hors_pont_et_fut_max_cm"], out["chair_os_hors_pose"] = os_hors(r), r["id"]
    out["poses_avec_peau_A_traversant_B"] = sum(1 for x in res if x["peau_contre_peau"]["paires_A_B"] > 0)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--sortie", required=True)
    p.add_argument("--env-cache", dest="env_cache", required=True)
    p.add_argument("--refs", required=True)
    p.add_argument("--bundle", required=True)
    p.add_argument("--processus", type=int, default=sl.PROCESSUS_MAX)
    p.add_argument("--ecrire", action="store_true")
    a = p.parse_args(argv)
    if not 1 <= a.processus <= sl.PROCESSUS_MAX:
        p.error(f"--processus entre 1 et {sl.PROCESSUS_MAX}")
    sortie = Path(a.sortie).resolve()
    (sortie / "lots").mkdir(parents=True, exist_ok=True)
    registres = {}
    if not (sortie / "prep.json").is_file():
        registres["prep_rigide"] = executer(SCRIPT_RIGIDE, [["--mode", "prep", "--sortie", str(sortie), "--env-cache",
                                                             a.env_cache, "--refs", a.refs, "--bundle", a.bundle]],
                                            "prep_rigide", sortie)
    if not (sortie / "deformable.json").is_file():
        registres["prep_deformable"] = executer(SCRIPT, [["--mode", "prep", "--sortie", str(sortie)]],
                                                "prep_deformable", sortie)
    # étapes déjà faites dans ce dossier : leur registre (lanceur) est relu, et ses PID revérifiés
    for etape in ("prep_rigide", "prep_deformable"):
        f = sortie / "lots" / f"{etape}_processus.json"
        if etape not in registres and f.is_file():
            reg = json.loads(f.read_text(encoding="utf-8"))
            lots = reg.get("lots", [])
            registres[etape] = {"registre": str(f.relative_to(sortie)), "lots": lots, "deja_fait": True,
                                "pid_encore_vivants_apres": [e["pid"] for e in lots if sl.pid_vivant(e["pid"])]}
    prep = json.loads((sortie / "prep.json").read_text(encoding="utf-8"))
    rap = json.loads((sortie / "deformable.json").read_text(encoding="utf-8"))
    q_ref = prep["q_ref"]
    ref = float(q_ref[DDL])
    e_min = sp.e_min_cm()
    passe = sp.poses_de_la_passe(a.env_cache, cd.ZONE)
    for t in passe:
        t.pop("entrees", None)
    lo, hi = -1, 145
    balayage = [tache_balayage(q_ref, f, volume=(f in (lo, hi) or f % 10 == 0)) for f in range(lo, hi + 1)]
    reference = {"id": "reference", "origine": "reference", "niveau": None, "q": q_ref, "volume": True}
    taches = [reference] + balayage + passe
    journal(f"{len(passe)} poses de la passe, la référence ({ref}°), {len(balayage)} poses de balayage")
    registres["travail"] = lancer_travail(taches, sortie, a.processus, "travail")
    res_b = [lire(sortie, t["id"]) for t in balayage]
    s1 = seuils(res_b, ref, e_min)
    aff = set()
    for v in s1.values():
        for x in v.values():
            if x and x.get("pose_avant_deg") is not None:
                a0, a1 = sorted((x["pose_avant_deg"], x["pose_apres_deg"]))
                if a1 - a0 <= 1.0 + 1e-9:
                    aff |= {round(a0 + k / 10, 1) for k in range(1, 10)}
    affinage = [tache_balayage(q_ref, f) for f in sorted(aff)]
    if affinage:
        journal(f"affinage : {len(affinage)} poses au pas de 0,1°")
        registres["affinage"] = lancer_travail(affinage, sortie, a.processus, "affinage")
    res_tout = res_b + [lire(sortie, t["id"]) for t in affinage]
    s2 = seuils(res_tout, ref, e_min)
    res_ref = lire(sortie, "reference")
    res_passe = [lire(sortie, t["id"]) for t in passe]
    r145 = lire(sortie, "b_+1450")
    vol = {}
    v_ref = res_ref["volume"]["volume_cm3"]
    for r in sorted((x for x in res_b + [res_ref] if "volume" in x), key=lambda r: r["flexion_deg"]):
        aire = max(r["volume"]["aire_peau_bande_cm2"], rap["volume_prep"]["aire_peau_bande_repos_cm2"])
        inc = cd.incertitude_volume(aire, cd.PAS_VOLUME_CM, v_ref)
        vol[r["id"]] = {"flexion_deg": r["flexion_deg"], **r["volume"],
                        **cd.verdict_volume(r["volume"]["volume_cm3"], v_ref, inc)}
    etroits = {}
    for k in cd.SECTEURS_ETROITS:
        etroits[str(k)] = {
            "largeur_bande_cm": rap["bande"]["largeur_cm"][k], "bande_cm": [rap["bande"]["lo_cm"][k],
                                                                           rap["bande"]["hi_cm"][k]],
            "a_145_minorant_majorant_cm": [secteur_min(r145, k), secteur_maj(r145, k)],
            "par_angle_majorant_cm": {f"{r['flexion_deg']:g}": secteur_maj(r, k) for r in res_b
                                      if r["flexion_deg"] % 5 == 0 or r["flexion_deg"] in (lo, hi)},
            "os_a_145_cm": max(r145[f"chair_{g}_contre_os"]["par_secteur_cm"].get(str(k), 0.0) for g in "AB")}
    pieces = {}
    for nom in ("FR2_sq_coude_pont.L", "FR2_sq_coude_fut_avant_bras.L"):
        pieces[nom] = {
            "a_145": {"chair_dans_la_piece_cm": max(r145[f"chair_{g}_contre_os"]["par_piece"].get(nom, {}).get(
                "profondeur_max_cm", 0.0) for g in "AB"),
                "piece_dans_la_chair_minorant_majorant_cm": [
                    max(r145[f"pieces_dans_chair_{g}"].get(nom, {}).get("minorant_max_cm", 0.0) for g in "AB"),
                    max(r145[f"pieces_dans_chair_{g}"].get(nom, {}).get("majorant_max_cm", 0.0) for g in "AB")]},
            "max_sur_le_balayage_cm": max(pieces_max(r, nom, "majorant_max_cm") for r in res_b),
            "pose_du_max": max(res_b, key=lambda r: pieces_max(r, nom, "majorant_max_cm"))["id"]}
    vivants = [pid for reg in registres.values() for pid in reg.get("pid_encore_vivants_apres", [])]
    out = {
        "ticket": "FR3DV2-39", "objet": "pilote coude de la chair déformable : bande de transition par secteur, poids "
                                        "smoothstep au repos, DQS ; MESURE SEULE (aucune enveloppe, butée, seuil ni poids "
                                        "existant modifié)",
        "note": "docs/FR3DV2-39-chair-deformable.md (partie 2, validée par Pepper le 13/12/2026)",
        "script": SCRIPT, "lanceur": "fr3d/blender/chair_deformable_coude_lancer.py",
        "module": "fr3d/checks/chair_deformable.py",
        "parametres": {"B5": eb.empreinte_b5()},
        "bundle_sha256": prep["bundle_sha256"], "q_ref": q_ref, "flexion_reference_deg": ref, "e_min_cm": e_min,
        "tolerance_cm": cc.TOL_CM, "secteurs_pli_figes": list(cd.SECTEURS_PLI),
        "secteurs_etroits": list(cd.SECTEURS_ETROITS),
        "bande": rap["bande"], "prep_deformable": {k: v for k, v in rap.items() if k != "bande"},
        "prep_rigide_9_5": {k: prep[k] for k in prep if k.startswith(("face_", "peau", "grille", "duree"))},
        "controle_reference": {k: res_ref[k] for k in res_ref if k.startswith(("chair_", "pieces_", "peau_",
                                                                             "jacobien", "volume"))},
        "a_145_deg": {k: r145[k] for k in r145 if k.startswith(("chair_", "pieces_", "peau_", "jacobien",
                                                              "volume"))},
        "angles_pas_1deg": s1, "angles_affines_0_1deg": s2,
        "par_niveau": {"k2": resume([r for r in res_passe if r["niveau"] == 2], e_min),
                       "k3": resume([r for r in res_passe if r["niveau"] == 3], e_min),
                       "table": resume([r for r in res_passe if r["origine"] == "table"], e_min),
                       "balayage": resume(res_b, e_min)},
        "secteurs_etroits_resultats": etroits, "pieces_a_part": pieces, "volume": {"reference_cm3": v_ref,
                                                                                    "poses": vol},
        "poses": [ligne(r) for r in res_passe + [res_ref] + sorted(res_tout, key=lambda r: r["flexion_deg"])],
        "poses_colonnes": "X_dans_Y : [sommets croisés (minorant > TOL), minorant max cm, majorant max cm] ; "
                          "X_contre_os : [sommets croisés, profondeur max cm, hors pont et fût cm] ; peau_A_B : "
                          "[paires de triangles A/B qui se coupent, dont dans le pli] ; L ; det min (A, B)",
        "cpu_par_pose_s": round(sum(r["cpu_s"] for r in res_passe + res_tout) / max(1, len(res_passe + res_tout)), 3),
        "processus": registres, "pid_encore_vivants_apres_toutes_les_etapes": vivants,
    }
    cible = cd.ARTEFACT if a.ecrire else sortie / "chair_deformable_coude.json"
    if a.ecrire and cible.exists():
        raise SystemExit(f"{cible} existe : la passe n'écrase aucun artefact")
    cible.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    journal(f"écrit : {cible}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
