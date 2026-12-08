"""Contrôles de C4 orteils (FR3DV2-4, étape 6) — un par exigence, chacun avec un test rouge sans le correctif
(tests/test_orteils.py).

Sur le module (Python), sur la mesure du pied (fr3d/exploration/mesures_pied.json) et sur l'artefact de la scène
(fr3d/articulations/mesures_c4.json, écrit par fr3d/blender/scene_orteils.py, ossature entière) :

1. tête des métatarsiens : la décision rejouée depuis les profils de coupe (protocole commité avant la mesure) ; le
   paramètre de C3 suit la décision ; « non mesurable » -> le mot « mesuré » n'est écrit nulle part pour la tête ;
2. amplitudes : extension à la cible 60° avec ~1° de marge, butée de flexion EXPLICITE à 0° (au jeu près) ;
3. aucun contact os contre os à la butée, paire nommée, butée sur une surface dédiée ;
4. plan du sol : rien sous z = 0 — au repos, à chaque butée, dans chaque pose ;
5. poses d'acceptation : angles d'une source citée, chaque articulation sous sa butée, aucun contact, ce qui touche
   le sol nommé ;
6. dégagement par butée (FR3DV2-24), le sol dans une clé à part.
"""
from __future__ import annotations

import re

ARTEFACT = "fr3d/articulations/mesures_c4.json"
H = 160.0
MODULE = "C4_orteils"
MARGE_EXTENSION_MAX_DEG = 2.0
TOLERANCE_POSE_DEG = 0.05

SOURCE_MARCHE = ("Umnov V.V., Zharkov D.S., Novikov V.A., Umnov D.V., « Hallux valgus in children. Biomechanical "
                 "aspect: A literature review », Pediatric Traumatology, Orthopaedics and Reconstructive Surgery "
                 "2024;12(1):101-116, DOI 10.17816/PTORS626283 — appui terminal : « the hip joint extends up to 20° », "
                 "le genou « flexion in it by 10° », la cheville « dorsoflexion within 10° » [16-19] ; « the first toe "
                 "is in an extension position of 50–60° relative to the longitudinal axis of the first metatarsal "
                 "bone » (appui terminal et pré-envol) [16, 22] ; [16] Perry J. Gait analysis: normal and pathological "
                 "function. SLACK 1992 ; [22] Valmassy RL. Clinical biomechanics of the lower extremities. Mosby 1994")
SOURCE_DEMI_POINTE = ("pose définie par les butées (décision 7 de la critique : « MTP à sa butée ») : cheville à sa "
                      "cible de flexion plantaire 50° (C3, table FR3DV2-4 ; butée 51°), orteils à leur cible "
                      "d'extension 60° (C4, décision 5 ; butée mesurée ≈ 61°) — chaque articulation sous sa butée")

# Les deux poses d'acceptation (décision 7). Angles en degrés, par jambe ; les listes restent des listes (JSON).
POSES = {
    "demi_pointe": {
        "instant": "appui sur la pointe du pied (demi-pointe) : talon levé, MTP à sa cible 60°, sous sa butée",
        "appui": "deux pieds ; le corps monte jusqu'à ce que la tête des métatarsiens retrouve sa hauteur de repos",
        "verticale": "tete_au_sol",
        "source": SOURCE_DEMI_POINTE,
        "jambes": {c: {"cheville": [["flexion_plantaire", 50.0]], "orteils": [["extension", 60.0]]} for c in ("L", "R")},
    },
    "fin_appui": {
        "instant": "APPUI TERMINAL, TALON DÉCOLLÉ — un CLICHÉ D'ANGLES de la marche (bassin fixe, pied droit à 5,83 cm "
                   "du sol), PAS UN APPUI ; pas le pré-envol",
        "appui": "pied gauche à plat, au repos ; la jambe droite aux angles de l'appui terminal, talon décollé, son pied "
                 "ne touche pas le sol (bassin fixe) ; corps non décalé",
        "verticale": "repos",
        "source": SOURCE_MARCHE,
        "jambes": {"R": {"hanche": [["extension", 20.0]], "genou": 10.0, "cheville": [["flexion_dorsale", 10.0]],
                         "orteils": [["extension", 50.0]]}},
    },
}

SOURCE_TALON = ("décision de Tony du 2026-12-08 (passe du pied) : 1,60 m pieds nus depuis la semelle, talon de 4 à 5 "
                "cm (chaussure de ville sobre), 7 cm écarté ; inclinaison = asin(h / levier), levier = assise du talon -> "
                "appui de l'avant-pied sur le maillage (fr3d.articulations.c4_orteils.pose_talon)")


def poses_talon() -> dict:
    """Les poses talonnées (4 et 5 cm), calculées par c4_orteils.pose_talon : les deux pieds, corps translaté."""
    from fr3d.articulations import c4_orteils as C4
    out = {}
    for h in C4.HAUTEURS_TALON_CM:
        p = C4.pose_talon(h)
        out[f"talon_{h:g}cm"] = {
            "instant": f"debout, talon de {h:g} cm : pied incliné de {p['inclinaison_deg']}°, appui sur l'avant-pied "
                       "seul (sans chaussure : géométrie de la pose)",
            "appui": "deux pieds ; le pied tourne autour de l'appui de l'avant-pied (sol sous l'axe de la MTP), seul "
                     "appui ; le corps entier est translaté de ce dont monte la cheville",
            "verticale": "talon",
            "source": SOURCE_TALON,
            "hauteur_cm": h,
            "translation_cm": p["translation_cm"],
            "jambes": {c: p["jambe"] for c in ("L", "R")},
        }
    return out


POSES.update(poses_talon())
TOLERANCE_TALON_CM = 0.005     # hauteur d'assise mesurée dans la scène contre la hauteur demandée


# articulation de la pose -> (module, mouvement) dont la butée borne l'angle
BUTEE_DE = {("hanche", "extension"): ("C1_hanche", "extension"), ("hanche", "flexion"): ("C1_hanche", "flexion"),
            ("genou", "flexion"): ("C2_genou", "flexion"),
            ("cheville", "flexion_plantaire"): ("C3_cheville", "flexion_plantaire"),
            ("cheville", "flexion_dorsale"): ("C3_cheville", "flexion_dorsale"),
            ("orteils", "extension"): ("C4_orteils", "extension"), ("orteils", "flexion"): ("C4_orteils", "flexion")}


def cm_h(v) -> str:
    return "contact" if v is None or v <= 0 else f"{v:.2f} cm ({v / H:.4f} H)"


# --------------------------------------------------------------------------------- 1
RE_MESURE = re.compile(r"\bmesurée?s?\b", re.I)


def controle_pied(art: dict, analyse_rejouee: dict, y_c3: float, z_c3: float, textes: dict) -> list[str]:
    """`art` : mesures_pied.json ; `analyse_rejouee` : fr3d.exploration.pied.analyser(art profils) ; `textes` :
    {fichier: contenu} où la tête des métatarsiens est décrite."""
    out = []
    for k in ("cotes", "decision", "hauteur_tete", "pli"):
        if art.get(k) != analyse_rejouee[k]:
            out.append(f"mesure du pied : « {k} » de l'artefact différent de l'analyse rejouée depuis les profils")
    d = analyse_rejouee["decision"]
    if abs(y_c3 - d["y_retenu"]) > 1e-9:
        out.append(f"C3 tete_metatarsiens_y = {y_c3}, la décision retient {d['y_retenu']} ({d['verdict']})")
    if abs(z_c3 - 1.8) > 1e-9:
        out.append(f"C3 tete_metatarsiens_z = {z_c3} : z = 1,8 cm est l'hypothèse écrite, pas une mesure")
    for c, e in sorted(analyse_rejouee["hauteur_tete"]["par_cote"].items()):
        if not e["z_dans_l_epaisseur"]:
            out.append(f"{c} : z = {e['z_hypothese']} cm hors de l'épaisseur de l'avant-pied ({e['dessous_z']} ; {e['dessus_z']})")
    for c, p in sorted(analyse_rejouee["pli"].items()):
        if p["mesurable"] and not p["distal_a_la_tete"]:
            out.append(f"{c} : le pli à la racine des orteils (y {p['y']}) n'est pas distal à la tête ({d['y_retenu']})")
    if d["verdict"] == "non mesurable":
        for f, t in sorted(textes.items()):
            for ligne in t.splitlines():
                if re.search(r"t[êe]te des m[ée]tatarsiens", ligne, re.I) and RE_MESURE.search(ligne):
                    out.append(f"{f} : « mesuré » écrit pour la tête des métatarsiens, non mesurable : {ligne.strip()[:120]}")
    return out


# --------------------------------------------------------------------------------- 2
def controle_amplitudes(butees: dict, cible_ext: float = 60.0) -> list[str]:
    """`butees` : {côté: {mouvement: butée}} de C4."""
    out = []
    for c, b in sorted(butees.items()):
        e, f = b.get("extension"), b.get("flexion")
        if e is None or e < cible_ext:
            out.append(f"{c} extension : butée {e}° < cible {cible_ext}°")
        elif e > cible_ext + MARGE_EXTENSION_MAX_DEG:
            out.append(f"{c} extension : butée {e}° > cible + {MARGE_EXTENSION_MAX_DEG}° (≈ 1° de marge attendu)")
        if f is None:
            out.append(f"{c} flexion : aucune butée — pied levé, l'orteil passerait sous la semelle")
        elif not 0.0 < f <= 1.0:
            out.append(f"{c} flexion : butée {f}° hors de ]0 ; 1°] (butée explicite à 0°, au jeu près)")
    if len(butees) == 2 and any(abs(butees["L"][m] - butees["R"][m]) > 0.2 for m in butees["L"]):
        out.append(f"G != D : {butees}")
    return out


# --------------------------------------------------------------------------------- 3
def controle_scene(resultats: dict, butees: dict) -> list[str]:
    out = []
    for c in ("L", "R"):
        for mv, r in sorted(resultats[MODULE][c].items()):
            d, paire = r.get("distance_cm"), r.get("paire")
            if d is None or d <= 0.0:
                out.append(f"{c} {mv} : contact os contre os à la butée ({paire})")
            if not paire or " / " not in paire:
                out.append(f"{c} {mv} : paire la plus proche non nommée")
            if r.get("contacts_inattendus"):
                out.append(f"{c} {mv} : contacts {r['contacts_inattendus']}")
            if r.get("butee_deg") is None or abs(r["butee_deg"] - butees[c][mv]) > TOLERANCE_POSE_DEG:
                out.append(f"{c} {mv} : scène posée à {r.get('butee_deg')}° au lieu de la butée {butees[c][mv]}°")
            bc = r.get("butee_contact") or []
            if not bc:
                out.append(f"{c} {mv} : surface de butée non relevée")
            if any("_orteils_axe" in p for p in bc):
                out.append(f"{c} {mv} : la butée porte sur l'axe ({bc})")
            col = r.get("premiere_collision_corps_deg")
            if col is not None and col <= r["butee_deg"]:
                out.append(f"{c} {mv} : les orteils touchent le corps à {col}°, avant la butée")
    return out


# --------------------------------------------------------------------------------- 4
def section_sol(repos: dict, resultats: dict, poses: dict) -> dict:
    """La clé `sol` de l'artefact : le plan z = 0 n'est pas une pièce du maillage ; hauteur de chaque point bas."""
    s = {"plan": "z = 0 (semelle ; la hauteur de 160,00 cm se mesure depuis lui)", "repos": repos["sol"],
         "butees": {c: {mv: r["sol"] for mv, r in sorted(resultats[MODULE][c].items())} for c in ("L", "R")},
         "poses": {nom: r["sol"] for nom, r in sorted(poses.items())}}
    tous = [repos["sol"]] + [x for c in s["butees"].values() for x in c.values()] + list(s["poses"].values())
    bas = min(tous, key=lambda x: x["point_bas_cm"])
    s["point_bas_global"] = {"z_cm": bas["point_bas_cm"], "piece": bas["piece_la_plus_basse"]}
    return s


def points_bas(section: dict):
    """(où, z, pièce) pour chaque état de la section sol."""
    yield "repos", section["repos"]["point_bas_cm"], section["repos"]["piece_la_plus_basse"]
    for c, mvts in sorted(section["butees"].items()):
        for mv, s in sorted(mvts.items()):
            yield f"butée {c} {mv}", s["point_bas_cm"], s["piece_la_plus_basse"]
    for nom, s in sorted(section["poses"].items()):
        yield f"pose {nom}", s["point_bas_cm"], s["piece_la_plus_basse"]


def controle_sol(section: dict) -> list[str]:
    """Rien ne descend sous z = 0."""
    return [f"{ou} : {piece} descend à z = {z} cm, sous le sol" for ou, z, piece in points_bas(section) if z < 0.0]


def sol_modules(pieces_posees) -> tuple[float, str]:
    """Contrôle Python (sans Blender) : point le plus bas d'une liste de pièces (nom, maillage) — z et pièce."""
    return min(((min(v[2] for v in m.sommets), n) for n, m in pieces_posees), key=lambda x: (x[0], x[1]))


def sol_pieces_au_repos_et_aux_butees(butees: dict, params=None):
    """(où, z, pièce) : point le plus bas des pièces des modules de jambe (C1 à C4), au repos et à chaque butée de C4
    (orteils tournés autour de l'axe de C4). `params` : Parametres de C4 (tests)."""
    from fr3d.articulations import c1_hanche, c2_genou, c3_cheville
    from fr3d.articulations import c4_orteils as C4
    p = params or C4.PARAMS
    for c in ("L", "R"):
        autres = [(q.nom, q.maillage) for m in (c1_hanche, c2_genou, c3_cheville) for q in m.pieces(c)]
        c4 = C4.pieces(c, p)
        yield (f"repos {c}", *sol_modules(autres + [(q.nom, q.maillage) for q in c4]))
        for mv in C4.MOUVEMENTS:
            b = butees[c][mv.nom]
            tourne = [(q.nom, q.maillage.tourne(mv.axe(c), b, C4.centre(c)) if q.os.startswith("FR2_os_orteils")
                       else q.maillage) for q in c4]
            yield (f"butée {c} {mv.nom} {b}°", *sol_modules(tourne))


# --------------------------------------------------------------------------------- 7 (passe du pied)
PIECES_AVANT_PIED = ("FR2_sq_orteils_", "FR2_sq_cheville_avant_pied")


def controle_talon_python() -> tuple[list[str], list[str]]:
    """La pose talonnée en Python : hauteur d'assise rejouée, repos inchangé (pied à plat), MTP inchangée (cible 60°,
    butée 61°, axe transverse), 7 cm sans pose. Renvoie (lignes, erreurs)."""
    from fr3d.articulations import c4_orteils as C4
    lignes, out = [], []
    lignes.append(f"levier assise du talon -> appui de l'avant-pied : {C4.levier_talon_cm():.4f} cm (arrière du talon "
                  f"y {C4.TALON_ARRIERE_Y} : {C4.ARTEFACT_TALON[0]}, {C4.ARTEFACT_TALON[1]} ; MTP y "
                  f"{C4.centre('L')[1]})")
    for h in C4.HAUTEURS_TALON_CM:
        p = C4.pose_talon(h)
        a = p["inclinaison_deg"]
        hz = C4.hauteur_talon(a)
        m, ch = p["course"]["mtp"], p["course"]["cheville"]
        lignes.append(f"talon {h:g} cm : inclinaison {a}° (assise rejouée à {hz:.4f} cm) ; corps translaté de "
                      f"{p['translation_cm']} cm ; bassin {p['bassin']['hanche_repos']} -> {p['bassin']['hanche_pose']}")
        lignes.append(f"    MTP : {a}° pris sur la cible {m['cible_deg']}° ({m['part_de_la_cible']:.1%}), reste "
                      f"{m['reste_a_la_butee_deg']}° jusqu'à la butée {m['butee_deg']}° (minimum de la marche "
                      f"{m['minimum_fonctionnel_marche_deg']}° : {'tenu' if m['minimum_tenu'] else 'NON TENU'} ; appui "
                      f"terminal 50–60° : manque {m['manque_appui_terminal_deg']}°)")
        lignes.append(f"    cheville : {a}° pris sur la cible {ch['cible_deg']}° ({ch['part_de_la_cible']:.1%}), reste "
                      f"{ch['reste_a_la_butee_deg']}° jusqu'à la butée {ch['butee_deg']}°")
        if abs(hz - h) > TOLERANCE_TALON_CM:
            out.append(f"talon {h:g} cm : l'inclinaison {a}° porte l'assise à {hz:.4f} cm")
        if not 0 < a < m["butee_deg"] or not a < ch["butee_deg"]:
            out.append(f"talon {h:g} cm : inclinaison {a}° hors des butées")
    if C4.INCLINAISON_PIED_REPOS_DEG != 0.0:
        out.append("repos : l'ossature nue reste pied à plat (INCLINAISON_PIED_REPOS_DEG = 0)")
    if C4.CIBLE_EXTENSION_DEG != 60.0 or C4.PARAMS.butee_extension_deg != 61.0:
        out.append(f"MTP : cible {C4.CIBLE_EXTENSION_DEG}° / butée {C4.PARAMS.butee_extension_deg}° — la pose change, "
                   "pas l'articulation (60° / 61°)")
    if tuple(C4.AXE) != (1.0, 0.0, 0.0) or C4.centre("L") != (C4.centre("L")[0], -16.71, 1.8):
        out.append(f"axe de la MTP déplacé : {C4.AXE} en {C4.centre('L')}")
    if C4.HAUTEUR_TALON_ECARTEE_CM in C4.HAUTEURS_TALON_CM:
        out.append("7 cm est écarté (Tony, 2026-12-08)")
    return lignes, out


def controle_talon_scene(poses: dict, talon_artefact_y: float | None) -> tuple[list[str], list[str]]:
    """Les poses talonnées mesurées dans la scène (section « poses » de mesures_c4.json) : translation et angles = Python,
    assise du talon à h, appui de l'avant-pied au sol, l'avant-pied seul en bas (le point le plus bas de chaque pied est
    une pièce de l'avant-pied, l'assise du talon est au-dessus), rien sous z = 0, aucun contact. `talon_artefact_y` :
    l'arrière du talon relu dans mesures_c1_c3.json (le paramètre TALON_ARRIERE_Y doit en venir)."""
    from fr3d.articulations import c4_orteils as C4
    lignes, out = [], []
    if talon_artefact_y is None or abs(round(talon_artefact_y, 4) - C4.TALON_ARRIERE_Y) > 1e-9:
        out.append(f"TALON_ARRIERE_Y = {C4.TALON_ARRIERE_Y}, l'artefact dit {talon_artefact_y}")
    for h in C4.HAUTEURS_TALON_CM:
        nom = f"talon_{h:g}cm"
        p, r = C4.pose_talon(h), poses.get(nom)
        if r is None:
            out.append(f"pose {nom} absente de la scène")
            continue
        if r.get("translation_cm") != p["translation_cm"]:
            out.append(f"{nom} : translation de la scène {r.get('translation_cm')} ≠ Python {p['translation_cm']}")
        if r.get("course") != p["course"]:
            out.append(f"{nom} : course de la scène différente du Python (scène à rejouer)")
        s = r.get("sol", {})
        if s.get("point_bas_cm", -1) < 0:
            out.append(f"{nom} : {s.get('piece_la_plus_basse')} sous le sol ({s.get('point_bas_cm')} cm)")
        for c, pied in sorted(s.get("pieds", {}).items()):
            az, bz = pied.get("assise_talon_z"), pied.get("appui_avant_z")
            pb = pied.get("point_bas", {})
            lignes.append(f"{nom} {c} : assise du talon {az} cm, appui de l'avant-pied {bz} cm, point le plus bas "
                          f"{pb.get('z')} cm ({pb.get('piece')}), dessous du talon osseux {pied['talon']['dessous_z']} cm")
            if az is None or abs(az - h) > TOLERANCE_TALON_CM:
                out.append(f"{nom} {c} : assise du talon à {az} cm, attendu {h:g}")
            if bz is None or abs(bz) > TOLERANCE_TALON_CM:
                out.append(f"{nom} {c} : appui de l'avant-pied à {bz} cm du sol, attendu 0")
            if not str(pb.get("piece", "")).startswith(PIECES_AVANT_PIED):
                out.append(f"{nom} {c} : le point le plus bas du pied est {pb.get('piece')}, pas l'avant-pied")
            if pied["talon"]["dessous_z"] <= pb.get("z", 1e9):
                out.append(f"{nom} {c} : le talon n'est pas levé au-dessus de l'avant-pied")
        if r.get("contacts_inattendus"):
            out.append(f"{nom} : contacts {r['contacts_inattendus']}")
    return lignes, out


TEXTES_TETE = ("docs/modules/C3-cheville.md", "docs/modules/C4-orteils.md", "fr3d/articulations/c3_cheville.py",
               "fr3d/articulations/c4_orteils.py", "docs/FR3DV2-4-etape6-c4.md")


# --------------------------------------------------------------------------------- 5
def angles_de(jambe: dict):
    """(articulation, mouvement, angle) d'une pose de jambe."""
    for art in ("hanche", "cheville", "orteils"):
        for mv, a in jambe.get(art, ()):
            yield art, mv, a
    g = jambe.get("genou")
    if g:
        yield "genou", "flexion" if g > 0 else "extension", abs(g)


def controle_poses(poses: dict, butees_modules: dict, attendues: dict = POSES) -> list[str]:
    """`poses` : section « poses » de l'artefact ; `butees_modules` : {module: {côté: {mouvement: butée}}}."""
    out = []
    for nom, ref in sorted(attendues.items()):
        r = poses.get(nom)
        if r is None:
            out.append(f"pose {nom} absente")
            continue
        if r.get("jambes") != ref["jambes"]:
            out.append(f"pose {nom} : angles de la scène {r.get('jambes')} != angles sourcés {ref['jambes']}")
        if not r.get("source") or not r.get("instant"):
            out.append(f"pose {nom} : source ou instant non écrit")
        for k in ("instant", "appui"):
            if r.get(k) != ref[k]:
                out.append(f"pose {nom} : libellé « {k} » de l'artefact différent du code (scène à rejouer)")
        if r["contacts_inattendus"]:
            out.append(f"pose {nom} : contacts {r['contacts_inattendus']}")
        for c, pj in sorted(r["par_jambe"].items()):
            if pj["distance_cm"] is None or pj["distance_cm"] <= 0:
                out.append(f"pose {nom} {c} : contact ({pj['paire']})")
        for c, jambe in sorted(ref["jambes"].items()):
            for art, mv, a in angles_de(jambe):
                mod, mvt = BUTEE_DE[(art, mv)]
                b = butees_modules[mod][c][mvt]
                if not a < b:
                    out.append(f"pose {nom} {c} : {art} {mv} {a}° n'est pas sous la butée {b}° ({mod})")
        s = r.get("sol", {})
        for c, p in sorted(s.get("pieds", {}).items()):
            for k in ("tete_metatarsiens", "bout_orteils"):
                if k not in p:
                    out.append(f"pose {nom} {c} : hauteur de {k} au-dessus du sol non écrite")
    return out
