"""Rendu des planches FR3DV2-4, étape 5, PR B (hanche C1, genou C2, cheville C3), Cycles CPU.

    blender -b out/jambes/scene.blend --python-exit-code 1 --python fr3d/blender/rendu_jambes.py -- \
        --dossier content/rendus/FR3DV2-4-passe-6 --echantillons 128

Planches (docs/PUBLIER.md §3), corps entiers, aucune coque, aucun gros plan :
- `<vue>-max-hanche.png` : repos (silhouette à 40 %), flexion G / extension D, abduction G, adduction D (autre jambe
  au repos : le protocole), rotation interne G / externe D (genou 90°) ;
- `<vue>-max-jambe.png` (genou + cheville) : repos, genou flexion G / extension D, cheville flexion dorsale G /
  plantaire D, inversion G / éversion D ;
- `<vue>-90-assise.png`, `<vue>-140-genoux.png`, `<vue>-90-fente.png` : les trois poses fonctionnelles.
pour vue = face, trois-quarts, profil.

Mise en page (docs/PUBLIER.md §3bis, celle des étapes 3 et 4) : cercle VIDE autour de l'articulation posée (rayon
≤ 1,6 × R_CERCLE ; deux articulations proches = un cercle, deux étiquettes) ; la valeur dans sa propre étiquette, dans
la marge grise, reliée par un trait court qui ne traverse ni tronc, ni bassin, ni cuisse ; aucune boîte à moins de
GARDE_PX de la figure (silhouette comprise). Contrôle (fr3d/render/mise_en_page.py) avant chaque rendu : une planche
non conforme n'est pas rendue. Tous les chiffres viennent de l'annotation `FR3D_jambes` écrite par
fr3d/blender/scene_jambes.py (mêmes valeurs que fr3d/articulations/mesures_c1_c3.json). PNG maître + `-web.jpg`
1 600 px. Refuse de rendre si une coque est dans la scène.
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
VUE = {"face": "de face", "trois-quarts": "de trois-quarts (avant gauche)", "profil": "de profil (côté gauche)"}
COURT = {"flexion": "flexion", "extension": "extension", "abduction": "abduction", "adduction": "adduction",
         "rotation_interne": "rot. int.", "rotation_externe": "rot. ext.", "flexion_dorsale": "fl. dorsale",
         "flexion_plantaire": "fl. plantaire", "inversion": "inversion", "eversion": "éversion"}
LIEU = {"C1_hanche": "hanche", "C2_genou": "genou", "C3_cheville": "cheville"}
POSES = {"assise": 90, "genoux": 140, "fente": 90}
SUJETS = ("hanche", "jambe", "assise", "genoux", "fente")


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


def deg(v):
    return fr(v, 1)


def groupes_corps():
    """Polygones que les traits ne traversent pas : le tronc avec le bassin (et la hanche fixée au bassin), chaque
    cuisse (membrure de Dummy 13, coque et fût du fémur, chape du genou)."""
    from fr3d.articulations import a1_lombaire as A1
    from fr3d.articulations import c1_hanche as C1
    from fr3d.articulations import c2_genou as C2
    tronc = ["D13_chest", "D13_hips"] + [p.nom for p in A1.pieces()]
    out = {"tronc": tronc}
    for c, g in (("L", "G"), ("R", "D")):
        cuisse = [f"D13_thigh.{c}"]
        for mod in (C1, C2):
            for p in mod.pieces(c):
                if p.os == "FR2_os_bassin":
                    out["tronc"].append(p.nom)
                elif p.os == f"FR2_os_femur.{c}":
                    cuisse.append(p.nom)
        out[f"cuisse {g}"] = cuisse
    return out


def relever_corps(cal, sujet, vue, n):
    from mathutils import Vector
    groupes = groupes_corps()
    for i in range(n):
        objs = [o for c in bpy.data.collections if c.name == f"PL_{sujet}_{vue}_{i}" for o in c.all_objects
                if o.type == "MESH"]
        for nom, pieces in groupes.items():
            sel = [o for o in objs if o.name.split("~")[0] in pieces]
            if not sel:
                raise SystemExit(f"PL_{sujet}_{vue}_{i} : pièces {nom} introuvables")
            pts = cal.px_sommets(sel)
            p = Vector(sel[0].matrix_world.translation)
            if math.dist(cal.px(p), cal.px_ortho(p)) > 0.5:
                raise SystemExit(f"projection incohérente : {cal.px(p)} != {cal.px_ortho(p)}")
            cal.relever_polygone(f"{nom} (corps {i})", mp.enveloppe_convexe(pts.tolist()))


def annoter(sc, cam, A, sujet, vue, masque):
    cal = rx.Calque2D(sc, cam)
    corps = A["planches"][sujet][vue]
    cotes_visibles = ("L", "R") if vue != "profil" else ("L",)
    cercles, demandes = [], []
    for i, ann in enumerate(corps):
        P = {k: cal.px(v) for k, v in ann["art"].items()}
        cx = cal.px(ann["decalage"])[0]
        if sujet in POSES:
            nom = ann["nom"]
            cal.cartouche(A["titres_poses"][nom], cx, 40, H_TITRE, rx.NOIR, "CENTER")
            r = A["fonctionnelles"][nom]
            for c in cotes_visibles:
                pj = r["par_jambe"][c]
                g = "G" if c == "L" else "D"
                p = P[f"genou.{c}"]
                cercles.append((p, R_CERCLE))
                texte = f"jambe {g} : {cm(pj['segment_cm'])} du corps"
                demandes.append({"cle": f"{i}{c}", "texte": texte, "largeur": cal.largeur_texte(texte, H_ETIQ),
                                 "lignes": 1, "cible": p, "rayon": R_CERCLE, "valeur": True,
                                 "cote": "droite" if c == "L" else "gauche"})
            continue
        titres = []
        for c in ("L", "R"):
            po = ann["poses"].get(c)
            g = "G" if c == "L" else "D"
            titres.append(f"{g} : {LIEU[po['module']]} {COURT[po['mouvement']]} {deg(po['butee_deg'])}°" if po
                          else f"{g} : repos")
        if i == 0:
            titres = ["repos (silhouette à 40 %)", ""]
        cal.cartouche(titres[0], cx, 40, H_TITRE, rx.NOIR, "CENTER")
        if titres[1]:
            cal.cartouche(titres[1], cx, 84, H_TITRE, rx.NOIR, "CENTER")
        poses = [(c, ann["poses"][c]) for c in cotes_visibles if ann["poses"].get(c)]
        if not poses:
            continue
        lieux = {c: LIEU[po["module"]] for c, po in poses}
        pts = {c: P[f"{lieux[c]}.{c}"] for c, _ in poses}
        ecart = math.dist(pts["L"], pts["R"]) if len(poses) == 2 else math.inf
        proches = ecart < 2 * R_CERCLE
        r_seul = min(R_CERCLE, ecart / 2 - 8)
        if proches:
            a_, b_ = pts["L"], pts["R"]
            centre = ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)
            cercles.append((centre, min(mp.FACTEUR_RAYON_MAX * R_CERCLE - 2, ecart / 2 + R_CERCLE)))
        for c, po in poses:
            p = pts[c]
            if not proches:
                cercles.append((p, r_seul))
            ce, rc = cercles[-1]
            g = "G" if c == "L" else "D"
            texte = f"{g} {COURT[po['mouvement']]} {deg(po['butee_deg'])}° · {cm(po['segment_cm'])}"
            texte2 = f"{g} {COURT[po['mouvement']]} {deg(po['butee_deg'])}°\n{cm(po['segment_cm'])}"
            demandes.append({"cle": f"{i}{c}", "texte": texte, "largeur": cal.largeur_texte(texte, H_ETIQ),
                             "variantes": [{"texte": texte2, "largeur": cal.largeur_texte(texte2, H_ETIQ), "lignes": 2}],
                             "lignes": 1, "cible": ce, "rayon": rc, "valeur": True,
                             "cote": "droite" if p[0] >= (ce[0] if proches else cx) else "gauche"})
    for c, r in cercles:
        cal.anneau(c, r - 3, r + 2, rx.ROUGE, 3, role="zone")
    legende(cal, A, sujet, vue)
    cal.rayon_ref = R_CERCLE
    relever_corps(cal, sujet, vue, len(corps))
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
    return cal


def legende(cal, A, sujet, vue):
    R = A["resultats"]
    rp = A["reperes"]["L"]
    tete = f"Vue {VUE[vue]} ; ossature nue de Dummy 13 + hanche C1, genou C2, cheville C3 ; aucune coque ; G = gauche."
    if sujet == "hanche":
        h = R["C1_hanche"]["L"]
        lignes = [tete,
                  "Distance minimale jambe–corps à la butée (G ; autre jambe au repos) : " + " ; ".join(
                      f"{COURT[m]} {cm(v['segment_cm'])}" for m, v in h.items())
                  + f" ; coque–bassin {cm(h['flexion']['distance_cm'])} partout.",
                  f"Abduction : bras pendant, la cuisse touche la main à {fr(h['abduction']['bras']['amplitude_disponible_bras_pendant_deg'], 1)}° ; "
                  f"à {deg(h['abduction']['butee_deg'])}°, l'épaule écarte le bras de "
                  f"{fr(h['abduction']['bras']['abduction_epaule_posee_deg'], 1)}° (mesuré, G = D).",
                  f"Centre de hanche y {fr(rp['hanche'][1], 2)} cm (meilleure estimation, ± 1,59 cm) ; rotations "
                  "genou fléchi à 90° ; adduction : à mesurer (pas de cible), butée avant le contact avec l'autre jambe.",
                  "Artefact fr3d/articulations/mesures_c1_c3.json (butées mesurées sur les maillages, dichotomie 0,1°)."]
    elif sujet == "jambe":
        g, ch = R["C2_genou"]["L"], R["C3_cheville"]["L"]
        lignes = [tete,
                  "Genou (G) : " + " ; ".join(f"{COURT[m]} {cm(v['distance_cm'])}" for m, v in g.items())
                  + f" — axe {fr(rp['genou_distance_signee_ligne_cm'] * 10, 1)} mm derrière la ligne hanche–cheville.",
                  "Cheville (G) : " + " ; ".join(f"{COURT[m]} {cm(v['distance_cm'])}" for m, v in ch.items())
                  + " — talo-crurale puis sous-talienne (42° / 23°).",
                  "Artefact fr3d/articulations/mesures_c1_c3.json (butées mesurées sur les maillages, dichotomie 0,1°)."]
    else:
        r = A["fonctionnelles"][sujet]
        lignes = [f"Vue {VUE[vue]} ; ossature nue + C1, C2, C3 ; aucune coque ; aucun contact (mesuré).",
                  *[f"Jambe {'G' if c == 'L' else 'D'} – corps : {cm(pj['segment_cm'])} ({pj['segment_paire']})"
                    for c, pj in sorted(r["par_jambe"].items())],
                  f"Coque de hanche – bassin : {cm(r['par_jambe']['L']['distance_cm'])} dans toutes les poses.",
                  "Artefact fr3d/articulations/mesures_c1_c3.json."]
    y = cal.h - 30
    for ligne in reversed(lignes):
        cal.cartouche(ligne, 24, y, 22)
        y -= 38
    cal.anneau((36, y - 6), 11, 15, rx.ROUGE, 3)
    cal.cartouche("genou de la jambe ; distance jambe–corps dans l'étiquette" if sujet in POSES else
                  "articulation posée ; butée mesurée et distance minimale à la butée dans l'étiquette reliée au cercle",
                  62, y - 6, 22)


def main():
    a = arguments()
    sc = bpy.context.scene
    coques = sorted(o.name for o in sc.objects if "fr3d_source" in o.keys() and classer(o["fr3d_source"]) == COQUE)
    if coques:
        raise SystemExit(f"coques présentes dans la scène, rendu refusé : {coques}")
    A = json.loads(bpy.data.texts["FR3D_jambes"].as_string())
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
    for sujet in SUJETS:
        for vue in ("face", "trois-quarts", "profil"):
            if a.seulement and a.seulement != f"{sujet}_{vue}":
                continue
            cam = A["cameras"][f"{sujet}_{vue}"]
            sc.render.resolution_x, sc.render.resolution_y = cam["resolution"]
            sc.camera = bpy.data.objects[cam["objet"]]
            sc.camera.data.ortho_scale = cam["ortho_scale_cm"] * MARGE_CADRAGE
            visibilite(sujet, vue)
            masque = rep.masque_figure(sc, dossier)
            cal = annoter(sc, sc.camera, A, sujet, vue, masque)
            nom = nom_planche(vue, POSES.get(sujet, "max"), sujet)
            page = cal.mise_en_page()
            page["enveloppe"] = {"garde_px": GARDE_PX,
                                 "boites_sur_figure": mp.boites_sur_figure(page, masque.occupe, GARDE_PX)}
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
    jeton = datetime.datetime.now().isoformat(timespec="seconds")
    (dossier / "mise_en_page.json").write_text(json.dumps({"script": "fr3d/blender/rendu_jambes.py",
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
