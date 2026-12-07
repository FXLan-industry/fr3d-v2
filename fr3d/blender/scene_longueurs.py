"""Scène FR3DV2-4 « longueurs » — fémur corrigé sur le centre de hanche mesuré, avant / après, mesuré os par os.

SCÈNE HISTORIQUE, GELÉE (FR3DV2-4 étape 8, PR A ; docs/FR3DV2-4-etape8-pr-a.md § 5) : elle monte l'ossature par
fr3d.blender.scene_coude.monter (avant-bras et main de Dummy 13 rigides, sans B4). Artefact contrôlé par son empreinte ;
refuse de tourner sans `--rejouer-historique`.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/scene_longueurs.py -- \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 \
        --bundle <dossier>/human_base_meshes_bundle.blend \
        --sortie out/longueurs/scene-longueurs.blend --mesures fr3d/exploration/mesures_longueurs.json

Ce que fait le script, dans l'ordre :
1. silhouette 1,60 m (comme FR3DV2-15) mesurée sur ses sommets, côté gauche et côté droit (miroir du
   nuage) : centre de hanche (fr3d.exploration.silhouette.centre_hanche), genou, cheville ; largeur
   frontale du coude au niveau du coude de l'ossature (silhouette.largeur_frontale_segment) ;
2. l'ossature retenue (Dummy 13 nettoyée + coude B3, bras le long du corps, extension) montée deux
   fois : AVANT = réglages de la passe 3 (`d13.PASSE_3`, hanche sur la référence D-C) et APRÈS =
   réglages courants (`d13.REGLAGES`, fémur corrigé) ;
3. mesures sur les maillages posés : centres de hanche, de genou, de cheville relus sur les objets,
   étendue verticale de l'ossature, sommet de la chaîne, fémur / tibia / colonne lombaire, jeu
   main–hanche os contre os (même fonction que la scène du coude), contacts entre pièces ;
4. quatre montages pour les planches (face avant / après, profil avant / après), chacun avec la
   silhouette en calque à 40 %, caméras orthographiques à la même échelle, annotations ;
5. .blend (produit, non versionné) et artefact JSON (versionné).
Tout contrôle hors tolérance fait échouer le script.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from fr3d import conventions as cv  # noqa: E402
from fr3d.articulations import b3_coude as B3  # noqa: E402
from fr3d.blender import exploration_dummy13 as ex  # noqa: E402
from fr3d.blender import scene_coude as scc  # noqa: E402
from fr3d.checks import longueurs as lg  # noqa: E402
from fr3d.checks.ossature import HISTORIQUE  # noqa: E402
from fr3d.checks.ossature import declaration as declaration_ossature  # noqa: E402
from fr3d.exploration import dummy13 as d13  # noqa: E402
from fr3d.exploration import silhouette as sil  # noqa: E402
from fr3d.render.planches import VUES  # noqa: E402

COTES = (("L", 1.0), ("R", -1.0))
ECART = 62.0                     # cm : demi-distance entre AVANT et APRÈS sur une planche
RESOLUTION = (2880, 1800)        # deux corps entiers côte à côte : 1 440 px par corps
PART_CORPS = 0.74                # part de la hauteur de l'image occupée par le corps (titres, légende)
ETATS = (("avant", d13.PASSE_3), ("apres", d13.REGLAGES))


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--refs", required=True)
    p.add_argument("--bundle", required=True)
    p.add_argument("--sortie", required=True)
    p.add_argument("--mesures", required=True)
    p.add_argument("--rejouer-historique", action="store_true",
                   help="scène historique, gelée (FR3DV2-4 étape 8) : refuse de tourner sans ce drapeau")
    a = p.parse_args(argv)
    if not a.rejouer_historique:
        raise SystemExit(f"scène historique, gelée : {HISTORIQUE} (--rejouer-historique pour passer outre)")
    return a


def decalage(vue: str, etat: str) -> tuple:
    """AVANT à gauche de l'image, APRÈS à droite (droite de la caméra = d x Z)."""
    d = Vector(VUES[vue]).normalized()
    droite = d.cross(Vector((0, 0, 1))).normalized()
    return tuple(droite * (-ECART if etat == "avant" else ECART))


def centres_jambe(objs, P, c, r):
    """Centres de hanche, genou, cheville : relus sur la pièce de hanche, le clip de genou et la pièce de cheville de
    Dummy 13 (jambes d'avant la PR B), ou les centres des modules C1, C2, C3 (FR3DV2-4 étape 5, PR B : ces pièces de
    Dummy 13 ne sont plus montées) — décalage du montage retiré dans les deux cas."""
    if f"D13_hip.{c}" in objs:
        return (r(f"D13_hip.{c}", "cuvette"), (r(f"D13_knee.{c}", "c_haut") + r(f"D13_knee.{c}", "c_bas")) / 2,
                r(f"D13_ankle.{c}", "cuvette"))
    from fr3d.articulations import jambe as J
    return Vector(J.hanche(c)), Vector(J.genou(c)), Vector(J.cheville(c))


def reperes_montage(objs, P, decal) -> dict:
    """Centres relus sur les objets posés (cm, repère du personnage : décalage retiré)."""
    D = Vector(decal)

    def r(inst, nom):
        return scc.repere(objs, P, inst, nom) - D
    out = {}
    for c, _ in COTES:
        h, g, ch = centres_jambe(objs, P, c, r)
        out[c] = {"hanche": h.z, "genou": g.z, "cheville": ch.z, "hanche_x": abs(h.x),
                  "femur": h.z - g.z, "tibia": g.z - ch.z}
    return out


def mesurer_montage(objs, reglages, decal) -> dict:
    P = {p.instance: p for p in d13.placements(reglages=reglages)}
    f = d13.figurine(reglages=reglages)
    s = d13.TAILLE_REFERENCE_CM / f.hauteur
    D = Vector(decal)
    rep = reperes_montage(objs, P, decal)
    torse = scc.repere(objs, P, "D13_chest", "cuvette") - D
    tete = scc.repere(objs, P, "D13_head", "cuvette") - D
    zs = [z for o, _ in objs.values() for z in (scc.coords_monde(o)[:, 2] - D.z).tolist()]
    sommet = tete.z + d13.COQUES_LUES["cuvette_tete_a_sommet"] * s
    sol = {c: rep[c]["cheville"] - (d13.COQUES_LUES["sol_a_patte_pied"] - d13.REPERES["frame-ankle-2x"]["patte_pied"][1]) * s
           for c, _ in COTES}
    for c, _ in COTES:
        rep[c]["colonne_lombaire"] = torse.z - rep[c]["hanche"]
    return {"reperes": {c: {k: round(v, 5) for k, v in r.items()} for c, r in rep.items()},
            "torse_cm": round(torse.z, 5), "cuvette_tete_cm": round(tete.z, 5),
            "sommet_cm": round(sommet, 5), "semelle_cm": {c: round(v, 5) for c, v in sol.items()},
            "hauteur_cm": round(sommet - min(sol.values()), 5),
            "etendue_z_cm": [round(min(zs), 5), round(max(zs), 5)]}


def contacts(objs) -> set:
    """Paires de pièces qui se touchent ; deux pièces de jambe du même os (un fût dans son moignon, les pièces d'un
    module sur un même os) ne sont pas un contact (FR3DV2-4 étape 5, PR B)."""
    from fr3d.blender import jambes as jb
    sol = {k: scc.Solide(o) for k, (o, _) in sorted(objs.items())}
    noms = sorted(sol)
    out = set()
    for i, a in enumerate(noms):
        for b in noms[i + 1:]:
            oa = jb.os_de(a)
            if oa is not None and oa == jb.os_de(b):
                continue
            if sol[a].touche(sol[b]):
                out.add(f"{a.split('~')[0]} / {b.split('~')[0]}")
    return out


def camera(sc, nom, vue, pts) -> dict:
    d = Vector(VUES[vue]).normalized()
    haut = Vector((0, 0, 1))
    droite = d.cross(haut).normalized()
    us = [Vector(p).dot(droite) for p in pts]
    zs = [p[2] for p in pts]
    w, h = max(us) - min(us), max(zs) - min(zs)
    ratio = RESOLUTION[0] / RESOLUTION[1]
    echelle = max(1.06 * w, h / PART_CORPS * ratio)
    cam = bpy.data.cameras.new(nom)
    cam.type = "ORTHO"
    cam.ortho_scale = echelle
    cam.clip_start = 1.0
    cam.clip_end = 10000.0
    oc = bpy.data.objects.new(nom, cam)
    centre = droite * ((min(us) + max(us)) / 2) + haut * ((min(zs) + max(zs)) / 2 + 0.02 * h)
    oc.location = centre - d * 2000.0
    oc.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(oc)
    return {"objet": nom, "ortho_scale_cm": round(echelle, 3), "resolution": list(RESOLUTION),
            **ex.releve_camera(oc, vue)}


def v3(v):
    return [round(float(x), 4) for x in v]


def main():
    a = arguments()
    sc = ex.scene_vide()
    erreurs = []

    # --- 1. silhouette et ses repères (gauche ; droite par miroir du nuage)
    s_obj, s_pts, s_info = ex.silhouette(sc, Path(a.bundle), 2)
    ms = {"L": sil.mesurer(s_pts), "R": sil.mesurer([(-x, y, z) for x, y, z in s_pts])}
    sm = ms["L"]["mesures"]
    f = d13.figurine()
    s = d13.TAILLE_REFERENCE_CM / f.hauteur
    r = f.reperes
    niveau_coude = (r["epaule"][2] - r["coude"][2]) * s   # bras le long du corps : épaule -> centre B3
    coude_largeur = {}
    for c, sg in COTES:
        pts_c = s_pts if c == "L" else [(-x, y, z) for x, y, z in s_pts]
        d = ms[c]["details"]
        w = sil.largeur_frontale_segment(pts_c, d["epaule_apose_xyz"], d["coude_apose_xyz"], niveau_coude)
        w2 = sil.largeur_frontale_segment(pts_c, d["epaule_apose_xyz"], d["coude_apose_xyz"],
                                          ms[c]["mesures"]["longueur_bras"])
        coude_largeur[c] = {"distance_depuis_epaule_cm": round(niveau_coude, 4),
                            "largeur_frontale_cm": round(w["largeur_frontale"], 4),
                            "profondeur_y_cm": round(w["profondeur_y"], 4), "sommets": w["sommets"],
                            "au_coude_de_la_silhouette": {"distance_depuis_epaule_cm": round(ms[c]["mesures"]["longueur_bras"], 4),
                                                          "largeur_frontale_cm": round(w2["largeur_frontale"], 4)}}
    b3_larg = lg.largeur_frontale_b3()["largeur_frontale_cm"]

    # --- 2. ossature : gabarits nettoyés, œils de coude coupés (comme la scène du coude)
    gabarits, prep = ex.preparer_gabarits(Path(a.refs))
    coupes = {piece: scc.couper_oeil(gabarits[f"dummy13/{piece}"], seg, sg) for piece, (seg, sg) in scc.COUPES.items()}
    coupes.update(scc.coupes_jambes(gabarits))   # C1 / C2 / C3 (étape 5, PR B) : montées dans l'état APRÈS
    mat = ex.materiau(cv.MATERIAUX["sq"]["nom"], cv.MATERIAUX["sq"]["couleur"], cv.MATERIAUX["sq"]["rugosite"])
    cal_mat = ex.materiau_calque("REF_mat_silhouette_calque", (0.86, 0.80, 0.74), ex.OPACITE_CALQUE)
    alpha = B3.PARAMS.angle_port_deg

    # --- 3. mesures à l'origine, avant / après
    mesures, jeux, paires = {}, {}, {}
    for etat, rg in ETATS:
        coll = ex.collection(sc, f"MESURE_{etat}")
        objs = scc.monter(coll, gabarits, coupes, mat, B3, alpha, 0.0, f"~m{etat}", rg, jambes=etat == "apres")
        mesures[etat] = mesurer_montage(objs, rg, (0.0, 0.0, 0.0))
        jeux[etat] = {c: scc.jeu_main_hanche(objs, c) for c, _ in COTES}
        paires[etat] = contacts(objs)
        for o, _ in objs.values():
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(coll)
    nouveaux = sorted(paires["apres"] - paires["avant"])
    disparus = sorted(paires["avant"] - paires["apres"])
    if nouveaux:
        erreurs.append(f"contacts nouveaux après correction : {nouveaux}")

    # --- contrôles sur les maillages
    cible = {"hanche": sm["hauteur_hanche"], "genou": sm["hauteur_genou"], "cheville": sm["hauteur_cheville"]}
    residus = {}
    for c, _ in COTES:
        residus[c] = {}
        for k, z in cible.items():
            e = mesures["apres"]["reperes"][c][k] - z
            residus[c][k] = round(e, 5)
            if abs(e) > lg.TOLERANCE:
                erreurs.append(f"{k} {c} : écart résiduel {e:+.4f} cm > {lg.TOLERANCE}")
        if abs(mesures["apres"]["reperes"][c]["genou"] - mesures["avant"]["reperes"][c]["genou"]) > 1e-3:
            erreurs.append(f"genou {c} : il a bougé avec la correction du fémur")
    for etat, _ in ETATS:
        if abs(mesures[etat]["sommet_cm"] - d13.TAILLE_REFERENCE_CM) > lg.TOLERANCE_HAUTEUR:
            erreurs.append(f"{etat} : sommet {mesures[etat]['sommet_cm']} cm")
        if abs(mesures[etat]["hauteur_cm"] - d13.TAILLE_REFERENCE_CM) > lg.TOLERANCE_HAUTEUR:
            erreurs.append(f"{etat} : hauteur {mesures[etat]['hauteur_cm']} cm")
    # le haut de l'ossature ne bouge pas ; le bas, si : depuis l'étape 5 (PR B), le pied de C3 (barres jusqu'au talon
    # et à la tête des métatarsiens) remplace la pièce de cheville de Dummy 13 — consigné, pas contrôlé ici
    if abs(mesures["avant"]["etendue_z_cm"][1] - mesures["apres"]["etendue_z_cm"][1]) > lg.TOLERANCE_HAUTEUR:
        erreurs.append(f"haut de l'ossature changé : {mesures['avant']['etendue_z_cm']} -> {mesures['apres']['etendue_z_cm']}")
    for c, _ in COTES:
        j = jeux["apres"][c]["jeu_main_hanche_cm"]
        if j < d13.JEU_MAIN_HANCHE_MIN_CM:
            erreurs.append(f"jeu main–hanche {c} après correction : {j} cm < {d13.JEU_MAIN_HANCHE_MIN_CM}")

    # --- 4. montages des planches, calques, caméras
    ex.eclairage_et_sol(sc)
    cams, annot = {}, {"vues": {}}
    for vue in ("face", "profil"):
        pts_vue = []
        annot["vues"][vue] = {}
        for etat, rg in ETATS:
            dec = decalage(vue, etat)
            coll = ex.collection(sc, f"LG_{vue}_{etat}")
            objs = scc.monter(coll, gabarits, coupes, mat, B3, alpha, 0.0, f"~{vue}_{etat}", rg, dec,
                              jambes=etat == "apres")
            cal = bpy.data.objects.new(f"REF_silhouette_{vue}_{etat}", s_obj.data.copy())
            cal.data.materials.clear()
            cal.data.materials.append(cal_mat)
            cal.data.transform(Matrix.Translation(Vector(dec)))
            cal.data.update()
            cal.visible_shadow = False
            coll.objects.link(cal)
            pts_vue += ex.sommets_monde(cal) + [q for o, _ in objs.values() for q in ex.sommets_monde(o)]
            P = {p.instance: p for p in d13.placements(reglages=rg)}
            D = Vector(dec)
            art = {}
            for c, sg in COTES:
                h, g, ch = centres_jambe(objs, P, c, lambda i, n: scc.repere(objs, P, i, n) - D)
                art[f"hanche.{c}"] = v3(h + D)
                art[f"genou.{c}"] = v3(g + D)
                art[f"cheville.{c}"] = v3(ch + D)
                art[f"epaule.{c}"] = v3(scc.repere(objs, P, f"D13_shoulder.{c}", "cuvette"))
                art[f"coude.{c}"] = v3(Vector(B3.centre(c)) + D)
                art[f"femur_milieu.{c}"] = v3((Vector(art[f"hanche.{c}"]) + Vector(art[f"genou.{c}"])) / 2)
                dl = ms["L"]["details"]
                art[f"sil_hanche.{c}"] = v3(Vector((sg * dl["hanche_xyz"][0], dl["hanche_xyz"][1], dl["hanche_xyz"][2])) + D)
                art[f"sil_genou.{c}"] = v3(Vector((sg * dl["genou_xyz"][0], dl["genou_xyz"][1], dl["genou_xyz"][2])) + D)
                art[f"sil_cheville.{c}"] = v3(Vector((sg * dl["cheville_xyz"][0], dl["cheville_xyz"][1],
                                                      dl["cheville_xyz"][2])) + D)
            art["torse"] = v3(scc.repere(objs, P, "D13_chest", "cuvette"))
            art["bassin"] = v3(scc.repere(objs, P, "D13_hips", "bille_centre"))
            art["colonne_milieu"] = v3((Vector(art["torse"]) + Vector(art["bassin"])) / 2)
            annot["vues"][vue][etat] = {"decalage": list(dec), "art": art}
        cams[vue] = camera(sc, f"REF_camera_longueurs_{vue}", vue, pts_vue)
    bpy.data.objects.remove(s_obj, do_unlink=True)
    for o in gabarits.values():
        bpy.data.objects.remove(o, do_unlink=True)
    sc.camera = bpy.data.objects[cams["face"]["objet"]]
    sc.render.resolution_x, sc.render.resolution_y = RESOLUTION

    av, ap = mesures["avant"]["reperes"]["L"], mesures["apres"]["reperes"]["L"]
    annot.update({"cameras": cams, "mesures": mesures, "residus": residus, "jeux": {e: {c: j["jeu_main_hanche_cm"]
                                                                                        for c, j in jj.items()}
                                                                                    for e, jj in jeux.items()},
                  "changements": {"hanche_cm": round(ap["hanche"] - av["hanche"], 4),
                                  "femur_cm": round(ap["femur"] - av["femur"], 4),
                                  "colonne_cm": round(ap["colonne_lombaire"] - av["colonne_lombaire"], 4),
                                  "tibia_cm": round(ap["tibia"] - av["tibia"], 4)},
                  "silhouette": {"hanche": sm["hauteur_hanche"], "genou": sm["hauteur_genou"],
                                 "cheville": sm["hauteur_cheville"], "femur": sm["longueur_femur"]}})
    t = bpy.data.texts.new("FR3D_longueurs")
    t.write(json.dumps(annot, ensure_ascii=False))
    sortie = Path(a.sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(sortie.resolve()), compress=True)

    rapport = {
        "ticket": "FR3DV2-4",
        "etape": "longueurs (fémur sur le centre de hanche mesuré)",
        "blender": bpy.app.version_string,
        "script": "fr3d/blender/scene_longueurs.py",
        "silhouette": {"hauteur_mesuree_cm": s_info["hauteur_mesuree_cm"], "bundle_sha256": ex.sha256(Path(a.bundle)),
                       "hauteur_hanche": round(sm["hauteur_hanche"], 4), "hauteur_genou": round(sm["hauteur_genou"], 4),
                       "hauteur_cheville": round(sm["hauteur_cheville"], 4),
                       "longueur_femur": round(sm["longueur_femur"], 4),
                       "cote_droit_miroir": {k: round(ms["R"]["mesures"][k], 4)
                                             for k in ("hauteur_hanche", "hauteur_genou", "hauteur_cheville")},
                       "hanche_x": {c: round(ms[c]["details"]["hanche_xyz"][0], 4) for c, _ in COTES},
                       "sommet_fesse_z": {c: round(ms[c]["details"]["hanche_sommet_fesse_z"], 4) for c, _ in COTES}},
        "reglages_avant": d13.reglages_dict(d13.PASSE_3),
        "reglages_apres": d13.reglages_dict(d13.REGLAGES),
        "avant": mesures["avant"],
        "apres": mesures["apres"],
        "residus_apres_cm": residus,
        "jeu_main_hanche": {e: {c: {k: v for k, v in j.items() if k != "points"} for c, j in jj.items()}
                            for e, jj in jeux.items()},
        "contacts_nouveaux": nouveaux,
        "contacts_disparus": disparus,
        "coude_largeur": coude_largeur,
        "coude_b3_largeur_cm": round(b3_larg, 4),
        "ossature": {**declaration_ossature(list(objs), statut="historique"), "historique": HISTORIQUE,
                     "clip_de_coude_monte": False, "coques_dans_la_scene":
                     sorted(o.name for o in bpy.data.objects if "fr3d_source" in o.keys()
                            and d13.classer(o["fr3d_source"]) == d13.COQUE),
                     **{k: v for k, v in prep.items() if k != "attaches"}},
        "cameras": cams,
        "erreurs": erreurs,
    }
    Path(a.mesures).parent.mkdir(parents=True, exist_ok=True)
    Path(a.mesures).write_text(json.dumps(rapport, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[longueurs] résidus {json.dumps(residus)} ; jeux {json.dumps(annot['jeux'])} ; "
          f"changements {json.dumps(annot['changements'])} ; coude {json.dumps(coude_largeur)} ; B3 {b3_larg:.4f}")
    if erreurs:
        raise SystemExit("contrôles en échec :\n  - " + "\n  - ".join(erreurs))


if __name__ == "__main__":
    main()
