"""Rendu des planches FR3DV2-4, étape 7 (B5 mains), Cycles CPU.

    blender -b out/scene_mains/scene.blend --python-exit-code 1 --python fr3d/blender/rendu_mains.py -- \
        --dossier content/rendus/FR3DV2-4-passe-8 --echantillons 128

Planches (docs/PUBLIER.md §3), corps entiers, aucune coque, coude à 90° des deux côtés :
- `<vue>-repos-main.png` : main ouverte ; `<vue>-max-poing.png` : poing fermé (fin de course) ; `<vue>-<t>-pince.png` :
  pince pouce–index bout à bout (t = flexion de l'IPP de l'index) — vues face et trois-quarts ;
- `face-repos-comparaison.png` : la main de Dummy 13 et la main B5, côte à côte, à la même échelle, paume vers nous.

Sur chaque planche de corps, un ENCART de la main gauche dans la marge grise, à échelle fixe pour toute la passe : le
plus petit entier pour lequel le bout des doigts (Ø de la phalange distale, la pièce la plus fine) dépasse 12 px dans
l'image -web de 1 600 px. Contrôlé (fr3d/render/mise_en_page.py) avec le reste : cercles vides, rayon ≤ 1,6 × R_CERCLE,
étiquettes dans la marge grise, traits courts qui ne traversent ni tronc ni cuisse, garde de 12 px autour de la figure
— encart compris. Une planche non conforme n'est pas rendue. Chiffres : annotation `FR3D_mains` de
fr3d/blender/scene_mains.py (mêmes valeurs que fr3d/articulations/mesures_b5.json). Refuse de rendre si une coque est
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
from mathutils import Matrix, Vector  # noqa: E402

from fr3d.blender import rendu_epaule_poignet as rep  # noqa: E402
from fr3d.blender import rendu_exploration as rx  # noqa: E402
from fr3d.blender import rendu_jambes as rj  # noqa: E402
from fr3d.blender import rendu_orteils as ro  # noqa: E402
from fr3d.exploration.dummy13 import COQUE, classer  # noqa: E402
from fr3d.render import etiquettes as et  # noqa: E402
from fr3d.render import mise_en_page as mp  # noqa: E402
from fr3d.render.planches import nom_planche  # noqa: E402

fr = rx.fr
H_TITRE = 30
H_ETIQ = 26
R_CERCLE = 70
GARDE_PX = ro.GARDE_PX
MARGE_CADRAGE = ro.MARGE_CADRAGE
VUE = {"face": "de face", "trois-quarts": "de trois-quarts (avant gauche)"}
PROVISOIRE = "Main mécanique provisoire, la forme fine viendra avec FR3DV2-16 : ce n'est pas un design."
ATTRIBUTION = ("Dummy 13 © 2024 Gabriel Rosiak, CC BY 4.0 ; Human Base Meshes, Blender Foundation, CC0. "
               "Artefact fr3d/articulations/mesures_b5.json.")


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--dossier", required=True)
    p.add_argument("--echantillons", type=int, default=16)
    p.add_argument("--seulement", default=None)
    p.add_argument("--sans-rendu", action="store_true")
    return p.parse_args(argv)


def planches(A) -> list:
    t = round(A["pince"]["L"]["t_index_deg"])
    out = []
    for sujet, pose, nom in (("ouverte", "repos", "main"), ("poing", "max", "poing"), ("pince", t, "pince")):
        for vue in ("face", "trois-quarts"):
            out.append((sujet, vue, pose, nom))
    return out


def facteur_encart(A, liste) -> int:
    d = 2 * A["rayon_bout_cm"]
    pires = min(ro.px_par_cm_web(A["cameras"][f"{s}_{v}"]) for s, v, _, _ in liste)
    k = 1
    while not d * k * pires > mp.SEUIL_PX_WEB + 1.0:
        k += 1
    return k


def ang(a):
    return "/".join(fr(a[j], 1) for j in ("mcp", "ipp", "ipd"))


def textes_main(A, sujet, c):
    g = "G" if c == "L" else "D"
    if sujet == "ouverte":
        return f"{g} main ouverte · {fr(A['modele']['longueur_cm'], 2)} cm"
    if sujet == "poing":
        r = A["poing"][c]["majeur"]
        return f"{g} poing (butées) · MCP/IPP/IPD {ang(r['angles_deg'])}°"
    p = A["pince"][c]
    return (f"{g} pince · index t {fr(p['t_index_deg'], 1)}°, pouce CMC {fr(p['cmc_flexion_deg'], 0)}° / "
            f"{fr(p['cmc_abduction_deg'], 0)}° flex. {fr(p['flexion_pouce_deg'], 0)}°")


def poser_encart(sc, cal, A, sujet, vue, k, masque0, occupes):
    """Copie agrandie (×k) de la main gauche dans la marge grise ; renvoie l'encart relevé."""
    ann = A["planches"][sujet][vue][0]["mains"]["L"]
    coll = bpy.data.collections.new(f"PL_{sujet}_{vue}_encart")
    sc.collection.children.link(coll)
    ppcm = ro.px_par_cm_web(A["cameras"][f"{sujet}_{vue}"])
    objs = [bpy.data.objects[n] for n in ann["objets"]]
    b0 = ro.boite_px(cal, objs)
    bw, bh = (b0[2] - b0[0]) * k, (b0[3] - b0[1]) * k
    b = ro.chercher_place((max(bw + 16, 420), bh + 16 + 64), cal.px(ann["centre"]), masque0, occupes, cal.w, cal.h)
    occupes.append(b)
    cx, cy = (b[0] + b[2]) / 2, b[1] + 64 + (bh + 16) / 2
    c0 = (b0[0] + b0[2]) / 2, (b0[1] + b0[3]) / 2
    P0, P1 = ro.point_plan(cal, *c0), ro.point_plan(cal, cx, cy)
    T = Matrix.Translation(P1) @ Matrix.Scale(k, 4) @ Matrix.Translation(-P0)
    nouveaux = []
    for o in objs:
        n = bpy.data.objects.new(o.name.split("~")[0] + f"~encart_{sujet}_{vue}", o.data)
        n.matrix_world = T @ o.matrix_world
        n.visible_shadow = False
        coll.objects.link(n)
        nouveaux.append(n)
    bpy.context.view_layer.update()
    bb = ro.boite_px(cal, nouveaux)
    cal.cartouche(f"encart ×{k} : main gauche", (bb[0] + bb[2]) / 2, bb[1] - 36, H_ETIQ, rx.NOIR, "CENTER")
    return {"nom": f"main gauche ({sujet})", "facteur": k, "boite": [round(v, 1) for v in bb],
            "sur_figure": bool(masque0.occupe(bb, GARDE_PX)), "piece_fine": "bout des doigts",
            "piece_fine_px_web": round(2 * A["rayon_bout_cm"] * k * ppcm, 2),
            "piece_fine_px_web_sans_encart": round(2 * A["rayon_bout_cm"] * ppcm, 2)}


def reference_longueur() -> str:
    """La longueur de référence du protocole (`fr3d.checks.main.reference`) : la mesure de FR3DV2-29 § 9.2 (17,23 ± 0,54,
    la projection, avant la passe 2 de FR3DV2-29)."""
    from fr3d.checks import main as cm
    sil = json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))
    r = cm.reference(sil)
    return f"{fr(r['longueur_cm'], 2)} ± {fr(r['tolerance_cm'], 2)}"


def legende(cal, A, sujet, vue, k, encart):
    p = A["pince"]["L"]
    lignes = [f"Vue {VUE[vue]} ; ossature nue (Dummy 13 réglée + A1, A4, B2 à B5, C1 à C4) ; main de Dummy 13 retirée ; "
              f"aucune coque ; bras écartés de 20° ; G = gauche.", PROVISOIRE]
    if sujet == "poing":
        lignes.append("Poing carré : un degré de liberté par doigt (MCP = 0,9 IPP, IPD = 0,7 IPP) ; la paume n'arrête aucun "
                      "doigt : ce sont les butées (cibles AMA 90/100/70°, +1° au plus).")
    elif sujet == "pince":
        lignes.append(f"Pince bout à bout résolue : bouts à {fr(p['distance_bouts_cm'], 2)} cm, face à face "
                      f"{fr(p['face_a_face_deg'], 0)}° ; pulpe contre pulpe impossible sous ce couplage (dette FR3DV2-16).")
    else:
        m = A["modele"]
        lignes.append(f"Main B5 : {fr(m['longueur_cm'], 2)} cm du poignet au bout du majeur (silhouette {reference_longueur()}), "
                      f"paume {fr(m['largeur_paume_cm'], 2)} × {fr(m['epaisseur_paume_cm'], 2)} cm (ossature).")
    lignes += [f"Encart ×{k}, échelle fixe pour la passe : bout des doigts Ø {fr(2 * A['rayon_bout_cm'], 2)} cm = "
               f"{fr(encart['piece_fine_px_web'], 1)} px à 1 600 px de large "
               f"({fr(encart['piece_fine_px_web_sans_encart'], 1)} px sans encart).", ATTRIBUTION]
    y = cal.h - 30
    for ligne in reversed(lignes):
        cal.cartouche(ligne, 24, y, 22)
        y -= 38
    cal.anneau((36, y - 6), 11, 15, rx.ROUGE, 3)
    cal.cartouche("main ; pose et angles dans l'étiquette", 62, y - 6, 22)


def annoter(sc, cam, A, sujet, vue, k, dossier):
    cal = rx.Calque2D(sc, cam)
    ann = A["planches"][sujet][vue][0]
    titre = {"ouverte": "main ouverte", "poing": "poing fermé (fin de course)",
             "pince": "pince pouce–index, bout à bout"}[sujet]
    cal.cartouche(titre, cal.px(ann["decalage"])[0], 40, H_TITRE, rx.NOIR, "CENTER")
    cercles, demandes = [], []
    pts = {c: cal.px(ann["mains"][c]["centre"]) for c in ("L", "R")}
    ecart = math.dist(pts["L"], pts["R"])
    for c, p in pts.items():
        rc = min(R_CERCLE, ecart / 2 - 8)
        cercles.append((p, rc))
        t = textes_main(A, sujet, c)
        demandes.append({"cle": c, "texte": t, "largeur": cal.largeur_texte(t, H_ETIQ), "lignes": 1, "cible": p,
                         "rayon": rc, "valeur": True, "cote": "gauche" if p[0] < cal.w / 2 else "droite"})
    for c, rr in cercles:
        cal.anneau(c, rr - 3, rr + 2, rx.ROUGE, 3, role="zone")
    cal.rayon_ref = R_CERCLE
    rj.relever_corps(cal, sujet, vue, 1)
    masque0 = rep.masque_figure(sc, dossier)
    occupes = [list(p) for p in cal.plaques] + [(c[0] - rr - 8, c[1] - rr - 8, c[0] + rr + 8, c[1] + rr + 8)
                                               for c, rr in cercles]
    occupes.append((0, cal.h - 300, cal.w, cal.h))
    encart = poser_encart(sc, cal, A, sujet, vue, k, masque0, occupes)
    legende(cal, A, sujet, vue, k, encart)
    masque = rep.masque_figure(sc, dossier)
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
    return cal, masque, [encart]


def annoter_comparaison(sc, cam, A, dossier):
    cal = rx.Calque2D(sc, cam)
    cal.rayon_ref = R_CERCLE   # aucun cercle sur cette planche ; la règle du rayon reste relevée
    C = A["comparaison"]
    cal.cartouche("même échelle : main de Dummy 13 (remplacée) et main B5", cal.w / 2, 40, H_TITRE, rx.NOIR, "CENTER")
    masque = rep.masque_figure(sc, dossier)
    textes = {"dummy13": f"Dummy 13 : {fr(C['longueurs_cm']['dummy13'], 2)} cm, 9,81 cm d'épaisseur, un seul maillage",
              "b5": f"B5 : {fr(C['longueurs_cm']['b5'], 2)} cm, paume {fr(A['modele']['epaisseur_paume_cm'], 2)} cm "
                    "d'épaisseur, une pièce par phalange"}
    occupes = [(0, 0, cal.w, 90), (0, cal.h - 220, cal.w, cal.h)]
    for cle in ("dummy13", "b5"):
        objs = [bpy.data.objects[n] for n in C[cle]["objets"]]
        b0 = ro.boite_px(cal, objs)
        w = cal.largeur_texte(textes[cle], H_ETIQ) + 24
        b = ro.chercher_place((w, 44), ((b0[0] + b0[2]) / 2, b0[1] - 60), masque, occupes, cal.w, cal.h)
        occupes.append(b)
        cal.plaque(b)
        cal.texte(textes[cle], b[0] + 12, (b[1] + b[3]) / 2, H_ETIQ, rx.NOIR, 2)
    y = cal.h - 30
    for ligne in reversed(["Main gauche, au repos, paume vers nous ; longueur du centre du poignet au bout du majeur "
                           f"(silhouette : {reference_longueur()} cm).", PROVISOIRE, ATTRIBUTION]):
        cal.cartouche(ligne, 24, y, 22)
        y -= 38
    return cal, masque


def main():
    a = arguments()
    sc = bpy.context.scene
    coques = sorted(o.name for o in sc.objects if "fr3d_source" in o.keys() and classer(o["fr3d_source"]) == COQUE)
    if coques:
        raise SystemExit(f"coques présentes dans la scène, rendu refusé : {coques}")
    A = json.loads(bpy.data.texts["FR3D_mains"].as_string())
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.echantillons
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    dossier = Path(a.dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    liste = planches(A)
    k = facteur_encart(A, liste)
    print(f"[encart] facteur ×{k}")
    faits, pages, refus = [], {}, []
    for sujet, vue, pose, nom_sujet in liste + [("comparaison", "face", "repos", "comparaison")]:
        if a.seulement and a.seulement != f"{sujet}_{vue}":
            continue
        cam = A["cameras"][f"{sujet}_{vue}"]
        sc.render.resolution_x, sc.render.resolution_y = cam["resolution"]
        sc.camera = bpy.data.objects[cam["objet"]]
        sc.camera.data.ortho_scale = cam["ortho_scale_cm"] * MARGE_CADRAGE
        ro.visibilite(sujet, vue)
        if sujet == "comparaison":
            cal, masque = annoter_comparaison(sc, sc.camera, A, dossier)
            encarts = []
        else:
            cal, masque, encarts = annoter(sc, sc.camera, A, sujet, vue, k, dossier)
        nom = nom_planche(vue, pose, nom_sujet)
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
    (dossier / "mise_en_page.json").write_text(json.dumps({"script": "fr3d/blender/rendu_mains.py", "jeton": jeton,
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
