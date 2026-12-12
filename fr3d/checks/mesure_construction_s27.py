"""FR3DV2-27 § 27.3 : les mesures complètes, avant / après la construction (abduction CMC 43°, paume en trois zones,
MC5 mobile). Le MÊME script tourne sur l'arbre d'avant (fdaf1cd : l'arche MC5 avec abduction n'y existe qu'en mémoire,
via `mesure_kapandji10_suite`) et sur l'arbre d'après — il ne lit que ce qui existe dans les deux.

- pose 1 (pouce couché, pulpe au niveau des têtes du majeur et de l'annulaire, § 26.1) : distance résiduelle ;
- pose 2 (pulpe du pouce contre pulpe de l'annulaire, MCP de l'annulaire 90°, § 26.2 / § 27.1) ;
- recouvrement pouce / auriculaire (§ 22.4 : auriculaire MCP 90°, IPP 0-100 × IPD 0-70, 88 poses), pouce à sa meilleure
  pose vers la base de l'auriculaire, SANS arche et avec l'arche de MC5 (MC4 fixe) : grille de CMC 5 dans les
  amplitudes de Buffi ; pénétrations à ces poses (`Main.penetrations_tout`, profondeur en cm) ;
- modèle du § 24 (éventail k 31, MC1 48 / 39, arche engagée, pivot mobile) : oppositions × 1,0 et poing (auriculaire
  enroulé), pénétrations paire par paire (`eventail.interpenetrations`) ;
- balayage du domaine du pouce (B5 seul, pivot mobile seul, modèle § 24 ; × 0,9 / 1,0 / 1,1) : pénétration max de
  chaque paire qui touche une pièce de paume ou le manchon de CMC.

    python -m fr3d.checks.mesure_construction_s27 <sortie.json> [--processus N] [--planche "f5|r5|d5,..."]
"""
from __future__ import annotations

import itertools
import json
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from fr3d.articulations import b5_main as B5
from fr3d.checks import arche_flexion as A
from fr3d.checks import eventail as E
from fr3d.checks import main as cm
from fr3d.checks import mesure_eventail as ME
from fr3d.checks import mesure_kapandji10_suite as S
from fr3d.checks import mesure_pouce_enroule as MP
from fr3d.checks import pivot_mobile as PM
from fr3d.checks.collisions import profondeur

RACINE = Path(__file__).resolve().parents[2]
BUFFI_MC5 = (14.67, 27.30, 11.37)   # étendues de Buffi 2013 (l'abduction 11,37 : ÉCARTÉE au § 28.3, pénétration)
RETENU_MC5 = (14.67, 27.30, 4.12)   # § 28.3 : le réglage retenu, abduction limitée au contact (B5.butees_cmc5)
F5 = (0.0, 7.335, 14.67)
R5 = (0.0, 13.65, 27.30)
D5 = (0.0, 5.685, 11.37)


def arche5(f5, r5, d5) -> dict:
    """MC5 seul (MC4 fixe) ; dict lisible par l'arbre d'avant (déviation en mémoire) et d'après (native)."""
    return {"auriculaire": {"flexion": float(f5), "rotation": float(r5), "deviation": float(d5)}} if (f5 or r5 or d5) \
        else {}


def t_pose1(_):
    m = S.Main(cible="majeur_annulaire")
    r = m.meilleure()
    return ("pose1",), {**S._arr(r), "penetrations": m.penetrations_tout(r[:4])}


def t_pose2(_):
    from fr3d.checks import pose2_pouce_annulaire as P2
    return ("pose2",), P2.mesurer()


def t_arche(arg):
    f5, r5, d5 = arg
    m = S.Main(arche=arche5(f5, r5, d5))
    r = m.meilleure()
    pose = m.pose(r[:4])
    grille = {f"ipp{a:g}_ipd{b:g}": PM.recouvrement_auriculaire({"pouce": pose["pouce"]}, m.p, 90.0, a, b)["recouvrement_cm"]
              for a in range(0, 101, 10) for b in range(0, 71, 10)}
    return ("arche", f5, r5, d5), {
        "pouce_vers_base_auriculaire": S._arr(r), "distance_bases_cm": round(S.distance_bases(m.arche, m.p), 3),
        "recouvrement_88": {"max_cm": max(grille.values()), "min_cm": min(grille.values()),
                            "n_poses_positives": sum(1 for v in grille.values() if v > 0),
                            "pose_max": max(grille, key=grille.get)},
        "penetrations": m.penetrations_tout(r[:4])}


# FR3DV2-27 § 31.2 (DÉCISION DE PEPPER) : l'indicateur du recouvrement pouce / auriculaire est FIGÉ sur une pose
# définie du pouce — plus de « meilleure pose vers la base de l'auriculaire » cherchée à chaque run (`t_arche`, gardée
# pour rejouer les artefacts des § 27-29). Pose « pouce sur auriculaire » (angles depuis le neutre) trouvée au § 30.3
# par balayage de 7 371 poses dans les butées ; MC5 au réglage retenu (14,67 / 27,30 / 4,12).
POSE_FIGEE_POUCE_AURICULAIRE = {"cmc_flexion": 26.5, "cmc_abduction": 43.0, "pouce_mcp": 50.42, "pouce_ip": 20.12}


def t_pose_figee(_=None):
    """§ 31.2 : recouvrement (§ 22.4, 88 poses de l'auriculaire) et pénétrations (toutes les paires de B5) à la pose
    figée — aucune recherche."""
    m = S.Main(arche=arche5(*RETENU_MC5))
    a = [POSE_FIGEE_POUCE_AURICULAIRE[c] for c in S.CLES]
    pose = m.pose(a)
    g = {f"ipp{x}_ipd{y}": PM.recouvrement_auriculaire({"pouce": pose["pouce"]}, m.p, 90.0, x, y)["recouvrement_cm"]
         for x in range(0, 101, 10) for y in range(0, 71, 10)}
    return ("pose_figee",), {"pose_pouce": dict(POSE_FIGEE_POUCE_AURICULAIRE), "cmc5": list(RETENU_MC5),
                             "recouvrement_88": {"min_cm": min(g.values()), "max_cm": max(g.values()),
                                                 "n_au_moins_1cm": sum(v >= 1.0 for v in g.values()),
                                                 "n_poses": len(g), "pose_min": min(g, key=g.get)},
                             "penetrations": m.penetrations_tout(a)}


def t_s24(arg):
    doigt = arg
    _, r = ME.tache((E.K_RETENU_DEG, E.MC1_RETENU_DEG, doigt, 1.0))
    return ("s24", doigt), {"exacte": r["exacte"], "residu_cm": r["residu_cm"],
                            "cmc_abduction_deg": r.get("cmc_abduction_deg"),
                            "penetrations": [MP._court(x) for x in r["interpenetrations"]]}


def t_poing(_):
    k, p = E.modele_retenu()
    return ("poing",), MP.poing(k, MP.PLEIN, p)


def _posees(modele, pose, p, arche):
    if modele == "s24":
        return E.pieces_posees(pose, arche, p)
    if modele == "pm":
        return PM.pieces_posees(pose, None, p)
    return cm.poser(pose, "L", p, B5.pieces("L", p))


def t_balayage(arg):
    modele, k = arg
    p0 = B5.avec_longueur(B5.PARAMS.longueur_main * k)
    arche = None
    if modele == "s24":
        kk, p = E.modele_retenu(p0)
        arche = A.configurations()[ME.ARCHE]
        E.installer(kk, ME.amplitude_figee(k), arche)
    elif modele == "pm":
        p = p0
        PM.installer(PM.configurations(p)["pivot_mobile"], None)
    else:
        p = p0
    pire = {}
    for phi in np.linspace(-p.butee_cmc("extension"), p.butee_cmc("flexion"), 9):
        for al in np.linspace(-p.butee_cmc("adduction"), p.butee_cmc("abduction"), 13):
            pose = {"pouce": {"cmc_flexion": float(phi), "cmc_abduction": float(al), "pouce_mcp": 0.0, "pouce_ip": 0.0}}
            pos = _posees(modele, pose, p, arche)
            vis = [(n, o, m) for n, o, m in pos if cm.nom_brut(n).startswith(("paume", "pouce_cmc_manchon"))]
            autres = [(n, o, m) for n, o, m in pos]
            for na, oa, ma in vis:
                for nb, ob, mb in autres:
                    if oa == ob or na >= nb and cm.nom_brut(nb).startswith(("paume", "pouce_cmc_manchon")):
                        continue
                    if not ("manchon" in na or "manchon" in nb or "thenar" in na or "thenar" in nb
                            or "pouce" in ob or "pouce" in oa):
                        continue
                    if cm.collision(ma, mb):
                        y, z = sorted((cm.nom_brut(na), cm.nom_brut(nb)))
                        c = f"{y} / {z}"
                        d = profondeur(ma, mb)
                        if d > pire.get(c, (0.0,))[0]:
                            pire[c] = (round(d, 4), round(float(phi), 2), round(float(al), 2))
    if modele == "s24":
        E.desinstaller()
    elif modele == "pm":
        PM.desinstaller()
    return ("balayage", modele, k), {c: {"penetration_cm": v[0], "cmc_flexion": v[1], "cmc_abduction": v[2]}
                                     for c, v in sorted(pire.items(), key=lambda kv: -kv[1][0])}


def lancer(arg):
    return {"pose1": t_pose1, "pose2": t_pose2, "arche": t_arche, "s24": t_s24, "poing": t_poing,
            "balayage": t_balayage, "pose_figee": t_pose_figee}[arg[0]](arg[1] if len(arg) > 1 else None)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv
    sortie = Path(a[1])
    n = int(a[a.index("--processus") + 1]) if "--processus" in a else 8
    t0 = time.time()
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RACINE, capture_output=True, text=True).stdout.strip()
    if "--planche" in a:   # FR3DV2-27 § 28.6 : ce que lit la planche seulement (poses 1 et 2, arches données)
        arches = [tuple(float(y) for y in x.split("|")) for x in a[a.index("--planche") + 1].split(",")]
        taches = [("pose1",), ("pose2",)] + [("arche", x) for x in arches]
    else:
        taches = [("pose1",), ("pose2",), ("poing",)] + [("s24", d) for d in ("index", "annulaire", "auriculaire")]
        taches += [("arche", x) for x in itertools.product(F5, R5, D5)]
        taches += [("balayage", (m, k)) for m in ("commite", "pm", "s24") for k in (0.9, 1.0, 1.1)]
    out = {"commit": sha, "butees_cmc": dict(B5.PARAMS.butees_cmc), "resultats": {}}
    with Pool(n, maxtasksperchild=2) as pool:
        for k, r in pool.imap_unordered(lancer, taches):
            out["resultats"]["|".join(str(x) for x in k)] = r
            print(k, round(time.time() - t0, 1), flush=True)
    out["duree_s"] = round(time.time() - t0, 1)
    sortie.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print("écrit", sortie, out["duree_s"])


if __name__ == "__main__":
    main()
