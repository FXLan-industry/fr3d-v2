"""FR3DV2-27 § 25 : le pouce couché en travers de la paume (Kapandji 10) — B5 le permet-il, et qu'est-ce qui bloque ?
(docs/FR3DV2-27-arche-palmaire-methode.md § 25). LECTURE SEULE : aucune butée, aucune longueur, aucun seuil, aucune
pièce de B5 n'est modifié ; les butées « relâchées » et la plaque « neutralisée » ne le sont QUE dans ce processus.

- Cible : la face palmaire de la main à la base de l'auriculaire — le centre de la MCP de l'auriculaire (emporté par sa
  phalange au repos : éventail installé compris), décalé de la face palmaire de la plaque de paume (w = +0,6 cm). La
  pulpe : le sommet le plus proche de la cible parmi les pièces `pouce_p2` et `pouce_bout` (os `pouce_p2`).
- Angle P1 / plan palmaire : asin(e · w), e = direction de P1 (centre MCP -> centre IP posés), + = palmaire.
- Point 1 : balayage des quatre angles du pouce (CMC flexion, CMC abduction, MCP, IP) DANS les butées actuelles, grille
  de 13 valeurs par angle (28 561 poses), puis recherche par motifs (pas divisés par 2, 6 fois) depuis les 8 meilleures.
- Point 2 : ordre d'atteinte des butées (descente gloutonne au pas de 1° depuis le repos), gain par butée relâchée seule
  (+10 / +20 / +40°), butée de flexion de la CMC poussée de 26,5 à 66,5° (pas de 2°) avec TOUTES les pénétrations
  (règles de `cm.interpenetrations`, sans la tolérance), et la même chose plaque de paume retirée (preuve).
- Deux modèles : `commite` (B5 tel que commité : MC1 37,6 / 23,8°, sans éventail ni arche) et `s24` (les hypothèses
  retenues au § 24 installées dans le processus : éventail k 31°, MC1 48 / 39°, arche engagée, pivot mobile — avec
  l'éminence thénar).

    python -m fr3d.checks.mesure_kapandji10 [--processus N]
"""
from __future__ import annotations

import itertools
import json
import math
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from fr3d.articulations import b5_main as B5
from fr3d.checks import main as cm
from fr3d.checks import pivot_mobile as PM
from fr3d.checks.collisions import collision, profondeur

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "fr3d/articulations/mesures_kapandji10.json"
CLES = ("cmc_flexion", "cmc_abduction", "pouce_mcp", "pouce_ip")
N_GRILLE = 13
MODELES = ("commite", "s24")
OS_POUCE = ("pouce_mc", "pouce_p1", "pouce_p2")

# Photo de Tony (montage 82c3784c…, 1922 × 2118 px ; panneaux séparés par des bandes grises à x 956-965, y 0-59) :
# panneau 1 = profil (x 10-955), panneau 2 = face (x 966-1911). Repères LUS à l'œil sur une grille de 50 / 100 px, en px
# DU PANNEAU (incertitude de pointage ~ ±15 px). Le dépôt est public : la photo n'est pas commitée, seuls ces repères.
PHOTO = {
    "fichier": "C:/ProgramData/Friday/images/82/82c3784c41e4b6bd9253ff05024ebd1cf333687f8eb1281623d669f8b034edf7.jpg",
    "panneaux_px": {"1_profil": [10, 60, 956, 2108], "2_face": [966, 60, 1912, 2108]},
    "face": {
        "bord_radial_paume_tete_mc2_px": [165, 1000], "bord_cubital_paume_tete_mc5_px": [795, 1050],
        "bout_pouce_px": [702, 1100], "ongle_pouce_px": [[570, 1045], [700, 1160]],
        "base_auriculaire_axe_px": [740, 1040], "bord_radial_base_auriculaire_px": [690, 1010],
        "mcp_pouce_px": [130, 1270],
        "note": "pouce gauche-droite de l'image (main droite, paume face à l'objectif) ; le pli palmaire distal est "
                "caché par le pouce : la cible se lit à la base de l'auriculaire"},
    "profil": {
        "contour_dorsal_pouce_px": [[300, 1200], [490, 1100], [640, 1085]],
        "pli_pouce_paume_px": [[180, 1260], [490, 1095]],
        "note": "vue dorso-radiale, PAS dans l'axe de P1 : P1 traverse la paume presque dans la ligne de visée, son "
                "angle hors du plan palmaire ne se mesure pas sur ce panneau ; il y est COMPATIBLE avec 0° (le "
                "pouce affleure le contour de la paume, aucun jour visible entre P1 et la paume)"},
}


def lecture_photo() -> dict:
    f = PHOTO["face"]
    larg = math.dist(f["bord_radial_paume_tete_mc2_px"], f["bord_cubital_paume_tete_mc5_px"])
    b, a = f["bout_pouce_px"], f["base_auriculaire_axe_px"]
    r = f["bord_radial_base_auriculaire_px"]
    return {"largeur_paume_tetes_mc_px": round(larg, 1),
            "bout_pouce_a_axe_auriculaire_largeurs": round(math.dist(b, a) / larg, 3),
            "bout_pouce_a_bord_radial_auriculaire_largeurs": round(math.dist(b, r) / larg, 3),
            "angle_p1_plan_palmaire_cible_deg": 0.0,
            "angle_p1_source": "Tony (P1 parallèle au plan palmaire) ; panneau 1 compatible, non mesurable (voir note)"}


# ------------------------------------------------------------------------------------------------------- le modèle
class Modele:
    def __init__(self, nom: str):
        self.nom = nom
        self.p = B5.PARAMS
        self.arche = None
        if nom == "s24":
            from fr3d.checks import arche_flexion as A
            from fr3d.checks import eventail as E
            from fr3d.checks import mesure_eventail as ME
            self.E = E
            self.p = ME._p(1.0, E.MC1_RETENU_DEG)
            self.arche = A.configurations()[ME.ARCHE]
            E.installer(E.K_RETENU_DEG, ME.amplitude_figee(1.0), self.arche)
        p = self.p
        self.dom = {"cmc_flexion": (-p.butee_cmc("extension"), p.butee_cmc("flexion")),
                    "cmc_abduction": (-p.butee_cmc("adduction"), p.butee_cmc("abduction")),
                    "pouce_mcp": (-p.butee_extension_deg, dict(p.butee_pouce)["pouce_mcp"]),
                    "pouce_ip": (-p.butee_extension_deg, dict(p.butee_pouce)["pouce_ip"])}
        self.butees = dict(self.dom)
        self.pieces = B5.pieces("L", p)
        r = B5.repere()
        self.W0, self.U, self.V, self.Wv = (np.array(r[k]) for k in ("W", "u", "v", "w"))
        self.cp = B5.centres_pouce(p)
        self.w_palmaire = max(PM.uvw(q)[2] for x in self.pieces if cm.nom_brut(x.nom) == "paume"
                              for q in x.maillage.sommets)
        m5 = PM.uvw(B5.transformations(None, p, "L")["auriculaire_p1"].point(B5.centres_doigt("auriculaire", p)["mcp"]))
        self.cible_uvw = (m5[0], m5[1], m5[2] + self.w_palmaire)
        self.cible = self.W0 + self.cible_uvw[0] * self.U + self.cible_uvw[1] * self.V + self.cible_uvw[2] * self.Wv
        self.pulpe = np.array([q for x in self.pieces if B5.os_de_piece(x) == "pouce_p2"
                               and cm.nom_brut(x.nom) in ("pouce_p2", "pouce_bout") for q in x.maillage.sommets])

    @staticmethod
    def pose(a) -> dict:
        return {"pouce": dict(zip(CLES, (float(x) for x in a)))}

    def uvw(self, x):
        d = np.asarray(x) - self.W0
        return [float(d @ self.U), float(d @ self.V), float(d @ self.Wv)]

    def mesures(self, a) -> dict:
        T = B5.transformations(self.pose(a), self.p, "L")
        t = T["pouce_p2"]
        pts = self.pulpe @ np.array(t.R).T + np.array(t.t)
        d = np.linalg.norm(pts - self.cible, axis=1)
        i = int(np.argmin(d))
        a1, b1 = np.array(T["pouce_p1"].point(self.cp["pouce_mcp"])), np.array(T["pouce_p1"].point(self.cp["pouce_ip"]))
        e = (b1 - a1) / np.linalg.norm(b1 - a1)
        return {"distance_cm": float(d[i]), "angle_p1_deg": math.degrees(math.asin(float(e @ self.Wv))),
                "pulpe_uvw": [round(x, 3) for x in self.uvw(pts[i])],
                "ecart_uvw_cm": [round(x - c, 3) for x, c in zip(self.uvw(pts[i]), self.cible_uvw)]}

    def f(self, a) -> list:
        m = self.mesures(a)
        return [float(x) for x in a] + [m["distance_cm"], m["angle_p1_deg"]]

    def posees(self, a, sans=()):
        if self.nom == "s24":
            out = self.E.pieces_posees(self.pose(a), self.arche, self.p)
        else:
            out = cm.poser(self.pose(a), "L", self.p, self.pieces)
        return [x for x in out if cm.nom_brut(x[0]) not in sans]

    def penetrations(self, a, sans=()) -> list:
        """Toutes les paires pénétrantes qui touchent un os du pouce, profondeur en cm. `commite` : règles de
        `cm.interpenetrations` SANS la tolérance manchon / plaque ; `s24` : `eventail.interpenetrations` (thénar compris)."""
        posees = self.posees(a, sans)
        out = []
        if self.nom == "s24":
            paires, _ = self.E.interpenetrations(posees)
            for x in paires:
                if any(s in x["os"] for s in OS_POUCE):
                    y, z = sorted(cm.nom_brut(n) for n in x["paire"].split(" / "))
                    out.append({"paire": f"{y} / {z}", "penetration_cm": x["penetration_cm"]})
            return sorted(out, key=lambda z: -z["penetration_cm"])
        excl = {tuple(sorted(x)) for x in cm.exclusions("L")}
        boites = [(n, o, m, m.boite()) for n, o, m in posees]
        for i, (na, oa, ma, ba) in enumerate(boites):
            for nb, ob, mb, bb in boites[i + 1:]:
                if oa == ob or not any(s in o for o in (oa, ob) for s in OS_POUCE):
                    continue
                par_piece = cm._par_piece(oa, ob, "L")
                if tuple(sorted((oa, ob))) in excl and not par_piece:
                    continue
                if par_piece and cm._piece_cmc(na, oa, nb, ob, "L"):
                    continue
                if any(ba[1][k] < bb[0][k] or bb[1][k] < ba[0][k] for k in range(3)):
                    continue
                if collision(ma, mb):
                    y, z = sorted((cm.nom_brut(na), cm.nom_brut(nb)))
                    out.append({"paire": f"{y} / {z}", "penetration_cm": round(profondeur(ma, mb), 4)})
        return sorted(out, key=lambda z: -z["penetration_cm"])

    def raffiner(self, a0, pas, it=6) -> list:
        a = np.array(a0, float)
        best = self.f(a)
        for _ in range(it):
            amelio = True
            while amelio:
                amelio = False
                for i, c in enumerate(CLES):
                    for s in (-1, 1):
                        b = a.copy()
                        b[i] = min(max(b[i] + s * pas[i], self.dom[c][0]), self.dom[c][1])
                        r = self.f(b)
                        if r[4] < best[4] - 1e-6:
                            a, best, amelio = b, r, True
            pas = [x / 2 for x in pas]
        return best


_M: list = [None]


def _init(nom):
    _M[0] = Modele(nom)


def _f(a):
    return _M[0].f(a)


def _raffiner(a):
    m = _M[0]
    return m.raffiner(a, [(m.dom[c][1] - m.dom[c][0]) / (N_GRILLE - 1) / 2 for c in CLES])


def tolerance_ok(x) -> bool:
    return x["paire"] == " / ".join(sorted(cm.PAIRE_TOLEREE)) and x["penetration_cm"] <= cm.SEUIL_MANCHON_PLAQUE_CM


def _arrondi(r):
    return {"angles_deg": dict(zip(CLES, (round(x, 2) for x in r[:4]))), "distance_cm": round(r[4], 3),
            "angle_p1_deg": round(r[5], 2)}


def analyse(nom: str, best: list) -> dict:
    """Ordre d'atteinte, butées relâchées, poussée de la flexion de CMC (avec / sans plaque) — dans CE processus."""
    m = Modele(nom)
    out = {"meilleure": {**_arrondi(best), **{k: v for k, v in m.mesures(best[:4]).items()
                                             if k in ("pulpe_uvw", "ecart_uvw_cm")},
                         "butees_atteintes": [c for i, c in enumerate(CLES)
                                              if min(abs(best[i] - x) for x in m.dom[c]) < 1e-6],
                         "penetrations": m.penetrations(best[:4])}}
    out["meilleure"]["bloquantes"] = [x for x in out["meilleure"]["penetrations"] if not tolerance_ok(x)]
    # ordre d'atteinte : descente gloutonne au pas de 1° depuis le repos, butées actives
    a, cur, ordre = np.zeros(4), m.f(np.zeros(4)), []
    for it in range(400):
        cand = []
        for i, c in enumerate(CLES):
            for s in (-1, 1):
                b = a.copy()
                b[i] = min(max(b[i] + s, m.dom[c][0]), m.dom[c][1])
                if not np.allclose(b, a):
                    cand.append((m.f(b), b))
        r, b = min(cand, key=lambda x: x[0][4])
        if r[4] >= cur[4] - 1e-6:
            break
        a, cur = b, r
        for i, c in enumerate(CLES):
            for j, lim in enumerate(m.dom[c]):
                if abs(a[i] - lim) < 1e-9 and not any(o["butee"] == f"{c}_{'min' if j == 0 else 'max'}" for o in ordre):
                    ordre.append({"butee": f"{c}_{'min' if j == 0 else 'max'}", "valeur_deg": lim, "pas": it + 1,
                                  "distance_cm": round(cur[4], 3), "angles_deg": [round(x, 1) for x in a]})
    out["ordre_atteinte"] = {"butees": ordre, "fin": _arrondi(cur), "pas": it}
    # chaque butée relâchée seule
    rel = {}
    for c, j in (("cmc_flexion", 1), ("cmc_abduction", 1), ("pouce_mcp", 1), ("pouce_ip", 1), ("cmc_abduction", 0)):
        for plus in (10.0, 20.0, 40.0):
            lo, hi = m.butees[c]
            m.dom[c] = (lo, hi + plus) if j else (lo - plus, hi)
            r = m.raffiner(best[:4], [2.0] * 4)
            m.dom[c] = m.butees[c]
            pen = m.penetrations(r[:4])
            rel[f"{c}_{'max' if j else 'min'}+{plus:g}"] = {**_arrondi(r), "gain_cm": round(best[4] - r[4], 3),
                                                            "penetrations": pen,
                                                            "bloquantes": [x for x in pen if not tolerance_ok(x)]}
    out["butee_relachee_seule"] = rel
    # toutes les butées relâchées du même δ
    tous = {}
    for d in (5.0, 10.0, 15.0, 20.0, 30.0):
        for c in CLES:
            m.dom[c] = (m.butees[c][0] - d, m.butees[c][1] + d)
        r = m.raffiner(best[:4], [2.0] * 4)
        tous[f"+{d:g}"] = {**_arrondi(r), "penetrations": m.penetrations(r[:4])}
    for c in CLES:
        m.dom[c] = m.butees[c]
    out["toutes_butees_relachees"] = tous
    # la flexion de la CMC poussée, avec et sans la plaque de paume
    pousse, a = [], best[:4]
    for hi in [m.butees["cmc_flexion"][1] + 2 * i for i in range(21)]:
        m.dom["cmc_flexion"] = (m.butees["cmc_flexion"][0], hi)
        r = m.raffiner(a, [2.0] * 4)
        a = r[:4]
        pen = m.penetrations(a)
        pousse.append({"butee_flexion_cmc_deg": hi, **_arrondi(r), "penetrations": pen,
                       "bloquantes": [x for x in pen if not tolerance_ok(x)],
                       "penetrations_sans_plaque": m.penetrations(a, sans=("paume",))})
    m.dom["cmc_flexion"] = m.butees["cmc_flexion"]
    out["flexion_cmc_poussee"] = pousse
    prem = next((x for x in pousse if x["bloquantes"]), None)
    out["premier_volume_atteint"] = None if prem is None else {
        "butee_flexion_cmc_deg": prem["butee_flexion_cmc_deg"], "paires": prem["bloquantes"],
        "sans_plaque": prem["penetrations_sans_plaque"]}
    atteinte = next((x for x in pousse if x["distance_cm"] <= 0.05), None)
    out["cible_atteinte"] = atteinte and {k: atteinte[k] for k in ("butee_flexion_cmc_deg", "angles_deg", "distance_cm",
                                                                   "angle_p1_deg", "penetrations")}
    return out


def _analyse(arg):
    return arg[0], analyse(*arg)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv
    n = int(a[a.index("--processus") + 1]) if "--processus" in a else 8
    t0 = time.time()
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RACINE, capture_output=True, text=True).stdout.strip()
    out = {"ticket": "FR3DV2-27", "section": "docs/FR3DV2-27-arche-palmaire-methode.md § 25", "commit": sha,
           "nature": "LECTURE SEULE : B5 n'est pas modifié ; butées relâchées et plaque retirée dans le processus "
                     "seulement ; pénétrations rapportées sans correction",
           "photo": {**PHOTO, "lecture": lecture_photo()}, "modeles": {}}
    best = {}
    for nom in MODELES:
        m = Modele(nom)
        grille = list(itertools.product(*[np.linspace(*m.dom[c], N_GRILLE) for c in CLES]))
        with Pool(n, initializer=_init, initargs=(nom,)) as pool:
            res = pool.map(_f, grille, chunksize=200)
            res.sort(key=lambda r: r[4])
            fins = sorted(pool.map(_raffiner, [r[:4] for r in res[:8]]), key=lambda r: r[4])
        best[nom] = fins[0]
        cap = {}
        arr = np.array(res)
        for c in (5.0, 10.0, 15.0):
            s = arr[np.abs(arr[:, 5]) <= c]
            cap[f"abs_p1_le_{c:g}"] = _arrondi(s[np.argmin(s[:, 4])].tolist()) if len(s) else None
        out["modeles"][nom] = {
            "butees_deg": m.dom, "cible_uvw": [round(x, 4) for x in m.cible_uvw], "w_face_palmaire_cm": m.w_palmaire,
            "mc1_neutre_deg": [m.p.pouce_neutre_radial_deg, m.p.pouce_neutre_palmaire_deg],
            "repos": {**_arrondi(m.f([0, 0, 0, 0])), "penetrations": m.penetrations([0, 0, 0, 0])},
            "balayage": {"grille": {c: [round(x, 3) for x in np.linspace(*m.dom[c], N_GRILLE)] for c in CLES},
                         "n_poses": len(res), "critere": "distance minimale pulpe -> cible (cm), départage : rien",
                         "dix_meilleures": [_arrondi(r) for r in res[:10]],
                         "raffinees": [_arrondi(r) for r in fins], "meilleure_sous_angle_p1": cap}}
        print(nom, "meilleure", _arrondi(best[nom]), round(time.time() - t0, 1), "s", flush=True)
    with Pool(min(n, 2), maxtasksperchild=1) as pool:   # un processus par modèle : `s24` s'installe dans le sien
        for nom, r in pool.imap_unordered(_analyse, [(nom, best[nom]) for nom in MODELES]):
            out["modeles"][nom].update(r)
            print(nom, "analyse faite", round(time.time() - t0, 1), "s", flush=True)
    out["duree_s"] = round(time.time() - t0, 1)
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"écrit {SORTIE} ({out['duree_s']} s)")


if __name__ == "__main__":
    main()
