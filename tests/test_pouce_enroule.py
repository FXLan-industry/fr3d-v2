"""FR3DV2-27 § 24 : longueur du pouce, éventail retenu sur la photo, auriculaire enroulé (`fr3d.checks.mesure_pouce_enroule`).

GÉNÉRIQUE : le poing et l'éventail sont lus sur LE MODÈLE RETENU du code (`eventail.modele_retenu()`), pas sur une pose
écrite à la main ; les chiffres de la photo sont recalculés depuis les relevés (`eventail_photo`).

1. § 24.1 — le rapport (P1 + P2 du pouce) / (P2 + P3 de l'index) de B5 est celui de Tony (5,25 / 4,25 = 1,235) à 5 %
   près. ÉCHEC ATTENDU : B5 donne 1,475 (+19,4 %) — le pouce de B5 est trop LONG par rapport à l'index, pas trop
   court ; la consigne n'autorise qu'un allongement : rien n'est corrigé, à trancher (§ 24.1).
2. § 24.2 — les deux estimateurs de la photo redonnent `K_PHOTO_DEG`, et k retenu ± l'écart entre sujets couvre les
   deux estimateurs photo et l'estimateur B du jeu (34,4°).
3. § 24.3 — au poing (panneaux 2 à 4), auriculaire ENROULÉ sur ses trois articulations (90 / 100 / 70, butées AMA
   inchangées), aucune pièce de l'annulaire ne pénètre une pièce de l'auriculaire (0 cm, aucune tolérance).
"""
import unittest

from fr3d.articulations import b5_main as B5
from fr3d.checks import eventail as E
from fr3d.checks import eventail_photo as EP
from fr3d.checks import mesure_pouce_enroule as MP

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_main import echec_attendu  # noqa: E402

TOLERANCE_RAPPORT = 0.05   # ± 5 % sur le rapport de Tony (ses chiffres sont donnés à ± 0,25 cm : ± 5 % / ± 6 %)


class TestPouceEnroule(unittest.TestCase):

    def test_rapport_pouce_index_retenu(self):
        """FR3DV2-27 § 34.4 (clôture) : l'échec attendu « rapport de Tony 1,235 à ± 5 % » est RETIRÉ (sans objet) — le
        rapport RETENU est 1,317 (§ 31.3, Cao 2021 tableau 2 au pouce, Buchholz à l'index ; Cao seul : 1,333) ; 1,235
        (mesure photo Tony, non détaillée par phalange) reste écrit comme piste, pas comme cible. Verrou sur 1,317."""
        L = MP.longueurs()
        self.assertAlmostEqual(L["rapport_b5"], 1.317, delta=0.0005,
                               msg=f"rapport B5 {L['rapport_b5']} (pouce {L['pouce_p1_p2_cm']} cm / index "
                                   f"{L['index_p2_p3_cm']} cm) : le rapport retenu est 1,317")
        self.assertAlmostEqual(MP.RAPPORT_TONY, 1.235, delta=0.0005)

    def test_longueurs_inchangees(self):
        """Aucune longueur de phalange touchée au § 24 (Buchholz × longueur_main). FR3DV2-27 § 30 : la ligne du POUCE
        est celle de Cao 2021 tableau 2 (décision de Tony) ; l'ancienne (Buchholz) est gardée pour l'historique."""
        self.assertEqual(B5.SEGMENTS_BUCHHOLZ["pouce"], (0.233, 0.179, 0.137))
        self.assertEqual(B5.SEGMENTS_POUCE_BUCHHOLZ_1992, (0.251, 0.196, 0.158))
        self.assertEqual(B5.SEGMENTS_BUCHHOLZ["index"], (0.374, 0.265, 0.143, 0.097))

    def test_eventail_photo_et_k_retenu(self):
        k1 = EP.mesure(1)["ecart_2_5_deg"]
        k2 = EP.mesure(2)["ecart_2_5_deg"]
        self.assertEqual((k1, k2), E.K_PHOTO_DEG, "relevés de la photo changés sans mettre K_PHOTO_DEG à jour")
        bas, haut = E.K_RETENU_DEG - E.K_ECART_SUJETS_DEG, E.K_RETENU_DEG + E.K_ECART_SUJETS_DEG
        hors = [x for x in (k1, k2, E.K_BORNE_BASSE_DEG) if not bas <= x <= haut]
        self.assertFalse(hors, f"k retenu {E.K_RETENU_DEG}° ± {E.K_ECART_SUJETS_DEG}° ne couvre pas {hors}")

    def test_poing_sans_croisement_annulaire_auriculaire(self):
        k, p = E.modele_retenu()
        r = MP.poing(k, MP.PLEIN, p)
        self.assertEqual(0.0, r["croisement_annulaire_auriculaire_cm"],
                         f"k = {k}° : au poing, auriculaire enroulé (90/100/70), annulaire et auriculaire se croisent "
                         f"de {r['croisement_annulaire_auriculaire_cm']} cm : "
                         f"{[x for x in r['paires'] if 'annulaire_' in x['paire'] and 'auriculaire_' in x['paire']]}")


if __name__ == "__main__":
    unittest.main()
