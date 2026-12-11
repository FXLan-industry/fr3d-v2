"""FR3DV2-27 § 26.6 — légendes de la planche à trois états (`planche_kapandji10_suite.py`). Python système, Pillow,
aucun calcul de B5 : tous les chiffres viennent des JSON. Étiquettes dans la MARGE GRISE seulement ; cible entourée ;
barre de 2 cm. La 3ᵉ colonne rappelle les deux cibles photographiées en SCHÉMAS tracés depuis les repères mesurés
(le dépôt est public : aucune photo de Tony n'est commitée).

    python fr3d/blender/legendes_kapandji10_suite.py <dossier des brutes> <image de sortie>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from legendes_pivot_mobile import (CERCLE, ECART, GRIS_T, H_BARRE, H_LIGNE, H_TITRE, MARGE_G, NOIR, NOM_VUE,  # noqa: E402
                                   RACINE, ROUGE, TRAIT_CERCLE, fr, police)

RAPPORT = "planche_kapandji10_suite.json"
VUES = ("face", "trois_quarts")
ETATS = ("pose1", "pose2")
RAYON_CIBLE_CM = 0.6
COUL = {"pouce": (240, 120, 30), "doigt de la cible (majeur / annulaire)": (30, 95, 215), "doigts": (110, 112, 118),
        "paume : bloc rigide de B5": (205, 190, 140), "poignet B4, avant-bras": (175, 178, 182),
        "cible (cercle)": CERCLE}


def angles(a: dict) -> str:
    return (f"CMC {fr(a['cmc_flexion'], 1)}° / {fr(a['cmc_abduction'], 1)}° ; MCP {fr(a['pouce_mcp'], 1)}° ; "
            f"IP {fr(a['pouce_ip'], 1)}°")


def schema(points: dict, lignes: list, taille: tuple, titre: str, notes: list) -> Image.Image:
    """Schéma d'une photo depuis ses repères (px de la photo) : segments, recadrés dans `taille`."""
    w, h = taille
    im = Image.new("RGB", (w, h), (236, 236, 238))
    d = ImageDraw.Draw(im)
    xs = [p[0] for p in points.values()]
    ys = [p[1] for p in points.values()]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    s = min((w - 80) / max(1, x1 - x0), (h - 260) / max(1, y1 - y0))
    def T(p):
        return (40 + (p[0] - x0) * s, 120 + (p[1] - y0) * s)
    for a, b, col, ep in lignes:
        d.line([T(points[a]), T(points[b])], fill=col, width=ep)
    for k, p in points.items():
        q = T(p)
        d.ellipse((q[0] - 6, q[1] - 6, q[0] + 6, q[1] + 6), fill=NOIR)
    d.text((20, 20), titre, font=police(30, True), fill=NOIR)
    y = h - 40 * len(notes) - 20
    for t in notes:
        d.text((20, y), t, font=police(24), fill=GRIS_T)
        y += 40
    return im


def main():
    brutes, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    R = json.loads((brutes / RAPPORT).read_text(encoding="utf-8"))
    M = json.loads((RACINE / "fr3d/articulations/mesures_kapandji10_suite.json").read_text(encoding="utf-8"))
    M1 = json.loads((RACINE / "fr3d/articulations/mesures_kapandji10.json").read_text(encoding="utf-8"))
    px = R["px_par_cm"]
    I = R["images"]
    refus = {n: x["raison"] for n, x in I.items() if not x["rendu"]}
    if refus:
        raise SystemExit(f"vues refusées : {refus}")
    im = {n: Image.open(brutes / x["fichier"]).convert("RGB") for n, x in I.items()}
    fond = next(iter(im.values())).getpixel((3, 3))
    wv = {v: max(im[n].width for n in im if n.endswith(v)) for v in VUES}
    hl = max(x.height for x in im.values())
    W_col = wv["face"] + wv["trois_quarts"] + ECART
    p1, pa, cone = M["pose1"]["majeur_annulaire"], M["poseA"], M["cone"]
    la = M["photo_A"]["lecture"]
    ar = M["resume_arche"]
    et, am = ar["etapes_buffi_cm"], ar["arche_minimale"]
    titres = {"pose1": ("POSE 1 OBTENUE — pouce couché (butées actuelles)",
                        f"il manque {fr(p1['meilleure']['distance_cm'])} cm ; P1 / plan palmaire "
                        f"{fr(p1['meilleure']['angle_p1_deg'], 1)}°", angles(p1["meilleure"]["angles_deg"])),
              "pose2": ("POSE 2 OBTENUE — pulpe du pouce / pulpe de l'annulaire",
                        f"il manque {fr(pa['meilleure']['distance_cm'])} cm ; P1 / plan palmaire "
                        f"{fr(pa['meilleure']['angle_p1_deg'], 1)}°",
                        angles(pa["meilleure"]["angles_deg"]) + " ; annulaire MCP 90°, IPP / IPD 0°")}
    # vignettes (schémas des photos)
    f1 = M1["photo"]["face"]
    v1 = schema({"radial": f1["bord_radial_paume_tete_mc2_px"], "cubital": f1["bord_cubital_paume_tete_mc5_px"],
                 "mcp_pouce": f1["mcp_pouce_px"], "pulpe": f1["bout_pouce_px"],
                 "base_aur": f1["base_auriculaire_axe_px"]},
                [("radial", "cubital", (120, 120, 120), 6), ("mcp_pouce", "pulpe", (240, 120, 30), 10)],
                (620, 560), "Cible 1 (photo de face) — schéma",
                ["pouce couché en travers de la paume ;", "pulpe au niveau des têtes majeur / annulaire",
                 "(relecture de Tony) ; P1 // plan palmaire (0°)"])
    fa = M["photo_A"]
    v2 = schema({"paume_h": fa["trace_plan_palmaire_px"][0], "paume_b": fa["trace_plan_palmaire_px"][1],
                 "ann_mcp": fa["axe_p1_annulaire_px"][0], "ann_bout": fa["axe_p1_annulaire_px"][1],
                 "mcp_pouce": fa["mcp_pouce_px"], "pulpe": fa["pulpe_pouce_px"],
                 "base": fa["base_pouce_sur_paume_px"]},
                [("paume_h", "paume_b", (120, 120, 120), 6), ("ann_mcp", "ann_bout", (30, 95, 215), 10),
                 ("base", "pulpe", (240, 120, 30), 10), ("mcp_pouce", "pulpe", (240, 170, 90), 4)],
                (620, 760), "Cible 2 (photo de profil) — schéma",
                [f"annulaire P1 / paume {fr(la['annulaire_p1_vs_plan_palmaire_deg'], 1)}° (MCP ≈ 90°)",
                 f"pouce / plan palmaire : {fr(la['pouce_base_pulpe_vs_plan_palmaire_deg'], 1)}° (base -> pulpe)",
                 f"à {fr(la['pouce_mcp_pulpe_vs_plan_palmaire_deg'], 1)}° (MCP -> pulpe) ; Tony : 45°",
                 "pulpes en contact"])
    W_vig = max(v1.width, v2.width) + ECART
    pied = [
        (f"Pose 1 (cible corrigée : têtes du majeur et de l'annulaire) : il manque {fr(p1['meilleure']['distance_cm'])} cm, "
         f"P1 {fr(p1['meilleure']['angle_p1_deg'], 1)}° (photo : 0°).  La pose du § 25 (cible sous l'auriculaire, 2,52 cm) "
         f"est à {fr(p1['pose_passe1']['distance_cm'])} cm de la cible corrigée.", True),
        (f"Pose 2 (pouce / annulaire, annulaire MCP 90°) : il manque {fr(pa['meilleure']['distance_cm'])} cm ; "
         f"pouce / plan palmaire : B5 {fr(pa['meilleure']['angle_p1_deg'], 1)}° (P1), photo "
         f"{fr(la['pouce_base_pulpe_vs_plan_palmaire_deg'], 1)}-{fr(la['pouce_mcp_pulpe_vs_plan_palmaire_deg'], 1)}° ; "
         f"butées atteintes : {', '.join(pa['butees_atteintes']) or 'aucune'}.", True),
        (f"Volume qui bloque : aucun dans les deux poses (le pouce s'arrête sur ses butées de CMC) — au-delà de la "
         f"flexion de CMC : plaque / manchon de CMC (§ 25.2).", False),
        (f"Cône de la pulpe (pouce tendu, CMC sur tout son domaine) : {fr(cone['pulpe']['largeurs_axes_principaux_cm'][0], 1)}"
         f" × {fr(cone['pulpe']['largeurs_axes_principaux_cm'][1], 1)} cm (axes principaux), bras C -> pulpe "
         f"{fr(cone['pulpe']['bras_neutre_cm'], 1)} cm ; demi-angles B5 {fr(cone['b5_demi_angles_deg'][0], 1)}° / "
         f"{fr(cone['b5_demi_angles_deg'][1], 1)}° ; Tony ≈ 5 cm -> {fr(cone['tony']['demi_angle_deg'], 1)}°.", True),
        ("   Le cône de B5 n'est PAS plus étroit que celui de Tony : l'ouverture ne manque pas, c'est l'ORIENTATION du "
         "cône (neutre de MC1) qui ne vise pas la paume.", False),
        (f"Arche transversale (CALCUL DE CIBLE, en mémoire) — pouce -> base de l'auriculaire, aux amplitudes de Buffi "
         f"2013 : sans arche {fr(et['sans_arche'])} cm ; MC5 flexion 14,7° {fr(et['mc5_flexion_14_67'])} ; + rotation "
         f"27,3° {fr(et['mc5_flexion_rotation_27_3'])} ; + abduction 11,4° "
         f"{fr(et['mc5_flexion_rotation_deviation_11_37'])} cm ; MC4 seul : {fr(et['mc4_seul_7_65'])} (sans effet).", True),
        (f"   Bases pouce -> auriculaire : {fr(ar['bases_repos_cm'])} -> {fr(ar['bases_buffi_cm'])} cm (Buffi) ; "
         f"recouvrement {fr(ar['recouvrement_sans_arche_cm'])} -> {fr(ar['recouvrement_buffi_cm'])} cm ; arche "
         f"{'minimale au contact' if am['atteint_le_contact'] else 'la plus proche (pas de contact)'} : CMC5 "
         f"{fr(am['f5'], 1)} / {fr(am['r5'], 1)} / {fr(am['d5'], 1)}° (× {fr(am['multiple_buffi'], 2)} Buffi), "
         f"{fr(am['distance_cm'])} cm, bases {fr(am['bases_cm'])} cm, recouvrement {fr(am['recouvrement_cm'])} cm.",
         False),
        ("Lecture seule : aucune butée, longueur, seuil ni pièce de B5 modifiés ; l'arche n'existe qu'en mémoire.  Main "
         f"gauche, × 1,0, B5 commité.  Même caméra, même échelle ({fr(px, 0)} px/cm).", False)]
    h_pied = 2 * 60 + 46 * len(pied) + 60
    hb = max(hl, v1.height + v2.height + ECART)
    H = H_TITRE + 60 + H_LIGNE + hb + H_BARRE + h_pied
    mesure = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w_txt = max(30 + mesure.textlength(t, font=police(32, g)) + 30 for t, g in pied)
    larg = {e: int(max(W_col, mesure.textlength(titres[e][0], font=police(40, True)),
                       mesure.textlength(titres[e][1], font=police(36, True)),
                       mesure.textlength(titres[e][2], font=police(28)))) + ECART for e in ETATS}
    x_col = {e: MARGE_G + ECART + sum(larg[f] for f in ETATS[:j]) for j, e in enumerate(ETATS)}
    x_vig = MARGE_G + ECART + sum(larg.values())
    Wt = int(max(x_vig + W_vig, w_txt))
    pl = Image.new("RGB", (Wt, H), fond)
    dr = ImageDraw.Draw(pl)
    for e in ETATS:
        x0 = x_col[e]
        dr.text((x0, 30), titres[e][0], font=police(40, True), fill=NOIR)
        dr.text((x0, 90), titres[e][1], font=police(36, True), fill=ROUGE)
        dr.text((x0, 145), titres[e][2], font=police(28), fill=GRIS_T)
        dr.text((x0, 190), f"{NOM_VUE['face']}   |   {NOM_VUE['trois_quarts']}", font=police(28), fill=GRIS_T)
    dr.text((x_vig, 30), "CIBLES PHOTOGRAPHIÉES", font=police(40, True), fill=NOIR)
    dr.text((x_vig, 90), "(schémas des repères mesurés)", font=police(28), fill=GRIS_T)
    y = H_TITRE + 60
    dr.text((30, y + H_LIGNE + hl // 2 - 40), "Pouce de B5", font=police(36, True), fill=NOIR)
    dr.text((30, y + H_LIGNE + hl // 2 + 6), "dans ses butées", font=police(30, True), fill=NOIR)
    for e in ETATS:
        xx = x_col[e]
        for v in VUES:
            n = f"{e}_{v}"
            a = im[n].copy()
            da = ImageDraw.Draw(a)
            cx, cy = I[n]["cible_px"]
            r_ = RAYON_CIBLE_CM * px
            da.ellipse((cx - r_, cy - r_, cx + r_, cy + r_), outline=CERCLE, width=TRAIT_CERCLE)
            pl.paste(a, (xx + (wv[v] - a.width) // 2, y + H_LIGNE))
            L = int(round(2 * px))
            yb = y + H_LIGNE + hl + 12
            dr.rectangle((xx + wv[v] - L - 10, yb + 34, xx + wv[v] - 10, yb + 46), fill=NOIR)
            dr.text((xx + wv[v] - L - 10, yb - 4), "2 cm", font=police(30, True), fill=NOIR)
            xx += wv[v] + ECART
    pl.paste(v1, (x_vig, y + H_LIGNE))
    pl.paste(v2, (x_vig, y + H_LIGNE + v1.height + ECART))
    y = H - h_pied + 10
    x = 30
    for nom, col in COUL.items():
        lg = 40 + int(dr.textlength(nom, font=police(30))) + 40
        if x + lg > Wt - 20:
            x, y = 30, y + 60
        dr.rectangle((x, y + 8, x + 30, y + 38), fill=col)
        dr.text((x + 40, y), nom, font=police(30), fill=NOIR)
        x += lg
    y += 60
    for t, gras in pied:
        dr.text((30, y), t, font=police(32, gras), fill=NOIR)
        y += 46
    sortie.parent.mkdir(parents=True, exist_ok=True)
    pl.save(sortie)
    print(f"écrit {sortie} ({pl.width} x {pl.height})")


if __name__ == "__main__":
    main()
