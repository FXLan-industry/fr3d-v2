"""Rendu des planches du coude à axe incliné (FR3DV2-4), Cycles CPU.

    blender -b out/coude/scene-coude.blend --python-exit-code 1 --python fr3d/blender/rendu_coude.py -- \
        --dossier content/rendus/FR3DV2-4-passe-1 --echantillons 128 --largeur 1920

Planches (docs/PUBLIER.md §3), corps entier, aucune coque, aucun gros plan :
- `face-repos-coude.png` : bras le long du corps, extension complète ; silhouette 1,60 m en calque à
  40 % ; jeu main–hanche coté des deux côtés ; chaque coude entouré, l'angle de port mesuré dedans ;
- `trois-quarts-90-coude.png` : les deux coudes pliés à 90° ;
- `trois-quarts-max-coude.png` : flexion maximale mesurée ; la main désignée, avec sa position
  mesurée par rapport au centre d'épaule.
Tous les chiffres viennent de l'annotation `FR3D_coude` écrite par fr3d/blender/scene_coude.py
(mêmes valeurs que l'artefact fr3d/articulations/mesures_b3_coude.json). PNG maître + `-web.jpg`.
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
from fr3d.exploration.dummy13 import COQUE, classer  # noqa: E402
from fr3d.render import etiquettes as et  # noqa: E402
from fr3d.render.planches import nom_planche  # noqa: E402

fr = rx.fr
H_COTE = 32


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--dossier", required=True)
    p.add_argument("--echantillons", type=int, default=16)
    p.add_argument("--largeur", type=int, default=1920)
    return p.parse_args(argv)


def visibilite(montrer: set):
    for c in bpy.data.collections:
        if c.name.startswith("COUDE_"):
            c.hide_render = c.name not in montrer
    bpy.data.objects["REF_silhouette_calque"].hide_render = "calque" not in montrer


def points_articulations(cal, art):
    pts = {k: cal.px(v) for k, v in art.items() if k.split(".")[0] in ("epaule", "coude", "poignet", "hanche")}
    rx.poser_points(cal, list(pts.values()))
    return pts


def cote_en_bas(cal, texte, ancre, pos, interdits):
    """Libellé rouge sous la main, à l'extérieur de la jambe, relié au milieu de la cote."""
    w = cal.largeur_texte(texte, H_COTE)
    n = texte.count("\n") + 1
    hb = H_COTE * (1 + 1.25 * (n - 1)) + 14
    x0 = pos[0] - w / 2 - 8
    boite = (x0, pos[1] - hb / 2, x0 + w + 16, pos[1] + hb / 2)
    if any(et.recouvre(boite, p, rx.R_POINT + 3) for p in interdits):
        raise et.EtiquetageImpossible(f"la cote {texte!r} couvrirait une articulation")
    cal.trait((pos[0], boite[1]), ancre, 3, rx.ROUGE, 2)
    cal.poly([(boite[0], boite[1]), (boite[2], boite[1]), (boite[2], boite[3]), (boite[0], boite[3])], rx.BLANC, 1,
             force=1.25)
    cal.texte(texte, pos[0] - w / 2, pos[1], H_COTE, rx.ROUGE, 2)


def dehors(main, epaule) -> str:
    d = abs(main[0]) - abs(epaule[0])
    return f"{fr(abs(d), 1)} cm {'en dehors' if d > 0 else 'en dedans'}"


def lignes_bas(cal, lignes, h=24):
    y = cal.h - 30
    for ligne in reversed(lignes):
        cal.cartouche(ligne, 24, y, h)
        y -= 40


def annoter_face(sc, cam, A):
    cal = rx.Calque2D(sc, cam)
    art = A["extension"]
    for c in ("L", "R"):  # axes du bras et de l'avant-bras : l'angle de port se lit entre les deux traits
        e, o, w = (cal.px(art[f"{k}.{c}"]) for k in ("epaule", "coude", "poignet"))
        cal.trait(e, o, 3, rx.BLEU, 0)  # couche 0 : sous les cartouches des chiffres
        cal.trait(o, w, 3, rx.BLEU, 0)
    pts = points_articulations(cal, art)
    interdits = list(pts.values())
    for c, sg in (("L", 1.0), ("R", -1.0)):
        j = A["jeux"][c]
        a, b = cal.px(j["points"][0]), cal.px(j["points"][1])
        cal.trait(a, b, 5, rx.ROUGE, 3)
        for q in (a, b):
            cal.disque(q, 6, rx.ROUGE, 4)
        cote_en_bas(cal, f"jeu main–hanche {'G' if c == 'L' else 'D'}\n{fr(j['jeu_main_hanche_cm'], 2)} cm",
                    ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), cal.px((sg * 40.0, 0.0, 52.0)), interdits)
    boites = []
    for c in ("L", "R"):
        boites.append(rx.cercle_ecart(cal, pts[f"coude.{c}"], f"{fr(A['angle'][c]['futs_deg'], 1)}°", interdits, boites,
                                      r=95, h=30))
    rx.titre(cal, ["Coude B3 — charnière unique à axe incliné, bras le long du corps, extension complète",
                   "silhouette 1,60 m en calque à 40 % (A-pose) ; ossature nue de Dummy 13 ; aucune coque",
                   f"angle de port mesuré sur les maillages des fûts, plan frontal (cercles) : "
                   f"G {fr(A['angle']['L']['futs_deg'], 2)}°, D {fr(A['angle']['R']['futs_deg'], 2)}°"])
    lignes_bas(cal, [
        "Jeu = distance minimale réelle main ↔ barre de bassin / pivot de hanche / cuisse, os contre os.",
        "Même ossature, charnière plane (angle de port 0°) : contact main–hanche des deux côtés.",
        "Points bleus : centres d'épaule, de coude, de poignet, de hanche ; traits bleus : axes du bras et de l'avant-bras.",
        "Mesures : fr3d/articulations/mesures_b3_coude.json."])
    return cal


def annoter_trois_quarts(sc, cam, A, cle, angle_txt, lignes):
    cal = rx.Calque2D(sc, cam)
    art = A[cle]
    pts = points_articulations(cal, art)
    main = cal.px(art["main.L"])
    cal.disque(main, rx.R_POINT + 3, rx.BLANC, 3)
    cal.disque(main, rx.R_POINT, rx.ROUGE, 4)
    interdits = list(pts.values()) + [main]
    rx.cercle_ecart(cal, pts["coude.L"], angle_txt, interdits, r=95, h=30)
    fx = rx.figure_x(cal, [o for c in bpy.data.collections if c.name == f"COUDE_{cle}" for o in c.objects])
    items = [("main", lignes["main"], main, None), ("epaule", "centre d'épaule G", pts["epaule.L"], None)]
    rx.poser_etiquettes(cal, items, fx, interdits)
    rx.titre(cal, lignes["titre"])
    lignes_bas(cal, lignes["bas"])
    return cal


def main():
    a = arguments()
    sc = bpy.context.scene
    coques = sorted(o.name for o in sc.objects if "fr3d_source" in o.keys() and classer(o["fr3d_source"]) == COQUE)
    if coques:
        raise SystemExit(f"coques présentes dans la scène, rendu refusé : {coques}")
    A = json.loads(bpy.data.texts["FR3D_coude"].as_string())
    ratio = sc.render.resolution_y / sc.render.resolution_x
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.echantillons
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.transparent_max_bounces = 16
    sc.render.resolution_x = a.largeur
    sc.render.resolution_y = round(a.largeur * ratio)
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    dossier = Path(a.dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    faits = []
    fm = A["flexion_max"]

    visibilite({"COUDE_coude", "calque"})
    sc.camera = bpy.data.objects["REF_camera_coude_face"]
    cal = annoter_face(sc, sc.camera, A)
    rx.rendre(sc, dossier, nom_planche("face", "repos", "coude"), faits, "face")
    cal.vider()

    sc.camera = bpy.data.objects["REF_camera_coude_trois-quarts"]
    visibilite({"COUDE_90"})
    m90 = A["90"]["main.L"]
    cal = annoter_trois_quarts(sc, sc.camera, A, "90", "90°", {
        "titre": ["Coude B3 plié à 90° — trois-quarts, corps entier", "les deux coudes à 90° autour de leur axe incliné ; "
                  "ossature nue de Dummy 13 ; aucune coque"],
        "main": "centroïde de la main G",
        "bas": [f"À 90°, le centroïde de la main G est à {fr(A['90']['epaule.L'][1] - m90[1], 1)} cm devant le centre "
                f"d'épaule et {dehors(m90, A['90']['epaule.L'])} : l'angle de port se referme en pliant.",
                "Mesures : fr3d/articulations/mesures_b3_coude.json."]})
    rx.rendre(sc, dossier, nom_planche("trois-quarts", 90, "coude"), faits, "trois-quarts")
    cal.vider()

    visibilite({"COUDE_max"})
    cal = annoter_trois_quarts(sc, sc.camera, A, "max", f"{fr(fm['L']['flexion_deg'], 1)}°", {
        "titre": [f"Coude B3 en flexion maximale ({fr(fm['L']['flexion_deg'], 1)}°, première butée mesurée) — trois-quarts",
                  "butée : fût de l'avant-bras sur le pont de la chape, des deux côtés ; aucune coque"],
        "main": f"main devant l'épaule :\n{fr(fm['L']['en_avant_cm'], 1)} cm en avant,\n"
                f"{fr(fm['L']['en_dedans_cm'], 1)} cm en dedans",
        "bas": [f"Centroïde de la main contre centre d'épaule — G : {fr(fm['L']['en_avant_cm'], 2)} cm en avant, "
                f"{fr(fm['L']['en_dedans_cm'], 2)} cm en dedans ; D : {fr(fm['R']['en_avant_cm'], 2)} cm en avant, "
                f"{fr(fm['R']['en_dedans_cm'], 2)} cm en dedans.",
                "Mesures : fr3d/articulations/mesures_b3_coude.json."]})
    rx.rendre(sc, dossier, nom_planche("trois-quarts", "max", "coude"), faits, "trois-quarts")
    cal.vider()
    (Path(a.dossier) / "rendu.json").write_text(json.dumps({"echantillons": a.echantillons, "planches": faits},
                                                           indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
