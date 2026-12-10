"""FR3DV2-27 — légendes des images de fr3d/blender/rendu_main_visible.py (Python système, Pillow ; aucun calcul de B5).

    python fr3d/blender/legendes_main_visible.py <dossier des brutes> <dossier de sortie>

Chaque image brute reçoit un bandeau titre (lisible sur téléphone), une barre d'échelle en cm (lue dans
`rendu_main_visible.json`, la même pour toutes les vues d'un groupe) et la légende des couleurs. Planches côte à côte :
`paire_index_auriculaire.png` (la pince qui marche / celle qui manque) et `oppositions_trois.png`. Tous les chiffres
viennent du JSON du rendu (résidus relus sur les poses publiées), aucun n'est tapé à la main.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

POLICE = "C:/Windows/Fonts/segoeui.ttf"
POLICE_G = "C:/Windows/Fonts/segoeuib.ttf"
FOND = (255, 255, 255)
NOIR = (20, 20, 20)
GRIS = (90, 90, 90)
ROUGE = (215, 20, 20)
ORANGE = (240, 120, 30)
BLEU = (30, 95, 215)
DOIGT = (150, 152, 158)
H_TITRE, H_PIED = 190, 290


def fr(x: float, n: int = 2) -> str:
    return f"{x:.{n}f}".replace(".", ",")


def police(t, gras=False):
    return ImageFont.truetype(POLICE_G if gras else POLICE, t)


def textes(nom: str, R: dict) -> tuple[str, str, list[str]]:
    O = R["oppositions"]
    L = fr(R["longueur_main_cm"], 2)
    if nom.startswith("poing_repos"):
        v = {"paume": "vue de la paume", "dos": "vue du dos", "cote": "vue de côté (pouce vers nous)"}[nom.split("_")[-1]]
        return ("Main B5 au repos", v, [f"Main gauche, {L} cm du poignet au bout du majeur.",
                                         "Main mécanique provisoire : ce n'est pas un design."])
    cote = nom.endswith("_cote")
    cle = nom[:-5] if cote else nom
    o = O[cle]
    d = o["doigt"]
    x = o["x"]
    pouce = f"Pouce : CMC flexion {fr(x[1], 1)}°, abduction {fr(x[2], 1)}° ; flexion {fr(x[3], 1)}°."
    vue = "vue de côté (pouce vers nous) : la profondeur" if cote else "vue de la paume"
    if o["exacte"]:
        return ("Opposition de l'index : ça touche", vue,
                [f"Bout du pouce contre bout de l'index (jeu 0,05 cm), face à face {fr(o['face_a_face_deg'], 2)}°.",
                 pouce])
    nom_d = {"annulaire": "l'annulaire", "auriculaire": "l'auriculaire", "majeur": "le majeur"}[d]
    return (f"Opposition de {nom_d} : il manque {fr(o['residu_relu_cm'], 2)} cm", vue,
            [f"Trait rouge = ce qui manque au pouce pour toucher (point rouge : où il devrait être).",
             pouce, "Flexion et abduction de CMC sur leur borne haute (butée − 5° de marge) : le pouce sature."])


def legender(src: Path, nom: str, R: dict) -> Image.Image:
    im = Image.open(src).convert("RGB")
    W, H = im.size
    out = Image.new("RGB", (W, H + H_TITRE + H_PIED), FOND)
    out.paste(im, (0, H_TITRE))
    d = ImageDraw.Draw(out)
    titre, sous, lignes = textes(nom, R)
    t = 58
    while d.textlength(titre, font=police(t, True)) > W - 60 and t > 30:
        t -= 2
    d.text((30, 22), titre, font=police(t, True), fill=ROUGE if "manque" in titre else NOIR)
    d.text((30, 22 + t + 18), sous, font=police(40), fill=GRIS)
    # barre d'échelle : 2 cm, dans l'image, en bas à droite
    repos = nom.startswith("poing_repos")
    ppcm = R["px_par_cm_repos"] if repos else R["px_par_cm_oppositions"]
    L = 2 * ppcm
    y = H_TITRE + H - 50
    x1 = W - 40
    d.rectangle((x1 - L, y, x1, y + 12), fill=NOIR)
    d.text((x1 - L, y - 50), "2 cm", font=police(38, True), fill=NOIR)
    # pied : lignes, puis légende des couleurs
    y = H_TITRE + H + 18
    for ln in lignes:
        f = 34
        while d.textlength(ln, font=police(f)) > W - 60 and f > 22:
            f -= 1
        d.text((30, y), ln, font=police(f), fill=NOIR)
        y += f + 14
    y = H_TITRE + H + H_PIED - 62
    x = 30
    cles = [(ORANGE, "pouce"), (DOIGT, "doigts")]
    if not repos:
        cles.insert(1, (BLEU, "doigt visé"))
        if "manque" in titre:
            cles.append((ROUGE, "ce qui manque"))
    for c, txt in cles:
        d.rectangle((x, y + 6, x + 34, y + 40), fill=c)
        d.text((x + 46, y), txt, font=police(34), fill=NOIR)
        x += 46 + d.textlength(txt, font=police(34)) + 40
    return out


def cote_a_cote(images: list[Image.Image], largeur_max: int = 2400) -> Image.Image:
    g = 24
    W = sum(i.size[0] for i in images) + g * (len(images) - 1)
    H = max(i.size[1] for i in images)
    out = Image.new("RGB", (W, H), (200, 200, 200))
    x = 0
    for i in images:
        out.paste(i, (x, 0))
        x += i.size[0] + g
    if W > largeur_max:
        out = out.resize((largeur_max, round(H * largeur_max / W)), Image.LANCZOS)
    return out


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    dst.mkdir(parents=True, exist_ok=True)
    R = json.loads((src / "rendu_main_visible.json").read_text(encoding="utf-8"))
    faites = {}
    for nom, im in R["images"].items():
        if not im.get("rendu"):
            print(f"{nom} : pas d'image ({im.get('raison')})")
            continue
        out = legender(src / im["fichier"], nom, R)
        out.save(dst / f"{nom}.png", optimize=True)
        faites[nom] = out
        print(f"{nom}.png {out.size[0]}x{out.size[1]}")
    for nom, liste in (("paire_index_auriculaire", ("opposition_index", "opposition_auriculaire")),
                       ("oppositions_trois", ("opposition_index", "opposition_annulaire", "opposition_auriculaire")),
                       ("poing_repos_trois_vues", ("poing_repos_paume", "poing_repos_dos", "poing_repos_cote"))):
        if all(n in faites for n in liste):
            out = cote_a_cote([faites[n] for n in liste])
            out.save(dst / f"{nom}.png", optimize=True)
            print(f"{nom}.png {out.size[0]}x{out.size[1]}")
        else:
            print(f"{nom} : manque {[n for n in liste if n not in faites]}")


if __name__ == "__main__":
    main()
