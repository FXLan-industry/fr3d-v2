"""FR3DV2-24, phase 1 : enveloppes maximales des coques. Règle, cinématique, échantillonnage, et les huit contrôles de
l'artefact. Chaque contrôle a ses tests rouges (`test_rouge_*`) : le contrôle neutralisé, ils échouent
(docs/FR3DV2-24-enveloppes.md § 9)."""
from __future__ import annotations

import copy
import json
import math
import random
import re
import unittest
from pathlib import Path

from fr3d.checks import enveloppes as ce

RACINE = Path(__file__).resolve().parents[1]
DDL = ce.ddl_depuis_artefacts(RACINE)
CIN = ce.Cinematique(DDL)


# ------------------------------------------------------------------------------------------------ règle
class Regle(unittest.TestCase):
    def test_document_et_code_disent_la_meme_chose(self):
        doc = (RACINE / "docs/FR3DV2-24-enveloppes.md").read_text(encoding="utf-8")
        R = ce.REGLE
        for motif, v in ((r"pas \*\*h = ([\d,]+) cm\*\*", R["h_cm"]), (r"\*\*τ = ([\d,]+) cm\*\*", R["tau_cm"]),
                         (r"n_0 = ⌈L / (\d+)°⌉", R["pas_initial_deg"]), (r"`N_k = (\d+) · 2\^k`", R["n0_rd"]),
                         (r"reste ≥ \*\*(\d+) cm\*\*", R["crible_cm"]), (r"de `D = (\d+) cm`", R["portee_cm"]),
                         (r"volume\*\* de l'enveloppe ≤ \*\*(\d+) %\*\*", 100 * R["seuil_volume_relatif"]),
                         (r"carte des épaisseurs ≤ \*\*([\d,]+) cm\*\*", R["seuil_carte_cm"]),
                         (r"m_A = max\( ([\d,]+) cm", R["marge_min_cm"]), (r"bissection \((\d+) pas\)", R["bissections"])):
            m = re.search(motif, doc)
            self.assertIsNotNone(m, motif)
            self.assertAlmostEqual(float(m.group(1).replace(",", ".")), v, msg=motif)
        self.assertEqual(len(R["stations"]), 15)
        self.assertEqual(R["stations"][0], -0.2)
        self.assertEqual(R["stations"][-1], 1.2)
        self.assertEqual(ce.marge_couplee(0.0, 0.0), 0.25)
        self.assertEqual(ce.marge_couplee(0.2, 0.1), 0.4)
        self.assertEqual(ce.marge_couplee(0.05, 0.6), 0.6)

    def test_revision_5_document_et_code(self):
        doc = (RACINE / "docs/FR3DV2-24-enveloppes.md").read_text(encoding="utf-8")
        R = ce.REGLE
        for motif, v in ((r"`m = ([\d,]+) cm`\*\*, seuil", R["marge_fixe_cm"]),
                         (r"seuil `d_B − d_A ≥ ([\d,]+) cm`", ce.seuil_fixe()),
                         (r"\*\*99e centile\*\* de `\|s_k − s_\{k−1\}\|` ≤ \*\*([\d,]+) cm\*\*", R["seuil_champ_p99_cm"]),
                         (r"lu dans \*\*\[([−\d,]+) cm ; plafond\]\*\*", R["champ_suivi_bas_cm"])):
            m = re.search(motif, doc)
            self.assertIsNotNone(m, motif)
            self.assertAlmostEqual(float(m.group(1).replace(",", ".").replace("−", "-")), v, msg=motif)
        self.assertEqual(ce.marge(), 0.175)
        self.assertEqual(ce.seuil_fixe(), 0.35)
        self.assertEqual(R["borne_superieure"], {"cuisse.L": 5})   # un seul segment ; niveau 5 depuis FR3DV2-32 (§ 3.7)
        self.assertIn("main.L", R["reportes"])

    def test_statuts(self):
        conv = [{"k": 2, "volume_cm3": 10.0, "carte": _carte(1.0)},
                {"k": 3, "volume_cm3": 9.0, "carte": _carte(1.2), "champ_p99_cm": 0.1}]
        self.assertEqual(ce.statut("tibia.L", conv), "convergé")    # le volume (10 %) ne juge pas
        bouge = copy.deepcopy(conv)
        bouge[1]["champ_p99_cm"] = 0.3
        self.assertIsNone(ce.statut("tibia.L", bouge))
        self.assertIsNone(ce.statut("cuisse.L", bouge))             # pas à son essai (niveau 5)
        bouge[1]["k"] = 5
        self.assertIsNone(ce.statut("cuisse.L", bouge))             # à son essai, mais sans preuve de complétude
        with _preuve("cuisse.L"):
            self.assertEqual(ce.statut("cuisse.L", bouge), "borne supérieure")
            self.assertIsNone(ce.statut("tibia.L", bouge))          # non nommé dans la règle
        self.assertEqual(ce.statut("main.L", bouge), "reporté")

    def test_aucune_preuve_de_completude_a_ce_jour(self):
        self.assertEqual(ce.REGLE["preuves_de_completude"], {})

    def test_sites(self):
        s = ce.sites()
        self.assertEqual(len(s), 29)
        self.assertEqual(len(ce.segments_calcules()), 10)
        self.assertTrue(all(ce.est_segment(x) for x in ce.segments_calcules()))
        self.assertFalse(ce.est_segment("radius.L"))
        self.assertEqual(ce.site_d_element("thorax", "main", "fixe", "L", "index_p1"), "doigts.L")
        self.assertEqual(ce.site_d_element("thorax", "main", "fixe", "L", "main"), "main.L")
        self.assertEqual(ce.site_d_element("bassin", "fixe", "femur", "R"), "cuisse.R")
        self.assertEqual(ce.site_d_element("cervicales", "fixe", "fixe", None), "cou")
        self.assertEqual(ce.os_vers_site("FR2_os_humerus.L"), "bras.L")
        self.assertEqual(ce.os_vers_site("FR2_os_clavicule.R"), "thorax")
        self.assertEqual(ce.os_vers_site("FR2_os_index_p2.L"), "doigts.L")


# ------------------------------------------------------------------------------------------------ butées lues
class Butees(unittest.TestCase):
    def test_lues_dans_les_artefacts(self):
        b24 = json.loads((RACINE / "fr3d/articulations/mesures_b2_b4.json").read_text(encoding="utf-8"))
        self.assertEqual(DDL["B2.L.flexion"]["hi"], b24["butees_modules_deg"]["B2"]["L"]["flexion"])
        self.assertEqual(DDL["B2.L.flexion"]["lo"], -b24["butees_modules_deg"]["B2"]["L"]["extension"])
        self.assertEqual(DDL["B3.R.flexion"]["hi"], 145.0)
        self.assertEqual(DDL["B3.R.flexion"]["lo"], -1.0)
        self.assertAlmostEqual(DDL["A1.flexion"]["hi"], 82.0)
        self.assertAlmostEqual(DDL["A4.rotation"]["lo"], -81.124)
        self.assertEqual(DDL["B2.L.abduction"]["lo"], 0.0)
        self.assertEqual(len(DDL), 6 + 2 * 14)
        for d in DDL.values():
            self.assertLessEqual(d["lo"], 0.0)
            self.assertGreaterEqual(d["hi"], 0.0)
            self.assertIn(d["source"]["artefact"], ("fr3d/articulations/mesures_a1_a4.json",
                                                    "fr3d/articulations/mesures_b2_b4.json",
                                                    "fr3d/articulations/mesures_c1_c3.json",
                                                    "fr3d/articulations/mesures_c4.json"))


# ------------------------------------------------------------------------------------------------ cinématique
def _proche(A, B, tol=1e-9):
    return all(abs(A[i][j] - B[i][j]) <= tol for i in range(4) for j in range(4))


class Cinematique(unittest.TestCase):
    def test_rot4_convention(self):
        M = ce.rot4((1.0, 0.0, 0.0), (0.0, 0.0, 1.0), 90.0)
        p = ce.appliquer(M, (2.0, 0.0, 0.0))     # (1,0,0) + 90° autour de z de (1,0,0) -> (1,1,0)
        self.assertAlmostEqual(p[0], 1.0)
        self.assertAlmostEqual(p[1], 1.0)
        self.assertTrue(_proche(ce.mul(M, ce.inv_rigide(M)), ce.identite()))

    def test_repos_identite(self):
        for s in ce.sites():
            self.assertTrue(_proche(CIN.monde(s, {}), ce.identite()), s)

    def test_chemins(self):
        sites, ids = CIN.chemin("main.L", "cuisse.L")
        self.assertEqual(sites[0], "main.L")
        self.assertEqual(sites[-1], "cuisse.L")
        self.assertIn("bassin", sites)
        self.assertEqual(len(ids), 13)
        self.assertEqual(CIN.chemin("bras.L", "thorax")[1], ["B2.L.abduction", "B2.L.flexion", "B2.L.rotation"])
        self.assertEqual(CIN.chemin("main.L", "doigts.L")[1], [])
        self.assertEqual(CIN.chemin("radius.L", "avant_bras.L")[1], ["B4.L.pronation"])

    def test_relative_ne_depend_que_du_chemin(self):
        rnd = random.Random(1)
        q = {i: rnd.uniform(d["lo"], d["hi"]) for i, d in DDL.items()}
        _, ids = CIN.chemin("bras.L", "thorax")
        q_chemin = {i: q[i] for i in ids}
        self.assertTrue(_proche(CIN.relative("bras.L", "thorax", q), CIN.relative("bras.L", "thorax", q_chemin), 1e-9))

    def test_leviers_bornent_la_vitesse(self):
        """Révision 6 : |∂p/∂θ_j| ≤ G_j, vérifié par différences finies en des poses et des points tirés au hasard."""
        rnd = random.Random(6)
        for a, b in (("avant_bras.L", "bassin"), ("avant_bras.L", "cuisse.L"), ("bassin", "cuisse.L"),
                     ("cuisse.L", "tibia.L"), ("bras.L", "thorax"), ("avant_bras.L", "bras.L"), ("cuisse.L", "main.L")):
            _, ids = CIN.chemin(a, b)
            ids = [i for i in ids if i in ce.paires_calculees(CIN).get(" / ".join(sorted((a, b))), {"ddl": ids})["ddl"]]
            pts = [(rnd.uniform(-30, 30), rnd.uniform(-20, 15), rnd.uniform(40, 150)) for _ in range(6)]
            G = ce.leviers(CIN, a, b, ids, pts)
            for _ in range(15):
                q = {i: rnd.uniform(DDL[i]["lo"], DDL[i]["hi"]) for i in ids}
                for n, x in enumerate(pts):
                    p0 = ce.appliquer(CIN.relative(a, b, q), x)
                    for j, i in enumerate(ids):
                        dq = dict(q)
                        dq[i] = q[i] + (1e-4 if q[i] + 1e-4 <= DDL[i]["hi"] else -1e-4)
                        p1 = ce.appliquer(CIN.relative(a, b, dq), x)
                        v = math.dist(p0, p1) / math.radians(1e-4)
                        self.assertLessEqual(v, G[n][j] * (1 + 1e-6) + 1e-6, (a, b, i, q, x))

    def test_rouge_leviers_sous_estimes(self):
        # neutralisé (bras de levier mesuré au seul premier centre, sans la chaîne), la borne est violée
        _, ids = CIN.chemin("avant_bras.L", "bassin")
        ids = ce.paires_calculees(CIN)["avant_bras.L / bassin"]["ddl"]
        x = (18.0, -5.0, 85.0)
        q = {"A1.flexion": 60.0, "A1.inclinaison": 30.0, "A1.rotation": -40.0}
        A1 = [c for s in CIN.ascendants("avant_bras.L") for _, c, *_ in CIN.liens.get(s, (None, None, []))[2][:1]
              if s in ("lombaire_1", "lombaire_2", "lombaire_3", "thorax")]
        faux = min(math.dist(x, c) for c in A1) * 0.25        # une seule rotule, à sa part
        p0 = ce.appliquer(CIN.relative("avant_bras.L", "bassin", q), x)
        dq = dict(q, **{"A1.flexion": 60.0 + 1e-4})
        v = math.dist(p0, ce.appliquer(CIN.relative("avant_bras.L", "bassin", dq), x)) / math.radians(1e-4)
        self.assertGreater(v, faux)
        self.assertLessEqual(v, ce.leviers(CIN, "avant_bras.L", "bassin", ids, [x])[0][ids.index("A1.flexion")])

    def test_miroir(self):
        q = {"B2.L.flexion": 40.0, "B2.L.abduction": 30.0, "B2.R.flexion": 40.0, "B2.R.abduction": 30.0}
        p = ce.appliquer(CIN.monde("bras.L", q), (14.0, -6.0, 110.0))
        r = ce.appliquer(CIN.monde("bras.R", q), (-14.0, -6.0, 110.0))
        self.assertAlmostEqual(p[0], -r[0], places=9)
        self.assertAlmostEqual(p[1], r[1], places=9)
        self.assertAlmostEqual(p[2], r[2], places=9)


# ------------------------------------------------------------------------------------------------ zones
class Zones(unittest.TestCase):
    def test_les_zones_du_ticket(self):
        z = ce.zones_de_compression()
        for nom in ("aisselle.L", "aine.L", "genou.L", "bras_hanche.L", "coude.L", "taille", "cou"):
            self.assertIn(nom, z)
        P = ce.paires_de_compression()
        self.assertEqual(P["bras.L / thorax"]["zone"], "aisselle.L")
        self.assertEqual(P["cuisse.L / tibia.L"]["zone"], "genou.L")
        self.assertEqual(P["bassin / cuisse.L"]["zone"], "aine.L")
        self.assertNotIn("main.R / tete", P)        # le corps tranche : pas d'arbitrage
        self.assertNotIn("bras.L / bras.R", P)

    def test_bras_pendant_contre_la_hanche(self):
        ids = ce.paires_calculees(CIN)["bassin / bras.L"]["ddl"]
        self.assertEqual(ids, ["A1.flexion", "A1.inclinaison", "A1.rotation"])
        ids = ce.paires_calculees(CIN)["avant_bras.L / cuisse.L"]["ddl"]
        self.assertTrue(all(i.startswith(("A1.", "C1.L.")) for i in ids))

    def test_chaque_paire_touche_un_segment_calcule(self):
        calc = set(ce.segments_calcules())
        for p in ce.paires_calculees(CIN).values():
            self.assertTrue(p["a"] in calc or p["b"] in calc)


# ------------------------------------------------------------------------------------------------ échantillonnage
class Echantillonnage(unittest.TestCase):
    def _arts(self, ids):
        return ce.articulations_du_chemin(CIN, ids)

    def test_cardinal_et_emboitement(self):
        for a, b in (("bras.L", "thorax"), ("avant_bras.L", "bras.L"), ("main.L", "cuisse.L"), ("cuisse.L", "cuisse.R"),
                     ("main.L", "doigts.L"), ("pied.L", "tibia.L")):
            _, ids = CIN.chemin(a, b)
            prec = set()
            for k in range(3):
                P = ce.poses_paire(ids, DDL, k, {}, self._arts(ids))
                self.assertEqual(len(P), ce.cardinal_attendu(ids, DDL, k, self._arts(ids)), (a, b, k))
                cles = {ce.cle_pose(q) for q in P}
                self.assertTrue(prec <= cles, (a, b, k))     # niveaux emboîtés
                prec = cles
                for q in P:
                    for i, v in q.items():
                        self.assertGreaterEqual(v, DDL[i]["lo"] - 1e-9)
                        self.assertLessEqual(v, DDL[i]["hi"] + 1e-9)

    def test_grille_contient_les_butees(self):
        _, ids = CIN.chemin("bras.L", "thorax")
        P = {ce.cle_pose(q) for q in ce.poses_paire(ids, DDL, 0, {}, self._arts(ids))}
        for i in ids:
            for b in ("lo", "hi"):
                coin = {j: DDL[j][b] for j in ids}
                self.assertIn(ce.cle_pose(coin), P)
        self.assertLessEqual(ce.pas_max_deg(ids, DDL, 2), 6.0)

    def test_suite_rd(self):
        u = ce.suite_rd(5, 256)
        self.assertEqual(u[:100], ce.suite_rd(5, 100))
        for j in range(5):
            xs = sorted(p[j] for p in u)
            self.assertLess(max(b - a for a, b in zip(xs, xs[1:])), 0.05)   # bien répartie sur chaque axe


# ------------------------------------------------------------------------------------------------ RLE
class Plages(unittest.TestCase):
    def test_aller_retour_invariant_a_l_ordre(self):
        rnd = random.Random(3)
        s = {(rnd.randint(-5, 5), rnd.randint(-5, 5), rnd.randint(-5, 5)) for _ in range(300)}
        l1 = list(s)
        l2 = list(s)
        rnd.shuffle(l2)
        self.assertEqual(ce.rle(l1), ce.rle(l2))
        self.assertEqual(ce.de_rle(ce.rle(l1)), s)

    def test_interieurs(self):
        cube = {(i, j, k) for i in range(3) for j in range(3) for k in range(3)}
        self.assertEqual(ce.interieurs(cube), {(1, 1, 1)})


# ------------------------------------------------------------------------------------------------ artefact jouet
H = 0.5


def _cube(o, n=6):
    return {(o[0] + i, o[1] + j, o[2] + k) for i in range(n) for j in range(n) for k in range(n)}


def _carte(v=1.0):
    return [[v] * ce.REGLE["secteurs"] for _ in ce.REGLE["stations"]]


def art_jouet() -> dict:
    """Un artefact minimal mais complet : chaque segment = un cube de nœuds, la silhouette les contient, un voisin à
    côté ; tout est cohérent, chaque test rouge y casse une seule chose."""
    segs, sil = {}, set()
    for n, s in enumerate(ce.segments_calcules()):
        c = _cube((40 * n, 0, 200))
        sil |= {(i + a, j + b, k + d) for i, j, k in c for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1)}
        niveaux = [{"k": k, "volume_cm3": 27.0, "entame_noeuds": 10 + k, "noeuds": 216, "carte": _carte(),
                    **({"champ_p99_cm": 0.05} if k else {})} for k in range(3)]
        segs[s] = {"gabarit": {"plages": ce.rle(c), "noeuds": len(c), "seuil_cm": 0.35}, "volume_cm3": 27.0,
                   "marge_cm": 0.175, "convergence": {"niveaux": niveaux}, "carte": {"epaisseur_cm": _carte()},
                   "resume": {}, "provisoire": [], "statut": "convergé"}
        if s in ce.REGLE["reportes"]:
            segs[s].update({"statut": "reporté", "raison": ce.REGLE["reportes"][s]})
    pts = {s: [[1000.0, 1000.0, 1000.0]] for s in ce.sites()}
    paires = {}
    for cle, spec in ce.paires_calculees(CIN).items():
        ids = spec["ddl"]
        arts = ce.articulations_du_chemin(CIN, ids)
        ecartee = cle == "orteils.L / pied.L"      # une paire écartée au criblage, pour le contrôle
        niveaux = []
        for k in range(1 if ecartee else 3):
            n = ce.cardinal_attendu(ids, DDL, k, arts)
            niveaux.append({"k": k, "echantillons": n, "distinctes": n, "admissibles": n, "non_admissibles": 0,
                            "projetees": 0, "evaluees": n})
        paires[cle] = {"a": spec["a"], "b": spec["b"], "zone": spec["zone"], "ddl": ids,
                       "methode": (ce.methode(len(ids)) if ids else "repos"), "niveaux": niveaux, "retenue": not ecartee,
                       "repos_admissible": True, "temoins": [] if ecartee else [{}],
                       "marge_min_criblage_cm": 30.0 if ecartee else -1.0}
    return {"h_cm": H, "ddl": copy.deepcopy(DDL), "segments": segs, "silhouette": {"plages": ce.rle(sil)},
            "pose_reference": {"q": {}}, "ossature_points": pts, "paires": paires,
            "affinage_spatial": {"delta_grille_cm": 0.1},
            "recoupement": {"entrees": [{"cle": "X/L/flexion/a / b", "role": "mobile", "segment": "bras.L",
                                         "point_local": [40 * ce.segments_calcules().index("bras.L") * H - 0.3, 1.5,
                                                         101.25],
                                         "normale_local": [1.0, 0.0, 0.0], "cm": 10.0, "moitie_cm": 5.0,
                                         "epaisseur_cm": 2.5}]}}


TABLE_VIDE = {"table": {}}


class _preuve:
    """Le temps d'un test, une preuve de complétude jouet dans la règle (il n'en existe aucune à ce jour)."""

    def __init__(self, segment):
        self.segment = segment

    def __enter__(self):
        ce.REGLE["preuves_de_completude"][self.segment] = "preuve jouet"

    def __exit__(self, *exc):
        ce.REGLE["preuves_de_completude"].pop(self.segment, None)


class Jouet(unittest.TestCase):
    def test_vert(self):
        a = art_jouet()
        self.assertEqual(ce.controle_butees(a, RACINE)[1], [])
        self.assertEqual(ce.controle_non_vide(a)[1], [])
        self.assertEqual(ce.controle_silhouette(a, CIN)[1], [])
        self.assertEqual(ce.controle_penetration(a, CIN)[1], [])
        self.assertEqual(ce.controle_cardinalite(a, CIN)[1], [])
        self.assertEqual(ce.controle_convergence(a)[1], [])
        self.assertEqual(ce.controle_marge(a)[1], [])
        self.assertEqual(ce.controle_recoupement(a, TABLE_VIDE)[1], [])


class RougeButees(unittest.TestCase):
    def test_rouge_borne_recopiee_fausse(self):
        a = art_jouet()
        a["ddl"]["B2.L.rotation"]["lo"] = -70.0     # la cible, pas la butée mesurée (61,969)
        self.assertTrue(any("B2.L.rotation" in e for e in ce.controle_butees(a, RACINE)[1]))

    def test_rouge_ddl_absent(self):
        a = art_jouet()
        del a["ddl"]["C4.L.extension"]
        self.assertTrue(ce.controle_butees(a, RACINE)[1])


class RougeNonVide(unittest.TestCase):
    def test_rouge_gabarit_vide(self):
        a = art_jouet()
        a["segments"]["cou"]["gabarit"] = {"plages": [], "noeuds": 0, "seuil_cm": 0.35}
        self.assertTrue(any("vide" in e for e in ce.controle_non_vide(a)[1]))

    def test_reporte_peut_etre_vide(self):
        a = art_jouet()
        a["segments"]["main.L"]["gabarit"] = {"plages": [], "noeuds": 0, "seuil_cm": 0.35}
        self.assertEqual(ce.controle_non_vide(a)[1], [])

    def test_rouge_segment_absent(self):
        a = art_jouet()
        del a["segments"]["cou"]
        self.assertTrue(ce.controle_non_vide(a)[1])

    def test_rouge_carte_incomplete(self):
        a = art_jouet()
        a["segments"]["tete"]["carte"]["epaisseur_cm"].pop()
        self.assertTrue(ce.controle_non_vide(a)[1])


class RougeSilhouette(unittest.TestCase):
    def test_rouge_noeud_hors_silhouette(self):
        a = art_jouet()
        g = ce.de_rle(a["segments"]["thorax"]["gabarit"]["plages"]) | {(5000, 0, 0)}
        a["segments"]["thorax"]["gabarit"]["plages"] = ce.rle(g)
        self.assertTrue(any("thorax" in e for e in ce.controle_silhouette(a, CIN)[1]))


class RougePenetration(unittest.TestCase):
    def test_rouge_ossature_du_voisin_dans_l_enveloppe(self):
        a = art_jouet()
        n = sorted(ce.segments_calcules()).index("bras.L")
        a["ossature_points"]["thorax"].append([(40 * n + 3) * H, 3 * H, 203 * H])   # au cœur du cube du bras
        self.assertTrue(any("thorax" in e and "bras.L" in e for e in ce.controle_penetration(a, CIN)[1]))

    def test_rouge_enveloppe_du_voisin_dans_l_enveloppe(self):
        a = art_jouet()
        n = sorted(ce.segments_calcules()).index("bras.L")
        g = ce.de_rle(a["segments"]["thorax"]["gabarit"]["plages"]) | {(40 * n + 2, 2, 202)}
        a["segments"]["thorax"]["gabarit"]["plages"] = ce.rle(g)
        self.assertTrue(ce.controle_penetration(a, CIN)[1])


class RougeCardinalite(unittest.TestCase):
    def test_rouge_echantillons_manquants(self):
        a = art_jouet()
        a["paires"]["bras.L / thorax"]["niveaux"][2]["echantillons"] -= 1
        self.assertTrue(ce.controle_cardinalite(a, CIN)[1])

    def test_rouge_comptes_incoherents(self):
        a = art_jouet()
        a["paires"]["bras.L / thorax"]["niveaux"][1]["projetees"] = 5
        self.assertTrue(ce.controle_cardinalite(a, CIN)[1])

    def test_rouge_niveau_retenu_trop_grossier(self):
        a = art_jouet()
        a["paires"]["bras.L / thorax"]["niveaux"] = a["paires"]["bras.L / thorax"]["niveaux"][:2]
        self.assertTrue(any("niveau 1" in e for e in ce.controle_cardinalite(a, CIN)[1]))

    def test_rouge_repos_non_admissible(self):
        a = art_jouet()
        a["paires"]["bras.L / thorax"]["repos_admissible"] = False
        self.assertTrue(ce.controle_cardinalite(a, CIN)[1])

    def test_rouge_paire_ecartee_sans_criblage(self):
        a = art_jouet()
        a["paires"]["orteils.L / pied.L"]["marge_min_criblage_cm"] = 1.0
        self.assertTrue(ce.controle_cardinalite(a, CIN)[1])

    def test_rouge_paire_hors_zone(self):
        a = art_jouet()
        a["paires"]["main.L / tete"] = copy.deepcopy(a["paires"]["bras.L / thorax"])
        self.assertTrue(any("zones" in e for e in ce.controle_cardinalite(a, CIN)[1]))

    def test_rouge_paire_de_zone_oubliee(self):
        a = art_jouet()
        del a["paires"]["cuisse.L / tibia.L"]
        self.assertTrue(any("manquantes" in e for e in ce.controle_cardinalite(a, CIN)[1]))

    def test_rouge_bras_balaye_contre_la_hanche(self):
        a = art_jouet()
        a["paires"]["bassin / bras.L"]["ddl"] = CIN.chemin("bassin", "bras.L")[1]   # l'épaule balayée en plus
        self.assertTrue(any("zone" in e for e in ce.controle_cardinalite(a, CIN)[1]))


class RougeConvergence(unittest.TestCase):
    def test_rouge_emboitement_rompu(self):
        a = art_jouet()
        a["segments"]["cuisse.L"]["convergence"]["niveaux"][2]["entame_noeuds"] = 3
        self.assertTrue(any("décroît" in e for e in ce.controle_convergence(a)[1]))

    def test_rouge_ne_converge_pas(self):
        a = art_jouet()
        a["segments"]["tibia.L"]["convergence"]["niveaux"][2]["carte"] = _carte(1.6)
        self.assertTrue(any("convergence" in e for e in ce.controle_convergence(a)[1]))

    def test_rouge_champ_instable(self):
        a = art_jouet()
        a["segments"]["pied.L"]["convergence"]["niveaux"][2]["champ_p99_cm"] = 0.4   # carte stable, champ qui bouge
        self.assertTrue(any("convergence" in e for e in ce.controle_convergence(a)[1]))

    def test_rouge_champ_non_mesure(self):
        a = art_jouet()
        del a["segments"]["pied.L"]["convergence"]["niveaux"][2]["champ_p99_cm"]
        self.assertTrue(any("convergence" in e for e in ce.controle_convergence(a)[1]))

    def test_rouge_geometrique_retiree(self):
        a = art_jouet()
        nv = a["segments"]["pied.L"]["convergence"]["niveaux"]
        nv[1]["carte"], nv[2]["carte"] = _carte(2.0), _carte(2.4)   # 1 puis 0,4 cm : « géométrique » de la révision 4
        self.assertTrue(any("convergence" in e for e in ce.controle_convergence(a)[1]))

    def test_rouge_borne_superieure_non_nommee(self):
        a = art_jouet()
        nv = a["segments"]["tibia.L"]["convergence"]["niveaux"]
        nv[2]["carte"], nv[2]["k"] = _carte(1.6), 4
        a["segments"]["tibia.L"]["statut"] = "borne supérieure"
        self.assertTrue(any("tibia.L" in e for e in ce.controle_convergence(a)[1]))

    def test_borne_superieure_de_la_cuisse_a_son_essai(self):
        a = art_jouet()
        nv = a["segments"]["cuisse.L"]["convergence"]["niveaux"]
        nv.append({"k": 5, "volume_cm3": 26.0, "entame_noeuds": 20, "noeuds": 200, "carte": _carte(1.6),
                   "champ_p99_cm": 0.6})
        a["segments"]["cuisse.L"]["statut"] = "borne supérieure"
        # sans preuve de complétude (correction de Pepper) : rouge, la carte la plus fine n'est pas sûre
        self.assertTrue(any("cuisse.L" in e for e in ce.controle_convergence(a)[1]))
        with _preuve("cuisse.L"):
            self.assertTrue(any("preuve" in e for e in ce.controle_convergence(a)[1]))   # preuve absente de l'artefact
            a["segments"]["cuisse.L"]["preuve_de_completude"] = "preuve jouet"
            self.assertEqual(ce.controle_convergence(a)[1], [])
            a["segments"]["cuisse.L"]["statut"] = "convergé"        # statut écrit ≠ statut redonné
            self.assertTrue(ce.controle_convergence(a)[1])

    def _bouge(self):
        a = art_jouet()
        nv = a["segments"]["avant_bras.L"]["convergence"]["niveaux"]
        c = _carte(1.0)
        c[5][3] = 2.1        # t = 0,3 secteur 3 : 2,1 -> 1,0 cm
        nv[1]["carte"] = c
        a["segments"]["avant_bras.L"]["statut"] = "convergé sur preuve"
        a["segments"]["avant_bras.L"]["preuve_de_completude"] = {
            "version": 2, "toutes_paires_finies": True,
            "niveau": 2, "paires": {"avant_bras.L / bassin": {"cellules_evaluees": 1000, "finie": True}},
            "cases": [{"t": 0.3, "secteur": 3, "contre_exemples": 0, "noeuds_non_prouves": 0, "e_n_cm": 1.0,
                       "e_bas_cm": 0.95}]}
        return a

    def test_rouge_preuve_avec_noeuds_non_prouves(self):
        # correction de s_bas : un nœud dont la borne n'a pas été calculée ne soutient aucun statut
        a = self._bouge()
        a["segments"]["avant_bras.L"]["preuve_de_completude"]["cases"][0]["noeuds_non_prouves"] = 2
        self.assertTrue(any("avant_bras.L" in e for e in ce.controle_convergence(a)[1]))

    def test_rouge_preuve_paire_non_finie(self):
        # le cas réel du 2026-12-08 : budget sauté sur la première paire, les autres jamais évaluées
        a = self._bouge()
        p = a["segments"]["avant_bras.L"]["preuve_de_completude"]
        p["paires"]["avant_bras.L / bassin"]["finie"] = False
        p["paires"]["avant_bras.L / cuisse.L"] = {"cellules_evaluees": 0, "finie": False, "non_evaluee": True}
        self.assertTrue(any("avant_bras.L" in e for e in ce.controle_convergence(a)[1]))

    def test_rouge_preuve_ancienne_s_bas_au_seuil(self):
        # preuve d'avant la correction (pas de version 2) : s_bas démarrait au seuil, elle ne vaut rien
        a = self._bouge()
        del a["segments"]["avant_bras.L"]["preuve_de_completude"]["version"]
        self.assertTrue(any("avant_bras.L" in e for e in ce.controle_convergence(a)[1]))

    def test_converge_sur_preuve(self):
        self.assertEqual(ce.controle_convergence(self._bouge())[1], [])

    def test_rouge_preuve_qui_oublie_une_case(self):
        a = self._bouge()
        a["segments"]["avant_bras.L"]["convergence"]["niveaux"][1]["carte"][6][0] = 1.85   # une autre case bouge
        self.assertTrue(any("avant_bras.L" in e for e in ce.controle_convergence(a)[1]))

    def test_rouge_preuve_avec_contre_exemple(self):
        a = self._bouge()
        a["segments"]["avant_bras.L"]["preuve_de_completude"]["cases"][0]["contre_exemples"] = 1
        self.assertTrue(any("avant_bras.L" in e for e in ce.controle_convergence(a)[1]))

    def test_rouge_preuve_intervalle_trop_large(self):
        a = self._bouge()
        a["segments"]["avant_bras.L"]["preuve_de_completude"]["cases"][0]["e_bas_cm"] = 0.6
        self.assertTrue(any("avant_bras.L" in e for e in ce.controle_convergence(a)[1]))

    def test_rouge_preuve_vide(self):
        a = self._bouge()
        a["segments"]["avant_bras.L"]["preuve_de_completude"]["paires"] = {}
        self.assertTrue(any("avant_bras.L" in e for e in ce.controle_convergence(a)[1]))

    def _prudent(self):
        """avant_bras.L : la case t = 0,3 secteur 3 bouge ; ses deux nœuds sont non prouvés, ils sortent du gabarit."""
        a = art_jouet()
        e = a["segments"]["avant_bras.L"]
        nv = e["convergence"]["niveaux"]
        c = _carte(1.0)
        c[5][3] = 2.1
        nv[1]["carte"] = c
        nv[2]["carte"][5][3] = 0.0
        e["carte"]["epaisseur_cm"][5][3] = 0.0
        g = sorted(ce.de_rle(e["gabarit"]["plages"]))
        sortis, gardes = g[:2], g[2:]
        e["gabarit"] = {"plages": ce.rle(gardes), "noeuds": len(gardes), "seuil_cm": 0.35}
        e["statut"] = ce.STATUT_NON_CONVERGE
        e["prudence_appliquee"] = ce.PRUDENCE_POCHES
        e["prudence"] = {"niveau": 2, "poches": [{"t": 0.3, "secteur": 3, "e_prudente_cm": 0.0,
                                                  "statut_poche": ce.POCHE_CONTACT, "raison": "épaisseur 0,00 cm",
                                                  "noeuds": [
            {"noeud": list(n), "valeur_prudente_cm": None, "statut": "non prouvé", "sort": True} for n in sortis]}]}
        return a

    def _deux_poches(self):
        """Une poche à 0,00 cm dans la grille (contact mesuré) et une poche qui garde 0,4 cm (non prouvée)."""
        a = self._prudent()
        e = a["segments"]["avant_bras.L"]
        nv = e["convergence"]["niveaux"]
        nv[1]["carte"][7][9] = 1.35
        nv[2]["carte"][7][9] = 0.4
        e["carte"]["epaisseur_cm"][7][9] = 0.0
        e["prudence"]["poches"].append({"t": 0.5, "secteur": 9, "e_prudente_cm": 0.0, "statut_poche": ce.POCHE_PRUDENCE,
                                        "raison": "paire cuisse.L / avant_bras.L jamais évaluée", "noeuds": []})
        return a

    def test_deux_statuts_distincts(self):
        self.assertEqual(ce.controle_convergence(self._deux_poches())[1], [])

    def test_rouge_contact_mesure_sur_une_case_non_nulle(self):
        # « contact mesuré » sur une case que la grille garde à 0,4 cm : faux, le contact n'est pas observé
        a = self._deux_poches()
        a["segments"]["avant_bras.L"]["prudence"]["poches"][1]["statut_poche"] = ce.POCHE_CONTACT
        self.assertTrue(any("statut" in e for e in ce.controle_convergence(a)[1]))

    def test_rouge_contact_observe_appele_non_prouve(self):
        a = self._deux_poches()
        a["segments"]["avant_bras.L"]["prudence"]["poches"][0]["statut_poche"] = ce.POCHE_PRUDENCE
        self.assertTrue(any("statut" in e for e in ce.controle_convergence(a)[1]))

    def test_rouge_poche_sans_raison(self):
        a = self._deux_poches()
        a["segments"]["avant_bras.L"]["prudence"]["poches"][1]["raison"] = ""
        self.assertTrue(any("raison" in e for e in ce.controle_convergence(a)[1]))

    def test_prudence_valide(self):
        self.assertEqual(ce.controle_convergence(self._prudent())[1], [])

    def test_rouge_prudence_garde_un_noeud_non_prouve(self):
        a = self._prudent()
        a["segments"]["avant_bras.L"]["prudence"]["poches"][0]["noeuds"][0]["sort"] = False
        self.assertTrue(any("avant_bras.L" in e for e in ce.controle_convergence(a)[1]))

    def test_rouge_prudence_noeud_sorti_encore_dans_le_gabarit(self):
        a = self._prudent()
        e = a["segments"]["avant_bras.L"]
        n = tuple(e["prudence"]["poches"][0]["noeuds"][0]["noeud"])
        g = ce.de_rle(e["gabarit"]["plages"]) | {n}
        e["gabarit"] = {"plages": ce.rle(g), "noeuds": len(g), "seuil_cm": 0.35}
        self.assertTrue(any("gabarit" in x for x in ce.controle_convergence(a)[1]))

    def test_rouge_prudence_sur_champ_instable(self):
        a = self._prudent()
        a["segments"]["avant_bras.L"]["convergence"]["niveaux"][2]["champ_p99_cm"] = 0.3
        self.assertTrue(any("avant_bras.L" in e for e in ce.controle_convergence(a)[1]))

    def test_rouge_prudence_oublie_une_poche(self):
        a = self._prudent()
        a["segments"]["avant_bras.L"]["convergence"]["niveaux"][1]["carte"][6][0] = 1.85
        self.assertTrue(any("avant_bras.L" in e for e in ce.controle_convergence(a)[1]))

    def test_rouge_prudence_carte_publiee_differente(self):
        a = self._prudent()
        a["segments"]["avant_bras.L"]["carte"]["epaisseur_cm"][5][3] = 1.0
        self.assertTrue(any("avant_bras.L" in e for e in ce.controle_convergence(a)[1]))

    def test_rouge_reporte_sans_raison(self):
        a = art_jouet()
        del a["segments"]["main.L"]["raison"]
        self.assertTrue(any("raison" in e for e in ce.controle_convergence(a)[1]))


class RougeMarge(unittest.TestCase):
    def test_rouge_marge_sous_la_formule(self):
        a = art_jouet()
        a["segments"]["bras.L"]["marge_cm"] = 0.1
        a["segments"]["bras.L"]["gabarit"]["seuil_cm"] = 0.2
        self.assertTrue(ce.controle_marge(a)[1])

    def test_rouge_marge_couplee(self):
        a = art_jouet()
        a["segments"]["avant_bras.L"]["marge_cm"] = 0.7       # l'ancienne marge 2 Δt : plus la règle
        a["segments"]["avant_bras.L"]["gabarit"]["seuil_cm"] = 1.4
        self.assertTrue(ce.controle_marge(a)[1])

    def test_rouge_seuil_non_applique(self):
        a = art_jouet()
        a["segments"]["bras.L"]["gabarit"]["seuil_cm"] = 0.0
        self.assertTrue(ce.controle_marge(a)[1])


class RougeRecoupement(unittest.TestCase):
    def test_rouge_enveloppe_plus_large_que_le_degagement(self):
        a = art_jouet()
        a["recoupement"]["entrees"][0]["epaisseur_cm"] = 5.6
        self.assertTrue(ce.controle_recoupement(a, TABLE_VIDE)[1])

    def test_rouge_gabarit_plus_large_que_le_degagement(self):
        a = art_jouet()
        a["recoupement"]["entrees"][0]["moitie_cm"] = 0.5   # le gabarit (cube de 3 cm) traverse
        a["recoupement"]["entrees"][0]["epaisseur_cm"] = 0.5
        self.assertTrue(ce.controle_recoupement(a, TABLE_VIDE)[1])

    def test_garde_fou_le_controle_8_refuse_encore_une_paire_de_compression(self):
        """§ 7.5 : le contrôle 8 n'a pas été restreint ; il doit toujours refuser une contradiction à une paire de
        compression (cuisse.L / doigts.L, bras contre la hanche), dans le domaine balayé (A1 seule)."""
        a = art_jouet()
        n = ce.segments_calcules().index("cuisse.L")
        a["recoupement"]["entrees"] = [{"cle": "A1_lombaire/centre/inclinaison_gauche/doigts / cuisse", "role": "fixe",
                                         "segment": "cuisse.L", "point_local": [40 * n * H - 0.3, 1.5, 101.25],
                                         "normale_local": [1.0, 0.0, 0.0], "cm": 0.8, "moitie_cm": 0.4,
                                         "epaisseur_cm": 2.05}]
        self.assertTrue(any("cuisse.L" in e for e in ce.controle_recoupement(a, TABLE_VIDE)[1]))

    def _retraits_table(self):
        """La tête paie deux poses de la table : un nœud retiré par les deux, un par la seule entrée 2 (§ 7.6)."""
        a = art_jouet()
        e = a["segments"]["tete"]
        e["carte"]["axe"] = [[0.0, 0.0, 95.0], [0.0, 0.0, 110.0]]
        g = sorted(ce.de_rle(e["gabarit"]["plages"]))
        n1, n2 = g[0], g[1]
        e["gabarit"] = {"plages": ce.rle(g[2:]), "noeuds": len(g) - 2, "seuil_cm": 0.35}
        k2, k3 = "B2_epaule/L/abduction/D13_forearm.L / D13_head", "B2_epaule/L/flexion/D13_forearm.L / D13_head"
        e["poses_hors_balayage"] = {
            "entrees": [{"entree": k2, "paire": "avant_bras.L / tete", "noeuds": [list(n1), list(n2)]},
                        {"entree": k3, "paire": "avant_bras.L / tete", "noeuds": [list(n1)]},
                        {"entree": "B2_epaule/R/rien/x", "paire": "avant_bras.R / tete", "noeuds": []}],
            "noeuds_retires": [{"noeud": list(n), "entrees": ent, "statut_case": ce.POCHE_TABLE,
                                "case": ce.case_du_noeud(n, H, e["carte"]["axe"])}
                               for n, ent in ((n1, [k2, k3]), (n2, [k2]))]}
        e["prudence_appliquee"] = ce.PRUDENCE_TABLE
        return a

    def test_retraits_traces_par_pose_et_par_case(self):
        a = self._retraits_table()
        self.assertEqual(ce.controle_recoupement(a, TABLE_VIDE)[1], [])
        self.assertEqual(ce.controle_convergence(a)[1], [])

    def test_rouge_noeud_retire_par_une_pose_de_la_table_encore_la(self):
        a = self._retraits_table()
        e = a["segments"]["tete"]
        g = ce.de_rle(e["gabarit"]["plages"]) | {tuple(e["poses_hors_balayage"]["noeuds_retires"][0]["noeud"])}
        e["gabarit"] = {"plages": ce.rle(g), "noeuds": len(g), "seuil_cm": 0.35}
        self.assertTrue(any("tete" in x for x in ce.controle_recoupement(a, TABLE_VIDE)[1]))

    def test_rouge_retraits_hors_balayage_sans_le_champ_prudence(self):
        a = self._retraits_table()
        a["segments"]["tete"]["prudence_appliquee"] = "aucune"     # « convergé » seul cacherait le retrait
        self.assertTrue(any("prudence" in x for x in ce.controle_convergence(a)[1]))

    def test_rouge_noeud_retire_sans_sa_case(self):
        a = self._retraits_table()
        del a["segments"]["tete"]["poses_hors_balayage"]["noeuds_retires"][1]["case"]
        self.assertTrue(any("case" in x for x in ce.controle_recoupement(a, TABLE_VIDE)[1]))

    def test_rouge_case_fausse(self):
        a = self._retraits_table()
        n = a["segments"]["tete"]["poses_hors_balayage"]["noeuds_retires"][1]
        n["case"] = [1.2, (n["case"][1] + 8) % 16] if n["case"] else [1.2, 0]
        self.assertTrue(any("case" in x for x in ce.controle_recoupement(a, TABLE_VIDE)[1]))

    def test_rouge_statut_de_case_confondu(self):
        # la marge à une pose de la table est MESURÉE : « non prouvée » serait faux
        a = self._retraits_table()
        a["segments"]["tete"]["poses_hors_balayage"]["noeuds_retires"][0]["statut_case"] = ce.POCHE_PRUDENCE
        self.assertTrue(any("statut" in x for x in ce.controle_recoupement(a, TABLE_VIDE)[1]))

    def test_rouge_noeud_attribue_a_une_entree_qui_ne_le_retire_pas(self):
        a = self._retraits_table()
        a["segments"]["tete"]["poses_hors_balayage"]["noeuds_retires"][1]["entrees"].append(
            "B2_epaule/L/flexion/D13_forearm.L / D13_head")
        self.assertTrue(any("entrées" in x for x in ce.controle_recoupement(a, TABLE_VIDE)[1]))

    def test_trois_statuts_distincts(self):
        self.assertEqual(len({ce.POCHE_CONTACT, ce.POCHE_PRUDENCE, ce.POCHE_TABLE}), 3)

    def test_rouge_pose_couverte_qui_contredit(self):
        a = art_jouet()
        a["recoupement"]["classement_controle_8"] = [{"entree": "X", "segment": "thorax", "cas": 0, "noeuds_retires": 3}]
        self.assertTrue(ce.controle_recoupement(a, TABLE_VIDE)[1])

    def test_cas_0_qui_ne_retire_rien(self):
        a = art_jouet()
        a["recoupement"]["classement_controle_8"] = [{"entree": "X", "segment": "thorax", "cas": 0, "noeuds_retires": 0}]
        self.assertEqual(ce.controle_recoupement(a, TABLE_VIDE)[1], [])

    def test_rouge_cas_0_sans_decompte(self):
        a = art_jouet()
        a["recoupement"]["classement_controle_8"] = [{"entree": "X", "segment": "thorax", "cas": 0}]
        self.assertTrue(ce.controle_recoupement(a, TABLE_VIDE)[1])

    def test_rouge_temoin_de_la_table_oublie(self):
        table = json.loads((RACINE / "fr3d/articulations/degagements.json").read_text(encoding="utf-8"))
        a = art_jouet()
        self.assertTrue(any("non recoupé" in e for e in ce.controle_recoupement(a, table)[1]))

    # FR3DV2-32 : plus aucun échec attendu déclaré. Le mécanisme reste (un dictionnaire NON VIDE nomme des témoins
    # admis non recoupés) ; le ré-ouvrir sans mesure est un défaut. La preuve de sortie du témoin de pronation est faite
    # sur l'artefact versionné (Artefact.test_temoin_de_pronation_recoupe_fr3dv2_32).
    def test_marqueur_fr3dv2_32_retire(self):
        self.assertEqual(ce.TEMOINS_NON_RECOUPES_ATTENDUS, {})

    def test_echec_attendu_nomme_et_tout_autre_manquant_reste_une_erreur(self):
        c = ("autre/L/x/p / q", "fixe")
        a = art_jouet()
        orig = ce.entrees_recoupement
        try:
            ce.entrees_recoupement = lambda t: [c]
            ce.TEMOINS_NON_RECOUPES_ATTENDUS = {c: "test"}
            lignes, err = ce.controle_recoupement(a, {"table": {}})
            self.assertTrue(any("ÉCHEC ATTENDU" in x for x in lignes))
            self.assertEqual(err, [])
            ce.entrees_recoupement = lambda t: [c, ("encore/L/y/p / q", "fixe")]
            _, err = ce.controle_recoupement(a, {"table": {}})
            self.assertEqual(len(err), 1)
            self.assertIn("1 témoin(s) de la table non recoupé(s)", err[0])
            # un témoin nommé qui EST recoupé est un succès inattendu : le marqueur doit être retiré
            a["recoupement"]["entrees"] = list(a["recoupement"].get("entrees", [])) + [
                {"cle": c[0], "role": c[1], "segment": "hors_gabarit", "epaisseur_cm": None,
                 "moitie_cm": 1.0, "cm": 2.0}]
            ce.entrees_recoupement = lambda t: [c]
            err = ce.controle_recoupement(a, {"table": {}})[1]
            self.assertTrue(any("succès inattendu" in e for e in err), err)
        finally:
            ce.TEMOINS_NON_RECOUPES_ATTENDUS = {}
            ce.entrees_recoupement = orig


# ------------------------------------------------------------------------------------------------ l'artefact versionné
@unittest.skipUnless((RACINE / ce.ARTEFACT).is_file(), "artefact d'enveloppes absent")
class Artefact(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.art = json.loads((RACINE / ce.ARTEFACT).read_text(encoding="utf-8"))

    def test_vue_regeneree(self):
        self.assertEqual((RACINE / ce.VUE).read_text(encoding="utf-8"), ce.vue_texte(self.art))

    def test_rouge_vue_perimee(self):
        a = copy.deepcopy(self.art)
        a["segments"]["bras.L"]["marge_cm"] += 1
        self.assertNotEqual((RACINE / ce.VUE).read_text(encoding="utf-8"), ce.vue_texte(a))

    def test_sans_erreur_de_scene(self):
        self.assertEqual(self.art["erreurs"], [])
        self.assertLess(self.art["concordance_cinematique"]["ecart_max"], ce.TOLERANCE_CINEMATIQUE_CM)
        self.assertGreater(self.art["verification_exacte"]["distance_min_cm"], 0.0)

    def test_temoin_de_pronation_recoupe_fr3dv2_32(self):
        """FR3DV2-32 : `B4_poignet/L/pronation/…cmc_manchon.L / …hanche_coque_haut.L` était l'échec attendu (cuisse.L,
        champ p99 0,2508 cm au pas 3 → 4, au-dessus de 0,25). Au niveau 5 le p99 tombe à 0,0713 cm (carte 0,15 cm) :
        cuisse.L converge, le témoin est recoupé et le marqueur retiré. Preuve directe sur l'artefact versionné, et non
        sur la présence d'une entrée dans le dictionnaire."""
        c = ("B4_poignet/L/pronation/FR2_sq_main_pouce_cmc_manchon.L / FR2_sq_hanche_coque_haut.L", "fixe")
        cles = {(r["cle"], r["role"]) for r in self.art["recoupement"]["entrees"]}
        self.assertIn(c, cles)
        self.assertNotIn(c, ce.TEMOINS_NON_RECOUPES_ATTENDUS)
        table = json.loads((RACINE / "fr3d/articulations/degagements.json").read_text(encoding="utf-8"))
        self.assertEqual(ce.controle_recoupement(self.art, table)[1], [])

    def test_cuisse_L_converge_au_niveau_5(self):
        """FR3DV2-32 : le niveau 5 est publié et juge le pas 4 → 5 ; le p99 (0,0713 cm) et la carte (0,15 cm) sont
        sous les seuils, la borne est 5 et le statut est `convergé`."""
        seg = self.art["segments"]["cuisse.L"]
        nv = seg["convergence"]["niveaux"]
        self.assertEqual([n["k"] for n in nv][-2:], [4, 5])
        self.assertAlmostEqual(nv[-2]["champ_p99_cm"], 0.2508, places=4)     # pas 3 → 4 : la cause de la borne
        self.assertAlmostEqual(nv[-1]["champ_p99_cm"], 0.0713, places=4)     # pas 4 → 5 : ce qui fait converger
        self.assertLessEqual(seg["convergence"]["variation_carte_cm"], ce.REGLE["seuil_carte_cm"])
        self.assertEqual(seg["statut"], "convergé")
        self.assertEqual(self.art["regle"]["borne_superieure"], {"cuisse.L": 5})
        self.assertEqual(self.art["plan"]["essais_regle_d_arret"]["cuisse.L"]["k"], 5)


if __name__ == "__main__":
    unittest.main()
