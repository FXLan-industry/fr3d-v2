"""Rendu des planches FR3DV2-4, étape 4 (colonne A1, cou A4), Cycles CPU.

    blender -b out/colonne_cou/scene.blend --python-exit-code 1 --python fr3d/blender/rendu_colonne_cou.py -- \
        --dossier content/rendus/FR3DV2-4-passe-4 --echantillons 128

Six planches (docs/PUBLIER.md §3), 2 880 px de large, cinq corps entiers côte à côte, aucune coque, aucun gros
plan : `<vue>-max-colonne.png` et `<vue>-max-cou.png` pour vue = face, trois-quarts, profil. Corps 1 : repos, avec
la silhouette en calque à 40 % et les deux mesures (base du thorax, centre de hanche) ; corps 2 à 5 : flexion,
extension, inclinaison gauche, rotation gauche à fond de course (la droite est le miroir, mesurée : légende).
La zone modifiée est entourée, l'amplitude mesurée dans le cercle ; les rotules, petites, sont désignées par une
flèche et un libellé court. Tous les chiffres viennent de l'annotation `FR3D_colonne_cou` écrite par
fr3d/blender/scene_colonne_cou.py (mêmes valeurs que fr3d/articulations/mesures_a1_a4.json).
PNG maître + `-web.jpg` 1 600 px. Refuse de rendre si une coque est dans la scène.
"""
from __future__ import annotations

import argparse
import json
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
H_TITRE = 30
H_ETIQ = 26
R_CERCLE = 78
R_CERCLE_COU = 135     # la tête nue de Dummy 13 est petite : le libellé va au bord du cercle, pas sur elle
MARGE_CADRAGE = 1.10   # la silhouette (profil) déborde des pièces d'ossature qui ont fixé le cadrage
TITRE = {"repos": "repos (silhouette à 40 %)", "flexion": "flexion", "extension": "extension",
         "inclinaison_gauche": "inclinaison gauche", "rotation_gauche": "rotation gauche"}
COURT = {"flexion": "flexion", "extension": "extension", "inclinaison_gauche": "inclin.", "rotation_gauche": "rotation"}
VUE = {"face": "de face", "trois-quarts": "de trois-quarts (avant gauche)", "profil": "de profil (côté gauche)"}


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--dossier", required=True)
    p.add_argument("--echantillons", type=int, default=16)
    p.add_argument("--seulement", default=None, help="sujet_vue : une seule planche (essais)")
    return p.parse_args(argv)


def visibilite(sujet: str, vue: str):
    for c in bpy.data.collections:
        if c.name.startswith("PL_"):
            c.hide_render = not c.name.startswith(f"PL_{sujet}_{vue}_")


def cm(v):
    return "contact" if v is None or v <= 0 else f"{fr(v, 2)} cm"


def annoter(sc, cam, A, sujet, vue):
    cal = rx.Calque2D(sc, cam)
    corps = A["planches"][sujet][vue]
    S = A["silhouette"]
    interdits, boites = [], []
    for i, ann in enumerate(corps):
        cx = cal.px(ann["decalage"])[0]
        mv = ann["mouvement"]
        n = len(ann["butees_deg"] or [])
        if mv == "repos":
            cal.cartouche(TITRE[mv], cx, 40, H_TITRE, rx.NOIR, "CENTER")
            if sujet == "colonne":
                # la base du thorax mesurée sur la silhouette = la dernière rotule ; le centre de hanche mesuré en y
                pb, ph = cal.px(ann["base_thorax"]), cal.px(ann["hanche_silhouette"])
                rx.poser_points(cal, [pb], [ph] if vue != "face" else [])
                interdits += [pb, ph]
                boites.append(rl.cercle_valeur(cal, cal.px(ann["zone"]), ["hanche->thorax", f"{fr(S['segment_hanche_thorax_cm'], 2)} cm"],
                                               interdits, boites, r=R_CERCLE + 22, h=20))
            else:
                pts = [cal.px(p) for p in ann["rotules"]]
                rx.poser_points(cal, pts)
                interdits += pts
            continue
        tot = ann["total_deg"]
        cal.cartouche(f"{TITRE[mv]} {fr(tot, 1)}°", cx, 40, H_TITRE, rx.NOIR, "CENTER")
        b0 = ann["butees_deg"][0]
        sous = f"{n} rotules × {fr(b0, 2 if abs(b0 * 10 - round(b0 * 10)) > 1e-6 else 1)}°"
        if ann.get("bras") and ann["bras"]["abduction_posee_deg"]:
            sous += f" ; bras G écarté de {fr(ann['bras']['abduction_posee_deg'], 1)}°"
        cal.cartouche(sous, cx, 84, H_TITRE - 6, rx.NOIR, "CENTER")
        r = R_CERCLE + 22 if sujet == "colonne" else R_CERCLE_COU
        lignes = [COURT[mv], f"{fr(tot, 1)}°"]
        try:   # au cou : le libellé évite la tête et les pivots ; s'il ne trouve pas de place, il évite la tête seule
            proteges = interdits + ([cal.px(ann["tete"])] + [cal.px(p) for p in ann["rotules"]] if sujet == "cou" else [])
            boites.append(rl.cercle_valeur(cal, cal.px(ann["zone"]), lignes, proteges, boites, r=r, h=22))
        except et.EtiquetageImpossible:
            proteges = interdits + ([cal.px(ann["tete"])] if sujet == "cou" else [])
            boites.append(rl.cercle_valeur(cal, cal.px(ann["zone"]), lignes, proteges, boites, r=r, h=22))
    # flèches : ce qui est petit (les rotules) sur le corps de flexion ; les mesures sur le corps au repos
    items = []
    ann = corps[1]
    if sujet == "colonne":
        items.append(("r4", "rotule 4 = base du\nthorax (104,05 cm)", cal.px(ann["rotules"][3]), "droite"))
        items.append(("r1", "rotule 1\n(sur le bassin)", cal.px(ann["rotules"][0]), "droite"))
    else:
        items.append(("r2", "rotule haute =\npivot de tête", cal.px(ann["rotules"][1]), "droite"))
        items.append(("r1", "rotule basse\n(pivot du cou)", cal.px(ann["rotules"][0]), "droite"))
    objs = [o for c in bpy.data.collections if c.name == f"PL_{sujet}_{vue}_1" for o in c.objects]
    fx = rx.figure_x(cal, objs)
    pts = [{"cle": k, "texte": t, "x": p[0], "y": p[1], "largeur": cal.largeur_texte(t, H_ETIQ),
            "lignes": t.count("\n") + 1, "cote": cote} for k, t, p, cote in items]
    for e in et.placer(pts, cal.w, cal.h, fx, H_ETIQ, ecart_marge=24, rayon_point=rx.R_POINT + 3):
        a, _ = e.trait
        rl.fleche(cal, a, e.point)
        cal.poly([(e.boite[0], e.boite[1]), (e.boite[2], e.boite[1]), (e.boite[2], e.boite[3]), (e.boite[0], e.boite[3])],
                 rx.BLANC, 1, force=1.25)
        cal.texte(e.texte, e.boite[0] + 8, (e.boite[1] + e.boite[3]) / 2, H_ETIQ, rx.NOIR, 2)
    # légende du bas : distances minimales mesurées à chaque fond de course (os contre os)
    R = A["resultats"][sujet]
    if sujet == "colonne":
        lignes = [
            f"Vue {VUE[vue]} ; ossature nue de Dummy 13 + colonne A1 (4 rotules) + cou A4 + épaule, coude, poignet ; aucune coque.",
            "Distance minimale thorax–bassin à fond de course : " + " ; ".join(
                f"{m.replace('_', ' ')} {cm(r['distances_cm']['thorax_bassin'])}" for m, r in R.items()) + ".",
            "Inclinaison, bras pendant : le bras touche la hanche à "
            + fr(R["inclinaison_gauche"]["bras"]["inclinaison_disponible_bras_pendant_deg"], 1)
            + f"° ; à {fr(R['inclinaison_gauche']['total_deg'], 1)}°, il est écarté de "
            + fr(R["inclinaison_gauche"]["bras"]["abduction_posee_deg"], 1) + "° à l'épaule (mesuré, G = D).",
            f"Base du thorax mesurée sur la silhouette : {fr(S['base_thorax_z_cm'], 2)} cm ; centre de hanche : y = "
            f"{fr(S['profondeur_hanche_y_cm'], 2)} cm (anneau vert, de profil) ; artefact fr3d/articulations/mesures_a1_a4.json.",
        ]
    else:
        lignes = [
            f"Vue {VUE[vue]} ; cou A4 : 2 rotules aux pivots de Dummy 13 (pivot de tête inchangé, 144,99 cm) ; aucune coque.",
            "Distance minimale tête–thorax / tête–épaules à fond de course : " + " ; ".join(
                f"{m.replace('_', ' ')} {cm(r['distances_cm']['tete_thorax'])} / {cm(r['distances_cm']['tete_epaules'])}"
                for m, r in list(R.items())[:3]) + " ;",
            "   " + " ; ".join(
                f"{m.replace('_', ' ')} {cm(r['distances_cm']['tete_thorax'])} / {cm(r['distances_cm']['tete_epaules'])}"
                for m, r in list(R.items())[3:]) + ".",
            "Butées mesurées rotule par rotule sur les maillages (dichotomie 0,1°) ; artefact fr3d/articulations/mesures_a1_a4.json.",
        ]
    y = cal.h - 30
    for ligne in reversed(lignes):
        cal.cartouche(ligne, 24, y, 22)
        y -= 38
    cal.anneau((36, y - 6), 11, 15, rx.ROUGE, 3)
    cal.cartouche("zone posée à fond de course, amplitude mesurée (somme des rotules)", 62, y - 6, 22)
    return cal


def main():
    a = arguments()
    sc = bpy.context.scene
    coques = sorted(o.name for o in sc.objects if "fr3d_source" in o.keys() and classer(o["fr3d_source"]) == COQUE)
    if coques:
        raise SystemExit(f"coques présentes dans la scène, rendu refusé : {coques}")
    A = json.loads(bpy.data.texts["FR3D_colonne_cou"].as_string())
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.echantillons
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    dossier = Path(a.dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    faits = []
    for sujet in ("colonne", "cou"):
        for vue in ("face", "trois-quarts", "profil"):
            if a.seulement and a.seulement != f"{sujet}_{vue}":
                continue
            cam = A["cameras"][f"{sujet}_{vue}"]
            sc.render.resolution_x, sc.render.resolution_y = cam["resolution"]
            sc.camera = bpy.data.objects[cam["objet"]]
            sc.camera.data.ortho_scale = cam["ortho_scale_cm"] * MARGE_CADRAGE
            visibilite(sujet, vue)
            cal = annoter(sc, sc.camera, A, sujet, vue)
            rx.rendre(sc, dossier, nom_planche(vue, "max", sujet), faits, vue)
            cal.vider()
    (dossier / "rendu.json").write_text(json.dumps({"echantillons": a.echantillons, "planches": faits},
                                                   indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
