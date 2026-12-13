"""FR3DV2-24 passe 3 du coude — planche avant / après, côte à côte (PIL, sans Blender).

    python fr3d/blender/planche_coude_p3.py --dossier <dossier du rendu> --sortie <dossier des planches>

Lit `<vue>_avant.png` et `<vue>_apres.png` écrits par fr3d/blender/rendu_coude_p3.py et écrit `<vue>_avant_apres.png`
pour chaque vue, avec un titre par panneau.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

TITRES = {"avant": "AVANT — ossature publiée", "apres": "APRÈS — recul minimal (rouge : matière retirée) — NON APPLIQUÉ"}


def police(taille):
    for f in ("C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if Path(f).is_file():
            return ImageFont.truetype(f, taille)
    return ImageFont.load_default()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dossier", required=True)
    ap.add_argument("--sortie", required=True)
    a = ap.parse_args(argv)
    d, s = Path(a.dossier), Path(a.sortie)
    s.mkdir(parents=True, exist_ok=True)
    import numpy as np
    desc = json.loads(str(np.load(d / "scene_rendu.npz")["description"]))
    for vue in desc["vues"]:
        ims = [Image.open(d / f"{vue['nom']}_{e}.png").convert("RGB") for e in ("avant", "apres")]
        w, h = ims[0].size
        bandeau = 70
        out = Image.new("RGB", (2 * w + 20, h + bandeau + 40), "white")
        dr = ImageDraw.Draw(out)
        f1, f2 = police(30), police(22)
        dr.text((20, 10), f"Coude gauche plié à fond — pose {desc['pose']} (B3 {desc['flexion_deg']:.1f}°), vue "
                          f"{vue['nom'].replace('_', ' ')} — FR3DV2-24 passe 3", fill="black", font=f1)
        for k, (im, e) in enumerate(zip(ims, ("avant", "apres"))):
            x = k * (w + 20)
            out.paste(im, (x, bandeau))
            dr.text((x + 15, bandeau + 10), TITRES[e], fill="black", font=f2)
        dr.text((20, h + bandeau + 8), "bleu : manchon (composante 0) ; vert : plaque du thorax ; violet : plaque du flanc ; "
                                       "bleu foncé : fût de l'avant-bras ; orange : joue médiale ; jaune : avant-bras "
                                       "D13 ; beige : humérus D13 ; gris : autres pièces",
                fill="black", font=f2)
        f = s / f"{vue['nom']}_avant_apres.png"
        out.save(f)
        print(f"écrit : {f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
