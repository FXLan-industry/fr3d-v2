"""FR3DV2-30 § 16 — la charnière compacte de la famille distale, MESURÉE contre la peau locale (docs/FR3DV2-30-sections-
charnieres.md § 16).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/charniere_compacte.py -- \
        --bundle <dossier>/human_base_meshes_bundle.blend [--sortie fr3d/articulations/sections_charnieres.json]

La peau est lue une fois par côté (comme `fr3d/blender/echelle_charnieres.py`, dont ce script reprend le mesureur et
la règle de mesure de chaque charnière : § 2 pour les IPD, § 6.2 exacte pour l'IPP de l'auriculaire). Pour la famille
`SC.FAMILLE_COMPACTE`, B5 tel qu'il est par ailleurs, on mesure l'excès E (G / D) :

- de la charnière compacte (`b5_main.CharniereCompacte`, pièces au plancher), pour chaque jeu de `SC.JEUX_COMPACTE` et
  chaque angle de pont de `SC.ANGLES_PONT_DEG` ; le choix est `SC.compacte_retenue` (règle écrite avant les mesures) ;
- des variantes écartées, publiées avec leurs chiffres : le dessin de `charniere` (tenon + joues en disque) avec
  chaque cote au plancher (« épaisseurs une à une au plancher ») ; et l'homothétie au plancher (§ 15, relue dans
  la clé `echelle`).
Chaque variante publie : excès par charnière (G / D), direction θ et plan ξ où il est atteint, épaisseur minimale de
chaque pièce, diamètre d'axe. La clé `compacte` de l'artefact est écrite (les autres sont gardées telles quelles).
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
    print(f"[compacte {time.time() - DEBUT:7.1f} s] {msg}", flush=True)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", required=True)
    p.add_argument("--sortie", default=str(RACINE / "fr3d/articulations/sections_charnieres.json"))
    return p.parse_args(argv)


def params_compacte(cc):
    """B5 tel qu'il est, la famille distale portant la charnière compacte `cc` (sans congé : elle n'en a pas)."""
    fam = set(SC.FAMILLE_COMPACTE)
    return replace(B5.PARAMS, charniere_compacte=cc,
                   charnieres_compactes=tuple(sorted((n, True) for n in fam)),
                   conges_joues=tuple((k, v) for k, v in B5.PARAMS.conges_joues if k not in fam))


def params_plancher_tenon(rayon_phalange, jr, ja):
    """Variante écartée : le dessin de `charniere` (tenon, joues en disque de rayon distance_pont) avec chaque cote au
    plancher — axe Ø 0,10, paroi du tenon 0,10, joue 0,10, pont et becs Ø 0,10, axe affleurant ; la phalange distale
    passe ENTRE les joues (`controles_propres`) : j0 = rayon de la phalange + 0,01, d'où la largeur du tenon. Toute la
    main reçoit ce dessin (seules les charnières de la famille sont mesurées), sans congé ni échelle."""
    pl = B5.PLANCHER_EPAISSEUR_CM
    ch = B5.Charniere(rayon_axe=pl / 2, jeu_radial=jr, jeu_axial=ja, rayon_tenon=pl / 2 + jr + pl,
                      largeur_tenon=2.0 * (rayon_phalange + 0.01 - ja), epaisseur_joue=pl, depassement_axe=0.0,
                      rayon_pont=pl / 2, rayon_bec=pl / 2)
    return ch, replace(B5.PARAMS, charniere=ch, conges_joues=(), echelles_charnieres=())


def mesurer(mes, p, m, noms):
    out = {}
    for nom in noms:
        out[nom] = {}
        for c in ("G", "D"):
            x = mes[c].exces(nom, {}, m, p=p)
            out[nom][c] = {"exces_cm": SB.r4(x["exces_cm"]), "theta_deg": x.get("theta_deg"), "lieu": x.get("lieu"),
                           "plan": x.get("plan"),
                           "xi_cm": SB.r4(float(SC.plans(mes[c].r.by0[nom])[x["plan"]])) if "plan" in x else None,
                           "rayon_cm": SB.r4(x.get("rayon_cm")), "regle": x.get("regle")}
    return out


def epaisseurs(ch):
    ep = B5.epaisseurs_pieces(ch)
    return {"epaisseurs_pieces_cm": {k: round(v, 4) for k, v in ep.items()},
            "epaisseur_min_cm": round(min(ep.values()), 4), "piece_la_plus_mince": min(ep, key=ep.get),
            "diametre_axe_cm": round(2.0 * ch.rayon_axe, 4)}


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
    noms = SC.FAMILLE_COMPACTE
    res = {"famille": list(noms), "marge_cm": m, "silhouette": s_info, "plancher_cm": B5.PLANCHER_EPAISSEUR_CM,
           "b5_au_depart": {"echelles_charnieres": dict(B5.PARAMS.echelles_charnieres),
                            "charnieres_compactes": dict(B5.PARAMS.charnieres_compactes)},
           "regle": "SC.compacte_retenue : premier jeu de SC.JEUX_COMPACTE pour lequel un angle de pont de "
                    "SC.ANGLES_PONT_DEG fait tenir les cinq charnières (E ≤ 0 des deux côtés) ; l'angle à la plus "
                    "grande marge minimale (à égalité le plus petit)",
           "a_l_etat": mesurer(mes, B5.PARAMS, m, noms)}
    journal("état de départ mesuré")
    essais = []
    for lib, jeux in SC.JEUX_COMPACTE:
        for beta in SC.ANGLES_PONT_DEG:
            cc = replace(B5.PARAMS.charniere_compacte, angle_pont_deg=beta, **jeux)
            x = mesurer(mes, params_compacte(cc), m, noms)
            essais.append({"jeux": lib, "jeux_cm": jeux, "angle_pont_deg": beta,
                           "exces": {n: {c: v["exces_cm"] for c, v in x[n].items()} for n in noms},
                           "detail": x, "distance_pont_cm": round(cc.distance_pont, 4),
                           "angle_bec_deg": round(cc.angle_bec, 4), "demi_largeur_cm": round(cc.j1, 4),
                           **epaisseurs(cc)})
            E = max(v for ch in essais[-1]["exces"].values() for v in ch.values())
            journal(f"{lib}, pont {beta:4.1f}° : E max {E:+.4f}")
    res["essais"] = essais
    res["selection"] = SC.compacte_retenue(essais)
    journal(f"sélection : {res['selection']}")
    # variantes écartées
    ecartees = {}
    for lib, jeux in SC.JEUX_COMPACTE:
        x = {}
        for nom in noms:
            rr = B5.PARAMS.rayons[2 if nom.endswith("ipd") else 1]
            ch, p = params_plancher_tenon(rr, jeux["jeu_radial"], jeux["jeu_axial"])
            x[nom] = {**mesurer(mes, p, m, (nom,))[nom], **epaisseurs(ch), "largeur_tenon_cm": round(ch.largeur_tenon, 4),
                      "demi_largeur_cm": round(ch.j1, 4)}
        ecartees[f"tenon au plancher ({lib})"] = x
        journal(f"tenon au plancher ({lib}) mesuré")
    res["variantes_ecartees"] = ecartees
    res["duree_s"] = round(time.time() - DEBUT, 1)
    art = json.loads(Path(a.sortie).read_text(encoding="utf-8"))
    art["compacte"] = res
    Path(a.sortie).write_text(json.dumps(art, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    journal(f"écrit {a.sortie} (clé compacte)")


if __name__ == "__main__":
    main()
