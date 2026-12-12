"""FR3DV2-27 § 30.3 (lecture seule) : une pose du pouce FIGÉE (CMC flexion, CMC abduction, MCP, IP), MC5 au réglage
retenu (14,67 / 27,30 / 4,12) : le recouvrement pouce / auriculaire sur les 88 poses (§ 22.4 : auriculaire MCP 90,
IPP 0-100 × IPD 0-70) et les pénétrations à cette pose (`Main.penetrations_tout`, toutes les paires de B5).

    python -m fr3d.checks.proportion_s30_pose_candidate <sortie.json> <cmc_flexion> <cmc_abduction> <mcp> <ip>
"""
import json
import sys

from fr3d.checks import mesure_construction_s27 as M
from fr3d.checks import mesure_kapandji10_suite as S
from fr3d.checks import pivot_mobile as PM


def mesurer(a: list) -> dict:
    m = S.Main(arche=M.arche5(14.67, 27.30, 4.12))
    pose = m.pose(a)
    g = {f"ipp{x}_ipd{y}": PM.recouvrement_auriculaire({"pouce": pose["pouce"]}, m.p, 90.0, x, y)["recouvrement_cm"]
         for x in range(0, 101, 10) for y in range(0, 71, 10)}
    return {"pose_pouce": dict(zip(S.CLES, a)), "cmc5": [14.67, 27.30, 4.12],
            "recouvrement_88": {"min_cm": min(g.values()), "max_cm": max(g.values()),
                                "n_au_moins_1cm": sum(v >= 1.0 for v in g.values()), "pose_min": min(g, key=g.get)},
            "penetrations": m.penetrations_tout(a)}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    out = mesurer([float(x) for x in sys.argv[2:6]])
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print(json.dumps(out, ensure_ascii=False, default=str)[:2000])
