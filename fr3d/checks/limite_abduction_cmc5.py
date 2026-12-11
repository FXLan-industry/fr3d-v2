"""FR3DV2-27 § 28.3 : la butée d'ABDUCTION de la CMC 5 (os `auriculaire_mc` de B5) LIMITÉE AU CONTACT.

Un os qui a une abduction publiée (Buffi 2013 : étendue 11,37°) ne se bloque pas à zéro : sa butée est la valeur
maximale SANS PÉNÉTRATION, flexion et rotation de la CMC 5 à leurs butées (14,67° / 27,30°), MC4 fixe. La recherche
pose B5 (main au repos, l'abduction de CMC 5 seule varie) et contrôle TOUTES les paires d'os (`cm.interpenetrations`,
exclusions de B5, seuils intacts) ; dichotomie au 0,001° sur [0 ; 11,37] entre le dernier angle propre et le premier
qui touche. Au-delà : la pénétration (cm, `collisions.profondeur`) de chaque paire qui touche, à quelques angles.

    python -m fr3d.checks.limite_abduction_cmc5 [sortie.json]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import main as cm
from fr3d.checks.collisions import profondeur

ETENDUE_BUFFI_DEG = 11.37


# B5 SEULE : `B5.transformations` peut avoir été remplacée dans le processus (arche, pivot, éventail installés par
# d'autres modules) ; la limite est une propriété de B5, mesurée avec la fonction d'origine (`B5.transformations_b5`).
_B5_TRANSFORMATIONS = B5.transformations_b5


def poser(abduction: float, p: B5.Parametres = B5.PARAMS, pose: dict | None = None) -> list:
    x = dict(pose or {})
    x["cmc5"] = {"flexion": p.butee_cmc5("flexion"), "rotation": p.butee_cmc5("rotation"), "abduction": float(abduction)}
    T = _B5_TRANSFORMATIONS(x, p, "L")
    return [(q.nom, q.os, T[B5.os_de_piece(q)].maillage(q.maillage)) for q in B5.pieces("L", p)]


def paires(abduction: float, p: B5.Parametres = B5.PARAMS, pose: dict | None = None) -> dict:
    """{paire : pénétration en cm} des paires en interpénétration à cette abduction."""
    pos = poser(abduction, p, pose)
    par_nom = {cm.nom_brut(n): m for n, _, m in pos}
    out = {}
    for c in cm.interpenetrations(pos):
        a, b = c.split(" / ")
        out[f"{cm.nom_brut(a)} / {cm.nom_brut(b)}"] = round(profondeur(par_nom[cm.nom_brut(a)],
                                                                      par_nom[cm.nom_brut(b)]), 4)
    return out


def limite(p: B5.Parametres = B5.PARAMS, precision: float = 1e-3, haut: float = ETENDUE_BUFFI_DEG) -> dict:
    if paires(0.0, p):
        raise ValueError(f"pénétration dès l'abduction 0 : {paires(0.0, p)}")
    if not paires(haut, p):
        return {"limite_deg": haut, "premiere_paire": None}
    lo, hi = 0.0, haut
    while hi - lo > precision:
        m = (lo + hi) / 2
        lo, hi = (lo, m) if paires(m, p) else (m, hi)
    return {"limite_deg": round(lo, 4), "premier_contact_deg": round(hi, 4), "premieres_paires": paires(hi, p)}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = B5.PARAMS
    r = {"flexion_cmc5": p.butee_cmc5("flexion"), "rotation_cmc5": p.butee_cmc5("rotation"),
         "butee_abduction_cmc5_params": p.butee_cmc5("abduction"), **limite(p)}
    r["au_dela"] = {f"{a:g}": paires(a, p) for a in (r.get("premier_contact_deg", 0.0), 6.0, 7.0, 8.0, 9.0, 10.0,
                                                    ETENDUE_BUFFI_DEG) if a}
    r["a_la_butee"] = paires(p.butee_cmc5("abduction"), p)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
