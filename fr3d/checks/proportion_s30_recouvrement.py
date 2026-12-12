"""FR3DV2-27 § 30.3 (lecture seule) : le recouvrement pouce / auriculaire (§ 22.4, 88 poses, MC5 au réglage retenu
14,67 / 27,30 / 4,12) dans la géométrie corrigée du § 30, et d'où vient sa chute.

1. Variantes EN MÉMOIRE, chacune dans son processus (B5.PARAMS est un objet unique, lu par les valeurs par défaut des
   fonctions de B5 : on change son champ `cmc` en place ; la ligne du pouce de `SEGMENTS_BUCHHOLZ` est lue à l'appel) :
   « 5e1d2f4 » (u 2,6, Buchholz), « base seule » (u 2,0, Buchholz), « longueurs seules » (u 2,6, Cao), « § 30 »
   (u 2,0, Cao). Pour chacune : la meilleure pose vers la base de l'auriculaire (`mesure_construction_s27.t_arche`).
2. Borne par balayage (variante courante seulement) : le recouvrement MAXIMAL sur une grille de TOUTES les poses du
   pouce dans ses butées (CMC flexion-extension × abduction-adduction × MCP × IP), auriculaire MCP 90 et IPP = IPD = 0
   — pour vérifier que la chute n'est pas un effet de la « meilleure pose » choisie par l'indicateur.

    python -m fr3d.checks.proportion_s30_recouvrement <sortie.json>
"""
from __future__ import annotations

import itertools
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

VARIANTES = {"5e1d2f4": ((2.6, -3.7, 1.0), (0.251, 0.196, 0.158)),
             "base_seule": ((2.0, -3.7, 1.0), (0.251, 0.196, 0.158)),
             "longueurs_seules": ((2.6, -3.7, 1.0), (0.233, 0.179, 0.137)),
             "s30": ((2.0, -3.7, 1.0), (0.233, 0.179, 0.137))}


def _appliquer(nom):
    from fr3d.articulations import b5_main as B5
    cmc, seg = VARIANTES[nom]
    object.__setattr__(B5.PARAMS, "cmc", cmc)
    B5.SEGMENTS_BUCHHOLZ["pouce"] = seg
    return B5


def variante(nom):
    _appliquer(nom)
    from fr3d.checks import mesure_construction_s27 as M
    _, r = M.t_arche((14.67, 27.30, 4.12))
    return nom, r


def balayage(_):
    from fr3d.articulations import b5_main as B5
    from fr3d.checks import arche_flexion as A
    from fr3d.checks import mesure_construction_s27 as M
    from fr3d.checks import pivot_mobile as PM
    p = B5.PARAMS
    A.installer(M.arche5(14.67, 27.30, 4.12))
    meilleur = (-1.0, None)
    n = 0
    for f, a, mcp, ip in itertools.product(np.linspace(-p.butee_cmc("extension"), p.butee_cmc("flexion"), 9),
                                           np.linspace(-p.butee_cmc("adduction"), p.butee_cmc("abduction"), 13),
                                           np.linspace(0.0, p.butee("pouce_mcp"), 7),
                                           np.linspace(0.0, p.butee("pouce_ip"), 9)):
        pose = {"cmc_flexion": float(f), "cmc_abduction": float(a), "pouce_mcp": float(mcp), "pouce_ip": float(ip)}
        r = PM.recouvrement_auriculaire({"pouce": pose}, p, 90.0, 0.0, 0.0)
        n += 1
        if r["recouvrement_cm"] > meilleur[0]:
            meilleur = (r["recouvrement_cm"], {k: round(v, 2) for k, v in pose.items()}, r["superpose_cm"])
    return "balayage", {"n_poses": n, "recouvrement_max_cm": meilleur[0], "pose": meilleur[1],
                        "superpose_cm": meilleur[2]}


def lancer(arg):
    return balayage(None) if arg == "balayage" else variante(arg)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    out = {}
    with Pool(5, maxtasksperchild=1) as pool:
        for k, r in pool.imap_unordered(lancer, list(VARIANTES) + ["balayage"]):
            out[k] = r
            print(k, round(time.time() - t0, 1), flush=True)
    out["duree_s"] = round(time.time() - t0, 1)
    Path(sys.argv[1]).write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True, default=str) + "\n",
                                 encoding="utf-8")
    print("écrit", sys.argv[1], out["duree_s"])
