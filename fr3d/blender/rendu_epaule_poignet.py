"""Rendu des planches FR3DV2-4, étape 3 (épaule B2, poignet B4), Cycles CPU.

    blender -b out/epaule_poignet/scene.blend --python-exit-code 1 --python fr3d/blender/rendu_epaule_poignet.py -- \
        --dossier content/rendus/FR3DV2-4-passe-3 --echantillons 128

Six planches (docs/PUBLIER.md §3), 2 880 px de large, trois corps entiers côte à côte, aucune coque, aucun gros
plan : `<vue>-max-epaule.png` et `<vue>-max-poignet.png` pour vue = face, trois-quarts, profil. Chaque corps
porte une position extrême par bras (G = gauche du personnage, D = droite) ; l'articulation posée est entourée
d'un cercle VIDE ; l'amplitude mesurée est dans sa propre étiquette (« G flexion 81,9° »), posée hors de la
figure et des cercles, reliée au cercle par un trait fin qui s'arrête au bord du cercle (rien n'est dessiné sur
l'articulation), court (≤ moitié de la distance cercle → bord du cadre) et jamais à travers le tronc ou une cuisse ;
un cercle ne dépasse pas 1,6 × R_CERCLE ; deux articulations à moins d'un diamètre l'une de l'autre partagent un
cercle, avec deux traits et deux étiquettes, sinon chacune a le sien. Ce
qui est petit (manchon de prono-supination, croisillon, rotule) est désigné par une flèche et un libellé court.
Placement : fr3d/render/etiquettes.py (`placer_autour`, silhouette rendue à 25 %) ; la mise en page relevée
est écrite dans `mise_en_page.json` et contrôlée (fr3d/render/mise_en_page.py) avant chaque rendu : une
planche où un libellé toucherait un cercle n'est pas rendue. Tous les chiffres viennent de l'annotation
`FR3D_epaule_poignet` écrite par fr3d/blender/scene_epaule_poignet.py (mêmes valeurs que
fr3d/articulations/mesures_b2_b4.json). PNG maître + `-web.jpg` 1 600 px. Refuse de rendre si une coque est
dans la scène.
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
from fr3d.render import mise_en_page as mp  # noqa: E402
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


def masque_figure(sc, dossier: Path) -> et.Masque:
    """Silhouette des corps visibles (planche courante), rendue à 25 % en 1 échantillon, fond transparent :
    les libellés se posent hors de la figure. Les réglages de rendu sont restitués."""
    import numpy as np
    r, cy = sc.render, sc.cycles
    sauve = (r.resolution_percentage, r.film_transparent, cy.samples, cy.use_denoising, r.filepath,
             r.image_settings.color_mode)
    visibles = {o for c in bpy.data.collections if c.name.startswith("PL_") and not c.hide_render
                for o in c.all_objects}
    caches = [o for o in sc.objects if o not in visibles and not o.hide_render and o.type != "CAMERA"
              and o.type != "LIGHT"]
    for o in caches:
        o.hide_render = True
    tmp = (dossier / "_masque_tmp.png").resolve()
    try:
        r.resolution_percentage, r.film_transparent, cy.samples, cy.use_denoising = 25, True, 1, False
        r.image_settings.color_mode = "RGBA"
        r.filepath = str(tmp)
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(str(tmp))
        w, h = img.size
        a = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1, :, 3] > 0.05  # lignes du haut en bas
        bpy.data.images.remove(img)
    finally:
        (r.resolution_percentage, r.film_transparent, cy.samples, cy.use_denoising, r.filepath,
         r.image_settings.color_mode) = sauve
        for o in caches:
            o.hide_render = False
        tmp.unlink(missing_ok=True)
    print(f"[masque] {w} x {h}, {int(a.sum())} px de figure")
    return et.Masque(a.tolist(), echelle=sc.render.resolution_x / w)


GROUPES_CORPS = {"tronc": ("D13_chest", "D13_waist", "D13_hips", "D13_hip.L", "D13_hip.R"),
                 "cuisse G": ("D13_thigh.L",), "cuisse D": ("D13_thigh.R",)}


def relever_corps(cal, sujet, vue, n):
    """Polygones du corps que les traits ne traversent pas : tronc (avec le bassin) et cuisses, enveloppes
    convexes des sommets projetés des pièces de l'ossature, pour chaque corps de la planche."""
    from mathutils import Vector
    for i in range(n):
        objs = [o for c in bpy.data.collections if c.name == f"PL_{sujet}_{vue}_{i}" for o in c.all_objects
                if o.type == "MESH"]
        for nom, pieces in GROUPES_CORPS.items():
            sel = [o for o in objs if o.name.split("~")[0] in pieces]
            if not sel:
                raise SystemExit(f"PL_{sujet}_{vue}_{i} : pièces {pieces} introuvables")
            pts = cal.px_sommets(sel)
            # contrôle de la projection rapide (orthographique) contre world_to_camera_view, sur l'origine
            p = Vector(sel[0].matrix_world.translation)
            if math.dist(cal.px(p), cal.px_ortho(p)) > 0.5:
                raise SystemExit(f"projection incohérente : {cal.px(p)} != {cal.px_ortho(p)}")
            cal.relever_polygone(f"{nom} (corps {i})", mp.enveloppe_convexe(pts.tolist()))


def annoter(sc, cam, A, sujet, vue, masque):
    """Cercles vides sur les articulations ; chaque valeur dans sa propre étiquette, hors de la figure et des
    cercles, reliée au cercle par un trait fin (FR3DV2-4 : « je ne vois pas les poignets »)."""
    cal = rx.Calque2D(sc, cam)
    corps = A["planches"][sujet][vue]
    cotes_visibles = ("L", "R") if vue != "profil" else ("L",)
    lieu = "epaule" if sujet == "epaule" else "poignet"
    cercles, demandes = [], []
    for i, ann in enumerate(corps):
        P = {k: cal.px(v) for k, v in ann["art"].items()}
        cx = cal.px(ann["decalage"])[0]
        titres = []
        for c in ("L", "R"):
            po = ann["poses"].get(c)
            g = "G" if c == "L" else "D"
            titres.append(f"{g} : {LONG[sujet][po['mouvement']]} {fr(po['butee_deg'], 1)}°" if po else f"{g} : repos")
        cal.cartouche(titres[0], cx, 40, H_TITRE, rx.NOIR, "CENTER")
        cal.cartouche(titres[1], cx, 88, H_TITRE, rx.NOIR, "CENTER")
        # de profil, le côté droit est derrière le corps : sa valeur est dans le titre
        poses = [(c, ann["poses"][c]) for c in cotes_visibles if ann["poses"].get(c)]
        ecart = math.dist(P[f"{lieu}.L"], P[f"{lieu}.R"]) if len(poses) == 2 else math.inf
        # à moins d'un diamètre l'une de l'autre : un seul cercle (rayon extérieur ≤ 1,6 R), deux traits,
        # deux étiquettes ; plus loin : un cercle par articulation, réduits juste assez pour ne pas se toucher
        proches = ecart < 2 * R_CERCLE
        r_seul = min(R_CERCLE, ecart / 2 - 8)
        if proches:
            a_, b_ = P[f"{lieu}.L"], P[f"{lieu}.R"]
            centre = ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)
            cercles.append((centre, min(mp.FACTEUR_RAYON_MAX * R_CERCLE - 2, ecart / 2 + R_CERCLE)))
        for c, po in poses:
            p = P[f"{lieu}.{c}"]
            if not proches:
                cercles.append((p, r_seul))
            ce, rc = cercles[-1]
            nom_mv = f"{'G' if c == 'L' else 'D'} {COURT[po['mouvement']]}"
            texte = f"{nom_mv} {fr(po['butee_deg'], 1)}°"
            texte2 = f"{nom_mv}\n{fr(po['butee_deg'], 1)}°"  # repli, plus étroit, si la ligne ne tient nulle part
            demandes.append({"cle": f"{i}{c}", "texte": texte, "largeur": cal.largeur_texte(texte, H_ETIQ),
                             "variantes": [{"texte": texte2, "largeur": cal.largeur_texte(texte2, H_ETIQ),
                                            "lignes": 2}],
                             "lignes": 1, "cible": ce, "rayon": rc, "valeur": True,
                             # l'étiquette va du côté de l'articulation, vers l'extérieur du corps
                             "cote": "droite" if p[0] >= (ce[0] if proches else cx) else "gauche"})
    for c, r in cercles:
        cal.anneau(c, r - 3, r + 2, rx.ROUGE, 3, role="articulation")
    # renvois : ce qui est petit (manchon de prono-supination, croisillon, rotule) désigné par une flèche
    if sujet == "poignet":
        ann = corps[2]
        items = [("manchon", "manchon de\nprono-supination", cal.px(ann["art"]["manchon.L"])),
                 ("croisillon", "croisillon\n(poignet)", cal.px(ann["art"]["poignet.L"]))]
    else:
        items = [("rotule", "rotule B2\n(cuvette ajourée)", cal.px(corps[0]["art"]["epaule.L"]))]
    for k, t, p in items:
        # la flèche entre dans le cercle d'articulation qui contient la pièce : c'est lui, sa cible lisible
        autour = [(c, r) for c, r in cercles if math.dist(c, p) < r]
        disque = min(autour, key=lambda cr: math.dist(cr[0], p)) if autour else (p, 0.0)
        demandes.append({"cle": k, "texte": t, "largeur": cal.largeur_texte(t, H_ETIQ), "lignes": t.count("\n") + 1,
                         "cible": p, "rayon": rx.R_POINT + 6, "valeur": False, "cote": None, "disque": disque})
    legende(cal, A, sujet, vue)
    cal.rayon_ref = R_CERCLE
    relever_corps(cal, sujet, vue, len(corps))
    places = et.placer_autour(demandes, cal.w, cal.h, H_ETIQ, cercles=cercles, obstacles=list(cal.plaques),
                              masque=masque, polygones=[p["points"] for p in cal.polygones])
    par_cle = {d["cle"]: d for d in demandes}
    for e in places:
        dm = par_cle[e.cle]
        valeur = dm["valeur"]
        bord, bout = e.trait
        if valeur:
            cal.trait(bord, bout, 3, rx.ROUGE, 2)
            cal.relever_trait(e.texte, bord, bout, dm["cible"], dm["rayon"])
        else:
            rl.fleche(cal, bord, e.point)
            cal.relever_trait(e.texte, bord, e.point, e.point, 0.0)
        cal.plaque(e.boite)
        cal.texte(e.texte, e.boite[0] + 8, (e.boite[1] + e.boite[3]) / 2, H_ETIQ, rx.ROUGE if valeur else rx.NOIR, 2)
    return cal


def legende(cal, A, sujet, vue):
    """Légende du bas : distances minimales mesurées à chaque butée (cm, os contre os)."""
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
    cal.cartouche("articulation posée à fond de course ; amplitude mesurée dans l'étiquette reliée au cercle",
                  62, y - 6, 24)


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
            masque = masque_figure(sc, dossier)
            cal = annoter(sc, sc.camera, A, sujet, vue, masque)
            nom = nom_planche(vue, "max", sujet)
            pages[nom] = cal.mise_en_page()
            erreurs = mp.controler(pages[nom])
            if erreurs and a.sans_rendu:  # contrôle seul : on relève tout, le test dira ce qui ne va pas
                print(f"[mise en page] {nom} : {len(erreurs)} erreur(s)")
            elif erreurs:  # une planche où un libellé cache une articulation n'est pas rendue
                raise SystemExit(f"{nom} : mise en page refusée :\n  " + "\n  ".join(erreurs))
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
