"""FR3DV2-27 § 24.5 — planche pour Tony : AVANT (dd315a6 : éventail k 10°, auriculaire replié à sa MCP seule) et APRÈS
(éventail k retenu sur la photo, auriculaire ENROULÉ à la MCP, l'IPP et l'IPD : 90 / 100 / 70) ; pouce : longueurs de
Buchholz INCHANGÉES (§ 24.1 : il n'est pas trop court). Trois oppositions + la pose des photos, de face et de
trois-quarts ; main entière avec poignet B4 et début d'avant-bras. RENDU SEUL : B5 n'est pas modifiée ; aucun build.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_pouce_enroule.py -- \
        --dossier <dossier> [--echantillons 32]

Poses LUES dans `fr3d/articulations/mesures_pouce_enroule.json` (× 1,0) ; résidu relu par le solveur avant le rendu
(écart ≤ 2·10⁻⁴ cm, sinon vue refusée). Mêmes caméra, couleurs et cadre que `planche_eventail.py`.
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
from fr3d.checks import mesure_pouce_enroule as MP  # noqa: E402
from fr3d.checks import pivot_mobile as PM  # noqa: E402
from planche_eventail import classe  # noqa: E402
from planche_pivot_mobile import COULEURS, V, cadre, materiau, monter, poser_camera, scene_vide, vue  # noqa: E402

COTE = "L"
DOIGTS = ("index", "annulaire", "auriculaire")
VUES = ("face", "trois_quarts")
MODELES = ("avant", "apres")


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = argparse.ArgumentParser()
    a.add_argument("--dossier", required=True)
    a.add_argument("--echantillons", type=int, default=32)
    a.add_argument("--rapport", default="planche_pouce_enroule.json")
    return a.parse_args(argv)


def lire() -> dict:
    m = json.loads(MP.SORTIE.read_text(encoding="utf-8"))
    arche = A.configurations()[ME.ARCHE]
    out = {}
    for nom in MODELES:
        k = m["eventail"]["modeles"][nom]
        p = ME._p(1.0, E.MC1_RETENU_DEG)
        res = m["resultats"][nom]["x1"]
        cas = [(d, d) for d in DOIGTS] + [("photos", "auriculaire")]
        for cle_img, d in cas:
            s = {**res[d], "doigt": d}
            pose = ME.pose_de(s)
            E.installer(k, ME.amplitude_figee(1.0), arche)
            try:
                relu = cm._residu([s["t_index_deg"], s["cmc_flexion_deg"], s["cmc_abduction_deg"],
                                   s["flexion_pouce_deg"]], COTE, p, d)
                ecart = abs(sum(x * x for x in relu) ** 0.5 - s["residu_cm"])
                rec = None
                if cle_img == "photos":
                    aur = s["pose_photos"]["auriculaire"]
                    pose = PM.pose_photos(pose, aur["mcp"], aur["ipp"], aur["ipd"])
                    rec = PM.recouvrement_auriculaire(ME.pose_de(s), p, aur["mcp"], aur["ipp"], aur["ipd"])
                C = B5.transformations(pose, p, COTE)["pouce_mc"].point(B5.local(p.cmc))
                posees = [(n, classe(n, o, d), mm) for n, o, mm in E.pieces_posees(pose, arche, p, COTE)]
            finally:
                E.desinstaller()
            out[(nom, cle_img)] = {
                "posees": posees + [(x.nom, "poignet", x.maillage) for x in B4.pieces(COTE)], "base_monde": list(C),
                "k": k, "residu_cm": s["residu_cm"], "exacte": s["exacte"], "face_a_face_deg": s["face_a_face_deg"],
                "angles": [s["cmc_flexion_deg"], s["cmc_abduction_deg"]], "recouvrement": rec,
                "auriculaire": s.get("pose_photos", {}).get("auriculaire") if cle_img == "photos" else None,
                "ecart_relecture_cm": round(ecart, 7),
                "refus": None if ecart <= 2e-4 else f"résidu relu à {ecart:.6f} cm de l'artefact"}
    return {"commit_artefact": m.get("commit"), "poses": out}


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
    rapport = {"ticket": "FR3DV2-27", "section": "docs/FR3DV2-27-arche-palmaire-methode.md § 24.5",
               "script": "fr3d/blender/planche_pouce_enroule.py", "blender": bpy.app.version_string,
               "nature": "rendu seul ; B5 non modifiée ; poses lues dans mesures_pouce_enroule.json",
               "px_par_cm": 40.0, "echantillons": a.echantillons, "commit_artefact": lu["commit_artefact"],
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
                                      "k_deg": o["k"], "resolution": [w_px, h_px],
                                      "base_pouce_px": [round(q.x * w_px, 1), round((1.0 - q.y) * h_px, 1)],
                                      "residu_cm": o["residu_cm"], "exacte": o["exacte"],
                                      "face_a_face_deg": o["face_a_face_deg"], "cmc_deg": o["angles"],
                                      "recouvrement": o["recouvrement"], "auriculaire": o["auriculaire"],
                                      "ecart_relecture_cm": o["ecart_relecture_cm"],
                                      "duree_s": round(time.time() - ti, 1)}
            print(f"[planche] {f.name} écrit ({rapport['images'][nom]['duree_s']} s)", flush=True)
    rapport["duree_totale_s"] = round(time.time() - t0, 1)
    (dossier / a.rapport).write_text(json.dumps(rapport, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
