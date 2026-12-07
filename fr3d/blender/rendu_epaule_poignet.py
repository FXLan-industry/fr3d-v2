"""Rendu des planches FR3DV2-4, étape 3 (épaule B2, poignet B4), Cycles CPU.

    blender -b out/epaule_poignet/scene.blend --python-exit-code 1 --python fr3d/blender/rendu_epaule_poignet.py -- \
        --dossier content/rendus/FR3DV2-4-passe-3 --echantillons 128

Six planches (docs/PUBLIER.md §3), 2 880 px de large, trois corps entiers côte à côte, aucune coque, aucun gros
plan : `<vue>-max-epaule.png` et `<vue>-max-poignet.png` pour vue = face, trois-quarts, profil. Chaque corps
porte une position extrême par bras (G = gauche du personnage, D = droite) ; l'articulation posée est entourée,
l'amplitude mesurée dans le cercle ; ce qui est petit (manchon de prono-supination) est désigné par une flèche
et un libellé court. Tous les chiffres viennent de l'annotation `FR3D_epaule_poignet` écrite par
fr3d/blender/scene_epaule_poignet.py (mêmes valeurs que fr3d/articulations/mesures_b2_b4.json).
PNG maître + `-web.jpg` 1 600 px. Refuse de rendre si une coque est dans la scène.
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import bpy  # noqa: E402

from fr3d.blender import rendu_exploration as rx  # noqa: E402
from fr3d.blender import rendu_longueurs as rl  # noqa: E402
from fr3d.exploration.dummy13 import COQUE, classer  # noqa: E402
from fr3d.render import etiquettes as et  # noqa: E402
from fr3d.render.planches import nom_planche  # noqa: E402

fr = rx.fr
H_TITRE = 34
H_ETIQ = 30
R_CERCLE = 82
COURT = {"flexion": "flexion", "extension": "extension", "abduction": "abduction",
         "rotation_interne": "rot. int.", "rotation_externe": "rot. ext.",
         "inclinaison_radiale": "radiale", "inclinaison_cubitale": "cubitale",
         "pronation": "pronation", "supination": "supination"}
LONG = {"epaule": {"flexion": "lever devant", "extension": "en arrière", "abduction": "sur le côté",
                   "rotation_interne": "rotation interne (coude 90°)", "rotation_externe": "rotation externe (coude 90°)"},
        "poignet": {"flexion": "flexion", "extension": "extension", "inclinaison_radiale": "inclinaison côté pouce",
                    "inclinaison_cubitale": "inclinaison côté auriculaire", "pronation": "pronation",
                    "supination": "supination"}}


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--dossier", required=True)
    p.add_argument("--echantillons", type=int, default=16)
    p.add_argument("--seulement", default=None, help="sujet_vue : une seule planche (essais)")
    p.add_argument("--sans-rendu", action="store_true",
                   help="annote et écrit mise_en_page.json sans lancer Cycles (contrôle de la mise en page)")
    return p.parse_args(argv)


def visibilite(sujet: str, vue: str):
    for c in bpy.data.collections:
        if c.name.startswith("PL_"):
            c.hide_render = not c.name.startswith(f"PL_{sujet}_{vue}_")


def cm(v):
    return "contact" if v is None or v <= -1.0 else f"{fr(v, 2)} cm"


def annoter(sc, cam, A, sujet, vue):
    cal = rx.Calque2D(sc, cam)
    corps = A["planches"][sujet][vue]
    interdits, boites = [], []
    cotes_visibles = ("L", "R") if vue != "profil" else ("L",)
    for i, ann in enumerate(corps):
        P = {k: cal.px(v) for k, v in ann["art"].items()}
        lieu = "epaule" if sujet == "epaule" else "poignet"
        cx = cal.px(ann["decalage"])[0]
        titres = []
        for c in ("L", "R"):
            po = ann["poses"].get(c)
            g = "G" if c == "L" else "D"
            titres.append(f"{g} : {LONG[sujet][po['mouvement']]} {fr(po['butee_deg'], 1)}°" if po else f"{g} : repos")
        cal.cartouche(titres[0], cx, 40, H_TITRE, rx.NOIR, "CENTER")
        cal.cartouche(titres[1], cx, 88, H_TITRE, rx.NOIR, "CENTER")
        poses = [(c, ann["poses"][c]) for c in cotes_visibles if ann["poses"].get(c)]
        # de profil, le côté droit est derrière le corps : sa valeur est dans le titre
        if len(poses) == 2 and math.dist(P[f"{lieu}.L"], P[f"{lieu}.R"]) < 2 * R_CERCLE + 10:
            # les deux articulations trop proches pour deux cercles : un seul cercle, les deux valeurs dedans
            a_, b_ = P[f"{lieu}.L"], P[f"{lieu}.R"]
            centre = ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)
            r = max(150.0, math.dist(a_, b_) / 2 + R_CERCLE * 0.8)
            lignes = [f"{'G' if c == 'L' else 'D'} {COURT[po['mouvement']]} {fr(po['butee_deg'], 1)}°" for c, po in poses]
            boites.append(rl.cercle_valeur(cal, centre, lignes, interdits, boites, r=r, h=22))
        else:
            for c, po in poses:
                boites.append(rl.cercle_valeur(cal, P[f"{lieu}.{c}"], [COURT[po["mouvement"]], f"{fr(po['butee_deg'], 1)}°"],
                                               interdits, boites, r=R_CERCLE, h=22))
    # flèches : le manchon de prono-supination (petit) sur la planche du poignet, corps de droite
    items = []
    if sujet == "poignet":
        ann = corps[2]
        items.append(("manchon", "manchon de\nprono-supination", cal.px(ann["art"]["manchon.L"]), "gauche"))
        items.append(("croisillon", "croisillon\n(poignet)", cal.px(ann["art"]["poignet.L"]), "gauche"))
        corps_fleche = 2
    else:
        ann = corps[0]
        items.append(("rotule", "rotule B2\n(cuvette ajourée)", cal.px(ann["art"]["epaule.L"]), "gauche"))
        corps_fleche = 0
    # les libellés vont dans la marge gauche du corps désigné (entre deux corps pour le poignet)
    objs = [o for c in bpy.data.collections if c.name == f"PL_{sujet}_{vue}_{corps_fleche}" for o in c.objects]
    fx = rx.figure_x(cal, objs)
    pts = [{"cle": k, "texte": t, "x": p[0], "y": p[1], "largeur": cal.largeur_texte(t, H_ETIQ),
            "lignes": t.count("\n") + 1, "cote": cote} for k, t, p, cote in items]
    for e in et.placer(pts, cal.w, cal.h, fx, H_ETIQ, ecart_marge=30, rayon_point=rx.R_POINT + 3):
        a, _ = e.trait
        rl.fleche(cal, a, e.point)
        cal.plaque(e.boite)
        cal.texte(e.texte, e.boite[0] + 8, (e.boite[1] + e.boite[3]) / 2, H_ETIQ, rx.NOIR, 2)
    # légende du bas : distances minimales mesurées à chaque butée (cm, os contre os)
    if sujet == "epaule":
        r = A["epaule"]
        lignes = [
            "Vue " + {"face": "de face", "trois-quarts": "de trois-quarts (avant gauche)", "profil": "de profil (côté gauche)"}[vue]
            + " ; ossature nue de Dummy 13 + épaule B2, coude B3, poignet B4 ; aucune coque ; G = gauche du personnage.",
            "Distance minimale membre–torse / membre–tête à la butée (G) : " + " ; ".join(
                f"{COURT[m]} {cm(v['distances_cm']['torse'])} / {cm(v['distances_cm']['tete'])}" for m, v in r["L"].items()) + ".",
            "Butées mesurées sur les maillages (dichotomie 0,1°) ; distances : fr3d/articulations/mesures_b2_b4.json.",
        ]
    else:
        r = A["poignet"]
        lignes = [
            "Vue " + {"face": "de face", "trois-quarts": "de trois-quarts (avant gauche)", "profil": "de profil (côté gauche)"}[vue]
            + " ; épaules au repos, coudes fléchis à 90° ; prono-supination dans l'avant-bras (manchon), pas au coude.",
            "Distance minimale main–avant-bras à la butée (G) : " + " ; ".join(
                f"{COURT[m]} {cm(v['distances_cm']['main_avant_bras'])}" for m, v in r["L"].items()) + ".",
            "Butées mesurées sur les maillages (dichotomie 0,1°) ; distances : fr3d/articulations/mesures_b2_b4.json.",
        ]
    y = cal.h - 30
    for ligne in reversed(lignes):
        cal.cartouche(ligne, 24, y, 24)
        y -= 40
    cal.anneau((36, y - 6), 11, 15, rx.ROUGE, 3)
    cal.cartouche("articulation posée à fond de course, amplitude mesurée", 62, y - 6, 24)
    return cal


def main():
    a = arguments()
    sc = bpy.context.scene
    coques = sorted(o.name for o in sc.objects if "fr3d_source" in o.keys() and classer(o["fr3d_source"]) == COQUE)
    if coques:
        raise SystemExit(f"coques présentes dans la scène, rendu refusé : {coques}")
    A = json.loads(bpy.data.texts["FR3D_epaule_poignet"].as_string())
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.echantillons
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    dossier = Path(a.dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    faits, pages = [], {}
    for sujet in ("epaule", "poignet"):
        for vue in ("face", "trois-quarts", "profil"):
            if a.seulement and a.seulement != f"{sujet}_{vue}":
                continue
            cam = A["cameras"][f"{sujet}_{vue}"]
            sc.render.resolution_x, sc.render.resolution_y = cam["resolution"]
            sc.camera = bpy.data.objects[cam["objet"]]
            visibilite(sujet, vue)
            cal = annoter(sc, sc.camera, A, sujet, vue)
            nom = nom_planche(vue, "max", sujet)
            pages[nom] = cal.mise_en_page()
            if not a.sans_rendu:
                rx.rendre(sc, dossier, nom, faits, vue)
            cal.vider()
    jeton = datetime.datetime.now().isoformat(timespec="seconds")  # lie mise_en_page.json aux PNG de ce passage
    (dossier / "mise_en_page.json").write_text(json.dumps({"script": "fr3d/blender/rendu_epaule_poignet.py",
                                                           "jeton": jeton, "planches": pages},
                                                          indent=1, ensure_ascii=False), encoding="utf-8")
    if a.sans_rendu:
        return
    (dossier / "rendu.json").write_text(json.dumps({"echantillons": a.echantillons, "jeton": jeton, "planches": faits},
                                                   indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
