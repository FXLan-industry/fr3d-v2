"""Les jambes C1 / C2 / C3 (+ orteils C4, étape 6) montées sur l'ossature de Dummy 13 (FR3DV2-4, étape 5, PR B) —
commun à toutes les scènes.

Ce qui change dans l'ossature (fr3d/articulations/jambe.py) :
- la pièce de hanche (`D13_hip.*`), le clip de genou (`D13_knee.*`) et la pièce de cheville (`D13_ankle.*`) de
  Dummy 13 ne sont plus montés : C1, C2 et C3 les remplacent ;
- la barre de bassin perd ses deux billes latérales (plan local x = ±COUPE_BASSIN_X) ;
- la cuisse et le tibia de Dummy 13 sont coupés à leurs deux bouts (plans locaux, plages vides de sommets), après
  leur étirement (l'objet coupé est déjà étiré : on ne l'étire pas une seconde fois) ;
- les pièces des modules C1, C2, C3 et C4 (Python) sont posées à leur place.

Chaque pièce porte un NIVEAU de jambe : `fixe` (bassin), `femur`, `tibia`, `talus`, `pied`, `orteils`. `matrices_jambe`
donne la matrice monde de chaque niveau pour une pose (chaîne : hanche -> genou -> talo-crurale -> sous-talienne ->
métatarso-phalangienne).
"""
from __future__ import annotations

import math

import numpy as np
from mathutils import Matrix, Vector

from fr3d.articulations import c1_hanche as C1
from fr3d.articulations import c2_genou as C2
from fr3d.articulations import c3_cheville as C3
from fr3d.articulations import c4_orteils as C4
from fr3d.articulations import jambe as J
from fr3d.blender import exploration_dummy13 as ex
from fr3d.exploration import dummy13 as d13

COTES = ("L", "R")
RETIRES = ("D13_hip.", "D13_knee.", "D13_ankle.")
NIVEAUX = ("fixe", "femur", "tibia", "talus", "pied", "orteils")
MODULES = (C1, C2, C3, C4)
DEJA_ETIRES = ("dummy13/frame-thigh-2x", "dummy13/frame-shin-2x")
COUPEES = ("dummy13/frame-hips",) + DEJA_ETIRES
NIVEAU_D13 = {"D13_thigh.": "femur", "D13_shin.": "tibia"}


def retire(nom: str) -> bool:
    return nom.startswith(RETIRES)


def niveau_d13(nom: str) -> str:
    for k, v in NIVEAU_D13.items():
        if nom.startswith(k):
            return v
    return "fixe"


def preparer_coupes(gabarits) -> tuple[dict, dict]:
    """Bassin sans ses billes, cuisse et tibia coupés à leurs deux bouts. Renvoie ({clé: objet}, informations)."""
    from fr3d.blender import scene_epaule_poignet as sep
    P = {p.instance: p for p in d13.placements()}
    info = {}
    # bassin : deux plans en x (on garde |x| < COUPE_BASSIN_X)
    b1 = sep.couper(gabarits["dummy13/frame-hips"], J.COUPE_BASSIN_X, -1.0, 0.02, axe=0)
    b2 = sep.couper(b1["objet"], -J.COUPE_BASSIN_X, +1.0, 0.02, axe=0)
    import bpy
    bpy.data.objects.remove(b1["objet"], do_unlink=True)
    info["bassin"] = {k: v for k, v in b2.items() if k != "objet"}
    objets = {"dummy13/frame-hips": b2["objet"]}
    for cle, inst, coupes in (("dummy13/frame-thigh-2x", "D13_thigh.L", (("bas", +1.0), ("haut", -1.0))),
                              ("dummy13/frame-shin-2x", "D13_shin.L", (("haut", -1.0), ("bas", +1.0)))):
        etir = P[inst].etir
        plans = J.COUPE_CUISSE if "thigh" in cle else J.COUPE_TIBIA
        co = ex.etirer_np(ex.coords_locales(gabarits[cle]), etir)
        o, avant = gabarits[cle], None
        infos = {}
        for bout, garder in coupes:
            y = d13.etirer_y(plans[bout], etir)
            r = sep.couper(o, y, garder, 0.02, co if avant is None else None)
            if avant is not None:
                bpy.data.objects.remove(avant, do_unlink=True)
            avant = o = r["objet"]
            infos[bout] = {**{k: v for k, v in r.items() if k != "objet"}, "plan_y_origine": plans[bout],
                           "note": "plan en coordonnées étirées"}
        objets[cle] = o
        info["cuisse" if "thigh" in cle else "tibia"] = infos
    return objets, info


def pieces_modules() -> list:
    """[(pièce, niveau de jambe, côté, groupe)] des modules C1, C2, C3, C4 ; groupe « bassin » pour les pièces de C1 fixées
    au bassin, « jambes » pour le reste."""
    out = []
    for mod in MODULES:
        for c in COTES:
            for p in mod.pieces(c):
                os_ = p.os.split("_os_")[1].split(".")[0]
                niveau = os_ if os_ in NIVEAUX else "fixe"
                out.append((p, niveau, c, "bassin" if niveau == "fixe" else "jambes", mod))
    return out


_OS = {}


def os_de(nom: str) -> str | None:
    """L'os d'une pièce de jambe (module C1 / C2 / C3, ou membrure de Dummy 13 qui le porte), sinon None. Deux pièces
    du même os peuvent se recouvrir (un fût entre dans son moignon) : ce n'est pas un contact."""
    base = nom.split("~")[0]
    if base.startswith("D13_thigh."):
        return f"FR2_os_femur{base[-2:]}"
    if base.startswith("D13_shin."):
        return f"FR2_os_tibia{base[-2:]}"
    d13_os = {"D13_hips": "FR2_os_bassin", "D13_chest": "FR2_os_thorax", "D13_head": "FR2_os_tete"}
    if base in d13_os:
        return d13_os[base]
    if not _OS:
        from fr3d.articulations import a1_lombaire as A1
        from fr3d.articulations import a4_cou as A4
        _OS.update({p.nom: p.os for p, *_ in pieces_modules()})
        _OS.update({p.nom: p.os for p in A1.pieces() + A4.pieces()})   # la chaîne du tronc (étape 4)
    return _OS.get(base)


def rot4(centre, axe, angle_deg) -> np.ndarray:
    O = Vector(centre)
    M = Matrix.Translation(O) @ Matrix.Rotation(math.radians(angle_deg), 4, Vector(axe)) @ Matrix.Translation(-O)
    return np.array(M)


def _axe(mod, nom, c):
    return [m for m in mod.MOUVEMENTS if m.nom == nom][0].axe(c)


def matrices_jambe(c: str, pose: dict | None) -> dict:
    """pose : {"hanche": [(mouvement, angle), ...], "genou": angle de flexion, "cheville": [(mouvement, angle)],
    "sous_talienne": [(mouvement, angle)], "orteils": [(mouvement, angle)]} -> matrice monde par niveau de la jambe
    du côté c."""
    pose = pose or {}
    I = np.eye(4)
    Th = I
    for mv, a in pose.get("hanche", ()):
        Th = Th @ rot4(C1.centre(c), _axe(C1, mv, c), a)
    g = pose.get("genou", 0.0)
    Tg = rot4(C2.centre(c), _axe(C2, "flexion" if g >= 0 else "extension", c), abs(g))
    Tc = I
    for mv, a in pose.get("cheville", ()):
        Tc = Tc @ rot4(C3.centre(c), _axe(C3, mv, c), a)
    Ts = I
    for mv, a in pose.get("sous_talienne", ()):
        Ts = Ts @ rot4(C3.centre_sous_talien(c), _axe(C3, mv, c), a)
    M = {"fixe": I, "femur": Th}
    M["tibia"] = M["femur"] @ Tg
    M["talus"] = M["tibia"] @ Tc
    To = I
    for mv, a in pose.get("orteils", ()):
        To = To @ rot4(C4.centre(c), _axe(C4, mv, c), a)
    M["pied"] = M["talus"] @ Ts
    M["orteils"] = M["pied"] @ To
    return M


def pose_butee(mod, mouvement: str, angle: float) -> dict:
    """La pose d'une jambe à la butée d'un mouvement, les autres articulations au repos. Position de mesure des
    rotations de hanche : genou fléchi à 90° (comme le coude pour l'épaule)."""
    if mod is C1:
        p = {"hanche": [(mouvement, angle)]}
        if mouvement.startswith("rotation"):
            p["genou"] = 90.0
        return p
    if mod is C2:
        return {"genou": angle if mouvement == "flexion" else -angle}
    if mod is C4:
        return {"orteils": [(mouvement, angle)]}
    if mouvement in ("inversion", "eversion"):
        return {"sous_talienne": [(mouvement, angle)]}
    return {"cheville": [(mouvement, angle)]}


def niveaux_mobiles(mod, mouvement: str) -> tuple[str, ...]:
    """Les niveaux qu'un mouvement fait tourner."""
    if mod is C1:
        return ("femur", "tibia", "talus", "pied", "orteils")
    if mod is C2:
        return ("tibia", "talus", "pied", "orteils")
    if mod is C4:
        return ("orteils",)
    return ("pied", "orteils") if mouvement in ("inversion", "eversion") else ("talus", "pied", "orteils")


def niveau_fixe_liaison(mod, mouvement: str) -> str:
    """Le niveau qui porte la liaison (et sa butée) côté fixe : ses pièces du module sont exclues de la distance au
    corps (la butée est nommée à part, `butee_contact`)."""
    if mod is C1:
        return "fixe"
    if mod is C2:
        return "femur"
    if mod is C4:
        return "pied"
    return "talus" if mouvement in ("inversion", "eversion") else "tibia"


def sommets_silhouette_pied(pts, x0: float, demi: float = 6.0, z_max: float = 4.0) -> dict:
    """Le pied de la silhouette (côté de x0) : talon (y max) et bout des orteils (y min), sous z_max."""
    sel = [p for p in pts if p[2] < z_max and abs(p[0] - x0) < demi]
    ys = [p[1] for p in sel]
    return {"talon_y": max(ys), "orteils_y": min(ys), "longueur": max(ys) - min(ys), "sommets": len(sel)}
