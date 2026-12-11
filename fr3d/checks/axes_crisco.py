"""FR3DV2-27 § 15 : les axes hélicoïdaux de Crisco et al. 2015 (CMC du pouce in vivo), convertis du repère du trapèze
de Halilaj et al. 2013 dans le repère de la main de B5. LECTURE SEULE : B5 n'est pas modifié.

    python -m fr3d.checks.axes_crisco            # tableau des axes -> stdout (JSON) et fr3d/articulations/axes_crisco.json

SOURCES (valeurs telles qu'écrites ; doc § 15.1) :
- Crisco JJ, Halilaj E, Moore DC, Patel T, Weiss AP, Ladd AL, J Hand Surg Am 2015 ; 40(2) : 289-296, PMC4306611,
  Results : FE « oriented 63° (SD: 13°, CI: 4°) radial to the dorsal (-X) coordinate axis and elevated a mean of 21°
  (SD: 13°, CI: 34°) in the proximal direction from the trapezial articular plane (X-Z) », « intersecting the dorsal
  volar (X-Y) plane 3.1 mm (SD: 1.9 mm …) proximal and 2.1 mm (SD: 1.6 mm …) dorsal to the origin » ; AA « oriented a
  mean of 4° (SD: 11°, CI: 3°) from the volar (X) coordinate axis in the ulnar direction, and … elevated a mean of 25°
  (SD: 14°, CI: 4.°) from the trapezial articular plane in a distal direction », « intersecting the radial-ulnar (Y-Z)
  plane 9.2 mm (SD: 2.0 mm …) distal and 0.6 mm (SD: 1.5 mm …) ulnar from the origin » ; repère « the positive x-axis
  was volar, the positive y-axis was proximal, and the positive z-axis was radial », origine au point de selle.
- Halilaj E et al., J Biomech 2013 ; 46(5) : 1031-1034, PMC3594374, § 2.2-2.3 : Z_TPM = direction principale
  cubito-radiale, Y_TPM = Z × k « distal-to-proximal », X_TPM = Y × Z « dorsal-to-volar » ; neutre = « the position
  where the axes of the two segment coordinate systems are aligned ».
- Crisco JJ et al., J Biomech Eng 2015 ; 137(10) : 101002, PMC4574857 (« Envelope », Halilaj co-auteur), Methods :
  flexion, adduction, extension, abduction « directed along the Z (azi = 90 deg), X (azi = 0), −Z (azi = −90 deg), and
  –X (azi = 180 deg) axes », règle de la main droite ; « A positive ele angle, where the screw axis points in the
  proximal direction, indicates coupling with internal rotation » ; l'azimut de « neutral-to-flexion » : « 117 deg
  (31 deg) ».

AZIMUT : depuis +X vers +Z (convention de l'Envelope). FE : « 63° radial to −X » = 180 − 63 = 117° (le même chiffre
que l'azimut moyen de la flexion de l'Envelope, 117°) ; élévation +21° (proximale). AA : « 4° from X in the ulnar
direction » = −4°, élévation −25° (distale) : c'est l'axe orienté pour l'ADDUCTION (azi 0 = adduction).

HYPOTHÈSES DE POSE DU TRAPÈZE DANS B5 (aucune source ne donne le repère du trapèze par rapport au 2ᵉ métacarpien ou à
la paume ; doc § 15.2) — marquées « hypothèse » :
- H1 : au neutre de B5, le repère du trapèze coïncide avec celui du 1ᵉʳ métacarpien (définition du neutre de Halilaj
  2013) et Y_TPM (proximal) est l'opposé de l'axe propre du métacarpien au neutre (−t_neutre, le neutre mesuré de B5) ;
- H2 : la torsion autour de cet axe : Z_TPM (« radial » du trapèze, l'axe de la flexion idéale) est dans le plan qui
  contient t_neutre et la normale à la paume w, du côté +w (l'abduction de Crisco, autour de −X, amène le métacarpien
  vers +Z ; l'abduction de B5 l'amène vers +w) ; X_TPM (« volar ») du côté où la flexion amène le métacarpien (+v) ;
- H3 : l'origine du repère du trapèze (le point de selle) est C, le centre de la CMC de B5 ;
- H4 : les positions publiées en mm valent pour la main de B5 à × 1,0 et suivent l'échelle de la main (× 0,9 / × 1,1).
B5 est une main gauche ; les directions sont posées par l'anatomie (volaire, proximal, radial), donc indépendantes du
côté ; le signe de chaque axe est ensuite choisi pour que l'angle positif de B5 soit la flexion (vers X_TPM) et
l'abduction (vers Z_TPM).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import axes_cmc_pouce as AX
from fr3d.mesh.maillage import add, appliquer, cross, dot, rotation, scale, sub, unit

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "fr3d/articulations/axes_crisco.json"

# Crisco 2015 JHSA, Results (valeurs moyennes telles qu'écrites, converties en azimut depuis +X vers +Z)
CRISCO_FE = {"azimut_deg": 180.0 - 63.0, "elevation_deg": 21.0, "point_mm": {"X": -2.1, "Y": 3.1, "Z": 0.0},
             "texte": "63° radial to the dorsal (-X) axis ; elevated 21° proximal ; X-Y plane 3.1 mm proximal, "
                      "2.1 mm dorsal"}
CRISCO_AA = {"azimut_deg": -4.0, "elevation_deg": -25.0, "point_mm": {"X": 0.0, "Y": -9.2, "Z": -0.6},
             "texte": "4° from volar (X) in the ulnar direction ; elevated 25° distal ; Y-Z plane 9.2 mm distal, "
                      "0.6 mm ulnar ; axe orienté pour l'adduction (Envelope : azi 0 = adduction)"}
CRISCO_ANGLE_ENTRE_AXES_DEG = 124.0      # « 124° (SD: 19°, CI: 6°) », Results — moyenne des angles, pas l'angle des
CRISCO_DISTANCE_ENTRE_AXES_MM = 9.2      # moyennes ; « 9.2 mm (SD: 2.5 mm, CI: 0.7 mm) », Results


def repere_trapeze(p: B5.Parametres = B5.PARAMS, torsion_deg: float = 0.0) -> dict:
    """Le repère du trapèze de Halilaj 2013 posé dans B5 par les hypothèses H1-H3 (en-tête). `torsion_deg` : POUR
    SITUER, une torsion de plus autour de Y (l'incertitude de H2) ; 0 = H2."""
    r = B5.repere()
    t_n = B5.t_neutre(p)
    Y = scale(t_n, -1.0)
    Z = unit(sub(r["w"], scale(t_n, dot(r["w"], t_n))))
    if torsion_deg:
        Z = unit(appliquer(rotation(Y, torsion_deg), Z))
    X = unit(cross(Y, Z))
    if dot(X, r["v"]) < 0.0:
        X = scale(X, -1.0)
    return {"O": B5.local(p.cmc), "X": X, "Y": Y, "Z": Z,
            "main_droite": dot(cross(X, Y), Z) > 0.0}


def droite(axe: dict, T: dict) -> tuple:
    """Direction (unitaire, repère squelette) et point de la droite publiée, dans le repère du trapèze `T`."""
    az, el = math.radians(axe["azimut_deg"]), math.radians(axe["elevation_deg"])
    d = unit(add(scale(T["X"], math.cos(el) * math.cos(az)),
                 add(scale(T["Z"], math.cos(el) * math.sin(az)), scale(T["Y"], math.sin(el)))))
    return d, T


def _sens(d, P, cible, p: B5.Parametres) -> tuple:
    """Signe de l'axe tel qu'une rotation positive (convention de B5) amène le métacarpien vers `cible`."""
    t_n = B5.t_neutre(p)
    m = appliquer(rotation(d, 1.0), t_n)
    return (d, P) if dot(sub(m, t_n), cible) > 0.0 else (scale(d, -1.0), P)


def axes_b5(p: B5.Parametres = B5.PARAMS, torsion_deg: float = 0.0) -> dict:
    """Les axes de Crisco 2015 au format de `B5.axes_cmc` (mêmes clés), signés pour B5 : +φ = flexion, +α = abduction."""
    T = repere_trapeze(p, torsion_deg)
    ech = 0.1 * p.longueur_main / B5.PARAMS.longueur_main        # mm -> cm, H4
    out = dict(_AXES_B5(p))      # C, t_neutre : ceux de B5 ; fe, aa, leurs points et n : remplacés
    pts = {}
    for nom, ax, cible in (("fe", CRISCO_FE, T["X"]), ("aa", CRISCO_AA, T["Z"])):
        d, _ = droite(ax, T)
        q = ax["point_mm"]
        P = add(T["O"], add(scale(T["X"], q["X"] * ech), add(scale(T["Y"], q["Y"] * ech), scale(T["Z"], q["Z"] * ech))))
        pts[nom] = _sens(d, P, cible, p)
    out["fe"], out["P_fe"] = pts["fe"]
    out["aa"], out["P_aa"] = pts["aa"]
    out["n"] = unit(cross(out["fe"], out["aa"]))
    return out


_AXES_B5 = B5.axes_cmc          # les axes du code, gardés (le module de mesure échange B5.axes_cmc dans son processus)


def rotation_interne_jcs(R, p: B5.Parametres = B5.PARAMS) -> dict:
    """La rotation du 1ᵉʳ métacarpien (Rigide `R`, depuis le neutre) lue dans le repère articulaire de Halilaj 2013 :
    séquence ZYX (« ZTPM-Y-XMC1 », § 2.3), Z = flexion-extension (trapèze), Y flottant = rotation interne-externe,
    X = abduction-adduction (métacarpien), repères alignés au neutre (H1-H2). Signe : > 0 = rotation INTERNE, étalonné
    sur la pronation du code (rotation autour de t_neutre, > 0 : pulpe vers les doigts), car le repère posé dans une
    main gauche est indirect. Retourne les trois angles en degrés."""
    T = repere_trapeze(p)
    B = [T["X"], T["Y"], T["Z"]]

    def lire(Rm):
        M = [[dot(B[i], appliquer(Rm, B[j])) for j in range(3)] for i in range(3)]
        b = math.degrees(math.asin(max(-1.0, min(1.0, -M[2][0]))))
        a = math.degrees(math.atan2(M[1][0], M[0][0]))
        c = math.degrees(math.atan2(M[2][1], M[2][2]))
        return a, b, c
    s = 1.0 if lire(rotation(B5.t_neutre(p), 10.0))[1] > 0.0 else -1.0
    a, b, c = lire(R.R)
    return {"z_flexion_deg": round(a, 3), "rotation_interne_deg": round(s * b, 3), "x_abduction_deg": round(c, 3)}


def _angle_droites(a, b) -> float:
    x = math.degrees(math.acos(max(-1.0, min(1.0, dot(unit(a), unit(b))))))
    return min(x, 180.0 - x)


def _dans_trapeze(x, T) -> list:
    return [round(dot(x, T[k]), 4) for k in ("X", "Y", "Z")]


def tableau(p: B5.Parametres = B5.PARAMS, torsion_deg: float = 0.0) -> dict:
    T = repere_trapeze(p, torsion_deg)
    code = _AXES_B5(p)
    cr = axes_b5(p, torsion_deg)
    r = B5.repere()
    out = {"repere_trapeze_uvw": {k: AX._uvw(T[k]) for k in ("X", "Y", "Z")},
           "repere_trapeze_main_droite": T["main_droite"]}
    for nom, P_k in (("fe", "P_fe"), ("aa", "P_aa")):
        lu = AX.lire_axe(nom, cr[P_k], cr[nom], p)
        e = {"publie": CRISCO_FE if nom == "fe" else CRISCO_AA,
             "direction_uvw": lu["direction_uvw"],
             "direction_dans_le_trapeze_XYZ": _dans_trapeze(cr[nom], T),
             "point_uvw_cm": lu["point_de_l_axe_uvw_cm"],
             "point_depuis_le_trapeze_O_uvw_cm": AX._uvw(sub(cr[P_k], T["O"])),
             "angle_avec_2e_metacarpien_deg": lu["angle_avec_2e_metacarpien_deg"],
             "angle_droite_avec_2e_metacarpien_deg": lu["angle_droite_avec_2e_metacarpien_deg"],
             "ecart_au_2e_mc_cm": lu["ecart_au_2e_mc_cm"],
             "ecart_droite_avec_moins_w_deg": round(_angle_droites(cr[nom], r["w"]), 2),
             "ecart_droite_avec_axe_aa_du_code_deg": round(_angle_droites(cr[nom], code["aa"]), 2),
             "ecart_avec_l_axe_du_code_correspondant_deg": round(
                 math.degrees(math.acos(max(-1.0, min(1.0, dot(cr[nom], code[nom]))))), 2),
             "inclinaison_hors_plan_paume_deg": lu["inclinaison_hors_plan_paume_deg"]}
        out[nom] = e
    d = math.degrees(math.acos(max(-1.0, min(1.0, dot(cr["fe"], cr["aa"])))))
    nn = cross(cr["fe"], cr["aa"])
    out["entre_axes"] = {"angle_fe_aa_signes_b5_deg": round(d, 2),
                         "angle_entre_les_droites_publiees_orientees_deg": round(
                             math.degrees(math.acos(max(-1.0, min(1.0, dot(droite(CRISCO_FE, T)[0],
                                                                                droite(CRISCO_AA, T)[0]))))), 2),
                         "publie_moyenne_des_angles_deg": CRISCO_ANGLE_ENTRE_AXES_DEG,
                         "distance_entre_droites_cm": round(abs(dot(sub(cr["P_aa"], cr["P_fe"]), unit(nn))), 4),
                         "publie_distance_mm": CRISCO_DISTANCE_ENTRE_AXES_MM}
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out = {"ticket": "FR3DV2-27", "section": "docs/FR3DV2-27-arche-palmaire-methode.md § 15",
           "commande": "python -m fr3d.checks.axes_crisco",
           "hypotheses": ["H1 Y_TPM = -t_neutre (neutre de Halilaj : repères alignés)",
                          "H2 Z_TPM dans le plan (t_neutre, w), côté +w", "H3 origine = C",
                          "H4 positions en mm à x1,0, à l'échelle de la main"],
           "longueurs": {f"x{k}": tableau(B5.avec_longueur(B5.PARAMS.longueur_main * k)) for k in (0.9, 1.0, 1.1)},
           "sensibilite_torsion_H2": {f"{t:+g}": {nm: {"ecart_moins_w_deg": e[nm]["ecart_droite_avec_moins_w_deg"],
                                                       "angle_2e_mc_deg": e[nm]["angle_avec_2e_metacarpien_deg"],
                                                       "ecart_axe_code_deg":
                                                           e[nm]["ecart_avec_l_axe_du_code_correspondant_deg"]}
                                                  for nm in ("fe", "aa")}
                                      for t in (-30.0, -15.0, 15.0, 30.0)
                                      for e in [tableau(B5.PARAMS, t)]}}
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
