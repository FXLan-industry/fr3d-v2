"""FR3DV2-27 § 18.2 : l'arche transverse par FLEXION des CMC 4 et 5 (docs/FR3DV2-27-arche-palmaire-methode.md § 18).

L'arche d'avant (§ 12, β = 90°) ne faisait que tourner les métacarpiens 4 et 5 sur leur grand axe : les têtes ne
descendaient pas vers la paume, il n'y avait pas de creux (§ 17.3). Ici, chaque rayon cubital porte :
- une FLEXION de sa CMC vers la paume : rotation d'angle `flexion` autour de +v (l'axe des charnières des doigts) passant
  par le centre de CMC de Buchholz (`mesure_arche.centre_cmc`) — la tête du métacarpien descend vers +w (palmaire) ;
- pour le 5ᵉ seulement, la rotation CONJOINTE vers le pouce : rotation d'angle `rotation` autour du grand axe du
  métacarpien au repos (−u, même centre), appliquée AVANT la flexion. Signe contrôlé par `controle_signes` : la face
  palmaire de la tête du 5ᵉ part vers −v (le pouce).

Amplitudes. SOURCE : Buffi JH, Crisco JJ, Murray WM, J Biomech 2013 ; 46(12) : 2104-2108,
doi:10.1016/j.jbiomech.2013.05.019, Table 1 (étendues sur 7 postures, UN sujet) — flexion-extension CMC 4 : 7,65° ;
CMC 5 : 14,67° ; pronation-supination CMC 5 : 27,30° (déjà lue au § 7.3, `sources_cmc4_cmc5.json`). Butée = l'étendue ;
domaine de recherche réduit de la marge de 5° côté butée (décision 2, `cm.bornes_arche`) : angle ENGAGÉ = 2,65° / 9,67° /
22,30°. HYPOTHÈSE (consigne FR3DV2-27, sans source lue) : flexion CMC 4 de 10 à 15°, CMC 5 de 20 à 30° — au-delà de
Buffi ; jamais engagée, seulement mesurée à ses deux bornes (sensibilité).

La zone cubitale de la paume (§ 18.3) suit le rayon : les pièces de l'os `main` du rayon `<d>` (barre `<d>_mc`,
femelles de la MCP `<d>_mcp_*`, bande de paume `paume_<d>`) sont emportées par la même transformation et rangées sur un
os virtuel `<d>_mc_arche`. L'arche reste une pose de ce module (comme celle du § 12) pour MC4.
FR3DV2-27 § 28.2 : MC5 EST un os de B5 (`auriculaire_mc`, pose `{"cmc5": {...}}`, butées `Parametres.butees_cmc5`) ;
ses pièces (barre, femelles de la MCP, bande `paume_auriculaire`) sont sur cet os, et l'arche installée ici emporte
l'os entier (`B5.os_du_rayon`) — même transformation que la pose `cmc5` de B5 (test
`test_l_os_porte_la_meme_transformation_que_l_arche`).
"""
from __future__ import annotations

from fr3d.articulations import b5_main as B5
from fr3d.checks import main as cm
from fr3d.conventions import nom_os
from fr3d.mesh.maillage import add, dot, scale, sub

RAYONS = ("annulaire", "auriculaire")
SOURCE = ("Buffi JH, Crisco JJ, Murray WM, J Biomech 2013;46(12):2104-2108, doi:10.1016/j.jbiomech.2013.05.019, "
          "Table 1 (étendues, 7 postures, 1 sujet)")
# butées sourcées (étendues de Buffi 2013 Table 1), degrés
BUTEES_SOURCE_DEG = {"annulaire": {"flexion": 7.65, "rotation": 0.0},
                     "auriculaire": {"flexion": 14.67, "rotation": 27.30}}
# HYPOTHÈSE de la consigne (pas de source lue) : intervalles de flexion ; la rotation du 5ᵉ reste celle engagée
HYPOTHESE_FLEXION_DEG = {"annulaire": (10.0, 15.0), "auriculaire": (20.0, 30.0)}


def engagee(marge_deg: float = cm.MARGE_BUTEES_ARCHE_DEG) -> dict:
    """L'arche engagée : chaque amplitude sourcée réduite de la marge côté butée (0 si l'amplitude est nulle)."""
    return {d: {k: (max(0.0, b - marge_deg) if b else 0.0) for k, b in x.items()} for d, x in BUTEES_SOURCE_DEG.items()}


def configurations() -> dict:
    """Les quatre arches mesurées : engagée (source − marge), source (sans marge), hypothèse basse / haute."""
    e = engagee()
    h = {n: {d: {"flexion": HYPOTHESE_FLEXION_DEG[d][i], "rotation": e[d]["rotation"]} for d in RAYONS}
         for i, n in enumerate(("hypothese_basse", "hypothese_haute"))}
    return {"engagee": e, "source_sans_marge": {d: dict(x) for d, x in BUTEES_SOURCE_DEG.items()}, **h}


def centre_cmc(doigt: str, p: B5.Parametres = B5.PARAMS) -> tuple:
    """Centre de CMC de Buchholz : base du métacarpien (u = u_mcp − L_mc, v = v_doigt, w = 0)."""
    return B5.local((B5.u_mcp(doigt, p) - p.longueurs(doigt)[0], B5.v_doigt(doigt, p), 0.0))


def rigide_rayon(doigt: str, flexion: float, rotation: float, p: B5.Parametres = B5.PARAMS,
                 deviation: float = 0.0) -> B5.Rigide:
    """Flexion (autour de +v) ∘ rotation axiale (autour de −u), par le centre de CMC ; puis, FR3DV2-27 § 27.2,
    l'ABDUCTION-ADDUCTION de la CMC (`deviation`, autour de +w par le même centre ; > 0 : la tête part vers −v, le
    pouce — même convention que `B5.axe_ecartement` d'un doigt radial), appliquée en dernier (comme la mesure en
    mémoire du § 26.9, `mesure_kapandji10_suite._rigides`). `deviation` = 0 : l'arche du § 18.2 à l'identique."""
    r = B5.repere()
    C = centre_cmc(doigt, p)
    axial = B5.rot(C, B5.direction((-1.0, 0.0, 0.0)), rotation)
    R = B5.rot(C, r["v"], flexion).apres(axial)
    return B5.rot(C, r["w"], deviation).apres(R) if deviation else R


def rigides(arche: dict | None, p: B5.Parametres = B5.PARAMS, cote: str = "L") -> dict:
    out = {}
    for d, x in (arche or {}).items():
        R = rigide_rayon(d, x.get("flexion", 0.0), x.get("rotation", 0.0), p, x.get("deviation", 0.0))
        out[d] = R.miroir() if cote == "R" else R
    return out


# FR3DV2-27 § 27.2 (décisions de Pepper) : le RAYON DE MC5 est mobile à sa CMC — flexion, rotation et abduction aux
# amplitudes de Buffi 2013 (tableau 1, étendues, 1 sujet) déjà utilisées dans le modèle (§ 18.2 : flexion 14,67°,
# rotation 27,30° ; § 26.9 : abduction-adduction 11,37°). Domaine : [0 ; étendue] depuis la main à plat. MC4 RESTE FIXE
# (sa flexion 7,65° ET sa rotation 8,44° de Buffi ne sont pas ouvertes : il dessert la pose 2, § 26.9).
# FR3DV2-27 § 28.2 : le domaine est celui des BUTÉES DE L'OS `auriculaire_mc` de B5 (`Parametres.butees_cmc5`) ;
# l'abduction n'y est plus l'étendue de Buffi (11,37°) mais la valeur maximale sans pénétration (§ 28.3).
ETENDUE_ABDUCTION_CMC5_BUFFI_DEG = 11.37
DOMAINE_MC5_DEG = {"flexion": (0.0, B5.PARAMS.butee_cmc5("flexion")),
                   "rotation": (0.0, B5.PARAMS.butee_cmc5("rotation")),
                   "deviation": (0.0, B5.PARAMS.butee_cmc5("abduction"))}


def arche_mc5(flexion: float, rotation: float, deviation: float) -> dict:
    """L'arche de construction du § 27.2 : MC5 seul (MC4 fixe, absent du dict). Refuse un angle hors du domaine."""
    x = {"flexion": float(flexion), "rotation": float(rotation), "deviation": float(deviation)}
    for k, (lo, hi) in DOMAINE_MC5_DEG.items():
        if not lo - 1e-9 <= x[k] <= hi + 1e-9:
            raise ValueError(f"CMC 5 {k} {x[k]}° hors de [{lo} ; {hi}] (Buffi 2013)")
    return {"auriculaire": x}


_ORIGINAL = B5.transformations
_ARCHE: dict = {}


def _transformations(pose=None, p: B5.Parametres = B5.PARAMS, cote: str = "L") -> dict:
    out = _ORIGINAL(pose, p, cote)
    for d, R in rigides(_ARCHE, p, cote).items():
        for o in B5.os_du_rayon(d):   # § 28.2 : l'os de MC5 compris
            out[o] = R.apres(out[o])
    return out


def installer(arche: dict | None):
    """Dans CE processus seulement : B5.transformations porte l'arche (les chaînes des doigts 4 et 5)."""
    B5.transformations = _transformations
    _ARCHE.clear()
    _ARCHE.update(arche or {})


def du_rayon(brut: str, doigt: str) -> bool:
    """Une pièce de l'os `main` emportée par le rayon : sa barre, les femelles de sa MCP, sa bande de paume."""
    return brut == f"{doigt}_mc" or brut.startswith(f"{doigt}_mcp_") or brut == f"paume_{doigt}"


def pieces_posees(pose: dict | None, arche: dict | None, p: B5.Parametres = B5.PARAMS, cote: str = "L") -> list:
    """[(nom, os, maillage)] de la main posée avec l'arche ; pièces du rayon sur l'os virtuel `<d>_mc_arche`."""
    installer(arche)
    try:
        T = B5.transformations(pose, p, cote)
    finally:
        installer(None)
    R = rigides(arche, p, cote)
    out = []
    for x in B5.pieces(cote, p):
        o = B5.os_de_piece(x)
        brut = x.nom.split("_sq_main_")[1][:-2] if "_sq_main_" in x.nom else x.nom
        d = next((d for d in R if o == "main" and du_rayon(brut, d)), None)
        if d is not None:
            out.append((x.nom, nom_os(f"{d}_mc_arche", cote), R[d].maillage(T["main"].maillage(x.maillage))))
        else:
            out.append((x.nom, x.os, T[o].maillage(x.maillage)))
    return out


def exclusions(cote: str = "L") -> set:
    """Celles de `cm.exclusions`, plus (os virtuel du rayon, p1 du doigt) : ils partagent l'axe de la MCP."""
    ex = {tuple(sorted(e)) for e in cm.exclusions(cote)}
    for d in RAYONS:
        ex.add(tuple(sorted((nom_os(f"{d}_mc_arche", cote), nom_os(f"{d}_p1", cote)))))
    return ex


def est_thenar(nom: str) -> bool:
    return "paume_thenar" in nom


def interpenetrations(posees: list, cote: str = "L") -> tuple[list[str], int]:
    """Paires de pièces qui s'intersectent, et le nombre de paires CONTRÔLÉES (même os : non contrôlées ; os qui
    partagent un axe : exclues, SAUF l'éminence thénar, portée par le 1ᵉʳ métacarpien et contrôlée contre l'os `main`
    — la paire main / pouce_mc est exclue pour l'axe de la CMC, pas pour l'éminence)."""
    ex = exclusions(cote)
    boites = [(n, o, m, m.boite()) for n, o, m in posees]
    out, n_ctl = [], 0
    for i, (na, oa, ma, ba) in enumerate(boites):
        for nb, ob, mb, bb in boites[i + 1:]:
            if oa == ob:
                continue
            if tuple(sorted((oa, ob))) in ex and not (est_thenar(na) or est_thenar(nb)):
                continue
            n_ctl += 1
            if any(ba[1][k] < bb[0][k] or bb[1][k] < ba[0][k] for k in range(3)):
                continue
            if cm.collision(ma, mb):
                out.append(f"{min(na, nb)} / {max(na, nb)}")
    return sorted(out), n_ctl


def jeux_paume(posees: list, cote: str = "L", borne: float = 0.3) -> dict:
    """Jeu (cm) entre les pièces de paume (trois zones, thénar) et les pièces emportées par l'arche d'une part, toute
    pièce d'un AUTRE os (contrôlée par `interpenetrations`) d'autre part, quand il est sous `borne` : {paire: jeu}.
    Distance sommets -> surface dans les deux sens (`distances.distance_min`) : sur deux boîtes, une distance arête
    contre arête plus courte peut échapper — l'interpénétration, elle, est contrôlée exactement à part."""
    from fr3d.checks.distances import distance_min
    ex = exclusions(cote)
    mc_os = tuple(nom_os(f"{d}_mc", c) for d in B5.OS_MC_MOBILES for c in ("L", "R"))
    neuf = [(n, o, m, m.boite()) for n, o, m in posees if "_sq_main_paume" in n or o.endswith(("_mc_arche.L",
                                                                                                  "_mc_arche.R"))
            or o in mc_os]
    tous = [(n, o, m, m.boite()) for n, o, m in posees]
    out = {}
    for na, oa, ma, ba in neuf:
        for nb, ob, mb, bb in tous:
            if oa == ob or na == nb or (tuple(sorted((oa, ob))) in ex and not (est_thenar(na) or est_thenar(nb))):
                continue
            if any(ba[1][k] + borne < bb[0][k] or bb[1][k] + borne < ba[0][k] for k in range(3)):
                continue
            cle = f"{min(na, nb)} / {max(na, nb)}"
            if cle in out:
                continue
            d = distance_min(ma, mb, borne)[0]
            if d < borne:
                out[cle] = round(d, 4)
    return dict(sorted(out.items(), key=lambda kv: kv[1]))


def poing(arche: dict | None, p: B5.Parametres = B5.PARAMS, cote: str = "L") -> dict:
    """Le poing de repos AVEC l'arche (§ 18.3) : `cm.poing` ferme chaque doigt seul, les autres au repos — posé ensuite
    avec l'arche, le 5ᵉ (rotation conjointe vers le pouce) passe sous l'annulaire fermé. Ici les doigts se ferment
    dans l'ordre (index -> auriculaire), chacun jusqu'au premier contact avec la paume (ses trois zones, posées avec
    l'arche) ou un doigt DÉJÀ fermé, plafonné par les butées (`cm.t_max_couplage`) — même balayage que `cm.poing`
    (pas 2°, précision 0,05°) ; la p1 ne se contrôle pas contre les pièces de l'os `main` (axe MCP partagé, comme
    `cm.poing`), emportées ou non par l'arche. Le pouce au repos."""
    pose = {"doigts": {}}
    out = {}
    main_os = ({nom_os("main", cote)} | {nom_os(f"{d}_mc_arche", cote) for d in RAYONS}
               | {nom_os(f"{d}_mc", cote) for d in B5.OS_MC_MOBILES})
    for d in B5.DOIGTS:
        chaine = {nom_os(f"{d}_{ph}", cote) for ph in B5.PHALANGES}
        p1 = nom_os(f"{d}_p1", cote)

        def etat(t, d=d, chaine=chaine, p1=p1):
            x = pieces_posees({"doigts": {**pose["doigts"], d: t}}, arche, p, cote)
            mob = [(n, m) for n, o, m in x if o in chaine and o != p1]
            fix = [(n, m) for n, o, m in x if o not in chaine]
            mob1 = [(n, m) for n, o, m in x if o == p1]
            fix1 = [(n, m) for n, o, m in x if o not in chaine and o not in main_os]
            return cm._contact(fix, mob) + cm._contact(fix1, mob1)
        tm = cm.t_max_couplage(p)
        tc = cm._recherche(lambda t: bool(etat(t)), tm, 2.0, 0.05)
        fin = tm if tc is None else min(tc, tm)
        pose["doigts"][d] = round(fin, 3)
        out[d] = {"t_contact_deg": tc, "t_butees_deg": round(tm, 3), "t_fin_deg": round(fin, 3),
                  "arret": "butées" if tc is None or tc >= tm else f"contact : {', '.join(etat(tc + 0.1))}"}
    return {"pose": {"doigts": dict(pose["doigts"]), "pouce": {"cmc_flexion": 0.0, "cmc_abduction": 0.0,
                                                               "flexion": 0.0}},
            "doigts": out}


def controle_signes(p: B5.Parametres = B5.PARAMS) -> dict:
    """Déplacement (u, v, w) de deux points du rayon 5 : la tête (MCP) sous la flexion seule (w > 0 : vers la paume) ;
    le point palmaire de la tête (MCP + 0,5·w) sous la rotation seule (v < 0 : vers le pouce)."""
    r = B5.repere()
    m = B5.centres_doigt("auriculaire", p)["mcp"]
    q = add(m, scale(r["w"], 0.5))
    d1 = sub(rigide_rayon("auriculaire", 10.0, 0.0, p).point(m), m)
    d2 = sub(rigide_rayon("auriculaire", 0.0, 10.0, p).point(q), q)
    return {"flexion_10_tete": {k: round(dot(d1, r[k]), 4) for k in ("u", "v", "w")},
            "rotation_10_point_palmaire": {k: round(dot(d2, r[k]), 4) for k in ("u", "v", "w")}}
