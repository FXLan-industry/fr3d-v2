"""Scène FR3DV2-4, étape 7 — B5 mains montées sur l'ossature entière (Dummy 13 + A1, A4, B2, B3, B4, C1 à C4), la main
de Dummy 13 RETIRÉE : contacts avec le corps, jeu main–cuisse avec la nouvelle main (avant / après), jeux du poignet
B4 avec la nouvelle main (avant / après), dégagement par butée de chaque charnière, sol, corps des planches.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/scene_mains.py -- \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 --bundle <dossier>/human_base_meshes_bundle.blend \
        --sortie out/scene_mains/scene.blend --mesures fr3d/articulations/mesures_b5.json

Ce que fait le script, dans l'ordre :
1. ossature (comme fr3d/blender/scene_orteils.py : `scc.elements`) ; la main de Dummy 13 (`D13_hand.*`, coupée comme
   à l'étape 3) est gardée À PART, pour les mesures « avant » ; les pièces de B5 (Python) sont posées sur l'os `main`
   de B4 et, chacune, sur son os de doigt ;
2. butées de chaque charnière de B5 MESURÉES sur ses maillages (fr3d.checks.main, comme le build), des deux côtés ;
3. repos, bras pendants : aucun contact main / corps ; jeu main–cuisse, main de Dummy 13 (avant) et B5 (après) ;
4. poignet B4 à chacune de ses butées (épaule au repos, coude à 90°, comme l'étape 3) : main / avant-bras, poignet /
   corps, main / corps, avec la main de Dummy 13 (avant) et avec B5 (après) ;
5. trois poses de main, coude à 90° des deux côtés : main ouverte, poing (fin de course : la paume ou les butées),
   pince pouce–index bout à bout (résolue) : aucun contact main / corps ; sol ;
6. dégagement de chaque butée (FR3DV2-24) : distance minimale de ce que la charnière porte au reste de la main (os qui
   partagent un axe exclus, liste écrite) et au corps, paire nommée ;
7. corps des planches (une pose par planche, face et trois-quarts), ligne de comparaison Dummy 13 / B5 à la même
   échelle, caméras, .blend (produit) et artefact JSON (versionné).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from fr3d import conventions as cv  # noqa: E402
from fr3d.articulations import b4_poignet as B4  # noqa: E402
from fr3d.articulations import b5_main as B5  # noqa: E402
from fr3d.blender import cadre_scene as cs  # noqa: E402
from fr3d.blender import exploration_dummy13 as ex  # noqa: E402
from fr3d.blender import jambes as jb  # noqa: E402
from fr3d.blender import scene_colonne_cou as scc  # noqa: E402
from fr3d.blender import scene_epaule_poignet as sep  # noqa: E402
from fr3d.blender import scene_jambes as sj  # noqa: E402
from fr3d.checks import main as cm  # noqa: E402
from fr3d.checks import poignet as cp  # noqa: E402
from fr3d.checks.ossature import SCENES  # noqa: E402
from fr3d.checks.ossature import declaration as declaration_ossature  # noqa: E402
from fr3d.exploration import dummy13 as d13  # noqa: E402
from fr3d.render.planches import VUES  # noqa: E402

COTES = ("L", "R")
H = d13.TAILLE_REFERENCE_CM
RESOLUTION = (2880, 1640)
PART_COMPARAISON = 0.50     # gros plan de comparaison des mains (passe du pied) : voir le cadre « comparaison_face »
COUDE_POSES_DEG = 90.0
# Deux positions du bras pour chaque pose de main : coude à 90° (comme le poignet, étape 3) et bras pendants écartés
# de 20° (abduction d'épaule) — la position des planches : le plan de flexion des doigts est celui de la vue de face.
BRAS = {"coude_90": {"coude": COUDE_POSES_DEG}, "abduction_20": {"epaule": ("abduction", 20.0)}}
BRAS_PLANCHES = "abduction_20"
ART_B2_B4 = RACINE / "fr3d/articulations/mesures_b2_b4.json"
DROITE_SCENE = SCENES["fr3d/articulations/mesures_b5.json"]["droite"]   # « miroir » (FR3DV2-4 étape 8, PR A)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--refs", required=True)
    p.add_argument("--bundle", required=True)
    p.add_argument("--sortie", required=True)
    p.add_argument("--mesures", required=True)
    return p.parse_args(argv)


def v3(v):
    return [round(float(x), 4) for x in v]


def m4(T: B5.Rigide) -> np.ndarray:
    M = np.eye(4)
    M[:3, :3] = np.array(T.R)
    M[:3, 3] = np.array(T.t)
    return M


# ------------------------------------------------------------------------------------ éléments
def elements_b5(mat) -> list:
    """Le constructeur commun (FR3DV2-4 étape 8, PR B : B5 remontée dans scc.elements) ; groupe « main_b5 » ici. Bases
    identité (`au_repos=False`) : ici, toute la pose de main — repos compris — est dans `matrices_mains`."""
    return scc.elements_b5(mat, groupe="main_b5", au_repos=False)


def matrices_mains(mains=None) -> dict:
    """{côté: {os de B5: matrice 4 × 4}} de la pose de main de chaque côté ; côté sans pose : la main AU REPOS,
    `B5.transformations_repos` (FR3DV2-26 : la même source que le constructeur commun)."""
    mains = mains or {}
    return {c: {o: m4(T) for o, T in (B5.transformations(mains[c], cote=c) if mains.get(c)
                                      else B5.transformations_repos(cote=c)).items()} for c in COTES}


def matrices(bras=None, mains=None) -> tuple:
    Mt = scc.matrices_tronc(None, None, {})
    Mb = {c: sep.matrices(c, (bras or {}).get(c, {})) for c in COTES}
    Mj = scc.matrices_jambes(None)
    return Mt, Mb, Mj, matrices_mains(mains)


def matrice(e, M) -> np.ndarray:
    Mt, Mb, Mj, Th = M
    X = scc.matrice_element(e, Mt, Mb, Mj)
    if hasattr(e, "os_b5"):
        X = X @ Th[e.cote][e.os_b5]
    return X


def poser(els, bras=None, mains=None) -> dict:
    M = matrices(bras, mains)
    return {e.nom: sep.Solide(e, e.monde(matrice(e, M))) for e in els}


def est_main(e) -> bool:
    return hasattr(e, "os_b5") or e.nom.startswith("D13_hand.")


def contacts_main_corps(sol) -> list[str]:
    """Une pièce de main (B5 ou Dummy 13) contre une pièce d'un autre niveau (corps, autre bras)."""
    cle = lambda e: (e.tronc, e.bras, e.jambe, e.cote if (e.bras, e.jambe) != ("fixe", "fixe") else None)  # noqa: E731
    mains = sorted((s for s in sol.values() if est_main(s.el)), key=lambda s: s.el.nom)
    autres = sorted((s for s in sol.values() if not est_main(s.el)), key=lambda s: s.el.nom)
    out = []
    for a in mains:
        for b in autres:
            if cle(a.el) != cle(b.el) and a.touche(b):
                out.append(f"{a.el.nom} / {b.el.nom}")
    return out


def point_bas(sol) -> dict:
    z, n = min(((float(s.co[:, 2].min()), s.el.nom) for s in sol.values()), key=lambda x: (x[0], x[1]))
    return {"z_cm": round(z, 4), "piece": n}


# ------------------------------------------------------------------------------------ mesures
def jeu_main_cuisse(sol, c, main) -> dict:
    """La main (pièces données) contre la cuisse (membrure de Dummy 13, la paire de l'étape 4) et contre le corps."""
    cuisse = [sol[n] for n in (f"D13_thigh.{c}",) if n in sol]
    d, p = sep.distance(main, cuisse)
    corps = [sol[n] for v in cp.cibles_poignet(c).values() for n in v if n in sol]
    dc, pc = sep.distance(main, corps)
    return {"cuisse_cm": d, "paire_cuisse": p, "corps_cm": dc, "paire_corps": pc}


def poignet_a_la_butee(sol, c, mains) -> dict:
    """Mêmes mesures que scene_epaule_poignet (étape 3, PR A de l'étape 5) ; `mains` : les pièces de la main."""
    main_ = mains + [s for s in sol.values() if s.el.cote == c and ("_poignet_fut_main" in s.el.nom
                                                                    or "_poignet_col_main" in s.el.nom)]
    return main_


def mesurer_poignet(els, butees_b4, version: str) -> dict:
    out = {}
    for c in COTES:
        out[c] = {}
        for mv, (cle, sg) in sep.POIGNET.items():
            pose = {"coude": 90.0, cle: sg * butees_b4[c][mv]}
            sol = poser(els, {c: pose})
            mains = [s for s in sol.values() if s.el.cote == c and est_main(s.el)]
            main_ = poignet_a_la_butee(sol, c, mains)
            fixes = ("avant_bras",) if mv in ("pronation", "supination") else ("avant_bras", "radius")
            avb = [s for s in sol.values() if s.el.cote == c and s.el.bras in fixes]
            dm, pm = sep.distance(main_, avb)
            poing = [s for s in sol.values() if s.el.cote == c and s.el.bras in cp.NIVEAUX_POIGNET
                     and s.el.groupe in ("membre", "main_b5")]
            par = {}
            for k, noms in cp.cibles_poignet(c).items():
                dk, pk = sep.distance(poing, [sol[n] for n in noms if n in sol])
                par[k] = {"cm": dk, "paire": pk}
            kmin = min(par, key=lambda k: (math.inf if par[k]["cm"] is None else par[k]["cm"], k))
            mn = [s for s in poing if s.el.bras in cp.NIVEAUX_MAIN]
            dmc, pmc = sep.distance(mn, [sol[n] for v in cp.cibles_poignet(c).values() for n in v if n in sol])
            out[c][mv] = {"butee_deg": butees_b4[c][mv], "main": version,
                          "distances_cm": {"main_avant_bras": dm, "poignet_corps": par[kmin]["cm"], "main_corps": dmc},
                          "paires_les_plus_proches": {"main_avant_bras": pm, "poignet_corps": par[kmin]["paire"],
                                                      "main_corps": pmc},
                          "poignet_corps_par_cible": par}
    return out


def degagement_butee(els, c, joint, sens, butee) -> dict:
    """La charnière seule à sa butée (bras pendant) : ce qu'elle porte contre le reste de la main (os qui partagent un
    axe exclus) et contre le corps ; segment = contre tout le reste de la main, pièces de la charnière exclues."""
    sg = 1.0 if sens == "flexion" else -1.0
    pose_main = cm._pose_joint(joint, sg * butee)
    sol = poser(els, None, {c: pose_main})
    aval = set(B5.os_aval(B5.os_du_joint(joint)))
    excl = {tuple(sorted(x)) for x in cm.exclusions(c)}
    on = lambda o: cv.nom_os(o, c)  # noqa: E731
    mob = [s for s in sol.values() if getattr(s.el, "os_b5", None) in aval and s.el.cote == c]
    reste = [s for s in sol.values() if hasattr(s.el, "os_b5") and s.el.cote == c and s.el.os_b5 not in aval
             and not any(tuple(sorted((on(s.el.os_b5), on(o)))) in excl for o in aval)]
    d_main, p_main = sep.distance(mob, reste)
    corps = [s for s in sol.values() if not est_main(s.el) and not (s.el.cote == c and s.el.bras == "main")]
    d_corps, p_corps = sep.distance(mob, corps)
    propre = f"FR2_sq_main_{joint}_"
    seg = [s for s in sol.values() if hasattr(s.el, "os_b5") and s.el.cote == c and s.el.os_b5 not in aval
           and not s.el.nom.startswith(propre)]
    mob_seg = [s for s in mob if not s.el.nom.startswith(propre)]
    d_seg, p_seg = sep.distance(mob_seg, seg)
    k = min((("main", d_main, p_main), ("corps", d_corps, p_corps)),
            key=lambda x: (math.inf if x[1] is None else x[1], x[0]))
    return {"butee_deg": butee, "distance_cm": k[1], "paire": k[2], "cible": k[0], "pose": pose_main,
            "par_cible": {"main": {"cm": d_main, "paire": p_main}, "corps": {"cm": d_corps, "paire": p_corps}},
            "segment_cm": d_seg, "segment_paire": p_seg, "sol": point_bas(sol)}


# ------------------------------------------------------------------------------------ scène
class Cout:
    """Coût de chaque étape de la scène (FR3DV2-4 étape 8, PR A, point 4) : durée et compteurs BVH
    (fr3d.blender.scene_epaule_poignet.COMPTEURS)."""

    def __init__(self):
        self.t0 = time.perf_counter()
        self.etapes = {}

    def mesurer(self, nom, f, *args, **kw):
        c0 = dict(sep.COMPTEURS)
        t = time.perf_counter()
        r = f(*args, **kw)
        self.etapes[nom] = {"duree_s": round(time.perf_counter() - t, 2),
                            **{k: sep.COMPTEURS[k] - c0[k] for k in sep.COMPTEURS}}
        print(f"[cout] {nom} : {json.dumps(self.etapes[nom])}")
        return r

    def rapport(self, els, els0) -> dict:
        n = lambda L, c: sum(1 for e in L if e.cote == c and est_main(e))  # noqa: E731
        return {"duree_totale_s": round(time.perf_counter() - self.t0, 1), "etapes": self.etapes,
                "pieces_de_main_par_cote": {"b5": n(els, "L"), "dummy13": n(els0, "L")},
                "elements": {"b5": len(els), "dummy13": len(els0)}}


def main():
    a = arguments()
    cout = Cout()
    sc = ex.scene_vide()
    erreurs = []
    s_obj, _, s_info = ex.silhouette(sc, Path(a.bundle), 2)
    bpy.data.objects.remove(s_obj, do_unlink=True)
    gabarits, prep = ex.preparer_gabarits(Path(a.refs))
    coupes, _ = sep.preparer_coupes(gabarits)
    coupes_j, _ = jb.preparer_coupes(gabarits)
    coupes.update(coupes_j)
    mat = ex.materiau(cv.MATERIAUX["sq"]["nom"], cv.MATERIAUX["sq"]["couleur"], cv.MATERIAUX["sq"]["rugosite"])
    # FR3DV2-4 étape 8, PR A : le côté droit de Dummy 13 est le MIROIR du gauche dans cette scène (B5 est un miroir
    # exact ; ses mesures « corps » ne sont comparables à gauche et à droite que contre un corps miroir — la cuisse et
    # le bras de Dummy 13 ne le sont pas en « copie », docs/FR3DV2-4-etape8-pr-a.md § 3)
    els0 = scc.elements(coupes, gabarits, mat, main="dummy13", droite=DROITE_SCENE)  # main de Dummy 13 (avant)
    corps = [e for e in els0 if not e.nom.startswith("D13_hand.")]
    els = corps + elements_b5(mat)                                 # avec B5 (après)

    # --- 2. butées de B5, mesurées (comme le build)
    butees, contacts_butee = {}, {}
    for c in COTES:
        butees[c], contacts_butee[c] = {}, {}
        for j in cm.joints():
            for sens in ("flexion", "extension"):
                r = cm.mesurer_butee(j, sens, c)
                butees[c][f"{j}_{sens}"] = r["butee_deg"]
                contacts_butee[c][f"{j}_{sens}"] = r["contact"]
    print(f"[mains] butées {json.dumps(butees)}")

    # --- 3. repos
    sol_b5, sol_d13 = cout.mesurer("poser_repos_b5", poser, els), cout.mesurer("poser_repos_dummy13", poser, els0)
    repos = {"contacts_main_corps": cout.mesurer("contacts_repos_b5", contacts_main_corps, sol_b5),
             "sol": point_bas(sol_b5),
             "jeu_main_cuisse": {c: {"avant_dummy13": cout.mesurer(f"jeu_main_cuisse_dummy13_{c}", jeu_main_cuisse,
                                                                    sol_d13, c, [sol_d13[f"D13_hand.{c}"]]),
                                     "apres_b5": cout.mesurer(f"jeu_main_cuisse_b5_{c}", jeu_main_cuisse, sol_b5, c,
                                                              [s for s in sol_b5.values()
                                                               if hasattr(s.el, "os_b5") and s.el.cote == c])}
                                 for c in COTES}}
    erreurs += [f"repos : contact {x}" for x in repos["contacts_main_corps"]]
    print(f"[mains] repos {json.dumps(repos, ensure_ascii=False)}")
    # ce que les scènes historiques (scene_coude, scene_longueurs) possédaient encore, mesuré dans la scène pivot
    # (FR3DV2-4 étape 8, PR A, point 5) : angle de port de B3 sur ses fûts, bras pendants (extension) ; le jeu
    # main–hanche est `repos.jeu_main_cuisse` (« avant » = la paire de l'étape 4, ancre du contrôle B5 8)
    b3_pivot = {c: {"angle_port_deg": sep.angle_port_scene(sol_b5, c)} for c in COTES}
    for c in COTES:
        if abs(b3_pivot[c]["angle_port_deg"] - 15.0) > 0.5:
            erreurs.append(f"{c} : angle de port de B3 dans la scène pivot {b3_pivot[c]['angle_port_deg']}°")

    # --- 4. poignet B4 avec l'ancienne et la nouvelle main
    b4 = json.loads(ART_B2_B4.read_text(encoding="utf-8"))["butees_modules_deg"]["B4"]
    poignet = {"avant_dummy13": cout.mesurer("poignet_b4_dummy13", mesurer_poignet, els0, b4, "dummy13"),
               "apres_b5": cout.mesurer("poignet_b4_b5", mesurer_poignet, els, b4, "b5")}
    for c in COTES:
        for mv, r in poignet["apres_b5"][c].items():
            for k, v in r["distances_cm"].items():
                if v is None or v <= cm.PLANCHER_CM:
                    erreurs.append(f"poignet {c} {mv} : contact {k} avec la nouvelle main")

    # --- 5. poses de main, coude à 90°
    po = {c: cm.poing(c, butees=butees[c]) for c in COTES}
    pi = {c: cm.resoudre_pince(c) for c in COTES}
    poses_main = {"ouverte": {c: {} for c in COTES}, "poing": {c: cm.pose_poing(po[c]) for c in COTES},
                  "pince": {c: cm.pose_pince(pi[c]) for c in COTES}}
    poses = {}
    for nom, pm in poses_main.items():
        poses[nom] = {"mains": pm, "bras": {}}
        for nb, pb in BRAS.items():
            sol = cout.mesurer(f"poser_{nom}_{nb}", poser, els, {c: pb for c in COTES}, pm)
            poses[nom]["bras"][nb] = {"pose_bras": pb,
                                      "contacts_main_corps": cout.mesurer(f"contacts_{nom}_{nb}", contacts_main_corps, sol),
                                      "sol": point_bas(sol)}
            erreurs += [f"pose {nom} ({nb}) : contact {x}" for x in poses[nom]["bras"][nb]["contacts_main_corps"]]
            if poses[nom]["bras"][nb]["sol"]["z_cm"] < 0:
                erreurs.append(f"pose {nom} ({nb}) : sous le sol")
    print(f"[mains] poses {json.dumps(poses, ensure_ascii=False)}")

    # --- 6. dégagement par butée
    resultats = {"B5_main": {c: {} for c in COTES}}
    for c in COTES:
        for j in cm.joints():
            for sens in ("flexion", "extension"):
                r = cout.mesurer(f"degagement_{c}_{j}_{sens}", degagement_butee, els, c, j, sens,
                                 butees[c][f"{j}_{sens}"])
                r["butee_contact"] = contacts_butee[c][f"{j}_{sens}"]
                resultats["B5_main"][c][f"{j}_{sens}"] = r
                if r["distance_cm"] is None or r["distance_cm"] <= cm.PLANCHER_CM:
                    erreurs.append(f"B5 {c} {j} {sens} : contact à la butée ({r['paire']})")
                if r["sol"]["z_cm"] < 0:
                    erreurs.append(f"B5 {c} {j} {sens} : sous le sol")
    print(f"[mains] dégagement {len(resultats['B5_main']['L'])} butées par côté")

    # --- 7. planches : une pose par planche, face et trois-quarts ; ligne de comparaison
    ex.eclairage_et_sol(sc)
    cams, annot = {}, {"planches": {}}
    r0 = B5.repere()
    for sujet, pm in poses_main.items():
        annot["planches"][sujet] = {}
        for vue in ("face", "trois-quarts"):
            coll = ex.collection(sc, f"PL_{sujet}_{vue}_0")
            suffixe = f"~{sujet}_{vue}_0"
            M = matrices({c: BRAS[BRAS_PLANCHES] for c in COTES}, pm)
            objs = {}
            for e in els:
                o = bpy.data.objects.new(e.nom + suffixe, e.me)
                coll.objects.link(o)
                o.matrix_world = Matrix((matrice(e, M) @ e.base).tolist())
                o["fr3d_instance"] = e.nom
                if e.source:
                    o["fr3d_source_ossature"] = e.source
                objs[e.nom] = o
            pts = cs.points_ossature(objs.values())      # ossature seule (passe du pied)
            pts["crane:corps_0"] = [cs.sommet_crane(M[0]["tete"])]
            ann = {"decalage": [0.0, 0.0, 0.0], "titre": sujet, "art": {}, "mains": {}}
            for c in COTES:
                Mm = M[0]["thorax"] @ M[1][c]["main"]
                W = (Mm @ np.array([*B4.centre(c), 1.0]))[:3]
                main_objs = sorted(o.name for n, o in objs.items() if n.startswith("FR2_sq_main_") and n.endswith(f".{c}"))
                ctr = np.mean([q for n in main_objs for q in ex.sommets_monde(bpy.data.objects[n])], axis=0)
                ann["art"][f"poignet.{c}"] = v3(W)
                ann["mains"][c] = {"objets": main_objs, "centre": v3(ctr),
                                   "doigts": sorted(n for n in main_objs if "_p3" in n or "_bout" in n)}
            annot["planches"][sujet][vue] = [ann]
            cams[f"{sujet}_{vue}"] = sj.camera(sc, f"REF_camera_{sujet}_{vue}", vue, pts, list(objs.values()),
                                               RESOLUTION)
    # ligne de comparaison : main gauche de Dummy 13 et main gauche B5, au repos, paume vers la caméra de face
    coll = ex.collection(sc, "PL_comparaison_face_0")
    W = np.array(r0["W"])
    Rz = np.array(Matrix.Rotation(math.radians(90.0), 4, "Z"))
    pts, cmp_, objets_cmp = {}, {}, []
    for nom_cmp, liste, dx in (("dummy13", [e for e in els0 if e.nom == "D13_hand.L"], -14.0),
                               ("b5", [e for e in els if hasattr(e, "os_b5") and e.cote == "L"]
                                + [e for e in els if e.cote == "L" and ("_poignet_fut_main" in e.nom
                                                                         or "_poignet_col_main" in e.nom)], 14.0)):
        T = np.array(Matrix.Translation(Vector((dx, 0.0, 0.0)))) @ np.array(Matrix.Translation(Vector(W))) @ Rz \
            @ np.array(Matrix.Translation(Vector(-W)))
        M = matrices()
        noms = []
        for e in liste:
            o = bpy.data.objects.new(e.nom + f"~comparaison_{nom_cmp}", e.me)
            coll.objects.link(o)
            o.matrix_world = Matrix((T @ matrice(e, M) @ e.base).tolist())
            o["fr3d_instance"] = e.nom
            noms.append(o.name)
            objets_cmp.append(o)
        Wc = (T @ np.array([*W, 1.0]))[:3]
        u = (T[:3, :3] @ np.array(r0["u"]))
        cmp_[nom_cmp] = {"objets": sorted(noms), "poignet": v3(Wc), "u": v3(u)}
    cmp_["longueurs_cm"] = {"dummy13": round(d13.REPERES["hand-open-left"]["bout_doigts"][1] * B4.echelle(), 4),
                            "b5": cm.mesures_modele()["longueur_cm"]}
    annot["comparaison"] = cmp_
    # cadre sur l'ossature (passe du pied) : la main B5 à sa place, et la même main B5 reportée à l'emplacement de la
    # main de Dummy 13 (repère nommé : 28 cm à gauche) — la main de Dummy 13 n'entre que dans le contrôle de débord
    # Composition propre à ce gros plan : PART_COMPARAISON = 0,50 de la hauteur (au lieu de 0,70) — la main de Dummy 13,
    # plus longue que B5, déborde de 76 px à 0,70 (contrôle de débord, passe du pied) ; la place se réserve par la
    # composition, jamais par les sommets de la pièce provisoire.
    pts = cs.points_ossature(objets_cmp)
    pts["repere:emplacement_main_dummy13"] = [(q[0] - 28.0, q[1], q[2]) for v in list(pts.values()) for q in v]
    cams["comparaison_face"] = cs.camera(sc, "REF_camera_comparaison_face", "face", pts, objets_cmp, RESOLUTION,
                                         PART_COMPARAISON, 1.06)
    erreurs += cs.erreurs_debord(cams)

    for o in list(gabarits.values()) + list(coupes.values()):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.render.resolution_x, sc.render.resolution_y = RESOLUTION
    modele = cm.mesures_modele()
    annot.update({"bras_planches": BRAS[BRAS_PLANCHES], "cameras": cams, "butees": butees, "poing": po, "pince": pi, "repos": repos, "poses": poses,
                  "poignet": poignet, "modele": modele, "rayon_bout_cm": B5.PARAMS.rayons[2]})
    t = bpy.data.texts.new("FR3D_mains")
    t.write(json.dumps(annot, ensure_ascii=False, default=float))
    sortie = Path(a.sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(sortie.resolve()), compress=True)

    from fr3d.checks import jambe as cj
    rapport = {
        "ticket": "FR3DV2-4",
        "etape": "7 — B5 mains (phase 1)",
        "blender": bpy.app.version_string,
        "script": "fr3d/blender/scene_mains.py",
        "silhouette": {"hauteur_mesuree_cm": s_info["hauteur_mesuree_cm"], "bundle_sha256": ex.sha256(Path(a.bundle))},
        "parametres": cm.parametres_scene(),
        "ossature": {**declaration_ossature([e.nom for e in els], droite=DROITE_SCENE),
                     "reglages": d13.reglages_dict(), "main_dummy13_montee": False,
                     "main_dummy13": "gardée à part pour les mesures « avant » (coupée comme à l'étape 3)",
                     "coques_dans_la_scene": sorted(o.name for o in bpy.data.objects if "fr3d_source" in o.keys()
                                                    and d13.classer(o["fr3d_source"]) == d13.COQUE)},
        "valeur_contact": ex.CONTACT,
        "plancher_float32_cm": cm.PLANCHER_CM,
        "hauteur_reference_cm": H,
        "exclusions": {c: cm.exclusions(c) for c in COTES},
        "protocole": {
            "exclusions": "os qui partagent un axe (paume / p1, p1 / p2, p2 / p3 ; paume / métacarpien du pouce / p1 / "
                          "p2) : exclus du contrôle d'interpénétration ; leur contact est la butée (`butee_contact`)",
            "butee": "une charnière seule, les autres au repos ; dernier angle sans contact (balayage 4°, dichotomie "
                     "0,1°)",
            "degagement": "bras pendant, la charnière à sa butée : distance de ce qu'elle porte au reste de la main (os "
                          "exclus écartés) et au corps ; segment : contre tout le reste de la main, pièces de la "
                          "charnière exclues",
            "poses": "chaque pose de main, les deux bras : coude à 90° (épaule au repos), puis bras pendants "
                     "écartés de 20° (abduction d'épaule, coude tendu) — la position des planches",
            "float32": f"une distance sous {cm.PLANCHER_CM} cm compte comme un contact"},
        "modele": {**modele, **cm.en_h(modele)},
        "butees_modules_deg": {"B5_main": butees},
        "repos": repos,
        "b3_scene_pivot": b3_pivot,
        "poignet_b4": poignet,
        "poing": po,
        "pince": pi,
        "poses": poses,
        "butees": resultats,
        "degagement": cj.degagement(resultats, H, ("B5_main",)),
        "comparaison": cmp_,
        "cameras": cams,
        "erreurs": erreurs,
    }
    Path(a.mesures).parent.mkdir(parents=True, exist_ok=True)
    Path(a.mesures).write_text(json.dumps(rapport, indent=2, ensure_ascii=False, default=float) + "\n", encoding="utf-8")
    # coût BVH : produit du passage (durées non reproductibles), à côté du .blend, jamais dans l'artefact versionné
    (sortie.parent / "cout_bvh.json").write_text(json.dumps(cout.rapport(els, els0), indent=2, ensure_ascii=False),
                                                 encoding="utf-8")
    print(f"[mains] erreurs : {erreurs}")
    if erreurs:
        raise SystemExit("contrôles en échec :\n  - " + "\n  - ".join(erreurs))


if __name__ == "__main__":
    main()
