"""FR3DV2-37 — les témoins de la table des dégagements confrontés aux quatre zones de la sous-couche, LUES dans le cache
du balayage de la phase 1 (§ 9.1 bis de docs/FR3DV2-24-sous-couche.md). Sans Blender, sans balayage, sans pose
recalculée par Blender : lecture du cache (jamais écrit) et des artefacts publiés.

    python -m fr3d.checks.temoins_dans_zones --cache <dossier env_cache> [--ecrire]

`--cache` est OBLIGATOIRE (aucun chemin par défaut). Lecture : `zones_sous_couche.LECTURE_PUBLIEE` (« attribuee »,
décision de Pepper du 13/12/2026) ; `m`, le seuil et la règle d'étendue ne sont pas touchés (lus dans REGLE).

Ce qu'il fait, dans l'ordre :
1. RECOUPEMENT — `zones_sous_couche.recouper` (le cache est celui de enveloppes.json : poses évaluées, témoins par
   paire, gabarit de tibia.L nœud pour nœud, cuisse.L au niveau 5), PLUS les zones relues égales, plage pour plage, à
   celles de l'artefact publié `fr3d/articulations/zones_sous_couche.json`. Un seul écart : rien n'est publié.
2. TÉMOINS NOMMÉS (contrainte 1 et contrainte 2 bis, § 6) — pour chaque témoin posé sur un segment d'une paire de zone :
   la PEAU au-dessus du témoin (le témoin est sur l'ossature, sous la peau) est trouvée en marchant le long de la
   normale publiée du témoin jusqu'à la première profondeur < h dans la silhouette posée par q_ref ; on lit alors si ce
   point de peau est un nœud de la zone (nœud le plus proche), la marge signée à la frontière (positif dedans : distance
   au plus proche nœud de peau hors zone ; négatif dehors : distance au plus proche nœud de zone) et le secteur de
   l'anneau (§ 9.1 bis, mêmes 16 secteurs, axe du segment distal). Les témoins « à mesurer » (B5) n'ont pas de point :
   le témoin côté cuisse est ESTIMÉ (sommet de la pièce du bout du doigt posée par B5 le plus proche de l'ossature de
   la cuisse, projeté sur cette ossature le long du gradient du champ) et marqué comme tel.
3. POSES DE LA PASSE (§ 4) — pour chaque zone, les entrées de la table dont un témoin est sur A ou B (os du témoin, ou
   os des pièces de la paire quand le témoin est « à mesurer ») ET dont la pose ne fait bouger que J (DDL de la paire),
   groupées en poses distinctes avec module, mouvement et butée.
4. RÈGLE M6 AU VERDICT — `m6_au_verdict` : un témoin dans la zone met son entrée dans M6 au verdict ; un témoin dehors
   ne l'y met pas ; un témoin sans position (ni mesurée ni estimée) l'y met par prudence.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[2]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from fr3d.checks import enveloppes as ce  # noqa: E402
from fr3d.checks import zones_sous_couche as zsc  # noqa: E402

R = ce.REGLE
H = R["h_cm"]
TABLE = RACINE / "fr3d/articulations/degagements.json"
ARTEFACT_ZONES = RACINE / "fr3d/articulations/zones_sous_couche.json"
ARTEFACT = RACINE / "fr3d/articulations/temoins_dans_zones.json"
LECTURE = zsc.LECTURE_PUBLIEE
# marche vers la peau le long de la normale du témoin : pas h/4, au plus RAYON_PEAU_CM
PAS_MARCHE_CM = H / 4
RAYON_PEAU_CM = 15.0
# zone de chaque module poseur (§ 4 : la pose ne fait bouger que J)
ZONE_DU_MODULE = {"B2_epaule": "aisselle.L", "B3_coude": "coude.L", "C1_hanche": "aine.L", "C2_genou": "genou.L"}
# le périmètre nommé (contrainte 1, contrainte 2 bis) : (module, côté, mouvement, paire), côté gauche calculé
NOMMES = {
    "contrainte_1/paume_thenar": ("A1_lombaire", "centre", "inclinaison_gauche",
                                  "FR2_sq_main_paume_thenar.L / D13_thigh.L"),
    "contrainte_2bis/majeur_bout": ("B5_main", "L", "majeur_mcp_flexion", "FR2_sq_main_majeur_bout.L / D13_thigh.L"),
    "contrainte_2bis/annulaire_bout": ("B5_main", "L", "annulaire_mcp_flexion",
                                       "FR2_sq_main_annulaire_bout.L / D13_thigh.L"),
    "contrainte_2bis/index_bout": ("B5_main", "L", "index_mcp_flexion", "FR2_sq_main_index_bout.L / D13_thigh.L"),
    "contrainte_2bis/paume_thenar": ("A1_lombaire", "centre", "inclinaison_gauche",
                                     "FR2_sq_main_paume_thenar.L / D13_thigh.L"),
}
REGLE_A_MESURER = (
    "FR3DV2-37, décision de Pepper du 13/12/2026 : un témoin nommé dont la position est ESTIMÉE et qui tombe dans une "
    "zone n'est pas sorti de la passe : il entre dans la liste des témoins à mesurer, avec ses poses, dans la phase de "
    "sa zone. Il reste marqué « estime » dans l'artefact et au verdict jusqu'à la mesure. Si la mesure le confirme "
    "dedans, il devient une contrainte nommée et la passe s'arrête sur cette zone : retour vers Pepper avant tout "
    "ajustement du plan de la zone — aucun élargissement, aucun déplacement de témoin")
# Préalable d'un témoin à mesurer dont la pose sort du modèle des DDL (doigts : module B5)
PREALABLE_B5 = (
    "la pose est une flexion MCP de doigt (module B5) : elle sort du modèle des DDL (elle ne fait pas bouger J) et ne "
    "peut pas être glissée dans la grille des autres poses. La mesurer demande de POSER B5 DANS LA SCÈNE de la phase. "
    "Conséquence : l'ossature montée comprend B5, donc la garde d'empreinte (contrainte 4, FR3DV2-31, "
    "fr3d.checks.empreinte_b5) s'applique à l'artefact de cette phase, qui doit écrire `parametres.B5` et dont la "
    "scène entre dans l'inventaire de la garde dans le commit qui pose l'artefact (SANS_EMPREINTE_ATTENDU reste vide)")
PORTE_A_MESURER = ("si la mesure confirme « dedans » : la passe s'arrête sur cette zone, le témoin devient une contrainte "
                   "nommée, retour vers Pepper avant tout ajustement du plan de la zone ; aucun élargissement, aucun "
                   "déplacement de témoin")
REGLE_M6 = ("M6 au verdict (§ 4 de docs/FR3DV2-24-sous-couche.md) pour toute entrée dont un témoin tombe dans une zone "
            "(peau au-dessus du témoin = nœud de zone, lecture attribuée) ; un témoin dehors n'y met pas son entrée ; "
            "un témoin sans position (ni mesurée ni estimée) l'y met par prudence")


# ------------------------------------------------------------------------------------------------ la règle (figée)
def m6_au_verdict(temoin: dict) -> bool:
    """La règle figée par tests/test_temoins_dans_zones.py : dedans -> M6 ; dehors -> pas M6 ; inconnu -> M6."""
    d = temoin.get("dans_la_zone")
    return True if d is None else bool(d)


def entree_au_verdict(temoins: list[dict]) -> bool:
    return any(m6_au_verdict(t) for t in temoins)


# Décision de Pepper du 13/12/2026 (FR3DV2-37, décision 2), figée par tests/test_temoins_dans_zones.py :
DECISION_POSITION_RELATIVE = (
    "FR3DV2-37, décision de Pepper du 13/12/2026 : la condition du § 4 n'est pas « la pose ne fait bouger que J » au "
    "sens des DDL actionnés, mais « la position relative des deux segments ne dépend que de J ». Une exclusion ne se "
    "justifie que par la géométrie, avec la butée comme preuve, jamais par la difficulté : les rotations d'épaule "
    "faites coude à 90° entrent dans la passe de l'aisselle")


def position_relative_ne_depend_que_de_J(q: dict | None, ddl_chemin, ddl_J) -> bool:
    """La règle de la passe (§ 4, lecture de la décision 2) : J est actionné, et aucun DDL du chemin d'os entre A et B
    autre que ceux de J ne l'est. Un DDL hors du chemin (le coude pour l'aisselle) ne change pas T_AB : la pose est
    incluse. Un DDL du chemin hors de J change la position relative sans J : la pose reste dehors. q = None (pose
    hors du modèle des DDL : doigts B5, C3, C4) : jamais dans la grille de la passe."""
    if q is None:
        return False
    bouges = {d for d, v in q.items() if v}
    return bool(bouges & set(ddl_J)) and not ((bouges & set(ddl_chemin)) - set(ddl_J))


# ------------------------------------------------------------------------------------------------ table
def entrees(table: dict):
    for mod, x in sorted(table["table"].items()):
        for c, y in sorted(x.items()):
            for mv, z in sorted(y.items()):
                for paire, e in sorted(z.items()):
                    yield mod, c, mv, paire, e


def pose_q(mod: str, c: str, e: dict, ddls: dict) -> dict | None:
    """La pose d'une entrée dans les DDL du modèle (§ 2.1), ou None si elle sort du modèle des DDL (B5 doigts, C3, C4 :
    articulations hors des quatre zones). Même lecture que fr3d/blender/enveloppes.pose_de_table pour A1/A4/B2/B3/B4
    (qui importe bpy), étendue à C1/C2."""
    p = e.get("pose") or {}
    q = {}

    def mettre(art, nom, val, cote):
        pre = f"{art}.{cote}." if cote in ("L", "R") else f"{art}."
        for i in (pre + n for n in ("flexion", "abduction", "rotation", "pronation", "inclinaison")):
            if i in ddls and ddls[i]["plus"] == nom:
                q[i] = float(val)
                return
            if i in ddls and ddls[i]["moins"] == nom:
                q[i] = -float(val)
                return
        raise SystemExit(f"{mod}/{c} : mouvement {nom} introuvable dans les DDL de {art}")
    if mod in ("A1_lombaire", "A4_cou") and isinstance(p.get("mouvements"), dict):
        for nom, val in p["mouvements"].items():
            mettre(mod[:2], nom, val, None)
        bras = p.get("bras")
        if isinstance(bras, dict):
            for art_c, txt in bras.items():
                art, cote = art_c.split(".")
                nom, val = txt.split()
                mettre(art, nom, val.rstrip("°"), cote)
        return q
    if mod in ("B2_epaule", "B3_coude", "B4_poignet") and isinstance(p.get("pose_a_la_butee"), dict):
        pb = p["pose_a_la_butee"]
        ep = pb.get("epaule", [])
        for nom, val in ([ep] if ep and isinstance(ep[0], str) else ep):
            mettre("B2", nom, val, c)
        if "coude" in pb:
            q[f"B3.{c}.flexion"] = float(pb["coude"])
        for k, i in (("prono", f"B4.{c}.pronation"), ("flexion", f"B4.{c}.flexion"),
                     ("inclinaison", f"B4.{c}.inclinaison")):
            if k in pb:
                q[i] = float(pb[k])
        return {k: v for k, v in q.items() if v != 0.0}
    if mod in ("C1_hanche", "C2_genou"):
        for nom, val in p.get("hanche", []):
            mettre("C1", nom, val, c)
        if "genou" in p:
            q[f"C2.{c}.flexion"] = float(p["genou"])   # signé : -0,5 = extension (hyperextension) de 0,5°
        return {k: v for k, v in q.items() if v != 0.0}
    return None


def sites_des_temoins(paire: str, e: dict) -> list[dict]:
    """[(rôle, pièce, os, site, point, normale)] : les témoins mesurés, ou les pièces de la paire si « à mesurer »."""
    from fr3d.checks.degagement import os_de_piece
    t = e.get("temoins")
    if isinstance(t, list):
        return [{"role": x["role"], "piece": x["piece"], "os": x["os"], "site": ce.os_vers_site(x["os"]),
                 "point": x["point_local"], "normale": x["normale_local"], "mesure": True} for x in t]
    out = []
    for role, piece in zip(("mobile", "fixe"), paire.split(" / ")):
        os_ = os_de_piece(piece)
        out.append({"role": role, "piece": piece, "os": os_, "site": ce.os_vers_site(os_), "point": None,
                    "normale": None, "mesure": False})
    return out


# ------------------------------------------------------------------------------------------------ zones (relues)
class Zones:
    """Les quatre zones de la lecture publiée, relues dans le cache : nœuds de zone et nœuds de peau par côté."""

    def __init__(self, cache: zsc.Cache, art: dict):
        self.cache, self.art = cache, art
        self.zones = {}
        for zone in zsc.ZONES:
            cle = zsc.cle_de_zone(zone)
            k = zsc.niveau_publie(art, cle)
            lu = zsc.lire_zone(cache, art, zone, k, LECTURE)
            cotes = {}
            for z in zsc.paires_de(zone):
                S = cache.segment(z)
                peau = S.candidat & (S.corps < H)
                cotes[z] = {"plages": lu["cotes"][z]["plages"], "zone": ce.de_rle(lu["cotes"][z]["plages"]),
                            "peau": {tuple(int(v) for v in n) for n in S.idx[peau]}}
            self.zones[zone] = {"paire": cle, "niveau": k, "ddl": cache.specs[cle]["ddl"], "cotes": cotes,
                                "axe": art["segments"][zsc.DISTAL[zone]]["carte"]["axe"],
                                "noms": art["segments"][zsc.DISTAL[zone]]["carte"]["noms_secteurs"]}

    def zones_du_site(self, site: str) -> list[str]:
        return [zn for zn, z in self.zones.items() if site in z["cotes"]]

    def profondeur(self, site: str, P: np.ndarray) -> np.ndarray:
        """Profondeur dans la silhouette posée par q_ref (positif dedans) de points du repère de l'os au repos."""
        return self.cache.sil.lire(zsc.appliquer(self.cache.T_ref(site), np.atleast_2d(P)))

    def vers_peau(self, site: str, p, n) -> tuple[np.ndarray | None, float | None]:
        """Le premier point, le long de la normale n depuis p, à moins de h sous la surface (None au-delà du rayon)."""
        p, n = np.asarray(p, float), np.asarray(n, float)
        n = n / np.linalg.norm(n)
        t = np.arange(0.0, RAYON_PEAU_CM + 1e-9, PAS_MARCHE_CM)
        P = p[None, :] + t[:, None] * n[None, :]
        prof = self.profondeur(site, P)
        ok = np.nonzero(prof < H)[0]
        if not len(ok):
            return None, None
        return P[ok[0]], float(t[ok[0]])

    def secteur(self, zone: str, site: str, p) -> dict:
        z = self.zones[zone]
        P0, u, L, e1, e2 = zsc.repere_axe(z["axe"])
        T = zsc.inv(self.cache.T_ref(zsc.DISTAL[zone])) @ self.cache.T_ref(site)
        x = zsc.appliquer(T, np.atleast_2d(np.asarray(p, float)))[0] - P0
        s = float(x @ u)
        r = x - s * u
        j = int(np.rint(math.atan2(float(r @ e2), float(r @ e1)) / (2 * math.pi / R["secteurs"]))) % R["secteurs"]
        return {"secteur": j, "nom": z["noms"][j], "s_cm": round(s, 3), "rayon_cm": round(float(np.linalg.norm(r)), 3)}

    def confronter(self, zone: str, site: str, p_peau) -> dict:
        """Le point de peau dans la zone ? marge signée à sa frontière (positif dedans), distance à la zone."""
        c = self.zones[zone]["cotes"][site]
        Zn = np.array(sorted(c["zone"]), float) * H
        hors = np.array(sorted(c["peau"] - c["zone"]), float) * H
        p = np.asarray(p_peau, float)
        d_zone = float(np.linalg.norm(Zn - p, axis=1).min()) if len(Zn) else math.inf
        d_hors = float(np.linalg.norm(hors - p, axis=1).min()) if len(hors) else math.inf
        noeud = tuple(int(v) for v in np.rint(p / H))
        dedans = noeud in c["zone"]
        return {"dans_la_zone": dedans, "noeud": list(noeud), "noeud_est_de_peau": noeud in c["peau"],
                "marge_signee_cm": round(d_hors if dedans else -d_zone, 3),
                "distance_a_la_zone_cm": round(0.0 if dedans else d_zone, 3)}


def temoin_estime_cuisse(zs: Zones, piece_bout: str, site_cuisse: str, pose: dict) -> dict:
    """Témoin « à mesurer » côté cuisse : la pièce du bout du doigt posée par B5 (bras au repos), son sommet le plus
    proche de l'ossature de la cuisse (champ d_A du cache), projeté sur l'ossature le long du gradient du champ."""
    from fr3d.checks import main as M
    posees = {n: m for n, _, m in M.poser(pose, "L")}
    V = np.array(posees[piece_bout].sommets, float)
    champ = zs.cache._champs[site_cuisse]
    d = champ.lire(V)
    i = int(np.argmin(d))
    v = V[i]
    g = np.array([(champ.lire(np.array([v + e]))[0] - champ.lire(np.array([v - e]))[0]) / (2 * H / 4)
                  for e in np.eye(3) * (H / 4)])
    g = g / np.linalg.norm(g)
    p = v - float(d[i]) * g
    return {"point": [round(float(x), 4) for x in p], "normale": [round(float(x), 4) for x in g],
            "d_ossature_cuisse_au_bout_cm": round(float(d[i]), 4), "sommet_du_bout": [round(float(x), 4) for x in v],
            "methode": "estimé : sommet de la pièce du bout (B5 posé, bras au repos) le plus proche de l'ossature de la "
                       "cuisse (champ d_A du cache), projeté le long du gradient ; normale = gradient"}


def confronter_temoin(zs: Zones, t: dict, seulement: str | None = None) -> dict:
    """Un témoin (point + normale, repère de l'os au repos) contre les zones de son site (ou la seule zone
    `seulement`, pour classer une entrée de la table dans la passe d'une zone)."""
    out = {"role": t["role"], "piece": t["piece"], "os": t["os"], "site": t["site"],
           "point": t["point"], "position": t.get("position", "mesurée" if t["mesure"] else None)}
    zones = zs.zones_du_site(t["site"]) if t["site"] else []
    if seulement is not None:
        zones = [z for z in zones if z == seulement]
    out["zones_du_site"] = zones
    if not zones:
        out.update({"dans_la_zone": False, "zone": None,
                    "raison": f"site {t['site']} : hors des paires des quatre zones (ni A ni B) — dehors par "
                              "construction, aucune sous-couche de ces zones ne le couvre"})
        return out
    if t["point"] is None:
        out.update({"dans_la_zone": None, "zone": None, "raison": "témoin « à mesurer » : pas de position"})
        return out
    prof = float(zs.profondeur(t["site"], np.array(t["point"]))[0])
    peau, t_peau = zs.vers_peau(t["site"], t["point"], t["normale"])
    out["profondeur_sous_la_peau_cm"] = round(prof, 3)
    out["peau_au_dessus"] = None if peau is None else {"point": [round(float(x), 4) for x in peau],
                                                       "le_long_de_la_normale_cm": round(t_peau, 3)}
    par_zone = {}
    for zn in zones:
        P = np.asarray(t["point"], float)
        Zn = np.array(sorted(zs.zones[zn]["cotes"][t["site"]]["zone"]), float) * H
        r = {"distance_3d_du_temoin_a_la_zone_cm": round(float(np.linalg.norm(Zn - P, axis=1).min()), 3)}
        # variante sans direction : le nœud de peau le plus proche du témoin
        pe = np.array(sorted(zs.zones[zn]["cotes"][t["site"]]["peau"]), float) * H
        proche = pe[int(np.argmin(np.linalg.norm(pe - P, axis=1)))]
        var = zs.confronter(zn, t["site"], proche)
        r["variante_peau_la_plus_proche"] = {"point": [round(float(x), 4) for x in proche], **var,
                                             "secteur": zs.secteur(zn, t["site"], proche)}
        if peau is not None:
            r.update(zs.confronter(zn, t["site"], peau))
            r["secteur"] = zs.secteur(zn, t["site"], peau)
            # prudence : dedans si l'une des deux lectures de la peau au-dessus du témoin est dedans
            r["dans_la_zone_le_long_de_la_normale"] = r["dans_la_zone"]
            r["dans_la_zone"] = bool(r["dans_la_zone"] or var["dans_la_zone"])
        else:
            r.update({"dans_la_zone": None, "raison": f"pas de peau à moins de {RAYON_PEAU_CM} cm le long de la normale"})
        par_zone[zn] = r
    out["par_zone"] = par_zone
    dedans = [zn for zn, r in par_zone.items() if r["dans_la_zone"]]
    inconnu = any(r["dans_la_zone"] is None for r in par_zone.values())
    out["dans_la_zone"] = True if dedans else (None if inconnu else False)
    out["zone"] = dedans[0] if dedans else None
    if not dedans and not inconnu:
        zn = min(par_zone, key=lambda x: par_zone[x]["distance_a_la_zone_cm"])
        out["zone_la_plus_proche"] = zn
        out["distance_a_la_zone_cm"] = par_zone[zn]["distance_a_la_zone_cm"]
    return out


# ------------------------------------------------------------------------------------------------ calcul
def recouper_zones_publiees(zs: Zones) -> dict:
    pub = json.loads(ARTEFACT_ZONES.read_text(encoding="utf-8"))
    out, ok = {}, pub.get("lecture_publiee") == LECTURE
    for zone, z in zs.zones.items():
        for site, c in z["cotes"].items():
            pp = pub["zones"][zone][LECTURE]["cotes"][site]
            egal = pp["plages"] == c["plages"]
            ok &= egal
            out[f"{zone}/{site}"] = {"noeuds_publies": pp["noeuds_zone"], "noeuds_relus": len(c["zone"]),
                                     "plages_egales": egal}
    return {"ok": bool(ok), "artefact": str(ARTEFACT_ZONES.relative_to(RACINE)).replace("\\", "/"), "zones": out}


def statut_entree(temoins: list[dict]) -> str:
    """« estime » dès qu'un témoin dans une zone n'a qu'une position estimée ; « sans_position » si l'un n'en a pas ;
    sinon « mesure ». Ce statut accompagne l'entrée jusqu'au verdict (jamais fondu dans un résultat)."""
    if any(t.get("position") == "estimée" and t["dans_la_zone"] for t in temoins):
        return "estime"
    if any(t["dans_la_zone"] is None for t in temoins):
        return "sans_position"
    return "mesure"


def temoins_a_mesurer(nommes: dict, tab: dict) -> list[dict]:
    """Décision 1 : les témoins nommés estimés qui tombent dans une zone, avec leur chiffre actuel, leurs poses, le
    préalable de leur mesure et la porte qui suit la mesure."""
    out = []
    for nom, n in nommes.items():
        for t in n["temoins"]:
            if t.get("position") != "estimée" or not t["dans_la_zone"]:
                continue
            r = t["par_zone"][t["zone"]]
            v = r["variante_peau_la_plus_proche"]
            m, c, mv, paire = n["entree"].split("/", 3)
            e = tab[(m, c, mv, paire)]
            course = e.get("course")   # B5 : « à mesurer » (chaîne) ; sinon {"angles_deg", "cm"}
            course = course.get("angles_deg") if isinstance(course, dict) else course
            out.append({
                "temoin": nom, "entree": n["entree"], "piece": t["piece"], "site": t["site"], "jeu_cm": n["jeu_cm"],
                "statut": "estime", "zone": t["zone"], "phase": t["zone"].split(".")[0],
                "chiffre_actuel": {
                    "le_long_de_la_normale": {"dans_la_zone": r["dans_la_zone_le_long_de_la_normale"],
                                              "marge_signee_cm": r["marge_signee_cm"], "secteur": r["secteur"]},
                    "peau_la_plus_proche": {"dans_la_zone": v["dans_la_zone"],
                                            "marge_signee_cm": v["marge_signee_cm"], "secteur": v["secteur"]}},
                "poses": {"module": m, "mouvement": mv, "pose_a_la_butee": e.get("pose"),
                          "butee_deg": e.get("butee_deg"), "course_deg": course,
                          "autres_articulations": "repos (la table ne pose que la MCP ; l'estimation est faite ainsi)"},
                "prealable": PREALABLE_B5 if m == "B5_main" else None,
                "porte": PORTE_A_MESURER})
    return out


def calculer(dossier_cache) -> dict:
    art = json.loads(zsc.ARTEFACT_ENVELOPPES.read_text(encoding="utf-8"))
    table = json.loads(TABLE.read_text(encoding="utf-8"))
    cache = zsc.Cache(dossier_cache)
    rec = zsc.recouper(cache, art, temoin_cuisse=True)
    out = {"ticket": "FR3DV2-37", "section": "§ 9.2 de docs/FR3DV2-24-sous-couche.md",
           "module": "fr3d/checks/temoins_dans_zones.py",
           "lecture": LECTURE, "decision_lecture": zsc.DECISION_LECTURE,
           "regle": {"marge_fixe_cm": R["marge_fixe_cm"], "seuil_cm": ce.seuil_fixe(), "h_cm": H,
                     "m6_au_verdict": REGLE_M6,
                     "dans_la_zone": "le point de PEAU au-dessus du témoin (première profondeur < h le long de la "
                                     "normale du témoin, silhouette posée par q_ref) a pour nœud le plus proche un nœud "
                                     "de la zone (lecture attribuée, niveau publié) ; OU (prudence) le nœud de peau le "
                                     "plus proche du témoin est un nœud de la zone",
                     "marge_signee": "positif dedans : distance au plus proche nœud de peau hors zone ; négatif "
                                     "dehors : moins la distance au plus proche nœud de zone (à h près)",
                     "poses_de_la_passe": "entrées dont un témoin est sur A ou B (os du témoin, ou des pièces si « à "
                                          "mesurer ») et dont la position relative des deux segments ne dépend que de "
                                          "J (J actionné ; aucun DDL du chemin d'os A–B hors de J actionné ; un DDL "
                                          "hors du chemin, comme le coude pour l'aisselle, est permis) — § 4",
                     "decision_position_relative": DECISION_POSITION_RELATIVE,
                     "temoins_a_mesurer": REGLE_A_MESURER},
           "cache": {"dossier": str(Path(dossier_cache)), "bundle_sha256": cache.meta.get("bundle_sha256"),
                     "q_ref": cache.q_ref},
           "recoupement": rec}
    if not rec["ok"]:
        return out
    zs = Zones(cache, art)
    rz = recouper_zones_publiees(zs)
    out["recoupement_zones"] = rz
    if not rz["ok"]:
        return out
    tab = {(m, c, mv, p): e for m, c, mv, p, e in entrees(table)}
    # 1. les témoins nommés
    nommes = {}
    for nom, cle in NOMMES.items():
        e = tab[cle]
        res = []
        for t in sites_des_temoins(cle[3], e):
            if t["point"] is None and t["site"] in {s for zn in zs.zones.values() for s in zn["cotes"]}:
                bout = cle[3].split(" / ")[0]
                est = temoin_estime_cuisse(zs, bout, t["site"], e["pose"])
                t = {**t, "point": est["point"], "normale": est["normale"], "position": "estimée"}
                r = confronter_temoin(zs, t)
                r["estimation"] = est
            else:
                r = confronter_temoin(zs, t)
            res.append(r)
        nommes[nom] = {"entree": "/".join(cle), "jeu_cm": e["cm"], "temoins": res,
                       "m6_au_verdict": entree_au_verdict(res), "statut": statut_entree(res)}
    out["temoins_nommes"] = nommes
    out["temoins_a_mesurer"] = temoins_a_mesurer(nommes, tab)
    # 2. les poses de la passe, par zone (toutes les entrées de la table, côté gauche et centre)
    ddls = cache.cin.ddls
    chemins = {zn: cache.cin.chemin(*zsc.paires_de(zn))[1] for zn in zs.zones}
    par_zone = {zn: {"paire": z["paire"], "ddl_J": z["ddl"], "ddl_chemin": chemins[zn], "poses": {},
                     "entrees_exclues": []} for zn, z in zs.zones.items()}
    for m, c, mv, paire, e in entrees(table):
        if c == "R":
            continue   # côté droit : miroir (les zones sont lues côté gauche)
        q = pose_q(m, c, e, ddls)
        temoins = sites_des_temoins(paire, e)
        for zn, z in zs.zones.items():
            sur = [t for t in temoins if t["site"] in z["cotes"]]
            if not sur:
                continue
            dans_passe = position_relative_ne_depend_que_de_J(q, chemins[zn], z["ddl"])
            res = [confronter_temoin(zs, t, seulement=zn) for t in sur]
            item = {"entree": f"{m}/{c}/{mv}/{paire}", "module": m, "mouvement": mv, "butee_deg": e.get("butee_deg"),
                    "jeu_cm": e.get("cm"), "temoins_sur_A_ou_B": res, "m6_au_verdict": entree_au_verdict(res)}
            if q:
                item["ddl_hors_chemin_actionnes"] = sorted(d for d, v in q.items() if v and d not in chemins[zn])
            if not dans_passe:
                bouges = {d for d, v in (q or {}).items() if v}
                autres = sorted((bouges & set(chemins[zn])) - set(z["ddl"]))
                item["raison"] = ("pose hors du modèle des DDL" if q is None else
                                  f"change la position relative sans J : {autres}" if autres else
                                  "J non actionné (position relative au repos)")
                par_zone[zn]["entrees_exclues"].append(item)
                continue
            k = ce.cle_pose(q)
            par_zone[zn]["poses"].setdefault(k, {"q": q, "entrees": []})["entrees"].append(item)
    for zn, z in par_zone.items():
        z["poses"] = [{"q": v["q"], "q_J": {d: x for d, x in v["q"].items() if d in z["ddl_J"]},
                       "ddl_hors_chemin_actionnes": sorted(d for d in v["q"] if d not in z["ddl_chemin"]),
                       "modules": sorted({x["module"] for x in v["entrees"]}),
                       "mouvements": sorted({x["mouvement"] for x in v["entrees"]}),
                       "butees_deg": sorted({x["butee_deg"] for x in v["entrees"] if x["butee_deg"] is not None}),
                       "m6_au_verdict": any(x["m6_au_verdict"] for x in v["entrees"]),
                       "temoin_dans_la_zone": any(t["dans_la_zone"] for x in v["entrees"]
                                                  for t in x["temoins_sur_A_ou_B"]),
                       "entrees": v["entrees"]} for _, v in sorted(z["poses"].items())]
        z["nombre_de_poses"] = len(z["poses"])
    out["poses_par_zone"] = par_zone
    # 3. contradiction à mettre en tête : un témoin dans une zone dont la pose n'est pas dans la passe
    out["temoins_dedans_hors_passe"] = [{"zone": zn, "entree": x["entree"], "raison": x["raison"],
                                         "jeu_cm": x["jeu_cm"]}
                                        for zn, z in par_zone.items() for x in z["entrees_exclues"]
                                        if any(t["dans_la_zone"] for t in x["temoins_sur_A_ou_B"])]
    out["temoins_sans_position_hors_passe"] = [{"zone": zn, "entree": x["entree"], "raison": x["raison"],
                                                "jeu_cm": x["jeu_cm"]}
                                               for zn, z in par_zone.items() for x in z["entrees_exclues"]
                                               if not any(t["dans_la_zone"] for t in x["temoins_sur_A_ou_B"])
                                               and any(t["dans_la_zone"] is None for t in x["temoins_sur_A_ou_B"])]
    # 4. les poses hors grille de chaque phase (témoins à mesurer, décision 1) et le verdict M6 avec son statut
    for x in out["temoins_a_mesurer"]:
        par_zone[x["zone"]].setdefault("poses_hors_grille", []).append(
            {"temoin": x["temoin"], "entree": x["entree"], "statut": x["statut"], "pose": x["poses"],
             "prealable": x["prealable"], "porte": x["porte"]})
    verdict = [{"origine": "temoin_nomme", "entree": n["entree"], "temoin": nom, "statut": n["statut"]}
               for nom, n in nommes.items() if n["m6_au_verdict"]]
    for zn, z in par_zone.items():
        for p in z["poses"]:
            for x in p["entrees"]:
                if x["m6_au_verdict"]:
                    verdict.append({"origine": "passe", "zone": zn, "entree": x["entree"], "jeu_cm": x["jeu_cm"],
                                    "statut": statut_entree(x["temoins_sur_A_ou_B"])})
    out["verdict_m6"] = verdict
    return out


def resume(out: dict) -> list[str]:
    L = []
    for nom, n in out["temoins_nommes"].items():
        for t in n["temoins"]:
            if t["dans_la_zone"]:
                r = t["par_zone"][t["zone"]]
                etat = f"DEDANS {t['zone']} s{r['secteur']['secteur']} marge {r['marge_signee_cm']} cm"
            elif t["dans_la_zone"] is None:
                etat = "INCONNU"
            elif t.get("par_zone"):
                etat = f"dehors, {t['distance_a_la_zone_cm']} cm de {t['zone_la_plus_proche']}"
            else:
                etat = "dehors (site hors des quatre paires)"
            L.append(f"{nom} [{n['jeu_cm']} cm] {t['role']} {t['piece']} ({t['site']}, {t['position']}) : {etat}")
    for zn, z in out["poses_par_zone"].items():
        L.append(f"{zn} : {z['nombre_de_poses']} pose(s) ajoutée(s) ; {len(z['entrees_exclues'])} entrée(s) exclue(s)")
        for p in z["poses"]:
            L.append(f"   {p['q']} {p['modules']} {p['mouvements']} butées {p['butees_deg']} "
                     f"témoin dans la zone : {p['temoin_dans_la_zone']}")
    for x in out["temoins_a_mesurer"]:
        cn = x["chiffre_actuel"]
        L.append(f"À MESURER [{x['statut']}] {x['temoin']} ({x['zone']}) : normale {cn['le_long_de_la_normale']['marge_signee_cm']}"
                 f" cm s{cn['le_long_de_la_normale']['secteur']['secteur']} ; au plus proche "
                 f"{cn['peau_la_plus_proche']['marge_signee_cm']} cm ; préalable B5 : {x['prealable'] is not None}")
    L.append(f"témoins dedans, pose hors passe : {len(out['temoins_dedans_hors_passe'])}")
    for x in out["temoins_dedans_hors_passe"]:
        L.append(f"   {x['zone']} {x['entree']} [{x['jeu_cm']} cm] : {x['raison']}")
    L.append(f"témoins sans position, pose hors passe : {len(out['temoins_sans_position_hors_passe'])}")
    for x in out["temoins_sans_position_hors_passe"]:
        L.append(f"   {x['zone']} {x['entree']} [{x['jeu_cm']} cm] : {x['raison']}")
    return L


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--cache", required=True, help="dossier env_cache d'un balayage (lu, jamais écrit)")
    p.add_argument("--ecrire", action="store_true", help=f"écrire {ARTEFACT.relative_to(RACINE)}")
    a = p.parse_args(argv)
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8")
    out = calculer(a.cache)
    print(json.dumps(out["recoupement"], ensure_ascii=False, indent=1))
    if not out["recoupement"]["ok"] or not out.get("recoupement_zones", {}).get("ok"):
        print("RECOUPEMENT ÉCHOUÉ : rien n'est écrit", file=sys.stderr)
        return 1
    print("\n".join(resume(out)))
    if a.ecrire:
        ARTEFACT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"écrit : {ARTEFACT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
