"""FR3DV2-24, § 9.5 — lanceur de la mesure « chair du coude sans la couche » (fr3d/blender/chair_coude.py).

    python fr3d/blender/chair_coude_lancer.py --sortie <dossier de session> --env-cache <env_cache de la phase 1> \
        --refs <refs Dummy 13> --bundle <human_base_meshes_bundle.blend> [--processus 8] [--ecrire]

1. `prep` (1 processus Blender) ;
2. `travail` (`--processus` Blender au plus, BelowNormal, registre de FR3DV2-36 via sous_couche_lancer.executer) :
   les 105 poses du coude (grille k2, k3, table), la pose de référence, et le balayage fin de la flexion au pas de 1°
   (autres DDL à la référence) ;
3. `affinage` : entre les deux degrés qui encadrent chaque seuil (TOL_CM et e_min), un pas de 0,1° ;
4. l'artefact `fr3d/articulations/chair_coude.json` (avec `--ecrire` ; sinon dans le dossier de session).
Rien d'autre n'est écrit dans le dépôt.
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
from fr3d.checks import empreinte_b5 as eb  # noqa: E402
from fr3d.checks import sous_couche_passe as sp  # noqa: E402

sl.SCRIPT = "fr3d/blender/chair_coude.py"
ARTEFACT = RACINE / "fr3d/articulations/chair_coude.json"
ZONE = "coude.L"
DDL = "B3.L.flexion"
PAIRES = (("avant_bras", "bras"), ("bras", "avant_bras"))


def journal(msg):
    print(f"[chair_coude_lancer {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def tache_balayage(q_ref: dict, f: float) -> dict:
    q = dict(q_ref)
    q[DDL] = round(float(f), 4)
    return {"id": f"b_{int(round(f * 10)):+05d}", "origine": "balayage", "niveau": None, "q": q}


def lancer_travail(taches, sortie: Path, commun, n, etiquette):
    lots = []
    for i in range(n):
        part = taches[i::n]
        if not part:
            continue
        f = sortie / "lots" / f"{etiquette}_{i}_taches.json"
        f.write_text(json.dumps(part, ensure_ascii=False), encoding="utf-8")
        lots.append(["--mode", "travail", *commun, "--taches", str(f)])
    return sl.executer(lots, etiquette, sortie)


def lire(sortie: Path, tid: str) -> dict:
    return json.loads((sortie / "resultats" / f"{tid}.json").read_text(encoding="utf-8"))


def cc_max(r) -> float:
    v = [r[f"chair_{g}_dans_{h}"]["profondeur_max_cm"] for g, h in PAIRES]
    v = [x for x in v if x is not None]
    return max(v) if v else -math.inf


def cc_maj(r) -> float:
    v = [r[f"chair_{g}_dans_{h}"].get("majorant_max_cm") for g, h in PAIRES]
    v = [x for x in v if x is not None]
    return max(v) if v else -math.inf


def cc_cert(r) -> float:
    """Minorant certain de la profondeur max : le plus grand du minorant g/2 (tous les sommets) et du minorant
    certifié par grille locale au sommet du majorant."""
    v = []
    for g, h in PAIRES:
        c = r[f"chair_{g}_dans_{h}"]
        v += [x for x in (c["profondeur_max_cm"], c.get("minorant_certifie_au_sommet_majorant_cm")) if x is not None]
    return max(v) if v else -math.inf


def os_max(r) -> float:
    return max(r[f"chair_{g}_contre_os_{h}"]["profondeur_max_cm"] for g, h in PAIRES)


def series(res: list[dict], ref: float, sens: int, f):
    """Les poses du balayage du côté `sens` (+1 : flexion au-delà de la référence ; −1 : extension), dans l'ordre
    en partant de la référence : (angles, valeurs)."""
    pts = sorted(((r["flexion_deg"], f(r)) for r in res if (r["flexion_deg"] - ref) * sens >= 0),
                 key=lambda x: sens * x[0])
    return [a for a, _ in pts], [v for _, v in pts]


def seuils(res, ref, e_min):
    out = {}
    for nom, f in (("chair_chair_minorant_certifie", cc_cert), ("chair_chair_majorant", cc_maj),
                   ("chair_chair_minorant_g_sur_2", cc_max), ("chair_os", os_max)):
        for sens, cote in ((1, "flexion"), (-1, "extension")):
            a, v = series(res, ref, sens, f)
            out[f"{nom}_{cote}"] = {"premier_croisement": cc.premier_passage(a, v, cc.TOL_CM),
                                    "depasse_e_min": cc.premier_passage(a, v, e_min)}
    return out


def resume(res: list[dict], e_min: float) -> dict:
    """Par ensemble de poses : chair/chair et chair/os, sommets croisés (surface / volume), profondeur max + pose +
    sommet."""
    out = {"poses": len(res)}
    for g, h in PAIRES:
        for cle in (f"chair_{g}_dans_{h}", f"chair_{g}_contre_os_{h}"):
            vals = [(r[cle]["profondeur_max_cm"] if r[cle]["profondeur_max_cm"] is not None else -math.inf, r)
                    for r in res]
            v, r = max(vals, key=lambda x: x[0])
            avec = [x for x in res if x[cle]["croises"] > 0]
            out[cle] = {
                "poses_avec_croisement": len(avec),
                "poses_au_dela_de_e_min": sum(1 for x in res if (x[cle]["profondeur_max_cm"] or -1) > e_min),
                "croises_max": max(x[cle]["croises"] for x in res),
                "croises_surface_max": max(x[cle]["croises_surface"] for x in res),
                "croises_volume_max": max(x[cle]["croises_volume"] for x in res),
                "profondeur_max_cm": round(v, 4) if math.isfinite(v) else None,
                "pose": r["id"], "flexion_deg": r["flexion_deg"], "sommet": r[cle]["sommet"],
                "sommet_surface": r[cle]["sommet_surface"],
                **({"pieces": {n: p["profondeur_max_cm"] for n, p in r[cle]["par_piece"].items()}}
                   if "par_piece" in r[cle] else {}),
            }
            if "par_piece" not in r[cle]:
                # encadrement de la profondeur max : minorant certain (grille locale) et majorant (point de face)
                rc = max(res, key=lambda x: max(x[cle]["profondeur_max_cm"] or -1,
                                                x[cle].get("minorant_certifie_au_sommet_majorant_cm") or -1))
                rm = max(res, key=lambda x: x[cle].get("majorant_max_cm") or -1)
                out[cle]["minorant_certifie_max_cm"] = max(rc[cle]["profondeur_max_cm"] or -1,
                                                           rc[cle].get("minorant_certifie_au_sommet_majorant_cm") or -1)
                out[cle]["minorant_certifie_pose"] = rc["id"]
                out[cle]["minorant_certifie_flexion_deg"] = rc["flexion_deg"]
                out[cle]["majorant_max_cm"] = rm[cle].get("majorant_max_cm")
                out[cle]["majorant_pose"] = rm["id"]
                out[cle]["majorant_sommet"] = rm[cle].get("sommet_majorant")
                out[cle]["majorant_sommet_surface"] = rm[cle].get("sommet_majorant_surface")
    return out


def ligne(r: dict) -> dict:
    o = {"id": r["id"], "flexion_deg": r["flexion_deg"]}
    for g, h in PAIRES:
        c = r[f"chair_{g}_dans_{h}"]
        o[f"{g}_dans_{h}"] = [c["croises_surface"], c["croises_volume"], c["profondeur_max_cm"],
                              c.get("minorant_certifie_au_sommet_majorant_cm"), c.get("majorant_max_cm")]
        c = r[f"chair_{g}_contre_os_{h}"]
        o[f"{g}_contre_os_{h}"] = [c["croises_surface"], c["croises_volume"], c["profondeur_max_cm"]]
    return o


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--sortie", required=True)
    p.add_argument("--env-cache", dest="env_cache", required=True)
    p.add_argument("--refs", required=True)
    p.add_argument("--bundle", required=True)
    p.add_argument("--processus", type=int, default=sl.PROCESSUS_MAX)
    p.add_argument("--pas-fin", dest="pas_fin", default=str(cc.PAS_GRILLE_CM))
    p.add_argument("--pas-peau", dest="pas_peau", default=str(cc.PAS_GRILLE_CM))
    p.add_argument("--sans-passe", dest="sans_passe", action="store_true",
                   help="balayage seul (contrôle de convergence de l'échantillonnage)")
    p.add_argument("--ecrire", action="store_true", help="écrire fr3d/articulations/chair_coude.json")
    a = p.parse_args(argv)
    if not 1 <= a.processus <= sl.PROCESSUS_MAX:
        p.error(f"--processus entre 1 et {sl.PROCESSUS_MAX}")
    sortie = Path(a.sortie).resolve()
    (sortie / "lots").mkdir(parents=True, exist_ok=True)
    commun = ["--sortie", str(sortie), "--env-cache", a.env_cache]
    registres = {}
    if not (sortie / "prep.json").is_file():
        registres["prep"] = sl.executer([["--mode", "prep", *commun, "--refs", a.refs, "--bundle", a.bundle,
                                          "--pas-fin", a.pas_fin, "--pas-peau", a.pas_peau]], "prep", sortie)
    prep = json.loads((sortie / "prep.json").read_text(encoding="utf-8"))
    q_ref = prep["q_ref"]
    ref = float(q_ref[DDL])
    e_min = sp.e_min_cm()
    passe = [] if a.sans_passe else sp.poses_de_la_passe(a.env_cache, ZONE)
    for t in passe:
        t.pop("entrees", None)
    grille_flex = [float(t["q"].get(DDL, 0.0)) for t in passe if t["origine"] == "grille"]
    lo = math.floor(min(grille_flex + [0.0]))
    hi = 145
    balayage = [tache_balayage(q_ref, f) for f in range(lo, hi + 1)]
    reference = {"id": "reference", "origine": "reference", "niveau": None, "q": q_ref}
    taches = passe + [reference] + balayage
    journal(f"{len(passe)} poses de la passe, la référence ({ref}°), {len(balayage)} poses de balayage ({lo}..{hi}°)")
    registres["travail"] = lancer_travail(taches, sortie, commun, a.processus, "travail")
    res_b = [lire(sortie, t["id"]) for t in balayage]
    s1 = seuils(res_b, ref, e_min)
    # affinage au pas de 0,1° entre les deux degrés qui encadrent chaque seuil
    aff = set()
    for v in s1.values():
        for x in v.values():
            if x and x.get("pose_avant_deg") is not None:
                a0, a1 = sorted((x["pose_avant_deg"], x["pose_apres_deg"]))
                aff |= {round(a0 + k / 10, 1) for k in range(1, 10)} if a1 - a0 <= 1.0 + 1e-9 else set()
    affinage = [tache_balayage(q_ref, f) for f in sorted(aff)]
    if affinage:
        journal(f"affinage : {len(affinage)} poses au pas de 0,1°")
        registres["affinage"] = lancer_travail(affinage, sortie, commun, a.processus, "affinage")
    res_tout_b = res_b + [lire(sortie, t["id"]) for t in affinage]
    s2 = seuils(res_tout_b, ref, e_min)
    res_ref = lire(sortie, "reference")
    res_passe = [lire(sortie, t["id"]) for t in passe]
    out = {
        "ticket": "FR3DV2-24", "section": "§ 9.5 de docs/FR3DV2-24-sous-couche.md",
        "objet": "chair du coude sans la couche : chair contre chair (bras.L / avant-bras = avant_bras.L ∪ radius.L) et "
                 "chair contre os (pièces des sites de l'autre segment) ; MESURE SEULE, rien n'est modifié",
        "script": "fr3d/blender/chair_coude.py", "lanceur": "fr3d/blender/chair_coude_lancer.py",
        "module": "fr3d/checks/chair_coude.py",
        "methode": {
            "chair": "points de la silhouette dont l'os le plus proche (tous sites, distances exactes) est un site du "
                     "groupe ; rigide avec son os (pas de couche, pas de skinning)",
            "appartenance": "δ_H(y) = min(s(y), g_H(y)/2) > TOL ; s = distance exacte à la silhouette, signe par "
                            "parité de rayons (vote 2/3) ; g_H = min_{k∉H} d_k − min_{k∈H} d_k ; δ est un minorant "
                            "1-lipschitzien de la distance au bord de la chair de H",
            "sommets": "bord de la chair de chaque groupe : peau (silhouette remaillée au pas_peau, reposée) = "
                       "« surface » ; faces intérieures (racines de g par bissection sur la grille fine) = « volume »",
            "chair_contre_os": "sommet du bord dans une pièce (parité) à plus de TOL de sa surface, pièce par pièce",
            "tolerance_cm": cc.TOL_CM, "bissection_cm": cc.BISSECTION_CM, "plafond_cm": cc.PLAFOND_CM,
            "e_min_cm": e_min, "pas_fin_cm": prep["pas_fin_cm"], "pas_peau_cm": prep["pas_peau_cm"],
            "angles": "premier angle du balayage (pas 1°, puis 0,1° entre les deux degrés qui encadrent) où la "
                      "profondeur max dépasse le seuil ; interpolation linéaire entre les deux poses qui l'encadrent",
        },
        # contrainte 4 (garde B5) : la scène monte B5 (enveloppes.site_scene) -> empreinte_b5.PASSES_SOUS_COUCHE
        "parametres": {"B5": eb.empreinte_b5()},
        "bundle_sha256": prep["bundle_sha256"], "q_ref": q_ref, "flexion_reference_deg": ref,
        "prep": {k: prep[k] for k in prep if k.startswith(("face_", "peau", "grille", "duree"))},
        "controle_reference": {k: res_ref[k] for k in res_ref if k.startswith(("chair_", "os_"))},
        "par_niveau": {
            "k2": resume([r for r in res_passe if r["niveau"] == 2], e_min),
            "k3": resume([r for r in res_passe if r["niveau"] == 3], e_min),
            "table": resume([r for r in res_passe if r["origine"] == "table"], e_min),
            "balayage": resume(res_b, e_min),
        } if res_passe else {"balayage": resume(res_b, e_min)},
        "angles_pas_1deg": s1, "angles_affines_0_1deg": s2,
        "ecart_radius_avant_bras_max": max(r["ecart_radius_avant_bras"] for r in res_passe + res_tout_b),
        "poses": [ligne(r) for r in res_passe + [res_ref] + sorted(res_tout_b, key=lambda r: r["flexion_deg"])],
        "poses_colonnes": "chair/chair : [sommets croisés surface, sommets croisés volume, minorant g/2 max cm, "
                          "minorant certifié au sommet du majorant cm, majorant max cm] ; chair/os : [surface, volume, "
                          "profondeur max cm]",
        "cpu_par_pose_s": round(sum(r["cpu_s"] for r in res_passe + res_tout_b) / max(1, len(res_passe + res_tout_b)), 3),
        "processus": registres,
    }
    cible = ARTEFACT if a.ecrire else sortie / "chair_coude.json"
    if a.ecrire and cible.exists():
        raise SystemExit(f"{cible} existe : la passe n'écrase aucun artefact")
    cible.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    journal(f"écrit : {cible}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
