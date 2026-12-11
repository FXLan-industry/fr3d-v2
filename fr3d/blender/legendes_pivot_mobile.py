"""FR3DV2-27 § 20.5 — légendes de la planche pivot fixe / pivot mobile (`planche_pivot_mobile.py`) : Python système,
Pillow, aucun calcul de B5. Toutes les étiquettes sont dans la MARGE GRISE (couleur du fond du rendu, lue dans l'image),
jamais sur la main ; aucun fond blanc. La base du pouce est entourée sur chaque image (même rayon, même trait), à la
position projetée écrite par le rendu. Tous les chiffres viennent des JSON (rendu ; `mesures_pivot_mobile.json` pour la
sensibilité ±5 mm), aucun n'est tapé à la main.

    python fr3d/blender/legendes_pivot_mobile.py <dossier des brutes> <image de sortie>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RACINE = Path(__file__).resolve().parents[2]
POLICE = "C:/Windows/Fonts/segoeui.ttf"
POLICE_G = "C:/Windows/Fonts/segoeuib.ttf"
NOIR, GRIS_T, ROUGE = (20, 20, 20), (60, 60, 60), (200, 20, 20)
CERCLE = (215, 20, 20)
RAYON_CERCLE_CM, TRAIT_CERCLE = 1.1, 5
COUL = {"pouce": (240, 120, 30), "doigt visé": (30, 95, 215), "rayons 4-5 avec arche": (110, 95, 140),
        "doigts": (110, 112, 118), "paume : bloc rigide de B5": (205, 190, 140),
        "axe et bras de CMC (repère)": (40, 140, 90), "poignet B4, avant-bras": (175, 178, 182),
        "base du pouce (cercle)": CERCLE}
NOMS = {"index": "l'index", "annulaire": "l'annulaire", "auriculaire": "l'auriculaire"}
DOIGTS = ("index", "annulaire", "auriculaire")
CONFIGS = ("pivot_fixe", "pivot_mobile")
VUES = ("face", "trois_quarts")
NOM_VUE = {"face": "de face (vue de la paume)", "trois_quarts": "de trois-quarts (45°, côté pouce)"}
LONGUEURS = ("x0.9", "x1.0", "x1.1")
ECART, MARGE_G, H_TITRE, H_LIGNE, H_BARRE = 50, 330, 230, 120, 70


def fr(x: float, n: int = 2) -> str:
    return f"{x:.{n}f}".replace(".", ",")


def police(t, gras=False):
    return ImageFont.truetype(POLICE_G if gras else POLICE, t)


def ecart_txt(s: dict) -> str:
    return "touche" if s["exacte"] else f"{fr(s['residu_cm'])} cm"


def trois(M: dict, conf: str, d: str) -> str:
    return " / ".join(ecart_txt(M["oppositions"][conf][d][k]) for k in LONGUEURS)


def main():
    brutes, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    R = json.loads((brutes / "planche_pivot_mobile.json").read_text(encoding="utf-8"))
    M = json.loads((RACINE / "fr3d/articulations/mesures_pivot_mobile.json").read_text(encoding="utf-8"))
    px = R["px_par_cm"]
    I = R["images"]
    im = {k: Image.open(brutes / x["fichier"]).convert("RGB") for k, x in I.items() if x["rendu"]}
    refus = {k: x["raison"] for k, x in I.items() if not x["rendu"]}
    if refus:
        raise SystemExit(f"vues refusées : {refus}")
    fond = next(iter(im.values())).getpixel((3, 3))
    wv = {v: max(im[f"{c}_{d}_{v}"].width for c in CONFIGS for d in DOIGTS) for v in VUES}
    hl = max(im[f"{c}_{d}_{v}"].height for c in CONFIGS for d in DOIGTS for v in VUES)
    W_col = wv["face"] + wv["trois_quarts"] + ECART
    amp = R["amplitudes_cm"]
    pied = [
        ("Résidus de l'annulaire (écart pouce / annulaire, × 0,9 / × 1,0 / × 1,1) :", True),
        (f"   pivot fixe (= 306772b) : {trois(M, 'pivot_fixe', 'annulaire')}      pivot mobile "
         f"({fr(amp['pivot_mobile'], 1)} cm) : {trois(M, 'pivot_mobile', 'annulaire')}", False),
        (f"   sensibilité ± 5 mm sur l'amplitude : {fr(amp['pivot_moins_5mm'], 1)} cm -> "
         f"{trois(M, 'pivot_moins_5mm', 'annulaire')} ;   {fr(amp['pivot_plus_5mm'], 1)} cm -> "
         f"{trois(M, 'pivot_plus_5mm', 'annulaire')}", False),
        (f"Auriculaire : fixe {trois(M, 'pivot_fixe', 'auriculaire')} ; mobile {trois(M, 'pivot_mobile', 'auriculaire')}"
         f" ;", False),
        (f"   −5 mm {trois(M, 'pivot_moins_5mm', 'auriculaire')} ; +5 mm {trois(M, 'pivot_plus_5mm', 'auriculaire')}."
         "   Index (pince) : touche partout.", False),
        ("Pivot mobile = HYPOTHÈSE (aucune source) : le repère entier de la CMC (origine, axes de Crisco,", False),
        (f"axe + manchon) glisse de {fr(amp['pivot_mobile'], 1)} cm vers l'intérieur et de "
         f"{fr(R['composante_w_cm'], 1)} cm vers la paume, atteint à φ = {fr(R['phi_plafond_deg'], 1)}° de flexion", False),
        ("de CMC, plafond ensuite ; nul en pose ouverte.  Paume rigide (bloc unique de B5).  Arche 4-5 engagée.", False),
        (f"Main gauche, × 1,0.  Même caméra, même échelle pour les douze images ({fr(px, 0)} px/cm).", False),
        ("Poses lues dans mesures_pivot_mobile.json.", False)]
    h_pied = 2 * 60 + 46 * len(pied) + 60
    H = H_TITRE + 3 * (H_LIGNE + hl + H_BARRE) + h_pied
    mesure = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w_txt = max(30 + mesure.textlength(t, font=police(32, g)) + 30 for t, g in pied)
    Wt = int(max(MARGE_G + 2 * W_col + 3 * ECART, w_txt))
    pl = Image.new("RGB", (Wt, H), fond)
    dr = ImageDraw.Draw(pl)
    titres = {"pivot_fixe": "PIVOT FIXE (= 306772b)", "pivot_mobile": "PIVOT MOBILE (hypothèse)"}
    for j, c in enumerate(CONFIGS):
        x0 = MARGE_G + ECART + j * (W_col + ECART)
        dr.text((x0, 30), titres[c], font=police(56, True), fill=NOIR)
        dr.text((x0, 110), f"{NOM_VUE['face']}   |   {NOM_VUE['trois_quarts']}", font=police(32), fill=GRIS_T)
    y = H_TITRE
    for d in DOIGTS:
        dr.text((30, y + H_LIGNE + hl // 2 - 60), f"Pouce →", font=police(44, True), fill=NOIR)
        dr.text((30, y + H_LIGNE + hl // 2), NOMS[d], font=police(44, True), fill=NOIR)
        for j, c in enumerate(CONFIGS):
            x0 = MARGE_G + ECART + j * (W_col + ECART)
            s = I[f"{c}_{d}_face"]
            titre = "ça touche" if s["exacte"] else f"il manque {fr(s['residu_cm'])} cm"
            dr.text((x0, y + 20), titre, font=police(46, True), fill=NOIR if s["exacte"] else ROUGE)
            dr.text((x0, y + 78), f"CMC flexion {fr(s['cmc_deg'][0], 1)}°, abduction {fr(s['cmc_deg'][1], 1)}° ; "
                                  f"face à face {fr(s['face_a_face_deg'], 1)}°", font=police(30), fill=GRIS_T)
            xx = x0
            for v in VUES:
                k = f"{c}_{d}_{v}"
                a = im[k].copy()
                da = ImageDraw.Draw(a)
                bx, by = I[k]["base_pouce_px"]
                r = RAYON_CERCLE_CM * px
                da.ellipse((bx - r, by - r, bx + r, by + r), outline=CERCLE, width=TRAIT_CERCLE)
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
        larg = 40 + int(dr.textlength(nom, font=police(30))) + 40
        if x + larg > Wt - 20:
            x, y = 30, y + 60
        dr.rectangle((x, y + 8, x + 30, y + 38), fill=col)
        dr.text((x + 40, y), nom, font=police(30), fill=NOIR)
        x += larg
    y += 60
    for t, gras in pied:
        dr.text((30, y), t, font=police(32, gras), fill=NOIR)
        y += 46
    sortie.parent.mkdir(parents=True, exist_ok=True)
    pl.save(sortie)
    print(f"écrit {sortie} ({pl.width} x {pl.height})")


if __name__ == "__main__":
    main()
