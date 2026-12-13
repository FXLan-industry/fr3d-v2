"""FR3DV2-24 § 9.5 — la mesure « chair du coude sans la couche » (fr3d/checks/chair_coude.py), sans Blender.

Le test qui doit échouer sans le calcul : une paire de poses construites (charnière analytique, cas_construit), l'une
qui croise, l'autre non ; la mesure doit les distinguer, et la profondeur doit être celle de la géométrie."""
import math

import numpy as np

from fr3d.checks import chair_coude as cc


def test_pose_qui_ne_croise_pas_donne_zero():
    _, prof = cc.cas_construit(0.0)
    assert not cc.croises(prof).any()
    # les deux chairs se touchent (face intérieure commune) : tangence, pas croisement
    assert abs(prof.max()) < cc.TOL_CM


def test_pose_qui_croise_est_distinguee_et_profondeur_juste():
    bord, prof = cc.cas_construit(20.0)
    c = cc.croises(prof)
    face = bord[:, 0] == 0.0
    assert c[face].sum() > 0
    # B tourne de +20° autour de (0, 0, −1) : un sommet de la face de A (x = 0) arrive en x' = −(z + 1)·sin 20° dans
    # le repère de B ; il est dans B (x' > 0) si et seulement si z < −1. δ est un minorant de x' (distance au plan
    # x' = 0, face intérieure de B) et vaut x' loin des autres bords.
    th = math.radians(20.0)
    xb = -(bord[face, 2] + 1.0) * math.sin(th)
    assert np.all(bord[face][c[face], 2] < -1.0)
    assert np.all(prof[face] <= np.maximum(xb, 0) + 1e-9)
    # au cœur de la face (z = −2,5, y = 0), δ est un minorant STRICT : les os les plus proches (bouts des segments
    # x = ±2) ne sont pas alignés avec le point, |∇g| < 2 ; g/2 vaut ici 0,325 cm pour une distance vraie de 0,513 cm
    # (d'où le majorant de Newton de la passe Blender, fr3d/blender/chair_coude.Evaluateur.delta_encadre)
    i = np.nonzero(face & (np.abs(bord[:, 1]) < 1e-9) & (np.abs(bord[:, 2] + 2.5) < 1e-9))[0][0]
    assert 0.3 < prof[i] < 1.5 * math.sin(th)


def test_le_calcul_est_necessaire():
    """Sans le calcul (une profondeur constante, nulle ou positive), les deux poses ne sont plus distinguées."""
    _, p0 = cc.cas_construit(0.0)
    _, p1 = cc.cas_construit(20.0)
    assert cc.croises(p0).sum() == 0 and cc.croises(p1).sum() > 0
    for faux in (np.zeros_like, np.ones_like):
        assert cc.croises(faux(p0)).sum() == cc.croises(faux(p1)).sum()


def test_extension_croise_de_l_autre_cote():
    bord, prof = cc.cas_construit(-20.0)
    c = cc.croises(prof)
    face = bord[:, 0] == 0.0
    assert c[face].any()
    # dans l'autre sens, le côté croisé de la face est z > −1 (au-dessus de la charnière)
    assert np.all(bord[face][c[face], 2] > -1.0)


def test_profondeur_croit_avec_l_angle():
    vals = [cc.cas_construit(t)[1].max() for t in (0.0, 5.0, 10.0, 20.0)]
    assert all(b > a for a, b in zip(vals, vals[1:]))


def test_delta_minorant_et_plafond():
    s = np.array([1.0, 0.1, -0.5, 10.0])
    d_in = np.array([0.0, 0.0, 0.0, 0.0])
    d_out = np.array([0.4, 3.0, 3.0, 100.0])
    assert np.allclose(cc.delta(s, d_in, d_out), [0.2, 0.1, -0.5, cc.PLAFOND_CM])


def test_premier_passage_interpole():
    x = cc.premier_passage([17, 18, 19, 20], [0.0, 0.0, 0.1, 0.3], 0.21)
    assert x["pose_avant_deg"] == 19 and x["pose_apres_deg"] == 20
    assert abs(x["angle_interpole_deg"] - 19.55) < 1e-9
    assert cc.premier_passage([17, 18], [0.0, 0.0], 0.21) is None


def test_crible_ne_perd_aucun_point():
    """Le crible lipschitzien ne rejette jamais un point dont la vraie δ dépasse la tolérance (sphère de rayon 3)."""
    h = 0.5
    lo = np.array([-5.0, -5.0, -5.0])
    idx = np.indices((21, 21, 21)).reshape(3, -1).T
    X = lo + idx * h
    dg = (3.0 - np.linalg.norm(X, axis=1)).reshape(21, 21, 21)
    rng = np.random.default_rng(0)
    Y = rng.uniform(-6, 6, (20000, 3))
    vrai = 3.0 - np.linalg.norm(Y, axis=1)
    garde = cc.crible(dg, lo, h, Y)
    assert np.all(garde[vrai > cc.TOL_CM])
    assert garde.sum() < len(Y)


def test_racine_bissection():
    f = lambda P: 1.0 - P[:, 0]  # noqa: E731
    a = np.array([[0.0, 0, 0], [0.5, 1, 1]])
    b = np.array([[2.0, 0, 0], [1.5, 1, 1]])
    r = cc.racine_bissection(f, a, b, f(a))
    assert np.allclose(r[:, 0], 1.0, atol=2 * cc.BISSECTION_CM)


def test_passage_identite_a_la_reference():
    T = np.eye(4)
    T[:3, 3] = [1, 2, 3]
    M = cc.passage(T, T, T, T)
    assert np.allclose(M, np.eye(4))


def test_artefact_publie_controle_a_la_reference():
    """L'artefact publié : zéro croisement chair/chair et chair/os à la pose de référence, dans les deux sens ; les
    poses de la passe sont toutes là ; les angles de seuil sont publiés."""
    import json
    from pathlib import Path
    art = json.loads((Path(__file__).resolve().parents[1] / "fr3d/articulations/chair_coude.json")
                     .read_text(encoding="utf-8"))
    ref = art["controle_reference"]
    for cle in ("chair_avant_bras_dans_bras", "chair_bras_dans_avant_bras",
                "chair_avant_bras_contre_os_bras", "chair_bras_contre_os_avant_bras"):
        assert ref[cle]["croises"] == 0, cle
    assert art["flexion_reference_deg"] == 17.0
    assert art["par_niveau"]["k2"]["poses"] == 31 and art["par_niveau"]["k3"]["poses"] == 59
    assert art["par_niveau"]["table"]["poses"] == 15
    a = art["angles_affines_0_1deg"]
    assert a["chair_chair_minorant_certifie_flexion"]["premier_croisement"]["pose_apres_deg"] == 17.1
    lo = a["chair_chair_majorant_flexion"]["depasse_e_min"]["angle_interpole_deg"]
    hi = a["chair_chair_minorant_certifie_flexion"]["depasse_e_min"]["angle_interpole_deg"]
    assert lo <= hi
    assert art["parametres"]["B5"]
