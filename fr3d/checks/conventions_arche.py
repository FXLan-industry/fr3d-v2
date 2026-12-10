"""FR3DV2-27 — les trois conventions de M2, prouvées sur un cas lisible (docs/FR3DV2-27-arche-palmaire-methode.md § 8).

    python -m fr3d.checks.conventions_arche       # -> fr3d/articulations/conventions_arche.json (< 1 s)

LECTURE SEULE : rien n'est modifié dans B5. L'arche virtuelle est celle de `mesure_arche` (même `installer_arche`).

1. Le signe du résidu : `cm._residu` rend-il « pouce − cible » ou « cible − pouce » ? Lu sur la pose de M0 de
   l'auriculaire (× 1,0) : le vecteur rendu est comparé aux deux différences, recalculées à partir de `cm.bouts`.
2. Le sens de +w : palmaire ou dorsal ? Trois ancrages qui ne dépendent pas de M2 : (a) le repère de B4 (w pointe vers
   le plan médian du corps, côté cuisse : la paume, main pendante en position neutre) ; (b) la flexion d'un doigt
   (t > 0, le côté des butées de flexion dessinées) amène le bout vers +w ; (c) le neutre du pouce, mesuré sur la peau
   (`pouce_neutre_palmaire_deg` > 0), porte le métacarpien du pouce vers +w.
3. Le sens de rotation : `B5.rotation` est-elle directe (règle de la main droite) ? Et un angle d'arche a > 0 tourne-t-il
   le métacarpien comme la flexion des doigts (même axe +v, même signe) ?

Le cas de contrôle (imposé) : la CMC 5 seule, flexion de 10° (β = 0, a = +10°), doigt au repos (t = 0), pouce au
neutre ; le déplacement du centre du bout de l'auriculaire en (u, v, w), et le même calcul à la main
(Δu = L (cos 10° − 1), Δv = 0, Δw = L sin 10°, L = distance du centre de CMC au bout le long de u).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import main as cm
from fr3d.checks import mesure_arche as MA
from fr3d.mesh.maillage import add, cross, dot, norm, scale, sub

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "fr3d/articulations/conventions_arche.json"
ANGLE_CONTROLE_DEG = 10.0


def _uvw(x) -> dict:
    """Composantes (u, v, w) d'un VECTEUR (déplacement), en cm."""
    r = B5.repere()
    return {k: round(dot(x, r[k]), 4) for k in ("u", "v", "w")}


def _uvw_point(q) -> dict:
    return _uvw(sub(q, B5.repere()["W"]))


def preuve_residu() -> dict:
    m0 = json.loads((RACINE / "fr3d/articulations/mesures_arche_m0.json").read_text(encoding="utf-8"))
    s = m0["resultats"]["auriculaire"]["x1.0"]
    p = MA._longueur(1.0)
    MA.installer_arche(None)
    x = (s["t_index_deg"], s["cmc_flexion_deg"], s["cmc_abduction_deg"], s["flexion_pouce_deg"])
    q = cm.bouts(cm._pose_pince(x, "auriculaire"), "L", p, "auriculaire")
    cible = add(q["index"], scale(q["dir_index"], q["r_index"] + q["r_pouce"] + cm.ECART_PINCE_CM))
    res = cm._residu(x, "L", p, "auriculaire")
    pm, mp = sub(q["pouce"], cible), sub(cible, q["pouce"])
    # même pose, cible déplacée du résidu : la distance s'annule si le résidu est « pouce − cible »
    apres = sub(q["pouce"], add(cible, res))
    return {"pose_m0_auriculaire_x1.0": {k: s[k] for k in ("t_index_deg", "cmc_flexion_deg", "cmc_abduction_deg",
                                                          "flexion_pouce_deg")},
            "residu_rendu_uvw_cm": _uvw(res),
            "pouce_moins_cible_uvw_cm": _uvw(pm), "cible_moins_pouce_uvw_cm": _uvw(mp),
            "ecart_au_pouce_moins_cible_cm": round(norm(sub(res, pm)), 12),
            "ecart_a_cible_moins_pouce_cm": round(norm(sub(res, mp)), 6),
            "centre_pouce_uvw_cm": _uvw_point(q["pouce"]), "cible_uvw_cm": _uvw_point(cible),
            "distance_si_la_cible_avance_du_residu_cm": round(norm(apres), 12),
            "verdict": "résidu = centre du pouce − cible : le déplacement qui manque à la cible (au bout du doigt)"}


def preuve_w() -> dict:
    r = B5.repere()
    p = B5.PARAMS
    c = B5.centres_doigt("auriculaire")
    T = B5.transformations({"doigts": {"auriculaire": 30.0}})
    t_n = B5.t_neutre(p)
    return {"repere": {k: [round(c_, 6) for c_ in r[k]] for k in ("W", "u", "v", "w")},
            "u_x_v_scalaire_w": round(dot(cross(r["u"], r["v"]), r["w"]), 9),
            "a_w_vers_le_plan_median": {"W_x_cm": round(r["W"][0], 4), "w_x": round(r["w"][0], 6),
                                         "lecture": "main gauche à x > 0, w a une composante −x : w pointe vers le "
                                                    "plan médian (la cuisse), le côté de la paume main pendante"},
            "b_flexion_doigt_t30_deplacement_bout_auriculaire_uvw_cm":
                _uvw(sub(T["auriculaire_p3"].point(c["bout"]), c["bout"])),
            "b_butees_doigt_deg": {"flexion_mcp": p.butee("mcp"), "extension": -p.butee_extension_deg},
            "c_pouce_neutre_palmaire_deg": p.pouce_neutre_palmaire_deg,
            "c_t_neutre_uvw": _uvw(t_n),
            "verdict": "+w = palmaire (vers la paume)"}


def preuve_rotation() -> dict:
    R = B5.rotation((0.0, 0.0, 1.0), 90.0)
    x = B5.appliquer(R, (1.0, 0.0, 0.0))
    return {"rotation_z_90_de_x": [round(c, 9) for c in x],
            "lecture": "rotation directe (main droite) : +90° autour de z amène x sur +y",
            "axe_arche_beta0_uvw": _uvw(MA.axe_arche(0.0)), "axe_flexion_doigts_uvw": _uvw(B5.repere()["v"]),
            "axe_arche_beta90_uvw": _uvw(MA.axe_arche(90.0)),
            "verdict": "a > 0 à β = 0 : même axe (+v) et même signe que la flexion des doigts — la tête du "
                       "métacarpien va vers +w (paume)"}


def controle_cmc5_10deg() -> dict:
    """La CMC 5 seule à 10° de flexion (β = 0), doigt au repos, pouce au neutre : le bout de l'auriculaire."""
    out = {}
    c = B5.centres_doigt("auriculaire")
    a = math.radians(ANGLE_CONTROLE_DEG)
    for centre in MA.CENTRES:
        MA.installer_arche("auriculaire", 0.0, ANGLE_CONTROLE_DEG, centre)
        T = B5.transformations(None)
        MA.installer_arche(None)
        d = _uvw(sub(T["auriculaire_p3"].point(c["bout"]), c["bout"]))
        C = MA.centre_cmc("auriculaire", centre)
        L = _uvw_point(c["bout"])["u"] - C[0]
        out[centre] = {"centre_cmc_uvw_cm": [round(z, 4) for z in C], "L_centre_bout_cm": round(L, 4),
                       "deplacement_bout_uvw_cm": d,
                       "a_la_main_uvw_cm": {"u": round(L * (math.cos(a) - 1), 4), "v": 0.0,
                                            "w": round(L * math.sin(a), 4)}}
    # la même flexion de 10°, posée sur l'opposition de M0 (× 1,0, mêmes angles du pouce et du doigt) : la cible bouge
    # de Δ, le résidu (pouce − cible) de −Δ
    m0 = json.loads((RACINE / "fr3d/articulations/mesures_arche_m0.json").read_text(encoding="utf-8"))
    s = m0["resultats"]["auriculaire"]["x1.0"]
    p = MA._longueur(1.0)
    x = (s["t_index_deg"], s["cmc_flexion_deg"], s["cmc_abduction_deg"], s["flexion_pouce_deg"])
    lect = {}
    for a_deg in (0.0, ANGLE_CONTROLE_DEG):
        MA.installer_arche("auriculaire", 0.0, a_deg, "buchholz")
        res = cm._residu(x, "L", p, "auriculaire")
        lect[f"a_{a_deg:g}"] = {"residu_uvw_cm": _uvw(res), "residu_cm": round(norm(res), 4)}
    MA.installer_arche(None)
    out["sur_la_pose_m0_x1.0_buchholz"] = lect
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out = {"ticket": "FR3DV2-27", "section": f"{MA.DOC} § 8", "nature": "lecture seule, B5 inchangé",
           "commande": "python -m fr3d.checks.conventions_arche",
           "1_signe_du_residu": preuve_residu(), "2_sens_de_w": preuve_w(), "3_sens_de_rotation": preuve_rotation(),
           "controle_cmc5_flexion_10deg": controle_cmc5_10deg()}
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
