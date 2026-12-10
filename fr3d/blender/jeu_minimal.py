"""FR3DV2-30 § 18 — le jeu minimal (0,03 cm) : la MARGE des charnières touchées, REMESURÉE contre la peau locale.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/jeu_minimal.py -- \
        --bundle <dossier>/human_base_meshes_bundle.blend [--sortie fr3d/articulations/sections_charnieres.json]

Retirer de la matière ne peut qu'améliorer la marge ; on la remesure quand même, par charnière touchée. Les
charnières touchées sont lues sur B5, pas listées ici : celles qui portent un retrait de phalange
(`Parametres.retraits_phalanges`) et celles dont l'alésage est agrandi par la règle (`b5_main.rayon_alesage` : jeu
radial dessiné sous `JEU_MINIMAL_CM`). Pour chacune, des deux côtés, la règle de mesure de la charnière, inchangée
(`echelle_charnieres.Mesureur.exces` : § 2, § 6.1 / § 13 pour les MCP, § 6.2 exacte à la commissure) :
- « avant » : B5 sans les retraits et sans la règle de l'alésage (l'état `c8734a4`) ;
- « après » : B5 tel qu'il est.
Publie l'excès E (G / D), θ et ξ, et les épaisseurs des pièces de la charnière. Clé `jeu_minimal` de l'artefact (les
autres clés sont gardées telles quelles).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import replace
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import numpy as np  # noqa: E402

from fr3d.articulations import b5_main as B5  # noqa: E402
from fr3d.blender import echelle_charnieres as EC  # noqa: E402
from fr3d.blender import sections_charnieres as SB  # noqa: E402
from fr3d.checks import sections_charnieres as SC  # noqa: E402

DEBUT = time.time()


def journal(msg):
    print(f"[jeu minimal {time.time() - DEBUT:7.1f} s] {msg}", flush=True)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", required=True)
    p.add_argument("--sortie", default=str(RACINE / "fr3d/articulations/sections_charnieres.json"))
    return p.parse_args(argv)


def touchees(p=B5.PARAMS) -> list[str]:
    retraits = {n for n, _, _ in p.retraits_lus()}
    toutes = {f"{d}_{j}" for d in B5.DOIGTS for j in B5.JOINTS} | {"pouce_mcp", "pouce_ip"}
    alesage = {n for n in toutes if p.dessin(n).a_l_echelle(p.echelle_charniere(n)).jeu_radial < B5.JEU_MINIMAL_CM}
    return sorted(retraits | alesage)


def mesurer(mes, p, m, noms):
    out = {}
    for nom in noms:
        out[nom] = {}
        for c in ("G", "D"):
            d, j = nom.rsplit("_", 1)
            if j == "mcp" and mes[c].mcp_p1.get(d, 0) is None:
                # § 13.3 / § 15.4 : P1 illisible sous la commissure (auriculaire) — la marge n'y est pas mesurable,
                # c'est la limite connue (MCP de l'auriculaire provisoire, FR3DV2-27) ; dit, pas estimé
                out[nom][c] = {"exces_cm": None, "statut": "non mesurable : P1 illisible sous la commissure (§ 13.3)"}
                continue
            x = mes[c].exces(nom, {}, m, p=p)
            out[nom][c] = {"exces_cm": SB.r4(x["exces_cm"]), "theta_deg": x.get("theta_deg"), "lieu": x.get("lieu"),
                           "plan": x.get("plan"),
                           "xi_cm": SB.r4(float(SC.plans(mes[c].r.by0[nom])[x["plan"]])) if "plan" in x else None,
                           "regle": x.get("regle")}
    return out


def main():
    from fr3d.blender import exploration_dummy13 as ex
    a = arguments()
    sc = ex.scene_vide()
    s_obj, _, s_info = ex.silhouette(sc, Path(a.bundle), 2)
    me = s_obj.data
    me.calc_loop_triangles()
    tri = [tuple(t.vertices) for t in me.loop_triangles]
    co = np.array([tuple(v.co) for v in me.vertices])
    ms = json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))
    lp = json.loads((RACINE / "fr3d/articulations/longueurs_phalanges.json").read_text(encoding="utf-8"))
    p0 = SB.params_sans_conge()
    mes, aretes = {}, None
    for cote, cle in (("G", "details_silhouette"), ("D", "details_silhouette_cote_droit")):
        c_ = co if cote == "G" else co * np.array([-1.0, 1.0, 1.0])
        bouts = {f: lp["peau"][cote]["doigts"][f]["bout_s"] for f in SB.DOIGTS5}
        _, chs, ctx, peau = SB.mesurer_cote(c_, tri, ms[cle], bouts, cote, p0)
        mes[cote] = EC.Mesureur(SB.Revision2(ctx, chs, peau), cote)
        aretes = ctx.aretes_main if cote == "G" else aretes
        journal(f"{cote} : peau lue")
    m = SC.marge_depuis_maillage(aretes)
    noms = touchees()
    res = {"charnieres": noms, "marge_cm": m, "silhouette": s_info, "jeu_minimal_cm": B5.JEU_MINIMAL_CM,
           "retraits_phalanges": [list(x) for x in B5.PARAMS.retraits_phalanges]}
    res["apres"] = mesurer(mes, B5.PARAMS, m, noms)
    journal("après mesuré")
    jm = B5.JEU_MINIMAL_CM
    B5.JEU_MINIMAL_CM = 0.0          # l'alésage d'avant (jeu radial 0,03·s) — la règle lit ce global à la construction
    try:
        res["avant"] = mesurer(mes, replace(B5.PARAMS, retraits_phalanges=()), m, noms)
    finally:
        B5.JEU_MINIMAL_CM = jm
    journal("avant mesuré")
    res["epaisseurs"] = {}
    for n in noms:
        ep = B5.epaisseurs_pieces(B5.PARAMS.dessin(n), B5.PARAMS.echelle_charniere(n))
        res["epaisseurs"][n] = {"epaisseurs_pieces_cm": {k: round(v, 4) for k, v in ep.items()},
                                "epaisseur_min_cm": round(min(ep.values()), 4), "piece_la_plus_mince": min(ep, key=ep.get)}
    res["identiques"] = {n: res["avant"][n] == res["apres"][n] for n in noms}
    for n in noms:
        journal(f"{n} : avant {res['avant'][n]['G']['exces_cm']} / {res['avant'][n]['D']['exces_cm']} ; après "
                f"{res['apres'][n]['G']['exces_cm']} / {res['apres'][n]['D']['exces_cm']}")
    res["duree_s"] = round(time.time() - DEBUT, 1)
    art = json.loads(Path(a.sortie).read_text(encoding="utf-8"))
    art["jeu_minimal"] = res
    Path(a.sortie).write_text(json.dumps(art, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    journal(f"écrit {a.sortie} (clé jeu_minimal)")


if __name__ == "__main__":
    main()
