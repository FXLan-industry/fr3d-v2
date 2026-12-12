"""FR3DV2-27 § 19 : le pivot du pouce BOUGE pendant l'opposition (docs/FR3DV2-27-arche-palmaire-methode.md § 19).

Consigne (Tony, 2026-12-11) : pouce ouvert (extension), le pivot est là où il est aujourd'hui, au bord extérieur de la
paume ; en opposition vers l'annulaire et l'auriculaire, il a glissé d'environ 1 cm vers l'intérieur, par-dessus la
paume, dans l'alignement de la base du 2ᵉ métacarpien, légèrement en avant du plan de la paume ; entre les deux, il suit
l'opposition de façon continue (centre de rotation instantané de la selle trapézo-métacarpienne, le 1ᵉʳ métacarpien
emporte l'éminence thénar à travers la paume).

Ce module :
- LIT la trajectoire de la base du 1ᵉʳ métacarpien (le point C de `Parametres.cmc`, emporté par l'os `pouce_mc`) et le
  CONTOUR DE LA PAUME sur la vue de la paume (projection sur le plan (u, v) des pièces `paume*` de l'os `main`,
  enveloppe convexe) — distance signée de la base au contour (< 0 : dedans) ;
- porte la TRANSLATION DU REPÈRE de la CMC pilotée par le degré d'opposition, HYPOTHÈSE (aucune source lue ne donne le
  déplacement du centre de ROTATION de la trapézo-métacarpienne ; les chiffres repérés portent sur le centre de
  CONTACT, ils ne sont pas cités) — § 20.2, qui remplace la loi du § 19.2 :
    * degré d'opposition s(φ) = min(1, max(0, φ / φ_plafond)), φ_plafond = butée de flexion − marge CMC = 21,5° : 0
      pour toute pose en extension (pouce ouvert) et au neutre (le repos ne bouge pas), 1 à 21,5° (là où sont les
      oppositions vers l'annulaire et l'auriculaire), PLAFOND de 21,5° à la butée de flexion (le glissement démarre tôt
      et ne continue pas au-delà) ; linéaire et continu ; il ne dépend que de la flexion de CMC ;
    * translation = s · (A · v + 0,2 · w) : A vers l'intérieur de la paume (côté cubital, +v), 0,2 cm vers la
      paume (+w, palmaire : une SORTIE côté face palmaire, jamais une entrée dans la plaque). § 22.1 : A = la distance
      de C (opposition vers l'annulaire, pivot fixe) à l'axe du 2ᵉ métacarpien, 1,116 cm à × 1,0 — hypothèse (consigne
      Tony, alignement index) ; le 1 cm du § 20.2 reste mesuré comme configuration `pivot_1cm` ;
      FR3DV2-27 § 32.2 : 1,116 cm est la lecture avec l'ancien neutre ; avec le neutre remesuré (31,7 / 22,3), A =
      1,102 cm à × 1,0. φ_plafond est FIGÉ à 21,5° (calage, `FLEXION_CALAGE_PIVOT_DEG`) : le partage F / E 35 / 18
      ne le déplace pas (sinon 30° et A = 1,073 cm) ;
    * elle emporte le REPÈRE ENTIER : l'origine et les deux axes de Crisco (appliquée après les rotations de CMC aux
      trois os du pouce : rotation autour des axes translatés) ET l'axe matériel + le bras de CMC (os virtuel
      `pouce_cmc_repere`) : le manchon reste sur son axe comme à pivot fixe.
  Ce n'est PAS un degré de liberté : aucune butée n'est ajoutée ni déplacée ; la translation est une fonction de φ.
- est INSTALLÉ dans le processus seulement (comme l'arche, `arche_flexion`) : B5 n'est pas modifié.
"""
from __future__ import annotations

from fr3d.articulations import b5_main as B5
from fr3d.checks import arche_flexion as A
from fr3d.checks import main as cm
from fr3d.checks.collisions import collision, profondeur
from fr3d.conventions import nom_os
from fr3d.mesh.maillage import add, dot, norm, scale, sub

STATUT = ("HYPOTHÈSE (pas de source lue : déplacement du centre de ROTATION de la trapézo-métacarpienne en cm ; les "
          "chiffres repérés portent sur le centre de CONTACT, pas cités)")
DIRECTION_UVW = (0.0, 1.0, 0.0)          # +v : vers l'intérieur de la paume (côté cubital), dans le plan de la paume
DIRECTION_W_UVW = (0.0, 0.0, 1.0)        # +w : palmaire (« vers la paume », en avant du plan de la paume)
AMPLITUDE_CM = 1.0                       # § 20.2 : 1 cm le long de +v, atteint au plafond (consigne Tony, hypothèse)
COMPOSANTE_W_CM = 0.2                    # § 20.2 : ~0,2 cm vers la paume (+w), au plafond (consigne, hypothèse)
SENSIBILITE_CM = 0.5                     # ±5 mm sur l'amplitude (consigne)
REPERE_CMC = "pouce_cmc_repere"          # os VIRTUEL : le repère de la CMC (axe et bras), translaté avec le centre


STATUT_ALIGNEMENT = "hypothèse (consigne Tony, alignement index)"   # § 22.1 : l'amplitude = distance de C à l'axe MC2


def axe_mc2(p: B5.Parametres = B5.PARAMS) -> tuple:
    """L'axe du 2ᵉ métacarpien dans le plan de la paume, ((u, v) d'un point, (du, dv) unitaire), LU dans la géométrie
    de B5 : la barre `index_mc` (os `main`) va de son début (`fin − 0,3`, sur la ligne de l'index) au centre de la MCP
    de l'index ; ses deux bouts sont sur la ligne v = `v_doigt("index")`, w = 0. On prend le centre de la MCP et la
    direction début -> MCP (la droite du métacarpien prolongée vers le carpe)."""
    m = uvw(B5.centres_doigt("index", p)["mcp"])
    fin = min(B5.u_mcp(d, p) for d in B5.DOIGTS)
    a = uvw(B5.local((fin - 0.3, B5.v_doigt("index", p), 0.0)))
    d = (m[0] - a[0], m[1] - a[1])
    n = (d[0] ** 2 + d[1] ** 2) ** 0.5
    return (m[0], m[1]), (d[0] / n, d[1] / n)


def distance_axe_mc2(q: tuple, p: B5.Parametres = B5.PARAMS) -> float:
    """Distance (cm), dans le plan de la paume (u, v), du point `q` (u, v[, w]) à la droite de l'axe du 2ᵉ
    métacarpien (`axe_mc2`) : la longueur de la perpendiculaire, w ignoré (vue de la paume)."""
    (u0, v0), (du, dv) = axe_mc2(p)
    return abs((q[0] - u0) * dv - (q[1] - v0) * du)


def pose_plafond(p: B5.Parametres = B5.PARAMS) -> dict:
    """La pose de CMC où le solveur pose les oppositions vers l'annulaire (et l'auriculaire) à pivot fixe : le coin du
    domaine réduit de la marge, φ = `phi_plafond` (21,5°), α = butée d'abduction − marge (20°) — lu dans
    `mesures_pivot_mobile.json`, vérifié par `test_pivot_aligne::test_amplitude_lue_sur_l_annulaire_a_pivot_fixe`.
    FR3DV2-27 § 27.1 : la butée d'abduction passe de 25 à 43° (décision de Pepper) ; le pivot mobile, lui, NE BOUGE PAS
    (consigne) — α reste FIGÉ à la valeur de son calage (`ABDUCTION_CALAGE_PIVOT_DEG` = 25 − 5 = 20°), il ne suit plus
    la butée."""
    return {"pouce": {"cmc_flexion": phi_plafond(p), "cmc_abduction": ABDUCTION_CALAGE_PIVOT_DEG}}


# FR3DV2-27 § 27.1 : α de la pose de calage du pivot mobile (§ 22.1), figé quand la butée d'abduction a quitté 25°.
ABDUCTION_CALAGE_PIVOT_DEG = 20.0


def base_pivot_fixe(pose: dict | None, p: B5.Parametres = B5.PARAMS) -> tuple:
    """(u, v, w) de C emporté par `pouce_mc`, PIVOT FIXE (B5 d'origine, quoi qu'il soit installé)."""
    return uvw(_B5(pose, p, "L")["pouce_mc"].point(B5.local(p.cmc)))


def amplitude_alignee(p: B5.Parametres = B5.PARAMS, pose: dict | None = None) -> float:
    """§ 22.1, HYPOTHÈSE (consigne Tony, alignement index) : la course A (cm) le long de +v qui amène C (emporté par
    `pouce_mc`, pivot fixe, à la pose `pose` — par défaut l'opposition vers l'annulaire, `pose_plafond`) SUR la droite
    de l'axe du 2ᵉ métacarpien, dans le plan de la paume. Résout b + A·v̂ ∈ droite ; si l'axe est parallèle à u (le cas
    de B5), A = la distance de C à l'axe."""
    b = base_pivot_fixe(pose if pose is not None else pose_plafond(p), p)
    (u0, v0), (du, dv) = axe_mc2(p)
    ev = (DIRECTION_UVW[0], DIRECTION_UVW[1])
    croix = ev[0] * dv - ev[1] * du
    return -((b[0] - u0) * dv - (b[1] - v0) * du) / croix


def amplitude_engagee(p: B5.Parametres = B5.PARAMS) -> float:
    """A (cm) le long de +v au plafond. § 22.1 : la distance de C (opposition vers l'annulaire, pivot fixe) à l'axe du
    2ᵉ métacarpien (`amplitude_alignee`, 1,116 cm à × 1,0) ; remplace le 1 cm du § 20.2 (`AMPLITUDE_CM`, gardé comme
    configuration de comparaison `pivot_1cm`)."""
    return amplitude_alignee(p)


def phi_plafond(p: B5.Parametres = B5.PARAMS) -> float:
    """φ (°) où la translation atteint son amplitude : le bord du domaine du solveur au calage (butée de flexion −
    marge CMC, 26,5 − 5 = 21,5°). Au-delà, jusqu'à la butée : plafond.
    FR3DV2-27 § 32.2 : FIGÉ à la valeur de son calage (`FLEXION_CALAGE_PIVOT_DEG`), comme α l'est depuis le § 27.1 —
    le partage F / E 35 / 18 (butée de flexion 35°) ne déplace pas le pivot (consigne : 1,102 cm, écart au 1,116 dû
    au seul neutre). Ne plus suivre la butée donnerait φ = 30° et A = 1,073 cm (§ 32.2, à trancher)."""
    return FLEXION_CALAGE_PIVOT_DEG


# FR3DV2-27 § 32.2 : φ de la pose de calage du pivot mobile (§ 20.2 / § 22.1), figé quand la butée de flexion a quitté
# 26,5° (partage 35 / 18) : 26,5 − marge 5 = 21,5°.
FLEXION_CALAGE_PIVOT_DEG = 21.5


def configurations(p: B5.Parametres = B5.PARAMS) -> dict:
    """Amplitude A (cm, le long de +v) de chaque configuration mesurée : pivot fixe (= 306772b), 1 cm (§ 20.2, pour
    comparaison), engagée = alignée sur l'index (§ 22.1), ±5 mm autour de l'engagée. La composante w
    (`COMPOSANTE_W_CM`) accompagne toute amplitude non nulle."""
    a = amplitude_engagee(p)
    return {"pivot_fixe": 0.0, "pivot_1cm": AMPLITUDE_CM, "pivot_mobile": a, "pivot_moins_5mm": a - SENSIBILITE_CM,
            "pivot_plus_5mm": a + SENSIBILITE_CM}


AMPLITUDE_ENGAGEE = "pivot_mobile"   # § 19.2 : la configuration engagée (lue par le test du contour)


def flexion_de(pose: dict | None) -> float:
    pp = {**B5.ANGLES_REPOS_POUCE, **((pose or {}).get("pouce") or {})}
    return float(pp["cmc_flexion"])


def degre_opposition(flexion: float, p: B5.Parametres = B5.PARAMS) -> float:
    """s(φ) ∈ [0, 1] : 0 en extension et au neutre, 1 au plafond φ = `phi_plafond` (21,5°) et au-delà jusqu'à la
    butée de flexion, linéaire entre 0 et le plafond (continu, pas de saut)."""
    return min(1.0, max(0.0, flexion / phi_plafond(p)))


def translation(flexion: float, amplitude: float, p: B5.Parametres = B5.PARAMS) -> tuple:
    """Vecteur (repère squelette, côté gauche) de la translation du repère de CMC à la flexion `flexion` :
    s(φ) · (A · v + 0,2 · w) ; nulle si A = 0 (pivot fixe)."""
    if not amplitude:
        return (0.0, 0.0, 0.0)
    s = degre_opposition(flexion, p)
    return add(scale(B5.direction(DIRECTION_UVW), s * amplitude), scale(B5.direction(DIRECTION_W_UVW),
                                                                          s * COMPOSANTE_W_CM))


def rigide_repere(pose: dict | None, p: B5.Parametres = B5.PARAMS, cote: str = "L") -> B5.Rigide:
    """La translation du repère de CMC dans la pose, avec l'amplitude installée (identité si pivot fixe)."""
    D = B5.Rigide(t=translation(flexion_de(pose), _AMPLITUDE[0], p))
    return D.miroir() if cote == "R" else D


_B5 = A._ORIGINAL           # B5.transformations d'origine (l'arche s'installe par-dessus, `A._transformations`)
_AMPLITUDE: list = [0.0]


def _transformations(pose=None, p: B5.Parametres = B5.PARAMS, cote: str = "L") -> dict:
    out = _B5(pose, p, cote)
    if _AMPLITUDE[0]:
        D = rigide_repere(pose, p, cote)
        for o in B5.POUCE_OS:
            out[o] = D.apres(out[o])
    return out


def installer(amplitude: float, arche: dict | None = None):
    """Dans CE processus seulement : B5.transformations porte le pivot mobile d'amplitude `amplitude` (cm) et l'arche
    `arche` (`arche_flexion.configurations()`). L'arche se compose par-dessus : `A._ORIGINAL` devient l'enveloppe du
    pivot, donc `arche_flexion.pieces_posees` (qui réinstalle l'arche) garde le pivot."""
    _AMPLITUDE[0] = float(amplitude)
    A._ORIGINAL = _transformations if amplitude else _B5
    A.installer(arche)


def desinstaller():
    _AMPLITUDE[0] = 0.0
    A._ORIGINAL = _B5
    A.installer(None)
    B5.transformations = _B5


# --------------------------------------------------------------------- interpénétrations, avec la paire main / pouce_mc
def du_repere(brut: str) -> bool:
    """Une pièce de l'os `main` qui matérialise le repère de la CMC : son axe et son bras (`pouce_cmc_*`)."""
    return brut.startswith("pouce_cmc_")


def pieces_posees(pose: dict | None, arche: dict | None, p: B5.Parametres = B5.PARAMS, cote: str = "L") -> list:
    """[(nom, os, maillage)] de la main posée, arche et pivot tels qu'installés (`arche_flexion.pieces_posees`) ; § 20.2 :
    l'axe et le bras de CMC passent sur l'os virtuel `pouce_cmc_repere`, translatés avec le centre (le REPÈRE ENTIER
    bouge : origine, deux axes de Crisco — ceux de `B5.transformations`, translatés avec les os du pouce — et l'axe
    matériel que le manchon entoure). Pivot fixe : translation nulle, mêmes maillages qu'avant."""
    D = rigide_repere(pose, p, cote)
    out = []
    for nom, o, m in A.pieces_posees(pose, arche, p, cote):
        brut = nom.split("_sq_main_")[1][:-2] if "_sq_main_" in nom else nom
        if o == nom_os("main", cote) and du_repere(brut):
            out.append((nom, nom_os(REPERE_CMC, cote), D.maillage(m)))
        else:
            out.append((nom, o, m))
    return out


def exclusions(cote: str = "L") -> set:
    """Celles de `arche_flexion.exclusions`, SAUF la paire main / pouce_mc (§ 20.1 : le manchon de CMC traverse la
    plaque de paume, et cette paire n'était pas contrôlée) ; PLUS les deux paires du repère de CMC : (repère, pouce_mc)
    partagent l'axe de la CMC (le manchon autour de l'axe : la paire main / pouce_mc d'avant, cardan = dette § 10.6) ;
    (repère, main) : le bras est fixé dans la plaque, il y glisse avec le centre (la coulisse = dette, § 19.0)."""
    m, mc, r = nom_os("main", cote), nom_os("pouce_mc", cote), nom_os(REPERE_CMC, cote)
    return (A.exclusions(cote) - {tuple(sorted((m, mc)))}) | {tuple(sorted((r, mc))), tuple(sorted((r, m)))}


def ecart_manchon_axe(pose: dict | None, p: B5.Parametres = B5.PARAMS, mode: str = "repere") -> float:
    """Distance (cm) entre le centre du manchon (C emporté par `pouce_mc`) et le centre de l'axe qu'il entoure.
    `repere` : l'axe emporté par le repère de CMC (§ 20.2) ; `axe_sur_main` : l'axe sur l'os `main` (§ 19) ;
    `pivot_fixe` : sans translation (306772b). Les axes de Crisco ne passent pas par C : même à pivot fixe, le centre du
    manchon s'écarte du centre de l'axe (cardan, dette § 10.6) — la part DUE AU PIVOT est l'écart à `pivot_fixe`."""
    C = B5.local(p.cmc)
    if mode == "pivot_fixe":
        return norm(sub(_B5(pose, p, "L")["pouce_mc"].point(C), C))
    a = B5.transformations(pose, p, "L")["pouce_mc"].point(C)
    b = rigide_repere(pose, p).point(C) if mode == "repere" else C
    return norm(sub(a, b))


def interpenetrations(posees: list, cote: str = "L") -> tuple[list[dict], int]:
    """Paires de pièces d'os différents, non exclus, qui s'intersectent, avec leur PÉNÉTRATION en cm
    (`collisions.profondeur`), triées ; et le nombre de paires contrôlées. Balaye toutes les paires de pièces."""
    ex = exclusions(cote)
    boites = [(n, o, m, m.boite()) for n, o, m in posees]
    out, n_ctl = [], 0
    for i, (na, oa, ma, ba) in enumerate(boites):
        for nb, ob, mb, bb in boites[i + 1:]:
            if oa == ob:
                continue
            if tuple(sorted((oa, ob))) in ex and not (A.est_thenar(na) or A.est_thenar(nb)):
                continue
            n_ctl += 1
            if any(ba[1][k] < bb[0][k] or bb[1][k] < ba[0][k] for k in range(3)):
                continue
            if collision(ma, mb):
                (a, oa_), (b, ob_) = sorted(((na, oa), (nb, ob)))
                out.append({"paire": f"{a} / {b}", "os": f"{oa_} / {ob_}",
                            "penetration_cm": round(profondeur(ma, mb), 4)})
    return sorted(out, key=lambda x: x["paire"]), n_ctl


# ------------------------------------------------------------------- § 22.4 : recouvrement de l'auriculaire replié
MCP_AURICULAIRE_REPLIE_DEG = B5.CIBLES_FLEXION["mcp"]   # « replié à sa MCP » : la MCP à sa cible de flexion (90°)
PAS_RECOUVREMENT_CM = 0.01


def _seg_2d(q, a, b):
    """(distance dans le plan (u, v), paramètre t ∈ [0, 1]) du point q au segment [a, b] projeté."""
    ab = (b[0] - a[0], b[1] - a[1])
    l2 = ab[0] ** 2 + ab[1] ** 2
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((q[0] - a[0]) * ab[0] + (q[1] - a[1]) * ab[1]) / l2))
    return ((q[0] - a[0] - t * ab[0]) ** 2 + (q[1] - a[1] - t * ab[1]) ** 2) ** 0.5, t


def pose_photos(pose: dict | None, mcp_deg: float = MCP_AURICULAIRE_REPLIE_DEG, ipp_deg: float = 0.0,
                ipd_deg: float = 0.0) -> dict:
    """La pose de référence des photos de Tony : le pouce de `pose` (l'opposition vers l'auriculaire), l'auriculaire
    REPLIÉ À SA MCP (`mcp_deg`, IPP et IPD droites par défaut ; § 23 : `ipp_deg` / `ipd_deg` pour la variante
    « replié en entier », lecture seulement), les autres doigts tendus."""
    return {"pouce": dict((pose or {}).get("pouce") or {}),
            "doigts": {"auriculaire": {"mcp": float(mcp_deg), "ipp": float(ipp_deg), "ipd": float(ipd_deg)}}}


def recouvrement_auriculaire(pose: dict | None, p: B5.Parametres = B5.PARAMS,
                             mcp_deg: float = MCP_AURICULAIRE_REPLIE_DEG, ipp_deg: float = 0.0,
                             ipd_deg: float = 0.0) -> dict:
    """§ 22.4 — INDICATEUR DE FORME, pas un critère : la longueur (cm) du pouce qui passe AU-DESSUS de l'auriculaire
    replié à sa MCP (`pose_photos`), avec ce qui est installé (pivot, arche).

    Mesure : l'axe du pouce = la ligne brisée C -> MCP -> IP -> bout (centres de B5 emportés par `pouce_mc`, `pouce_p1`,
    `pouce_p2`), échantillonnée tous les `PAS_RECOUVREMENT_CM` ; l'auriculaire = la ligne brisée MCP -> IPP -> IPD ->
    bout de ses phalanges, avec leur rayon (`Parametres.rayons`). Vu de la paume (projection le long de w), un point du
    pouce est SUPERPOSÉ au doigt s'il tombe dans son empreinte (distance dans (u, v) à l'axe d'une phalange ≤ son
    rayon) ; il est AU-DESSUS s'il est en plus du côté palmaire (w du pouce > w du point de l'axe du doigt en
    dessous). `recouvrement_cm` = la longueur au-dessus ; `superpose_cm` = la longueur superposée, dessus ou pas."""
    T = B5.transformations(pose_photos(pose, mcp_deg, ipp_deg, ipd_deg), p, "L")
    cp, cd = B5.centres_pouce(p), B5.centres_doigt("auriculaire", p)
    pouce = [uvw(T["pouce_mc"].point(B5.local(p.cmc))), uvw(T["pouce_mc"].point(cp["pouce_mcp"])),
             uvw(T["pouce_p1"].point(cp["pouce_ip"])), uvw(T["pouce_p2"].point(cp["bout"]))]
    doigt = [uvw(T["auriculaire_p1"].point(cd["mcp"])), uvw(T["auriculaire_p1"].point(cd["ipp"])),
             uvw(T["auriculaire_p2"].point(cd["ipd"])), uvw(T["auriculaire_p3"].point(cd["bout"]))]
    rayons = list(p.rayons)
    dessus = superpose = 0.0
    ecart_w = []
    for a, b in zip(pouce, pouce[1:]):
        L = norm(sub(b, a))
        n = max(1, int(round(L / PAS_RECOUVREMENT_CM)))
        for i in range(n):
            q = add(a, scale(sub(b, a), (i + 0.5) / n))
            for j, (f0, f1) in enumerate(zip(doigt, doigt[1:])):
                d, t = _seg_2d(q, f0, f1)
                if d <= rayons[j]:
                    superpose += L / n
                    wf = f0[2] + t * (f1[2] - f0[2])
                    ecart_w.append(q[2] - wf)
                    if q[2] > wf:
                        dessus += L / n
                    break
    return {"mcp_auriculaire_deg": mcp_deg, **({"ipp_ipd_deg": [ipp_deg, ipd_deg]} if ipp_deg or ipd_deg else {}),
            "recouvrement_cm": round(dessus, 3), "superpose_cm": round(superpose, 3),
            "longueur_pouce_cm": round(sum(norm(sub(b, a)) for a, b in zip(pouce, pouce[1:])), 3),
            "ecart_w_cm": [round(min(ecart_w), 3), round(max(ecart_w), 3)] if ecart_w else None}


# ------------------------------------------------------------------------------------------- lecture : base et contour
def uvw(x) -> tuple:
    r = B5.repere()
    d = sub(x, r["W"])
    return tuple(dot(d, r[k]) for k in ("u", "v", "w"))


def base_mc1(pose: dict | None, p: B5.Parametres = B5.PARAMS) -> tuple:
    """(u, v, w) de la base du 1ᵉʳ métacarpien (C, emporté par l'os `pouce_mc`) dans la pose, avec ce qui est installé."""
    return uvw(B5.transformations(pose, p, "L")["pouce_mc"].point(B5.local(p.cmc)))


def pivot(pose: dict | None, p: B5.Parametres = B5.PARAMS) -> tuple:
    """(u, v, w) du centre de CMC (C translaté), repère de la paume : il ne tourne pas, il glisse."""
    return uvw(B5.local(p.cmc)) if not _AMPLITUDE[0] else tuple(
        c + dot(translation(flexion_de(pose), _AMPLITUDE[0], p), B5.repere()[k])
        for c, k in zip(uvw(B5.local(p.cmc)), ("u", "v", "w")))


def _enveloppe(points: list) -> list:
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts

    def croix(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    bas, haut = [], []
    for q in pts:
        while len(bas) >= 2 and croix(bas[-2], bas[-1], q) <= 0:
            bas.pop()
        bas.append(q)
    for q in reversed(pts):
        while len(haut) >= 2 and croix(haut[-2], haut[-1], q) <= 0:
            haut.pop()
        haut.append(q)
    return bas[:-1] + haut[:-1]


def contour_paume(p: B5.Parametres = B5.PARAMS) -> list:
    """Contour de la paume sur la vue de la paume : enveloppe convexe, dans le plan (u, v), des sommets des pièces de
    l'os `main` dont le nom brut commence par `paume` (la plaque rigide de B5), au repos (l'os `main` est fixe)."""
    pts = []
    for x in B5.pieces("L", p):
        brut = x.nom.split("_sq_main_")[1][:-2] if "_sq_main_" in x.nom else x.nom
        if B5.os_de_piece(x) == "main" and brut.startswith("paume"):
            pts += [tuple(round(c, 9) for c in uvw(q)[:2]) for q in x.maillage.sommets]
    if not pts:
        raise ValueError("aucune pièce de paume sur l'os main")
    return _enveloppe(pts)


def distance_signee(q: tuple, poly: list) -> float:
    """Distance (cm) du point (u, v) au contour convexe `poly` : > 0 dehors, < 0 dedans."""
    def seg(a, b):
        ab = (b[0] - a[0], b[1] - a[1])
        t = max(0.0, min(1.0, ((q[0] - a[0]) * ab[0] + (q[1] - a[1]) * ab[1]) / (ab[0] ** 2 + ab[1] ** 2)))
        return ((q[0] - a[0] - t * ab[0]) ** 2 + (q[1] - a[1] - t * ab[1]) ** 2) ** 0.5
    n = len(poly)
    d = min(seg(poly[i], poly[(i + 1) % n]) for i in range(n))
    dedans = all((poly[(i + 1) % n][0] - poly[i][0]) * (q[1] - poly[i][1])
                 - (poly[(i + 1) % n][1] - poly[i][1]) * (q[0] - poly[i][0]) >= 0 for i in range(n))
    return -d if dedans else d
