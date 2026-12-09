"""FR3DV2-26 § 10.8 : le neutre de la CMC du pouce, MESURÉ dans le maillage de la silhouette (sa pose de construction).

Python pur (pas de Blender) : relit l'artefact du recalage diagnostic (`recalage_main_b5.json`, § 9) et la cinématique de
FR3DV2-24 (pose de référence). La mesure :

1. l'axe proximal du pouce de la silhouette (`silhouette.doigts.pouce.axe_proximal` : droite d'ajustement des 2 premiers
   cm de la ligne médiane géodésique de la branche du pouce, § 8.2) ;
2. le centre de la CMC de B5 (`Parametres.cmc`) porté dans le monde par la pose de référence puis par le repère rigide du
   poignet de l'étape 1 (`etape1_rigide`, Kabsch sur W + 4 MCP) ;
3. la MCP du pouce de la silhouette = le point de l'axe proximal à la distance « longueur du métacarpien » (Buchholz) du
   centre de la CMC — la même construction que les MCP des doigts longs (§ 8.2, `sphere_droite`, depuis W) ;
4. la direction du métacarpien = CMC → MCP, ramenée dans le repère (u, v, w) de la main de B5 posée et recalée ;
5. les deux angles du neutre, définis comme dans `b5_main.axes_cmc` : abduction radiale ρ = atan2(−v, u) (dans le plan
   de la paume, vers −v) et abduction palmaire π = asin(w) (vers +w).

    python -m fr3d.checks.neutre_cmc
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.mesh.maillage import add, dot, norm, scale, sub, unit

RACINE = Path(__file__).resolve().parents[2]
ARTEFACT_RECALAGE = "fr3d/articulations/recalage_main_b5.json"


def _appliquer(M, q, w=1.0):
    return tuple(sum(M[i][j] * q[j] for j in range(3)) + w * M[i][3] for i in range(3))


def _mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def mesurer(racine: Path = RACINE, p: B5.Parametres = B5.PARAMS) -> dict:
    """Le neutre mesuré (degrés) et les grandeurs intermédiaires, pour lecture."""
    from fr3d.checks import enveloppes as ce
    art = json.loads((Path(racine) / ARTEFACT_RECALAGE).read_text(encoding="utf-8"))
    q_ref = art["pose_de_reference"]["q"]
    T_ref = ce.Cinematique(ce.ddl_depuis_artefacts(racine)).monde("doigts.L", q_ref)
    r1 = art["etape1_rigide"]
    G = [list(r1["R"][i]) + [r1["t_cm"][i]] for i in range(3)] + [[0.0, 0.0, 0.0, 1.0]]
    M = _mul(G, T_ref)                       # repère squelette de B5 -> monde, après le rigide du poignet
    rep = B5.repere()
    axes = {k: unit(_appliquer(M, rep[k], 0.0)) for k in ("u", "v", "w")}
    C = _appliquer(M, B5.local(p.cmc))
    ap = art["silhouette"]["doigts"]["pouce"]["axe_proximal"]
    c, d = tuple(ap["point"]), unit(tuple(ap["direction"]))
    L_mc = p.longueurs("pouce")[0]
    o = sub(c, C)
    b = dot(o, d)
    disc = b * b - (dot(o, o) - L_mc * L_mc)
    if disc < 0:
        raise ValueError("l'axe proximal du pouce ne coupe pas la sphère de rayon L_mc autour de la CMC")
    s = -b + math.sqrt(disc)                 # solution distale (comme `sphere_droite`)
    mcp = add(c, scale(d, s))
    t = unit(sub(mcp, C))
    tu, tv, tw = (dot(t, axes[k]) for k in ("u", "v", "w"))
    # lecture de contrôle : la direction de l'axe proximal seule (le premier segment libre du pouce)
    du, dv, dw = (dot(d, axes[k]) for k in ("u", "v", "w"))
    return {"radial_deg": math.degrees(math.atan2(-tv, tu)), "palmaire_deg": math.degrees(math.asin(tw)),
            "direction_uvw": (tu, tv, tw), "cmc_monde": C, "mcp_silhouette_monde": mcp,
            "abscisse_mcp_sur_l_axe_cm": s, "distance_cmc_axe_cm": norm(sub(o, scale(d, b))),
            "longueur_metacarpien_cm": L_mc,
            "lecture_axe_proximal_seul": {"radial_deg": math.degrees(math.atan2(-dv, du)),
                                          "palmaire_deg": math.degrees(math.asin(dw))}}


def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    m = mesurer()
    print(json.dumps({k: (v if not isinstance(v, tuple) else [round(x, 5) for x in v]) for k, v in m.items()},
                     ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
