"""Contrôles de la jambe : hanche C1, genou C2, cheville C3 (FR3DV2-4, étape 5, PR B) — un par exigence.

Sur les modules (Python) et sur l'artefact de la scène (fr3d/articulations/mesures_c1_c3.json, écrit par
fr3d/blender/scene_jambes.py, ossature entière). Chaque contrôle a un test qui échoue sans le correctif
(tests/test_jambe.py).

1. amplitudes : chaque butée mesurée à la cible ou au-delà de moins de TOLERANCE_BUTEE_DEG ; l'adduction (sans
   cible) posée AVANT le premier contact avec l'autre jambe au repos, à moins de MARGE_CONTACT_DEG ;
2. aucun contact os contre os à aucun fond de course : distance minimale strictement positive, paire nommée, scène posée
   aux butées mesurées, aucun contact entre pièces d'os différents ;
3. genou : axe 2 à 3 mm derrière la ligne hanche–cheville (distance signée) ; valgus mesuré sur l'axe = 0 ;
4. profondeur : genou et cheville après construction, écart résiduel à la silhouette ;
5. dégagement par butée (FR3DV2-24) : clé stable, cm et fraction de H, paire du maillage, pose ;
6. poses fonctionnelles : aucun contact, distances positives.
"""
from __future__ import annotations

ARTEFACT = "fr3d/articulations/mesures_c1_c3.json"
H = 160.0
TOLERANCE_BUTEE_DEG = 5.0
MARGE_CONTACT_DEG = 5.0      # une butée posée avant le contact n'en est pas plus loin que ça (sinon elle bride pour rien)
TOLERANCE_POSE_DEG = 0.05
RECUL_GENOU_MIN_CM, RECUL_GENOU_MAX_CM = 0.2, 0.3
MODULES = ("C1_hanche", "C2_genou", "C3_cheville")
CHAMPS_DEGAGEMENT = ("butee_deg", "cm", "H", "paire", "cible", "pose", "segment_cm", "segment_H", "segment_paire",
                     "bras")


def modules():
    """Les modules montés dans la jambe de TOUTES les scènes : C1, C2, C3, et C4 depuis l'étape 6 (ses pièces sont
    dans l'ossature ; ses contrôles sont dans fr3d.checks.orteils, son artefact mesures_c4.json)."""
    from fr3d.articulations import c1_hanche, c2_genou, c3_cheville, c4_orteils
    return {"C1_hanche": c1_hanche, "C2_genou": c2_genou, "C3_cheville": c3_cheville, "C4_orteils": c4_orteils}


def parametres_jambes() -> dict:
    """Ce que l'artefact consigne pour savoir s'il est périmé : paramètres de C1, C2, C3, C4 et repères de la jambe.
    Sans B5 : c'est le bloc `jambes` des scènes de colonne et d'épaule, et l'empreinte de B5 n'existe qu'à la racine
    de `parametres` (une seule fois, FR3DV2-31)."""
    from fr3d.articulations import jambe as J
    from fr3d.checks.epaule import parametres_de
    out = {k: parametres_de(m) for k, m in modules().items()}
    from fr3d.articulations import c4_orteils as C4
    out["jambe"] = {"recul_axe_genou_cm": J.RECUL_AXE_GENOU_CM, "y_cheville_cm": J.Y_CHEVILLE_SILHOUETTE_CM,
                    "inclinaison_pied_repos_deg": C4.INCLINAISON_PIED_REPOS_DEG,
                    "coupes": {"cuisse": J.COUPE_CUISSE, "tibia": J.COUPE_TIBIA, "bassin_x": J.COUPE_BASSIN_X}}
    return out


def parametres_scene() -> dict:
    """Le bloc `parametres` de mesures_c1_c3.json (scene_jambes.py) et de mesures_c4.json (scene_orteils.py) : les
    jambes, et l'empreinte des paramètres de B5 — les deux scènes le montent par scene_colonne_cou.elements_b5
    (FR3DV2-31 : un artefact qui monte B5 dit avec quels paramètres de B5 il a été calculé)."""
    from fr3d.checks.empreinte_b5 import empreinte_b5
    return {**parametres_jambes(), "B5": empreinte_b5()}


def cm_h(v) -> str:
    return "contact" if v is None or v <= 0 else f"{v:.2f} cm ({v / H:.4f} H)"


# --------------------------------------------------------------------------------- 1
def controle_amplitudes(cle: str, butees: dict, cibles: dict, premieres: dict | None = None) -> list[str]:
    """`butees` : {mouvement: butée mesurée} ; `cibles` : {mouvement: cible ou None (« à mesurer »)} ;
    `premieres` : {mouvement: première collision du membre avec le corps, scène}."""
    out = []
    for mv, b in sorted(butees.items()):
        cible = cibles.get(mv)
        if b is None:
            out.append(f"{cle} {mv} : aucune butée (pas de butée propre)")
            continue
        if cible is None:
            col = (premieres or {}).get(mv)
            if col is None:
                out.append(f"{cle} {mv} : à mesurer, mais la scène ne donne pas le premier contact (protocole)")
            elif not col - MARGE_CONTACT_DEG <= b < col:
                out.append(f"{cle} {mv} : butée {b}° hors de [contact − {MARGE_CONTACT_DEG}° ; contact [ "
                           f"(premier contact avec le corps à {col}°)")
            continue
        if b < cible:
            out.append(f"{cle} {mv} : butée mesurée {b}° < amplitude visée {cible}°")
        elif b > cible + TOLERANCE_BUTEE_DEG:
            out.append(f"{cle} {mv} : butée mesurée {b}° > visée + {TOLERANCE_BUTEE_DEG}°")
    return out


# --------------------------------------------------------------------------------- 2
def controle_scene(resultats: dict, butees_module: dict) -> list[str]:
    """`resultats` : section « butees » de l'artefact ; `butees_module` : {module: {côté: {mouvement: butée}}}."""
    out = []
    for cle in MODULES:
        for c in ("L", "R"):
            for mv, r in sorted(resultats[cle][c].items()):
                d, paire = r.get("distance_cm"), r.get("paire")
                if d is None or d <= 0.0:
                    out.append(f"{cle} {c} {mv} : contact os contre os à la butée ({paire})")
                if r.get("segment_cm") is None or r["segment_cm"] <= 0.0:
                    out.append(f"{cle} {c} {mv} : contact du segment à la butée ({r.get('segment_paire')})")
                if not paire or " / " not in paire:
                    out.append(f"{cle} {c} {mv} : paire la plus proche non nommée")
                if r.get("contacts_inattendus"):
                    out.append(f"{cle} {c} {mv} : contacts {r['contacts_inattendus']}")
                bm = butees_module[cle][c][mv]
                if r.get("butee_deg") is None or abs(r["butee_deg"] - bm) > TOLERANCE_POSE_DEG:
                    out.append(f"{cle} {c} {mv} : scène posée à {r.get('butee_deg')}° au lieu de la butée mesurée {bm}°")
                col = r.get("premiere_collision_corps_deg")
                if col is not None and col <= r["butee_deg"]:
                    out.append(f"{cle} {c} {mv} : le membre touche le corps à {col}°, avant la butée {r['butee_deg']}°")
                if not r.get("butee_contact"):
                    out.append(f"{cle} {c} {mv} : surface de butée non relevée")
    return out


def controle_symetrie(butees_module: dict) -> list[str]:
    return [f"{cle} {mv} : G {g}° != D {butees_module[cle]['R'][mv]}°" for cle in MODULES
            for mv, g in sorted(butees_module[cle]["L"].items()) if abs(g - butees_module[cle]["R"][mv]) > 0.2]


# --------------------------------------------------------------------------------- 3 et 4
def controle_genou(distance_signee_cm: float, valgus: dict) -> list[str]:
    out = []
    if not RECUL_GENOU_MIN_CM <= distance_signee_cm <= RECUL_GENOU_MAX_CM:
        out.append(f"axe du genou à {distance_signee_cm:+.4f} cm de la ligne hanche–cheville (attendu "
                   f"{RECUL_GENOU_MIN_CM} à {RECUL_GENOU_MAX_CM} cm derrière)")
    for k, v in sorted(valgus.items()):
        if abs(v) > 1e-6:
            out.append(f"valgus sur l'axe de la charnière : {k} = {v}° (une charnière n'en a pas)")
    return out


def profondeurs(genou_y: float, cheville_y: float, sil: dict) -> dict:
    """Écarts résiduels en profondeur après construction (cm, ossature − silhouette, côté gauche)."""
    g, ch = sil["genou_xyz"][1], sil["cheville_xyz"][1]
    return {"genou": {"ossature": genou_y, "silhouette": g, "ecart": genou_y - g},
            "cheville": {"ossature": cheville_y, "silhouette": ch, "ecart": cheville_y - ch}}


def controle_profondeurs(p: dict, recul_cm: float) -> list[str]:
    """Le genou est à la silhouette + le recul voulu (2 à 3 mm, à 0,01 cm près) ; la cheville à la silhouette."""
    out = []
    if abs(p["cheville"]["ecart"]) > 0.01:
        out.append(f"cheville : écart résiduel {p['cheville']['ecart']:+.4f} cm (ossature {p['cheville']['ossature']:.2f}, "
                   f"silhouette {p['cheville']['silhouette']:.2f})")
    if abs(p["genou"]["ecart"] - recul_cm) > 0.01:
        out.append(f"genou : écart résiduel {p['genou']['ecart']:+.4f} cm, attendu le recul de l'axe {recul_cm:+.2f} cm "
                   f"(ossature {p['genou']['ossature']:.2f}, silhouette {p['genou']['silhouette']:.2f})")
    return out


def controle_pied(reperes: dict, rayon_barre: float) -> list[str]:
    """Les barres du pied de C3 restent dans le pied de la silhouette (talon, bout des orteils), mesuré dans la scène."""
    out = []
    for c, r in sorted(reperes.items()):
        s, p = r["pied_silhouette"], r["pied_c3"]
        if p["talon_y"] + rayon_barre > s["talon_y"]:
            out.append(f"{c} : talon de C3 (y {p['talon_y']:.2f} + {rayon_barre}) derrière le talon de la silhouette "
                       f"({s['talon_y']:.2f})")
        if not s["orteils_y"] < p["tete_metatarsiens_y"] < p["talon_y"]:
            out.append(f"{c} : tête des métatarsiens de C3 (y {p['tete_metatarsiens_y']:.2f}) hors du pied de la silhouette")
    return out


# --------------------------------------------------------------------------------- 5
def degagement(resultats: dict, h: float = H, modules: tuple = MODULES) -> dict:
    """Section `degagement` de l'artefact, lisible par un balayage d'enveloppe (FR3DV2-24) : clé
    `<code>_<module>` / côté / mouvement -> butée, distance (cm et fraction de H), paire du maillage, cible, pose.
    `modules` : ("C4_orteils",) pour mesures_c4.json (étape 6), même structure."""
    out = {}
    for cle in modules:
        out[cle] = {}
        for c in ("L", "R"):
            out[cle][c] = {}
            for mv, r in sorted(resultats[cle][c].items()):
                d, s = r["distance_cm"], r.get("segment_cm")
                b = r.get("bras")
                out[cle][c][mv] = {"butee_deg": r["butee_deg"], "cm": d, "H": None if d is None else round(d / h, 5),
                                   "paire": r["paire"], "cible": r.get("cible"), "pose": r["pose"],
                                   "segment_cm": s, "segment_H": None if s is None else round(s / h, 5),
                                   "segment_paire": r.get("segment_paire"),
                                   "bras": None if not b else {"abduction_epaule_deg": b["abduction_epaule_posee_deg"]}}
    return out


def controle_degagement(deg: dict, attendus: dict) -> list[str]:
    """`attendus` : {module: [mouvements]} — chaque butée a son entrée, complète et cohérente."""
    out = []
    for cle, mvts in sorted(attendus.items()):
        for c in ("L", "R"):
            for mv in mvts:
                e = deg.get(cle, {}).get(c, {}).get(mv)
                if e is None:
                    out.append(f"dégagement {cle} {c} {mv} absent")
                    continue
                manque = [k for k in CHAMPS_DEGAGEMENT if k not in e]
                if manque:
                    out.append(f"dégagement {cle} {c} {mv} : champs absents {manque}")
                    continue
                if e["cm"] is None or e["cm"] <= 0:
                    out.append(f"dégagement {cle} {c} {mv} : {e['cm']} cm")
                elif abs(e["H"] - e["cm"] / H) > 1e-4:
                    out.append(f"dégagement {cle} {c} {mv} : fraction de H {e['H']} != {e['cm']} / {H}")
                for k in ("paire", "segment_paire"):
                    a, _, b = (e[k] or "").partition(" / ")
                    if not a or not b or not (a.startswith(("FR2_", "D13_")) and b.startswith(("FR2_", "D13_"))):
                        out.append(f"dégagement {cle} {c} {mv} : {k} {e[k]!r} — pas deux pièces du maillage")
                if e["segment_cm"] is None or e["segment_cm"] <= 0:
                    out.append(f"dégagement {cle} {c} {mv} : segment {e['segment_cm']} cm")
                elif abs(e["segment_H"] - e["segment_cm"] / H) > 1e-4:
                    out.append(f"dégagement {cle} {c} {mv} : fraction de H du segment {e['segment_H']}")
    return out


# --------------------------------------------------------------------------------- 6
def controle_poses(poses: dict) -> list[str]:
    out = []
    for nom in ("assise", "genoux", "fente"):
        r = poses.get(nom)
        if r is None:
            out.append(f"pose {nom} absente")
            continue
        if r["contacts_inattendus"]:
            out.append(f"pose {nom} : contacts {r['contacts_inattendus']}")
        for c, pj in sorted(r["par_jambe"].items()):
            if pj["distance_cm"] is None or pj["distance_cm"] <= 0:
                out.append(f"pose {nom} {c} : contact ({pj['paire']})")
    return out
