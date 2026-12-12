"""FR3DV2-27 § 27.4 — planche avant / après la construction (abduction CMC 43°, paume en trois zones, MC5 mobile) :
pose 1 (pouce couché), pose 2 (pulpe du pouce / pulpe de l'annulaire) et geste pouce sur auriculaire (recouvrement avec
l'arche de MC5), de face et de trois-quarts, main entière, poignet et début d'avant-bras. RENDU SEUL : lancé UNE FOIS
PAR ARBRE (avant : fdaf1cd ; après : la tête), il pose la B5 DE L'ARBRE où il tourne, aux angles LUS dans le JSON de
`fr3d.checks.mesure_construction_s27` de ce même arbre ; distance relue avant rendu (≤ 1·10⁻³ cm, sinon vue refusée).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_construction_s27.py -- \
        --mesures <json> --etat avant|apres --arche <f5|r5|d5> --dossier <dossier> [--echantillons 32]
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
from fr3d.checks import arche_flexion as A  # noqa: E402
from fr3d.checks import main as cm  # noqa: E402
from fr3d.checks import mesure_kapandji10_suite as S  # noqa: E402
from fr3d.checks import pose2_pouce_annulaire as P2  # noqa: E402
from planche_pivot_mobile import V, cadre, materiau, monter, poser_camera, scene_vide, vue  # noqa: E402

COTE = "L"
VUES = ("face", "trois_quarts")
GESTES = ("pose1", "pose2", "auriculaire")
COULEURS = {"paume_centrale": (0.80, 0.74, 0.55), "paume_zone": (0.66, 0.58, 0.78), "doigt": (0.30, 0.31, 0.34),
            "rayon_mc5": (0.42, 0.36, 0.55), "pouce": (0.95, 0.45, 0.10), "thenar": (0.98, 0.70, 0.45),
            "vise": (0.10, 0.35, 0.85), "poignet": (0.52, 0.54, 0.57), "main": (0.62, 0.62, 0.60)}


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = argparse.ArgumentParser()
    a.add_argument("--mesures", required=True)
    a.add_argument("--etat", required=True, choices=("avant", "apres"))
    a.add_argument("--arche", required=True)
    a.add_argument("--dossier", required=True)
    a.add_argument("--echantillons", type=int, default=32)
    return a.parse_args(argv)


def classe(nom: str, os_: str, vise: str) -> str:
    b = cm.nom_brut(nom)
    if b == "paume_thenar":
        return "thenar"
    if "pouce" in os_:
        return "pouce"
    if "_mc_arche" in os_:
        return "rayon_mc5"
    if f"_os_{vise}_" in os_:
        return "vise"
    if any(f"_os_{d}_" in os_ for d in B5.DOIGTS):
        return "doigt"
    if b in ("paume_annulaire", "paume_auriculaire"):
        return "paume_zone"
    return "paume_centrale" if b == "paume" else "main"


def lire(a) -> dict:
    M = json.loads(Path(a.mesures).read_text(encoding="utf-8"))["resultats"]
    f5, r5, d5 = (float(x) for x in a.arche.split("|"))
    arche = {"auriculaire": {"flexion": f5, "rotation": r5, "deviation": d5}} if (f5 or r5 or d5) else {}
    ka = f"arche|{a.arche}"
    out = {}
    for g in GESTES:
        if g == "pose1":
            m, s, vise = S.Main(cible="majeur_annulaire"), M["pose1"], "majeur"
            ang = [s["angles_deg"][k] for k in S.CLES]
            dist = m.mesures(ang)["distance_cm"]
            cible = m.cible
            ar = {}
        elif g == "pose2":
            m, s, vise = P2.Pose2(), M["pose2"], "annulaire"
            ang = [s["angles_deg"][k] for k in S.CLES]
            dist = m.mesures(ang)["distance_cm"]
            cible = B5.transformations(m.pose(ang), m.p, COTE)["annulaire_p3"].point(
                B5.centres_doigt("annulaire", m.p)["bout"])
            ar = {}
        else:
            s = M[ka]["pouce_vers_base_auriculaire"]
            m, vise = S.Main(arche=arche), "auriculaire"
            ang = [s["angles_deg"][k] for k in S.CLES]
            dist = m.mesures(ang)["distance_cm"]
            cible = m.cible
            ar = arche
        pose = m.pose(ang)
        if g == "auriculaire":        # la pose du recouvrement (§ 22.4) : auriculaire MCP 90°, IPP / IPD 0
            pose = {**pose, "doigts": {"auriculaire": {"mcp": 90.0, "ipp": 0.0, "ipd": 0.0}}}
        posees = [(n, classe(n, o, vise), mm) for n, o, mm in A.pieces_posees(pose, ar, m.p, COTE)]
        ecart = abs(dist - s["distance_cm"])
        out[g] = {"angles": ang, "distance_cm": s["distance_cm"], "ecart_relecture_cm": round(ecart, 6),
                  "posees": posees + [(x.nom, "poignet", x.maillage) for x in B4.pieces(COTE)],
                  "cible_monde": [float(x) for x in cible],
                  "refus": None if ecart <= 1e-3 else f"distance relue à {ecart:.6f} cm de l'artefact"}
    return out


def main():
    a = arguments()
    t0 = time.time()
    dossier = Path(a.dossier).resolve()
    dossier.mkdir(parents=True, exist_ok=True)
    sc, cam = scene_vide(a)
    mats = {k: materiau(f"MAT_{k}", c) for k, c in COULEURS.items()}
    lu = lire(a)
    ancre = V(B5.repere()["W"])
    pts = [V(q) for o in lu.values() for _, _, m in o["posees"] for q in m.sommets]
    cadres = {v_: cadre(pts, *vue(v_)[:2]) for v_ in VUES}
    rapport = {"etat": a.etat, "arche": a.arche, "mesures": Path(a.mesures).name, "blender": bpy.app.version_string,
               "px_par_cm": 40.0, "echantillons": a.echantillons, "images": {}}
    for g, o in lu.items():
        for v_ in VUES:
            nom = f"{a.etat}_{g}_{v_}"
            if o["refus"]:
                rapport["images"][nom] = {"rendu": False, "raison": o["refus"]}
                continue
            monter(o["posees"], mats)
            w_px, h_px = poser_camera(sc, cam, *vue(v_), *cadres[v_], ancre)
            q = world_to_camera_view(sc, cam, V(o["cible_monde"]))
            f = dossier / f"{nom}.png"
            sc.render.filepath = str(f)
            bpy.ops.render.render(write_still=True)
            rapport["images"][nom] = {"rendu": True, "fichier": f.name, "geste": g, "vue": v_,
                                      "resolution": [w_px, h_px],
                                      "cible_px": [round(q.x * w_px, 1), round((1.0 - q.y) * h_px, 1)],
                                      "angles_deg": o["angles"], "distance_cm": o["distance_cm"],
                                      "ecart_relecture_cm": o["ecart_relecture_cm"]}
            print(f"[planche] {f.name} écrit", flush=True)
    rapport["duree_totale_s"] = round(time.time() - t0, 1)
    (dossier / f"planche_construction_s27_{a.etat}.json").write_text(json.dumps(rapport, indent=1, ensure_ascii=False),
                                                                     encoding="utf-8")


if __name__ == "__main__":
    main()
