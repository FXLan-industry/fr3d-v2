"""Contrôles de la colonne (A1) et du cou (A4) — FR3DV2-4, étape 4. Un contrôle par exigence.

Les butées sont MESURÉES rotule par rotule sur les maillages des modules (mêmes règles que
fr3d.checks.amplitudes : on tourne tout l'os du haut autour du centre de la rotule, on cherche le premier angle
où il touche l'os du bas ; pas puis dichotomie). L'amplitude d'un mouvement du tronc ou du cou est la SOMME des
butées de ses rotules. Les distances à fond de course (thorax / bassin, tête / thorax, tête / épaules) sont
mesurées dans la scène Blender (ossature entière, arbres BVH) et relues ici dans l'artefact.
"""
from __future__ import annotations

import dataclasses
import math

from fr3d.checks import amplitudes as am
from fr3d.checks.collisions import collision
from fr3d.conventions import nom_os

ARTEFACT = "fr3d/articulations/mesures_a1_a4.json"
TOLERANCE_REPERE_CM = 0.2          # comme fr3d.exploration.dummy13.TOLERANCE_REPERE_CM
TOLERANCE_HAUTEUR_CM = 0.001
PART_MAX_UNE_ROTULE = 0.5          # aucune rotule ne porte plus de la moitié d'un mouvement
TOLERANCE_SYMETRIE_DEG = 0.2
H = 160.0

_CACHE: dict = {}


def cm_h(v) -> str:
    return "contact" if v is None or v <= 0 else f"{v:.2f} cm ({v / H:.4f} H)"


def _contact(fixes, mobiles, axe, angle, centre) -> bool:
    for m in mobiles:
        mm = m.maillage.tourne(axe, angle, centre)
        for f in fixes:
            if collision(mm, f.maillage):
                return True
    return False


def butee_rotule(fixes, mobiles, axe, centre, pas: float, precision: float, angle_max: float) -> float | None:
    """Dernier angle sans contact (à `precision` près) ; None si aucun contact jusqu'à `angle_max`."""
    libre, butee, a = 0.0, None, pas
    while a <= angle_max + 1e-9:
        if _contact(fixes, mobiles, axe, a, centre):
            butee = a
            break
        libre = a
        a += pas
    if butee is None:
        return None
    while butee - libre > precision:
        mi = (libre + butee) / 2.0
        if _contact(fixes, mobiles, axe, mi, centre):
            butee = mi
        else:
            libre = mi
    return round(libre, 3)


def os_de(module, nom: str) -> str:
    return nom_os(nom)


def butees_par_rotule(module, precision: float | None = None) -> dict[str, list[float | None]]:
    """{mouvement: [butée de la rotule 1, 2, …]} (degrés), mesuré une fois par module et par précision."""
    precision = precision or module.PRECISION_AMPLITUDE_DEG
    cle = (module.__name__, precision, id(module.pieces()[0].maillage))
    if cle in _CACHE:
        return _CACHE[cle]
    pieces = module.pieces()
    out = {mv.nom: [] for mv in module.MOUVEMENTS}
    for li in module.liaisons():
        fixes = [p for p in pieces if p.os == os_de(module, li["os_bas"])]
        mobiles = [p for p in pieces if p.os == os_de(module, li["os_haut"])]
        for mv in module.MOUVEMENTS:
            out[mv.nom].append(butee_rotule(fixes, mobiles, mv.axe_gauche, li["centre"], module.PAS_AMPLITUDE_DEG,
                                            precision, module.ANGLE_MAX_DEG))
    _CACHE[cle] = out
    return out


def premiers_contacts(module, precision: float | None = None) -> dict[str, list[list[str]]]:
    """Les paires de pièces qui font chaque butée (0,2° au-delà) : la butée est-elle la surface prévue ?"""
    pieces = module.pieces()
    b = butees_par_rotule(module, precision)
    out = {mv.nom: [] for mv in module.MOUVEMENTS}
    for i, li in enumerate(module.liaisons()):
        fixes = [p for p in pieces if p.os == os_de(module, li["os_bas"])]
        mobiles = [p for p in pieces if p.os == os_de(module, li["os_haut"])]
        for mv in module.MOUVEMENTS:
            v = b[mv.nom][i]
            out[mv.nom].append(am.premier_contact(fixes, mobiles, mv.axe_gauche, v + 0.2, li["centre"]) if v is not None else [])
    return out


def amplitudes_totales(module, precision: float | None = None) -> list[am.Mesure]:
    b = butees_par_rotule(module, precision)
    out = []
    for mv in module.MOUVEMENTS:
        v = b[mv.nom]
        total = None if any(x is None for x in v) else round(math.fsum(v), 3)
        out.append(am.Mesure(mv.nom, mv.cible_deg, total, module.ANGLE_MAX_DEG * len(v)))
    return out


# ------------------------------------------------------------------------------------ exigences
def controle_plusieurs_segments(butees: dict[str, list]) -> list[str]:
    """La flexion (et chaque mouvement) se répartit : au moins deux rotules, aucune n'en porte plus de la moitié."""
    err = []
    for mv, v in butees.items():
        if len(v) < 2:
            err.append(f"{mv} : une seule rotule — une charnière, pas une colonne")
            continue
        if any(x is None for x in v):
            err.append(f"{mv} : rotule sans butée ({v})")
            continue
        tot = math.fsum(v)
        if tot <= 0 or max(v) / tot > PART_MAX_UNE_ROTULE + 1e-9:
            err.append(f"{mv} : une rotule porte {max(v):.1f}° sur {tot:.1f}° (> {PART_MAX_UNE_ROTULE:.0%})")
    return err


def controle_cibles(mesures: list[am.Mesure], tolerance_deg: float = 0.0) -> list[str]:
    """Chaque mouvement atteint sa cible (amplitude mesurée >= visée)."""
    return [f"{m.mouvement} : {m.butee_deg}° < visée {m.cible_deg}°" for m in mesures
            if m.butee_deg is None or m.butee_deg + tolerance_deg < m.cible_deg]


def controle_symetrie(mesures: list[am.Mesure]) -> list[str]:
    d = {m.mouvement: m.butee_deg for m in mesures}
    err = []
    for a, b in (("inclinaison_gauche", "inclinaison_droite"), ("rotation_gauche", "rotation_droite")):
        if d[a] is None or d[b] is None or abs(d[a] - d[b]) > TOLERANCE_SYMETRIE_DEG:
            err.append(f"{a} {d[a]}° / {b} {d[b]}° : asymétrie > {TOLERANCE_SYMETRIE_DEG}°")
    return err


def controle_contacts_prevus(contacts: dict[str, list[list[str]]]) -> list[str]:
    """Chaque butée est faite par la surface prévue : un bout de doigt sur le plateau, ou l'ergot sur un plot."""
    attendu = {"flexion": ("bout_avant", "plateau"), "extension": ("bout_arriere", "plateau"),
               "inclinaison_gauche": ("bout_gauche", "plateau"), "inclinaison_droite": ("bout_droit", "plateau"),
               "rotation_gauche": ("ergot", "plot_gauche"), "rotation_droite": ("ergot", "plot_droit")}
    err = []
    for mv, par_rotule in contacts.items():
        a, b = attendu[mv]
        for k, paires in enumerate(par_rotule, start=1):
            ok = any(f"_{a} " in f"{p.split(' / ')[0]} " and p.split(" / ")[1].endswith(f"_{b}") for p in paires)
            if not ok:
                err.append(f"{mv}, rotule {k} : butée faite par {paires or 'rien'} au lieu de {a} / {b}")
    return err


def segment_hanche_thorax(hanche_z: float, base_thorax_z: float) -> float:
    return base_thorax_z - hanche_z


def controle_segment(base_ossature_z: float, base_silhouette_z: float, hanche_z: float) -> list[str]:
    """La base du thorax de l'ossature est sur celle de la silhouette (segment hanche -> thorax)."""
    e = base_ossature_z - base_silhouette_z
    if abs(e) > TOLERANCE_REPERE_CM:
        return [f"segment hanche -> thorax : ossature {base_ossature_z - hanche_z:.4f} cm, silhouette "
                f"{base_silhouette_z - hanche_z:.4f} cm, écart {e:+.4f} cm > {TOLERANCE_REPERE_CM} cm"]
    return []


def chaine_hauteur(hanche_z: float, base_thorax_z: float, torse_z: float, sommet_z: float) -> dict:
    """Hauteur totale par segments : sol -> hanche, hanche -> base du thorax (colonne), base du thorax -> cuvette
    basse de la poitrine (équerre du thorax), poitrine -> sommet (inchangé)."""
    seg = {"sol_hanche": hanche_z, "colonne": base_thorax_z - hanche_z, "thorax_equerre": torse_z - base_thorax_z,
           "poitrine_sommet": sommet_z - torse_z}
    return {"segments_cm": seg, "hauteur_cm": math.fsum(seg.values())}


def controle_hauteur(avant: dict, apres: dict) -> list[str]:
    err = []
    for nom, c in (("avant", avant), ("après", apres)):
        if abs(c["hauteur_cm"] - H) > TOLERANCE_HAUTEUR_CM:
            err.append(f"hauteur {nom} {c['hauteur_cm']:.4f} cm != {H}")
    for k in ("sol_hanche", "poitrine_sommet"):
        if abs(avant["segments_cm"][k] - apres["segments_cm"][k]) > TOLERANCE_HAUTEUR_CM:
            err.append(f"le segment {k} a changé : seuls la colonne et l'équerre du thorax doivent absorber")
    d_col = apres["segments_cm"]["colonne"] - avant["segments_cm"]["colonne"]
    d_th = apres["segments_cm"]["thorax_equerre"] - avant["segments_cm"]["thorax_equerre"]
    if abs(d_col + d_th) > TOLERANCE_HAUTEUR_CM:
        err.append(f"colonne {d_col:+.4f} cm et thorax {d_th:+.4f} cm ne se compensent pas")
    return err


def controle_pivots_cou(centres_cou, pivots_dummy13, axe_cou_y: float) -> list[str]:
    """Les pivots du cou sont aux hauteurs de Dummy 13 (pivot de tête de la passe 1), dans le plan médian, et sur
    l'axe du cou mesuré (y) : la chaîne cou-tête est translatée vers l'avant, rien d'autre."""
    err = []
    for nom, a, b in (("pivot bas du cou", centres_cou[0], pivots_dummy13[0]),
                      ("pivot de tête", centres_cou[1], pivots_dummy13[1])):
        if abs(a[2] - b[2]) > 1e-6 or abs(a[0]) > 1e-9:
            err.append(f"{nom} : hauteur ou plan médian changés ({tuple(round(x, 4) for x in a)})")
        if abs(a[1] - axe_cou_y) > TOLERANCE_REPERE_CM:
            err.append(f"{nom} : y {a[1]:.4f} cm, axe du cou mesuré {axe_cou_y:.4f} cm, écart "
                       f"{a[1] - axe_cou_y:+.4f} cm > {TOLERANCE_REPERE_CM} cm")
    return err


def controle_regard(regard: dict) -> list[str]:
    """Regard au repos inchangé : même orientation de la tête, même hauteur (la tête n'est que translatée en y)."""
    err = []
    if regard["ecart_orientation"] > 1e-6:
        err.append(f"orientation de la tête changée ({regard['ecart_orientation']:.2e})")
    if abs(regard["ecart_hauteur_cm"]) > 1e-4:
        err.append(f"hauteur de la tête changée de {regard['ecart_hauteur_cm']:+.4f} cm")
    if abs(regard["ecart_x_cm"]) > 1e-4:
        err.append(f"tête déplacée latéralement de {regard['ecart_x_cm']:+.4f} cm")
    return err


MARGE_EPAULE_TRONC_CM = 0.42   # FR3DV2-6 (coques) : marge cumulée bras + thorax en rotation interne d'épaule


def controle_marge_epaule(ri: dict) -> list[str]:
    return [f"{c} : rotation interne {r['butee_deg']}°, membre / tronc {r['membre_tronc_cm']} cm < "
            f"{MARGE_EPAULE_TRONC_CM} cm (FR3DV2-6)" for c, r in sorted(ri.items())
            if r["membre_tronc_cm"] is None or r["membre_tronc_cm"] < MARGE_EPAULE_TRONC_CM]


def controle_scene_distances(art_poses: dict, butees_module: dict[str, list], groupes: tuple[str, ...]) -> list[str]:
    """Scène : à chaque fond de course, chaque distance demandée strictement positive, et la scène posée aux butées
    mesurées par le module (pas ailleurs)."""
    err = []
    for mv, r in sorted(art_poses.items()):
        if [round(x, 3) for x in r["butees_deg"]] != [round(x, 3) for x in butees_module[mv]]:
            err.append(f"{mv} : scène posée à {r['butees_deg']}, le module mesure {butees_module[mv]}")
        for g in groupes:
            v = r["distances_cm"].get(g)
            if v is None or v <= 0:
                err.append(f"{mv} : contact {g.replace('_', ' / ')} à fond de course ({v})")
    return err


def parametres_scene() -> dict:
    """Ce dont dépend l'artefact de scène : rotules, réglages de la colonne et du cou, jambes, et l'empreinte des
    paramètres de B5 (la scène le monte par `elements_b5` ; FR3DV2-31). Le bloc `jambes` reste celui de
    fr3d.checks.jambe.parametres_jambes, sans B5 : l'empreinte n'est écrite qu'une fois, à la racine."""
    from fr3d.articulations import a1_lombaire as A1
    from fr3d.articulations import a4_cou as A4
    from fr3d.checks.empreinte_b5 import empreinte_b5
    return {"A1": {"rotule": dataclasses.asdict(A1.ROTULE), "base_thorax": A1.HAUTEUR_BASE_THORAX_CM,
                   "y_axe": A1.PROFONDEUR_HANCHE_Y_CM, "rotules": A1.NOMBRE_ROTULES,
                   "premiere": A1.PREMIERE_ROTULE_SUR_HANCHE_CM},
            "A4": {"rotule": dataclasses.asdict(A4.ROTULE), "rotules": A4.NOMBRE_ROTULES, "axe_cou_y": A4.AXE_COU_Y_CM},
            # les jambes C1 / C2 / C3 sont dans la scène depuis l'étape 5 (PR B)
            "jambes": _parametres_jambes(),
            "B5": empreinte_b5()}


def _parametres_jambes() -> dict:
    from fr3d.checks.jambe import parametres_jambes as pj
    return pj()
