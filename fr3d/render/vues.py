"""Contrôle de vue des planches publiées (FR3DV2-4 étape 8, PR A) — en Python pur.

Pour chaque planche de chaque passe (`content/rendus/*/rendus.yaml`), le contrôle dit :
- **quelle caméra** : l'objet caméra qui l'a rendue (table `CAMERAS`, tirée du script de rendu de la passe) et sa matrice
  monde, **relevée** dans l'artefact de la scène (`cameras.<clé>.matrice_monde`, écrite par la scène depuis l'étape 8)
  ou, pour les scènes non rejouées, **reconstruite** par la même règle que le code (`rotation_camera` : la caméra
  regarde VUES[vue], haut = +Z monde — c'est `d.to_track_quat("-Z", "Y")` de Blender) ; la reconstruction est
  vérifiée contre chaque matrice relevée ;
- **quelle vue la caméra voit, mesurée** sur la matrice (`mesurer`) : azimut de la caméra autour du personnage, compté
  depuis l'avant (le personnage regarde −Y) vers sa gauche (+X) ; face 0°, trois-quarts avant gauche 45°, profil
  gauche 90°, dos 180° ; et de quel côté de l'image tombe la gauche du personnage ;
- **quelle vue est déclarée** : le champ `vue` du rendus.yaml et le préfixe du fichier ;
- **si la légende correspond** : les vues citées par la légende du rendus.yaml (« de face », « de dos », « de profil »,
  « trois-quarts », « côté gauche / droit ») et par la ligne « Vue … » écrite sur l'image (mise_en_page.json) ; et,
  sur l'image elle-même, la position des étiquettes G et D relevée au rendu (G à droite de D vu de face).

Une vue mesurée différente de la vue déclarée, ou une légende qui cite une autre vue, est une erreur.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

from fr3d.articulations import c4_orteils as _c4
from fr3d.render.planches import VUES

TOLERANCE_AZIMUT_DEG = 10.0
TOLERANCE_RECONSTRUCTION = 1e-5
AZIMUTS = {"face": 0.0, "trois-quarts": 45.0, "profil": 90.0, "dos": 180.0}

# passe -> (artefact des caméras, {fichier: clé de la caméra dans artefact["cameras"]}) ; tiré du script de rendu de
# la passe (rendus.yaml `script`). Artefact None : la scène n'écrit pas ses caméras dans un artefact versionné.
SIL = "fr3d/exploration/mesures_silhouette.json"
PASSE_10 = "fr3d/articulations/planches_passe10.json"
PASSE_11 = "fr3d/articulations/planches_passe11.json"
# Une planche d'ensemble (docs/PUBLIER.md § 3) assemble des vues individuelles publiées dans la même passe, sans les
# remplacer : sa « caméra » est celle de chacune de ses composantes, contrôlées une par une.
ENSEMBLE = "ensemble"
CAMERAS = {
    "FR3DV2-15-passe-1": (SIL, {"face-repos-ossature.png": "face", "trois-quarts-repos-ossature.png": "trois-quarts",
                                "profil-repos-ossature.png": "profil"}),
    "FR3DV2-15-passe-2": (SIL, {f"{v}-repos-{s}.png": v for v in ("face", "trois-quarts", "profil")
                                for s in ("ossature", "superposition")}
                          | {"face-repos-brasaucorps.png": "face", "face-repos-elargissement.png": "face"}),
    "FR3DV2-15-passe-3": (None, {"planche-ensemble-leviers.png": "REF_camera_triptyque"}),
    "FR3DV2-4-passe-1": ("fr3d/articulations/mesures_b3_coude.json",
                         {"face-repos-coude.png": "face", "trois-quarts-90-coude.png": "trois-quarts",
                          "trois-quarts-max-coude.png": "trois-quarts"}),
    "FR3DV2-4-passe-2": ("fr3d/exploration/mesures_longueurs.json",
                         {"face-repos-longueurs.png": "face", "profil-repos-longueurs.png": "profil"}),
    "FR3DV2-4-passe-3": ("fr3d/articulations/mesures_b2_b4.json",
                         {f"{v}-max-{s}.png": f"{s}_{v}" for v in ("face", "trois-quarts", "profil")
                          for s in ("epaule", "poignet")}),
    "FR3DV2-4-passe-4": ("fr3d/articulations/mesures_a1_a4.json",
                         {f"{v}-max-{s}.png": f"{s}_{v}" for v in ("face", "trois-quarts", "profil")
                          for s in ("colonne", "cou")}),
    "FR3DV2-4-passe-5": (None, {"face-repos-hanche.png": "REF_camera_hanche_face",
                                "profil-repos-hanche.png": "REF_camera_hanche_profil"}),
    "FR3DV2-4-passe-6": ("fr3d/articulations/mesures_c1_c3.json",
                         {f"{v}-{p}-{s}.png": f"{s}_{v}" for v in ("face", "trois-quarts", "profil")
                          for p, s in (("max", "hanche"), ("max", "jambe"), ("90", "assise"), ("140", "genoux"),
                                       ("90", "fente"))}),
    "FR3DV2-4-passe-7": ("fr3d/articulations/mesures_c4.json",
                         {"face-max-orteils.png": "orteils_face", "trois-quarts-max-orteils.png": "orteils_trois-quarts",
                          "profil-max-orteils.png": "orteils_profil", "profil-60-orteils.png": "demipointe_profil"}),
    "FR3DV2-4-passe-8": ("fr3d/articulations/mesures_b5.json",
                         {"face-repos-main.png": "ouverte_face", "trois-quarts-repos-main.png": "ouverte_trois-quarts",
                          "face-max-poing.png": "poing_face", "trois-quarts-max-poing.png": "poing_trois-quarts",
                          "face-62-pince.png": "pince_face", "trois-quarts-62-pince.png": "pince_trois-quarts",
                          "face-repos-comparaison.png": "comparaison_face"}),
    # passe 9 (FR3DV2-4 étape 8, PR B) : deux scènes, une caméra par planche = (artefact, clé)
    "FR3DV2-4-passe-9": (None, {f"{v}-max-{s}.png": (art, f"{s}_{v}") for v in ("face", "trois-quarts", "profil")
                                for art, sujets in (("fr3d/articulations/mesures_b2_b4.json", ("epaule", "poignet")),
                                                    ("fr3d/articulations/mesures_a1_a4.json", ("colonne", "cou")))
                                for s in sujets}
                         # planche de repos du bras, avant / après (fr3d/blender/planche_repos_bras.py)
                         | {f"{v}-repos-bras.png": ("fr3d/articulations/mesures_repos_bras.json", f"bras_{v}")
                            for v in ("face", "trois-quarts")}),
    # passe 10 (FR3DV2-4 étape 8, PR C) : ossature entière au repos, ses trois vues et leur planche d'ensemble ; coude
    # (fr3d/blender/planche_ossature.py). Cadre sur l'ossature (fr3d.render.cadrage), contrôlé par le build.
    "FR3DV2-4-passe-10": (PASSE_10, {f"{v}-repos-ossature.png": f"ossature_{v}" for v in ("face", "trois-quarts", "profil")}
                          | {"face-repos-coude.png": "coude_face", "profil-max-coude.png": "coude_profil",
                             "planche-ensemble-ossature.png": (ENSEMBLE, ("face-repos-ossature.png",
                                                                          "trois-quarts-repos-ossature.png",
                                                                          "profil-repos-ossature.png"))}),
    # passe 11 (FR3DV2-4, passe du pied) : repos à plat, talon 4 et 5 cm, trois vues ; ensemble des trois profils
    # (fr3d/blender/planche_pied.py). Cadre sur l'ossature (fr3d.render.cadrage), contrôlé par le build.
    "FR3DV2-4-passe-11": (PASSE_11, {f"{v}-{p}-pied.png": f"pied_{c}_{v}" for v in ("face", "trois-quarts", "profil")
                                     for c, p in (("repos", "repos"),) + tuple(
                                         (f"talon{h:g}", str(round(_c4.inclinaison_talon_deg(h))))
                                         for h in _c4.HAUTEURS_TALON_CM)}
                          | {"planche-ensemble-pied.png": (ENSEMBLE, ("profil-repos-pied.png",) + tuple(
                              f"profil-{round(_c4.inclinaison_talon_deg(h))}-pied.png" for h in _c4.HAUTEURS_TALON_CM))}),
}


# Passe du pied : caméras des passes publiées, gelées avant la migration du cadre des scènes vivantes sur l'ossature.
CAMERAS_GELEES = "fr3d/ligne_de_base/cameras_publiees.json"
SHA256_CAMERAS_GELEES = "582090dc90dec4b8afc292d72e97f95bd4f773c3cc221608d0a6ef2f7d2783bc"
PASSES_GELEES = ("FR3DV2-4-passe-3", "FR3DV2-4-passe-4", "FR3DV2-4-passe-6", "FR3DV2-4-passe-7", "FR3DV2-4-passe-8",
                 "FR3DV2-4-passe-9")


def cameras_gelees(racine: Path, cache: dict) -> dict:
    if CAMERAS_GELEES not in cache:
        cache[CAMERAS_GELEES] = json.loads((racine / CAMERAS_GELEES).read_text(encoding="utf-8"))
    return cache[CAMERAS_GELEES]


def sha256_cameras_gelees(racine: Path) -> str:
    import hashlib
    return hashlib.sha256((racine / CAMERAS_GELEES).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


# --------------------------------------------------------------------------------------------- matrices
def _unit(v):
    n = math.sqrt(sum(x * x for x in v))
    return tuple(x / n for x in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def rotation_camera(d) -> tuple:
    """Matrice 3 × 3 (lignes) d'une caméra qui regarde `d`, haut le plus près possible de +Z monde : colonnes = axes
    locaux X (droite de l'image), Y (haut de l'image), Z (= −d) — la règle `d.to_track_quat("-Z", "Y")` de Blender
    utilisée par toutes les caméras de planche (fr3d/blender/*camera*)."""
    f = _unit(d)
    r = _unit(_cross(f, (0.0, 0.0, 1.0)))
    u = _cross(r, f)
    z = tuple(-x for x in f)
    return tuple((r[i], u[i], z[i]) for i in range(3))


def axes(M) -> dict:
    """Axes monde d'une matrice caméra (3 × 3 ou 4 × 4, en lignes) : droite, haut et direction de visée."""
    col = lambda j: tuple(float(M[i][j]) for i in range(3))  # noqa: E731
    return {"droite": col(0), "haut": col(1), "visee": tuple(-x for x in col(2))}


def mesurer(M) -> dict:
    """La vue que voit une caméra, mesurée sur sa matrice : azimut de la caméra autour du personnage (0° devant lui,
    +90° à sa gauche), élévation, vue la plus proche, et côté de l'image où tombe la gauche du personnage (+X)."""
    a = axes(M)
    p = tuple(-x for x in a["visee"])          # du personnage vers la caméra
    az = math.degrees(math.atan2(p[0], -p[1]))
    el = math.degrees(math.asin(max(-1.0, min(1.0, p[2]))))
    vue, ecart = min(((v, abs(abs(az) - ref)) for v, ref in AZIMUTS.items()), key=lambda x: x[1])
    cote = None
    if vue in ("trois-quarts", "profil") and abs(az) > 1e-6:
        cote = "gauche" if az > 0 else "droit"
    if vue == "trois-quarts":
        cote = ("avant " if abs(az) < 90 else "arrière ") + cote
        if abs(az) > 90:
            vue, ecart = "trois-quarts arrière", abs(abs(az) - 135.0)
    g = a["droite"][0]
    gauche = "à droite" if g > 1e-6 else ("à gauche" if g < -1e-6 else "dans l'axe")
    return {"vue": vue if ecart <= TOLERANCE_AZIMUT_DEG else "indéterminée", "cote": cote,
            "azimut_deg": round(az, 3), "elevation_deg": round(el, 3), "ecart_deg": round(ecart, 3),
            "gauche_du_personnage_dans_l_image": gauche, "visee": [round(x, 6) for x in a["visee"]]}


def ecart_reconstruction(M, vue: str) -> float:
    """Écart maximal entre la rotation d'une matrice relevée et la rotation reconstruite pour `vue`."""
    R = rotation_camera(VUES[vue])
    return max(abs(float(M[i][j]) - R[i][j]) for i in range(3) for j in range(3))


# --------------------------------------------------------------------------------------------- textes
_MOTIFS = (("face", re.compile(r"\b(?:vue )?de face\b", re.I)),
           ("dos", re.compile(r"\bde dos\b|\bvue de dos\b", re.I)),
           ("profil", re.compile(r"\bde profil\b|\bvue de profil\b", re.I)),
           ("trois-quarts", re.compile(r"\btrois-quarts\b", re.I)))
_COTE = re.compile(r"\b(?:côté|avant|arrière) (gauche|droit)e?\b", re.I)


def vues_citees(texte: str) -> list[str]:
    """Les vues qu'un texte annonce (« face à face » n'est pas une vue)."""
    return sorted({v for v, m in _MOTIFS if m.search(texte or "")})


def cote_cite(texte: str) -> str | None:
    m = _COTE.search(texte or "")
    return m.group(1).lower() if m else None


def lire_rendus_yaml(texte: str) -> dict:
    """Lecteur du sous-ensemble de YAML de docs/PUBLIER.md § 4 : en-tête `clé: valeur` et liste `planches` d'éléments
    `- clé: valeur` (valeurs sur une ligne, guillemets doubles facultatifs). Les blocs repliés (`>`) sont ignorés."""
    def val(s):
        s = s.strip()
        return s[1:-1] if len(s) >= 2 and s[0] == s[-1] == '"' else s
    out, planches, cur, dans = {}, [], None, False
    for ligne in texte.splitlines():
        if not ligne.strip() or ligne.lstrip().startswith("#"):
            continue
        m = re.match(r"^(\w+):\s*(.*)$", ligne)
        if m:
            dans = m.group(1) == "planches"
            if not dans and m.group(2) not in (">", "|"):
                out[m.group(1)] = val(m.group(2))
            continue
        if not dans:
            continue
        m = re.match(r"^\s*-\s+(\w+):\s*(.*)$", ligne)
        if m:
            cur = {m.group(1): val(m.group(2))}
            planches.append(cur)
            continue
        m = re.match(r"^\s+(\w+):\s*(.*)$", ligne)
        if m and cur is not None:
            cur[m.group(1)] = val(m.group(2))
    out["planches"] = planches
    return out


def ligne_vue_image(page: dict | None) -> str | None:
    """La ligne de légende « Vue … » écrite sur l'image (relevée au rendu dans mise_en_page.json)."""
    for t in (page or {}).get("textes", []):
        if t["texte"].startswith("Vue "):
            return t["texte"]
    return None


def etiquettes_g_d(page: dict | None) -> dict:
    """x (px) des cercles désignés par une étiquette « G … » et « D … » (traits relevés au rendu)."""
    out = {"G": [], "D": []}
    for t in (page or {}).get("traits", []):
        k = t["texte"][:2]
        if k in ("G ", "D "):
            out[k[0]].append(float(t["centre"][0]))
    return out


# --------------------------------------------------------------------------------------------- contrôle
def camera_de(racine: Path, passe: str, fichier: str, vue_fichier: str | None, cache: dict) -> dict:
    """La caméra d'une planche : {objet, source (relevée / reconstruite), matrice, ecart_reconstruction}."""
    if passe not in CAMERAS or fichier not in CAMERAS[passe][1]:
        return {"erreur": f"aucune caméra connue pour {passe}/{fichier} (table fr3d.render.vues.CAMERAS)"}
    art, cle = CAMERAS[passe][0], CAMERAS[passe][1][fichier]
    if isinstance(cle, tuple) and cle[0] == ENSEMBLE:
        return {"ensemble": list(cle[1])}
    if isinstance(cle, tuple):   # caméra d'une autre scène que celle de la passe (passe 9 : deux scènes)
        art, cle = cle
    if art is not None:
        gelees = cameras_gelees(racine, cache)
        if passe in PASSES_GELEES and art in gelees["artefacts"]:
            # passe du pied : les scènes vivantes cadrent désormais sur l'ossature ; la caméra qui a RENDU une planche
            # gelée est celle relevée avant la migration (fr3d/ligne_de_base/cameras_publiees.json)
            cam = gelees["artefacts"][art].get(cle)
            if cam is None:
                return {"erreur": f"caméra « {cle} » absente de {CAMERAS_GELEES} ({art})"}
            return {"objet": cam["objet"], "source": f"relevée ({CAMERAS_GELEES} : {art})",
                    "matrice": cam["matrice_monde"], "vue_demandee": cam.get("vue") or vue_fichier,
                    "ecart_reconstruction": ecart_reconstruction(cam["matrice_monde"], cam.get("vue") or vue_fichier)}
        if art not in cache:
            cache[art] = json.loads((racine / art).read_text(encoding="utf-8"))
        cam = cache[art].get("cameras", {}).get(cle)
        if cam is None:
            return {"erreur": f"caméra « {cle} » absente de {art}"}
        if "matrice_monde" in cam:
            vue_cam = cam.get("vue") or vue_fichier
            return {"objet": cam["objet"], "source": f"relevée ({art})", "matrice": cam["matrice_monde"],
                    "vue_demandee": vue_cam,
                    "ecart_reconstruction": ecart_reconstruction(cam["matrice_monde"], vue_cam) if vue_cam in VUES
                    else None}
        objet = cam["objet"]
    else:
        objet = cle
    if vue_fichier not in VUES:
        return {"erreur": f"{fichier} : ni matrice relevée ni vue lisible pour reconstruire la caméra"}
    return {"objet": objet, "source": "reconstruite (règle des caméras de planche, scène non rejouée)",
            "matrice": rotation_camera(VUES[vue_fichier]), "vue_demandee": vue_fichier, "ecart_reconstruction": None}


def controler_planche(passe: str, p: dict, cam: dict, page: dict | None) -> tuple[str, list[str]]:
    """Une ligne de rapport et les erreurs d'une planche."""
    f = p.get("fichier", "?")
    if "erreur" in cam:
        return f"{passe}/{f} : {cam['erreur']}", [f"{passe}/{f} : {cam['erreur']}"]
    m = mesurer(cam["matrice"])
    err = []
    declaree = p.get("vue")
    prefixe = f.split("-")[0] if not f.startswith("planche-ensemble") else declaree
    prefixe = "trois-quarts" if f.startswith("trois-quarts") else prefixe
    vue_m = m["vue"]
    if vue_m != declaree:
        err.append(f"vue mesurée « {vue_m} » (azimut {m['azimut_deg']}°) ≠ vue déclarée « {declaree} »")
    if prefixe != declaree:
        err.append(f"fichier « {f} » ≠ vue déclarée « {declaree} »")
    leg = p.get("legende", "")
    for v in vues_citees(leg):
        if v != vue_m:
            err.append(f"la légende cite « {v} », la caméra voit « {vue_m} »")
    cc = cote_cite(leg)
    if cc and vue_m in ("profil", "trois-quarts") and m["cote"] and cc not in m["cote"]:
        err.append(f"la légende dit « côté {cc} », la caméra voit le côté {m['cote']}")
    img = ligne_vue_image(page)
    for v in vues_citees(img or ""):
        if v != vue_m:
            err.append(f"l'image dit « {img[:40]}… », la caméra voit « {vue_m} »")
    ci = cote_cite(img or "")
    if ci and m["cote"] and ci not in m["cote"]:
        err.append(f"l'image dit « {ci} », la caméra voit le côté {m['cote']}")
    gd = etiquettes_g_d(page)
    gd_txt = ""
    if len(gd["G"]) == 1 and len(gd["D"]) == 1 and abs(gd["G"][0] - gd["D"][0]) < 1.0:
        gd_txt = f" ; image : G et D désignent le même cercle (x {gd['G'][0]:.0f} px), non concluant"
    elif len(gd["G"]) == 1 and len(gd["D"]) == 1 and vue_m in ("face", "trois-quarts", "dos"):
        attendu = "à droite" if vue_m != "dos" else "à gauche"
        vu = "à droite" if gd["G"][0] > gd["D"][0] else "à gauche"
        gd_txt = f" ; image : G {vu} de D (x {gd['G'][0]:.0f} / {gd['D'][0]:.0f} px)"
        if vu != attendu or m["gauche_du_personnage_dans_l_image"] != attendu:
            err.append(f"étiquette G {vu} de D sur l'image, attendu {attendu} pour une vue {vue_m}")
    rec = (f" ; = reconstruction à {cam['ecart_reconstruction']:.1e} près" if cam.get("ecart_reconstruction") is not None
           else "")
    if cam.get("ecart_reconstruction") is not None and cam["ecart_reconstruction"] > TOLERANCE_RECONSTRUCTION:
        err.append(f"matrice relevée ≠ reconstruction ({cam['ecart_reconstruction']:.1e})")
    ligne = (f"{passe}/{f} : caméra {cam['objet']} ({cam['source'].split(' (')[0]}{rec}), visée {m['visee']} -> vue "
             f"mesurée {vue_m}{' ' + m['cote'] if m['cote'] else ''} (azimut {m['azimut_deg']}°), gauche du personnage "
             f"{m['gauche_du_personnage_dans_l_image']} de l'image ; déclarée {declaree} ; légende : "
             f"{', '.join(vues_citees(leg)) or 'aucune vue citée'}"
             + (f" ; image : « {img.split(' ;')[0]} »" if img else "") + gd_txt
             + (" -> OK" if not err else " -> ÉCHEC"))
    return ligne, [f"{passe}/{f} : {e}" for e in err]


def controler_ensemble(passe: str, p: dict, composantes: list, meta: dict, cams: dict) -> tuple[str, list[str]]:
    """Une planche d'ensemble : chaque composante est une planche publiée de la même passe (elle ne la remplace pas),
    sa vue mesurée est sa vue déclarée ; la vue déclarée de l'ensemble est celle de sa première composante ; la légende
    ne cite que des vues de ses composantes."""
    f, err = p.get("fichier", "?"), []
    publiees = {q.get("fichier"): q for q in meta["planches"]}
    vues_m = []
    for c in composantes:
        if c not in publiees:
            err.append(f"composante {c} absente de la passe (une planche d'ensemble ne remplace pas les vues "
                       "individuelles)")
            continue
        cam = cams.get(c) or {}
        if "matrice" not in cam:
            err.append(f"composante {c} : caméra inconnue")
            continue
        m = mesurer(cam["matrice"])
        vues_m.append(m["vue"])
        if m["vue"] != publiees[c].get("vue"):
            err.append(f"composante {c} : vue mesurée « {m['vue']} » ≠ déclarée « {publiees[c].get('vue')} »")
    if vues_m and p.get("vue") != vues_m[0]:
        err.append(f"vue déclarée « {p.get('vue')} » ≠ vue de la première composante « {vues_m[0]} »")
    for v in vues_citees(p.get("legende", "")):
        if v not in vues_m:
            err.append(f"la légende cite « {v} », absente des composantes {vues_m}")
    ligne = (f"{passe}/{f} : planche d'ensemble de {len(composantes)} vues publiées ({', '.join(vues_m)}) ; déclarée "
             f"{p.get('vue')}" + (" -> OK" if not err else " -> ÉCHEC"))
    return ligne, [f"{passe}/{f} : {e}" for e in err]


def controler(racine: Path) -> tuple[list[str], list[str], dict]:
    """Toutes les planches de toutes les passes. Renvoie (lignes, erreurs, résumé)."""
    lignes, erreurs, cache = [], [], {}
    n = {"planches": 0, "relevees": 0, "reconstruites": 0, "passes": 0}
    for d in sorted((racine / "content/rendus").iterdir()):
        y = d / "rendus.yaml"
        if not y.is_file():
            continue
        n["passes"] += 1
        meta = lire_rendus_yaml(y.read_text(encoding="utf-8"))
        pages = {}
        # mise_en_page.json, et celles d'un script qui ajoute une planche à une passe déjà rendue sans réécrire le
        # passage publié (mise_en_page-<planche>.json, passe 9 : planche de repos du bras)
        for mp in sorted(d.glob("mise_en_page*.json")):
            pages.update(json.loads(mp.read_text(encoding="utf-8"))["planches"])
        cams, ensembles = {}, []
        for p in meta["planches"]:
            f = p.get("fichier", "?")
            vue_f = "trois-quarts" if f.startswith("trois-quarts") else f.split("-")[0]
            if f.startswith("planche-ensemble"):
                vue_f = p.get("vue")
            cam = camera_de(racine, d.name, f, vue_f, cache)
            cams[f] = cam
            if "ensemble" in cam:
                ensembles.append((p, cam["ensemble"]))
                continue
            ligne, err = controler_planche(d.name, p, cam, pages.get(f))
            lignes.append(ligne)
            erreurs += err
            n["planches"] += 1
            if "source" in cam:
                n["relevees" if cam["source"].startswith("relevée") else "reconstruites"] += 1
        for p, comp in ensembles:
            ligne, err = controler_ensemble(d.name, p, comp, meta, cams)
            lignes.append(ligne)
            erreurs += err
            n["planches"] += 1
    return lignes, erreurs, n
