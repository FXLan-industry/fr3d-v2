"""FR3DV2-26 § 11 : les quatre points du contrat de la pince, après la pronation couplée (§ 10.7), et la référence
`opposition` (commit 21c6769). Écrit `fr3d/articulations/mesures_pince_pronation.json`.

    python -m fr3d.checks.mesure_pince_pronation
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
from dataclasses import replace
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import main as cm

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "fr3d/articulations/mesures_pince_pronation.json"
COMMIT_OPPOSITION = "21c6769"


def pince(p, k=None):
    t0 = time.time()
    s = cm.resoudre_pince("L", p)
    s["duree_s"] = round(time.time() - t0, 1)
    s["pronation_deg"] = round(B5.pronation_cmc(s["cmc_flexion_deg"], s["cmc_abduction_deg"], p), 3)
    s["hors_butees"] = cm.controle_pince_dans_butees(s, p)
    s["interpenetrations"] = cm.interpenetrations(cm.poser(cm.pose_pince(s), "L", p))
    dom = cm.domaines(p)
    s["en_butee_0_5_deg"] = sorted(a for a, v in cm.angles_de_pose(cm.pose_pince(s), p).items()
                                   if min(abs(v - dom[a][0]), abs(v - dom[a][1])) < 0.5 and a.startswith("pouce"))
    return s


def opposition():
    with tempfile.TemporaryDirectory() as d:
        arch = Path(d) / "a.tar"
        subprocess.run(["git", "-C", str(RACINE), "archive", "-o", str(arch), COMMIT_OPPOSITION, "fr3d"], check=True)
        subprocess.run(["tar", "-xf", arch.name], cwd=d, check=True)
        code = ("import json, sys; sys.path.insert(0, sys.argv[1]); from fr3d.articulations import b5_main as B5; "
                "from fr3d.checks import main as cm; "
                "print(json.dumps({str(k): cm.resoudre_pince('L', B5.avec_longueur(B5.PARAMS.longueur_main * k)) "
                "for k in (0.9, 1.0, 1.1)}))")
        out = subprocess.run([sys.executable, "-I", "-c", code, d], capture_output=True, text=True, check=True)
        return json.loads(out.stdout.strip().splitlines()[-1])


def main():
    raise SystemExit("HISTORIQUE (FR3DV2-27 § 16.3) : mesure de la loi de couplage ψ = kf·φ + ka·α, retirée de B5 "
                     "au 0717394 (axes de Crisco 2015) ; rejouer sur le code de 6a06645 "
                     "(git worktree add <dossier> 6a06645)")
    P = B5.PARAMS
    p0 = replace(P, pronation_par_flexion=0.0, pronation_par_abduction=0.0)
    rouge = replace(P, butee_pouce=(("pouce_mcp", 2.0), ("pouce_ip", 2.0)))
    out = {"ticket": "FR3DV2-26", "section": "docs/FR3DV2-26-main-doigts.md § 10.7 (méthode), § 11 (chiffres)",
           "loi": {"forme": "psi = kf * cmc_flexion + ka * cmc_abduction", "kf": P.pronation_par_flexion,
                   "ka": P.pronation_par_abduction, "psi_max_sur_les_butees_deg": B5.pronation_max(P),
                   "borne_deg": P.butee_pronation_deg},
           "apres": {f"x{k}": pince(B5.avec_longueur(P.longueur_main * k)) for k in (0.9, 1.0, 1.1)},
           "deux_axes_meme_solveur": {f"x{k}": pince(B5.avec_longueur(p0.longueur_main * k, p0))
                                      for k in (0.9, 1.0, 1.1)},
           "test_rouge_pouce_sans_flexion": {"apres": pince(rouge),
                                             "deux_axes": pince(replace(rouge, pronation_par_flexion=0.0,
                                                                        pronation_par_abduction=0.0))},
           "opposition_" + COMMIT_OPPOSITION: opposition()}
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
