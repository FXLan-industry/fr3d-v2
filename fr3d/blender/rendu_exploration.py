"""Rendu des planches FR3DV2-15 (Cycles CPU) : comparaison, superposition, bras le long du corps.

    blender -b out/exploration-dummy13/exploration-dummy13.blend --python-exit-code 1 \
        --python fr3d/blender/rendu_exploration.py -- --dossier <dossier> --echantillons 128 --largeur 1920

Planches (noms selon docs/PUBLIER.md §3) :
- `<vue>-repos-ossature.png` : comparaison côte à côte, A-pose, silhouette opaque à gauche ;
- `<vue>-repos-superposition.png` : la silhouette en calque à 40 % sur l'ossature en A-pose,
  chaque articulation repérée (point + étiquette), les trois plus gros écarts cerclés ;
- `planche-ensemble-leviers.png` (passe 3) : bras le long du corps, les trois états des leviers
  (1, 1+2, 1+2+3) côte à côte, même cadrage et même échelle, jeu main-hanche coté des deux côtés,
  zones modifiées entourées avec la valeur du changement. (Les planches bras au corps de la passe 2
  ont été rendues au commit 123f1af.)

Les annotations sont des objets plats émissifs posés entre la caméra (orthographique) et la scène,
calculés pour chaque vue puis supprimés ; leur placement est décidé par fr3d/render/etiquettes.py,
qui échoue si un libellé recouvrait une articulation. Chaque PNG maître a son `-web.jpg` de 1 600 px.
Refuse de rendre si une coque est dans la scène.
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
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from fr3d.exploration.dummy13 import COQUE, classer  # noqa: E402
from fr3d.render import etiquettes as et  # noqa: E402
from fr3d.render.planches import nom_planche  # noqa: E402

VUES = ("face", "trois-quarts", "profil")
LARGEUR_WEB = 1600
NOIR = (0.0, 0.0, 0.0)
BLANC = (1.0, 1.0, 1.0)
BLEU = (0.01, 0.10, 0.55)
VERT = (0.0, 0.33, 0.12)
ROUGE = (0.75, 0.0, 0.02)
LIBELLES = {"epaule": "épaule", "coude": "coude", "poignet": "poignet", "hanche": "hanche", "genou": "genou",
            "cheville": "cheville"}
PIVOT = "pivot de cou —\nle crâne viendra\navec la coque"


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--dossier", required=True)
    p.add_argument("--echantillons", type=int, default=16)
    p.add_argument("--largeur", type=int, default=1920)
    p.add_argument("--seulement", default="", help="liste de planches à rendre (noms sans .png), séparées par des virgules")
    return p.parse_args(argv)


def fr(v: float, n: int = 1) -> str:
    return f"{v:.{n}f}".replace(".", ",")


# ------------------------------------------------------------------------------------ annotations
class Calque2D:
    """Objets plats posés devant une caméra orthographique, en coordonnées pixels de l'image."""

    def __init__(self, sc, cam):
        self.sc, self.cam = sc, cam
        self.w, self.h = sc.render.resolution_x, sc.render.resolution_y
        self.k = cam.data.ortho_scale / max(self.w, self.h)  # cm par pixel
        M = cam.matrix_world
        self.rot = M.to_3x3().normalized()
        self.droite, self.haut = self.rot.col[0], self.rot.col[1]
        self.avant = -self.rot.col[2]
        self.o = M.translation
        self.objets = []
        self.mats = {}
        # mise en page relevée au fil du dessin (contrôlée hors Blender : fr3d/render/mise_en_page.py)
        self.textes, self.plaques, self.cercles = [], [], []
        self.traits, self.polygones, self.rayon_ref = [], [], None
        self.coll = bpy.data.collections.new("ANNOT")
        sc.collection.children.link(self.coll)

    def px(self, p) -> tuple:
        u = world_to_camera_view(self.sc, self.cam, Vector(p))
        return (u.x * self.w, (1.0 - u.y) * self.h)

    def monde(self, x, y, couche):
        return (self.o + self.avant * (40.0 - 0.05 * couche) + self.droite * ((x - self.w / 2) * self.k)
                + self.haut * ((self.h / 2 - y) * self.k))

    def mat(self, couleur, force=1.0):
        cle = (couleur, force)
        if cle not in self.mats:
            m = bpy.data.materials.new(f"ANNOT_mat_{len(self.mats)}")
            m.use_nodes = True
            nt = m.node_tree
            nt.nodes.clear()
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = (*couleur, 1.0)
            em.inputs["Strength"].default_value = force
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
            self.mats[cle] = m
        return self.mats[cle]

    def _objet(self, nom, data, couleur, force=1.0):
        o = bpy.data.objects.new(nom, data)
        data.materials.append(self.mat(couleur, force))
        for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter",
                  "visible_shadow"):
            setattr(o, a, False)
        self.coll.objects.link(o)
        self.objets.append(o)
        return o

    def poly(self, pts_px, couleur, couche, force=1.0):
        me = bpy.data.meshes.new("ANNOT_poly")
        vs = [self.monde(x, y, couche) for x, y in pts_px]
        me.from_pydata(vs, [], [list(range(len(vs)))])
        return self._objet("ANNOT_poly", me, couleur, force)

    def anneau(self, c, r_in, r_out, couleur, couche, n=48, role=None):
        """`role` (ex. "articulation") : le disque de rayon `r_out` est relevé dans la mise en page."""
        if role:
            self.cercles.append({"role": role, "centre": [round(c[0], 1), round(c[1], 1)], "rayon": round(r_out, 1)})
        me = bpy.data.meshes.new("ANNOT_anneau")
        vs, fs = [], []
        for i in range(n):
            a = 2 * math.pi * i / n
            vs.append(self.monde(c[0] + r_out * math.cos(a), c[1] + r_out * math.sin(a), couche))
            vs.append(self.monde(c[0] + r_in * math.cos(a), c[1] + r_in * math.sin(a), couche))
        for i in range(n):
            j = (i + 1) % n
            fs.append([2 * i, 2 * j, 2 * j + 1, 2 * i + 1])
        me.from_pydata(vs, [], fs)
        return self._objet("ANNOT_anneau", me, couleur)

    def disque(self, c, r, couleur, couche, n=32):
        return self.poly([(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n))
                          for i in range(n)], couleur, couche)

    def trait(self, a, b, larg, couleur, couche):
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy) or 1.0
        ox, oy = -dy / n * larg / 2, dx / n * larg / 2
        return self.poly([(a[0] + ox, a[1] + oy), (b[0] + ox, b[1] + oy), (b[0] - ox, b[1] - oy),
                          (a[0] - ox, a[1] - oy)], couleur, couche)

    def texte(self, texte, x, y, hauteur_px, couleur, couche, align="LEFT", relever=True):
        cu = bpy.data.curves.new("ANNOT_texte", "FONT")
        cu.body = texte
        cu.align_x = align
        cu.align_y = "CENTER"
        cu.size = hauteur_px * self.k * 1.3
        o = self._objet("ANNOT_texte", cu, couleur)
        o.matrix_world = Matrix.Translation(self.monde(x, y, couche)) @ self.rot.to_4x4()
        if relever:
            self.textes.append({"texte": texte, "boite": self.boite_px(o)})
        return o

    def boite_px(self, o) -> list:
        """Boîte englobante (pixels de l'image) des glyphes d'un objet texte."""
        bpy.context.view_layer.update()
        pts = [self.px(o.matrix_world @ Vector(c)) for c in o.bound_box]
        return [round(min(p[0] for p in pts), 1), round(min(p[1] for p in pts), 1),
                round(max(p[0] for p in pts), 1), round(max(p[1] for p in pts), 1)]

    def plaque(self, boite, fond=BLANC):
        """Fond opaque d'un libellé, relevé dans la mise en page."""
        self.plaques.append([round(v, 1) for v in boite])
        return self.poly([(boite[0], boite[1]), (boite[2], boite[1]), (boite[2], boite[3]), (boite[0], boite[3])],
                         fond, 1, force=1.25)

    def relever_trait(self, texte, de, a, centre, rayon):
        """Trait de renvoi du libellé `texte` : de son bord `de` à son bout `a`, vers le cercle (centre, rayon)."""
        r1 = lambda p: [round(p[0], 1), round(p[1], 1)]  # noqa: E731
        self.traits.append({"texte": texte, "de": r1(de), "a": r1(a), "centre": r1(centre), "rayon": round(rayon, 1)})

    def px_ortho(self, p) -> tuple:
        """Même projection que `px`, écrite pour la caméra orthographique (celle de `px_sommets`)."""
        v = Vector(p) - self.o
        return (v.dot(self.droite) / self.k + self.w / 2, self.h / 2 - v.dot(self.haut) / self.k)

    def px_sommets(self, objets):
        """Projection (pixels) de tous les sommets évalués des objets — caméra orthographique."""
        import numpy as np
        dg = bpy.context.evaluated_depsgraph_get()
        o_, d_, h_ = np.array(self.o), np.array(self.droite), np.array(self.haut)
        out = []
        for ob in objets:
            ev = ob.evaluated_get(dg)
            me = ev.to_mesh()
            co = np.empty(len(me.vertices) * 3, dtype=np.float64)
            me.vertices.foreach_get("co", co)
            ev.to_mesh_clear()
            co = co.reshape(-1, 3)
            M = np.array(ob.matrix_world)
            mw = co @ M[:3, :3].T + M[:3, 3] - o_
            out.append(np.stack([mw @ d_ / self.k + self.w / 2, self.h / 2 - mw @ h_ / self.k], axis=1))
        return np.concatenate(out) if out else np.zeros((0, 2))

    def relever_polygone(self, nom, points):
        self.polygones.append({"nom": nom, "points": [[round(x, 1), round(y, 1)] for x, y in points]})

    def mise_en_page(self) -> dict:
        return {"largeur_px": self.w, "hauteur_px": self.h, "rayon_ref": self.rayon_ref, "cercles": self.cercles,
                "textes": self.textes, "plaques": self.plaques, "traits": self.traits, "polygones": self.polygones}

    def largeur_texte(self, texte, hauteur_px) -> float:
        o = self.texte(texte, 0, 0, hauteur_px, NOIR, 0, relever=False)
        bpy.context.view_layer.update()
        w = o.dimensions.x / self.k
        self.supprimer_dernier()
        return w

    def supprimer_dernier(self):
        o = self.objets.pop()
        data = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if isinstance(data, bpy.types.Curve):
            bpy.data.curves.remove(data)
        else:
            bpy.data.meshes.remove(data)

    def cartouche(self, texte, x, y, hauteur_px, couleur=NOIR, align="LEFT", fond=BLANC):
        w = self.largeur_texte(texte, hauteur_px)
        x0 = x - 8 if align == "LEFT" else (x - w - 8 if align == "RIGHT" else x - w / 2 - 8)
        boite = (x0, y - hauteur_px / 2 - 6, x0 + w + 16, y + hauteur_px / 2 + 6)
        self.plaque(boite, fond)
        self.texte(texte, x, y, hauteur_px, couleur, 2, align)
        return boite

    def vider(self):
        while self.objets:
            self.supprimer_dernier()
        bpy.data.collections.remove(self.coll)
        for m in self.mats.values():
            bpy.data.materials.remove(m)


R_CERCLE = 85
H_ETIQ = 30      # hauteur des libellés, px de l'image maître (1920) -> 25 px à 1600
R_POINT = 9


def figure_x(cal, objets):
    xs = []
    for o in objets:
        for c in o.bound_box:
            xs.append(cal.px(o.matrix_world @ Vector(c))[0])
    return min(xs), max(xs)


def poser_points(cal, points, cote_sil=None):
    """Points d'articulation (disque bleu cerclé de blanc) et repères de la silhouette (anneau vert)."""
    for p in points:
        cal.disque(p, R_POINT + 3, BLANC, 3)
        cal.disque(p, R_POINT, BLEU, 4)
    for p in cote_sil or []:
        cal.anneau(p, R_POINT - 1, R_POINT + 3, VERT, 3)


def poser_etiquettes(cal, items, fig_x, autres):
    pts = [{"cle": k, "texte": t, "x": p[0], "y": p[1], "largeur": cal.largeur_texte(t, H_ETIQ),
            "lignes": t.count("\n") + 1, **({"cote": c} if c else {})} for k, t, p, c in items]
    etq = et.placer(pts, cal.w, cal.h, fig_x, H_ETIQ, ecart_marge=40, rayon_point=R_POINT + 3, autres_points=autres)
    for e in etq:
        (a, b) = e.trait
        cal.trait(a, b, 3, NOIR, 2)
        x = e.boite[0] + 8
        cal.poly([(e.boite[0], e.boite[1]), (e.boite[2], e.boite[1]), (e.boite[2], e.boite[3]), (e.boite[0], e.boite[3])],
                 BLANC, 1, force=1.25)
        cal.texte(e.texte, x, (e.boite[1] + e.boite[3]) / 2, H_ETIQ, NOIR, 2)
    return etq


def cercle_ecart(cal, c, texte, interdits, autres_cercles=(), r=R_CERCLE, h=21):
    """Cercle rouge autour d'un écart, le chiffre à l'intérieur, sans couvrir aucun point ni le chiffre
    d'un autre cercle (`autres_cercles` = boîtes des chiffres déjà posés)."""
    cal.anneau(c, r - 3, r + 2, ROUGE, 3)
    w = cal.largeur_texte(texte, h)

    def coins(boite):
        return [(boite[i], boite[j]) for i in (0, 2) for j in (1, 3)]
    for dy in (-0.55, 0.55, -0.35, 0.35, 0.0):
        for dx in (0.0, -0.3, 0.3, -0.45, 0.45):
            x, y = c[0] + dx * r, c[1] + dy * r
            boite = (x - w / 2 - 5, y - h / 2 - 4, x + w / 2 + 5, y + h / 2 + 4)
            dedans = all(math.dist(q, c) < r - 4 for q in coins(boite))
            dans_autre = any(not (boite[2] <= b[0] or b[2] <= boite[0] or boite[3] <= b[1] or b[3] <= boite[1])
                             for b in autres_cercles)
            if dedans and not dans_autre and not any(et.recouvre(boite, p, R_POINT + 3) for p in interdits):
                cal.poly([(boite[0], boite[1]), (boite[2], boite[1]), (boite[2], boite[3]), (boite[0], boite[3])],
                         BLANC, 1, force=1.25)
                cal.texte(texte, x, y, h, ROUGE, 2, "CENTER")
                return boite
    raise et.EtiquetageImpossible(f"le chiffre {texte!r} ne tient pas dans son cercle sans couvrir un repère")


def titre(cal, lignes):
    y = 34
    for i, l in enumerate(lignes):
        cal.cartouche(l, 24, y, 30 if i == 0 else 24)
        y += 44 if i == 0 else 36


def legende(cal, lignes_extra=(), silhouette=True):
    y = cal.h - 34
    entrees = [("pt", "centre d'articulation de l'ossature (côté gauche du personnage étiqueté)")]
    if silhouette:
        entrees.append(("sil", "repère mesuré sur la silhouette (peau, A-pose)"))
    entrees += list(lignes_extra)
    for genre, texte in reversed(entrees):
        x = 36
        if genre == "pt":
            cal.disque((x, y), R_POINT + 3, BLANC, 3)
            cal.disque((x, y), R_POINT, BLEU, 4)
        elif genre == "sil":
            cal.anneau((x, y), R_POINT - 1, R_POINT + 3, VERT, 3)
        elif genre == "ecart":
            cal.anneau((x, y), 11, 15, ROUGE, 3)
        cal.cartouche(texte, x + 26, y, 22)
        y -= 36


# ------------------------------------------------------------------------------------ vues
def visibilite(sc, montrer: set):
    for c in bpy.data.collections:
        if c.name.startswith(("OSS_", "TRI_")):
            c.hide_render = c.name not in montrer
    for nom in ("REF_silhouette", "REF_silhouette_calque"):
        bpy.data.objects[nom].hide_render = nom not in montrer


def annoter_superposition(sc, cam, A, vue):
    cal = Calque2D(sc, cam)
    art = A["apose"]
    cotes = ("L", "R") if vue != "profil" else ("L",)
    pts = {f"{k}.{c}": cal.px(art[f"{k}.{c}"]) for k in LIBELLES for c in cotes}
    pts["cou"] = cal.px(art["cou"])
    pts["pivot_cou"] = cal.px(art["pivot_cou"])
    sil = [cal.px(A["silhouette"][f"{k}.{c}"]) for k in ("epaule", "coude", "poignet", "genou", "cheville") for c in cotes]
    poser_points(cal, list(pts.values()), sil)
    fx = figure_x(cal, [o for c in bpy.data.collections if c.name == "OSS_apose" for o in c.objects]
                  + [bpy.data.objects["REF_silhouette_calque"]])
    items = [(f"{k}.L", LIBELLES[k], pts[f"{k}.L"], None) for k in LIBELLES]
    gauche_img = "gauche" if pts["epaule.L"][0] > pts["cou"][0] else "droite"
    items += [("cou", "cou", pts["cou"], gauche_img), ("pivot_cou", PIVOT, pts["pivot_cou"], gauche_img)]
    if vue == "profil":
        items = [(k, t, p, None if k not in ("cou", "pivot_cou") else "droite") for k, t, p, _ in items]
    tous = list(pts.values()) + sil
    poser_etiquettes(cal, items, fx, tous)
    boites = []
    for r in A["ecarts_retenus"]:
        boites.append(cercle_ecart(cal, cal.px(r["point"]),
                                   f"{'+' if r['ecart_h'] >= 0 else '−'}{fr(abs(r['ecart_h']), 3)} H", tous, boites))
    titre(cal, ["Superposition — silhouette en calque à 40 %, ossature nue en A-pose",
                f"bras écartés de l'angle mesuré sur la silhouette : bras {fr(A['pose_angles'][0], 1)}°, "
                f"avant-bras {fr(A['pose_angles'][1], 1)}° (plan frontal)"])
    legende(cal, [("ecart", "3 plus gros écarts de l'ossature (silhouette − ossature, fraction de H)")])
    return cal


H_COTE = 44     # px de l'image maître (2 880) : 24 px une fois réduite à 1 600


def annoter_triptyque(sc, cam, A):
    """Trois états côte à côte (1, 1+2, 1+2+3), bras le long du corps : jeu des deux côtés, zones
    modifiées entourées avec la valeur du changement dans le cercle."""
    cal = Calque2D(sc, cam)
    T = A["triptyque"]
    ch = T["changements"]
    barre = ch["barre"]
    titres = [
        ("1 — corrections anatomiques mesurées",
         f"épaule +{fr(ch['epaule_cm'])} cm, avant-bras +{fr(ch['avant_bras_cm'])} cm,", f"hanche +{fr(ch['hanche_cm'])} cm"),
        (f"1 + 2 — angle de port du coude {fr(ch['valgus_deg'], 0)}°",
         "pose de comparaison :", "la charnière du coude ne l'atteint pas"),
        ("1 + 2 + 3 — barre de bassin",
         f"barre {fr(barre['largeur_os_contre_os_cm'])} cm < {fr(barre['largeur_bitrochanterienne_silhouette_cm'])}"
         " cm bitrochantérien :", "rien à amincir"),
    ]
    tous_points, boites_chiffres, cotes = [], [], []
    for k, pan in enumerate(T["panneaux"]):
        art = pan["art"]
        pts = {key: cal.px(art[key]) for key in art
               if key.split(".")[0] in ("epaule", "coude", "poignet", "hanche")}
        poser_points(cal, list(pts.values()))
        tous_points += list(pts.values())
        x0 = pan["decalage"][0]
        for c, sg in (("L", 1.0), ("R", -1.0)):
            j = pan["jeux"][c]
            if j["points"]:
                a, b = cal.px(j["points"][0]), cal.px(j["points"][1])
                cal.trait(a, b, 5, ROUGE, 3)
                for q in (a, b):
                    cal.disque(q, 6, ROUGE, 4)
                ancre = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                texte = f"jeu {'G' if c == 'L' else 'D'}\n{fr(j['valeur_cm'])} cm"
            else:
                ancre = pts[f"poignet.{c}"]
                texte = f"{'G' if c == 'L' else 'D'} : contact"
            cotes.append((texte, ancre, cal.px((x0 + sg * 36.0, 0.0, 50.0)), sg))
    # cotes : libellé sous la main, à l'extérieur de la jambe, trait vers la cote
    for texte, ancre, pos, sg in cotes:
        w = cal.largeur_texte(texte, H_COTE)
        n = texte.count("\n") + 1
        hb = H_COTE * (1 + 1.25 * (n - 1)) + 14
        x0 = pos[0] - w / 2 - 8
        boite = (x0, pos[1] - hb / 2, x0 + w + 16, pos[1] + hb / 2)
        if any(et.recouvre(boite, p, R_POINT + 3) for p in tous_points):
            raise et.EtiquetageImpossible(f"la cote {texte!r} couvrirait une articulation")
        cal.trait((pos[0], boite[1]), ancre, 3, ROUGE, 2)
        cal.poly([(boite[0], boite[1]), (boite[2], boite[1]), (boite[2], boite[3]), (boite[0], boite[3])],
                 BLANC, 1, force=1.25)
        cal.texte(texte, pos[0] - w / 2, pos[1], H_COTE, ROUGE, 2)
    # zones modifiées, entourées, valeur dans le cercle
    p1, p2, p3 = (pan["art"] for pan in T["panneaux"])
    cercles = [
        (p1["epaule.L"], f"+{fr(ch['epaule_cm'])} cm"),
        (p1["avant_bras_milieu.L"], f"+{fr(ch['avant_bras_cm'])} cm"),
        (p1["hanche.R"], f"+{fr(ch['hanche_cm'])} cm"),
        (p2["coude.L"], f"{fr(ch['valgus_deg'], 0)}°"),
        (p3["bassin_barre"], f"{fr(barre['amincissement_applique_cm'])} cm"),
    ]
    for pt, texte in cercles:
        boites_chiffres.append(cercle_ecart(cal, cal.px(pt), texte, tous_points, boites_chiffres, r=95, h=30))
    for k, pan in enumerate(T["panneaux"]):
        cx = cal.px((pan["decalage"][0], 0.0, 0.0))[0]
        cal.cartouche(titres[k][0], cx, 40, 40, NOIR, "CENTER")
        cal.cartouche(titres[k][1], cx, 92, 30, NOIR, "CENTER")
        cal.cartouche(titres[k][2], cx, 136, 30, NOIR, "CENTER")
    dep = T["depart"]
    etat0 = "contact des deux côtés" if all(v < 0 for v in dep.values()) else \
        f"G {fr(dep['L'])} cm, D {fr(dep['R'])} cm"
    y = cal.h - 36
    for ligne in reversed([
            "Face, bras le long du corps, même cadrage et même échelle ; silhouette en calque à 40 % (en A-pose) ; aucune coque.",
            "Jeu = distance minimale réelle main ↔ barre de bassin / pivot de hanche / cuisse de l'ossature (os contre os).",
            f"Départ (passe 2) : {etat0}. Cercles rouges : ce qui a changé, et de combien."]):
        cal.cartouche(ligne, 24, y, 28)
        y -= 46
    return cal


def rendre(sc, dossier, nom, faits, vue):
    png = dossier / nom
    sc.render.filepath = str(png.resolve())
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(str(png.resolve()))
    w, h = img.size
    img.scale(LARGEUR_WEB, round(LARGEUR_WEB * h / w))
    jpg = png.with_name(png.stem + "-web.jpg")
    img.filepath_raw = str(jpg.resolve())
    img.file_format = "JPEG"
    try:
        img.save(quality=85)
    except TypeError:  # signature sans qualité : défaut de Blender
        img.save()
    bpy.data.images.remove(img)
    faits.append({"fichier": png.name, "largeur_px": w, "hauteur_px": h, "web": jpg.name,
                  "web_largeur_px": LARGEUR_WEB, "vue": vue})
    print(f"[rendu] {png} ({w} x {h}) + {jpg.name}")


def main():
    a = arguments()
    sc = bpy.context.scene
    coques = sorted(o.name for o in sc.objects if "fr3d_source" in o.keys() and classer(o["fr3d_source"]) == COQUE)
    if coques:
        raise SystemExit(f"coques présentes dans la scène, rendu refusé : {coques}")
    A = json.loads(bpy.data.texts["FR3D_annotations"].as_string())
    ratio = sc.render.resolution_y / sc.render.resolution_x
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.echantillons
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.transparent_max_bounces = 16
    sc.render.resolution_x = a.largeur
    sc.render.resolution_y = round(a.largeur * ratio)
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    dossier = Path(a.dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    seulement = {s for s in a.seulement.split(",") if s}
    faits = []

    def voulu(nom):
        return not seulement or nom[:-4] in seulement

    for vue in VUES:
        nom = nom_planche(vue, "repos", "ossature")
        if voulu(nom):
            visibilite(sc, {"OSS_apose", "REF_silhouette"})
            sc.camera = bpy.data.objects[f"REF_camera_{vue}"]
            cal = Calque2D(sc, sc.camera)
            titre(cal, ["Comparaison — silhouette 1,60 m (gauche), ossature nue de Dummy 13 (droite)",
                        f"A-pose des deux côtés : bras {fr(A['pose_angles'][0], 1)}°, avant-bras "
                        f"{fr(A['pose_angles'][1], 1)}° mesurés sur la silhouette"])
            rendre(sc, dossier, nom, faits, vue)
            cal.vider()
    for vue in VUES:
        nom = nom_planche(vue, "repos", "superposition")
        if voulu(nom):
            visibilite(sc, {"OSS_apose", "REF_silhouette_calque"})
            sc.camera = bpy.data.objects[f"REF_camera_calque_{vue}"]
            cal = annoter_superposition(sc, sc.camera, A, vue)
            rendre(sc, dossier, nom, faits, vue)
            cal.vider()
    nom = "planche-ensemble-leviers.png"   # docs/PUBLIER.md §3 : plusieurs états côte à côte
    if voulu(nom):
        visibilite(sc, {"TRI_1", "TRI_2", "TRI_3"})
        cam = bpy.data.objects[A["triptyque"]["camera"]["objet"]]
        sc.camera = cam
        sc.render.resolution_x, sc.render.resolution_y = A["triptyque"]["camera"]["resolution"]
        cal = annoter_triptyque(sc, cam, A)
        rendre(sc, dossier, nom, faits, "face")
        cal.vider()
        sc.render.resolution_x, sc.render.resolution_y = a.largeur, round(a.largeur * ratio)
    (dossier / "rendu.json").write_text(json.dumps({"echantillons": a.echantillons, "planches": faits},
                                                   indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":  # importable par les scripts du coude (FR3DV2-4)
    main()
