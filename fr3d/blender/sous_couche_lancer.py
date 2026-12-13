"""FR3DV2-24, phase 2 — lanceur de la passe Blender de la sous-couche d'une zone (Python standard ; lance Blender).

    python fr3d/blender/sous_couche_lancer.py --zone coude.L --sortie <dossier de session> \
        --env-cache <env_cache de la phase 1> --refs C:/Sessions/_refs/fr3dv2-dummy13 --bundle <.blend> --processus 8

1. `prep` (un Blender) : scène, maillage de la zone (chronométré à part), poids -> <sortie>/maillage.{npz,json} ;
2. `travail` (`--processus` Blender au plus, tous en priorité BelowNormal sous Windows) : les poses de la passe
   (`sous_couche_passe.poses_de_la_passe` + la pose de référence), une liste par processus ;
3. assemblage (sans Blender) -> fr3d/articulations/sous_couche_<zone>.json (`--ecrire`) ou <sortie>/sous_couche.json.

Chaque Blender lancé est inscrit au registre `<sortie>/lots/<étape>_processus.json` (Registre de FR3DV2-36 : lot, PID,
début, commande, journal) ; un journal par processus dans `<sortie>/lots/`. Au premier lot en échec, les autres sont
arrêtés (arbre de processus) ; à la fin, le lanceur VÉRIFIE qu'aucun PID du registre ne tourne encore et l'écrit dans
l'artefact. Une pose déjà faite (son fichier existe) n'est pas refaite.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

from fr3d.blender.enveloppes_lancer import BLENDER_DEFAUT, Registre, arreter_arbre  # noqa: E402
from fr3d.checks import empreinte_b5 as eb  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402
from fr3d.checks import sous_couche_passe as sp  # noqa: E402

SCRIPT = "fr3d/blender/sous_couche.py"
PRIORITE = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
PROCESSUS_MAX = 8


def journal(msg):
    print(f"[sous_couche_lancer {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def commande_blender(args):
    exe = os.environ.get("FR3D_BLENDER", BLENDER_DEFAUT)
    return [exe, "-b", "--factory-startup", "--python-exit-code", "1", "--python", SCRIPT, "--", *args]


def pid_vivant(pid: int) -> bool:
    if os.name == "nt":
        r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH", "/FO", "CSV"], capture_output=True, text=True)
        return f'"{pid}"' in r.stdout
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def executer(lots: list[list[str]], etiquette: str, sortie: Path, attente: float = 1.0) -> dict:
    """Lance un Blender par lot (au plus PROCESSUS_MAX à la fois), BelowNormal ; registre et journaux dans
    <sortie>/lots. À la première défaillance, tout s'arrête. -> le registre relu et la vérification des PID."""
    dossier = sortie / "lots"
    dossier.mkdir(parents=True, exist_ok=True)
    registre = Registre(dossier / f"{etiquette}_processus.json")
    en_cours = {}
    t0 = time.time()

    def lancer(i):
        log = dossier / f"{etiquette}_{i}.log"
        cmd = [str(x) for x in commande_blender(lots[i])]
        fl = open(log, "w", encoding="utf-8")
        try:
            proc = subprocess.Popen(cmd, cwd=RACINE, stdout=fl, stderr=subprocess.STDOUT, creationflags=PRIORITE,
                                    start_new_session=(os.name != "nt"))
        except BaseException:
            fl.close()
            raise
        en_cours[i] = (proc, fl)
        registre.debut(i, proc.pid, cmd, log)

    suivant, echec = 0, None
    try:
        while echec is None and (suivant < len(lots) or en_cours):
            for i, (proc, fl) in list(en_cours.items()):
                code = proc.poll()
                if code is None:
                    continue
                fl.close()
                del en_cours[i]
                registre.fin(i, "fini" if code == 0 else "échec", code)
                if code != 0 and echec is None:
                    echec = (i, code)
            if echec is not None:
                break
            while suivant < len(lots) and len(en_cours) < PROCESSUS_MAX:
                lancer(suivant)
                suivant += 1
            if en_cours:
                time.sleep(attente)
    finally:
        for i, (proc, fl) in list(en_cours.items()):
            mort = arreter_arbre(proc)
            fl.close()
            registre.fin(i, "arrêté" if mort else "SURVIVANT", proc.returncode)
    vivants = [e["pid"] for e in registre.entrees.values() if pid_vivant(e["pid"])]
    out = {"registre": str(registre.chemin.relative_to(sortie)), "lots": list(registre.entrees.values()),
           "duree_s": round(time.time() - t0, 1), "pid_encore_vivants_apres": vivants}
    if echec is not None:
        i, code = echec
        raise SystemExit(f"lot {etiquette}_{i} en échec (code {code}) : {dossier / f'{etiquette}_{i}.log'}")
    if vivants:
        raise SystemExit(f"{etiquette} : PID encore vivants après la fin : {vivants}")
    journal(f"{etiquette} : {len(lots)} processus, fait en {out['duree_s']} s ; aucun PID vivant")
    return out


# ------------------------------------------------------------------------------------------------ assemblage
def resume_niveau(res: list[dict], e_min: float) -> dict:
    """Les valeurs les plus défavorables de M1 à M6 sur un ensemble de poses, avec la pose et le sommet."""
    def pose(r):
        return {"id": r["id"], "q": r["q"]}
    r1 = max(res, key=lambda r: (r["m1"]["ecart_partition_max"], -r["m1"]["w_min"], r["m1"]["w_max"]))
    r2 = min(res, key=lambda r: r["m2"]["min_cm"])
    r2p = min(res, key=lambda r: r["m2"]["min_paire_cm"])
    r3 = max(res, key=lambda r: (r["m3"]["profondeur_max_cm"], r["m3"]["sommets_libres_dedans"]))
    r4 = min(res, key=lambda r: r["m4"]["corps_min_cm"])
    r5 = max(res, key=lambda r: r["m5"]["paires_qui_se_coupent"])
    return {
        "poses": len(res),
        "M1": {"ecart_partition_max": r1["m1"]["ecart_partition_max"], "w_min": min(r["m1"]["w_min"] for r in res),
               "w_max": max(r["m1"]["w_max"] for r in res),
               "sommets_de_bande_sans_poids_1": max(r["m1"]["bande_pas_a_1"] for r in res),
               "tenu": all(r["m1"]["ecart_partition_max"] <= sp.TOL_PARTITION and r["m1"]["w_min"] >= 0
                           and r["m1"]["w_max"] <= 1 and r["m1"]["bande_pas_a_1"] == 0 for r in res)},
        "M2": {"min_cm": r2["m2"]["min_cm"], "pose": pose(r2), "sommet": r2["m2"]["sommet"], "site": r2["m2"]["site"],
               "exigence_cm": e_min, "tenu": r2["m2"]["min_cm"] >= e_min,
               "ossature_de_la_paire_seule": {"min_cm": r2p["m2"]["min_paire_cm"], "pose": pose(r2p),
                                              "sommet": r2p["m2"]["sommet_paire"]}},
        "M3": {"profondeur_max_cm": r3["m3"]["profondeur_max_cm"], "sommets_libres_dedans_max":
               max(r["m3"]["sommets_libres_dedans"] for r in res), "pose": pose(r3), "sommet": r3["m3"]["sommet"],
               "segment": r3["m3"]["segment"], "tenu": all(r["m3"]["sommets_libres_dedans"] == 0 for r in res)},
        "M4": {"corps_min_cm": r4["m4"]["corps_min_cm"], "sommets_dehors_max": max(r["m4"]["sommets_dehors"] for r in res),
               "pose": pose(r4), "sommet": r4["m4"]["sommet"], "tenu": all(r["m4"]["sommets_dehors"] == 0 for r in res)},
        "M5": {"paires_max": r5["m5"]["paires_qui_se_coupent"], "pose": pose(r5), "exemples": r5["m5"]["exemples"],
               "tenu": all(r["m5"]["paires_qui_se_coupent"] == 0 for r in res)},
    }


def contrainte_5(sortie: Path, zone: str, res: list[dict], maillage, e_min: float) -> dict:
    """M2 et M3 aux secteurs étroits nommés, à la flexion maximale admissible de la grille, niveaux 2 et 3."""
    import numpy as np
    secteur, et = maillage["secteur"], maillage["etiquette"]
    out = {"secteurs": list(sp.SECTEURS_ETROITS.get(zone, ())), "exigence_M2_cm": e_min, "niveaux": []}
    for k in sp.NIVEAUX:
        grille = [r for r in res if r["origine"] == "grille" and r["niveau"] == k]
        j = sorted({d for r in grille for d in r["q"]})
        if len(j) != 1:
            out["niveaux"].append({"k": k, "note": "zone à plusieurs DDL : pas de « flexion maximale » unique"})
            continue
        rmax = max(grille, key=lambda r: r["q"].get(j[0], 0.0))
        z = np.load(sortie / "resultats" / f"{rmax['id']}.npz")
        par = []
        for s in out["secteurs"]:
            m = secteur == s
            libre = m & (et == 0)
            i = int(np.nonzero(m)[0][np.argmin(z["m2"][m])])
            par.append({"secteur": s, "sommets": int(m.sum()), "sommets_libres": int(libre.sum()),
                        "M2_min_cm": round(float(z["m2"][m].min()), 4), "sommet": i,
                        "M2_tenu": bool(z["m2"][m].min() >= e_min),
                        "M3_sommets_libres_dedans": int((z["m3"][libre] > 0).sum()),
                        "M3_tenu": bool((z["m3"][libre] > 0).sum() == 0),
                        "M3_sommets_de_bande_dedans_info": int((z["m3"][m & (et > 0)] > 0).sum())})
        out["niveaux"].append({"k": k, "pose": {"id": rmax["id"], "q": rmax["q"]}, "ddl": j[0],
                               "flexion_max_deg": rmax["q"].get(j[0]), "secteurs": par})
    out["M2_tenu"] = all(s["M2_tenu"] for n in out["niveaux"] for s in n.get("secteurs", []))
    out["M3_tenu"] = all(s["M3_tenu"] for n in out["niveaux"] for s in n.get("secteurs", []))
    return out


def par_composante(sortie: Path, maillage, res: list[dict], e_min: float) -> list[dict]:
    """Les pires valeurs de M2, M3 et M4 par composante connexe de la nappe (la manche, les plaques), toutes poses de la
    passe, avec la pose ; et ce que la pose de référence montre déjà (ossature hors de la silhouette, § 2.4)."""
    import numpy as np
    V, F, et = maillage["V"], maillage["F"], maillage["etiquette"]
    comp = sp.composantes(len(V), sp.aretes(F), np.ones(len(V), bool))
    ordre = sorted(np.unique(comp).tolist(), key=lambda c: -int((comp == c).sum()))
    out = []
    for n, c in enumerate(ordre):
        mm = comp == c
        lib = mm & (et == 0)
        pire = {"M2": (np.inf, None, None), "M3": (0, None), "M4": (0, None)}
        for r in res:
            z = np.load(sortie / "resultats" / f"{r['id']}.npz")
            v = float(z["m2"][mm].min())
            if v < pire["M2"][0]:
                pire["M2"] = (v, r["id"], r["q"])
            k3 = int((z["m3"][lib] > 0).sum())
            if k3 > pire["M3"][0]:
                pire["M3"] = (k3, r["id"])
            k4 = int((~z["m4_dedans"][mm]).sum())
            if k4 > pire["M4"][0]:
                pire["M4"] = (k4, r["id"])
        out.append({"composante": n, "sommets": int(mm.sum()), "zone": int((mm & (et == 0)).sum()),
                    "bande_A": int((mm & (et == 1)).sum()), "bande_B": int((mm & (et == 2)).sum()),
                    "secteurs": np.bincount(maillage["secteur"][mm], minlength=ce.REGLE["secteurs"]).tolist(),
                    "M2_min_cm": round(pire["M2"][0], 4), "M2_pose": pire["M2"][1], "M2_tenu": pire["M2"][0] >= e_min,
                    "M3_sommets_libres_dedans_max": pire["M3"][0], "M3_pose": pire["M3"][1],
                    "M4_sommets_dehors_max": pire["M4"][0], "M4_pose": pire["M4"][1]})
    return out


def contradictions_reference(sortie: Path, maillage, e_min: float) -> dict:
    """À la pose de référence, la nappe EST la silhouette : un sommet à moins de e_min d'une pièce y est une
    contradiction de l'ossature (§ 2.4 : pièce hors de la silhouette), pas un défaut des poids."""
    import numpy as np
    z = np.load(sortie / "resultats" / "reference.npz")
    noms = json.loads((sortie / "resultats" / "reference.json").read_text(encoding="utf-8"))["noms_sites"]
    bad = np.nonzero(z["m2"] < e_min)[0]
    sites = {}
    for i in bad.tolist():
        s = noms[int(z["m2_site"][i])]
        sites.setdefault(s, []).append(float(z["m2"][i]))
    et = maillage["etiquette"]
    return {"sommets_sous_e_min": int(len(bad)), "dont_bandes": int((et[bad] > 0).sum()),
            "par_site": {s: {"sommets": len(v), "M2_min_cm": round(min(v), 4)} for s, v in sorted(sites.items())},
            "lecture": "§ 2.4 : la peau au repos est la silhouette ; une pièce à moins de e_min (ou dedans) y sort "
                       "déjà de la silhouette — contradiction de l'ossature (pièce D13 provisoire), publiée en tête"}


def assembler(sortie: Path, zone: str, taches: list[dict], registres: dict, env_cache: str) -> dict:
    import numpy as np
    meta = json.loads((sortie / "maillage.json").read_text(encoding="utf-8"))
    maillage = np.load(sortie / "maillage.npz")
    res = []
    for t in taches:
        f = sortie / "resultats" / f"{t['id']}.json"
        if not f.is_file():
            raise SystemExit(f"résultat manquant : {f}")
        res.append(json.loads(f.read_text(encoding="utf-8")))
    e_min = sp.e_min_cm()
    m = ce.marge()
    grille = {k: [r for r in res if r["origine"] == "grille" and r["niveau"] == k] for k in sp.NIVEAUX}
    niveaux = {f"niveau_{k}": resume_niveau(v, e_min) for k, v in grille.items()}
    n2, n3 = niveaux["niveau_2"], niveaux["niveau_3"]
    variation = {"M2_cm": round(n3["M2"]["min_cm"] - n2["M2"]["min_cm"], 4),
                 "M3_profondeur_cm": round(n3["M3"]["profondeur_max_cm"] - n2["M3"]["profondeur_max_cm"], 4),
                 "M4_corps_cm": round(n3["M4"]["corps_min_cm"] - n2["M4"]["corps_min_cm"], 4)}
    conv = all(abs(v) <= ce.REGLE["seuil_carte_cm"] for v in variation.values())
    prudent = {"M2": n3["M2"]["min_cm"] - abs(variation["M2_cm"]) >= e_min}
    table = [r for r in res if r["origine"] == "table"]
    ref = [r for r in res if r["origine"] == "reference"]
    m6 = [dict(x, pose={"id": r["id"], "q": r["q"]}) for r in table for x in r["m6"]]
    m6_pire = min(m6, key=lambda x: x["min_cm"]) if m6 else None
    passe = [r for r in res if r["origine"] in ("grille", "table")]
    cpu = [r["cpu_s"] for r in passe]
    mur = [r["mur_s"] for r in passe]
    par_mesure = {k: round(statistics.mean(r["cpu_par_mesure_s"][k] for r in passe), 4)
                  for k in passe[0]["cpu_par_mesure_s"]}
    n_sommets = int(meta["sommets"]["total"])
    charges = sorted({(r["pid"], r["chargement_contexte"]["cpu_s"], r["chargement_contexte"]["mur_s"]) for r in res})
    cout_pose = statistics.mean(cpu)
    zones = json.loads(sp.ARTEFACT_ZONES.read_text(encoding="utf-8"))["zones"]
    noeuds = {z: sum(c["noeuds_zone"] for c in v["attribuee"]["cotes"].values()) for z, v in zones.items()}
    sommets_estimes = {z: round(n_sommets * noeuds[z] / noeuds[zone]) for z in noeuds}
    c5 = contrainte_5(sortie, zone, res, maillage, e_min)
    verdict = {k: n3[k]["tenu"] and n2[k]["tenu"] for k in ("M1", "M2", "M3", "M4", "M5")}
    verdict["M6_entrees_au_verdict"] = all(x["tenu"] for x in m6 if x["m6_au_verdict"])
    verdict["contrainte_5_M2"] = c5["M2_tenu"]
    verdict["contrainte_5_M3"] = c5["M3_tenu"]
    verdict["arret"] = ("contrainte 5 : M2 échoue aux secteurs étroits — la passe s'arrête, décision de Pepper"
                        if not c5["M2_tenu"] else
                        "§ 4 : un échec au niveau 3 est publié, la passe s'arrête, la suite est une décision"
                        if not all(verdict[k] for k in ("M1", "M2", "M3", "M4", "M5")) else None)
    anomalies = {"chair_d_un_troisieme_segment_dans_la_zone_publiee":
                 meta["zone_publiee_chair_d_un_troisieme_segment_non_maillee"],
                 "ossature_hors_silhouette_a_la_reference": contradictions_reference(sortie, maillage, e_min),
                 "nappe_en_plusieurs_composantes": meta["composantes_finales"]}
    out = {
        "ticket": "FR3DV2-24", "phase": "2 — passe Blender, phase 0 (pilote)", "zone": zone,
        "section": "§ 4 et § 9.2 de docs/FR3DV2-24-sous-couche.md", "script": "fr3d/blender/sous_couche.py",
        "lanceur": "fr3d/blender/sous_couche_lancer.py", "module": "fr3d/checks/sous_couche_passe.py",
        "paire": meta["paire"], "a_b": meta["a_b"],
        "verdict": verdict, "anomalies_en_tete": anomalies,
        "parametres": {"B5": eb.empreinte_b5()},
        "regle": {"h_cm": ce.REGLE["h_cm"], "arete_cible_cm": ce.REGLE["h_cm"], "bande_cm": ce.REGLE["h_cm"],
                  "e_min_cm": e_min, "e_min_source": "sections_charnieres.json revision2.marge_cm",
                  "marge_fixe_cm": m, "seuil_jeux_cm": 2 * m, "seuil_convergence_cm": ce.REGLE["seuil_carte_cm"],
                  "skinning": "quaternions duaux", "poids": "w = 1 dans les bandes, harmonique (Laplacien cotangent) "
                                                          "dans la zone, w_B = 1 − w_A",
                  "poses_de_grille": "J tel que publié dans le cache (absent = 0), les autres DDL à la pose de "
                                     "référence ; poses de la table telles que publiées (pose complète)"},
        "cache_phase_1": {"dossier": str(env_cache), "bundle_sha256": meta["bundle_sha256"]},
        "maillage": {k: meta[k] for k in ("sommets", "topologie", "aretes_cm", "poids", "delaunay", "remaillage",
                                          "composantes_de_zone", "composantes_de_nappe", "composantes_finales",
                                          "composantes_sans_bande", "recoupement_zones_sous_couche")},
        "poses": {"grille_niveau_2": len(grille[2]), "grille_niveau_3": len(grille[3]), "table": len(table),
                  "total_passe": len(passe), "reference_controle": len(ref)},
        "mesures": niveaux,
        "variation_2_3": variation, "convergence": conv, "regle_prudente": prudent,
        "reference": {"M2_min_cm": ref[0]["m2"]["min_cm"] if ref else None,
                      "M3_sommets_libres_dedans": ref[0]["m3"]["sommets_libres_dedans"] if ref else None,
                      "M4_sommets_dehors": ref[0]["m4"]["sommets_dehors"] if ref else None,
                      "M5_paires": ref[0]["m5"]["paires_qui_se_coupent"] if ref else None},
        "table": {"resume": resume_niveau(table, e_min) if table else None,
                  "M6": {"exigence_cm": 2 * m, "entrees": m6, "pire": m6_pire,
                         "tenu_entrees_au_verdict": all(x["tenu"] for x in m6 if x["m6_au_verdict"]),
                         "tenu_toutes": all(x["tenu"] for x in m6)}},
        "contrainte_5": c5,
        "par_composante": par_composante(sortie, maillage, passe, e_min),
        "couts": {
            "sommets_de_la_zone": n_sommets,
            "par_pose": {"cpu_moyen_s": round(cout_pose, 4), "cpu_median_s": round(statistics.median(cpu), 4),
                         "cpu_max_s": round(max(cpu), 4), "cpu_min_s": round(min(cpu), 4),
                         "mur_moyen_s": round(statistics.mean(mur), 4), "poses": len(cpu),
                         "cpu_moyen_par_mesure_s": par_mesure,
                         "cpu_par_sommet_us": round(cout_pose / n_sommets * 1e6, 2)},
            "chargement_par_processus": [{"pid": p, "cpu_s": c, "mur_s": w} for p, c, w in charges],
            "scene": meta["duree_scene"], "maillage": meta["duree_maillage"],
            "note": "le coût par pose (DQS + M1 à M6) et celui du maillage sont séparés : l'extrapolation dépend du "
                    "premier seulement ; scène et chargement sont fixes par processus",
            "extrapolation_8_processus": {
                "cout_par_pose_du_coude": sp.extrapoler(cout_pose, n_sommets, None),
                "a_l_echelle_des_sommets": {
                    "sommets_estimes": sommets_estimes,
                    "estimation": "sommets du coude × (nœuds de zone de la zone / nœuds de zone du coude), "
                                  "zones_sous_couche.json ; le coût par pose est supposé proportionnel aux sommets",
                    "zones": sp.extrapoler(cout_pose, n_sommets, sommets_estimes)}},
        },
        "processus": registres,
    }
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--zone", required=True)
    p.add_argument("--sortie", required=True)
    p.add_argument("--env-cache", dest="env_cache", required=True)
    p.add_argument("--refs", required=True)
    p.add_argument("--bundle", required=True)
    p.add_argument("--processus", type=int, default=PROCESSUS_MAX)
    p.add_argument("--ecrire", action="store_true", help="écrire fr3d/articulations/sous_couche_<zone>.json")
    p.add_argument("--seulement-prep", dest="seulement_prep", action="store_true",
                   help="s'arrêter après le maillage (registre « prep » écrit)")
    p.add_argument("--avec-troisieme-segment", dest="avec_troisieme", action="store_true",
                   help="(passe 2, diagnostic) mailler aussi la peau de zone d'un troisième segment ; jamais --ecrire")
    a = p.parse_args(argv)
    if a.avec_troisieme and a.ecrire:
        p.error("--avec-troisieme-segment est un diagnostic : il n'écrit pas l'artefact publié")
    if not 1 <= a.processus <= PROCESSUS_MAX:
        p.error(f"--processus entre 1 et {PROCESSUS_MAX}")
    sortie = Path(a.sortie).resolve()
    sortie.mkdir(parents=True, exist_ok=True)
    commun = ["--zone", a.zone, "--sortie", str(sortie), "--env-cache", a.env_cache]
    registres = {}
    if not (sortie / "maillage.json").is_file():
        registres["prep"] = executer([["--mode", "prep", *commun, "--refs", a.refs, "--bundle", a.bundle,
                                       *(["--avec-troisieme-segment"] if a.avec_troisieme else [])]], "prep", sortie)
    if a.seulement_prep:
        return 0
    meta = json.loads((sortie / "maillage.json").read_text(encoding="utf-8"))
    taches = sp.poses_de_la_passe(a.env_cache, a.zone)
    taches.append({"id": "reference", "origine": "reference", "niveau": None, "q": meta["q_ref"],
                   "ddl_J": taches[0]["ddl_J"]})
    journal(f"{a.zone} : {len(taches) - 1} poses de passe + la pose de référence, {meta['sommets']['total']} sommets")
    (sortie / "lots").mkdir(exist_ok=True)
    lots = []
    for i in range(a.processus):
        part = taches[i::a.processus]
        f = sortie / "lots" / f"travail_{i}_taches.json"
        f.write_text(json.dumps(part, ensure_ascii=False), encoding="utf-8")
        lots.append(["--mode", "travail", *commun, "--taches", str(f)])
    registres["travail"] = executer(lots, "travail", sortie)
    out = assembler(sortie, a.zone, taches, registres, a.env_cache)
    cible = sp.artefact(a.zone) if a.ecrire else sortie / f"sous_couche_{a.zone.split('.')[0]}.json"
    cible.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    journal(f"écrit : {cible}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
