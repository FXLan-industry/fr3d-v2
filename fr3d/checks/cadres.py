"""Cadres des scènes vivantes calculés sur l'ossature (FR3DV2-4, passe du pied) — Python pur.

La dette de la PR C (docs/FR3DV2-4-etape8-pr-c.md § 10) : les caméras des cinq scènes vivantes cadraient sur les pièces
de Dummy 13 montées ; FR3DV2-16 les remplacera, et chaque cadre se serait replié au premier remplacement. Trois
contrôles, chacun avec son test rouge (tests/test_passe_pied.py) :

1. CODE (`analyser_code`, sans Blender) : dans chaque scène vivante, chaque appel de caméra reçoit des points dont
   CHAQUE source (affectation, `update`, indice, `+=` de la variable passée à la caméra, dans la fonction qui l'appelle)
   ne cite aucune pièce de Dummy 13 ni aucun moyen de la ramasser (`INTERDITS`) ; la fonction `camera` d'une scène
   délègue à fr3d.blender.cadre_scene.camera. Les scripts historiques (scènes et planches gelées) sont listés à part,
   avec leur raison ; aucune scène vivante n'appelle leur caméra ;
2. ARTEFACT (`controler_artefact`) : chaque caméra d'une scène vivante porte son bloc `cadre` — source « ossature »,
   règle `REGLE_SCENE`, aucune famille ni point nommé provisoire, échelle de la caméra = échelle du cadre, aucune pièce
   (Dummy 13 comprise) hors de l'image ;
3. VUES PUBLIÉES (`comparer`) : chaque cadre migré comparé à la caméra qui a rendu la planche publiée
   (fr3d/ligne_de_base/cameras_publiees.json, gelé) — échelle et centre ; un cadre qui bouge est imprimé et expliqué
   (docs/FR3DV2-4-passe-pied.md § 4), jamais silencieux.
"""
from __future__ import annotations

import ast
import math
from pathlib import Path

from fr3d.render import cadrage as cg

SCENES_VIVANTES = {
    "fr3d/blender/scene_colonne_cou.py": "fr3d/articulations/mesures_a1_a4.json",
    "fr3d/blender/scene_epaule_poignet.py": "fr3d/articulations/mesures_b2_b4.json",
    "fr3d/blender/scene_jambes.py": "fr3d/articulations/mesures_c1_c3.json",
    "fr3d/blender/scene_orteils.py": "fr3d/articulations/mesures_c4.json",
    "fr3d/blender/scene_mains.py": "fr3d/articulations/mesures_b5.json",
}
# Scripts dont la sortie est publiée et gelée : jamais rejoués, jamais re-rendus (étape 8 — 5. et — 13.). Leur cadre
# historique reste tel quel : le changer sans rejouer ferait mentir le code sur l'artefact qu'il a produit.
HISTORIQUES = {
    "fr3d/blender/scene_coude.py": "scène gelée (mesures_b3_coude.json, sha256 fixé ; passe 1)",
    "fr3d/blender/scene_longueurs.py": "scène gelée (mesures_longueurs.json, sha256 fixé ; passe 2)",
    "fr3d/blender/planche_hanche.py": "planche gelée (passe 5), caméra scc.camera_historique",
    "fr3d/blender/planche_repos_bras.py": "planche gelée (passe 9), caméra scc.camera_historique",
    "fr3d/blender/exploration_dummy13.py": "exploration FR3DV2-15 (passes 1 à 3, gelées) : l'objet de l'étude EST Dummy 13",
}
INTERDITS = ("D13", "fr3d_source_ossature", "sommets_monde", "_sq_", "camera_historique")
TOLERANCE_IDENTIQUE_CM = 1e-3


def _nom_appel(n: ast.Call) -> str | None:
    f = n.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        return f.attr
    return None


def _sources_de(fonction: ast.AST, nom: str, texte: str) -> list[tuple[int, str]]:
    """Les instructions de `fonction` qui donnent ou modifient la variable `nom` : affectation, `+=`, `nom[...] = `,
    `nom.update(...)`, `nom.append(...)`, `nom.extend(...)`."""
    out = []
    for n in ast.walk(fonction):
        cible = None
        if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            cibles = n.targets if isinstance(n, ast.Assign) else [n.target]
            for t in cibles:
                for x in ast.walk(t):
                    if isinstance(x, ast.Name) and x.id == nom:
                        cible = n
        elif isinstance(n, ast.Expr) and isinstance(n.value, ast.Call):
            f = n.value.func
            if (isinstance(f, ast.Attribute) and f.attr in ("update", "append", "extend")
                    and isinstance(f.value, ast.Name) and f.value.id == nom):
                cible = n
        if cible is not None:
            out.append((cible.lineno, ast.get_source_segment(texte, cible) or ""))
    return sorted(set(out))


def analyser_code(racine: Path, scenes=None) -> tuple[list[str], list[str]]:
    """Contrôle 1 (code). `scenes` : {chemin: texte} (tests) ; défaut : les fichiers de SCENES_VIVANTES."""
    lignes, err = [], []
    scenes = scenes if scenes is not None else {
        p: (Path(racine) / p).read_text(encoding="utf-8") for p in SCENES_VIVANTES}
    for chemin, texte in sorted(scenes.items()):
        arbre = ast.parse(texte)
        appels, detail = 0, []
        for f in [n for n in ast.walk(arbre) if isinstance(n, ast.FunctionDef)]:
            if f.name == "camera":
                src = ast.get_source_segment(texte, f) or ""
                if "cs.camera(" not in src:
                    err.append(f"{chemin}:{f.lineno} : la fonction camera ne délègue pas à cadre_scene.camera")
                for t in INTERDITS:
                    if t in src.split('"""')[-1]:
                        err.append(f"{chemin}:{f.lineno} : la fonction camera cite « {t} »")
                continue
            for n in ast.walk(f):
                if not (isinstance(n, ast.Call) and _nom_appel(n) in ("camera", "camera_historique")):
                    continue
                appels += 1
                if _nom_appel(n) == "camera_historique":
                    err.append(f"{chemin}:{n.lineno} : une scène vivante appelle la caméra historique")
                    continue
                if len(n.args) < 4 or not isinstance(n.args[3], ast.Name):
                    err.append(f"{chemin}:{n.lineno} : appel de caméra sans variable de points lisible")
                    continue
                v = n.args[3].id
                srcs = _sources_de(f, v, texte)
                if not srcs:
                    err.append(f"{chemin}:{n.lineno} : points « {v} » sans source dans {f.name}")
                for ln, s in srcs:
                    s1 = " ".join(s.split())
                    detail.append(f"    {chemin}:{ln} ({f.name}, caméra l. {n.lineno}) : {s1[:150]}")
                    for t in INTERDITS:
                        if t in s:
                            err.append(f"{chemin}:{ln} : les points de la caméra (l. {n.lineno}) citent « {t} » : {s1[:100]}")
        lignes.append(f"{chemin} : {appels} appel(s) de caméra, points relevés dans le code :")
        lignes += detail
        if appels == 0 and "cs.camera(" not in texte:
            err.append(f"{chemin} : aucune caméra trouvée")
    for chemin, raison in sorted(HISTORIQUES.items()):
        lignes.append(f"historique, hors contrôle : {chemin} — {raison}")
    return lignes, err


def controler_artefact(chemin: str, art: dict) -> list[str]:
    """Contrôle 2 (artefact d'une scène vivante)."""
    err = []
    cams = (art or {}).get("cameras") or {}
    if not cams:
        return [f"{chemin} : aucune caméra"]
    for k, cam in sorted(cams.items()):
        c = cam.get("cadre")
        if not c:
            err.append(f"{chemin} : {k} : aucun bloc « cadre » (caméra sur les pièces de Dummy 13 : scène non rejouée)")
            continue
        if c.get("source") != cg.SOURCE or c.get("regle") != cg.REGLE_SCENE:
            err.append(f"{chemin} : {k} : cadre « {c.get('source')} », règle différente de REGLE_SCENE")
        if c.get("pieces_provisoires") or any(cg.provisoire(f) for f in c.get("familles", [])):
            err.append(f"{chemin} : {k} : le cadre cite une pièce provisoire")
        if any(cg.provisoire(s.split(":", 1)[-1]) or "D13" in s for s in c.get("points_nommes", [])):
            err.append(f"{chemin} : {k} : un point nommé du cadre est une pièce provisoire")
        if abs(cam.get("ortho_scale_cm", -1) - c.get("echelle_cm", -2)) > 1e-3:
            err.append(f"{chemin} : {k} : échelle {cam.get('ortho_scale_cm')} ≠ cadre {c.get('echelle_cm')}")
        db = c.get("debord") or {}
        if db.get("marge_min_px") is None:
            err.append(f"{chemin} : {k} : débord des pièces non contrôlé")
        elif db["marge_min_px"] < 0:
            err.append(f"{chemin} : {k} : {db['objet']} sort de l'image de {-db['marge_min_px']} px")
    return err


def _centre_image(cam: dict) -> tuple[float, float]:
    """(position horizontale dans l'image, hauteur) du centre visé, en cm, depuis la matrice monde relevée."""
    M = cam["matrice_monde"]
    loc = [M[i][3] for i in range(3)]
    r = [M[i][0] for i in range(3)]
    return sum(loc[i] * r[i] for i in range(3)), loc[2]


def comparer(publiees: dict, art: dict) -> list[dict]:
    """Contrôle 3 : chaque caméra de l'artefact contre la caméra publiée de même clé. Renvoie une ligne par caméra :
    échelle avant / après, rapport, déplacement du centre (cm), « identique » à TOLERANCE_IDENTIQUE_CM près."""
    out = []
    for k, cam in sorted(((art or {}).get("cameras") or {}).items()):
        p = publiees.get(k)
        if p is None:
            out.append({"cle": k, "publiee": False})
            continue
        ua, za = _centre_image(p)
        ub, zb = _centre_image(cam)
        e0, e1 = p["ortho_scale_cm"], cam["ortho_scale_cm"]
        du, dz = ub - ua, zb - za
        out.append({"cle": k, "publiee": True, "echelle_avant": e0, "echelle_apres": e1,
                    "rapport": round(e1 / e0, 4), "decalage_horizontal_cm": round(du, 3),
                    "decalage_vertical_cm": round(dz, 3),
                    "identique": abs(e1 - e0) <= TOLERANCE_IDENTIQUE_CM and math.hypot(du, dz) <= TOLERANCE_IDENTIQUE_CM,
                    "etendue_apres_cm": (cam.get("cadre") or {}).get("etendue_cm")})
    return out
