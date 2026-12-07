"""Rendu des planches FR3DV2-4, étape 4 (colonne A1, cou A4), Cycles CPU.

    blender -b out/colonne_cou/scene.blend --python-exit-code 1 --python fr3d/blender/rendu_colonne_cou.py -- \
        --dossier content/rendus/FR3DV2-4-passe-4 --echantillons 128

Six planches (docs/PUBLIER.md §3), 2 880 px de large, cinq corps entiers côte à côte, aucune coque, aucun gros
plan : `<vue>-max-colonne.png` et `<vue>-max-cou.png` pour vue = face, trois-quarts, profil. Corps 1 : repos, avec
la silhouette en calque à 40 % et les mesures (base du thorax, centre de hanche ; axe du cou) ; corps 2 à 5 :
flexion, extension, inclinaison gauche, rotation gauche à fond de course (la droite est le miroir, mesurée).

Mise en page (docs/PUBLIER.md §3bis, la même que l'étape 3) : la zone posée est entourée d'un cercle VIDE (trait
seul) ; la valeur est dans sa propre étiquette, dans la marge grise, reliée au cercle par un trait fin qui s'arrête
au bord du cercle et ne traverse ni tronc, ni bassin, ni cuisse ; ce qui est petit (rotules, mesures) est désigné
par une flèche. Placement : fr3d/render/etiquettes.py (`placer_autour`) avec deux masques rendus à 25 % : la
figure entière (aucune boîte à moins de GARDE_PX) et le tronc + bassin + cuisses (aucun trait). La mise en page
relevée est écrite dans `mise_en_page.json` avec ses relevés d'enveloppe et contrôlée (fr3d/render/mise_en_page.py)
avant chaque rendu : une planche non conforme n'est pas rendue. Tous les chiffres viennent de l'annotation
`FR3D_colonne_cou` écrite par fr3d/blender/scene_colonne_cou.py (mêmes valeurs que
fr3d/articulations/mesures_a1_a4.json). PNG maître + `-web.jpg` 1 600 px. Refuse de rendre si une coque est dans
la scène.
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

from fr3d.blender import rendu_epaule_poignet as rep  # noqa: E402
from fr3d.blender import rendu_exploration as rx  # noqa: E402
from fr3d.blender import rendu_longueurs as rl  # noqa: E402
from fr3d.exploration.dummy13 import COQUE, classer  # noqa: E402
from fr3d.render import etiquettes as et  # noqa: E402
from fr3d.render import mise_en_page as mp  # noqa: E402
from fr3d.render.planches import nom_planche  # noqa: E402

fr = rx.fr
H_TITRE = 30
H_ETIQ = 26
R_CERCLE = 70
GARDE_PX = 12.0            # aucune boîte d'annotation à moins de GARDE_PX de la figure (silhouette comprise)
RETRAIT_TRAIT_PX = 6.0     # le trait peut toucher la figure dans ses 6 derniers px, au bord du cercle
MARGE_CADRAGE = 1.10       # la silhouette (profil) déborde des pièces d'ossature qui ont fixé le cadrage
TITRE = {"repos": "repos (silhouette à 40 %)", "flexion": "flexion", "extension": "extension",
         "inclinaison_gauche": "inclinaison gauche", "rotation_gauche": "rotation gauche"}
VUE = {"face": "de face", "trois-quarts": "de trois-quarts (avant gauche)", "profil": "de profil (côté gauche)"}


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


def tronc_bassin_cuisse(o) -> bool:
    """Ce qu'un trait d'étiquette ne traverse jamais : tronc (poitrine, colonne), bassin, cuisses de l'ossature.
    La silhouette (calque à 40 %, corps au repos) n'en fait pas partie : la colonne est dedans, tout trait vers elle
    traverse la peau ; mais aucune boîte ne s'en approche à moins de GARDE_PX (masque de la figure entière)."""
    n = o.get("fr3d_instance", o.name.split("~")[0])
    return n in ("D13_chest", "D13_hips") or n.startswith(("D13_hip.", "D13_thigh.", "FR2_sq_lombaire_"))


def masque_parties(sc, dossier, garder):
    """Masque de la planche courante réduit aux objets `garder(o)`."""
    visibles = [o for c in bpy.data.collections if c.name.startswith("PL_") and not c.hide_render
                for o in c.all_objects]
    caches = [o for o in visibles if not garder(o) and not o.hide_render]
    for o in caches:
        o.hide_render = True
    try:
        return rep.masque_figure(sc, dossier)
    finally:
        for o in caches:
            o.hide_render = False


def cm(v):
    return "contact" if v is None or v <= 0 else f"{fr(v, 2)} cm"


def deg(v):
    return fr(v, 2 if abs(v * 10 - round(v * 10)) > 1e-6 else 1)


def annoter(sc, cam, A, sujet, vue, masque, masque_traits):
    cal = rx.Calque2D(sc, cam)
    corps = A["planches"][sujet][vue]
    S = A["silhouette"]
    cercles, demandes = [], []
    for i, ann in enumerate(corps):
        cx = cal.px(ann["decalage"])[0]
        mv = ann["mouvement"]
        n = len(ann["butees_deg"] or [])
        z = cal.px(ann["zone"])
        rot = [cal.px(p) for p in ann["rotules"]]
        r = min(mp.PLAFOND_RAYON * R_CERCLE, max(R_CERCLE, max(math.dist(z, p) for p in rot) + 26))
        cercles.append((z, r))
        if mv == "repos":
            cal.cartouche(TITRE[mv], cx, 40, H_TITRE, rx.NOIR, "CENTER")
            if sujet == "colonne":
                texte = f"hanche → thorax {fr(S['segment_hanche_thorax_cm'], 2)} cm"
                # le centre de hanche mesuré est sur le bassin : aucun trait n'y va sans le traverser — sa valeur
                # est dans la légende du bas
                pts = [("base", f"base du thorax\nmesurée {fr(S['base_thorax_z_cm'], 2)} cm", cal.px(ann["base_thorax"]))]
            else:
                texte = f"pivots avancés de {fr(-A['deplacement_tete_cm'], 2)} cm"
                pts = [("axe", f"axe du cou mesuré\n(y {fr(S['axe_cou_y_cm'], 2)} cm)", cal.px(ann["tete"]))]
            demandes.append({"cle": f"{i}v", "texte": texte, "largeur": cal.largeur_texte(texte, H_ETIQ), "lignes": 1,
                             "cible": z, "rayon": r, "valeur": True, "cote": "droite"})
            for k, t, p in pts:
                rx.poser_points(cal, [p])
                demandes.append({"cle": f"{i}{k}", "texte": t, "largeur": cal.largeur_texte(t, H_ETIQ),
                                 "lignes": t.count("\n") + 1, "cible": p, "rayon": rx.R_POINT + 6, "valeur": False,
                                 "cote": "droite"})
            continue
        tot = ann["total_deg"]
        cal.cartouche(TITRE[mv], cx, 40, H_TITRE, rx.NOIR, "CENTER")
        sous = f"{n} rotules × {deg(ann['butees_deg'][0])}°"
        if ann.get("bras") and ann["bras"]["abduction_posee_deg"]:
            sous += f" ; bras G écarté de {fr(ann['bras']['abduction_posee_deg'], 1)}°"
        cal.cartouche(sous, cx, 84, H_TITRE - 6, rx.NOIR, "CENTER")
        texte = f"{TITRE[mv].split()[0]} {fr(tot, 1)}°"
        demandes.append({"cle": f"{i}v", "texte": texte, "largeur": cal.largeur_texte(texte, H_ETIQ), "lignes": 1,
                         "cible": z, "rayon": r, "valeur": True, "cote": "droite" if i < 4 else "gauche"})
    for c, r in cercles:
        cal.anneau(c, r - 3, r + 2, rx.ROUGE, 3, role="zone")
    # renvois : ce qui est petit (les rotules) sur le corps en flexion
    ann = corps[1]
    if sujet == "colonne":
        items = [("r4", "rotule 4 =\nbase du thorax", cal.px(ann["rotules"][3])),
                 ("r1", "rotule 1\n(sur le bassin)", cal.px(ann["rotules"][0]))]
    else:
        items = [("r2", "rotule haute =\npivot de tête", cal.px(ann["rotules"][1])),
                 ("r1", "rotule basse\n(pivot du cou)", cal.px(ann["rotules"][0]))]
    for k, t, p in items:
        demandes.append({"cle": k, "texte": t, "largeur": cal.largeur_texte(t, H_ETIQ), "lignes": t.count("\n") + 1,
                         "cible": p, "rayon": rx.R_POINT + 6, "valeur": False, "cote": None})
    legende(cal, A, sujet, vue)
    places = et.placer_autour(demandes, cal.w, cal.h, H_ETIQ, cercles=cercles, obstacles=list(cal.plaques),
                              masque=masque, marge_figure=GARDE_PX + 2, masque_traits=masque_traits,
                              retrait_trait=RETRAIT_TRAIT_PX)
    par_cle = {d["cle"]: d for d in demandes}
    traits = []
    for e in places:
        valeur = par_cle[e.cle]["valeur"]
        bord, bout = e.trait
        if valeur:
            cal.trait(bord, bout, 3, rx.ROUGE, 2)
        else:
            rl.fleche(cal, bord, e.point)
        cal.plaque(e.boite)
        cal.texte(e.texte, e.boite[0] + 8, (e.boite[1] + e.boite[3]) / 2, H_ETIQ, rx.ROUGE if valeur else rx.NOIR, 2)
        traits.append({"cle": e.cle, "de": [round(v, 1) for v in bord], "a": [round(v, 1) for v in bout],
                       "px_sur_figure": round(mp.trait_sur_figure_px(bord, bout, masque_traits.occupe,
                                                                     RETRAIT_TRAIT_PX), 1)})
    return cal, traits


def legende(cal, A, sujet, vue):
    """Légende du bas : distances minimales mesurées à chaque fond de course (os contre os)."""
    R = A["resultats"][sujet]
    S = A["silhouette"]
    if sujet == "colonne":
        b = R["inclinaison_gauche"]["bras"]
        lignes = [
            f"Vue {VUE[vue]} ; ossature nue de Dummy 13 + colonne A1 (4 rotules) + cou A4 + épaule, coude, poignet ; aucune coque.",
            "Distance minimale thorax–bassin à fond de course : " + " ; ".join(
                f"{m.replace('_', ' ')} {cm(r['distances_cm']['thorax_bassin'])}" for m, r in R.items()) + ".",
            f"Inclinaison, bras pendant : le bras touche la hanche à {fr(b['inclinaison_disponible_bras_pendant_deg'], 1)}° ; "
            f"à {fr(R['inclinaison_gauche']['total_deg'], 1)}°, il est écarté de {fr(b['abduction_posee_deg'], 1)}° "
            "à l'épaule (mesuré, G = D).",
            f"Base du thorax mesurée sur la silhouette : {fr(S['base_thorax_z_cm'], 2)} cm ; centre de hanche : y = "
            f"{fr(S['profondeur_hanche_y_cm'], 2)} cm ; artefact fr3d/articulations/mesures_a1_a4.json.",
        ]
    else:
        items = list(R.items())
        lignes = [
            f"Vue {VUE[vue]} ; cou A4 : 2 rotules sur l'axe du cou mesuré (y {fr(S['axe_cou_y_cm'], 2)} cm), pivots "
            "aux hauteurs de Dummy 13 ; aucune coque.",
            "Distance minimale tête–thorax / tête–épaules à fond de course : " + " ; ".join(
                f"{m.replace('_', ' ')} {cm(r['distances_cm']['tete_thorax'])} / {cm(r['distances_cm']['tete_epaules'])}"
                for m, r in items[:3]) + " ;",
            "   " + " ; ".join(
                f"{m.replace('_', ' ')} {cm(r['distances_cm']['tete_thorax'])} / {cm(r['distances_cm']['tete_epaules'])}"
                for m, r in items[3:]) + ".",
            "Butées mesurées rotule par rotule sur les maillages (dichotomie 0,1°) ; artefact fr3d/articulations/mesures_a1_a4.json.",
        ]
    y = cal.h - 30
    for ligne in reversed(lignes):
        cal.cartouche(ligne, 24, y, 22)
        y -= 38
    cal.anneau((36, y - 6), 11, 15, rx.ROUGE, 3)
    cal.cartouche("zone posée à fond de course ; amplitude mesurée (somme des rotules) dans l'étiquette reliée au cercle",
                  62, y - 6, 22)


def main():
    a = arguments()
    sc = bpy.context.scene
    coques = sorted(o.name for o in sc.objects if "fr3d_source" in o.keys() and classer(o["fr3d_source"]) == COQUE)
    if coques:
        raise SystemExit(f"coques présentes dans la scène, rendu refusé : {coques}")
    A = json.loads(bpy.data.texts["FR3D_colonne_cou"].as_string())
    art = json.loads((RACINE / "fr3d/articulations/mesures_a1_a4.json").read_text(encoding="utf-8"))
    A["deplacement_tete_cm"] = art["pivots"]["deplacement"][1]
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.echantillons
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    dossier = Path(a.dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    faits, pages, refus = [], {}, []
    for sujet in ("colonne", "cou"):
        for vue in ("face", "trois-quarts", "profil"):
            if a.seulement and a.seulement != f"{sujet}_{vue}":
                continue
            cam = A["cameras"][f"{sujet}_{vue}"]
            sc.render.resolution_x, sc.render.resolution_y = cam["resolution"]
            sc.camera = bpy.data.objects[cam["objet"]]
            sc.camera.data.ortho_scale = cam["ortho_scale_cm"] * MARGE_CADRAGE
            visibilite(sujet, vue)
            masque = rep.masque_figure(sc, dossier)
            masque_traits = masque_parties(sc, dossier, tronc_bassin_cuisse)
            cal, traits = annoter(sc, sc.camera, A, sujet, vue, masque, masque_traits)
            nom = nom_planche(vue, "max", sujet)
            page = cal.mise_en_page()
            page["r_cercle_px"] = R_CERCLE
            page["enveloppe"] = {"garde_px": GARDE_PX, "retrait_trait_px": RETRAIT_TRAIT_PX,
                                 "boites_sur_figure": mp.boites_sur_figure(page, masque.occupe, GARDE_PX),
                                 "traits": traits}
            pages[nom] = page
            erreurs = mp.controler(page)
            print(f"[mise en page] {nom} : {len(erreurs)} erreur(s)")
            for e in erreurs:
                print(f"[mise en page]     - {e}")
            if erreurs:   # une planche non conforme n'est pas rendue
                refus.append(nom)
            elif not a.sans_rendu:
                rx.rendre(sc, dossier, nom, faits, vue)
            cal.vider()
    jeton = datetime.datetime.now().isoformat(timespec="seconds")  # lie mise_en_page.json aux PNG de ce passage
    (dossier / "mise_en_page.json").write_text(json.dumps({"script": "fr3d/blender/rendu_colonne_cou.py",
                                                           "jeton": jeton, "planches": pages},
                                                          indent=1, ensure_ascii=False), encoding="utf-8")
    if refus:
        raise SystemExit(f"mise en page refusée : {refus}")
    if a.sans_rendu:
        return
    (dossier / "rendu.json").write_text(json.dumps({"echantillons": a.echantillons, "jeton": jeton, "planches": faits},
                                                   indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
