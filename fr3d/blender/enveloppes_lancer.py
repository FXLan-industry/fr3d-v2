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

Rejeu restreint (opt-in, FR3DV2-27) : `--segments main.L,doigts.L --reutiliser <ancien cache>`. Le `prep` est refait dans
le NOUVEAU cache (`--cache`), puis comparé à celui de l'ancien : tout site hors de `--segments` doit y être IDENTIQUE
(champs, points d'admissibilité et de contrôle), ainsi que la pose de référence, la concordance, les silhouettes et
les exclusions qui ne touchent pas `--segments` ; sinon le lanceur s'arrête (rien n'est réutilisé). Les résultats des
paires dont AUCUN des deux sites n'est dans `--segments` sont alors repris de l'ancien cache (liens physiques, fichiers
inchangés) ; les autres sont recalculés. La règle, la décision et l'assemblage sont ceux du balayage complet : seuls
les fichiers de résultats déjà valides sont repris. Sans ces options, le comportement est inchangé.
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
    n_de = {}   # (DDL, k) -> nombre de poses nouvelles : des paires partagent leurs DDL (cuisse.L : 7 paires sur A1)
    for cle, niveaux in sorted(cles_niveaux.items()):
        sp = specs[cle]
        ids = sp["ddl"]
        arts = ce.articulations_du_chemin(cin, ids)
        poids = 0.3 + LOURDS.get(sp["a"], 1.0) + LOURDS.get(sp["b"], 1.0)
        for k in niveaux:
            if (tuple(ids), k) not in n_de:
                n_de[(tuple(ids), k)] = len(ce.poses_nouvelles(ids, cin.ddls, k, ref["q"], arts))
            n = n_de[(tuple(ids), k)]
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


def comparer_prep(ancien: Path, nouveau: Path, segments: set) -> list[str]:
    """Les écarts entre deux `prep` HORS des sites de `segments` (vide = l'ancien cache est réutilisable pour eux)."""
    import numpy as np
    err = []
    ma = json.loads((ancien / "cache.json").read_text(encoding="utf-8"))
    mn = json.loads((nouveau / "cache.json").read_text(encoding="utf-8"))
    for k in ("ref", "concordance", "bundle_sha256", "volume_silhouette_cm3", "erreurs"):
        if ma.get(k) != mn.get(k):
            err.append(f"cache.json/{k} différent")
    hors = lambda e: not (set(e) & segments)  # noqa: E731
    ea = sorted(tuple(e) for e in ma["exclusions"] if hors(e))
    en = sorted(tuple(e) for e in mn["exclusions"] if hors(e))
    if ea != en:
        err.append(f"exclusions hors {sorted(segments)} différentes : {sorted(set(ea) ^ set(en))}")
    for s in set(ma["sites"]) | set(mn["sites"]):
        if s not in segments and ma["sites"].get(s) != mn["sites"].get(s):
            err.append(f"cache.json/sites/{s} différent")
    za, zn = np.load(ancien / "cache.npz"), np.load(nouveau / "cache.npz")
    for f in sorted(set(za.files) | set(zn.files)):
        site = f.split("|")[1] if f.split("|")[0] in ("champ", "pts_adm", "pts_ci") else None
        if site in segments:
            continue
        if f not in za.files or f not in zn.files or not np.array_equal(za[f], zn[f]):
            err.append(f"cache.npz/{f} différent")
    return err


def reprendre_resultats(ancien: Path, nouveau: Path, specs: dict, segments: set) -> tuple[int, int]:
    """Lie (lien physique) dans le nouveau cache les fichiers de résultats des paires qui ne touchent pas `segments`.
    -> (paires reprises, fichiers liés)."""
    hors = {nom_fichier(c) for c, sp in specs.items() if not ({sp["a"], sp["b"]} & segments)}
    (nouveau / "resultats").mkdir(parents=True, exist_ok=True)
    n = 0
    for f in (ancien / "resultats").iterdir():
        if f.name.split("__k")[0].split("__affinage")[0] in hors and not (nouveau / "resultats" / f.name).exists():
            os.link(f, nouveau / "resultats" / f.name)
            n += 1
    return len(hors), n


def niveaux_essai(plan: dict, specs: dict, plan0: dict, bornes: dict) -> dict:
    """FR3DV2-32 : niveaux de l'essai de la règle d'arrêt, par paire retenue d'un segment borné : TOUS les niveaux
    jusqu'à la borne qui ne sont pas déjà au plan (borne 5 : le 4 et le 5), pas la seule borne — un niveau ne porte que
    ses poses nouvelles (niveaux emboîtés) et l'assemblage passe par chacun. Les tâches déjà faites (fichier présent)
    sont ensuite sautées par `executer`."""
    essai = {}
    for s, k in bornes.items():
        for c in plan["retenues"]:
            if s in (specs[c]["a"], specs[c]["b"]):
                deja = set(plan0[c]) | ({3} if c in plan["niveau3"] else set())
                essai.setdefault(c, set()).update(kk for kk in range(k + 1) if kk not in deja)
    return {c: sorted(v) for c, v in essai.items()}


def nom_fichier(cle):
    return cle.replace(" / ", "__").replace(".", "_")


def tranches_manquantes(resultats, taches: list[dict]) -> list[str]:
    """FR3DV2-32 — garde de l'assemblage : les tâches de niveau attendues (`taches_niveau`, donc max(1, ⌈n / TRANCHE⌉)
    tranches numérotées 0..n−1 par niveau) dont le fichier de résultat manque, « paire niveau k tranche t ». Un niveau
    n'est complet qu'avec TOUTES ses tranches : une seule suffit à l'enregistrer dans `Resultats.niveaux`, et le p99
    serait alors calculé sur une partie des poses sans le dire."""
    return [f"{t['cle']} niveau {t['k']} tranche {t['tranche']}" for t in taches
            if not (Path(resultats) / f"{nom_fichier(t['cle'])}__k{t['k']}__t{t['tranche']}.json").is_file()]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--refs", required=True)
    p.add_argument("--bundle", required=True)
    p.add_argument("--mesures", required=True)
    p.add_argument("--cache", default=str(RACINE / "out" / "enveloppes"))
    p.add_argument("--processus", type=int, default=12)
    p.add_argument("--jusqu-a", dest="jusqu_a", choices=("essai", "final"), default="final",
                   help="« essai » : s'arrêter après les tâches de l'essai de la règle d'arrêt (sans assemblage)")
    p.add_argument("--segments", default=None,
                   help="rejeu restreint : sites dont les paires sont recalculées (virgules), avec --reutiliser")
    p.add_argument("--reutiliser", default=None,
                   help="rejeu restreint : ancien cache dont on reprend les paires hors --segments (prep comparé)")
    a = p.parse_args()
    if (a.segments is None) != (a.reutiliser is None):
        raise SystemExit("--segments et --reutiliser vont ensemble")
    if a.reutiliser is not None and Path(a.reutiliser).resolve() == Path(a.cache).resolve():
        raise SystemExit("--reutiliser doit être un autre cache que --cache (le prep y est refait)")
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
    if a.segments is not None:
        segs = {s.strip() for s in a.segments.split(",") if s.strip()}
        inconnus = segs - set(json.loads((dossier / "cache.json").read_text(encoding="utf-8"))["sites"])
        if inconnus:
            raise SystemExit(f"--segments : sites inconnus {sorted(inconnus)}")
        ecarts = comparer_prep(Path(a.reutiliser), dossier, segs)
        if ecarts:
            raise SystemExit("rejeu restreint REFUSÉ : le prep diffère hors de --segments :\n  " + "\n  ".join(ecarts))
        touchees = sorted(c for c, sp in specs.items() if {sp["a"], sp["b"]} & segs)
        n_hors, n_liens = reprendre_resultats(Path(a.reutiliser), dossier, specs, segs)
        journal(f"rejeu restreint {sorted(segs)} : prep identique hors de ces sites ; {len(touchees)} paires recalculées, "
                f"{n_hors} paires reprises ({n_liens} fichiers liés depuis {a.reutiliser})")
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
    essai = niveaux_essai(plan, specs, plan0, ce.REGLE["borne_superieure"])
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
