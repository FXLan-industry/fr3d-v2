"""FR3DV2-27 § 23.5 — planche pour Tony : DEUX MODÈLES côte à côte, modèle ACTUEL (éventail 0, MC1 au repos 37,6 / 23,8°)
et modèle AVEC ÉVENTAIL (k et MC1 au repos de `fr3d.checks.eventail`, MC1 osseux), trois oppositions (index,
annulaire, auriculaire), de face et de trois-quarts, PLUS la pose des photos (auriculaire replié sous le pouce) ; main
entière avec poignet B4 et début d'avant-bras. RENDU SEUL : B5 n'est pas modifiée ; aucun build.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_eventail.py -- \
        --dossier <dossier> [--echantillons 32] [--k K]

Poses LUES dans `fr3d/articulations/mesures_eventail.json` (× 1,0), jamais recalculées ; pièces posées par
`eventail.pieces_posees` (éventail, pivot mobile et arche engagée installés dans le processus). La pose est relue : le
bout du pouce recalculé doit rester à < 2·10⁻⁴ cm de sa relecture par le solveur, sinon la vue est refusée.
La base du pouce (C emporté par `pouce_mc`) est projetée dans chaque image ; le cercle et les étiquettes sont posés par
`legendes_eventail.py` (Pillow), dans la marge grise.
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
from fr3d.checks import eventail as E  # noqa: E402
from fr3d.checks import main as cm  # noqa: E402
from fr3d.checks import mesure_eventail as ME  # noqa: E402
from fr3d.checks import pivot_mobile as PM  # noqa: E402
from planche_pivot_mobile import COULEURS, V, cadre, materiau, monter, poser_camera, scene_vide, vue  # noqa: E402

COTE = "L"
DOIGTS = ("index", "annulaire", "auriculaire")
VUES = ("face", "trois_quarts")
MCP_PHOTOS = (90.0, 60.0)    # la référence du § 22.4 et l'angle où le recouvrement existe (§ 23.2)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = argparse.ArgumentParser()
    a.add_argument("--dossier", required=True)
    a.add_argument("--echantillons", type=int, default=32)
    a.add_argument("--k", type=float, default=E.K_RETENU_DEG)
    a.add_argument("--rapport", default="planche_eventail.json")
    return a.parse_args(argv)


def classe(nom: str, os_: str, vise: str) -> str:
    if PM.REPERE_CMC in os_:
        return "repere_cmc"
    if "pouce" in os_:
        return "pouce"
    doigt = next((d for d in B5.DOIGTS if f"_os_{d}_" in os_), None)
    if doigt == vise:
        return "vise"
    if doigt in A.RAYONS:
        return "rayon_arche"
    if doigt:
        return "doigt"
    return "paume_rigide" if "_main_paume" in nom else "main"


def modeles(k: float) -> dict:
    return {"actuel": (0.0, E.MC1_ACTUEL_DEG), "eventail": (k, E.MC1_OSSEUX_DEG)}


def lire(k: float) -> dict:
    m = json.loads(ME.SORTIE.read_text(encoding="utf-8"))
    arche = A.configurations()[ME.ARCHE]
    out = {}
    for nom, (kk, mc1) in modeles(k).items():
        c = ME.cle(kk, mc1, 1.0)
        if c not in m["resultats"]:
            raise SystemExit(f"{c} absent de {ME.SORTIE.name}")
        p = ME._p(1.0, mc1)
        cas = [(d, d, None) for d in DOIGTS] + [(f"photos_mcp{a:g}", "auriculaire", a) for a in MCP_PHOTOS]
        for cle_img, d, a in cas:
            s = {**m["resultats"][c][d], "doigt": d}
            pose = ME.pose_de(s)
            E.installer(kk, ME.amplitude_figee(1.0), arche)
            try:
                if a is None:
                    relu = cm._residu([s["t_index_deg"], s["cmc_flexion_deg"], s["cmc_abduction_deg"],
                                       s["flexion_pouce_deg"]], COTE, p, d)
                    ecart = abs(sum(x * x for x in relu) ** 0.5 - s["residu_cm"])
                else:
                    pose = PM.pose_photos(pose, a)
                    ecart = 0.0
                C = B5.transformations(pose, p, COTE)["pouce_mc"].point(B5.local(p.cmc))
                rec = (PM.recouvrement_auriculaire(ME.pose_de(s), p, a) if a is not None else None)
                posees = [(n, classe(n, o, d), mm) for n, o, mm in E.pieces_posees(pose, arche, p, COTE)]
            finally:
                E.desinstaller()
            out[(nom, cle_img)] = {
                "posees": posees + [(x.nom, "poignet", x.maillage) for x in B4.pieces(COTE)], "base_monde": list(C),
                "residu_cm": s["residu_cm"], "exacte": s["exacte"], "face_a_face_deg": s["face_a_face_deg"],
                "angles": [s["cmc_flexion_deg"], s["cmc_abduction_deg"]], "recouvrement": rec,
                "ecart_relecture_cm": round(ecart, 7),
                "refus": None if ecart <= 2e-4 else f"résidu relu à {ecart:.6f} cm de l'artefact"}
    return {"commits_artefact": m.get("commits"), "poses": out}


def main():
    a = arguments()
    t0 = time.time()
    dossier = Path(a.dossier).resolve()
    dossier.mkdir(parents=True, exist_ok=True)
    sc, cam = scene_vide(a)
    mats = {kk: materiau(f"MAT_{kk}", c) for kk, c in COULEURS.items()}
    lu = lire(a.k)
    ancre = V(B5.repere()["W"])
    pts = [V(q) for o in lu["poses"].values() for _, _, m in o["posees"] for q in m.sommets]
    cadres = {v_: cadre(pts, *vue(v_)[:2]) for v_ in VUES}
    rapport = {"ticket": "FR3DV2-27", "section": "docs/FR3DV2-27-arche-palmaire-methode.md § 23.5",
               "script": "fr3d/blender/planche_eventail.py", "blender": bpy.app.version_string,
               "nature": "rendu seul ; B5 non modifiée ; poses lues dans mesures_eventail.json",
               "k_eventail_deg": a.k, "modeles": {n: [kk, list(mc1)] for n, (kk, mc1) in modeles(a.k).items()},
               "mcp_photos_deg": list(MCP_PHOTOS), "px_par_cm": 40.0, "echantillons": a.echantillons,
               "commits_artefact": lu["commits_artefact"],
               "cadres": {kk: {"centre": list(c), "taille_cm": list(t)} for kk, (c, t) in cadres.items()},
               "images": {}}
    for (modele, cas), o in lu["poses"].items():
        for v_ in VUES:
            nom = f"{modele}_{cas}_{v_}"
            if o["refus"]:
                rapport["images"][nom] = {"rendu": False, "raison": o["refus"]}
                continue
            ti = time.time()
            monter(o["posees"], mats)
            w_px, h_px = poser_camera(sc, cam, *vue(v_), *cadres[v_], ancre)
            q = world_to_camera_view(sc, cam, V(o["base_monde"]))
            f = dossier / f"{nom}.png"
            sc.render.filepath = str(f)
            bpy.ops.render.render(write_still=True)
            rapport["images"][nom] = {"rendu": True, "fichier": f.name, "modele": modele, "cas": cas, "vue": v_,
                                      "resolution": [w_px, h_px],
                                      "base_pouce_px": [round(q.x * w_px, 1), round((1.0 - q.y) * h_px, 1)],
                                      "residu_cm": o["residu_cm"], "exacte": o["exacte"],
                                      "face_a_face_deg": o["face_a_face_deg"], "cmc_deg": o["angles"],
                                      "recouvrement": o["recouvrement"],
                                      "ecart_relecture_cm": o["ecart_relecture_cm"],
                                      "duree_s": round(time.time() - ti, 1)}
            rapport["duree_totale_s"] = round(time.time() - t0, 1)
            (dossier / a.rapport).write_text(json.dumps(rapport, indent=1, ensure_ascii=False), encoding="utf-8")
            print(f"[planche] {f.name} écrit ({rapport['images'][nom]['duree_s']} s)", flush=True)
    rapport["duree_totale_s"] = round(time.time() - t0, 1)
    (dossier / a.rapport).write_text(json.dumps(rapport, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
