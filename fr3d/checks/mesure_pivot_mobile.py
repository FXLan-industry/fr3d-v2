"""FR3DV2-27 § 19 : la trajectoire de la base du 1ᵉʳ métacarpien et les trois oppositions avec le pivot mobile
(`fr3d.checks.pivot_mobile`), PAUME RIGIDE, arche engagée (`arche_flexion`, ligne de base `306772b`).

Pour chaque configuration du pivot (`pivot_mobile.configurations()` : fixe = aujourd'hui, mobile engagé, ±5 mm) et
chaque longueur (× 0,9 / 1,0 / 1,1) :
- les trois oppositions (index = pince, annulaire, auriculaire), le solveur du code tel quel (`cm.resoudre_opposition`,
  marge CMC 5°), pivot et arche installés : résidu, face à face, bornes actives, résidu en vecteur, interpénétrations
  (`arche_flexion.pieces_posees` / `interpenetrations`, le pivot reste installé dessous) ;
- la TRAJECTOIRE de la base du 1ᵉʳ métacarpien : (u, v, w) au neutre, aux deux poses ouvertes (extension + abduction :
  aux butées anatomiques ; au coin du domaine réduit de la marge, celui du solveur) et aux trois oppositions ; le
  déplacement depuis chaque pose ouverte ; le centre de CMC (pivot) ; la distance signée au contour de la paume.

    python -m fr3d.checks.mesure_pivot_mobile [--processus N] [--configurations a,b,...]
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import arche_flexion as A
from fr3d.checks import main as cm
from fr3d.checks import mesure_arche as MA
from fr3d.checks import pivot_mobile as PM

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "fr3d/articulations/mesures_pivot_mobile.json"
LONGUEURS = (0.9, 1.0, 1.1)
DOIGTS = ("index", "annulaire", "auriculaire")
ARCHE = "engagee"
MCP_BALAYAGE = (30.0, 45.0, 60.0, 75.0, 90.0)   # § 22.4 : MCP de l'auriculaire replié (référence : 90°, la cible)


def _p(k: float) -> B5.Parametres:
    return B5.avec_longueur(B5.PARAMS.longueur_main * k)


def pose_de(s: dict) -> dict:
    return {"doigts": {s["doigt"]: s["t_index_deg"]},
            "pouce": {"cmc_flexion": s["cmc_flexion_deg"], "cmc_abduction": s["cmc_abduction_deg"],
                      "flexion": s["flexion_pouce_deg"]}}


def poses_ouvertes(p: B5.Parametres) -> dict:
    """Pouce ouvert = extension ET abduction de CMC : aux butées anatomiques, et au coin du domaine du solveur."""
    b, m = B5.bornes_pouce(p), cm.MARGE_BUTEES_CMC_DEG
    return {"ouverte_butees": {"pouce": {"cmc_flexion": b["cmc_flexion"][0], "cmc_abduction": b["cmc_abduction"][1]}},
            "ouverte_domaine": {"pouce": {"cmc_flexion": b["cmc_flexion"][0] + m,
                                          "cmc_abduction": b["cmc_abduction"][1] - m}},
            "neutre": None}


def lecture(pose, p, contour) -> dict:
    b = PM.base_mc1(pose, p)
    return {"cmc_flexion_deg": PM.flexion_de(pose), "degre_opposition": round(PM.degre_opposition(PM.flexion_de(pose), p), 6),
            "base_uvw_cm": [round(c, 4) for c in b], "pivot_uvw_cm": [round(c, 4) for c in PM.pivot(pose, p)],
            "distance_contour_cm": round(PM.distance_signee(b[:2], contour), 4),
            "distance_axe_mc2_cm": round(PM.distance_axe_mc2(b, p), 4),
            "ecart_manchon_axe_cm": {m: round(PM.ecart_manchon_axe(pose, p, m), 4)
                                     for m in ("repere", "axe_sur_main", "pivot_fixe")}}


def tache(arg):
    conf, doigt, k = arg
    p = _p(k)
    amp = PM.configurations(p)[conf]
    arche = A.configurations()[ARCHE]
    t0 = time.time()
    PM.installer(amp, arche)
    try:
        s = cm.resoudre_opposition(doigt, "L", p)
        d = MA.diagnostic(s, p)
        r = {c: s[c] for c in ("exacte", "residu_cm", "face_a_face_deg", "t_index_deg", "cmc_flexion_deg",
                               "cmc_abduction_deg", "flexion_pouce_deg")}
        r.update(bornes_actives=d["bornes_actives"], residu_vecteur_uvw_cm=d["residu_vecteur_uvw_cm"],
                 base=lecture(pose_de(s), p, PM.contour_paume(p)))
        if doigt == "auriculaire":      # § 22.4 : pose des photos (auriculaire replié à sa MCP), indicateur sans cible
            # AVANT `pieces_posees` : celle-ci réinstalle l'arche et laisse B5.transformations sans le pivot
            r["recouvrement_auriculaire"] = {f"mcp_{a:g}": PM.recouvrement_auriculaire(pose_de(s), p, a)
                                             for a in MCP_BALAYAGE}
            r["recouvrement_auriculaire"]["reference"] = f"mcp_{PM.MCP_AURICULAIRE_REPLIE_DEG:g}"
        paires, n = PM.interpenetrations(PM.pieces_posees(pose_de(s), arche, p))
        r.update(interpenetrations=paires, paires_controlees=n)
        r["duree_s"] = round(time.time() - t0, 1)
    finally:
        PM.desinstaller()
    return (conf, doigt, f"x{k}"), r


def ouvertes(conf: str, k: float) -> dict:
    p = _p(k)
    PM.installer(PM.configurations(p)[conf], A.configurations()[ARCHE])
    try:
        c = PM.contour_paume(p)
        out = {n: lecture(pose, p, c) for n, pose in poses_ouvertes(p).items()}
        for n, pose in poses_ouvertes(p).items():
            out[n]["interpenetrations"] = PM.interpenetrations(PM.pieces_posees(pose, A.configurations()[ARCHE], p))[0]
        return out
    finally:
        PM.desinstaller()


def trajectoire(o: dict, opp: dict) -> dict:
    """Déplacement (u, v, w) et norme de la base, de chaque pose ouverte à chaque opposition."""
    out = {}
    for n in ("ouverte_butees", "ouverte_domaine"):
        b0 = o[n]["base_uvw_cm"]
        for d, r in opp.items():
            b = r["base"]["base_uvw_cm"]
            dv = [round(b[i] - b0[i], 4) for i in range(3)]
            out.setdefault(n, {})[d] = {"deplacement_uvw_cm": dv, "norme_cm": round(sum(x * x for x in dv) ** 0.5, 4)}
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    n = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else 8
    confs = (sys.argv[sys.argv.index("--configurations") + 1].split(",") if "--configurations" in sys.argv
             else list(PM.configurations()))
    t0 = time.time()
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RACINE, capture_output=True, text=True).stdout.strip()
    out = {"ticket": "FR3DV2-27", "section": "docs/FR3DV2-27-arche-palmaire-methode.md § 19",
           "commande": "python -m fr3d.checks.mesure_pivot_mobile --processus N", "b5_au_commit": sha,
           "nature": "mesure : B5 n'est pas modifié (pivot et arche installés dans le processus) ; paume rigide",
           "pivot": {"statut": PM.STATUT, "direction_uvw": list(PM.DIRECTION_UVW),
                     "amplitudes_cm": {c: round(a, 6) for c, a in PM.configurations().items() if c in confs},
                     "amplitudes_par_longueur_cm": {f"x{k}": {c: round(a, 6) for c, a in
                                                              PM.configurations(_p(k)).items() if c in confs}
                                                    for k in LONGUEURS},
                     "composante_w_cm": PM.COMPOSANTE_W_CM, "direction_w_uvw": list(PM.DIRECTION_W_UVW),
                     "configuration_engagee": PM.AMPLITUDE_ENGAGEE,
                     "degre_opposition": "min(1, max(0, cmc_flexion / phi_plafond))",
                     "phi_plafond_deg": PM.phi_plafond(), "butee_flexion_deg": B5.PARAMS.butee_cmc("flexion"),
                     "translation": "s * (A * v + composante_w * w), A = 0 : pivot fixe",
                     "repere_translate": "origine, axes de Crisco (os du pouce) et axe + bras de CMC (os virtuel "
                                         f"{PM.REPERE_CMC})",
                     "exclusions_os": sorted(" / ".join(e) for e in PM.exclusions()),
                     "alignement": {"statut": PM.STATUT_ALIGNEMENT,
                                    "amplitude_alignee_cm": {f"x{k}": round(PM.amplitude_alignee(_p(k)), 4)
                                                             for k in LONGUEURS},
                                    "axe_mc2_uv": {f"x{k}": [[round(c, 4) for c in x] for x in PM.axe_mc2(_p(k))]
                                                   for k in LONGUEURS},
                                    "pose_plafond": PM.pose_plafond()}},
           "arche": {"configuration": ARCHE, "angles_deg": A.configurations()[ARCHE]},
           "contour_paume_uv_cm": [[round(c, 4) for c in q] for q in PM.contour_paume()],
           "parametres": {"butees_cmc_deg": dict(B5.PARAMS.butees_cmc), "marge_cmc_deg": cm.MARGE_BUTEES_CMC_DEG,
                          "face_a_face_max_deg": cm.FACE_A_FACE_MAX_DEG, "longueurs": list(LONGUEURS),
                          "trapeze_torsion_deg": B5.PARAMS.trapeze_torsion_deg, "cmc_uvw_cm": list(B5.PARAMS.cmc)},
           "oppositions": {}, "poses_ouvertes": {}, "trajectoire": {}}
    T = [(c, d, k) for c in confs for d in DOIGTS for k in LONGUEURS]
    with Pool(n) as pool:
        for (c, d, k), r in pool.imap_unordered(tache, T):
            out["oppositions"].setdefault(c, {}).setdefault(d, {})[k] = r
            print(c, d, k, r["exacte"], r["residu_cm"], r["face_a_face_deg"], r["base"], len(r["interpenetrations"]),
                  flush=True)
    for c in confs:
        for k in LONGUEURS:
            o = ouvertes(c, k)
            out["poses_ouvertes"].setdefault(c, {})[f"x{k}"] = o
            out["trajectoire"].setdefault(c, {})[f"x{k}"] = trajectoire(
                o, {d: out["oppositions"][c][d][f"x{k}"] for d in DOIGTS})
    out["duree_s"] = round(time.time() - t0, 1)
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"écrit {SORTIE} ({out['duree_s']} s)")


if __name__ == "__main__":
    main()
