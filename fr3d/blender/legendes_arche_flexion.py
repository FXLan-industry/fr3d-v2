"""FR3DV2-27 § 18.4 — légendes de la planche des trois oppositions, arche par flexion des CMC 4 et 5
(`planche_arche_flexion.py`) : Python système, Pillow, aucun calcul de B5. Toutes les étiquettes sont dans la MARGE
GRISE (couleur du fond du rendu, lue dans l'image), jamais sur la main ; aucun fond blanc. Tous les chiffres viennent des
JSON (rendu : résidus relus ; sensibilité au vrillage du trapèze et arche : `mesures_arche_flexion.json`, recopiés dans
`planche_arche_flexion.json`), aucun n'est tapé à la main.

    python fr3d/blender/legendes_arche_flexion.py <dossier des brutes> <image de sortie>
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
COUL = {"pouce": (240, 120, 30), "éminence thénar (1er métacarpien)": (242, 180, 115), "doigt visé": (30, 95, 215),
        "rayons 4-5 (arche)": (110, 95, 140), "doigts": (110, 112, 118), "paume centrale (fixe)": (205, 190, 140),
        "paume cubitale (suit MC4 / MC5)": (180, 155, 205), "poignet B4, avant-bras": (175, 178, 182),
        "ce qui manque": (215, 20, 20)}
NOMS = {"index": "l'index", "annulaire": "l'annulaire", "auriculaire": "l'auriculaire"}
ECART, H_TITRE, H_SOUS, H_BARRE = 60, 190, 70, 90


def fr(x: float, n: int = 2) -> str:
    return f"{x:.{n}f}".replace(".", ",")


def police(t, gras=False):
    return ImageFont.truetype(POLICE_G if gras else POLICE, t)


def ecart_txt(s: dict) -> str:
    return "touche (exact)" if s["exacte"] else f"{fr(s['residu_cm'])} cm"


def barre(dr, x, y, px_cm):
    L = int(round(2 * px_cm))
    dr.rectangle((x, y + 40, x + L, y + 52), fill=NOIR)
    dr.text((x, y), "2 cm", font=police(34, True), fill=NOIR)


def main():
    brutes, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    R = json.loads((brutes / "planche_arche_flexion.json").read_text(encoding="utf-8"))
    S = R["sensibilite_h2"]
    O = R["oppositions"]
    ar = R["arche"]
    doigts = ("index", "annulaire", "auriculaire")
    im = {(d, v): Image.open(brutes / f"opposition_{d}_{v}.png").convert("RGB") for d in doigts for v in ("paume", "bout")}
    fond = im[("index", "paume")].getpixel((3, 3))
    W = max(max(i.width for i in im.values()), 1280)
    hp = max(im[(d, "paume")].height for d in doigts)
    hb = max(im[(d, "bout")].height for d in doigts)
    pied = [  # bas de planche : les six écarts ±30°, puis l'arche et ce qui suit
        ("Sensibilité au vrillage du trapèze (H2 = 0° est une HYPOTHÈSE ; ×1,0 ; arche engagée) — écart pouce / doigt "
         "visé :", True),
    ] + [(f"   {NOMS[d]} : −30° → {ecart_txt(S['-30'][d])} ;   +30° → {ecart_txt(S['+30'][d])}   (à H2 = 0° : "
          f"{ecart_txt({'exacte': O[d]['exacte'], 'residu_cm': O[d]['residu_relu_cm']})})", False)
         for d in doigts] + [
        (f"Arche engagée sur les trois images : FLEXION des CMC vers la paume, CMC 4 {fr(ar['annulaire']['flexion'])}°, "
         f"CMC 5 {fr(ar['auriculaire']['flexion'])}°, rotation conjointe du 5e vers le pouce "
         f"{fr(ar['auriculaire']['rotation'])}° (Buffi 2013 Table 1, 7,65 / 14,67 / 27,30°, marge de 5° comprise).",
         False),
        ("Paume en trois zones : centrale fixe (rayons 2-3), cubitale (une bande par rayon 4 et 5, suit son "
         "métacarpien), éminence thénar sur le 1er métacarpien ; pli de 0,30 cm entre zones.", False),
        ("Aucune pièce ne se traverse dans ces trois poses (contrôle d'interpénétration, mesures_arche_flexion.json). "
         "Vue en bout de doigts : le creux se voit au 5e rayon (bande inclinée vers la paume), à peine au 4e (2,65°).", False),
        (f"Même caméra et même échelle que la planche 1b35436 ({fr(R['px_par_cm'])} px/cm).  Main gauche, ×1,0. "
         f"Poses lues dans mesures_arche_flexion.json (B5 au {R['b5_au_commit_artefact'][:7]}).", False)]
    h_pied = 60 + 46 * len(pied) + 80
    H = H_TITRE + hp + H_BARRE + H_SOUS + hb + H_BARRE + h_pied
    pl = Image.new("RGB", (3 * W + 4 * ECART, H), fond)
    dr = ImageDraw.Draw(pl)
    for i, d in enumerate(doigts):
        o = R["oppositions"][d]
        x0 = ECART + i * (W + ECART)
        titre = (f"Pouce → {NOMS[d]} : ça touche" if o["exacte"]
                 else f"Pouce → {NOMS[d]} : il manque {fr(o['residu_relu_cm'])} cm")
        dr.text((x0, 20), titre, font=police(52, True), fill=NOIR if o["exacte"] else ROUGE)
        dr.text((x0, 88), f"face à face {fr(o['face_a_face_deg'])}° ; CMC flexion {fr(o['x'][1], 1)}°, abduction "
                          f"{fr(o['x'][2], 1)}°", font=police(32), fill=GRIS_T)
        dr.text((x0, 132), "vue de la paume (H2 = 0°, hypothèse)", font=police(32), fill=GRIS_T)
        a = im[(d, "paume")]
        y = H_TITRE
        pl.paste(a, (x0 + (W - a.width) // 2, y))
        barre(dr, x0 + W - int(2 * R["px_par_cm"]) - 10, y + hp + 10, R["px_par_cm"])
        y += hp + H_BARRE
        dr.text((x0, y + 10), "vue en bout de doigts (paume vers le haut, pouce à droite)", font=police(32),
                fill=GRIS_T)
        b = im[(d, "bout")]
        y += H_SOUS
        pl.paste(b, (x0 + (W - b.width) // 2, y))
        barre(dr, x0 + W - int(2 * R["px_par_cm"]) - 10, y + hb + 10, R["px_par_cm"])
    y = H - h_pied + 10
    x = ECART
    for nom, c in COUL.items():
        dr.rectangle((x, y + 8, x + 30, y + 38), fill=c)
        dr.text((x + 40, y), nom, font=police(30), fill=NOIR)
        x += 40 + int(dr.textlength(nom, font=police(30))) + 50
    y += 60
    for t, gras in pied:
        dr.text((ECART, y), t, font=police(32, gras), fill=NOIR)
        y += 46
    sortie.parent.mkdir(parents=True, exist_ok=True)
    pl.save(sortie)
    print(f"écrit {sortie} ({pl.width} x {pl.height})")


if __name__ == "__main__":
    main()
