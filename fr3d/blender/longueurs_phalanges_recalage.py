"""FR3DV2-29 § 6 (complément pour lecture, hors de la méthode des §§ 1 à 5) — le recalage de FR3DV2-26
(`recalage_main.py`, inchangé) REJOUÉ sur une B5 aux doigts allongés : la pose est réajustée aux longueurs, au lieu de
garder les angles de S1 (ajustés à des doigts courts). Rien n'est écrit dans B5 : les centres sont modifiés le temps du
processus (`CentresModifies`) et les points de peau sont déformés comme en S2 (`deformer`).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/longueurs_phalanges_recalage.py -- \
        --facteurs '{"index": 1.08, ...}' --dossier <dossier de travail> \
        --bundle <…> --cache <…> --peau <out/surface/r1_doigts_L> --sortie <recalage.json>
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import numpy as np  # noqa: E402

from fr3d.blender import longueurs_phalanges as LPB  # noqa: E402
from fr3d.blender import recalage_main as RM  # noqa: E402


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    facteurs = json.loads(argv[argv.index("--facteurs") + 1])
    dossier = Path(argv[argv.index("--dossier") + 1])
    peau = argv[argv.index("--peau") + 1]
    dossier.mkdir(parents=True, exist_ok=True)
    z = np.load(peau + ".npz", allow_pickle=True)
    jp = json.loads(Path(peau + ".json").read_text(encoding="utf-8"))
    os_p = np.array(RM.os_des_pieces(jp["noms_pieces"]))[z["piece"]]
    P2 = LPB.deformer(z["P"].astype(float), os_p, facteurs)
    cible = dossier / "peau_deformee"
    np.savez(str(cible) + ".npz", **{**{k: z[k] for k in z.files}, "P": P2})
    shutil.copy(peau + ".json", str(cible) + ".json")
    reste = []
    i = 0
    while i < len(argv):
        if argv[i] in ("--facteurs", "--dossier"):
            i += 2
            continue
        reste.append(str(cible) if argv[i - 1] == "--peau" else argv[i])
        i += 1
    sys.argv = [sys.argv[0], "--"] + reste
    print(f"[longueurs/recalage] facteurs {facteurs}", flush=True)
    with LPB.CentresModifies(facteurs):
        RM.main()


if __name__ == "__main__":
    main()
