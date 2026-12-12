"""FR3DV2-27 § 34.5 — mesures de la planche finale (clôture). Reprend `planche_s32_mesures.py` de la branche
d'exploration (pose 1, pose 2, poing sur le modèle à éventail ; outil de planche seul, aucun palier d'adduction) et
ajoute le GABARIT : la main au repos, vue de la paume, avec le centre de la CMC 1, le centre de la MCP 2 et le bout de
l'index (`gabarit_cmc1_mcp2_s34.mesurer`), pour la comparaison côte à côte avec la photo de Tony (« mesure photo Tony,
gabarit index de l'autre main »).

    python fr3d/checks/planche_s34_mesures.py <racine> <sortie.json (chemin absolu)>
"""
import importlib.util
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.abspath(sys.argv[2])
_spec = importlib.util.spec_from_file_location("planche_s31_mesures", os.path.join(ICI, "planche_s31_mesures.py"))
S31 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S31)     # chdir + sys.path sur <racine>

from fr3d.articulations import b5_main as B5  # noqa: E402
from fr3d.checks import arche_flexion as A  # noqa: E402
from fr3d.checks import eventail as E  # noqa: E402
from fr3d.checks import gabarit_cmc1_mcp2_s34 as G  # noqa: E402
from fr3d.checks import mesure_eventail as ME  # noqa: E402
from fr3d.checks import mesure_pouce_enroule as MP  # noqa: E402
from fr3d.checks import pivot_mobile as PM  # noqa: E402
from fr3d.checks import pose1_index_s31 as P1  # noqa: E402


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


def gabarit() -> dict:
    """La main au repos (pouce au neutre, doigts droits) : C, MCP 2, bout de l'index, et les chiffres du gabarit."""
    p = B5.PARAMS
    pose = {}
    ci = B5.centres_doigt("index", p)
    return {"angles": None, "pose": pose, "cible_monde": list(ci["mcp"]), "centres": S31.centres(pose, p),
            "mcp2": list(ci["mcp"]), "bout_index": list(ci["bout"]), "C_repos": list(B5.local(p.cmc)),
            "mesure": G.mesurer(p), "recul": G.recul_vers_1(p), "penetrations": []}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sha = os.popen(f'git -C "{S31.RACINE}" rev-parse --short HEAD').read().strip()
    lib = S31.libelles()
    lib["amplitude_pivot_cm"] = round(PM.amplitude_engagee(), 4)
    lib["phi_plafond_deg"] = PM.phi_plafond()
    r1 = P1.mesurer()
    lib["pose1_index_s31_cm"] = r1["distance_cm"]
    out = {"racine_sha": sha, "pose1": S31.pose1(), "pose2": S31.pose2(), "poing": poing(), "gabarit": gabarit(),
           "libelles": lib}
    with open(SORTIE, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print(json.dumps({k: (v if k in ("racine_sha", "libelles") else {x: v[x] for x in v if x not in ("pose", "centres")})
                      for k, v in out.items()}, ensure_ascii=False, default=str)[:3000])
