"""FR3DV2-24, phase 1 — lanceur du balayage des enveloppes, en parallèle (Python standard ; lance Blender).

    python fr3d/blender/enveloppes_lancer.py --refs C:/Sessions/_refs/fr3dv2-dummy13 \
        --bundle <dossier>/human_base_meshes_bundle.blend --mesures fr3d/articulations/enveloppes.json --processus 12

Étapes (docs/FR3DV2-24-enveloppes.md § 9) :
1. `prep` (Blender) : ossature, sites, champs, silhouette, pose de référence -> out/enveloppes/cache.* ;
2. tâches (Blender, en parallèle) : chaque paire de compression, niveaux 0 à 2 (et 3 pour les paires du segment de
   raffinement), par tranches de poses — une tâche ne dépend d'aucune autre (niveaux emboîtés, minima cumulés) ;
3. `final --decision` : criblage et convergence selon la règle -> paires qui reçoivent le niveau 3 ;
4. tâches : niveau 3 de ces paires, et raffinement spatial (h / 2) des paires du segment de raffinement ;
5. `final` : assemblage selon la règle, marges, gabarits, cartes, vérification exacte, artefact.
Une tâche déjà faite (son fichier existe) n'est pas refaite : le lanceur reprend là où il s'est arrêté.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

from fr3d.checks import enveloppes as ce  # noqa: E402

BLENDER_DEFAUT = r"C:\dev\blender\blender-4.5.9-windows-x64\blender.exe"
SCRIPT = "fr3d/blender/enveloppes.py"
TRANCHE = 2000
LOURDS = {"thorax": 3.0, "bassin": 3.0, "cuisse.L": 2.0, "tete": 1.5, "cou": 1.5}


def journal(msg):
    print(f"[lanceur {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def blender(args, log):
    exe = os.environ.get("FR3D_BLENDER", BLENDER_DEFAUT)
    with open(log, "w", encoding="utf-8") as f:
        r = subprocess.run([exe, "-b", "--factory-startup", "--python-exit-code", "1", "--python", SCRIPT, "--", *args],
                           cwd=RACINE, stdout=f, stderr=subprocess.STDOUT)
    return r.returncode


def taches_niveau(cin, ref, specs, cles_niveaux):
    out = []
    for cle, niveaux in sorted(cles_niveaux.items()):
        sp = specs[cle]
        ids = sp["ddl"]
        arts = ce.articulations_du_chemin(cin, ids)
        poids = 0.3 + LOURDS.get(sp["a"], 1.0) + LOURDS.get(sp["b"], 1.0)
        for k in niveaux:
            n = len(ce.poses_nouvelles(ids, cin.ddls, k, ref["q"], arts))
            for t in range(max(1, math.ceil(n / TRANCHE))):
                out.append({"type": "niveau", "cle": cle, "k": k, "tranche": t, "debut": t * TRANCHE,
                            "fin": min(n, (t + 1) * TRANCHE), "cout": poids * max(1, min(n, (t + 1) * TRANCHE) - t * TRANCHE)})
    return out


def taches_affinage(resultats, cle, kmax):
    sys.path.insert(0, str(RACINE))
    n = 0
    for k in range(kmax + 1):
        for f in sorted(Path(resultats).glob(f"{cle.replace(' / ', '__').replace('.', '_')}__k{k}__t*.json")):
            n += len(json.loads(f.read_text(encoding="utf-8"))["poses"])
    taille = 1000
    return [{"type": "affinage", "cle": cle, "kmax": kmax, "tranche": t, "debut": t * taille,
             "fin": min(n, (t + 1) * taille), "cout": 8.0 * min(taille, n - t * taille)}
            for t in range(math.ceil(n / taille))]


def executer(taches, a, etiquette):
    """Répartit les tâches en lots (les plus coûteuses d'abord) et les fait faire par `processus` Blender en parallèle."""
    dossier = Path(a.cache)
    faites = {p.name for p in (dossier / "resultats").glob("*.json")}
    taches = [t for t in taches if (f"{t['cle'].replace(' / ', '__').replace('.', '_')}__k{t['k']}__t{t['tranche']}.json"
                                    if t["type"] == "niveau" else "") not in faites]
    if not taches:
        journal(f"{etiquette} : rien à faire (tâches déjà faites)")
        return
    taches = sorted(taches, key=lambda t: -t["cout"])
    total = sum(t["cout"] for t in taches)
    cible = total / (a.processus * 4)
    lots, lot, c = [], [], 0.0
    for t in taches:
        lot.append(t)
        c += t["cout"]
        if c >= cible:
            lots.append(lot)
            lot, c = [], 0.0
    if lot:
        lots.append(lot)
    journal(f"{etiquette} : {len(taches)} tâches en {len(lots)} lots, {a.processus} processus")
    (dossier / "lots").mkdir(parents=True, exist_ok=True)

    def faire(i):
        f = dossier / "lots" / f"{etiquette}_{i}.json"
        f.write_text(json.dumps(lots[i], ensure_ascii=False), encoding="utf-8")
        code = blender(["--mode", "travail", "--cache", str(dossier), "--resultats", str(dossier / "resultats"),
                        "--taches", str(f)], dossier / "lots" / f"{etiquette}_{i}.log")
        return i, code
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=a.processus) as pool:
        for i, code in pool.map(faire, range(len(lots))):
            if code != 0:
                raise SystemExit(f"lot {etiquette}_{i} en échec (code {code}) : {dossier / 'lots' / f'{etiquette}_{i}.log'}")
    journal(f"{etiquette} : fait en {time.time() - t0:.0f} s")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--refs", required=True)
    p.add_argument("--bundle", required=True)
    p.add_argument("--mesures", required=True)
    p.add_argument("--cache", default=str(RACINE / "out" / "enveloppes"))
    p.add_argument("--processus", type=int, default=12)
    p.add_argument("--jusqu-a", dest="jusqu_a", choices=("essai", "final"), default="final",
                   help="« essai » : s'arrêter après les tâches de l'essai de la règle d'arrêt (sans assemblage)")
    a = p.parse_args()
    dossier = Path(a.cache)
    (dossier / "resultats").mkdir(parents=True, exist_ok=True)
    t_debut = time.time()
    commun = ["--cache", str(dossier), "--refs", a.refs, "--bundle", a.bundle]
    if not (dossier / "cache.json").is_file():
        t0 = time.time()
        if blender(["--mode", "prep", *commun], dossier / "prep.log") != 0:
            raise SystemExit(f"prep en échec : {dossier / 'prep.log'}")
        journal(f"prep : {time.time() - t0:.0f} s")
    meta = json.loads((dossier / "cache.json").read_text(encoding="utf-8"))
    cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
    specs = ce.paires_calculees(cin)
    seg_af = ce.REGLE["segment_affinage"]
    plan0 = {c: list(range(ce.REGLE["niveau_production"] + 1)) + ([3] if seg_af in (sp["a"], sp["b"]) else [])
             for c, sp in specs.items()}
    executer(taches_niveau(cin, meta["ref"], specs, plan0), a, "niveaux")
    plan_f = dossier / "plan.json"
    if blender(["--mode", "final", "--decision", "--plan", str(plan_f), "--resultats", str(dossier / "resultats"),
                *commun], dossier / "decision.log") != 0:
        raise SystemExit(f"décision en échec : {dossier / 'decision.log'}")
    plan = json.loads(plan_f.read_text(encoding="utf-8"))
    journal(f"plan : {len(plan['retenues'])} paires retenues, niveau 3 pour {len(plan['niveau3'])}")
    executer(taches_niveau(cin, meta["ref"], specs, {c: [3] for c in plan["niveau3"] if 3 not in plan0[c]}), a, "niveau3")
    # essai de la règle d'arrêt (révision 5, § 3.7) : le niveau nommé pour les paires retenues du segment nommé, de son
    # côté seulement (enveloppes.faire_tache) ; le raffinement spatial (§ 3.6) n'est plus refait (révision 5, point 4)
    essai = {}
    for s, k in ce.REGLE["borne_superieure"].items():
        for c in plan["retenues"]:
            if s in (specs[c]["a"], specs[c]["b"]):
                essai.setdefault(c, []).append(k)
    executer(taches_niveau(cin, meta["ref"], specs, essai), a, "essai")
    if a.jusqu_a == "essai":
        journal(f"essai fait — durée totale {time.time() - t_debut:.0f} s")
        return
    if blender(["--mode", "final", "--resultats", str(dossier / "resultats"), "--mesures", a.mesures, *commun],
               dossier / "final.log") != 0:
        raise SystemExit(f"assemblage en échec : {dossier / 'final.log'}")
    journal(f"artefact écrit : {a.mesures} — durée totale {time.time() - t_debut:.0f} s")


if __name__ == "__main__":
    main()
