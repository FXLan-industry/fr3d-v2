"""FR3DV2-39 — annotation de la planche « marche Δr » (Python + PIL, sans Blender).

    python docs/FR3DV2-39-planche-marche-dr/annoter_marche_dr.py <dossier des rendus> <dossier de sortie>

Lit <vue>-<pose>.png et projections.json écrits par rendu_marche_dr.py. Ajoute une marge grise à droite et en haut ;
chaque zone (secteur 4, 5, 13) est entourée d'un cercle de sa couleur, reliée par un trait fin à sa cote dans la marge.
Rien n'est écrit sur le modèle. Zone cachée dans la vue : cercle et trait en pointillés, la cote le dit.
Chiffres : docs/FR3DV2-39-deficit-redessin.md § 1.2 (Δr seul, meilleur côté lisible ; Δr entre les bords).
"""
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ZONES = {  # secteur : (couleur, manque Δr seul, Δr entre les bords, où)
    "4": ((235, 110, 0), "3,22", "3,62", "médial"),
    "5": ((200, 0, 180), "2,66", "2,91", "médial-arrière"),
    "13": ((0, 150, 220), "2,12", "3,47", "latéral-avant"),
}
POSES = {"tendu": "Coude tendu (0°)", "flechi": "Coude fléchi (140°)"}
VUES = {"face": "vue de face", "trois-quarts": "vue de trois-quarts avant",
        "interieur": "face intérieure du bras"}
SOUS_TITRE = {"interieur": "Bras gauche vu du côté du torse ; torse retiré de cette vue pour voir. Rien n'est modifié."}
GRIS = (205, 205, 205)
FOND = (248, 248, 246)
MARGE_D, MARGE_H = 640, 120
F = "C:/Windows/Fonts/"


def police(nom, t):
    return ImageFont.truetype(F + nom, t)


def pointilles(d, a, b, couleur, w, pas=14):
    L = math.dist(a, b)
    n = max(int(L // pas), 1)
    for i in range(0, n, 2):
        p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
        q = (a[0] + (b[0] - a[0]) * min(i + 1, n) / n, a[1] + (b[1] - a[1]) * min(i + 1, n) / n)
        d.line([p, q], fill=couleur, width=w)


def cercle(d, c, r, couleur, plein):
    if plein:
        d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=couleur, width=6)
    else:
        for i in range(0, 36, 2):
            d.arc([c[0] - r, c[1] - r, c[0] + r, c[1] + r], i * 10, i * 10 + 10, fill=couleur, width=5)


def planche(src, dst, nom, info):
    vue, pose = nom.rsplit("-", 1)
    im = Image.open(src / f"{nom}.png").convert("RGBA")
    W, H = im.size
    can = Image.new("RGB", (W + MARGE_D, H + MARGE_H), GRIS)
    can.paste(Image.new("RGB", (W, H), FOND), (0, MARGE_H))
    can.paste(im, (0, MARGE_H), im)
    d = ImageDraw.Draw(can)
    d.text((24, 22), f"{POSES[pose]} — {VUES[vue]}", font=police("arialbd.ttf", 50), fill=(20, 20, 20))
    d.text((24, 80), SOUS_TITRE.get(vue, "Bras gauche. Vue seulement : rien n'est modifié."), font=police("arial.ttf", 28),
           fill=(60, 60, 60))
    cibles = []
    for k, (coul, manque, dr, ou) in ZONES.items():
        pts = info["zones"][k]["bras"] + info["zones"][k]["avant_bras"]
        vis = [p for p in pts if p[2]]
        visible = len(vis) >= 3
        use = vis if visible else pts
        cx = sum(p[0] for p in use) / len(use)
        cy = sum(p[1] for p in use) / len(use) + MARGE_H
        r = max(max(math.dist((cx, cy), (p[0], p[1] + MARGE_H)) for p in use) + 22, 48)
        cibles.append((k, (cx, cy), r, visible))
    # 4 et 5 sont voisins (22,5° l'un de l'autre, côté intérieur) : vus de l'avant, ils tombent au même endroit. On les
    # dessine en double anneau concentrique net, 5 dans 4, pour que les deux couleurs restent lisibles
    z = {c[0]: c for c in cibles}
    k4, k5 = z["4"], z["5"]
    if math.dist(k4[1], k5[1]) < 0.5 * max(k4[2], k5[2]):
        r4 = max(k4[2], k5[2]) + 8
        cibles = [c for c in cibles if c[0] not in ("4", "5")] + [
            ("4", k4[1], r4, k4[3]), ("5", k4[1], r4 - 16, k5[3])]
        voisins = True
    else:
        voisins = False
    fb, fn = police("arialbd.ttf", 44), police("arial.ttf", 30)
    # légende des couleurs, en haut de la marge
    yl = MARGE_H + 30
    for coul, txt in (((120, 140, 185), "coque du bras"), ((219, 170, 115), "coque de l'avant-bras"),
                      ((245, 245, 245), "reste du corps"), ((15, 15, 15), "axe du coude")):
        d.rectangle([W + 30, yl, W + 80, yl + 40], fill=coul, outline=(60, 60, 60))
        d.text((W + 95, yl + 2), txt, font=fn, fill=(30, 30, 30))
        yl += 55
    for ligne in ("Perles : les deux bords de coque.", "Marche = écart de distance à l'axe",
                  "entre les deux bords. Entre eux :", "la bande à couvrir, non dessinée."):
        d.text((W + 30, yl), ligne, font=fn, fill=(30, 30, 30))
        yl += 38
    # cotes dans la marge, chacune à la hauteur de sa zone (ordre vertical conservé : traits sans croisement)
    cibles.sort(key=lambda z: (z[1][1], z[0] == "5"))
    pas_y, haut_min, haut_max = 200, yl + 70, H + MARGE_H - 120
    ys = []
    for _, c, _, _ in cibles:
        ys.append(max(c[1], haut_min, ys[-1] + pas_y if ys else haut_min))
    decal = max(0, ys[-1] - haut_max)
    ys = [y - decal for y in ys]
    for i, (k, c, r, visible) in enumerate(cibles):
        coul, manque, dr, ou = ZONES[k]
        ly = ys[i]
        lx = W + 30
        cercle(d, c, r, coul, visible)
        # pastille numérotée dans la marge, au bout du trait
        d.ellipse([lx, ly - 30, lx + 60, ly + 30], fill=coul)
        tw = d.textlength(k, font=fb)
        d.text((lx + 30 - tw / 2, ly - 25), k, font=fb, fill=(255, 255, 255))
        d.text((lx + 75, ly - 28), f"manque {manque} cm", font=fb, fill=coul)
        d.text((lx + 75, ly + 24), f"marche entre bords {dr} cm", font=fn, fill=(30, 30, 30))
        note = ", caché ici" if not visible else (", anneau int." if voisins and k == "5" else
                                                   ", anneau ext." if voisins and k == "4" else "")
        d.text((lx + 75, ly + 60), f"secteur {k}, {ou}{note}", font=fn, fill=(30, 30, 30))
        ang = math.atan2(ly - c[1], lx - c[0])
        bord = (c[0] + r * math.cos(ang), c[1] + r * math.sin(ang))
        if visible:
            d.line([bord, (lx, ly)], fill=coul, width=3)
        else:
            pointilles(d, bord, (lx, ly), coul, 3)
    can.save(dst / f"marche-dr-{nom}.png", optimize=True)
    return [{"secteur": k, "centre": [round(c[0]), round(c[1])], "rayon": round(r), "visible": v}
            for k, c, r, v in cibles]


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    dst.mkdir(parents=True, exist_ok=True)
    proj = json.loads((src / "projections.json").read_text(encoding="utf-8"))
    rel = {}
    for nom, info in proj["images"].items():
        rel[nom] = planche(src, dst, nom, info)
        print(nom, rel[nom])
    (dst / "annotations.json").write_text(json.dumps(rel, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
