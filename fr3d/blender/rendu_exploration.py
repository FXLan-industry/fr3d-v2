"""Rendu des trois vues de la scène de comparaison FR3DV2-15 (Cycles CPU).

    blender -b out/exploration-dummy13/exploration-dummy13.blend --python-exit-code 1 \
        --python fr3d/blender/rendu_exploration.py -- --dossier <dossier> --sujet ossature \
        --echantillons 128 --largeur 1920

Une caméra par vue, déjà posée dans la scène (REF_camera_<vue>) : ce script ne cadre rien, il
rend. Noms selon docs/PUBLIER.md §3 (`<vue>-repos-<sujet>.png`) ; chaque PNG maître a son dérivé
`-web.jpg` de 1 600 px de large, qualité 85. Refuse de rendre si une coque est dans la scène.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import bpy  # noqa: E402

from fr3d.exploration.dummy13 import COQUE, classer  # noqa: E402
from fr3d.render.planches import nom_planche  # noqa: E402

VUES = ("face", "trois-quarts", "profil")
LARGEUR_WEB = 1600


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--dossier", required=True)
    p.add_argument("--sujet", default="ossature")
    p.add_argument("--echantillons", type=int, default=16)
    p.add_argument("--largeur", type=int, default=1920)
    return p.parse_args(argv)


def main():
    a = arguments()
    sc = bpy.context.scene
    coques = sorted(o.name for o in sc.objects if "fr3d_source" in o.keys() and classer(o["fr3d_source"]) == COQUE)
    if coques:
        raise SystemExit(f"coques présentes dans la scène, rendu refusé : {coques}")
    ratio = sc.render.resolution_y / sc.render.resolution_x
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.echantillons
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_x = a.largeur
    sc.render.resolution_y = round(a.largeur * ratio)
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    dossier = Path(a.dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    faits = []
    for vue in VUES:
        sc.camera = bpy.data.objects[f"REF_camera_{vue}"]
        png = dossier / nom_planche(vue, "repos", a.sujet)
        sc.render.filepath = str(png.resolve())
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(str(png.resolve()))
        w, h = img.size
        img.scale(LARGEUR_WEB, round(LARGEUR_WEB * h / w))
        jpg = png.with_name(png.stem + "-web.jpg")
        img.filepath_raw = str(jpg.resolve())
        img.file_format = "JPEG"
        try:
            img.save(quality=85)
        except TypeError:  # signature sans qualité : défaut de Blender
            img.save()
        faits.append({"fichier": png.name, "largeur_px": w, "hauteur_px": h, "web": jpg.name,
                      "web_largeur_px": LARGEUR_WEB, "vue": vue})
        print(f"[rendu] {png} ({w} x {h}) + {jpg.name}")
    (dossier / "rendu.json").write_text(json.dumps({"echantillons": a.echantillons, "planches": faits},
                                                   indent=2, ensure_ascii=False), encoding="utf-8")


main()
