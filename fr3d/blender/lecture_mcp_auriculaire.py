"""FR3DV2-27 § 3 — la MCP de l'auriculaire : deux lectures de l'axe de son métacarpien qui ne passent pas par la peau de
P1 (docs/FR3DV2-27-arche-palmaire-methode.md § 3.2, critères § 3.3). MESURE SEULE : l'échelle reste 0,87 (décision 7).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/lecture_mcp_auriculaire.py -- \
        --bundle <...>/human_base_meshes_bundle.blend --cache <out/enveloppes de FR3DV2-24> \
        --recalage <sortie M4, avec arche> [--recalage <...> ...] --temoin <sortie M4 sans arche> \
        --sortie fr3d/articulations/lecture_mcp_auriculaire.json

(a) L'axe du 5ᵉ métacarpien lu sous la paume, sur la peau de la main : sections planes exactes de la peau de la main
    (`ctx.T_main`) par le plan normal à l'axe courant, de la commissure de l'auriculaire (`B`, base de sa branche) vers
    le plan du poignet, au pas de 0,10 cm ; dans chaque section, le point extrême dans la direction φ entre +v (bord
    cubital) et le dos de la main (φ = 45° retenu ; 0° et 90° publiés pour lecture) ; droite des moindres carrés de ces
    points ; itérée (`SC.ITERATIONS_AXE_P1`) depuis l'axe `a_B`. L'axe de P1 est pris parallèle, par `B`.
(b) B5 posé par le recalage de la main (FR3DV2-26 § 8, rejoué par M4) : l'axe du métacarpien de B5 (u), porté par la
    pose de référence et le repère rigide (Kabsch), et l'arche retenue par M4 quand elle y est. Côté gauche seulement :
    le recalage n'existe que pour la main gauche.

Verdict de la MCP (§ 6.1 de FR3DV2-30, `evaluer_mcp`, marge du maillage) avec B5 actuel, la voisine annulaire posée par
sa lecture `p1` ; station ± 0,3 cm ; écart G − D contre l'asymétrie miroir (0,058 cm).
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

import numpy as np  # noqa: E402

from fr3d.blender import longueur_main_exacte as LME  # noqa: E402
from fr3d.blender import recalage_main as RM  # noqa: E402
from fr3d.blender import sections_charnieres as SCB  # noqa: E402
from fr3d.checks import sections_charnieres as SC  # noqa: E402

DEBUT = time.time()
PAS_CM = 0.10
MARGE_BOUTS_CM = 0.30          # sections à plus de 0,3 cm de la commissure et du plan du poignet
RAYON_SECTION_CM = 5.0         # points de section gardés à moins de 5 cm du centre courant (la paume, pas l'avant-bras)
PHI_RETENU_DEG = 45.0
PHIS_DEG = (0.0, 45.0, 90.0)
F = "auriculaire"


def journal(msg):
    print(f"[mcp5 {time.time() - DEBUT:7.1f} s] {msg}", flush=True)


def r4(x):
    return SCB.r4(x)


def unit(v):
    return v / np.linalg.norm(v)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", required=True)
    p.add_argument("--cache", required=True)
    p.add_argument("--recalage", action="append", default=[])
    p.add_argument("--temoin", required=True)
    p.add_argument("--sortie", required=True)
    return p.parse_args(argv)


def contexte(co, tri, ds, bouts_ref, cote, p0):
    """Le contexte d'un côté, construit comme `SCB.mesurer_cote` (mêmes appels), sans les charnières des doigts."""
    W0 = np.array(ds["poignet_apose_xyz"], float)
    C0 = np.array(ds["coude_apose_xyz"], float)
    br = LME.Bras(co, tri, W0)
    a_ab, O0 = LME.axe_avant_bras(br, W0, unit(W0 - C0))
    W_c = LME.poignet(br, O0, a_ab)["W_c"]
    branches, info = RM.lignes_mediane(co, tri, W_c, a_ab)
    if len(branches) != 5:
        raise SystemExit(f"{cote} : {len(branches)} branches au lieu de 5 : {info}")
    noms, accord = LME.nommer(branches, bouts_ref)
    if not accord:
        raise SystemExit(f"{cote} : nommage des branches discordant")
    doigts = {f: SCB.Doigt(co, tri, noms[f]) for f in SCB.DOIGTS5}
    chs = SC.toutes("L" if cote == "G" else "R", p0)
    ctx = SCB.Contexte(co, tri, doigts, W_c, a_ab, cote,
                       sigma_ipp={c["doigt"]: c["sigma_J"] for c in chs if c["joint"] == "ipp" and c["doigt"] != "pouce"})
    return ctx, chs


def axe_mc5(ctx, phi_deg):
    """Lecture (a). Renvoie (axe, info)."""
    from fr3d.articulations import b5_main as B5
    w_peau = unit(ctx.R @ np.array(B5.repere()["w"], float))      # palmaire, porté sur la peau
    dos = -w_peau
    B, a = ctx.base_axe[F]
    a = unit(a)
    conv, pts = [], None
    for _ in range(SC.ITERATIONS_AXE_P1):
        s_max = float((B - ctx.W_c) @ a)
        P_ext, sig = [], []
        for s in np.arange(MARGE_BOUTS_CM, s_max - MARGE_BOUTS_CM + 1e-9, PAS_CM):
            P = B - s * a
            S = SC.segments_section(ctx.T_main, P, a)
            if len(S) < 3:
                continue
            X = S.reshape(-1, 3)
            X = X[np.linalg.norm(X - P, axis=1) < RAYON_SECTION_CM]
            if len(X) < 3:
                continue
            phi = math.radians(phi_deg)
            d = math.cos(phi) * ctx.e_v + math.sin(phi) * dos
            d = unit(d - (d @ a) * a)
            P_ext.append(X[int(np.argmax((X - P) @ d))])
            sig.append(float(s))
        pts = np.array(P_ext)
        m = pts.mean(0)
        _, _, vt = np.linalg.svd(pts - m)
        an = unit(vt[0])
        if an @ (B - ctx.W_c) < 0:
            an = -an
        conv.append(math.degrees(math.acos(min(1.0, abs(float(an @ a))))))
        a = an
    res = np.linalg.norm((pts - m) - np.outer((pts - m) @ a, a), axis=1)
    return a, {"phi_deg": phi_deg, "points": int(len(pts)), "s_cm": [r4(min(sig)), r4(max(sig))],
               "residu_max_cm": r4(res.max()), "residu_moyen_cm": r4(res.mean()),
               "convergence_deg": [r4(x) for x in conv], "axe": [r4(x) for x in a]}


def angle(a, b):
    return SCB._angle(a, b)


def verdict(ctx, by0, by_act, m, axe, dec):
    """L'excès de la MCP de l'auriculaire, son axe = `axe` par B (la définition § 6.1 avec un autre axe) ; la voisine
    annulaire posée par sa lecture `p1` (§ 13.3), même décalage de station."""
    B, aB = ctx.base_axe[F]
    ctx.base_axe[F] = (B, axe)
    try:
        ch0 = by0[f"{F}_mcp"]
        pr = SCB.preparer_mcp(ctx, ch0, SC.plans(ch0), dec=dec, lecture="base")
    finally:
        ctx.base_axe[F] = (B, aB)
    chv0 = by0["annulaire_mcp"]
    prv = SCB.preparer_mcp(ctx, chv0, SC.plans(chv0), dec=dec, lecture="p1")
    ch = by_act[f"{F}_mcp"]
    h = SC.rayons_charniere(ch, SC.plans(ch0))
    x = SCB.evaluer_mcp(pr, ch, h, m, {"annulaire": (prv, by_act["annulaire_mcp"])})
    out = {"statut": x.get("statut"), "exces_cm": r4(x.get("exces_cm")), "E_voisine_cm": r4(x.get("E_voisine_cm")),
           "terme": x.get("terme"), "tient": x.get("tient")}
    if x.get("statut") == "mesuree":
        out["E_peau_cm"] = r4(x["E_peau"]["exces_cm"])
        out["rayon_cm"] = r4(x["E_peau"]["rayon_cm"])
        out["peau_cm"] = r4(x["E_peau"]["peau_cm"])
        out["theta_deg"] = r4(x["E_peau"]["theta_deg"])
        out["lieu"] = SC.lieu(x["E_peau"]["theta_deg"])
        out["jeu_annulaire_cm"] = r4(x["voisines"]["annulaire"]["g_min_cm"])
    else:
        out["cause"] = x.get("cause")
    return out


def axes_b(a, rep):
    """Lecture (b) : l'axe du métacarpien de l'auriculaire de B5, porté sur la silhouette par le recalage (côté gauche)."""
    from fr3d.articulations import b5_main as B5
    from fr3d.checks import enveloppes as ce
    from fr3d.checks import mesure_arche as ma
    meta = json.loads((Path(a.cache) / "cache.json").read_text(encoding="utf-8"))
    cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
    T_ref = np.array(cin.monde("doigts.L", meta["ref"]["q"]), float)
    u = np.array(rep["u"], float)
    out = {}
    for f in [a.temoin] + a.recalage:
        r = json.loads(Path(f).read_text(encoding="utf-8"))
        Rg = np.array(r["etape1_rigide"]["R"], float)
        arche = r.get("arche_FR3DV2_27_M4")
        d = u
        nom = "sans_arche"
        if arche:
            x = arche["doigts"][F]
            R0 = ma.rigide_arche(F, arche["obliquite_deg"], x["angle_retenu_deg"], arche["centre"])
            d = np.array(R0.vecteur(tuple(u)), float)
            nom = f"arche_beta_{arche['obliquite_deg']:g}_{arche['centre']}_a_{x['angle_retenu_deg']:g}"
        out[nom] = {"fichier": Path(f).name, "axe": unit(Rg @ T_ref[:3, :3] @ d)}
    del B5
    return out


def main():
    from fr3d.blender import exploration_dummy13 as ex
    from fr3d.articulations import b5_main as B5
    a = arguments()
    sc = ex.scene_vide()
    s_obj, _, s_info = ex.silhouette(sc, Path(a.bundle), 2)
    me = s_obj.data
    me.calc_loop_triangles()
    tri = [tuple(t.vertices) for t in me.loop_triangles]
    co = np.array([tuple(v.co) for v in me.vertices])
    ms = json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))
    lp = json.loads((RACINE / "fr3d/articulations/longueurs_phalanges.json").read_text(encoding="utf-8"))
    p0 = SCB.params_sans_conge()
    rep = B5.repere()
    art = {"ticket": "FR3DV2-27", "section": "docs/FR3DV2-27-arche-palmaire-methode.md § 3 (méthode), § 7 (chiffres)",
           "nature": "mesure seule : échelle de la MCP de l'auriculaire inchangée (0,87, provisoire, décision 7)",
           "script": "fr3d/blender/lecture_mcp_auriculaire.py", "silhouette": s_info,
           "regle": {"pas_cm": PAS_CM, "marge_bouts_cm": MARGE_BOUTS_CM, "rayon_section_cm": RAYON_SECTION_CM,
                     "phi_retenu_deg": PHI_RETENU_DEG, "iterations": SC.ITERATIONS_AXE_P1,
                     "decalage_station_cm": SC.DECALAGE_STATION_CM,
                     "asymetrie_miroir_cm": SC.ASYMETRIE_MIROIR_D13_CM}}
    ctxs = {}
    for cote, cle in (("G", "details_silhouette"), ("D", "details_silhouette_cote_droit")):
        c_ = co if cote == "G" else co * np.array([-1.0, 1.0, 1.0])
        bouts = {f: lp["peau"][cote]["doigts"][f]["bout_s"] for f in SCB.DOIGTS5}
        ctxs[cote] = contexte(c_, tri, ms[cle], bouts, cote, p0)
        journal(f"{cote} : contexte prêt")
    m = SC.marge_depuis_maillage(ctxs["G"][0].aretes_main)     # § 9 de FR3DV2-30 : la marge vient du maillage (G)
    art["marge_cm"] = m
    axes_b_g = axes_b(a, rep)
    exces = {}
    for cote, (ctx, chs) in ctxs.items():
        cb = "L" if cote == "G" else "R"
        by0 = {c["nom"]: c for c in chs}
        by_act = {c["nom"]: c for c in SC.toutes(cb, B5.PARAMS)}
        B, aB = ctx.base_axe[F]
        o = {"B": [r4(x) for x in B], "a_B": [r4(x) for x in aB], "lectures": {}}
        # contrôle du banc : les deux lectures de FR3DV2-30 § 13 (`base`, `poignet_base`), rejouées par ce script ; leur
        # `peau_cm` doit égaler celui de sections_charnieres.json (station_mcp), qui ne dépend pas de la géométrie de B5
        lectures = {"controle_base": (aB, {"axe": [r4(x) for x in aB]}),
                    "controle_poignet_base": (unit(B - ctx.W_c), {"axe": [r4(x) for x in unit(B - ctx.W_c)]})}
        for phi in PHIS_DEG:
            ax, info = axe_mc5(ctx, phi)
            info["angle_avec_a_B_deg"] = r4(angle(ax, aB))
            info["angle_avec_poignet_base_deg"] = r4(angle(ax, B - ctx.W_c))
            lectures[f"a_phi_{phi:g}"] = (ax, info)
        if cote == "G":
            for nom, x in axes_b_g.items():
                lectures[f"b_{nom}"] = (x["axe"], {"fichier": x["fichier"], "axe": [r4(v) for v in x["axe"]],
                                                   "angle_avec_a_B_deg": r4(angle(x["axe"], aB))})
        ref = lectures[f"a_phi_{PHI_RETENU_DEG:g}"][0]
        for nom, (ax, info) in lectures.items():
            info = dict(info)
            info["angle_avec_lecture_a_retenue_deg"] = r4(angle(ax, ref))
            info["verdict"] = verdict(ctx, by0, by_act, m, ax, 0.0)
            info["station_decalee"] = {f"{d:+.1f}": verdict(ctx, by0, by_act, m, ax, d)
                                       for d in (-SC.DECALAGE_STATION_CM, SC.DECALAGE_STATION_CM)}
            o["lectures"][nom] = info
            exces[(cote, nom)] = info["verdict"].get("exces_cm")
            journal(f"{cote} {nom} : {info['verdict']} ; ±0,3 : {info['station_decalee']}")
        art[cote] = o
    gd = {}
    for phi in PHIS_DEG:
        nom = f"a_phi_{phi:g}"
        eg, ed = exces.get(("G", nom)), exces.get(("D", nom))
        gd[nom] = {"exces_G_moins_D_cm": r4(eg - ed) if eg is not None and ed is not None else None,
                   "angle_axes_G_D_deg": r4(angle(np.array(art["G"]["lectures"][nom]["axe"]),
                                                  np.array(art["D"]["lectures"][nom]["axe"])))}
    art["ecart_G_D"] = gd
    art["duree_s"] = round(time.time() - DEBUT, 1)
    Path(a.sortie).write_text(json.dumps(art, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    journal(f"écrit {a.sortie}")


if __name__ == "__main__":
    main()
