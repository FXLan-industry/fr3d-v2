"""FR3DV2-27 § 14 : les axes de la CMC du pouce — ceux du code, lus dans le repère de la main, et la rotation conjointe
qu'ils produisent seuls (sans la loi de couplage). LECTURE SEULE : B5 n'est pas modifié.

    python -m fr3d.checks.axes_cmc_pouce            # axes + rotation conjointe aux neuf poses -> stdout (JSON)

Étape 1 (§ 14.1) — pour chacun des trois axes (flexion-extension `fe`, abduction-adduction `aa`, pronation = l'axe
propre du métacarpien au neutre `t_neutre`) : direction (u, v, w) dans le repère de la main (u vers le bout des doigts,
v cubital, w palmaire ; main gauche, repère de B4/B5), angle avec l'axe du 2ᵉ métacarpien (la barre `index_mc`, le long
de u), position relative à ce métacarpien (point de l'axe le plus proche de la droite du 2ᵉ métacarpien : écart en v,
radial si < 0, et en w, palmaire si > 0).

Étape 3 (§ 14.3) — rotation conjointe du 1ᵉʳ métacarpien produite par les axes du code SEULS (loi de couplage
coupée) à une pose (φ, α). Deux lectures :
- `cardan` : la pose est relue avec les axes du repère de la paume (orthogonaux, concourants : torsion −90°, décalage 0,
  le § 10.8 de FR3DV2-26) — mêmes angles amenant le métacarpien sur la même direction (`B5.cmc_lue`) ; ce qui reste est
  une rotation autour de l'axe propre du métacarpien, signée comme la pronation du code (> 0 : pulpe vers les doigts).
  Dans le modèle orthogonal, cette lecture rend exactement le ψ de la loi : c'est la quantité que la loi remplace ;
- `swing_twist` : la torsion autour de l'axe propre dans la décomposition « balancement minimal puis torsion »
  (sans repère de référence ; même signe).
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import replace

from fr3d.articulations import b5_main as B5
from fr3d.mesh.maillage import add, cross, dot, norm, scale, sub, unit

LONGUEURS = (0.9, 1.0, 1.1)


def repere_orthogonal(p: B5.Parametres = B5.PARAMS) -> B5.Parametres:
    """Les axes du repère de la paume : FE = −w, AA ⟂ FE et ⟂ métacarpien, concourants en C (FR3DV2-26 § 10.8)."""
    return replace(p, cmc_torsion_deg=-90.0, cmc_decalage_rel=0.0, cmc_aa_depuis_base_rel=0.0)


def _uvw(x) -> list:
    r = B5.repere()
    return [round(dot(x, r[k]), 6) for k in ("u", "v", "w")]


def _droites_proches(P1, d1, P2, d2):
    """Points les plus proches de deux droites (P1 + s d1, P2 + t d2)."""
    w0 = sub(P1, P2)
    a, b, c = dot(d1, d1), dot(d1, d2), dot(d2, d2)
    d, e = dot(d1, w0), dot(d2, w0)
    den = a * c - b * b
    if abs(den) < 1e-12:
        return P1, add(P2, scale(d2, e / c))
    s = (b * e - c * d) / den
    t = (a * e - b * d) / den
    return add(P1, scale(d1, s)), add(P2, scale(d2, t))


def mc2(p: B5.Parametres = B5.PARAMS) -> dict:
    """L'axe du 2ᵉ métacarpien : la barre `index_mc` va le long de u, en v = v_doigt('index'), w = 0, jusqu'à la MCP."""
    r = B5.repere()
    return {"P": B5.centres_doigt("index", p)["mcp"], "d": r["u"]}


def lire_axe(nom: str, P, d, p: B5.Parametres = B5.PARAMS) -> dict:
    r = B5.repere()
    m = mc2(p)
    d = unit(d)
    ang = math.degrees(math.acos(max(-1.0, min(1.0, dot(d, m["d"])))))
    # projection dans le plan de la paume (u, v) et inclinaison hors du plan (vers w)
    du, dv, dw = dot(d, r["u"]), dot(d, r["v"]), dot(d, r["w"])
    q_axe, q_mc = _droites_proches(P, d, m["P"], m["d"])
    off = sub(q_axe, q_mc)
    return {
        "axe": nom,
        "direction_uvw": [round(du, 4), round(dv, 4), round(dw, 4)],
        "angle_avec_2e_metacarpien_deg": round(ang, 2),
        "angle_droite_avec_2e_metacarpien_deg": round(min(ang, 180.0 - ang), 2),
        "angle_avec_normale_paume_w_deg": round(math.degrees(math.acos(max(-1.0, min(1.0, abs(dw))))), 2),
        "inclinaison_hors_plan_paume_deg": round(math.degrees(math.asin(max(-1.0, min(1.0, abs(dw))))), 2),
        "projection_dans_la_paume_depuis_u_vers_moins_v_deg": (
            round(math.degrees(math.atan2(-dv, du)), 2) if math.hypot(du, dv) > 1e-9 else None),
        "point_de_l_axe_uvw_cm": _uvw(sub(P, r["W"])),
        "point_le_plus_proche_du_2e_mc_uvw_cm": _uvw(sub(q_axe, r["W"])),
        "ecart_au_2e_mc_cm": {"u": round(dot(off, r["u"]), 4),
                              "v (radial < 0)": round(dot(off, r["v"]), 4),
                              "w (palmaire > 0)": round(dot(off, r["w"]), 4),
                              "distance": round(norm(off), 4)},
    }


def axes(p: B5.Parametres = B5.PARAMS, axes_fn=None) -> dict:
    """Les axes `axes_fn(p)` (défaut : ceux de B5, `B5.axes_cmc`) lus dans la main."""
    a = (axes_fn or B5.axes_cmc)(p)
    out = {"fe": lire_axe("flexion-extension (fixe, trapèze)", a["P_fe"], a["fe"], p),
           "aa": lire_axe("abduction-adduction (au neutre, base du métacarpien)", a["P_aa"], a["aa"], p),
           "pronation": lire_axe("pronation (axe propre du métacarpien au neutre)", a["C"], a["t_neutre"], p)}
    n = a["n"]
    out["entre_axes"] = {
        "angle_fe_aa_deg": round(math.degrees(math.acos(dot(a["fe"], a["aa"]))), 3),
        "angle_aa_metacarpien_deg": round(math.degrees(math.acos(abs(dot(a["aa"], a["t_neutre"])))), 3),
        "angle_fe_metacarpien_deg": round(math.degrees(math.acos(abs(dot(a["fe"], a["t_neutre"])))), 3),
        "normale_commune_uvw": [round(x, 4) for x in _uvw(n)],
        "distance_entre_axes_cm": round(abs(dot(sub(a["P_aa"], a["P_fe"]), unit(cross(a["fe"], a["aa"])))), 4),
        "fe_egal_moins_w": norm(add(a["fe"], B5.repere()["w"])) < 1e-12,
    }
    return out


def rotation_conjointe(phi: float, alpha: float, p: B5.Parametres = B5.PARAMS, R=None) -> dict:
    """Rotation axiale du 1ᵉʳ métacarpien produite par les axes de `p` seuls (loi coupée) à (φ, α) : voir l'en-tête.
    `R` : la rotation de CMC déjà calculée avec d'autres axes (`mesure_axes_publies`) ; sans `R`, celle des axes de
    Hollister (`B5.axes_cmc_hollister`, les axes de B5 jusqu'à FR3DV2-27 § 15). La relecture se fait toujours avec les
    axes du repère de la paume (Hollister ramenés orthogonaux et concourants)."""
    t_n = B5.t_neutre(p)
    if R is None:
        R = B5.rigide_cmc(phi, alpha, p, B5.axes_cmc_hollister(p))
    d = unit(R.vecteur(t_n))
    po = repere_orthogonal(p)
    ao = B5.axes_cmc_hollister(po)
    phi0, alpha0 = B5.cmc_lue(d, po, depart=(phi, alpha), axes=ao)
    R0 = B5.rigide_cmc(phi0, alpha0, po, ao)
    reste = R0.inverse().apres(R)
    gamma = B5._angle_signe(reste.R, t_n)
    # swing-twist : torsion autour de t_n de la rotation R (vectorielle) — quaternion projeté sur t_n
    Rm = R.R
    tr = Rm[0][0] + Rm[1][1] + Rm[2][2]
    qw = math.sqrt(max(0.0, 1.0 + tr)) / 2.0
    qv = ((Rm[2][1] - Rm[1][2]) / (4 * qw), (Rm[0][2] - Rm[2][0]) / (4 * qw), (Rm[1][0] - Rm[0][1]) / (4 * qw))
    tw = 2.0 * math.degrees(math.atan2(dot(qv, t_n), qw))
    return {"phi_deg": phi, "alpha_deg": alpha, "cardan_deg": round(gamma, 3), "swing_twist_deg": round(tw, 3),
            "relu_axes_paume_deg": [round(phi0, 3), round(alpha0, 3)],
            "direction_residuelle": round(norm(sub(unit(R0.vecteur(t_n)), d)), 9)}


def sensibilite_inclinaison_fe(poses=((16.1, 22.0), (21.5, 22.0)), angles=(15.0, 30.0, 45.0)) -> dict:
    """POUR SITUER, pas un choix (§ 14.6) : la conjointe (Cardan) quand l'axe FE est incliné de −w de θ vers ±u, ±v
    (l'AA gardé tel que `B5.axes_cmc` le construit). Aucun axe de B5 n'est déplacé : l'échange est local à l'appel."""
    orig = B5.axes_cmc_hollister
    r = B5.repere()
    out = {}
    for nom, d in (("+u", r["u"]), ("-u", scale(r["u"], -1.0)), ("+v", r["v"]), ("-v", scale(r["v"], -1.0))):
        for th in angles:
            fe = unit(add(scale(r["w"], -math.cos(math.radians(th))), scale(d, math.sin(math.radians(th)))))

            def axes_inclines(p=B5.PARAMS, fe=fe):
                a = dict(orig(p))
                a["fe"] = fe
                return a
            vals = []
            for phi, alpha in poses:
                R = B5.rigide_cmc(phi, alpha, B5.PARAMS, axes_inclines())
                vals.append(rotation_conjointe(phi, alpha, B5.PARAMS, R=R)["cardan_deg"])
            out[f"{nom} {th:g}"] = vals
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--sensibilite" in sys.argv:
        print(json.dumps(sensibilite_inclinaison_fe(), ensure_ascii=False, indent=1))
        return
    out = {"axes": {f"x{k}": axes(B5.avec_longueur(B5.PARAMS.longueur_main * k)) for k in LONGUEURS}}
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
