"""Contrôles du poignet B4 et de la prono-supination (FR3DV2-4, étape 3) — un par exigence, mesurés.

1. croisillon à deux degrés de liberté : croisillon + main contre le radius, seule la rotation autour de v
   est libre ; main contre croisillon, seule la rotation autour de w est libre ; tout le reste (bascules,
   translations) bloqué au jeu près ;
2. butées propres (flexion, extension, inclinaisons, pronation, supination) : mesurées, à l'amplitude visée
   ou au-delà de moins de 5° (même règle que l'épaule) ;
3. jeux de fonctionnement mesurés le long des mouvements : tourillons / alésages des joues (radial),
   moyeux / joues (axial), tourillon / manchon et collerettes / manchon (prono-supination) : jamais nuls,
   constants à la flèche de corde près pour les jeux radiaux ;
4. le coude B3 reste une charnière à UN degré de liberté, prono-supination comprise : (a) la
   prono-supination n'entraîne aucun os de B3 ; (b) angle de port mesuré sur les fûts de B3 : 15° ± 0,5° ;
   (c) le tenon de B3, solidaire des pièces de B4 portées par l'avant-bras, n'a que la rotation autour de
   l'axe de la charnière (bascules, dont la rotation autour de l'axe de l'avant-bras, et translations
   bloquées) ; (d) aucune pièce de B4 ne touche une pièce de l'humérus sur toute la flexion du coude : la
   butée de B3 reste la sienne ;
5. aucun contact à fond de course (scène Blender) : main contre avant-bras, et membre contre corps,
   distance minimale mesurée et strictement positive à chaque butée.
"""
from __future__ import annotations

from fr3d.checks import coude as cc
from fr3d.checks.coude import degres_de_liberte
from fr3d.checks.collisions import collision
from fr3d.checks.distances import distance_min
from fr3d.conventions import nom_os, nom_piece
from fr3d.mesh.primitives import fleche_corde

ROTATION_LIBRE = "rotation autour de l'axe"


def _piece(module, cote, nom):
    cible = nom_piece("sq", module.FICHE.slug, nom, cote)
    for p in module.pieces(cote):
        if p.nom == cible:
            return p
    raise KeyError(cible)


def _os(module, cote, *noms):
    cibles = {nom_os(n, cote) for n in noms}
    return [p.maillage for p in module.pieces(cote) if p.os in cibles]


def _axes(module, cote):
    r = module.repere_gauche()
    if cote == "L":
        return r["u"], r["v"], r["w"]
    m = lambda a: (a[0], -a[1], -a[2])  # noqa: E731  miroir d'un vecteur axial
    return m(r["u"]), m(r["v"]), m(r["w"])


# --------------------------------------------------------------------------------- 1
def degres_de_liberte_poignet(module, cote: str) -> dict:
    u, v, w = _axes(module, cote)
    c = module.centre(cote)
    return {
        "croisillon+main / radius (axe v)": degres_de_liberte(_os(module, cote, "radius"),
                                                              _os(module, cote, "carpe", "main"), c, v),
        "main / croisillon (axe w)": degres_de_liberte(_os(module, cote, "carpe"), _os(module, cote, "main"), c, w),
    }


def controle_deux_ddl(ddl: dict) -> list[str]:
    out = []
    for etage, d in sorted(ddl.items()):
        for nom, jeu in sorted(d.items()):
            libre = jeu is None
            if nom.startswith(ROTATION_LIBRE) and not libre:
                out.append(f"{etage} : {nom} bloquée à {jeu}°")
            if not nom.startswith(ROTATION_LIBRE) and libre:
                out.append(f"{etage} : {nom} libre — plus d'un degré de liberté à cet étage")
    return out


def resume_ddl(d: dict) -> str:
    jeu = {g: max((v or 0.0) for k, v in d.items() if k.startswith(g)) for g in ("bascule", "translation")}
    return f"rotation autour de l'axe libre ; bascules bloquées à {jeu['bascule']:.2f}°, translations à {jeu['translation']:.4f} cm"


# --------------------------------------------------------------------------------- 3
def jeux(module, cote: str, butees: dict) -> dict:
    c = module.centre(cote)
    mv = {m.nom: m for m in module.MOUVEMENTS}

    def serie(piece_mobile, fixes, mouvements, ignorer_collision=False):
        ds = []
        for nom in mouvements:
            b = butees[nom]
            for t in sorted({0.0, round(b / 2, 3), round(b, 3)}):
                m = piece_mobile.tourne(mv[nom].axe(cote), t, c)
                ds.append(min(distance_min(m, f, borne=0.6)[0] for f in fixes))
        return {"min_cm": round(min(ds), 5), "max_cm": round(max(ds), 5)}
    P = lambda n: _piece(module, cote, n).maillage  # noqa: E731
    return {
        "tourillons_v / joues du radius (radial)": serie(P("axe_v"), [P("joue_radiale"), P("joue_cubitale")], ("flexion", "extension")),
        "moyeu_v / joues du radius (axial)": serie(P("bloc_v"), [P("joue_radiale"), P("joue_cubitale")], ("flexion", "extension")),
        "tourillons_w / joues de la main (radial)": serie(P("axe_w"), [P("joue_palmaire"), P("joue_dorsale")],
                                                          ("inclinaison_radiale", "inclinaison_cubitale")),
        "moyeu_w / joues de la main (axial)": serie(P("bloc_w"), [P("joue_palmaire"), P("joue_dorsale")],
                                                    ("inclinaison_radiale", "inclinaison_cubitale")),
        "tourillon / manchon (radial)": serie(P("manchon"), [P("tourillon")], ("pronation", "supination")),
        "collerettes / manchon (axial)": serie(P("manchon"), [P("collerette_haute"), P("collerette_basse")],
                                               ("pronation", "supination")),
    }


def tolerance_constance(module) -> float:
    p = module.PARAMS
    return 2 * (fleche_corde(p.rayon_axe + p.jeu_radial, p.segments) + fleche_corde(p.rayon_tourillon + p.jeu_radial, p.segments)) + 1e-4


def controle_jeux(j: dict, tolerance: float) -> list[str]:
    out = []
    for nom, v in sorted(j.items()):
        if not v["min_cm"] > 1e-4:
            out.append(f"{nom} : jeu nul ({v['min_cm']} cm)")
        if "(radial)" in nom and v["max_cm"] - v["min_cm"] > tolerance:
            out.append(f"{nom} : jeu non constant {v['min_cm']}..{v['max_cm']} cm (tolérance {tolerance:.4f})")
    return out


# --------------------------------------------------------------------------------- 4
def b3_intact(b3, b4, cote: str, butee_flexion_b3: float, pas_deg: float = 15.0) -> dict:
    """Le coude B3 avec les pièces de B4 montées."""
    os_b3 = {nom_os(b3.FICHE.os_fixe, cote), nom_os(b3.FICHE.os_mobile, cote)}
    entraine = sorted({n for m in b4.MOUVEMENTS if m.nom in ("pronation", "supination") for n in m.os_mobiles})
    pivote_b3 = sorted(nom_os(n, cote) for n in entraine if nom_os(n, cote) in os_b3)
    ap = cc.angle_de_port(b3, cote)
    u, _, _ = _axes(b4, cote)
    flex = [m for m in b3.MOUVEMENTS if m.nom == "flexion"][0].axe(cote)
    hum = [cc._piece(b3, cote, n).maillage for n in ("axe", "joue_laterale", "joue_mediale")]
    porte = [cc._piece(b3, cote, "tenon").maillage] + _os(b4, cote, b4.FICHE.os_fixe)
    ddl = degres_de_liberte(hum, porte, b3.centre(cote), flex, cc.POSE_TEST_DEG)
    # rotation autour de l'axe de l'avant-bras, au coude : doit être bloquée (sinon le coude pivote)
    ddl_f = degres_de_liberte(hum, [cc._piece(b3, cote, "tenon").maillage], b3.centre(cote), u, 0.0)
    pivot_f = ddl_f["rotation autour de l'axe +"], ddl_f["rotation autour de l'axe −"]
    # toute la chaîne de l'avant-bras (B3 + B4) sur la flexion du coude, contre l'humérus (B3)
    humerus = [p.maillage for p in b3.pieces(cote) if p.os == nom_os(b3.FICHE.os_fixe, cote)]
    b4_tout = [p.maillage for p in b4.pieces(cote)]
    contacts = []
    angles = [round(i * pas_deg, 3) for i in range(int(butee_flexion_b3 // pas_deg) + 1)] + [butee_flexion_b3]
    for t in sorted(set(angles)):
        if any(collision(m.tourne(flex, t, b3.centre(cote)), h) for m in b4_tout for h in humerus):
            contacts.append(t)
    return {"os_b3_entraines_par_la_prono_supination": pivote_b3, "angle_port_deg": ap["angle_port_deg"],
            "ddl_coude": ddl, "pivot_coude_autour_de_f": pivot_f, "contacts_b4_humerus_deg": contacts}


def controle_b3_intact(r: dict) -> list[str]:
    out = []
    if r["os_b3_entraines_par_la_prono_supination"]:
        out.append(f"la prono-supination entraîne {r['os_b3_entraines_par_la_prono_supination']} (os du coude)")
    if abs(r["angle_port_deg"] - cc.CIBLE_ANGLE_PORT_DEG) > cc.TOLERANCE_ANGLE_PORT_DEG:
        out.append(f"angle de port {r['angle_port_deg']:.3f}° hors de 15° ± 0,5°")
    for nom, jeu in sorted(r["ddl_coude"].items()):
        if nom.startswith(ROTATION_LIBRE) and jeu is not None:
            out.append(f"coude : {nom} bloquée à {jeu}°")
        if not nom.startswith(ROTATION_LIBRE) and jeu is None:
            out.append(f"coude : {nom} libre — le coude n'est plus une charnière")
    if any(j is None for j in r["pivot_coude_autour_de_f"]):
        out.append("le coude pivote autour de l'axe de l'avant-bras : la prono-supination est au coude")
    if r["contacts_b4_humerus_deg"]:
        out.append(f"pièces de B4 contre l'humérus en flexion du coude à {r['contacts_b4_humerus_deg']}°")
    return out


# --------------------------------------------------------------------------------- 5
def controle_scene(scene: dict, butees: dict) -> list[str]:
    out = []
    for c in ("L", "R"):
        for mv, r in sorted(scene[c].items()):
            for cible, d in sorted(r["distances_cm"].items()):
                if d is None or d <= 0.0:
                    out.append(f"{c} {mv} : contact {cible} à la butée ({d})")
            if abs(r["butee_deg"] - butees[c][mv]) > 0.05:
                out.append(f"{c} {mv} : scène posée à {r['butee_deg']}° au lieu de la butée mesurée {butees[c][mv]}°")
    return out
