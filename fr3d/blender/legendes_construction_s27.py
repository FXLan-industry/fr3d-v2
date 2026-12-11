"""FR3DV2-27 § 27.4 — légendes de la planche avant / après (`planche_construction_s27.py`). Python système, Pillow,
aucun calcul de B5 : tous les chiffres viennent des JSON (`mesure_construction_s27` avant et après, rapports de rendu).
Étiquettes dans la MARGE GRISE seulement ; cible entourée ; barre de 2 cm.

    python fr3d/blender/legendes_construction_s27.py <brutes> <mesures_avant.json> <mesures_apres.json> \
        <arche_apres f5|r5|d5> <image de sortie>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from legendes_pivot_mobile import (CERCLE, ECART, GRIS_T, H_BARRE, H_LIGNE, H_TITRE, MARGE_G, NOIR, NOM_VUE,  # noqa: E402
                                   ROUGE, TRAIT_CERCLE, fr, police)

VUES = ("face", "trois_quarts")
GESTES = ("pose1", "pose2", "auriculaire")
ETATS = ("avant", "apres")
RAYON_CIBLE_CM = 0.6
TITRE = {"pose1": "POSE 1 — pouce couché (têtes majeur / annulaire)", "pose2": "POSE 2 — pulpe du pouce / annulaire",
         "auriculaire": "POUCE SUR L'AURICULAIRE — recouvrement"}
COUL = {"pouce": (240, 120, 30), "éminence thénar (sur MC1)": (250, 178, 115), "doigt de la cible": (30, 95, 215),
        "doigts": (77, 79, 87), "paume centrale (fixe)": (205, 190, 140),
        "zones annulaire / auriculaire": (168, 148, 199), "rayon de MC5 (arche)": (107, 92, 140),
        "poignet B4, avant-bras": (133, 138, 145), "cible (cercle)": CERCLE}


def angles(a) -> str:
    return f"CMC {fr(a[0], 1)} / {fr(a[1], 1)}° ; MCP {fr(a[2], 1)}° ; IP {fr(a[3], 1)}°"


def pens(lst, n=4) -> str:
    return " ; ".join(f"{x['paire']} {fr(x['penetration_cm'], 3)}" for x in lst[:n]) or "aucune"


def main():
    brutes, fa, fp, arche, sortie = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], Path(sys.argv[5])
    MA = json.loads(fa.read_text(encoding="utf-8"))["resultats"]
    MP = json.loads(fp.read_text(encoding="utf-8"))["resultats"]
    R = {e: json.loads((brutes / f"planche_construction_s27_{e}.json").read_text(encoding="utf-8")) for e in ETATS}
    px = R["apres"]["px_par_cm"]
    I = {n: x for e in ETATS for n, x in R[e]["images"].items()}
    refus = {n: x["raison"] for n, x in I.items() if not x["rendu"]}
    if refus:
        raise SystemExit(f"vues refusées : {refus}")
    im = {n: Image.open(brutes / x["fichier"]).convert("RGB") for n, x in I.items()}
    fond = next(iter(im.values())).getpixel((3, 3))
    wv = {v: max(im[n].width for n in im if n.endswith(v)) for v in VUES}
    hl = max(x.height for x in im.values())
    W_col = wv["face"] + wv["trois_quarts"] + ECART
    k0, k1 = "arche|0.0|0.0|0.0", f"arche|{arche}"
    f5, r5, d5 = (float(x) for x in arche.split("|"))
    A0, A1 = MA[k0], MP[k1]
    lignes = {
        ("avant", "pose1"): (f"il manque {fr(MA['pose1']['distance_cm'])} cm", angles(I['avant_pose1_face']['angles_deg'])),
        ("apres", "pose1"): (f"il manque {fr(MP['pose1']['distance_cm'])} cm", angles(I['apres_pose1_face']['angles_deg'])),
        ("avant", "pose2"): (f"il manque {fr(MA['pose2']['distance_cm'])} cm (abduction CMC 25°)",
                             angles(I['avant_pose2_face']['angles_deg'])),
        ("apres", "pose2"): (f"CONTACT : {fr(MP['pose2']['distance_cm'], 4)} cm (abduction CMC 43°)",
                             angles(I['apres_pose2_face']['angles_deg'])),
        ("avant", "auriculaire"): (f"recouvrement {fr(A0['recouvrement_88']['max_cm'])} cm (88 poses), paume rigide",
                                   angles(I['avant_auriculaire_face']['angles_deg'])),
        ("apres", "auriculaire"): (f"recouvrement {fr(A1['recouvrement_88']['max_cm'])} cm (88 poses) ; CMC 5 "
                                   f"{fr(f5, 2)} / {fr(r5, 2)} / {fr(d5, 2)}°",
                                   angles(I['apres_auriculaire_face']['angles_deg']))}
    pied = [
        ("AVANT = fdaf1cd (abduction CMC 25°, paume d'un bloc, pas d'arche dans le modèle) ; APRÈS = la tête (abduction "
         "43°, paume en trois zones, MC5 mobile à sa CMC, MC4 fixe).  Main gauche, × 1,0, même caméra, "
         f"{fr(px, 0)} px/cm.", True),
        (f"Pose 1 : {fr(MA['pose1']['distance_cm'])} -> {fr(MP['pose1']['distance_cm'])} cm.   Pose 2 : "
         f"{fr(MA['pose2']['distance_cm'])} -> {fr(MP['pose2']['distance_cm'], 4)} cm (P1 "
         f"{fr(MP['pose2']['angle_p1_deg'], 1)}°).", True),
        (f"Recouvrement pouce / auriculaire (MCP 90°, IPP 0-100 × IPD 0-70) : {fr(A0['recouvrement_88']['max_cm'])} -> "
         f"{fr(A1['recouvrement_88']['min_cm'])} à {fr(A1['recouvrement_88']['max_cm'])} cm ; CMC 5 flexion {fr(f5, 2)}°, "
         f"rotation {fr(r5, 2)}°, abduction {fr(d5, 2)}° (Buffi 2013 : 14,67 / 27,30 / 11,37) ; bases pouce -> "
         f"auriculaire {fr(A0['distance_bases_cm'])} -> {fr(A1['distance_bases_cm'])} cm.", True),
        (f"Pénétrations restantes (geste auriculaire, après) : {pens(A1['penetrations'])}.", False),
        (f"Pénétrations (pose 2, après) : {pens(MP['pose2']['penetrations'])} — pulpe contre pulpe.", False),
        ("Partage 26,5 / 26,5 de la flexion de CMC : HYPOTHÈSE NON SOURCÉE (HYP-PARTAGE-FE).  43° d'abduction : décision "
         "de Pepper, valeur de la pose 2 — PAS Cooney 1981 (arc 42°) ; arc B5 = 43 + 17 = 60°.", False)]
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
