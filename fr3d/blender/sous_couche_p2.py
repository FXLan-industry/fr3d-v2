"""FR3DV2-24, phase 2 — passe 2 du coude : l'humérus D13, la chair du troisième segment, les trois morceaux.

    python fr3d/blender/sous_couche_p2.py --sans <sortie de la repasse> --avec <sortie --avec-troisieme-segment> \
        --env-cache <env_cache de la phase 1> [--ecrire]

Python + numpy, SANS Blender : relit les deux sorties de `sous_couche_lancer.py` (la repasse des 105 poses, maillage de
la phase 0 ; et la variante où la peau de zone d'un troisième segment est maillée), et écrit
`fr3d/articulations/sous_couche_coude_p2.json` (docs/FR3DV2-24-sous-couche.md § 9.4). `sous_couche_coude.json` de la
phase 0 n'est pas réécrit.

1. Humérus (décision 1) : les sommets sous e_min à la pose de référence, pièce par pièce (lesquels sont sur l'humérus
   D13, lesquels sur une pièce de module) ; la porte de blast radius (quels artefacts portent l'humérus, et quelle
   empreinte le garde) ; l'attribution de M2 pièce par pièce aux poses du pire cas, et M2 quand l'humérus D13 sort de
   l'équation (borne de toute correction de l'humérus : retirer la pièce est la correction maximale).
2. Troisième segment (décision 2) : M2 sans (maillage publié) et avec (variante) ces sommets, et qui porte le pire cas.
3. Morceaux (décision 3) : M2 à M6 par composante de la nappe, pose et sommet du pire cas, marge manquante.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

from fr3d.checks import empreinte_b5 as eb  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402
from fr3d.checks import sous_couche_attribution as sa  # noqa: E402
from fr3d.checks import sous_couche_passe as sp  # noqa: E402

ARTEFACT = RACINE / "fr3d/articulations/sous_couche_coude_p2.json"
HUMERUS = "D13_upper_arm.L"
# Les artefacts versionnés que la géométrie de l'humérus D13 alimente (lus par leur nom de pièce : chaque mention est
# une paire, une mesure ou un témoin où la pièce entre) ; le cache de la phase 1 (champ du site bras.L, h et h_affinage :
# bras.L EST le segment d'affinage) n'est pas versionné et s'ajoute à la liste.
ARTEFACTS_HUMERUS = ("enveloppes.json", "degagements.json", "zones_sous_couche.json", "temoins_dans_zones.json",
                     "mesures_b2_b4.json", "mesures_repos_bras.json", "mesures_a1_a4.json", "planches_passe10.json",
                     "enveloppes_main_doigts_arret.json", "sous_couche_coude.json")


def r4(x) -> float:
    return round(float(x), 4)


class Passe:
    """Une sortie de sous_couche_lancer.py relue : maillage, composantes, poses, tableaux par pose."""

    def __init__(self, dossier: Path):
        self.d = Path(dossier)
        self.art = json.loads((self.d / "sous_couche_coude.json").read_text(encoding="utf-8"))
        self.meta = json.loads((self.d / "maillage.json").read_text(encoding="utf-8"))
        m = np.load(self.d / "maillage.npz")
        self.V, self.F, self.et, self.wa = m["V"], m["F"], m["etiquette"], m["w_a"]
        self.troisieme = m["troisieme_segment"] if "troisieme_segment" in m.files else np.zeros(len(self.V), bool)
        self.os_proche = m["os_proche"] if "os_proche" in m.files else None
        comp = sp.composantes(len(self.V), sp.aretes(self.F), np.ones(len(self.V), bool))
        ordre = sorted(np.unique(comp).tolist(), key=lambda c: -int((comp == c).sum()))
        self.comp = np.array([ordre.index(c) for c in comp.tolist()])
        self.taches = {}
        for f in sorted((self.d / "lots").glob("travail_*_taches.json")):
            for t in json.loads(f.read_text(encoding="utf-8")):
                self.taches[t["id"]] = t
        self.res = {i: json.loads((self.d / "resultats" / f"{i}.json").read_text(encoding="utf-8")) for i in self.taches}
        self.noms_sites = self.res["reference"]["noms_sites"]

    def z(self, i):
        return np.load(self.d / "resultats" / f"{i}.npz")

    def passe(self):
        return [i for i, t in self.taches.items() if t["origine"] in ("grille", "table")]


def nommer(p: Passe, c: int, distal_centre: np.ndarray) -> dict:
    """Ce qu'est une composante : manchon (porte les deux côtés, w de 0 à 1) ou plaque (w constant : rigide)."""
    mm = p.comp == c
    w = p.wa[mm]
    dist = np.linalg.norm(p.V[mm] - distal_centre, axis=1)
    rigide = bool(w.max() - w.min() == 0.0)
    os_ = None if not rigide else (p.meta["a_b"][0] if w[0] == 1.0 else p.meta["a_b"][1])
    return {"rigide": rigide, "suit": os_, "w_a_min": r4(w.min()), "w_a_max": r4(w.max()),
            "distance_au_centre_du_coude_cm": {"min": r4(dist.min()), "mediane": r4(np.median(dist)),
                                               "max": r4(dist.max())},
            "centroide_monde_reference": [r4(x) for x in p.V[mm].mean(0)],
            "boite_monde_reference": [[r4(x) for x in p.V[mm].min(0)], [r4(x) for x in p.V[mm].max(0)]]}


def mesures_par_composante(p: Passe, e_min: float, m2_exact: dict) -> list[dict]:
    """M2 à M6 par composante, toutes poses de la passe (grille niveaux 2 et 3, table), pose et sommet du pire cas."""
    ids = p.passe()
    tri_comp = p.comp[p.F[:, 0]]
    out = []
    for c in sorted(np.unique(p.comp).tolist()):
        mm = p.comp == c
        lib = mm & (p.et == 0)
        pire = {"M2": (np.inf, None, None, None), "M2_exact": (np.inf, None, None, None), "M3": (0, None, 0.0),
                "M4": (0, None, np.inf), "M5": (0, None), "M6": (np.inf, None, None, None),
                "M6_verdict": (np.inf, None, None, None)}
        m1 = {"ecart_partition_max": 0.0, "w_min": 1.0, "w_max": 0.0}
        for i in ids:
            z = p.z(i)
            r = p.res[i]
            k = int(np.nonzero(mm)[0][np.argmin(z["m2"][mm])])
            if z["m2"][k] < pire["M2"][0]:
                pire["M2"] = (float(z["m2"][k]), i, k, p.noms_sites[int(z["m2_site"][k])])
            ex = m2_exact[i]["m2_par_sommet"]
            k2 = int(np.nonzero(mm)[0][np.argmin(ex[mm])])
            if ex[k2] < pire["M2_exact"][0]:
                pire["M2_exact"] = (float(ex[k2]), i, k2, m2_exact[i]["piece_par_sommet"].get(k2))
            n3 = int((z["m3"][lib] > 0).sum())
            if n3 > pire["M3"][0] or (n3 == pire["M3"][0] and n3 and float(z["m3"][lib].max()) > pire["M3"][2]):
                pire["M3"] = (n3, i, float(z["m3"][lib].max()) if lib.any() else 0.0)
            n4 = int((~z["m4_dedans"][mm]).sum())
            if n4 > pire["M4"][0]:
                pire["M4"] = (n4, i, float(z["m4_corps"][mm].min()))
            if "m5_paires" in z.files:
                pr = z["m5_paires"]
                n5 = int(((tri_comp[pr[:, 0]] == c) | (tri_comp[pr[:, 1]] == c)).sum()) if len(pr) else 0
                if n5 > pire["M5"][0]:
                    pire["M5"] = (n5, i)
            for j, e in enumerate(r["m6"]):
                col = z[f"m6_{j}"] if f"m6_{j}" in z.files else None
                if col is None:
                    continue
                v = np.where(mm, col, np.nan)
                if np.all(np.isnan(v)):
                    continue
                kk = int(np.nanargmin(v))
                cle = "M6_verdict" if e["m6_au_verdict"] else "M6"
                for cl in {cle, "M6"}:
                    if v[kk] < pire[cl][0]:
                        pire[cl] = (float(v[kk]), i, kk, e["entree"])
            m1["ecart_partition_max"] = max(m1["ecart_partition_max"], r["m1"]["ecart_partition_max"])
        m6_exig = 2 * ce.marge()
        # le pli seul : poses de grille (seul le coude bouge, le reste à la pose de référence) contre les poses de la
        # table (pose complète : l'épaule et le tronc n'y sont PAS à la pose de référence)
        par_origine = {}
        for org in ("grille", "table"):
            sel = [i for i in ids if p.taches[i]["origine"] == org]
            w_ = pire_cas(p, sel, {}, None, mm)
            zz = p.z(w_["pose"])
            s_ = int(zz["m2_site"][w_["sommet"]])
            par_origine[org] = dict(w_, site=p.noms_sites[s_] if s_ >= 0 and w_["min_cm"] < sp.PORTEE_M2_CM else None,
                                    q=p.taches[w_["pose"]]["q"],
                                    sommets_sous_e_min_max=max(int((p.z(i)["m2"][mm] < e_min).sum()) for i in sel),
                                    marge_manquante_cm=r4(max(0.0, e_min - w_["min_cm"])))
        out.append({
            "composante": c, "sommets": int(mm.sum()), "zone": int((mm & (p.et == 0)).sum()),
            "bande_A": int((mm & (p.et == 1)).sum()), "bande_B": int((mm & (p.et == 2)).sum()),
            "sommets_du_troisieme_segment": int((mm & p.troisieme).sum()),
            "M1_ecart_partition_max": m1["ecart_partition_max"],
            "M2": {"min_cm": r4(pire["M2"][0]), "pose": pire["M2"][1], "sommet": pire["M2"][2], "site": pire["M2"][3],
                   "exigence_cm": e_min, "tenu": pire["M2"][0] >= e_min,
                   "marge_manquante_cm": r4(max(0.0, e_min - pire["M2"][0])), "par_origine": par_origine},
            "M2_piece_par_piece": {"min_cm": r4(pire["M2_exact"][0]), "pose": pire["M2_exact"][1],
                                   "sommet": pire["M2_exact"][2], "piece": pire["M2_exact"][3],
                                   "marge_manquante_cm": r4(max(0.0, e_min - pire["M2_exact"][0]))},
            "M3": {"sommets_libres_dedans_max": pire["M3"][0], "pose": pire["M3"][1],
                   "profondeur_max_cm": r4(pire["M3"][2]), "tenu": pire["M3"][0] == 0},
            "M4": {"sommets_dehors_max": pire["M4"][0], "pose": pire["M4"][1],
                   "corps_min_cm": r4(pire["M4"][2]) if pire["M4"][1] else None, "tenu": pire["M4"][0] == 0},
            "M5": {"paires_max": pire["M5"][0], "pose": pire["M5"][1], "tenu": pire["M5"][0] == 0,
                   "note": "paire comptée dans la composante si l'un de ses deux triangles y est"},
            "M6": {"exigence_cm": m6_exig,
                   "toutes_entrees": {"min_cm": r4(pire["M6"][0]) if pire["M6"][1] else None, "pose": pire["M6"][1],
                                      "sommet": pire["M6"][2], "entree": pire["M6"][3],
                                      "tenu": pire["M6"][0] >= m6_exig},
                   "entrees_au_verdict": {"min_cm": r4(pire["M6_verdict"][0]) if pire["M6_verdict"][1] else None,
                                          "pose": pire["M6_verdict"][1], "sommet": pire["M6_verdict"][2],
                                          "entree": pire["M6_verdict"][3],
                                          "tenu": pire["M6_verdict"][0] >= m6_exig}},
        })
    return out


def attribution(p: Passe, e_min: float, env_cache: str) -> dict:
    """Pour chaque pose (passe + référence) : distance signée PIÈCE PAR PIÈCE des sommets sous e_min (numpy exact)."""
    cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
    q_ref = p.meta["q_ref"]
    a, b = p.meta["a_b"]
    T_ref = {s: np.array(cin.monde(s, q_ref), float) for s in ce.sites()}
    w = np.stack([p.wa, 1.0 - p.wa], 1)
    pieces = sa.pieces_de_npz(np.load(p.d / "pieces.npz"))
    out = {}
    for i, t in p.taches.items():
        z = p.z(i)
        q = sp.pose_complete(t, q_ref)
        T = {s: np.array(cin.monde(s, q, {}), float) for s in ce.sites()}
        P = sp.dqs(p.V, w, [T[a] @ sa.inv(T_ref[a]), T[b] @ sa.inv(T_ref[b])])
        idx = np.nonzero(z["m2"] < e_min)[0]
        col = sa.par_piece(P[idx], pieces, T)
        noms = sorted(col)
        M = np.stack([col[n] for n in noms], 1) if noms else np.full((len(idx), 1), np.inf)
        exact = z["m2"].astype(float).copy()
        exact[idx] = np.minimum(M.min(1), sp.PORTEE_M2_CM)
        piece_par_sommet = {int(k): noms[int(j)] for k, j in zip(idx.tolist(), M.argmin(1).tolist())} if noms else {}
        # contrôle : là où l'union ne trompe pas, le recalcul redonne la passe (au plafond e_min près)
        ecart = np.abs(np.minimum(exact[idx], e_min) - np.minimum(z["m2"][idx], e_min))
        par_piece = {}
        for j, n in enumerate(noms):
            v = M[:, j]
            if (v < e_min).any():
                k = int(np.argmin(v))
                par_piece[n] = {"site": pieces[n]["site"], "sommets_sous_e_min": int((v < e_min).sum()),
                                "min_cm": r4(v[k]), "sommet": int(idx[k]), "composante": int(p.comp[idx[k]])}
        sans_h = sa.m2_sans(z["m2"], idx, col, {HUMERUS}, sp.PORTEE_M2_CM)
        sans_d13 = sa.m2_sans(z["m2"], idx, col, {n for n in noms if n.startswith("D13_")}, sp.PORTEE_M2_CM)
        out[i] = {"m2_par_sommet": exact, "piece_par_sommet": piece_par_sommet, "par_piece": par_piece,
                  "sans_humerus": sans_h, "sans_d13": sans_d13,
                  "ecart_union_vs_pieces": {"sommets": int((ecart > 1e-3).sum()), "max_cm": r4(ecart.max()) if len(idx) else 0.0}}
    return out


def pire_cas(p: Passe, ids, tab: dict, cle: str, masque=None):
    best = (np.inf, None, None)
    for i in ids:
        v = tab[i][cle] if cle else p.z(i)["m2"]
        v = np.where(masque, v, np.inf) if masque is not None else v
        k = int(np.argmin(v))
        if v[k] < best[0]:
            best = (float(v[k]), i, k)
    return {"min_cm": r4(best[0]), "pose": best[1], "sommet": best[2]}


def humerus_reference(p: Passe, att: dict, e_min: float) -> dict:
    z = p.z("reference")
    idx = np.nonzero(z["m2"] < e_min)[0]
    pp = att["reference"]["piece_par_sommet"]
    som = [{"sommet": int(k), "etiquette": ["zone", "bande A", "bande B"][int(p.et[k])], "m2_cm": r4(z["m2"][k]),
            "piece": pp.get(int(k)), "site": p.noms_sites[int(z["m2_site"][k])],
            "m2_sans_humerus_cm": r4(att["reference"]["sans_humerus"][k])} for k in idx.tolist()]
    groupes = {}
    for s in som:
        g = groupes.setdefault(s["piece"], {"sommets": 0, "dont_bandes": 0, "m2_min_cm": 9.0, "sommets_dans_la_silhouette": 0})
        g["sommets"] += 1
        g["dont_bandes"] += s["etiquette"] != "zone"
        g["m2_min_cm"] = min(g["m2_min_cm"], s["m2_cm"])
        g["sommets_dans_la_silhouette"] += s["m2_cm"] < 0
    return {"sommets_sous_e_min": len(som), "par_piece": groupes, "sommets": som,
            "m2_reference_cm": r4(z["m2"].min()),
            "m2_reference_sans_humerus_cm": r4(att["reference"]["sans_humerus"].min()),
            "sous_e_min_sans_humerus": int((att["reference"]["sans_humerus"] < e_min).sum())}


def blast_radius() -> dict:
    dossier = RACINE / "fr3d/articulations"
    mentions = {}
    for n in ARTEFACTS_HUMERUS:
        f = dossier / n
        mentions[n] = f.read_text(encoding="utf-8").count(HUMERUS.split(".")[0]) if f.is_file() else None
    return {
        "si_l_humerus_bouge": "il faut un rebalayage",
        "artefacts_versionnes_et_mentions_de_D13_upper_arm": mentions,
        "deviennent_faux": {
            "cache de la phase 1 (env_cache, non versionné)": "champs du site bras.L (et bras.R, miroir) à h et à "
            "h_affinage — bras.L est le segment d'affinage —, pts_adm / pts_ci, exclusions au repos",
            "enveloppes.json": "gabarits et cartes d_B − d_A de bras.L et de ses voisins (thorax, avant_bras.L) : la "
            "pièce entre dans le champ du site",
            "degagements.json": "dégagements des paires où D13_upper_arm entre (épaule, coude)",
            "zones_sous_couche.json": "minima d_B − d_A relus dans le cache (aisselle.L, coude.L) : étendue des zones",
            "temoins_dans_zones.json": "témoins des paires de la pièce confrontés aux zones",
            "mesures_b2_b4.json / mesures_repos_bras.json / mesures_a1_a4.json": "collisions et jeux mesurés avec "
            "la pièce (scènes d'épaule, repos des bras, colonne)",
            "sous_couche_coude.json (phase 0) et cet artefact": "M2 relu contre la pièce",
        },
        "garde_d_empreinte": {
            "parametre_qui_change": "aucun paramètre de B5 : l'humérus D13 est une pièce de Dummy 13 posée par "
            "fr3d/exploration/dummy13.placements (D13_upper_arm.<c>, « siege_cuvette » à l'épaule, sans étirement), "
            "coupée par scene_epaule_poignet.preparer_coupes ; le changer = changer ce placement, cette coupe ou le "
            "STL de référence",
            "artefact_qui_l_enregistre": "AUCUN. empreinte_b5 (parametres.B5) et empreintes_charnieres / ossature_main "
            "ne couvrent que les pièces de B5 (la main) ; bundle_sha256 ne couvre que la silhouette ; le cache.json "
            "liste les noms des pièces D13 par site, pas leur géométrie. Un déplacement de l'humérus serait SILENCIEUX "
            "pour le build : tous les artefacts ci-dessus resteraient « à jour ».",
        },
    }


def principal(a) -> dict:
    e_min = sp.e_min_cm()
    sans, avec = Passe(a.sans), Passe(a.avec)
    from fr3d.articulations import b3_coude as B3
    cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
    centre = sa.appliquer(np.array(cin.monde("avant_bras.L", sans.meta["q_ref"]), float), np.array([B3.centre("L")]))[0]
    att = attribution(sans, e_min, a.env_cache)
    ids = sans.passe()
    grille = [i for i in ids if sans.taches[i]["origine"] == "grille"]
    table = [i for i in ids if sans.taches[i]["origine"] == "table"]
    # pire cas, pièce par pièce, aux deux poses du pire cas (grille et tout)
    pires = {}
    for nom, sel in (("grille", grille), ("table", table), ("toutes_poses", ids)):
        w_pub = pire_cas(sans, sel, {}, None)
        w_ex = pire_cas(sans, sel, att, "m2_par_sommet")
        w_h = pire_cas(sans, sel, att, "sans_humerus")
        w_d = pire_cas(sans, sel, att, "sans_d13")
        i = w_pub["pose"]
        pires[nom] = {
            "M2_publie": dict(w_pub, composante=int(sans.comp[w_pub["sommet"]]),
                              site=sans.noms_sites[int(sans.z(i)["m2_site"][w_pub["sommet"]])],
                              piece=att[i]["piece_par_sommet"].get(w_pub["sommet"]),
                              w_a=r4(sans.wa[w_pub["sommet"]]),
                              m2_du_sommet_a_la_reference_cm=r4(sans.z("reference")["m2"][w_pub["sommet"]])),
            "M2_piece_par_piece": dict(w_ex, piece=att[w_ex["pose"]]["piece_par_sommet"].get(w_ex["sommet"]),
                                       composante=int(sans.comp[w_ex["sommet"]])),
            "par_piece_a_la_pose_du_pire": att[i]["par_piece"],
            "M2_sans_l_humerus_D13": dict(w_h, composante=int(sans.comp[w_h["sommet"]])),
            "M2_sans_aucune_piece_D13": dict(w_d, composante=int(sans.comp[w_d["sommet"]])),
        }
    ecarts = {i: v["ecart_union_vs_pieces"] for i, v in att.items() if v["ecart_union_vs_pieces"]["sommets"]}
    # décision 2
    d2 = {"sans": {"maillage_sommets": sans.meta["sommets"], "M2": pire_cas(sans, ids, {}, None),
                   "note": "maillage publié de la phase 0 (les sommets du troisième segment y sont EXCLUS : zone = "
                           "2 067 sommets de A ou B) ; la repasse le redonne bit pour bit"},
          "avec": {"maillage_sommets": avec.meta["sommets"],
                   "sommets_du_troisieme_segment_mailles": int(avec.troisieme.sum()),
                   "composantes": avec.meta["composantes_finales"], "M2": pire_cas(avec, avec.passe(), {}, None),
                   "M2_grille": pire_cas(avec, [i for i in avec.passe() if avec.taches[i]["origine"] == "grille"],
                                         {}, None),
                   "M2_sur_les_seuls_sommets_du_troisieme_segment":
                       pire_cas(avec, avec.passe(), {}, None, avec.troisieme) if avec.troisieme.any() else None,
                   "M2_sur_les_sommets_de_A_ou_B":
                       pire_cas(avec, avec.passe(), {}, None, ~avec.troisieme)}}
    w = d2["avec"]["M2"]
    zw = avec.z(w["pose"])
    d2["avec"]["pire_cas"] = {"porte_par_un_sommet_du_troisieme_segment": bool(avec.troisieme[w["sommet"]]),
                              "os_le_plus_proche_du_sommet": str(avec.os_proche[w["sommet"]]) if avec.os_proche is not None else None,
                              "site_qui_penetre": avec.noms_sites[int(zw["m2_site"][w["sommet"]])],
                              "composante": int(avec.comp[w["sommet"]])}
    d2["resume_par_niveau"] = {
        nom: {k: {"M2_min_cm": p.art["mesures"][k]["M2"]["min_cm"], "pose": p.art["mesures"][k]["M2"]["pose"]["id"]}
              for k in ("niveau_2", "niveau_3")} | {"table": {"M2_min_cm": p.art["table"]["resume"]["M2"]["min_cm"],
                                                             "pose": p.art["table"]["resume"]["M2"]["pose"]["id"]}}
        for nom, p in (("sans", sans), ("avec", avec))}
    # décision 3
    comps = mesures_par_composante(sans, e_min, att)
    for c in comps:
        c["ce_qu_elle_est"] = nommer(sans, c["composante"], centre)
    out = {
        "ticket": "FR3DV2-24", "phase": "2 — passe Blender, passe 2 du coude (humérus, troisième segment, morceaux)",
        "zone": "coude.L", "base": "3ac552e (phase 0, branche fr3dv2-24-pilote-coude)",
        "section": "§ 9.4 de docs/FR3DV2-24-sous-couche.md", "script": "fr3d/blender/sous_couche_p2.py",
        "parametres": {"B5": eb.empreinte_b5()},
        "regle": {"e_min_cm": e_min, "seuil_jeux_cm": 2 * ce.marge(), "h_cm": ce.REGLE["h_cm"]},
        "repasse": {"sans": {"verdict": sans.art["verdict"], "mesures": sans.art["mesures"],
                             "contrainte_5": sans.art["contrainte_5"], "processus": sans.art["processus"],
                             "identique_a_la_phase_0": None},
                    "avec": {"verdict": avec.art["verdict"], "mesures": avec.art["mesures"],
                             "contrainte_5": avec.art["contrainte_5"], "processus": avec.art["processus"]}},
        "decision_1_humerus": {"reference": humerus_reference(sans, att, e_min), "blast_radius": blast_radius(),
                               "correction_appliquee": False,
                               "pourquoi": "porte de blast radius : la géométrie de l'humérus entre dans le cache et "
                                           "dans dix artefacts versionnés ; la bouger demande un rebalayage, hors de "
                                           "cette passe (décision de Pepper). La borne de TOUTE correction de "
                                           "l'humérus est mesurée à la place : M2 quand D13_upper_arm.L sort de "
                                           "l'équation.",
                               "attribution_aux_pires_cas": pires,
                               "union_contre_pieces": {"poses_ou_l_union_sous_estime_la_profondeur": ecarts}},
        "decision_2_troisieme_segment": d2,
        "decision_3_morceaux": comps,
    }
    ph0 = json.loads((RACINE / "fr3d/articulations/sous_couche_coude.json").read_text(encoding="utf-8"))
    out["repasse"]["sans"]["identique_a_la_phase_0"] = all(
        ph0[k] == sans.art[k] for k in ("mesures", "contrainte_5", "reference", "par_composante"))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--sans", required=True)
    p.add_argument("--avec", required=True)
    p.add_argument("--env-cache", dest="env_cache", required=True)
    p.add_argument("--ecrire", action="store_true")
    p.add_argument("--sortie")
    a = p.parse_args(argv)
    out = principal(a)
    cible = ARTEFACT if a.ecrire else Path(a.sortie or "sous_couche_coude_p2.json")
    cible.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    print(f"écrit : {cible}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
