"""FR3DV2-39 — pilote coude de la chair déformable (fr3d/checks/chair_deformable.py), sans Blender.

Ce qui doit échouer sans le calcul : la loi de mélange (bords, pente nulle), le DQS par poids (le même que sp.dqs),
l'antécédent exact (un point posé retrouve son point au repos ; un repli donne deux antécédents), la bande lue dans
zones_sous_couche.json (secteurs étroits 12 et 11 : 0,845 et 0,963 cm)."""
import math

import numpy as np

from fr3d.checks import chair_deformable as cd
from fr3d.checks import sous_couche_passe as sp


def rot_y(theta_deg, pivot=(0.0, 0.0, 0.0)):
    t = math.radians(theta_deg)
    M = np.eye(4)
    M[:3, :3] = [[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]]
    p = np.array(pivot)
    M[:3, 3] = p - M[:3, :3] @ p
    return M


def test_smoothstep_bords_et_pente():
    assert cd.smoothstep(np.array([0.0]))[0] == 0.0
    assert cd.smoothstep(np.array([1.0]))[0] == 1.0
    assert cd.smoothstep(np.array([-3.0]))[0] == 0.0 and cd.smoothstep(np.array([7.0]))[0] == 1.0
    e = 1e-6
    for s in (0.0, 1.0):
        d = (cd.smoothstep(np.array([s + e])) - cd.smoothstep(np.array([s - e])))[0] / (2 * e)
        assert abs(d) < 1e-5
    assert abs(cd.smoothstep(np.array([0.5]))[0] - 0.5) < 1e-15


def test_transfos_egale_dqs():
    rng = np.random.default_rng(1)
    MA = rot_y(10.0, (1, 2, 3))
    MB = rot_y(130.0, (0, 0, -1))
    X = rng.normal(size=(50, 3)) * 5
    w = rng.uniform(0, 1, 50)
    R, t = cd.transfos(MA, MB, w)
    Y = np.einsum("nij,nj->ni", R, X) + t
    assert np.allclose(Y, cd.deformer(X, w, MA, MB), atol=1e-10)
    assert np.allclose(sp.dqs(X, np.stack([1 - w, w], 1), [MA, MB]), Y, atol=1e-10)


def _bande_x(lo, hi):
    """Bande le long de x (λ = x), la même à tous les angles."""
    return lambda X: cd.smoothstep((X[:, 0] - lo) / (hi - lo))


def test_antecedent_retrouve_le_point_et_reference_sans_croisement():
    wfun = _bande_x(-1.0, 1.0)
    MA, MB = np.eye(4), rot_y(60.0, (0, 0, -1))
    rng = np.random.default_rng(2)
    X = np.c_[rng.uniform(-3, 3, 400), rng.uniform(-1, 1, 400), rng.uniform(-0.5, 0.5, 400)]
    w = wfun(X)
    P = cd.deformer(X, w, MA, MB)
    for moitie, sel in (("A", w <= 0.5), ("B", w > 0.5)):
        I, W, Xr = cd.antecedents(P, MA, MB, wfun, moitie)
        trouve = {int(i) for i, x in zip(I, Xr) if np.linalg.norm(x - X[i]) < 1e-6}
        assert trouve >= set(np.nonzero(sel)[0].tolist())
    # pose de référence : Φ = identité, aucun point de A n'a d'antécédent dans B
    I, _, _ = cd.antecedents(X[w <= 0.5], np.eye(4), np.eye(4), wfun, "B")
    assert len(I) == 0


def test_repli_donne_deux_antecedents():
    """Bande étroite, grande flexion, point loin de l'axe du côté du pli : Φ n'est plus injective (jacobien < 0) ;
    un point posé de A a aussi un antécédent dans B."""
    wfun = _bande_x(-0.2, 0.2)
    MA, MB = np.eye(4), rot_y(-140.0, (0, 0, 0))
    X = np.c_[np.linspace(-3, 3, 601), np.zeros(601), np.full(601, 3.0)]
    det, _ = cd.jacobien(X, wfun, MA, MB)
    assert det.min() < 0
    P = cd.deformer(X, wfun(X), MA, MB)
    a = wfun(X) <= 0.5
    I, W, _ = cd.antecedents(P[a], MA, MB, wfun, "B")
    assert len(I) > 0 and W.min() > 0.5


def test_bande_lue_dans_la_zone_publiee():
    b = cd.bornes_bande(cd.anneau_publie(), cd.axe_proximal())
    larg = b["hi"] - b["lo"]
    assert abs(larg[12] - 0.845) < 1e-9 and abs(larg[11] - 0.963) < 1e-9
    assert abs(larg[10] - 0.607) < 1e-9
    assert (larg > 0).all()
    assert b["plafond_proximal_cm"] < 0 < b["plafond_distal_cm"]
    assert (b["lo"] >= b["plafond_proximal_cm"] - 1e-12).all() and (b["hi"] <= b["plafond_distal_cm"] + 1e-12).all()


def test_interpolation_angulaire_continue():
    v = np.arange(16, dtype=float)
    d = 2 * math.pi / 16
    assert abs(cd.interp_angle(np.array([3 * d]), v)[0] - 3) < 1e-12
    assert abs(cd.interp_angle(np.array([3.5 * d]), v)[0] - 3.5) < 1e-12
    assert abs(cd.interp_angle(np.array([15.5 * d]), v)[0] - 7.5) < 1e-12      # 15 -> 0 (périodique)


def test_nombre_d_enroulement_colonne():
    # deux couches qui se recouvrent : [0 ; 2] et [1 ; 3] -> 1, 2, 1
    z = np.array([-1.0, 0.5, 1.5, 2.5, 4.0])
    w = cd.nombre_d_enroulement_colonnes([0.0, 2.0, 1.0, 3.0], [1, -1, 1, -1], z)
    assert w.tolist() == [0, 1, 2, 1, 0]


def test_enroulement_generalise_tetraedre():
    V = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]], float)
    T = np.array([[0, 2, 1], [0, 1, 3], [0, 3, 2], [1, 2, 3]])        # orienté vers l'extérieur
    assert abs(cd.enroulement_generalise(V, T, np.array([0.1, 0.1, 0.1])) - 1) < 1e-9
    assert abs(cd.enroulement_generalise(V, T, np.array([2.0, 0.5, 0.5]))) < 1e-9
    assert abs(cd.enroulement_generalise(V, T[:, ::-1], np.array([0.1, 0.1, 0.1])) + 1) < 1e-9


def test_verdict_volume():
    assert cd.verdict_volume(103.0, 100.0, 0.01)["verdict"] == "tenu"
    assert cd.verdict_volume(110.0, 100.0, 0.01)["verdict"] == "dépassé"
    assert cd.verdict_volume(100.0, 100.0, 0.06)["verdict"].startswith("non mesurable")


# ------------------------------------------------------------------------------------------------ passe 2 : lissage
def test_lissage_reduit_seulement_et_borne_la_pente():
    lo = np.array([-10.0, -4.0, 4.0, -6.0, -9.0, -12.0])
    hi = np.array([8.0, 6.0, 4.9, -3.5, 6.0, 7.0])
    S = 9.0
    lo2, hi2 = cd.lisser_bornes(lo, hi, S)
    assert np.all(lo2 >= lo) and np.all(hi2 <= hi)                    # jamais élargie
    for x in (lo2, hi2):
        assert np.max(np.abs(np.roll(x, -1) - x)) <= S + 1e-12      # pente bornée, cercle compris
    # un secteur déjà compatible n'est pas touché
    assert lo2[0] == lo[0] and hi2[0] == hi[0]
    # S assez grande : rien ne change
    lo3, hi3 = cd.lisser_bornes(lo, hi, 100.0)
    assert np.array_equal(lo3, lo) and np.array_equal(hi3, hi)


def test_pente_min_faisable_bandes_disjointes():
    lo = np.array([-10.0, -4.0, 4.0, -6.0, -9.0, -12.0])
    hi = np.array([8.0, 6.0, 4.9, -3.5, 6.0, 7.0])
    s, (i, j) = cd.pente_min_faisable(lo, hi)
    assert (i, j) == (2, 3) and abs(s - 7.5) < 1e-12                  # 4,0 − (−3,5) sur un secteur
    cd.lisser_bornes(lo, hi, s + 1e-6)
    try:
        cd.lisser_bornes(lo, hi, s - 1e-6)
    except ValueError:
        pass
    else:
        raise AssertionError("sous S*, une bande doit devenir vide")


def test_pente_min_faisable_du_coude():
    """La bande du pilote (zones_sous_couche.json) : les secteurs 12 et 13 sont disjoints de 7,615 cm."""
    b = cd.bornes_bande(cd.anneau_publie(), cd.axe_proximal())
    s, (i, j) = cd.pente_min_faisable(b["lo"], b["hi"])
    assert (i, j) == (12, 13) and abs(s - 7.615) < 1e-3
    lo2, hi2 = cd.lisser_bornes(b["lo"], b["hi"], cd.PENTE_LISSAGE_CM)
    assert np.all(lo2 >= b["lo"]) and np.all(hi2 <= b["hi"])
