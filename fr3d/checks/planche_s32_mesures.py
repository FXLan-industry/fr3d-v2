"""FR3DV2-27 § 32.5 — mesures de la planche de l'état de la branche principale (partage 35 / 18, pivot réaligné).
Reprend `planche_s31_mesures.py` (pose 1, pose 2, libellés) ; le POING est posé et mesuré SUR LE MODÈLE À ÉVENTAIL
(k = 31°, MC1 48 / 39, pivot à l'amplitude figée, arche engagée) : paires pénétrantes / contrôlées et centres du
pouce dans ce modèle (relus par `planche_s32.py`). Ajoute aux libellés : amplitude du pivot, butées de la CMC 1 et
l'exploration de l'adduction (§ 33, branche séparée) si son JSON est donné.

    python fr3d/checks/planche_s32_mesures.py <racine> <sortie.json (chemin absolu)> [<exploration.json>]
"""
import importlib.util
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.abspath(sys.argv[2])
EXPLO = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else None
_spec = importlib.util.spec_from_file_location("planche_s31_mesures", os.path.join(ICI, "planche_s31_mesures.py"))
S31 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S31)     # chdir + sys.path sur <racine>

from fr3d.articulations import b5_main as B5  # noqa: E402
from fr3d.checks import arche_flexion as A  # noqa: E402
from fr3d.checks import eventail as E  # noqa: E402
from fr3d.checks import mesure_eventail as ME  # noqa: E402
from fr3d.checks import mesure_pouce_enroule as MP  # noqa: E402
from fr3d.checks import pivot_mobile as PM  # noqa: E402


def poing() -> dict:
    k, p = E.modele_retenu()
    pose = MP.pose_poing(MP.PLEIN)
    r = MP.poing(k, MP.PLEIN, p)
    E.installer(k, ME.amplitude_figee(1.0), A.configurations()[ME.ARCHE])
    try:
        c = S31.centres(pose, p)
        mcp = B5.transformations(pose, p, "L")["majeur_p1"].point(B5.centres_doigt("majeur", p)["mcp"])
    finally:
        E.desinstaller()
    return {"angles": None, "pose": pose, "cible_monde": list(mcp), "centres": c, "k_deg": k,
            "modele": "éventail k = 31°, MC1 48 / 39, pivot figé, arche engagée",
            "croisement_annulaire_auriculaire_cm": r["croisement_annulaire_auriculaire_cm"],
            "paires_penetrantes": len(r["paires"]), "paires_controlees": r["paires_controlees"],
            "penetrations": r["paires"]}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sha = os.popen(f'git -C "{S31.RACINE}" rev-parse --short HEAD').read().strip()
    lib = S31.libelles()
    lib["amplitude_pivot_cm"] = round(PM.amplitude_engagee(), 4)
    lib["phi_plafond_deg"] = PM.phi_plafond()
    if EXPLO:
        lib["exploration"] = json.load(open(EXPLO, encoding="utf-8"))
    out = {"racine_sha": sha, "pose1": S31.pose1(), "pose2": S31.pose2(), "poing": poing(), "libelles": lib}
    with open(SORTIE, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print(json.dumps({k: (v if k in ("racine_sha", "libelles") else {x: v[x] for x in v if x not in ("pose", "centres")})
                      for k, v in out.items()}, ensure_ascii=False, default=str)[:3000])
