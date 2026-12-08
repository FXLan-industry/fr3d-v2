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
5. aucun contact à fond de course (scène Blender) : main contre avant-bras, et POIGNET contre corps — la main et
   l'avant-bras (tout ce que porte le coude, côté mesuré) contre le torse, le bassin et la cuisse, SANS la
   clavicule —, distance minimale mesurée et strictement positive à chaque butée, paire la plus proche nommée et
   vérifiée (FR3DV2-4 étape 5, PR A : l'ancienne mesure « membre / corps » prenait le bras entier et la
   clavicule ; sa paire était toujours cuvette d'épaule / clavicule, à 0,5406 cm, quelle que soit la pose du
   poignet : le contrôle ne pouvait jamais passer au rouge).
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
# Ce qui est mesuré au poignet : la main et l'avant-bras du côté mesuré (niveaux de la chaîne portés par le coude)
# contre ces pièces de Dummy 13 — {c} = le côté mesuré. La clavicule n'y est pas : elle touche le bras par
# conception (cuvette d'épaule), elle masquait tout (0,5406 cm dans les six poses).
NIVEAUX_POIGNET = ("avant_bras", "radius", "carpe", "main")
NIVEAUX_MAIN = ("carpe", "main")   # la main seule : ce que la flexion et les inclinaisons du poignet déplacent
CIBLES_POIGNET = {
    "torse": ("D13_chest",),
    "bassin": ("D13_hips", "D13_hip.{c}"),
    "cuisse": ("D13_thigh.{c}",),
}
# Ce qui, dans la paire la plus proche, trahirait une mesure qui n'est pas au poignet.
HORS_POIGNET = ("clavicle", "_epaule_", "upper_arm", "D13_shoulder")
# La main : celle de Dummy 13 (avant), ou B5 (FR3DV2-4 étape 8, PR B : remontée dans les scènes vivantes).
MAIN = ("D13_hand.", "FR2_sq_main_")


def cibles_poignet(c: str) -> dict[str, tuple[str, ...]]:
    """Les pièces de chaque cible, côté c. Depuis l'étape 5 (PR B, commit 1), le tronc est la chaîne actuelle : la
    poitrine de Dummy 13 et la colonne A1 (la taille et l'abdomen de Dummy 13 ne sont plus montés) ; les pièces de
    A1 portées par l'os bassin sont du bassin."""
    from fr3d.articulations import a1_lombaire as A1
    from fr3d.articulations import c1_hanche as C1
    from fr3d.articulations import c2_genou as C2
    out = {k: [n.format(c=c) for n in v] for k, v in CIBLES_POIGNET.items()}
    for p in A1.pieces():
        out["bassin" if p.os == "FR2_os_bassin" else "torse"].append(p.nom)
    # la hanche C1 (étape 5, PR B) : ses pièces fixées au bassin sont du bassin ; la coque et le fût du fémur, et la
    # chape du genou C2 (os fémur), sont de la cuisse
    for mod in (C1, C2):
        for p in mod.pieces(c):
            if p.os == "FR2_os_bassin":
                out["bassin"].append(p.nom)
            elif p.os == f"FR2_os_femur.{c}":
                out["cuisse"].append(p.nom)
    return {k: tuple(sorted(v)) for k, v in out.items()}


def controle_poignet_corps(r: dict, c: str) -> list[str]:
    """La mesure poignet / corps d'une pose : présente, positive, et sa paire est bien (main ou avant-bras) /
    (torse, bassin ou cuisse) — sinon ce n'est pas une mesure du poignet."""
    d = r.get("distances_cm", {}).get("poignet_corps")
    paire = r.get("paires_les_plus_proches", {}).get("poignet_corps")
    if d is None or paire is None:
        return ["mesure poignet / corps absente (main et avant-bras contre torse, bassin, cuisse)"]
    out = []
    if d <= 0.0:
        out.append(f"contact poignet / corps à la butée ({paire})")
    a, _, b = paire.partition(" / ")
    cibles = {n for v in cibles_poignet(c).values() for n in v}
    if any(h in a for h in HORS_POIGNET) or not (a.startswith(MAIN + ("D13_forearm.", "FR2_sq_poignet_",
                                                                      "FR2_sq_coude_")) and a.endswith(f".{c}")):
        out.append(f"paire la plus proche {paire!r} : {a!r} n'est ni la main ni l'avant-bras du côté {c}")
    if b not in cibles:
        out.append(f"paire la plus proche {paire!r} : {b!r} n'est ni le torse, ni le bassin, ni la cuisse "
                   f"(clavicule exclue)")
    par = r.get("poignet_corps_par_cible", {})
    manque = sorted(set(CIBLES_POIGNET) - set(par))
    if manque:
        out.append(f"distances par cible absentes : {manque}")
    for k, v in sorted(par.items()):
        if v["cm"] is None or v["cm"] <= 0.0:
            out.append(f"contact poignet / {k} ({v['paire']})")
    if par and not manque and abs(min(v["cm"] for v in par.values()) - d) > 1e-6:
        out.append(f"poignet / corps {d} cm != minimum des cibles {min(v['cm'] for v in par.values())} cm")
    # la main seule : présente, positive, paire main / (torse, bassin, cuisse)
    dm = r.get("distances_cm", {}).get("main_corps")
    pm = r.get("paires_les_plus_proches", {}).get("main_corps")
    if dm is None or pm is None:
        out.append("mesure main / corps absente (la main seule contre torse, bassin, cuisse)")
    else:
        a, _, b = pm.partition(" / ")
        if not (a.startswith(MAIN + ("FR2_sq_poignet_",)) and a.endswith(f".{c}")) or b not in cibles:
            out.append(f"paire main / corps {pm!r} : attendu main du côté {c} / torse, bassin ou cuisse")
        if dm < d - 1e-6:
            out.append(f"main / corps {dm} cm < poignet / corps {d} cm : la main fait partie du poignet")
    return out


def controle_scene(scene: dict, butees: dict) -> list[str]:
    out = []
    for c in ("L", "R"):
        for mv, r in sorted(scene[c].items()):
            for cible, d in sorted(r["distances_cm"].items()):
                if d is None or d <= 0.0:
                    out.append(f"{c} {mv} : contact {cible} à la butée ({d})")
            out += [f"{c} {mv} : {e}" for e in controle_poignet_corps(r, c)]
            if abs(r["butee_deg"] - butees[c][mv]) > 0.05:
                out.append(f"{c} {mv} : scène posée à {r['butee_deg']}° au lieu de la butée mesurée {butees[c][mv]}°")
    return out
