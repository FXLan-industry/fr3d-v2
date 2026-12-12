"""FR3DV2-27 § 28.6 — légendes de la planche corrigée (`planche_construction_s28.py`). Python système, Pillow. Les
chiffres viennent des JSON : AVANT = l'APRÈS du § 27.5 (02b26ef : abduction CMC 5 à 11,37°, variante ÉCARTÉE — rendus
et mesures repris de docs/FR3DV2-27-planche-construction-s27/brutes) ; APRÈS = le réglage retenu (14,67 / 27,30 / 4,12°,
MC5 os de B5). L'angle de P1 sur la photo est relu par `mesure_kapandji10_suite.lecture_photo_a` (repères de la photo).
Étiquettes dans la MARGE GRISE seulement (au-dessus des vues et au pied) ; cible entourée ; barre de 2 cm.

    python fr3d/blender/legendes_construction_s28.py <brutes_s27> <brutes_s28> <image de sortie>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from legendes_pivot_mobile import (CERCLE, ECART, GRIS_T, H_BARRE, H_LIGNE, H_TITRE, MARGE_G, NOIR, NOM_VUE,  # noqa: E402
                                   ROUGE, TRAIT_CERCLE, fr, police)

VUES = ("face", "trois_quarts")
GESTES = ("pose1", "pose2", "auriculaire")
ETATS = ("avant", "apres")
RAYON_CIBLE_CM = 0.6
ARCHE_AVANT = "14.67|27.3|11.37"
ARCHE_APRES = "14.67|27.3|4.12"
TITRE = {"pose1": "POSE 1 — pouce couché (têtes majeur / annulaire)", "pose2": "POSE 2 — pulpe du pouce / annulaire",
         "auriculaire": "POUCE SUR L'AURICULAIRE — recouvrement"}
COUL = {"pouce": (240, 120, 30), "éminence thénar (sur MC1)": (250, 178, 115), "doigt de la cible": (30, 95, 215),
        "doigts": (77, 79, 87), "paume centrale (fixe)": (205, 190, 140),
        "zones annulaire / auriculaire": (168, 148, 199), "rayon de MC5 (os de B5)": (107, 92, 140),
        "poignet B4, avant-bras": (133, 138, 145), "cible (cercle)": CERCLE}


def angles(a) -> str:
    return f"CMC {fr(a[0], 1)} / {fr(a[1], 1)}° ; MCP {fr(a[2], 1)}° ; IP {fr(a[3], 1)}°"


def pens(lst, n=4) -> str:
    return " ; ".join(f"{x['paire']} {fr(x['penetration_cm'], 3)} cm" for x in lst[:n]) or "aucune"


def main():
    b27, b28, sortie = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    from fr3d.checks.mesure_kapandji10_suite import lecture_photo_a
    p1_photo = lecture_photo_a()["pouce_mcp_pulpe_vs_plan_palmaire_deg"]
    M = {"avant": json.loads((b27 / "mesures_construction_s27_apres.json").read_text(encoding="utf-8"))["resultats"],
         "apres": json.loads((b28 / "mesures_s28_apres.json").read_text(encoding="utf-8"))["resultats"]}
    R = {"avant": json.loads((b27 / "planche_construction_s27_apres.json").read_text(encoding="utf-8")),
         "apres": json.loads((b28 / "planche_construction_s28_apres.json").read_text(encoding="utf-8"))}
    dos = {"avant": b27, "apres": b28}
    px = R["apres"]["px_par_cm"]
    if R["avant"]["px_par_cm"] != px:
        raise SystemExit("échelles différentes")
    # les vues : clé « <état>_<geste>_<vue> » ; l'avant est l'« apres_* » du § 27.5
    I = {f"{e}_{g}_{v}": R[e]["images"][f"apres_{g}_{v}"] for e in ETATS for g in GESTES for v in VUES}
    refus = {n: x["raison"] for n, x in I.items() if not x["rendu"]}
    if refus:
        raise SystemExit(f"vues refusées : {refus}")
    im = {n: Image.open(dos[n.split("_")[0]] / x["fichier"]).convert("RGB") for n, x in I.items()}
    fond = next(iter(im.values())).getpixel((3, 3))
    wv = {v: max(im[n].width for n in im if n.endswith(v)) for v in VUES}
    hl = max(x.height for x in im.values())
    W_col = wv["face"] + wv["trois_quarts"] + ECART
    A0, A1 = M["avant"][f"arche|{ARCHE_AVANT}"], M["apres"][f"arche|{ARCHE_APRES}"]
    P2a = M["apres"]["pose2"]
    lignes = {
        ("avant", "pose1"): (f"il manque {fr(M['avant']['pose1']['distance_cm'])} cm",
                             angles(I['avant_pose1_face']['angles_deg'])),
        ("apres", "pose1"): (f"il manque {fr(M['apres']['pose1']['distance_cm'])} cm (non corrigée)",
                             angles(I['apres_pose1_face']['angles_deg'])),
        ("avant", "pose2"): (f"contact : {fr(M['avant']['pose2']['distance_cm'], 4)} cm",
                             angles(I['avant_pose2_face']['angles_deg'])),
        ("apres", "pose2"): (f"CONTACT : {fr(P2a['distance_cm'], 4)} cm ; P1 {fr(P2a['angle_p1_deg'], 1)}° "
                             f"(photo {fr(p1_photo, 1)}°)", angles(I['apres_pose2_face']['angles_deg'])),
        ("avant", "auriculaire"): (f"ÉCARTÉE : abduction CMC 5 11,37° ; recouvrement "
                                   f"{fr(A0['recouvrement_88']['max_cm'])} cm ; {pens(A0['penetrations'], 1)}",
                                   angles(I['avant_auriculaire_face']['angles_deg'])),
        ("apres", "auriculaire"): (f"RETENU : CMC 5 14,67 / 27,30 / 4,12° ; recouvrement "
                                   f"{fr(A1['recouvrement_88']['max_cm'])} cm ; pénétration : {pens(A1['penetrations'])}",
                                   angles(I['apres_auriculaire_face']['angles_deg']))}
    pied = [
        ("AVANT = 02b26ef (planche du § 27.5, variante abduction CMC 5 11,37° — ÉCARTÉE : bandes de paume 4 | 5 l'une "
         "dans l'autre).  APRÈS = MC5 os de B5, réglage retenu : flexion 14,67°, rotation 27,30°, abduction 4,12° "
         f"(valeur maximale sans pénétration).  Main gauche, × 1,0, même caméra, {fr(px, 0)} px/cm.", True),
        (f"Recouvrement pouce / auriculaire (MCP 90°, IPP 0-100 × IPD 0-70, 88 poses) : "
         f"{fr(A0['recouvrement_88']['max_cm'])} (écartée) -> {fr(A1['recouvrement_88']['min_cm'])} à "
         f"{fr(A1['recouvrement_88']['max_cm'])} cm (retenu) ; bases pouce -> auriculaire "
         f"{fr(A0['distance_bases_cm'])} -> {fr(A1['distance_bases_cm'])} cm.", True),
        (f"Pose 2 : {fr(P2a['distance_cm'], 4)} cm ; P1 / plan palmaire {fr(P2a['angle_p1_deg'], 1)}° modèle contre "
         f"{fr(p1_photo, 1)}° photo.   Pose 1 : {fr(M['apres']['pose1']['distance_cm'])} cm (lecture seule, § 28.5).",
         True),
        (f"Pénétrations restantes — geste auriculaire (retenu) : {pens(A1['penetrations'])} ; pose 2 : "
         f"{pens(P2a['penetrations'])} (pulpe contre pulpe) ; pose 1 : {pens(M['apres']['pose1']['penetrations'])}.",
         False),
        ("Limite de l'abduction CMC 5 : premier contact à 4,128° (paume_annulaire / paume_auriculaire) ; 0,014 cm à "
         "5,7°, 0,314 cm à 11,37° (Buffi).  Abduction CMC 1 43° : « mesure photo Tony, arc publié 42° (Cooney 1981) "
         "dépassé ».  Partage 26,5 / 26,5 : HYPOTHÈSE NON SOURCÉE.", False)]
    h_pied = 2 * 60 + 46 * len(pied) + 60
    H = H_TITRE + 60 + 2 * (H_LIGNE + hl + H_BARRE) + h_pied
    mesure = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w_txt = max(30 + mesure.textlength(t, font=police(32, g)) + 30 for t, g in pied)
    larg = {g: int(max(W_col, mesure.textlength(TITRE[g], font=police(40, True)),
                       *(mesure.textlength(lignes[(e, g)][0], font=police(32, True)) for e in ETATS),
                       *(mesure.textlength(lignes[(e, g)][1], font=police(28)) for e in ETATS))) + ECART
            for g in GESTES}
    x_col = {g: MARGE_G + ECART + sum(larg[h] for h in GESTES[:j]) for j, g in enumerate(GESTES)}
    Wt = int(max(MARGE_G + ECART + sum(larg.values()), w_txt))
    pl = Image.new("RGB", (Wt, H), fond)
    dr = ImageDraw.Draw(pl)
    for g in GESTES:
        dr.text((x_col[g], 30), TITRE[g], font=police(40, True), fill=NOIR)
        dr.text((x_col[g], 90), f"{NOM_VUE['face']}   |   {NOM_VUE['trois_quarts']}", font=police(28), fill=GRIS_T)
    y = H_TITRE + 60
    for e in ETATS:
        dr.text((30, y + H_LIGNE + hl // 2 - 20), e.upper().replace("APRES", "APRÈS"), font=police(40, True), fill=NOIR)
        for g in GESTES:
            xx = x_col[g]
            dr.text((xx, y), lignes[(e, g)][0], font=police(32, True), fill=ROUGE)
            dr.text((xx, y + 42), lignes[(e, g)][1], font=police(28), fill=GRIS_T)
            for v in VUES:
                n = f"{e}_{g}_{v}"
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
        y += H_LIGNE + hl + H_BARRE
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
