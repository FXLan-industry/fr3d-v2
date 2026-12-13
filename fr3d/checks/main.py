"""Contrôles de la main B5 (FR3DV2-4, étape 7) : proportions (protocole écrit avant la mesure), butées de chaque
charnière, poing (la paume l'emporte sur les cibles), pince pouce–index bout à bout, interpénétration.

Interpénétration : deux maillages fermés qui s'intersectent (fr3d.checks.collisions : arête contre triangle, ou un
solide dans l'autre) — critère BINAIRE. Les os qui partagent un axe (phalanges adjacentes d'un même doigt, paume et
p1, chaîne du pouce) sont EXCLUS du contrôle, et la liste d'exclusions est écrite (`EXCLUSIONS`, recopiée dans
mesures_b5.json) : leur contact, s'il arrive, est la butée de la charnière, mesurée à part sur ses surfaces dédiées.

Précision : les maillages sont contrôlés en double précision ici, en simple précision (float32) dans Blender. La
limite basse assumée est `PLANCHER_CM` : une distance mesurée sous ce seuil compte comme un contact (on ne compare
jamais à zéro absolu ; à 160 cm du sol, un float32 a un pas de 1,5e-5 cm, et l'arbre BVH de Blender travaille en
float32).
"""
from __future__ import annotations

import math

from fr3d.articulations import b5_main as B5
from fr3d.checks.amplitudes import Mesure
from fr3d.checks.collisions import collision
from fr3d.conventions import nom_os
from fr3d.mesh.maillage import add, dot, norm, scale, sub

H = 160.0
ARTEFACT = "fr3d/articulations/mesures_b5.json"
PLANCHER_CM = 1e-3
PAS_DEG = 4.0
PRECISION_DEG = 0.1

# --------------------------------------------------------------------------------------------- 1. protocole
# docs/FR3DV2-4-etape7-b5.md § 1 — écrit et commité AVANT toute mesure.
PAS_TRANCHE_SILHOUETTE_CM = 0.25          # fr3d.exploration.silhouette.mesurer(pas=0.25)


def tolerance_longueur(inclinaison_bras_deg: float, pas: float = PAS_TRANCHE_SILHOUETTE_CM) -> float:
    """Incertitude de la méthode silhouette sur la longueur de la main : chacun des deux bouts (pli du poignet, bout
    du majeur) est lu sur une tranche horizontale de pas `pas` — au pire un pas chacun, rapporté à l'axe du bras
    incliné (la longueur est (z_poignet − z_bout) / cos(inclinaison))."""
    return 2.0 * pas / math.cos(math.radians(inclinaison_bras_deg))


def controle_proportions(m: dict, ref: dict) -> list[str]:
    """m : {longueur_cm, largeur_paume_cm, epaisseur_paume_cm} d'une main ; ref : {longueur_cm, tolerance_cm,
    largeur_max_cm, epaisseur_max_cm}. Liste vide = conforme au protocole."""
    e = []
    if abs(m["longueur_cm"] - ref["longueur_cm"]) > ref["tolerance_cm"]:
        e.append(f"longueur {m['longueur_cm']:.2f} cm : hors de {ref['longueur_cm']:.2f} ± {ref['tolerance_cm']:.2f} cm "
                 "(silhouette, incertitude de la méthode)")
    if m.get("largeur_paume_cm") is not None and m["largeur_paume_cm"] > ref["largeur_max_cm"]:
        e.append(f"largeur de paume {m['largeur_paume_cm']:.2f} cm > plafond {ref['largeur_max_cm']:.2f} cm")
    if m["epaisseur_paume_cm"] > ref["epaisseur_max_cm"]:
        e.append(f"épaisseur de paume {m['epaisseur_paume_cm']:.2f} cm > plafond {ref['epaisseur_max_cm']:.2f} cm")
    return e


EPAISSEUR_MAX_HYPOTHESE_CM = 3.0          # § 1.4 : HYPOTHÈSE, source manquante (dette)
ANSUR_II_FEMMES_MM = {"stature": 1628.5, "longueur_main": 181.1, "largeur_main": 78.2}   # § 1.2, § 1.3
DRILLIS_CONTINI_MAIN = 0.108                 # § 1.2 (Winter, fig. 4.1 ; non relu dans cette session)


ARTEFACT_LONGUEUR_MAIN = "fr3d/articulations/longueur_main_p1.json"   # FR3DV2-29 § 9.2 : la mesure exacte
SEUIL_CALIBRAGE_CM = 0.10                                              # FR3DV2-29 § 2.4 / § 9.3


def longueur_main_mesuree() -> float:
    """FR3DV2-29 § 9.2 : la longueur de la main de la silhouette MESURÉE (côté gauche retenu), relue dans l'artefact."""
    import json
    from pathlib import Path
    art = json.loads((Path(__file__).resolve().parents[2] / ARTEFACT_LONGUEUR_MAIN).read_text(encoding="utf-8"))
    return art["mesure"]["retenu"]["longueur_main_cm"]


def reference(sil: dict) -> dict:
    """Les références du protocole. Longueur : FR3DV2-29 § 9.3 — la distance MESURÉE (`longueur_main_mesuree`), au seuil
    de calibrage de 0,10 cm ; elle remplace la projection de mesures_silhouette.json (deux tranches de 0,25 cm / cos,
    tolérance `tolerance_longueur`, 0,54 cm), gardée dans cet artefact pour l'historique. Largeur, épaisseur : inchangées."""
    a = ANSUR_II_FEMMES_MM
    return {"longueur_cm": round(longueur_main_mesuree(), 4),
            "tolerance_cm": SEUIL_CALIBRAGE_CM,
            "largeur_max_cm": round(a["largeur_main"] / a["stature"] * H, 4),
            "epaisseur_max_cm": EPAISSEUR_MAX_HYPOTHESE_CM,
            "controles_croises_cm": {"drillis_contini_0_108_H": round(DRILLIS_CONTINI_MAIN * H, 2),
                                     "ansur_ii_femmes": round(a["longueur_main"] / a["stature"] * H, 2)}}


def mesures_dummy13(sil: dict) -> dict:
    """La main de Dummy 13 (hand-open) à 1,60 m : longueur depuis le centre du poignet (repère bout_doigts), épaisseur
    (leviers.main, relevée à l'exploration) ; largeur aux têtes métacarpiennes : jamais mesurée (None)."""
    from fr3d.articulations import b4_poignet as B4
    from fr3d.exploration import dummy13 as d13
    return {"longueur_cm": round(d13.REPERES["hand-open-left"]["bout_doigts"][1] * B4.echelle(), 4),
            "largeur_paume_cm": None, "epaisseur_paume_cm": sil["leviers"]["main"]["epaisseur_x_cm"]}


def mesures_modele(p: B5.Parametres = B5.PARAMS) -> dict:
    """Les trois cotes du protocole sur la main construite, au repos (côté gauche ; le droit est son miroir) :
    longueur = du centre du poignet W au point le plus distal du majeur, le long de u ; largeur de paume = étendue en v
    des pièces des quatre doigts et de la paume (pouce exclu), dans la bande des têtes métacarpiennes (charnières MCP) ;
    épaisseur de paume = étendue en w des pièces de l'os main hors pouce."""
    r = B5.repere()
    W, u, v, w = r["W"], r["u"], r["v"], r["w"]
    ps = B5.pieces("L", p)
    maj = [q for x in ps if x.os.startswith(nom_os("majeur_p3", "L")[:-2]) for q in x.maillage.sommets]
    longueur = max(dot(sub(q, W), u) for q in maj)
    dp = p.charniere.distance_pont
    bande = (min(B5.u_mcp(d, p) for d in B5.DOIGTS) - dp, max(B5.u_mcp(d, p) for d in B5.DOIGTS) + dp)
    pts = [q for x in ps if "_pouce_" not in x.nom for q in x.maillage.sommets
           if bande[0] <= dot(sub(q, W), u) <= bande[1]]
    vs = [dot(sub(q, W), v) for q in pts]
    paume = [q for x in ps if x.os == nom_os("main", "L") and "_pouce_" not in x.nom for q in x.maillage.sommets]
    ws = [dot(sub(q, W), w) for q in paume]
    return {"longueur_cm": round(longueur, 4), "largeur_paume_cm": round(max(vs) - min(vs), 4),
            "epaisseur_paume_cm": round(max(ws) - min(ws), 4)}


def parametres_scene() -> dict:
    """Ce que mesures_b5.json consigne pour savoir s'il est périmé : paramètres de B5 (et couplage), de B2 à B4 et des
    jambes (la scène monte l'ossature entière). L'empreinte de B5 est celle de fr3d.checks.empreinte_b5 (FR3DV2-31) :
    la même que celle qu'enregistrent toutes les scènes qui montent B5, une seule sérialisation dans le dépôt."""
    from fr3d.checks.empreinte_b5 import empreinte_b5
    from fr3d.checks.epaule import parametres_scene as bras
    import json
    return {"B5": empreinte_b5(), **json.loads(json.dumps(bras()))}


# ------------------------------------------------------------------------------------- contacts attendus et documentés
# FR3DV2-29 passe 4 (décision de Pepper) : le contact du majeur à sa butée de flexion MCP, bras pendant, est une LIMITE
# LOCALE de la pose « bras pendant » (0,346° d'abduction d'épaule le supprime, très loin du seuil de 5°) ; la butée MCP
# reste à 90°. Il n'est plus une erreur, mais une exception ÉCRITE, chiffrée et TENUE par la mesure : chaque chiffre
# ci-dessous est recontrôlé contre les artefacts de scène (`controle_contacts_attendus`) ; si le contact s'approfondit,
# change de pièce, de pose, ou disparaît, le contrôle redevient rouge. Rien d'autre que ces lignes exactes n'est filtré.
# Doc des limites : docs/FR3DV2-29-longueurs-phalanges.md § 14.
ARTEFACT_CONTACT = "fr3d/articulations/contact_doigts_cuisse.json"          # contact_doigts_cuisse.py
ARTEFACT_ABDUCTION = "fr3d/articulations/abduction_degagement_majeur.json"  # abduction_degagement_majeur.py
DOC_LIMITES = "docs/FR3DV2-29-longueurs-phalanges.md § 14"
CONTACTS_ATTENDUS = {
    # doigt : la butée (charnière, sens), la pose, la paire, les chiffres mesurés
    "majeur": {"charniere": "majeur_mcp", "sens": "flexion",
               "pose": "MCP du majeur seule à sa butée de flexion (90,688°), IPP / IPD à 0°, autres doigts au repos, "
                       "bras pendant au repos (abduction d'épaule 0°), ossature entière, côté droit en miroir",
               "butee_deg": 90.688, "piece": "FR2_sq_main_majeur_bout", "corps": "D13_thigh",
               "profondeur_cm": 0.269, "dernier_angle_libre_deg": 86.119,
               "abduction_contact_nul_deg": 0.346, "abduction_plus_0_10_cm_deg": 0.442},
}
DEGAGEMENT_CONTACT_CM = -1.0      # la valeur que la scène écrit pour un contact (distance non définie)


def lignes_contacts_attendus() -> set[str]:
    """Les lignes d'erreur EXACTES que les contrôles écrivent pour les contacts attendus (scène « B5 7 », dégagement
    « B5 11 », table des dégagements « étape 8 — 9 »), des deux côtés. Toute autre ligne reste une erreur."""
    out = set()
    for d, x in CONTACTS_ATTENDUS.items():
        k = f"{x['charniere']}_{x['sens']}"
        for c in ("L", "R"):
            paire = f"{x['piece']}.{c} / {x['corps']}.{c}"
            out.add(f"B5 {c} {x['charniere']} {x['sens']} : contact à la butée ({paire})")
            out.add(f"dégagement B5_main {c} {k} : {DEGAGEMENT_CONTACT_CM} cm")
            out.add(f"B5_main {c} {k} {paire} : {DEGAGEMENT_CONTACT_CM} cm (contact à une butée simple)")
    return out


def separer_contacts_attendus(erreurs: list[str]) -> tuple[list[str], list[str]]:
    """(attendues, autres) : les lignes qui sont exactement un contact attendu et documenté, et tout le reste."""
    ok = lignes_contacts_attendus()
    return [e for e in erreurs if e in ok], [e for e in erreurs if e not in ok]


def controle_contacts_attendus(racine, art: dict) -> list[str]:
    """Chaque contact attendu est TENU par la mesure : présent dans la scène des mains (`art`, mesures_b5.json) à la
    butée déclarée, avec la paire déclarée, des deux côtés ; profondeur et dernier angle libre relus dans
    contact_doigts_cuisse.json, abductions de dégagement dans abduction_degagement_majeur.json, à l'arrondi publié."""
    import json
    from pathlib import Path
    racine = Path(racine)
    lire = lambda p: json.loads((racine / p).read_text(encoding="utf-8"))  # noqa: E731
    contact, abd = lire(ARTEFACT_CONTACT), lire(ARTEFACT_ABDUCTION)
    err = []
    proche = lambda a, b, tol=5e-4: a is not None and abs(a - b) <= tol  # noqa: E731
    for d, x in CONTACTS_ATTENDUS.items():
        k = f"{x['charniere']}_{x['sens']}"
        for c in ("L", "R"):
            nom = f"contact attendu {d} {c}"
            paire = f"{x['piece']}.{c} / {x['corps']}.{c}"
            b = art["butees"]["B5_main"][c][k]
            if b["butee_deg"] != x["butee_deg"]:
                err.append(f"{nom} : butée {b['butee_deg']}° ≠ {x['butee_deg']}° déclarée ({DOC_LIMITES})")
            if b["par_cible"]["corps"]["cm"] != DEGAGEMENT_CONTACT_CM or b["par_cible"]["corps"]["paire"] != paire:
                err.append(f"{nom} : la scène ne porte plus ce contact ({b['par_cible']['corps']}) — retirer la "
                           f"déclaration ({DOC_LIMITES})")
            m = contact["doigts"][c][d]
            p = m["a_la_butee"]
            if not proche(p["profondeur_dans_la_cuisse_cm"], x["profondeur_cm"]) or p["paire_cuisse"] != paire:
                err.append(f"{nom} : profondeur {p['profondeur_dans_la_cuisse_cm']} cm ({p['paire_cuisse']}) ≠ "
                           f"{x['profondeur_cm']} cm déclarée")
            if not proche(m.get("angle_dernier_sans_contact_deg"), x["dernier_angle_libre_deg"]):
                err.append(f"{nom} : dernier angle libre {m.get('angle_dernier_sans_contact_deg')}° ≠ "
                           f"{x['dernier_angle_libre_deg']}° déclaré")
            a = abd["doigts"][c][d]
            for cle, decl in (("contact_nul", "abduction_contact_nul_deg"), ("plus_0_10_cm", "abduction_plus_0_10_cm_deg")):
                if not proche(a[cle]["abduction_deg"], x[decl]) or not a[cle].get("stable_jusqu_a_20_deg"):
                    err.append(f"{nom} : abduction {cle} {a[cle]['abduction_deg']}° ≠ {x[decl]}° déclarée")
    for nom, a in ((ARTEFACT_CONTACT, contact), (ARTEFACT_ABDUCTION, abd)):
        if a.get("facteurs_doigts") != dict(B5.PARAMS.facteurs_doigts) or \
                a.get("longueur_main_cm") != B5.PARAMS.longueur_main:
            err.append(f"{nom} joué avec d'autres longueurs que le code (facteurs {a.get('facteurs_doigts')}, "
                       f"longueur_main {a.get('longueur_main_cm')}) : relancer le script")
    return err


def en_h(m: dict) -> dict:
    return {k.replace("_cm", "_H"): round(v / H, 5) for k, v in m.items() if v is not None and k.endswith("_cm")}


# --------------------------------------------------------------------------------------------- poses et collisions
def exclusions(cote: str = "L") -> list[list[str]]:
    """Paires d'os qui partagent un axe : exclues du contrôle d'interpénétration (écrites dans le JSON)."""
    out = []
    for d in B5.DOIGTS:
        # FR3DV2-27 § 28.2 : MC5 os de B5 — l'axe de la MCP est partagé par `auriculaire_mc` et la p1 ; la paire
        # main / auriculaire_mc n'a AUCUNE pièce d'articulation commune (la CMC 5 n'est pas matérialisée) : contrôlée
        # (c'est elle qui voit la bande de MC5 contre celle de MC4). main / auriculaire_p1 reste exclue comme avant.
        chaine = ["main"] + [f"{d}_{ph}" for ph in B5.PHALANGES]
        out += [[nom_os(a, cote), nom_os(b, cote)] for a, b in zip(chaine, chaine[1:])]
        if d in B5.OS_MC_MOBILES:
            out.append([nom_os(f"{d}_mc", cote), nom_os(f"{d}_p1", cote)])
    chaine = ["main"] + list(B5.POUCE_OS)
    out += [[nom_os(a, cote), nom_os(b, cote)] for a, b in zip(chaine, chaine[1:])]
    return sorted(out)


# FR3DV2-27 § 21 : la paire d'os main / pouce_mc est CONTRÔLÉE ici, comme les autres paires, pièce à pièce. Elle reste
# dans `exclusions()` (os qui partagent un axe : la liste écrite dans mesures_b5.json, que seule la régénération unique
# rafraîchit), mais `interpenetrations` ne la saute plus en bloc : seules les PIÈCES DE L'ARTICULATION CMC portées par
# l'os main — l'axe et le bras de CMC (`PIECES_CMC_SUR_MAIN`) — sont exclues contre l'os pouce_mc, exactement comme le
# repère de CMC l'est dans `pivot_mobile.exclusions` (repère / pouce_mc : ils partagent l'axe). Leurs contacts mesurés
# (FR3DV2-27 § 21 : axe / manchon 0,12 à 0,17 cm, axe / barre du 1ᵉʳ métacarpien 0,058 cm dès le repos et jusqu'à
# 0,255 cm, bras / barre jusqu'à 0,268 cm aux coins de la CMC) sont le CARDAN (pièces dans leur axe de construction,
# axes de Crisco hors de C) : dette § 10.6, hors de ce contrôle, chiffrés dans la doc. Toute AUTRE pièce de l'os main
# (la plaque de paume, les métacarpiens et charnières des doigts) est contrôlée contre toute pièce de pouce_mc.
PAIRE_CONTROLEE_PAR_PIECE = ("main", "pouce_mc")
PIECES_CMC_SUR_MAIN = ("pouce_cmc_axe", "pouce_cmc_bras")

# FR3DV2-27 § 21 : DETTE CONNUE, TOLÉRÉE ET BORNÉE. Le manchon de CMC traverse la plaque de paume RIGIDE de B5
# (`paume` / `pouce_cmc_manchon`) : chiffres par pose dans docs/FR3DV2-27-arche-palmaire-methode.md § 21. Toléré
# jusqu'à SEUIL_MANCHON_PLAQUE_CM (0,08 cm, le haut de la plage 0,03 – 0,08 cm mesurée), en attendant la paume en trois
# zones (découpage parqué sur `wip-fr3dv2-27-paume-trois-zones`) ; au-delà : erreur, avec la pénétration en cm.
# CONDITION DE SORTIE : après le découpage, cette traversée doit être NULLE — la tolérance est alors retirée (ici et
# dans `test_main::TestCollisions`), et `test_main_pouce_mc_dans_le_coeur` doit rester vert sans elle.
SEUIL_MANCHON_PLAQUE_CM = 0.08
PAIRE_TOLEREE = ("paume", "pouce_cmc_manchon")


def nom_brut(nom: str) -> str:
    """'FR2_sq_main_pouce_cmc_manchon.L' -> 'pouce_cmc_manchon'."""
    return nom.split("_sq_main_")[1][:-2] if "_sq_main_" in nom else nom


def _par_piece(oa: str, ob: str, cote: str) -> bool:
    return tuple(sorted((oa, ob))) == tuple(sorted(nom_os(o, cote) for o in PAIRE_CONTROLEE_PAR_PIECE))


def _paire_brute(na: str, nb: str) -> tuple:
    return tuple(sorted((nom_brut(na), nom_brut(nb))))


def _piece_cmc(na: str, oa: str, nb: str, ob: str, cote: str) -> bool:
    """Une des deux pièces est l'axe ou le bras de CMC (os main) — l'autre est alors sur pouce_mc."""
    m = nom_os("main", cote)
    return any(o == m and nom_brut(n) in PIECES_CMC_SUR_MAIN for n, o in ((na, oa), (nb, ob)))


def poser(pose: dict | None, cote: str = "L", p: B5.Parametres = B5.PARAMS, pieces=None) -> list:
    """Pièces de la main posées : [(nom, os, maillage)]."""
    T = B5.transformations(pose, p, cote)
    out = []
    for x in pieces or B5.pieces(cote, p):
        os_ = x.os.split("_os_")[1][:-2]
        out.append((x.nom, x.os, T[os_].maillage(x.maillage)))
    return out


def interpenetrations(posees: list, cote: str = "L", filtre=None) -> list[str]:
    """Paires de pièces d'os différents, non exclus, qui s'intersectent (triées). `filtre(nom_a, nom_b)` : True =
    contrôler la paire. La paire d'os main / pouce_mc est contrôlée PIÈCE À PIÈCE (FR3DV2-27 § 21) : seuls l'axe et le
    bras de CMC sont exclus (contre pouce_mc) ; la plaque contre le manchon est tolérée jusqu'à SEUIL_MANCHON_PLAQUE_CM
    (dette écrite), au-delà elle sort avec sa pénétration en cm."""
    from fr3d.checks.collisions import profondeur
    excl = {tuple(sorted(x)) for x in exclusions(cote)}
    toleree = tuple(sorted(PAIRE_TOLEREE))
    boites = [(n, o, m, m.boite()) for n, o, m in posees]
    out = []
    for i, (na, oa, ma, ba) in enumerate(boites):
        for nb, ob, mb, bb in boites[i + 1:]:
            if oa == ob:
                continue
            par_piece = _par_piece(oa, ob, cote)
            if tuple(sorted((oa, ob))) in excl and not par_piece:
                continue
            if par_piece and _piece_cmc(na, oa, nb, ob, cote):
                continue
            if any(ba[1][k] < bb[0][k] or bb[1][k] < ba[0][k] for k in range(3)):
                continue
            if filtre is not None and not filtre(na, nb):
                continue
            if collision(ma, mb):
                if par_piece and _paire_brute(na, nb) == toleree:
                    c = profondeur(ma, mb)
                    if c <= SEUIL_MANCHON_PLAQUE_CM:
                        continue
                    out.append(f"{min(na, nb)} / {max(na, nb)} : {c:.3f} cm > {SEUIL_MANCHON_PLAQUE_CM} cm tolérés "
                               "(dette manchon / plaque, FR3DV2-27 § 21)")
                    continue
                out.append(f"{min(na, nb)} / {max(na, nb)}")
    return sorted(out)


def _contact(fixes, mobiles) -> list[str]:
    out = []
    for nm, mm in mobiles:
        bm = mm.boite()
        for nf, mf in fixes:
            bf = mf.boite()
            if any(bm[1][k] < bf[0][k] or bf[1][k] < bm[0][k] for k in range(3)):
                continue
            if collision(mm, mf):
                out.append(f"{nm} / {nf}")
    return sorted(out)


def _recherche(contact, fin: float, pas: float = PAS_DEG, precision: float = PRECISION_DEG):
    """Dernier angle sans contact sur [0, fin] (balayage puis dichotomie) ; None si aucun contact."""
    libre, a = 0.0, pas
    while a <= fin + 1e-9:
        if contact(a):
            while a - libre > precision:
                mi = (libre + a) / 2
                if contact(mi):
                    a = mi
                else:
                    libre = mi
            return round(libre, 3)
        libre = a
        a += pas
    return None


def _pose_joint(joint: str, angle: float) -> dict:
    if joint.startswith("pouce"):
        return {"pouce": {joint: angle}}
    d, j = joint.rsplit("_", 1)
    return {"doigts": {d: {j: angle}}}


def joints() -> list[str]:
    return [f"{d}_{j}" for d in B5.DOIGTS for j in B5.JOINTS] + ["pouce_mcp", "pouce_ip"]


def mesurer_butee(joint: str, sens: str, cote: str = "L", p: B5.Parametres = B5.PARAMS) -> dict:
    """Une charnière seule (les autres au repos) : premier contact entre ce qu'elle porte et tout le reste de la main.
    Renvoie la butée (dernier angle sans contact) et les paires au contact (0,3° plus loin)."""
    pieces = B5.pieces(cote, p)
    aval = {nom_os(o, cote) for o in B5.os_aval(B5.os_du_joint(joint))}
    sg = 1.0 if sens == "flexion" else -1.0

    def etat(angle):
        T = B5.transformations(_pose_joint(joint, sg * angle), p, cote)
        mob = [(x.nom, T[x.os.split("_os_")[1][:-2]].maillage(x.maillage)) for x in pieces if x.os in aval]
        # le reste de la main POSÉ au repos (FR3DV2-26 § 10 : le pouce au repos n'est plus dans la pose de construction)
        fix = [(x.nom, T[x.os.split("_os_")[1][:-2]].maillage(x.maillage)) for x in pieces if x.os not in aval]
        return _contact(fix, mob)
    fin = 180.0 if sens == "flexion" else 60.0
    b = _recherche(lambda a: bool(etat(a)), fin)
    return {"butee_deg": b, "contact": etat(b + 0.3) if b is not None else []}


def mesurer_amplitudes(cote: str, precision_deg: float = PRECISION_DEG, p: B5.Parametres = B5.PARAMS) -> list[Mesure]:
    """Pour build.py : chaque charnière, en flexion et en extension (cible de l'extension : 0°, la butée explicite)."""
    out = []
    cibles = {**B5.CIBLES_FLEXION, **B5.CIBLES_POUCE}
    for j in joints():
        base = j if j.startswith("pouce") else j.rsplit("_", 1)[1]
        for sens in ("flexion", "extension"):
            r = mesurer_butee(j, sens, cote, p)
            out.append(Mesure(f"{j}_{sens}", cibles[base] if sens == "flexion" else 0.0, r["butee_deg"], 180.0))
    return out


def controle_butees(mesures: list[Mesure], contacts: dict | None = None) -> list[str]:
    """Flexion : cible <= butée <= cible + 1° (tolérance en dépassement) ; extension : 0 < butée <= 1° ; le contact
    porte sur les becs et le pont (surfaces dédiées), jamais sur l'axe ni sur une phalange."""
    e = []
    tol = B5.TOLERANCE_DEPASSEMENT_DEG
    for m in mesures:
        if m.butee_deg is None:
            e.append(f"{m.mouvement} : aucune butée")
            continue
        if m.mouvement.endswith("_extension"):
            if not 0.0 < m.butee_deg <= tol:
                e.append(f"{m.mouvement} : {m.butee_deg}° hors de ]0 ; {tol}°] (pas d'hyperextension)")
        elif not m.cible_deg <= m.butee_deg <= m.cible_deg + tol:
            e.append(f"{m.mouvement} : {m.butee_deg}° hors de [{m.cible_deg} ; {m.cible_deg + tol}]°")
    for nom, paires in sorted((contacts or {}).items()):
        for x in paires:
            a, b = x.split(" / ")
            if not (("_bec_" in a and "_pont" in b) or ("_bec_" in b and "_pont" in a)):
                e.append(f"{nom} : la butée porte sur {x}, pas sur un bec contre son pont")
    return e


# --------------------------------------------------------------------------------------------- 4. poing
def t_max_couplage(p: B5.Parametres = B5.PARAMS, butees: dict | None = None) -> float:
    """Le plus grand t (angle de l'IPP) que permettent les trois butées sous le couplage."""
    b = butees or {j: p.butee(j) for j in B5.JOINTS}
    return min(b["mcp"] / B5.RAPPORT_MCP_IPP, b["ipp"], b["ipd"] / B5.RAPPORT_IPD_IPP)


def poing(cote: str = "L", p: B5.Parametres = B5.PARAMS, butees: dict | None = None) -> dict:
    """Pour chaque doigt, t monte jusqu'au premier contact avec la paume ou un autre doigt (paires exclues
    écartées) ; la fin de course est le plus petit de ce contact et des butées (MESURÉES si `butees` est donné :
    {"<doigt>_<joint>_flexion": angle}, sinon dessinées). Angles rapportés face aux cibles."""
    pieces = B5.pieces(cote, p)
    out = {}
    for d in B5.DOIGTS:
        doigt = {nom_os(f"{d}_{ph}", cote) for ph in B5.PHALANGES}
        p1 = nom_os(f"{d}_p1", cote)

        def etat(t, d=d, doigt=doigt, p1=p1):
            T = B5.transformations({"doigts": {d: t}}, p, cote)
            mob = [(x.nom, T[x.os.split("_os_")[1][:-2]].maillage(x.maillage)) for x in pieces
                   if x.os in doigt and x.os != p1]   # p1 partage l'axe MCP avec la paume : exclu
            # le reste de la main posé au repos (le pouce au neutre, FR3DV2-26 § 10)
            fix = [(x.nom, T[x.os.split("_os_")[1][:-2]].maillage(x.maillage)) for x in pieces if x.os not in doigt]
            mob1 = [(x.nom, T[x.os.split("_os_")[1][:-2]].maillage(x.maillage)) for x in pieces if x.os == p1]
            porteurs = {nom_os("main", cote), nom_os(B5.os_porteur_mcp(d), cote)}   # § 28.2 : MC5
            fix1 = [(x.nom, T[x.os.split("_os_")[1][:-2]].maillage(x.maillage)) for x in pieces
                    if x.os not in doigt and x.os not in porteurs]
            return _contact(fix, mob) + _contact(fix1, mob1)
        tm = t_max_couplage(p, None if butees is None else {j: butees[f"{d}_{j}_flexion"] for j in B5.JOINTS})
        tc = _recherche(lambda t: bool(etat(t)), tm, 2.0, 0.05)
        fin = tm if tc is None else min(tc, tm)
        out[d] = {"t_contact_deg": tc, "t_butees_deg": round(tm, 3), "t_fin_deg": round(fin, 3),
                  "arret": "butées (aucun contact paume / doigt avant)" if tc is None or tc >= tm else
                  f"contact : {', '.join(etat(tc + 0.1))}",
                  "angles_deg": {j: round(a, 2) for j, a in B5.angles_doigt(fin).items()},
                  "cibles_deg": dict(B5.CIBLES_FLEXION)}
    return out


# --------------------------------------------------------------------------------------------- 5. pince
ECART_PINCE_CM = 0.05      # jeu visé entre les deux bouts (ni contact dur, ni interpénétration)


def bouts(pose: dict, cote: str = "L", p: B5.Parametres = B5.PARAMS, doigt: str = "index") -> dict:
    """Centres des sphères du bout du doigt `doigt` (l'index par défaut, la pince) et du pouce, et direction de leur
    dernière phalange, posés. Les clés gardent le nom « index » pour le doigt opposé au pouce, quel qu'il soit
    (FR3DV2-26 § 10.10 : la même lecture des bouts pour la pince et pour les oppositions)."""
    T = B5.transformations(pose, p, cote)
    ci, cp = B5.centres_doigt(doigt, p), B5.centres_pouce(p)
    ri, rp = p.rayons[2], p.rayons[1]
    r = B5.repere()
    ui = r["u"]
    up = B5.repere_pouce(p)["t"]
    if cote == "R":
        m = lambda q: (-q[0], q[1], q[2])  # noqa: E731
        ci = {k: m(v) for k, v in ci.items()}
        cp = {k: m(v) for k, v in cp.items()}
        ui, up = m(ui), m(up)
    Td = T[f"{doigt}_p3"]
    return {"index": Td.point(add(ci["bout"], scale(ui, -ri))), "dir_index": Td.vecteur(ui),
            "pouce": T["pouce_p2"].point(add(cp["bout"], scale(up, -rp))), "dir_pouce": T["pouce_p2"].vecteur(up),
            "r_index": ri, "r_pouce": rp}


def _pose_pince(x, doigt: str = "index") -> dict:
    t, fe, aa, b = x
    return {"doigts": {doigt: t}, "pouce": {"cmc_flexion": fe, "cmc_abduction": aa, "flexion": b}}


# FR3DV2-26 § 10.11 (Pepper) : la pince ne repose jamais sur une butée de la CMC. Le solveur la cherche dans le domaine
# des butées de CMC RÉDUIT de cette marge de chaque côté (flexion, extension, abduction, adduction) ; les butées
# anatomiques (`B5.bornes_pouce`, `domaines`, `controle_pince_dans_butees`) ne bougent pas.
MARGE_BUTEES_CMC_DEG = 5.0


def bornes_pince(p: B5.Parametres = B5.PARAMS, marge_cmc_deg: float = 0.0) -> tuple:
    """Domaines admissibles de (t de l'index, flexion de CMC, abduction de CMC, flexion du pouce) : les butées ; les
    deux de la CMC réduites de `marge_cmc_deg` de chaque côté (0 : les butées elles-mêmes)."""
    bp = B5.bornes_pouce(p)
    m = marge_cmc_deg
    return ((0.0, t_max_couplage(p)), (bp["cmc_flexion"][0] + m, bp["cmc_flexion"][1] - m),
            (bp["cmc_abduction"][0] + m, bp["cmc_abduction"][1] - m),
            (0.0, min(p.butee("pouce_mcp"), p.butee("pouce_ip") / B5.RAPPORT_IP_MCP_POUCE)))


def _residu(x, cote, p, doigt: str = "index") -> tuple:
    """Bout à bout : le centre du bout du pouce sur l'axe du bout du doigt, à r_i + r_p + jeu devant lui."""
    q = bouts(_pose_pince(x, doigt), cote, p, doigt)
    cible = add(q["index"], scale(q["dir_index"], q["r_index"] + q["r_pouce"] + ECART_PINCE_CM))
    return sub(q["pouce"], cible)


FACE_A_FACE_MAX_DEG = 90.0   # bout à bout : seuil du build B5 5 et de test_pince_survit_aux_longueurs (inchangé)


def _face(x, cote, p, doigt: str = "index") -> float:
    q = bouts(_pose_pince(x, doigt), cote, p, doigt)
    return math.degrees(math.acos(max(-1.0, min(1.0, -dot(q["dir_index"], q["dir_pouce"])))))


def _jacobien(x, cote, p, f, doigt: str = "index"):
    """J[k][i] = d f_i / d x_k (différences finies, pas 1e-3°)."""
    J = []
    for k in range(len(x)):
        y = list(x)
        y[k] += 1e-3
        fk = _residu(y, cote, p, doigt)
        J.append([(fk[i] - f[i]) / 1e-3 for i in range(3)])
    return J


def _projeter(x, bornes, cote, p, iterations: int = 60, doigt: str = "index"):
    """Gauss-Newton amorti, pas de norme minimale, chaque itéré ramené dans les bornes : ramène x sur la pince."""
    n = len(bornes)
    x = [min(max(x[k], bornes[k][0]), bornes[k][1]) for k in range(n)]
    for _ in range(iterations):
        f = _residu(x, cote, p, doigt)
        nf = norm(f)
        if nf < 1e-6:
            break
        J = _jacobien(x, cote, p, f, doigt)
        # pas de norme minimale : dx = Jt (J Jt)^-1 (-f), J (3 × n) de lignes i
        A = [[sum(J[k][i] * J[k][j] for k in range(n)) for j in range(3)] for i in range(3)]
        lam = _resoudre3(A, [-f[i] for i in range(3)])
        if lam is None:
            break
        dx = [sum(J[k][i] * lam[i] for i in range(3)) for k in range(n)]
        pas = 1.0
        while pas > 1e-3:
            y = [min(max(x[k] + pas * dx[k], bornes[k][0]), bornes[k][1]) for k in range(n)]
            if norm(_residu(y, cote, p, doigt)) < nf:
                x = y
                break
            pas /= 2
        else:
            break
    return x


def _affiner_face(x, bornes, cote, p, iterations: int = 80, doigt: str = "index"):
    """Parmi les pinces exactes (4 inconnues, 3 équations : une famille à un paramètre), descend le face à face le long
    de la famille : pas dans le noyau de J (qui garde le résidu au premier ordre) dans le sens qui baisse le face à face,
    puis reprojection (`_projeter`). Un pas n'est gardé que si la pince reste exacte (< 1e-3 cm) et dans les bornes. Ne
    change ni le critère ni les bornes : il trouve la pince la plus face à face que le modèle permet."""
    n = len(bornes)
    face = _face(x, cote, p, doigt)
    pas = 4.0
    for _ in range(iterations):
        f = _residu(x, cote, p, doigt)
        J = _jacobien(x, cote, p, f, doigt)
        g = []
        for k in range(n):
            y = list(x)
            y[k] += 1e-3
            g.append((_face(y, cote, p, doigt) - face) / 1e-3)
        # projection de g sur le noyau de J : g - Jt (J Jt)^-1 J g
        A = [[sum(J[k][i] * J[k][j] for k in range(n)) for j in range(3)] for i in range(3)]
        lam = _resoudre3(A, [sum(J[k][i] * g[k] for k in range(n)) for i in range(3)])
        if lam is None:
            break
        d = [g[k] - sum(J[k][i] * lam[i] for i in range(3)) for k in range(n)]
        nd = math.sqrt(sum(c * c for c in d))
        if nd < 1e-9:
            break
        ameliore = False
        while pas > 1e-3:
            y = [x[k] - pas * d[k] / nd for k in range(n)]
            y = _projeter(y, bornes, cote, p, 20, doigt)
            fy = _face(y, cote, p, doigt)
            if norm(_residu(y, cote, p, doigt)) < 1e-3 and fy < face - 1e-4:
                x, face, ameliore = y, fy, True
                break
            pas /= 2
        if not ameliore:
            break
        pas = min(pas * 2, 4.0)
    return x


def resoudre_pince(cote: str = "L", p: B5.Parametres = B5.PARAMS, departs=None, doigt: str = "index",
                   marge_cmc_deg: float = MARGE_BUTEES_CMC_DEG) -> dict:
    """Gauss-Newton amorti, pas de norme minimale, sur (t de l'index, flexion et abduction de CMC, flexion du pouce) :
    4 inconnues, 3 équations ; plusieurs départs ; chaque itéré est ramené dans les bornes (butées) ; la meilleure
    pince exacte est ensuite descendue le long de la famille des pinces exactes vers le face à face le plus petit
    (`_affiner_face`). La rotation axiale du pouce n'est PAS une inconnue : elle est conjointe aux deux axes de
    la CMC (Crisco 2015, FR3DV2-27 § 16.3). `ok` = exacte (résidu < 1e-3 cm) ET bout à bout (face à face < 90°) ; `exacte` =
    la position seule. La pince n'est PAS la pose de repos du pouce (§ 10) : c'est une pose atteinte depuis le neutre ;
    `controle_pince_dans_butees` le vérifie sur la pose rendue. `doigt` : le doigt opposé au pouce ; l'index par défaut
    (la pince), l'annulaire et l'auriculaire pour les oppositions (§ 10.10, `resoudre_opposition`) — même solveur, même
    métrique, même lecture des bouts, mêmes bornes (t du doigt sous ses butées dessinées). `marge_cmc_deg` (§ 10.11) :
    la recherche se fait dans le domaine de la CMC réduit de cette marge de chaque côté (5° par défaut) ; 0 = les
    butées elles-mêmes (lectures des passes précédentes)."""
    bornes = bornes_pince(p, marge_cmc_deg)
    n = len(bornes)
    if departs is None:
        def milieu(b, f):
            return b[0] + f * (b[1] - b[0])
        departs = [(t, milieu(bornes[1], f1), milieu(bornes[2], f2), b) for t in (40.0, 60.0, 80.0)
                   for f1 in (0.5, 0.9) for f2 in (0.5, 0.9) for b in (20.0, 40.0)]
    meilleur = None
    for x in departs:
        x = _projeter(x, bornes, cote, p, doigt=doigt)
        nf = norm(_residu(x, cote, p, doigt))
        face = _face(x, cote, p, doigt)
        # une solution exacte (résidu < 1e-3 cm) l'emporte ; entre deux, la plus face à face (bout à bout)
        cle = (0 if nf < 1e-3 else 1, face if nf < 1e-3 else nf)
        if meilleur is None or cle < meilleur[0]:
            meilleur = (cle, x)
    x = meilleur[1]
    if norm(_residu(x, cote, p, doigt)) < 1e-3:
        x = _affiner_face(x, bornes, cote, p, doigt=doigt)
        # § 10.11 : reprojection finale (dans les mêmes bornes) — `_affiner_face` garde un pas dès que le résidu est
        # < 1e-3 cm, ce qui laisse jusqu'à ~1e-3 cm (§ 11.7, point 4) ; la position des bouts est ramenée à la précision
        # de `_projeter` (1e-6 cm). Gardée seulement si elle baisse le résidu.
        y = _projeter(x, bornes, cote, p, doigt=doigt)
        if norm(_residu(y, cote, p, doigt)) < norm(_residu(x, cote, p, doigt)):
            x = y
    nf = norm(_residu(x, cote, p, doigt))
    q = bouts(_pose_pince(x, doigt), cote, p, doigt)
    face = _face(x, cote, p, doigt)
    # FR3DV2-26 § 10.7 : une pince est un contact BOUT À BOUT — exacte en position ET face à face (< 90°) ; un contact
    # par le côté, même exact en position, n'est pas une pince (le critère était déjà celui du build B5 5)
    return {"ok": nf < 1e-3 and face < FACE_A_FACE_MAX_DEG, "exacte": nf < 1e-3, "residu_cm": round(nf, 6),
            "doigt": doigt, "t_index_deg": round(x[0], 3),
            "cmc_flexion_deg": round(x[1], 3), "cmc_abduction_deg": round(x[2], 3), "flexion_pouce_deg": round(x[3], 3),
            "angles_index_deg": {j: round(a, 2) for j, a in B5.angles_doigt(x[0]).items()},
            "angles_pouce_deg": {j: round(a, 2) for j, a in B5.angles_pouce(x[3]).items()},
            "distance_bouts_cm": round(norm(sub(q["pouce"], q["index"])) - q["r_index"] - q["r_pouce"], 4),
            "face_a_face_deg": round(math.degrees(math.acos(max(-1.0, min(1.0, -dot(q["dir_index"], q["dir_pouce"]))))), 2)}


def _resoudre3(A, b):
    import copy
    M = [list(A[i]) + [b[i]] for i in range(3)]
    for c in range(3):
        piv = max(range(c, 3), key=lambda r: abs(M[r][c]))
        if abs(M[piv][c]) < 1e-12:
            return None
        M[c], M[piv] = M[piv], M[c]
        for r in range(3):
            if r != c:
                f = M[r][c] / M[c][c]
                M[r] = [M[r][k] - f * M[c][k] for k in range(4)]
    del copy
    return [M[i][3] / M[i][i] for i in range(3)]


def pose_pince(sol: dict) -> dict:
    pose = {"doigts": {sol.get("doigt", "index"): sol["t_index_deg"]},
            "pouce": {"cmc_flexion": sol["cmc_flexion_deg"], "cmc_abduction": sol["cmc_abduction_deg"],
                      "flexion": sol["flexion_pouce_deg"]}}
    if sol.get("arche_deg"):
        # FR3DV2-27 § 1.3 : l'angle d'arche de la pose ({doigt: degrés}), porté jusqu'au contrôle des butées
        pose["arche"] = dict(sol["arche_deg"])
    return pose


def pose_poing(res_poing: dict) -> dict:
    return {"doigts": {d: r["t_fin_deg"] for d, r in res_poing.items()},
            "pouce": {"cmc_flexion": 0.0, "cmc_abduction": 0.0, "flexion": 0.0}}


# --------------------------------------------------------------------------------------------- 5 bis. pince dans les butées
def angles_de_pose(pose: dict, p: B5.Parametres = B5.PARAMS) -> dict:
    """Tous les angles articulaires d'une pose de B5, explicites (couplages déroulés) : {articulation: degrés}."""
    out = {}
    for d in B5.DOIGTS:
        x = (pose.get("doigts") or {}).get(d, 0.0)
        a = x if isinstance(x, dict) else B5.angles_doigt(x)
        for j in B5.JOINTS:
            out[f"{d}_{j}"] = float(a.get(j, 0.0))
        out[f"{d}_ecart"] = float(a.get("ecart", 0.0)) if isinstance(x, dict) else 0.0
    pp = pose.get("pouce") or {}
    a = B5.angles_pouce(pp["flexion"]) if "flexion" in pp else {j: pp.get(j, 0.0) for j in ("pouce_mcp", "pouce_ip")}
    fe, aa = float(pp.get("cmc_flexion", 0.0)), float(pp.get("cmc_abduction", 0.0))
    out.update({"pouce_cmc_flexion": fe, "pouce_cmc_abduction": aa,
                # FR3DV2-27 § 16.1 : la rotation axiale TOTALE du 1ᵉʳ métacarpien (la rotation conjointe produite par
                # les axes ; ψ de la loi tant qu'il y en avait une), lue sur le rigide de la CMC dans le repère du
                # trapèze (repère articulaire de Halilaj 2013, > 0 = interne). Avant : ψ seul — angle mort de 12,4-18,2°.
                "pouce_cmc_rotation_axiale": B5.rotation_axiale_cmc(fe, aa, p),
                "pouce_mcp": float(a["pouce_mcp"]), "pouce_ip": float(a["pouce_ip"])})
    # FR3DV2-27 § 1.3 : l'angle d'arche (CMC 4 / CMC 5) du rayon <d>, quand la pose en porte un
    for d, x in (pose.get("arche") or {}).items():
        out[f"{d}_arche"] = float(x)
    return out


# FR3DV2-27, décision 2 de Pepper (§ 4) : la marge de 5° de la CMC du pouce (§ 10.11 de FR3DV2-26) s'applique aussi à
# la butée d'arche — l'opposition se cherche dans le domaine d'arche réduit de cette marge (`bornes_arche`) ;
# `domaines` garde la butée anatomique.
MARGE_BUTEES_ARCHE_DEG = MARGE_BUTEES_CMC_DEG


def domaines(p: B5.Parametres = B5.PARAMS, butees_arche: dict | None = None) -> dict:
    """Domaine admissible de chaque articulation : les butées dessinées (flexion), la butée d'extension, les butées
    d'écartement (±) et de CMC (FR3DV2-26 § 10). `butees_arche` ({doigt: degrés}, FR3DV2-27 § 1.3) : l'angle d'arche
    du rayon de 0 (la main au repos, sans extension du métacarpien) à sa butée ; absent, aucune clé d'arche (B5 n'a
    pas d'arche : le domaine est celui d'avant FR3DV2-27)."""
    ext = -p.butee_extension_deg
    out = {}
    for d in B5.DOIGTS:
        for j in B5.JOINTS:
            out[f"{d}_{j}"] = (ext, p.butee(j))
        e = p.butee_ecartement(d)
        out[f"{d}_ecart"] = (-e, e)
    bp = B5.bornes_pouce(p)
    out.update({"pouce_cmc_flexion": bp["cmc_flexion"], "pouce_cmc_abduction": bp["cmc_abduction"],
                "pouce_mcp": (ext, p.butee("pouce_mcp")), "pouce_ip": (ext, p.butee("pouce_ip"))})
    # FR3DV2-27 § 16.2 : butée de rotation axiale (repère du trapèze) seulement si une source la donne ; None = pas de
    # source, pas de butée (la rotation est lue et rapportée, `angles_de_pose`, sans domaine)
    if p.butee_rotation_axiale_deg is not None:
        out["pouce_cmc_rotation_axiale"] = (-p.butee_rotation_axiale_deg, p.butee_rotation_axiale_deg)
    for d, b in (butees_arche or {}).items():
        out[f"{d}_arche"] = (0.0, float(b))
    return out


def bornes_arche(butees_arche: dict, marge_deg: float = MARGE_BUTEES_ARCHE_DEG,
                 p: B5.Parametres = B5.PARAMS) -> dict:
    """Domaine de RECHERCHE de l'angle d'arche de chaque rayon ({doigt: (bas, haut)}) : son domaine de `domaines`
    réduit de `marge_deg` du SEUL côté de la butée (décision 2). FR3DV2-27 § 13.1 : la marge protège la butée qu'on
    approche ; le côté zéro est la main au repos (métacarpien sans arche), il n'a pas de butée à protéger et reste à 0
    — jusqu'au § 12, la marge était retirée des deux côtés et vidait le domaine d'une butée < 10° (CMC 4 : (5 ; 3,44)).
    Une butée sous la marge ne laisse aucun angle de recherche : ValueError, jamais un domaine inversé."""
    dom = domaines(p, butees_arche)
    out = {}
    for d in butees_arche:
        lo, hi = dom[f"{d}_arche"]
        if hi - marge_deg < lo:
            raise ValueError(f"butée d'arche de {d} ({hi}°) sous la marge de {marge_deg}° : domaine de recherche vide")
        out[d] = (lo, hi - marge_deg)
    return out


def controle_pince_dans_butees(sol: dict, p: B5.Parametres = B5.PARAMS, tol_deg: float = 1e-6,
                               butees_arche: dict | None = None) -> list[str]:
    """La pince est une pose ATTEIGNABLE dans les butées (FR3DV2-26 § 10.4) : la solution doit être exacte (résidu
    < 1e-3 cm) ET chaque angle de la pose rendue (couplages déroulés, recalculés ici, pas lus du solveur) doit être
    dans son domaine admissible. Liste vide = conforme ; sinon, chaque angle hors butée est nommé avec sa butée.
    FR3DV2-27 : un angle d'arche de la pose (`sol["arche_deg"]`) est contrôlé contre `butees_arche` ; sans butée pour
    son rayon, il est un manquement (une arche ne passe jamais le contrôle sans butée)."""
    e = []
    if not sol.get("exacte", sol.get("ok")):
        e.append(f"pince non atteinte dans les butées (résidu {sol.get('residu_cm')} cm)")
    dom = domaines(p, butees_arche)
    for k, a in sorted(angles_de_pose(pose_pince(sol), p).items()):
        if k not in dom:
            if k == "pouce_cmc_rotation_axiale":      # § 16.2 : pas de source, pas de butée
                continue
            e.append(f"{k} = {a:.3f}° : aucune butée d'arche dans domaines")
            continue
        lo, hi = dom[k]
        if not lo - tol_deg <= a <= hi + tol_deg:
            e.append(f"{k} = {a:.3f}° hors de [{lo} ; {hi}]° (butée {'basse' if a < lo else 'haute'})")
    return e


def marges_cmc(sol: dict, p: B5.Parametres = B5.PARAMS) -> dict:
    """Marge (degrés) de la pose rendue à chacune des quatre butées ANATOMIQUES de la CMC (§ 10.11 : lue sur la pince
    retenue) ; négative = hors du domaine."""
    fe, aa = sol["cmc_flexion_deg"], sol["cmc_abduction_deg"]
    return {"flexion": round(p.butee_cmc("flexion") - fe, 3), "extension": round(fe + p.butee_cmc("extension"), 3),
            "abduction": round(p.butee_cmc("abduction") - aa, 3), "adduction": round(aa + p.butee_cmc("adduction"), 3)}


PAS_TRAJECTOIRE = 10    # § 10.11 : points de la trajectoire d'opposition (neutre -> pince), bornes comprises


def sans_couplage(p: B5.Parametres = B5.PARAMS) -> B5.Parametres:
    """Les axes de Crisco ramenés dans le plan articulaire du trapèze (élévations nulles) : aucune rotation conjointe."""
    from dataclasses import replace
    fe, aa = p.axe_crisco_fe, p.axe_crisco_aa
    return replace(p, axe_crisco_fe=(fe[0], 0.0, fe[2]), axe_crisco_aa=(aa[0], 0.0, aa[2]))


def couplage_contraire(p: B5.Parametres = B5.PARAMS) -> B5.Parametres:
    """Les élévations des deux axes de Crisco changées de signe : le couplage contraire à la source (flexion et
    abduction -> rotation externe)."""
    from dataclasses import replace
    fe, aa = p.axe_crisco_fe, p.axe_crisco_aa
    return replace(p, axe_crisco_fe=(fe[0], -fe[1], fe[2]), axe_crisco_aa=(aa[0], -aa[1], aa[2]))


def trajectoire_opposition(sol: dict, p: B5.Parametres = B5.PARAMS, cote: str = "L", n: int = PAS_TRAJECTOIRE) -> list:
    """FR3DV2-26 § 10.11 : la trajectoire d'opposition, du pouce au neutre (CMC 0 / 0, pouce droit) à la pince `sol`,
    les trois angles du pouce (flexion et abduction de CMC, flexion du pouce) menés ensemble, linéairement ; le doigt
    opposé tenu à sa flexion de pince (la cible ne bouge pas). FR3DV2-27 § 16.3 (plus de loi) : pour chaque point, la
    rotation axiale conjointe (`B5.rotation_axiale_cmc`, repère du trapèze), le face à face de la pulpe du pouce vers
    le doigt (même métrique que la pince, `_face`) avec les axes publiés, puis — mêmes angles — avec les axes sans
    élévation (`sans_couplage`) et avec les élévations contraires (`couplage_contraire`). Clés gardées
    (`pronation_deg` = la rotation axiale interne)."""
    d = sol.get("doigt", "index")
    p0, pc = sans_couplage(p), couplage_contraire(p)
    out = []
    for i in range(n + 1):
        s = i / n
        x = (sol["t_index_deg"], s * sol["cmc_flexion_deg"], s * sol["cmc_abduction_deg"], s * sol["flexion_pouce_deg"])
        out.append({"s": round(s, 4), "pronation_deg": B5.rotation_axiale_cmc(x[1], x[2], p),
                    "face_a_face_deg": _face(x, cote, p, d), "face_sans_pronation_deg": _face(x, cote, p0, d),
                    "face_signe_contraire_deg": _face(x, cote, pc, d)})
    return out


def controle_trajectoire_opposition(traj: list) -> list[str]:
    """Verrou du signe du couplage (§ 10.11, Pepper ; FR3DV2-27 § 16.3 : porté par les élévations des axes), trois
    affirmations MESURÉES sur la trajectoire d'opposition, d'un point au suivant (s > 0) :
    1. la rotation axiale interne CROÎT (strictement) ;
    2. le face à face S'AMÉLIORE par le couplage : le gain (face sans élévation − face avec les axes publiés) est
       positif et croît strictement — la pulpe se tourne de plus en plus vers le doigt ;
    3. les axes publiés tournent la pulpe vers le doigt MIEUX que les élévations contraires.
    Liste vide = conforme ; sinon chaque manquement avec ses chiffres."""
    e = []
    for a, b in zip(traj, traj[1:]):
        if not b["pronation_deg"] > a["pronation_deg"]:
            e.append(f"pronation non croissante de s = {a['s']} à {b['s']} : {a['pronation_deg']:.3f} -> "
                     f"{b['pronation_deg']:.3f}°")
        ga = a["face_sans_pronation_deg"] - a["face_a_face_deg"]
        gb = b["face_sans_pronation_deg"] - b["face_a_face_deg"]
        if not (gb > 0.0 and gb > ga):
            e.append(f"le face à face ne s'améliore pas par la pronation de s = {a['s']} à {b['s']} : gain {ga:.3f} -> "
                     f"{gb:.3f}°")
        if not b["face_a_face_deg"] < b["face_signe_contraire_deg"]:
            e.append(f"à s = {b['s']}, le signe contraire tourne mieux la pulpe : {b['face_a_face_deg']:.3f}° (axes) ≥ "
                     f"{b['face_signe_contraire_deg']:.3f}° (élévations contraires)")
    return e


# --------------------------------------------------------------------------------------------- 5 ter. oppositions
DOIGTS_OPPOSITION = ("annulaire", "auriculaire")   # FR3DV2-26 § 10.10 : les doigts éloignés, rapportés à part
LONGUEURS_OPPOSITION = (1.0, 0.9, 1.1)              # facteurs de longueur de main contrôlés (build « B5 5 bis »)

# Issue attendue de chaque cas (doigt, facteur de longueur) du contrat d'opposition du solveur de B5 seul (build
# « B5 5 bis ») : True = atteinte EXIGÉE, False = échec ATTENDU. Les deux écarts sont des erreurs (un échec attendu
# qui passe, une atteinte exigée qui échoue) ; aucun cas n'est retiré du contrôle.
OPPOSITIONS_ATTEINTES = {
    # annulaire × 1.1 atteint après l'arche de MC5 (FR3DV2-27), résidu 1e-06 cm ; les autres cas restent non atteints,
    # chiffres mesurés au run CI 48933853893 (résidus : annulaire × 1.0 0,114427 cm, × 0.9 0,49472 cm ; auriculaire
    # × 1.0 0,929 cm, × 0.9 1,314 cm, × 1.1 0,395 cm).
    ("annulaire", 1.0): False, ("annulaire", 0.9): False, ("annulaire", 1.1): True,
    ("auriculaire", 1.0): False, ("auriculaire", 0.9): False, ("auriculaire", 1.1): False,
}


def ecart_opposition_attendue(doigt: str, k: float, manque: list[str]) -> str | None:
    """L'erreur si le cas (doigt, × k) ne donne pas l'issue écrite dans OPPOSITIONS_ATTEINTES, None sinon. Un cas absent
    du tableau est une erreur (aucun cas ne sort du contrôle en silence)."""
    if (doigt, k) not in OPPOSITIONS_ATTEINTES:
        return f"× {k} : pouce -> {doigt} absent du tableau OPPOSITIONS_ATTEINTES"
    exige = OPPOSITIONS_ATTEINTES[(doigt, k)]
    if exige and manque:
        return f"× {k} : pouce -> {doigt} NON ATTEINTE — atteinte exigée (FR3DV2-27) : {'; '.join(manque)}"
    if not exige and not manque:
        return f"× {k} : pouce -> {doigt} PASSE — succès inattendu d'un échec attendu (FR3DV2-27) : à signaler"
    return None


def resoudre_opposition(doigt: str, cote: str = "L", p: B5.Parametres = B5.PARAMS, departs=None,
                        marge_cmc_deg: float = MARGE_BUTEES_CMC_DEG) -> dict:
    """Opposition pouce -> `doigt`, pulpe à pulpe (FR3DV2-26 § 10.10) : le contrôle de la pince (`resoudre_pince`)
    appliqué à un autre doigt — mêmes 4 inconnues (t du doigt, flexion et abduction de CMC, flexion du pouce), même
    résidu bout à bout (jeu `ECART_PINCE_CM`), même métrique face à face, même seuil (`FACE_A_FACE_MAX_DEG`), mêmes
    butées. L'écartement du doigt n'est pas une inconnue (il reste à 0, comme pour la pince). `ok` = exacte ET face à
    face < 90°."""
    if doigt not in B5.DOIGTS:
        raise ValueError(f"doigt inconnu : {doigt}")
    return resoudre_pince(cote, p, departs, doigt=doigt, marge_cmc_deg=marge_cmc_deg)


def controle_opposition(sol: dict, p: B5.Parametres = B5.PARAMS, cote: str = "L") -> list[str]:
    """Contrat d'une opposition (ou de la pince) : exacte, face à face < 90°, dans les butées, sans interpénétration.
    Liste vide = conforme ; sinon chaque manquement avec son chiffre."""
    d = sol.get("doigt", "index")
    e = []
    if not sol["exacte"]:
        e.append(f"pouce -> {d} : non atteinte (résidu {sol['residu_cm']} cm)")
    if sol["face_a_face_deg"] >= FACE_A_FACE_MAX_DEG:
        e.append(f"pouce -> {d} : par le côté (face à face {sol['face_a_face_deg']}° ≥ {FACE_A_FACE_MAX_DEG}°)")
    if sol["exacte"]:
        e += [f"pouce -> {d} : {x}" for x in controle_pince_dans_butees(sol, p)]
        e += [f"pouce -> {d} : {x}" for x in interpenetrations(poser(pose_pince(sol), cote, p), cote)]
    return e
