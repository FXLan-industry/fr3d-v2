"""FR3DV2-27 § 26.6 — planche à trois états : pose 1 obtenue (pouce couché, cible corrigée : têtes du majeur et de
l'annulaire), pose 2 obtenue (contact pouce / annulaire, annulaire MCP 90°), et les deux cibles photographiées en
vignettes (schémas tracés depuis les repères mesurés : le dépôt est public, les photos ne sont pas commitées). RENDU
SEUL : B5 n'est pas modifiée ; aucun build. B5 commité, butées actuelles.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_kapandji10_suite.py -- \
        --dossier <dossier> [--echantillons 32]

Poses LUES dans `fr3d/articulations/mesures_kapandji10_suite.json` ; distance relue avant rendu (≤ 1·10⁻³ cm, sinon
vue refusée). Mêmes caméra, couleurs et échelle que `planche_pivot_mobile.py`.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402

from fr3d.articulations import b4_poignet as B4  # noqa: E402
from fr3d.articulations import b5_main as B5  # noqa: E402
from fr3d.checks import main as cm  # noqa: E402
from fr3d.checks import mesure_kapandji10_suite as MS  # noqa: E402
from planche_pivot_mobile import COULEURS, V, cadre, materiau, monter, poser_camera, scene_vide, vue  # noqa: E402

COTE = "L"
VUES = ("face", "trois_quarts")


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = argparse.ArgumentParser()
    a.add_argument("--dossier", required=True)
    a.add_argument("--echantillons", type=int, default=32)
    a.add_argument("--rapport", default="planche_kapandji10_suite.json")
    return a.parse_args(argv)


def classe(nom: str, os_: str, vise: str) -> str:
    if "pouce" in os_:
        return "pouce"
    if f"_os_{vise}_" in os_:
        return "vise"
    if any(f"_os_{d}_" in os_ for d in B5.DOIGTS):
        return "doigt"
    return "paume_rigide" if "_main_paume" in nom else "main"


def lire() -> dict:
    M = json.loads(MS.SORTIE.read_text(encoding="utf-8"))
    etats = {"pose1": (MS.Main(cible="majeur_annulaire"), M["pose1"]["majeur_annulaire"]["meilleure"], "majeur"),
             "pose2": (MS.Main(cible="pulpe_annulaire", pose_doigts={"annulaire": {"mcp": MS.MCP_ANNULAIRE_POSE_A,
                                                                                    "ipp": 0.0, "ipd": 0.0}}),
                       M["poseA"]["meilleure"], "annulaire")}
    out = {}
    for etat, (m, s, vise) in etats.items():
        a = [s["angles_deg"][k] for k in MS.CLES]
        r = m.mesures(a)
        ecart = abs(r["distance_cm"] - s["distance_cm"])
        T = B5.transformations(m.pose(a), m.p, COTE)
        cible = m.cible if m.cible is not None else T["annulaire_p3"].point(B5.centres_doigt("annulaire", m.p)["bout"])
        posees = [(n, classe(n, o, vise), mm) for n, o, mm in cm.poser(m.pose(a), COTE, m.p)]
        out[etat] = {"angles": a, "distance_cm": s["distance_cm"], "angle_p1_deg": s["angle_p1_deg"],
                     "posees": posees + [(x.nom, "poignet", x.maillage) for x in B4.pieces(COTE)],
                     "cible_monde": [float(x) for x in cible], "ecart_relecture_cm": round(ecart, 6),
                     "refus": None if ecart <= 1e-3 else f"distance relue à {ecart:.6f} cm de l'artefact"}
    return {"commit_artefact": M.get("commit"), "poses": out}


def main():
    a = arguments()
    t0 = time.time()
    dossier = Path(a.dossier).resolve()
    dossier.mkdir(parents=True, exist_ok=True)
    sc, cam = scene_vide(a)
    mats = {kk: materiau(f"MAT_{kk}", c) for kk, c in COULEURS.items()}
    lu = lire()
    ancre = V(B5.repere()["W"])
    pts = [V(q) for o in lu["poses"].values() for _, _, m in o["posees"] for q in m.sommets]
    cadres = {v_: cadre(pts, *vue(v_)[:2]) for v_ in VUES}
    rapport = {"ticket": "FR3DV2-27", "section": "docs/FR3DV2-27-arche-palmaire-methode.md § 26.6",
               "script": "fr3d/blender/planche_kapandji10_suite.py", "blender": bpy.app.version_string,
               "nature": "rendu seul ; B5 non modifiée ; poses lues dans mesures_kapandji10_suite.json",
               "px_par_cm": 40.0, "echantillons": a.echantillons, "commit_artefact": lu["commit_artefact"],
               "images": {}}
    for etat, o in lu["poses"].items():
        for v_ in VUES:
            nom = f"{etat}_{v_}"
            if o["refus"]:
                rapport["images"][nom] = {"rendu": False, "raison": o["refus"]}
                continue
            ti = time.time()
            monter(o["posees"], mats)
            w_px, h_px = poser_camera(sc, cam, *vue(v_), *cadres[v_], ancre)
            q = world_to_camera_view(sc, cam, V(o["cible_monde"]))
            f = dossier / f"{nom}.png"
            sc.render.filepath = str(f)
            bpy.ops.render.render(write_still=True)
            rapport["images"][nom] = {"rendu": True, "fichier": f.name, "etat": etat, "vue": v_,
                                      "resolution": [w_px, h_px],
                                      "cible_px": [round(q.x * w_px, 1), round((1.0 - q.y) * h_px, 1)],
                                      "angles_deg": o["angles"], "distance_cm": o["distance_cm"],
                                      "angle_p1_deg": o["angle_p1_deg"], "ecart_relecture_cm": o["ecart_relecture_cm"],
                                      "duree_s": round(time.time() - ti, 1)}
            print(f"[planche] {f.name} écrit", flush=True)
    rapport["duree_totale_s"] = round(time.time() - t0, 1)
    (dossier / a.rapport).write_text(json.dumps(rapport, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
