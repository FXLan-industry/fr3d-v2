"""Table des dégagements pour FR3DV2-24 (FR3DV2-4 étape 8, PR B) — en Python pur.

Une seule table, `fr3d/articulations/degagements.json`, **indexée par module, côté, mouvement et paire** (une vue triée
du plus serré au plus large est imprimée par le build : ce n'est qu'une vue). Elle est construite à partir des sections
`degagement` des sept artefacts de scène (A1, A4 : mesures_a1_a4.json ; B2, B3, B4 : mesures_b2_b4.json ; C1 à C3,
C4, B5 : leurs artefacts) ; `python -m fr3d.checks.degagement --ecrire` la réécrit, le build vérifie qu'elle est à jour.

Chaque entrée porte (docs/FR3DV2-4-etape8-pr-b.md § 3) :

1. `temoins` : les deux points témoins et la normale de contact, chacun dans le repère de son os au repos (mesurés en
   scène, fr3d/blender/degagement.py) — « à mesurer » pour C1 à C4 et B5, dont les scènes n'écrivent que la butée ;
2. `nature` : « radiale » si la normale est perpendiculaire à l'axe du mouvement (|n · axe| <= sin 30°) ET que la
   pièce extérieure (le témoin le plus loin de l'axe) fait le tour de l'axe (couverture >= 270°) : la marge vaut tout
   autour, elle limite une épaisseur de coque en anneau ; sinon « locale » (une seule face). Règle : `REGLE_NATURE` ;
3. `course` : la course entière (0 -> butée), le minimum, son angle, s'il tombe avant la butée ; poses combinées
   (flexion + rotation) en entrées à part, mouvement « a+b » ;
4. `classe` : « intrinsèque » si le chemin d'os entre les deux pièces ne traverse que l'articulation mesurée,
   « conditionnelle » sinon (la marge dépend de la pose d'une autre articulation : `conditions`) ;
5. `provisoire` : une paire qui cite une pièce de Dummy 13 (`D13_*`) dépend d'une pièce de figurine (FR3DV2-16
   remplacera bassin, cuisse, tibia) : marquée, avec les pièces ;
6. `partage` : deux coques face à face se partagent la marge À PARTS ÉGALES — la moitié chacune (`par_coque_cm`) ;
   FR3DV2-24 ne compte jamais la même marge deux fois ;
7. `incertitude_hanche` : une paire dont le chemin d'os traverse la hanche C1 dépend du centre de hanche
   (y = −9,70 ± 1,59 cm) ; sous 1,59 cm, elle est SIGNALÉE (`sous_incertitude`).
"""
from __future__ import annotations

import functools
import json
import math
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
TABLE = "fr3d/articulations/degagements.json"
H = 160.0
SOURCES = {   # module -> artefact qui porte sa section `degagement`
    "A1_lombaire": "fr3d/articulations/mesures_a1_a4.json", "A4_cou": "fr3d/articulations/mesures_a1_a4.json",
    "B2_epaule": "fr3d/articulations/mesures_b2_b4.json", "B3_coude": "fr3d/articulations/mesures_b2_b4.json",
    "B4_poignet": "fr3d/articulations/mesures_b2_b4.json",
    "C1_hanche": "fr3d/articulations/mesures_c1_c3.json", "C2_genou": "fr3d/articulations/mesures_c1_c3.json",
    "C3_cheville": "fr3d/articulations/mesures_c1_c3.json", "C4_orteils": "fr3d/articulations/mesures_c4.json",
    "B5_main": "fr3d/articulations/mesures_b5.json"}
ETENDUS = ("A1_lombaire", "A4_cou", "B2_epaule", "B3_coude", "B4_poignet")   # mesurés avec témoins et course (PR B)
A_MESURER = "à mesurer"
SIN_NATURE, COUVERTURE_RADIALE_DEG = math.sin(math.radians(30.0)), 270.0
REGLE_NATURE = (f"radiale si |normale · axe du mouvement| <= sin 30° ({SIN_NATURE:.3f}) et que la pièce EXTÉRIEURE (le "
                f"témoin le plus loin de l'axe) couvre >= {COUVERTURE_RADIALE_DEG:.0f}° autour de l'axe (tranche de "
                "± 1 cm au témoin) : un anneau autour de l'autre pièce, la marge vaut tout autour ; sinon locale")
REGLE_PARTAGE = "moitié chacune : deux coques face à face se partagent la marge à parts égales"
REGLE_CLASSE = ("intrinsèque si le chemin d'os entre les deux pièces ne traverse que l'articulation mesurée ; "
                "conditionnelle sinon (la marge dépend de la pose des autres articulations du chemin)")
PROVISOIRES_FR3DV2_16 = ("D13_hips", "D13_thigh", "D13_shin")   # pièces que FR3DV2-16 remplacera
CENTRAUX = ("D13_chest", "D13_head", "D13_hips")                # pièces centrales de Dummy 13, sans miroir possible

# Os de Dummy 13 (pièce -> os du squelette) ; une pièce D13 latérale porte le côté en suffixe.
OS_D13 = {"D13_hips": "bassin", "D13_chest": "thorax", "D13_head": "tete", "D13_clavicle": "clavicule",
          "D13_upper_arm": "humerus", "D13_forearm": "avant_bras", "D13_hand": "main", "D13_thigh": "femur",
          "D13_shin": "tibia"}
# Articulation qui relie un os à son parent (fr3d/squelette.py) ; la clavicule est fixe (B1 non construit).
ARTICULATION_OS = {"lombaire_1": "A1", "lombaire_2": "A1", "lombaire_3": "A1", "thorax": "A1", "cervicales": "A4",
                   "tete": "A4", "clavicule": None, "humerus": "B2", "avant_bras": "B3", "radius": "B4", "carpe": "B4",
                   "main": "B4", "femur": "C1", "tibia": "C2", "talus": "C3", "pied": "C3", "orteils": "C4"}


@functools.lru_cache(maxsize=1)
def _pieces_os() -> dict:
    from fr3d.articulations.registre import toutes_les_pieces
    return {p.nom: p.os for p in toutes_les_pieces()}


@functools.lru_cache(maxsize=1)
def _parents() -> dict:
    from fr3d.squelette import os_du_squelette
    return {o.nom: o.parent for o in os_du_squelette()}


def os_de_piece(nom: str) -> str:
    """L'os (nom complet, FR2_os_<os>[.c]) qui porte une pièce : registre pour les pièces du projet, table OS_D13 pour
    celles de Dummy 13."""
    if nom.startswith("D13_"):
        base, _, c = nom.partition(".")
        if base not in OS_D13:
            raise KeyError(f"pièce de Dummy 13 sans os connu : {nom}")
        return f"FR2_os_{OS_D13[base]}" + (f".{c}" if c else "")
    return _pieces_os()[nom]


def articulation_de_l_os(os_: str) -> str | None:
    """Code de l'articulation entre un os et son parent (« B2.L », « A1 »…), None pour la racine et la clavicule."""
    nom, _, c = os_.removeprefix("FR2_os_").partition(".")
    code = ARTICULATION_OS.get(nom, "B5")   # tout autre os latéral est un os de doigt (B5)
    if nom == "bassin" or code is None:
        return None
    return f"{code}.{c}" if c else code


def chaine(os_: str) -> list[str]:
    """Les articulations de l'os jusqu'à la racine (le bassin), dans l'ordre."""
    out, p = [], _parents()
    while os_ is not None:
        a = articulation_de_l_os(os_)
        if a and a not in out:
            out.append(a)
        os_ = p.get(os_)
    return out


def chemin(piece_a: str, piece_b: str) -> list[str]:
    """Articulations traversées par le chemin d'os entre deux pièces (différence symétrique des deux chaînes)."""
    a, b = set(chaine(os_de_piece(piece_a))), set(chaine(os_de_piece(piece_b)))
    return sorted(a ^ b)


def code_module(module: str, cote: str) -> str:
    code = module.split("_")[0]
    return code if cote == "centre" else f"{code}.{cote}"


# --------------------------------------------------------------------------------------------- champs déduits
def rayons_axe(e: dict) -> tuple[float, float]:
    """Distance à l'axe du mouvement des deux témoins, dans le repère de l'os mobile au repos : le témoin mobile y est
    `point_local` ; le fixe y est le mobile + cm × la normale (normale_local du mobile, dirigée vers le fixe)."""
    O, a = e["axe_repos"]["centre"], e["axe_repos"]["direction"]
    m = e["temoins"][0]
    pm = m["point_local"]
    pf = [pm[i] + e["cm"] * m["normale_local"][i] for i in range(3)]

    def r(p):
        v = [p[i] - O[i] for i in range(3)]
        z = sum(v[i] * a[i] for i in range(3))
        return math.sqrt(max(0.0, sum(x * x for x in v) - z * z))
    return r(pm), r(pf)


def nature(e: dict) -> str:
    """Règle `REGLE_NATURE` sur la normale et la couverture mesurées ; « à mesurer » sans témoins."""
    if not isinstance(e.get("temoins"), list) or not e.get("axe_repos"):
        return A_MESURER
    perp = e["axe_repos"]["normale_sur_axe"] <= SIN_NATURE + 1e-9
    rm, rf = rayons_axe(e)
    exterieur = e["temoins"][0] if rm > rf else e["temoins"][1]
    return "radiale" if perp and exterieur["couverture_axe_deg"] >= COUVERTURE_RADIALE_DEG else "locale"


def classe(module: str, cote: str, paire: str, poses_autres: dict) -> tuple[str, list[dict]]:
    """(« intrinsèque » | « conditionnelle », conditions) : les articulations du chemin d'os autres que celle mesurée,
    chacune avec sa pose (`poses_autres` : {code: pose} ; absent = au repos)."""
    a, _, b = paire.partition(" / ")
    autres = [x for x in chemin(a, b) if x != code_module(module, cote)]
    if not autres:
        return "intrinsèque", []
    return "conditionnelle", [{"articulation": x, "pose": poses_autres.get(x, "repos")} for x in autres]


def provisoire(paire: str) -> dict:
    d13 = sorted({n for n in paire.split(" / ") if n.startswith("D13_")})
    return {"provisoire": bool(d13), "pieces_provisoires": d13,
            "remplacees_par_fr3dv2_16": sorted(n for n in d13 if n.startswith(PROVISOIRES_FR3DV2_16))}


def incertitude(paire: str, cm, incertitude_cm: float) -> dict:
    a, _, b = paire.partition(" / ")
    dep = any(x.startswith("C1") for x in chemin(a, b))
    return {"depend_du_centre_de_hanche": dep, "incertitude_cm": incertitude_cm,
            "sous_incertitude": bool(dep and cm is not None and cm < incertitude_cm)}


def completer(module, cote, mouvement, e: dict, poses_autres: dict, incertitude_cm: float, source: str) -> dict:
    """Une entrée de la table : la mesure brute + les champs déduits (nature, classe, provisoire, partage,
    incertitude)."""
    cl, cond = classe(module, cote, e["paire"], poses_autres)
    cm = e["cm"]
    out = {"module": module, "cote": cote, "mouvement": mouvement, "paire": e["paire"], "cible": e.get("cible"),
           "cm": cm, "H": None if cm is None else round(cm / H, 5),
           "butee_deg": e.get("butee_deg"), "combinee": e.get("combinee"),
           "temoins": e.get("temoins") or A_MESURER, "normale_monde": e.get("normale_monde") or A_MESURER,
           "axe_repos": e.get("axe_repos") or A_MESURER,
           "nature": nature(e), "course": e.get("course") or A_MESURER,
           "minimum": ({"angle_deg": e["angle_du_min_deg"], "au_milieu_de_course": e["au_milieu_de_course"],
                        "a_la_butee": e.get("a_la_butee")} if "angle_du_min_deg" in e
                       else {"angle_deg": e.get("butee_deg"), "au_milieu_de_course": A_MESURER}),
           "classe": cl, "conditions": cond, **provisoire(e["paire"]),
           "partage": {"regle": REGLE_PARTAGE, "par_coque_cm": None if cm is None else round(cm / 2, 4)},
           "incertitude_hanche": incertitude(e["paire"], cm, incertitude_cm),
           "source": source}
    return out


# --------------------------------------------------------------------------------------------- table
def poses_anciennes(e: dict, module: str, cote: str) -> dict:
    """Les autres articulations posées dans une entrée de C1 à C4 / B5 (format d'avant la PR B) : le bras écarté de
    `bras.abduction_epaule_deg` (abduction de hanche) ; tout le reste est au repos."""
    b = e.get("bras")
    if b and b.get("abduction_epaule_deg"):
        return {f"B2.{cote}": f"abduction {b['abduction_epaule_deg']}°"}
    return {}


def incertitude_hanche_cm(racine: Path = RACINE) -> float:
    from fr3d.exploration import dummy13 as d13
    from fr3d.exploration import pivot_photos as pp
    lire = lambda p: json.loads((racine / p).read_text(encoding="utf-8"))  # noqa: E731
    dec = pp.decider(pp.trois_constructions(lire(pp.ARTEFACT_SILHOUETTE)), lire(pp.ARTEFACT)["y_independant_cm"],
                     d13.y_ossature_cm_160())
    return round(dec["incertitude_cm"], 2)


# --------------------------------------------------------------------------------------------- avant / après (PR C)
# Ce que chaque mesure de la table a fait entre la ligne de base 5c91e7a et l'ossature publiée, lu dans la section
# `avant_apres` de son artefact (mesurée dans le même passage, docs/FR3DV2-4-etape8-pr-b.md § 2). Une cause
# « indéterminée » (le chiffre bouge aux deux pas) n'est pas re-mesurée (une 4e configuration coûterait +25 % de temps de
# scène) : elle est BORNÉE, et c'est la borne qui rend l'information utilisable (docs/FR3DV2-4-etape8-pr-c.md § 2).
QUANTUM_ARTEFACT_CM = 1e-4   # les artefacts de scène arrondissent les distances à 1e-4 cm
REGLE_BORNE = ("cause « indéterminée » (le chiffre bouge aux deux pas : main, puis miroir) : borne = |part miroir| lue "
               "dans la section avant_apres de l'artefact (après − main_b5), au quantum d'arrondi de l'artefact "
               "(1e-4 cm) ; elle borne ce que le miroir change sur l'ossature publiée (main B5), pas ce "
               "qu'il changerait avec la main de Dummy 13 (non mesuré : 4e configuration). Libellé : « indéterminée, "
               "bornée à <borne> cm »")
HORS_AVANT_APRES = "hors avant / après : section mesurée sur l'ossature publiée seulement (PR B)"
SANS_AVANT_APRES = "non mesuré avant / après : la scène n'a pas de section avant_apres"
FEUILLE_MESURE = {"articulation": "cm", "segment": "segment_cm"}   # mesure -> feuille de la section degagement


def notation(x: float) -> str:
    """1e-4, 4e-4 (notation des bornes : un chiffre significatif, arrondi VERS LE HAUT — une borne arrondie vers le bas
    ne borne plus rien —, exposant sans zéro)."""
    e = math.floor(math.log10(x))
    m = math.ceil(round(x / 10 ** e, 9))
    if m == 10:
        m, e = 1, e + 1
    return f"{m}e{e}"


def borne_indeterminee(d: dict) -> float:
    """La borne d'un écart « indéterminée » (règle REGLE_BORNE) : |part miroir|, jamais moins d'un quantum."""
    return max(round(abs(d["part_miroir"]), 6), QUANTUM_ARTEFACT_CM)


def libelle_cause(d: dict) -> str:
    if d["cause"] == "indéterminée":
        return f"indéterminée, bornée à {notation(borne_indeterminee(d))} cm"
    return d["cause"]


def avant_apres_mesure(art: dict, module: str, cote: str, mouvement: str, mesure: str):
    """L'avant / après d'une mesure de la table (format d'avant : butée ou segment), ou une raison écrite."""
    aa = art.get("avant_apres")
    if aa is None:
        return SANS_AVANT_APRES
    d = aa["deltas"].get(f"degagement/{module}/{cote}/{mouvement}/{FEUILLE_MESURE[mesure]}")
    if d is None:
        return None   # inchangé depuis la ligne de base
    out = {"avant": d["avant"], "apres": d["apres"], "cause": d["cause"], "libelle": libelle_cause(d),
           "part_main": d.get("part_main"), "part_miroir": d.get("part_miroir")}
    if d["cause"] == "indéterminée":
        out["borne_cm"] = borne_indeterminee(d)
    return out


def indeterminees(racine: Path = RACINE) -> list[dict]:
    """Tous les écarts « indéterminée » des DISTANCES EN CM des artefacts de scène (table ou non), avec leur borne
    (REGLE_BORNE : |part miroir| en cm). FR3DV2-26, deux sortes d'écarts n'en relèvent pas, la distance en cm qu'ils
    accompagnent portant sa propre borne :
    - non numérique (nom de paire : ossature.deltas_avant_apres ne lui donne pas de parts) — avec le pouce au repos, G
      et D sont ex aequo au repos de A1-A4 (4,9545 cm) et la paire la plus proche change de côté aux deux pas ;
    - fraction de H (feuille `H` ou `*_H` : la distance / 160 cm) — une borne « en cm » y serait fausse d'unité."""
    from fr3d.checks import ossature as co
    out = []
    for p in sorted(co.SECTIONS_MESUREES):
        art = json.loads((racine / p).read_text(encoding="utf-8"))
        for s, d in sorted((art.get("avant_apres") or {}).get("deltas", {}).items()):
            feuille = s.rsplit("/", 1)[-1]
            fraction_h = feuille == "H" or feuille.endswith("_H")
            if d["cause"] == "indéterminée" and "part_miroir" in d and not fraction_h:
                out.append({"artefact": p, "feuille": s, "avant": d["avant"], "main_b5": d["main_b5"],
                            "apres": d["apres"], "part_main": d["part_main"], "part_miroir": d["part_miroir"],
                            "borne_cm": borne_indeterminee(d), "libelle": libelle_cause(d)})
    return out


def construire_table(racine: Path = RACINE) -> dict:
    """La table, depuis les sections `degagement` des artefacts. Ordre des clés : trié (module, côté, mouvement,
    paire)."""
    u = incertitude_hanche_cm(racine)
    arts, table = {}, {}
    for module, src in sorted(SOURCES.items()):
        if src not in arts:
            arts[src] = json.loads((racine / src).read_text(encoding="utf-8"))
        deg = arts[src].get("degagement", {}).get(module)
        if deg is None:
            raise KeyError(f"{src} : pas de section degagement/{module}")
        for cote, mvts in sorted(deg.items()):
            for mv, x in sorted(mvts.items()):
                if module in ETENDUS:   # {cible: entrée brute}
                    for cible, e in sorted(x.items()):
                        if e.get("paire") is None:
                            continue
                        ent = completer(module, cote, mv, e, e.get("poses_autres", {}), u, src)
                        ent["pose"] = e.get("pose")
                        ent["avant_apres"] = HORS_AVANT_APRES
                        table.setdefault(module, {}).setdefault(cote, {}).setdefault(mv, {})[e["paire"]] = ent
                else:                   # format d'avant (une paire par butée, et le segment)
                    for mesure, paire, cm in (("articulation", x["paire"], x["cm"]),
                                              ("segment", x.get("segment_paire"), x.get("segment_cm"))):
                        if paire is None:
                            continue
                        dico = table.setdefault(module, {}).setdefault(cote, {}).setdefault(mv, {})
                        aa = avant_apres_mesure(arts[src], module, cote, mv, mesure)
                        if paire in dico:
                            dico[paire]["mesures"].append(mesure)
                            if isinstance(dico[paire]["avant_apres"], dict):
                                dico[paire]["avant_apres"][mesure] = aa
                            continue
                        e = {"paire": paire, "cm": cm, "butee_deg": x["butee_deg"], "cible": x.get("cible")}
                        ent = completer(module, cote, mv, e, poses_anciennes(x, module, cote), u, src)
                        ent["pose"] = x.get("pose")
                        ent["mesures"] = [mesure]
                        ent["avant_apres"] = aa if aa == SANS_AVANT_APRES else {mesure: aa}
                        dico[paire] = ent
    return {"format": "FR3DV2-4 étape 8, PR B (docs/FR3DV2-4-etape8-pr-b.md § 3) ; avant / après et bornes : PR C "
                      "(docs/FR3DV2-4-etape8-pr-c.md § 1-2) ; vue triée : " + VUE,
            "index": "module / côté / mouvement / paire", "unites": "cm ; fraction de H = 160 cm ; degrés",
            "repere_local": "repère de l'os au repos : la pose de l'os est défaite (repère squelette, os au repos)",
            "regles": {"nature": REGLE_NATURE, "partage": REGLE_PARTAGE, "classe": REGLE_CLASSE,
                       "provisoire": "une paire qui cite une pièce de Dummy 13 (D13_*) ; FR3DV2-16 remplacera "
                                     + ", ".join(PROVISOIRES_FR3DV2_16),
                       "incertitude_hanche": f"paire dont le chemin d'os traverse C1 : signalée sous {u} cm "
                                             "(incertitude du centre de hanche, y = −9,70 cm)",
                       "avant_apres": "par mesure (butée « articulation », « segment ») : avant (ligne de base 5c91e7a) "
                                      "-> après (publié), cause mesurée dans le même passage ; null = inchangé",
                       "borne_indeterminee": REGLE_BORNE},
            "incertitude_hanche_cm": u, "table": table}


def entrees(table: dict):
    for module, x in sorted(table["table"].items()):
        for cote, y in sorted(x.items()):
            for mv, z in sorted(y.items()):
                for paire, e in sorted(z.items()):
                    yield e


def vue_triee(table: dict) -> list[dict]:
    """La vue du plus serré au plus large (une vue, pas la donnée)."""
    return sorted(entrees(table), key=lambda e: (math.inf if e["cm"] is None else e["cm"], e["module"], e["cote"],
                                                 e["mouvement"], e["paire"]))


CHAMPS = ("module", "cote", "mouvement", "paire", "cm", "H", "temoins", "nature", "course", "minimum", "classe",
          "conditions", "provisoire", "pieces_provisoires", "partage", "incertitude_hanche", "source", "avant_apres")


def controler_avant_apres(e: dict) -> list[str]:
    """Une entrée dont une mesure a bougé avec une cause « indéterminée » porte, sur la ligne, la formulation
    « indéterminée, bornée à <borne> cm » et sa borne (règle REGLE_BORNE) ; jamais l'étiquette seule."""
    cle = f"{e['module']} {e['cote']} {e['mouvement']} {e['paire']}"
    aa, err = e["avant_apres"], []
    if not isinstance(aa, dict):
        return [] if aa in (HORS_AVANT_APRES, SANS_AVANT_APRES) else [f"{cle} : avant_apres {aa!r}"]
    for mesure, d in sorted(aa.items()):
        if d is None or not isinstance(d, dict):
            continue
        if d["cause"] == "indéterminée":
            if "borne_cm" not in d:
                err.append(f"{cle} ({mesure}) : cause « indéterminée » sans borne")
                continue
            attendue = max(round(abs(d["part_miroir"]), 6), QUANTUM_ARTEFACT_CM)
            if abs(d["borne_cm"] - attendue) > 1e-9:
                err.append(f"{cle} ({mesure}) : borne {d['borne_cm']} ≠ |part miroir| {attendue}")
            if d.get("libelle") != f"indéterminée, bornée à {notation(d['borne_cm'])} cm":
                err.append(f"{cle} ({mesure}) : libellé « {d.get('libelle')} », attendu « indéterminée, bornée à "
                           f"{notation(d['borne_cm'])} cm »")
        elif d.get("libelle") != d["cause"]:
            err.append(f"{cle} ({mesure}) : libellé « {d.get('libelle')} » ≠ cause « {d['cause']} »")
    return err


def controler(table: dict, attendus: dict) -> list[str]:
    """Erreurs : champs manquants ; pour les modules étendus, témoins = deux vecteurs (point et normale, repère local),
    course entière, poses combinées présentes ; `attendus` : {module: {côté: [mouvements]}} (chaque butée a au moins
    une entrée)."""
    err = []
    for e in entrees(table):
        cle = f"{e['module']} {e['cote']} {e['mouvement']} {e['paire']}"
        manque = [k for k in CHAMPS if k not in e]
        if manque:
            err.append(f"{cle} : champs absents {manque}")
            continue
        err += controler_avant_apres(e)
        if e["cm"] is None or e["cm"] <= 0:
            # une pose combinée peut ne pas être atteignable (contact) : c'est un constat, écrit, pas une erreur ;
            # une butée simple en contact en est une
            if e["combinee"] is None:
                err.append(f"{cle} : {e['cm']} cm (contact à une butée simple)")
            continue
        if abs(e["partage"]["par_coque_cm"] * 2 - e["cm"]) > 1.5e-4:
            err.append(f"{cle} : partage {e['partage']['par_coque_cm']} != {e['cm']} / 2")
        if e["provisoire"] != any(n.startswith("D13_") for n in e["paire"].split(" / ")):
            err.append(f"{cle} : provisoire mal marqué")
        if e["incertitude_hanche"]["sous_incertitude"] != (e["incertitude_hanche"]["depend_du_centre_de_hanche"]
                                                           and e["cm"] < e["incertitude_hanche"]["incertitude_cm"]):
            err.append(f"{cle} : incertitude mal signalée")
        if e["module"] in ETENDUS:
            t = e["temoins"]
            if not isinstance(t, list) or len(t) != 2:
                err.append(f"{cle} : témoins absents")
                continue
            for w in t:
                for k in ("point_local", "normale_local"):
                    if not (isinstance(w.get(k), list) and len(w[k]) == 3):
                        err.append(f"{cle} : {w.get('role')} {k} n'est pas un vecteur")
                n = w.get("normale_local")
                if isinstance(n, list) and abs(math.sqrt(sum(x * x for x in n)) - 1.0) > 1e-3:
                    err.append(f"{cle} : normale {w.get('role')} non unitaire")
                if os_de_piece(w["piece"]) != w["os"]:
                    err.append(f"{cle} : os du témoin {w['piece']} = {w['os']} ≠ {os_de_piece(w['piece'])}")
            if {w["piece"] for w in t} != set(e["paire"].split(" / ")):
                err.append(f"{cle} : témoins {[w['piece'] for w in t]} ≠ paire")
            if e["nature"] not in ("radiale", "locale"):
                err.append(f"{cle} : nature {e['nature']}")
            c = e["course"]
            if not isinstance(c, dict) or len(c["angles_deg"]) < 3 or len(c["cm"]) != len(c["angles_deg"]):
                err.append(f"{cle} : course entière absente")
            elif abs(min(x for x in c["cm"] if x is not None) - e["cm"]) > 1e-9:
                err.append(f"{cle} : minimum {e['cm']} ≠ minimum de la course")
    for module, cotes in sorted(attendus.items()):
        for cote, mvts in sorted(cotes.items()):
            for mv in mvts:
                if not table["table"].get(module, {}).get(cote, {}).get(mv):
                    err.append(f"{module} {cote} {mv} : aucune entrée")
    for module in ETENDUS:
        if module not in table["table"]:
            err.append(f"{module} : absent de la table")
        elif not any("+" in mv for x in table["table"][module].values() for mv in x):
            err.append(f"{module} : aucune pose combinée mesurée")
    return err


def resume(table: dict) -> dict:
    es = list(entrees(table))
    n = lambda f: sum(1 for e in es if f(e))  # noqa: E731
    return {"entrees": len(es), "etendues": n(lambda e: e["module"] in ETENDUS),
            "provisoires": n(lambda e: e["provisoire"]), "conditionnelles": n(lambda e: e["classe"] == "conditionnelle"),
            "radiales": n(lambda e: e["nature"] == "radiale"), "locales": n(lambda e: e["nature"] == "locale"),
            "sous_incertitude": n(lambda e: e["incertitude_hanche"]["sous_incertitude"]),
            "minimum_au_milieu": n(lambda e: e["minimum"].get("au_milieu_de_course") is True),
            "combinees": n(lambda e: e["combinee"] is not None)}


# --------------------------------------------------------------------------------------------- vue triée (PR C)
VUE = "fr3d/articulations/degagements_vue.md"


def _cellule_classe(e: dict) -> str:
    if e["classe"] != "conditionnelle":
        return e["classe"]
    posees = [f"{c['articulation']} ({c['pose']})" for c in e["conditions"] if c["pose"] != "repos"]
    codes = [c["articulation"] for c in e["conditions"] if c["pose"] == "repos"]
    return "conditionnelle : " + ", ".join(posees + codes)


def _cellule_incertitude(e: dict) -> str:
    i = e["incertitude_hanche"]
    if not i["depend_du_centre_de_hanche"]:
        return "—"
    return f"**sous ± {i['incertitude_cm']}**" if i["sous_incertitude"] else f"dépend (± {i['incertitude_cm']})"


def _cellule_avant_apres(e: dict) -> str:
    aa = e["avant_apres"]
    if not isinstance(aa, dict):
        return "hors avant / après" if aa == HORS_AVANT_APRES else "non mesuré"
    out = [f"{m} {d['avant']} → {d['apres']} ({d['libelle']})" for m, d in sorted(aa.items()) if isinstance(d, dict)]
    return " ; ".join(out) or "inchangé"


def vue_texte(table: dict) -> str:
    """La vue triée du plus serré au plus large, lisible par un humain. UNE VUE : chaque cellule est lue dans la table
    (fr3d/articulations/degagements.json), rien n'y est ajouté ; le build la régénère et exige qu'elle soit identique."""
    r = resume(table)
    lignes = [
        "# Dégagements, du plus serré au plus large — VUE GÉNÉRÉE, NE PAS ÉDITER",
        "",
        f"Vue de `{TABLE}` (la donnée), triée par distance croissante (module, côté, mouvement, paire à égalité). "
        "Régénérée par `python -m fr3d.checks.degagement --ecrire` ; le build (`étape 8 — 11.`) échoue si elle diffère "
        "de la table. Aucune valeur n'y est saisie : pour citer un chiffre, citer la table.",
        "",
        f"{r['entrees']} entrées ; {r['etendues']} au format étendu (A1, A4, B2, B3, B4) ; provisoires {r['provisoires']} ; "
        f"conditionnelles {r['conditionnelles']} ; sous l'incertitude du centre de hanche {r['sous_incertitude']}.",
        "",
        "Colonnes : distance en cm (`cm` de la table) ; nature (`radiale` / `locale`, « à mesurer » pour C1–C4 et B5) ; "
        "classe (`intrinsèque` / `conditionnelle` et les articulations du chemin, posées ou au repos) ; provisoire (pièces "
        "`D13_*` de la paire) ; incertitude du centre de hanche (± " + f"{table['incertitude_hanche_cm']} cm ; **sous** = "
        "la distance est plus petite que l'incertitude) ; avant / après (ligne de base 5c91e7a → publié, cause mesurée ; "
        "règle de la borne : " + REGLE_BORNE + ").",
        "",
        "| rang | cm | module | côté | mouvement | paire | nature | classe | provisoire | incertitude hanche | avant / après |",
        "|---:|---:|---|---|---|---|---|---|---|---|---|",
    ]
    for i, e in enumerate(vue_triee(table), 1):
        cm = "contact" if e["cm"] is None or e["cm"] <= 0 else f"{e['cm']}"
        prov = ("oui (" + ", ".join(e["pieces_provisoires"]) + ")") if e["provisoire"] else "non"
        lignes.append(f"| {i} | {cm} | {e['module']} | {e['cote']} | {e['mouvement']} | `{e['paire']}` | {e['nature']} | "
                      f"{_cellule_classe(e)} | {prov} | {_cellule_incertitude(e)} | {_cellule_avant_apres(e)} |")
    return "\n".join(lignes) + "\n"


def ecrire(racine: Path = RACINE) -> dict:
    t = construire_table(racine)
    (racine / TABLE).write_text(json.dumps(t, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (racine / VUE).write_text(vue_texte(json.loads(json.dumps(t, ensure_ascii=False))), encoding="utf-8", newline="\n")
    return t


if __name__ == "__main__":
    sys.path.insert(0, str(RACINE))
    if "--ecrire" in sys.argv:
        print(json.dumps(resume(ecrire()), ensure_ascii=False))
