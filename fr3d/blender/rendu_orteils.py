"""Rendu des planches FR3DV2-4, étape 6 (C4 orteils), Cycles CPU.

    blender -b out/orteils/scene.blend --python-exit-code 1 --python fr3d/blender/rendu_orteils.py -- \
        --dossier content/rendus/FR3DV2-4-passe-7 --echantillons 128

Planches (docs/PUBLIER.md §3), corps entiers, aucune coque :
- `<vue>-max-orteils.png` (face, trois-quarts, profil) : repos (silhouette à 40 %) et les positions extrêmes de la
  MTP — extension G à la butée, flexion D à la butée ;
- `profil-60-orteils.png` : de profil, pied à plat contre pied en demi-pointe (cheville 50°, MTP 60°) — ce que
  l'inclinaison du pied change.

Sur chaque planche, un ENCART du pied dans la marge grise : une copie des pièces du pied (C3 talus / pied, C4) à
échelle fixe (le même facteur pour toute la passe), posée dans le plan des corps, hors de la figure. Le facteur est le
plus petit entier pour lequel les orteils (le diamètre de la barre des phalanges, la pièce la plus fine) dépassent
12 px dans l'image -web de 1 600 px — au repos, sur un téléphone, ils en font environ 3. Contrôlé
(fr3d/render/mise_en_page.py, `controler_encarts`) avec le reste de la mise en page : cercles vides, rayon ≤ 1,6 ×
R_CERCLE, étiquettes dans la marge grise, traits courts qui ne traversent ni tronc ni cuisse, garde de 12 px autour
de la figure — encart compris. Une planche non conforme n'est pas rendue. Chiffres : annotation `FR3D_orteils` de
fr3d/blender/scene_orteils.py (mêmes valeurs que fr3d/articulations/mesures_c4.json). Refuse de rendre si une coque
est dans la scène.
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
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from fr3d.blender import rendu_epaule_poignet as rep  # noqa: E402
from fr3d.blender import rendu_exploration as rx  # noqa: E402
from fr3d.blender import rendu_jambes as rj  # noqa: E402
from fr3d.exploration.dummy13 import COQUE, classer  # noqa: E402
from fr3d.render import etiquettes as et  # noqa: E402
from fr3d.render import mise_en_page as mp  # noqa: E402
from fr3d.render.planches import nom_planche  # noqa: E402

fr = rx.fr
H_TITRE = 30
H_ETIQ = 26
R_CERCLE = 70
GARDE_PX = 12.0
MARGE_CADRAGE = 1.10
DISTANCE_CAMERA = 2000.0      # fr3d.blender.scene_jambes.camera : la caméra est à 2 000 cm du plan des corps
GRIS_SOL = (0.25, 0.25, 0.25)
VUE = {"face": "de face", "trois-quarts": "de trois-quarts (avant gauche)", "profil": "de profil (côté gauche)"}
# planche -> (sujet de la scène, vue, pose du nom de fichier, encarts : [(corps, côté, libellé)])
PLANCHES = [
    ("orteils", "face", "max", [(1, "L", "G extension"), (1, "R", "D flexion")]),
    ("orteils", "trois-quarts", "max", [(1, "L", "G extension"), (1, "R", "D flexion")]),
    ("orteils", "profil", "max", [(0, "L", "repos"), (1, "L", "G extension")]),
    ("demipointe", "profil", 60, [(0, "L", "pied à plat"), (1, "L", "demi-pointe")]),
]


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--dossier", required=True)
    p.add_argument("--echantillons", type=int, default=16)
    p.add_argument("--seulement", default=None, help="sujet_vue : une seule planche (essais)")
    p.add_argument("--sans-rendu", action="store_true")
    return p.parse_args(argv)


def visibilite(sujet: str, vue: str):
    for c in bpy.data.collections:
        if c.name.startswith("PL_"):
            c.hide_render = not c.name.startswith(f"PL_{sujet}_{vue}_")


def cm(v):
    return "contact" if v is None or v <= 0 else f"{fr(v, 2)} cm"


def px_par_cm_web(cam: dict) -> float:
    """Pixels de l'image -web par cm, dans le plan des corps."""
    w, h = cam["resolution"]
    k = cam["ortho_scale_cm"] * MARGE_CADRAGE / max(w, h)
    return (rx.LARGEUR_WEB / w) / k


def facteur_encart(A) -> int:
    """Le plus petit entier qui porte le diamètre des phalanges au-delà de 12 px web, sur TOUTES les planches."""
    d = 2 * A["rayon_phalanges_cm"]
    pires = min(px_par_cm_web(A["cameras"][f"{s}_{v}"]) for s, v, _, _ in PLANCHES)
    k = 1
    while not d * k * pires > mp.SEUIL_PX_WEB + 1.0:   # 1 px de marge : l'image -web est rééchantillonnée
        k += 1
    return k


def point_plan(cal, x, y) -> Vector:
    """Le point du plan des corps (à DISTANCE_CAMERA de la caméra) qui se projette sur le pixel (x, y)."""
    return (cal.o + cal.avant * DISTANCE_CAMERA + cal.droite * ((x - cal.w / 2) * cal.k)
            + cal.haut * ((cal.h / 2 - y) * cal.k))


def boite_px(cal, objets) -> list:
    pts = cal.px_sommets(objets)
    return [float(pts[:, 0].min()), float(pts[:, 1].min()), float(pts[:, 0].max()), float(pts[:, 1].max())]


def chercher_place(taille, cible, masque, occupes, w, h, marge=24.0):
    """Coin haut-gauche d'une boîte de `taille` (w, h) libre : hors de la figure (garde comprise), hors des boîtes
    déjà posées, dans le cadre ; la plus proche de `cible`."""
    bw, bh = taille
    meilleur = None
    for y in np.arange(marge, h - bh - marge, 16.0):
        for x in np.arange(marge, w - bw - marge, 16.0):
            b = (x, y, x + bw, y + bh)
            if masque.occupe(b, GARDE_PX + 4) or any(mp.chevauche(b, o) for o in occupes):
                continue
            d = math.dist((x + bw / 2, y + bh / 2), cible)
            if meilleur is None or d < meilleur[0]:
                meilleur = (d, b)
    if meilleur is None:
        raise SystemExit(f"aucune place libre pour un encart de {bw:.0f} x {bh:.0f} px")
    return meilleur[1]


def poser_encarts(sc, cal, A, sujet, vue, demandes, k, masque0, occupes):
    """Copies agrandies (×k) des pièces du pied, dans le plan des corps, dans la marge grise. Renvoie la liste des
    encarts relevés (boîte, libellé, orteils en px web) et les objets créés."""
    corps = A["planches"][sujet][vue]
    coll = bpy.data.collections.new(f"PL_{sujet}_{vue}_encart")
    sc.collection.children.link(coll)
    cam = A["cameras"][f"{sujet}_{vue}"]
    ppcm = px_par_cm_web(cam)
    encarts, crees = [], []
    for i, c, libelle in demandes:
        pied = corps[i]["pieds"][c]
        objs = [bpy.data.objects[n] for n in pied["objets"]]
        b0 = boite_px(cal, objs)
        bw, bh = (b0[2] - b0[0]) * k, (b0[3] - b0[1]) * k
        cible = cal.px(pied["centre"])
        b = chercher_place((max(bw + 16, 360), bh + 16 + 64), cible, masque0, occupes, cal.w, cal.h)
        occupes.append(b)
        # centre de l'encart (sous la place du libellé), dans le plan des corps
        cx, cy = (b[0] + b[2]) / 2, b[1] + 64 + (bh + 16) / 2
        pc = Vector(cal.px(pied["centre"]))
        c0 = (b0[0] + b0[2]) / 2, (b0[1] + b0[3]) / 2
        # on agrandit autour du centre de la boîte projetée du pied (le point du plan des corps qui s'y projette)
        P0 = point_plan(cal, *c0)
        P1 = point_plan(cal, cx, cy)
        T = Matrix.Translation(P1) @ Matrix.Scale(k, 4) @ Matrix.Translation(-P0)
        nouveaux = []
        for o in objs:
            n = bpy.data.objects.new(o.name.split("~")[0] + f"~encart_{sujet}_{vue}_{i}{c}", o.data)
            n.matrix_world = T @ o.matrix_world
            n.visible_shadow = False   # l'encart n'ombre pas les corps
            coll.objects.link(n)
            nouveaux.append(n)
        crees += nouveaux
        bpy.context.view_layer.update()
        bb = boite_px(cal, nouveaux)
        # le sol (z = 0) dans l'encart : un trait gris sous le pied
        sol = cal.px(T @ Vector((pied["centre"][0], pied["centre"][1], 0.0)))
        cal.trait((bb[0] - 6, sol[1]), (bb[2] + 6, sol[1]), 2, GRIS_SOL, 1)
        orteils = [n for n in nouveaux if n.name.split("~")[0] in {x.split("~")[0] for x in pied["orteils"]}]
        bo = boite_px(cal, orteils)
        texte = f"encart ×{k} : {libelle}"
        cal.cartouche(texte, (bb[0] + bb[2]) / 2, bb[1] - 36, H_ETIQ, rx.NOIR, "CENTER")
        encarts.append({"nom": f"{libelle} (corps {i}, {c})", "facteur": k, "boite": [round(v, 1) for v in bb],
                        "sur_figure": bool(masque0.occupe(bb, GARDE_PX)),
                        "orteils_px_web": round(2 * A["rayon_phalanges_cm"] * k * ppcm, 2),
                        "orteils_boite_px_web": [round((bo[2] - bo[0]) * rx.LARGEUR_WEB / cal.w, 1),
                                                 round((bo[3] - bo[1]) * rx.LARGEUR_WEB / cal.w, 1)],
                        "orteils_px_web_sans_encart": round(2 * A["rayon_phalanges_cm"] * ppcm, 2)})
    return encarts, crees, coll


def legende(cal, A, sujet, vue, k, encarts):
    r = A["resultats"]["C4_orteils"]
    b = A["butees"]
    ax = A["axe"]["L"]
    tete = f"Vue {VUE[vue]} ; ossature nue de Dummy 13 + C1, C2, C3, C4 ; aucune coque ; G = gauche."
    e0 = encarts[0]
    lignes = [tete]
    if sujet == "orteils":
        lignes += [f"MTP (C4) : extension {fr(b['L']['extension'], 1)}° (cible 60°), flexion {fr(b['R']['flexion'], 1)}° "
                   f"(butée explicite à 0°) ; G = D. Axe transverse des 1re et 2e têtes, y {fr(ax['y_cm'], 2)} cm, "
                   f"z {fr(ax['z_cm'], 1)} cm (hypothèse : tête non mesurable sur la silhouette).",
                   f"Sol : point le plus bas à la butée d'extension {cm(r['L']['extension']['sol']['point_bas_cm'])} au-dessus "
                   f"de z = 0 ; au repos {cm(A['repos']['sol']['point_bas_cm'])}."]
    else:
        dp = A["poses"]["demi_pointe"]
        p = dp["sol"]["pieds"]["L"]
        lignes += [f"Demi-pointe (deux pieds) : cheville 50°, MTP 60° ; le corps monte de {fr(dp['decalage_vertical_cm'], 2)} cm, "
                   f"la tête des métatarsiens reste au sol (dessous {cm(p['tete_metatarsiens']['dessous_z'])}) ;",
                   f"talon {cm(p['talon']['dessous_z'])} au-dessus du sol (repos {cm(A['repos']['sol']['pieds']['L']['talon']['dessous_z'])}), "
                   f"bout des orteils {cm(p['bout_orteils']['dessous_z'])} : l'équilibre est hors critère."]
    lignes += [f"Encarts ×{k}, échelle fixe pour toute la passe : orteils Ø {fr(2 * A['rayon_phalanges_cm'], 1)} cm = "
               f"{fr(e0['orteils_px_web'], 1)} px à 1 600 px de large ({fr(e0['orteils_px_web_sans_encart'], 1)} px sans "
               "encart) ; trait gris : le sol.",
               "Artefact fr3d/articulations/mesures_c4.json (butées mesurées sur les maillages, dichotomie 0,1°)."]
    y = cal.h - 30
    for ligne in reversed(lignes):
        cal.cartouche(ligne, 24, y, 22)
        y -= 38
    cal.anneau((36, y - 6), 11, 15, rx.ROUGE, 3)
    cal.cartouche("articulation métatarso-phalangienne ; angle et sol dans l'étiquette", 62, y - 6, 22)


def annoter(sc, cam, A, sujet, vue, demandes_encarts, k, dossier):
    cal = rx.Calque2D(sc, cam)
    corps = A["planches"][sujet][vue]
    cotes_visibles = ("L", "R") if vue != "profil" else ("L",)
    cercles, demandes = [], []
    r = A["resultats"]["C4_orteils"]
    for i, ann in enumerate(corps):
        cx = cal.px(ann["decalage"])[0]
        titre = {"repos": "repos (silhouette à 40 %)",
                 "butees": f"G : MTP extension {fr(A['butees']['L']['extension'], 1)}°   D : MTP flexion "
                           f"{fr(A['butees']['R']['flexion'], 1)}°",
                 "demi_pointe": "demi-pointe : cheville 50°, MTP 60°"}[ann["titre"]]
        cal.cartouche(titre, cx, 40, H_TITRE, rx.NOIR, "CENTER")
        if ann["titre"] == "repos" and sujet == "orteils":
            continue
        pts = {c: cal.px(ann["art"][f"orteils.{c}"]) for c in cotes_visibles}
        if ann["titre"] == "butees":
            textes = {"L": f"G extension {fr(r['L']['extension']['butee_deg'], 1)}°",
                      "R": f"D flexion {fr(r['R']['flexion']['butee_deg'], 1)}°"}
        elif ann["titre"] == "repos":
            p = A["repos"]["sol"]["pieds"]["L"]
            textes = {"L": f"à plat · talon {cm(p['talon']['dessous_z'])}"}
        else:
            p = A["poses"]["demi_pointe"]["sol"]["pieds"]["L"]
            textes = {"L": f"talon {cm(p['talon']['dessous_z'])} · tête au sol"}
        ecart = math.dist(pts["L"], pts["R"]) if len(pts) == 2 else math.inf
        proches = ecart < 2 * R_CERCLE
        if proches:
            ce = ((pts["L"][0] + pts["R"][0]) / 2, (pts["L"][1] + pts["R"][1]) / 2)
            cercles.append((ce, min(mp.FACTEUR_RAYON_MAX * R_CERCLE - 2, ecart / 2 + R_CERCLE)))
        for c, p in pts.items():
            if not proches:
                cercles.append((p, min(R_CERCLE, ecart / 2 - 8)))
            ce_, rc = cercles[-1]
            demandes.append({"cle": f"{i}{c}", "texte": textes[c], "largeur": cal.largeur_texte(textes[c], H_ETIQ),
                             "lignes": 1, "cible": ce_, "rayon": rc, "valeur": True,
                             "cote": "droite" if p[0] >= ce_[0] else "gauche"})
    for c, rr in cercles:
        cal.anneau(c, rr - 3, rr + 2, rx.ROUGE, 3, role="zone")
    cal.rayon_ref = R_CERCLE
    rj.relever_corps(cal, sujet, vue, len(corps))
    # encarts : posés dans la marge, hors de la figure d'avant l'encart, hors des titres et des cercles
    masque0 = rep.masque_figure(sc, dossier)
    occupes = [list(p) for p in cal.plaques] + [(c[0] - rr - 8, c[1] - rr - 8, c[0] + rr + 8, c[1] + rr + 8)
                                               for c, rr in cercles]
    # la légende (bas gauche) est posée après : on lui réserve sa place
    occupes.append((0, cal.h - 270, cal.w, cal.h))
    encarts, _, _ = poser_encarts(sc, cal, A, sujet, vue, demandes_encarts, k, masque0, occupes)
    legende(cal, A, sujet, vue, k, encarts)
    masque = rep.masque_figure(sc, dossier)     # encarts compris : les étiquettes ne s'y posent pas
    places = et.placer_autour(demandes, cal.w, cal.h, H_ETIQ, cercles=cercles, obstacles=list(cal.plaques),
                              masque=masque, marge_figure=GARDE_PX + 2, polygones=[q["points"] for q in cal.polygones])
    par_cle = {d["cle"]: d for d in demandes}
    for e in places:
        dm = par_cle[e.cle]
        bord, bout = e.trait
        cal.trait(bord, bout, 3, rx.ROUGE, 2)
        cal.relever_trait(e.texte, bord, bout, dm["cible"], dm["rayon"])
        cal.plaque(e.boite)
        cal.texte(e.texte, e.boite[0] + 8, (e.boite[1] + e.boite[3]) / 2, H_ETIQ, rx.ROUGE, 2)
    return cal, masque, encarts


def main():
    a = arguments()
    sc = bpy.context.scene
    coques = sorted(o.name for o in sc.objects if "fr3d_source" in o.keys() and classer(o["fr3d_source"]) == COQUE)
    if coques:
        raise SystemExit(f"coques présentes dans la scène, rendu refusé : {coques}")
    A = json.loads(bpy.data.texts["FR3D_orteils"].as_string())
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.echantillons
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    dossier = Path(a.dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    k = facteur_encart(A)
    print(f"[encart] facteur ×{k}")
    faits, pages, refus = [], {}, []
    for sujet, vue, pose, demandes in PLANCHES:
        if a.seulement and a.seulement != f"{sujet}_{vue}":
            continue
        cam = A["cameras"][f"{sujet}_{vue}"]
        sc.render.resolution_x, sc.render.resolution_y = cam["resolution"]
        sc.camera = bpy.data.objects[cam["objet"]]
        sc.camera.data.ortho_scale = cam["ortho_scale_cm"] * MARGE_CADRAGE
        visibilite(sujet, vue)
        cal, masque, encarts = annoter(sc, sc.camera, A, sujet, vue, demandes, k, dossier)
        nom = nom_planche(vue, pose, "orteils")
        page = cal.mise_en_page()
        page["enveloppe"] = {"garde_px": GARDE_PX, "boites_sur_figure": mp.boites_sur_figure(page, masque.occupe, GARDE_PX)}
        page["encarts"] = encarts
        pages[nom] = page
        erreurs = mp.controler(page)
        print(f"[mise en page] {nom} : {len(erreurs)} erreur(s)")
        for e in erreurs:
            print(f"[mise en page]     - {e}")
        if erreurs:
            refus.append(nom)
        elif not a.sans_rendu:
            rx.rendre(sc, dossier, nom, faits, vue)
        cal.vider()
        coll = bpy.data.collections.get(f"PL_{sujet}_{vue}_encart")
        if coll:
            for o in list(coll.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(coll)
    jeton = datetime.datetime.now().isoformat(timespec="seconds")
    (dossier / "mise_en_page.json").write_text(json.dumps({"script": "fr3d/blender/rendu_orteils.py", "jeton": jeton,
                                                           "facteur_encart": k, "planches": pages},
                                                          indent=1, ensure_ascii=False), encoding="utf-8")
    if refus:
        raise SystemExit(f"mise en page refusée : {refus}")
    if a.sans_rendu:
        return
    (dossier / "rendu.json").write_text(json.dumps({"echantillons": a.echantillons, "jeton": jeton, "planches": faits},
                                                   indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
