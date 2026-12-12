"""FR3DV2-27 § 30 — la proportion du pouce (décision de Tony : on la corrige), tests rouges d'abord.

Source écrite mot pour mot (consigne) : « Cao 2021 + mesure photo Tony, pouce collé ».
Cao Y, Yang X, Lim Z, Jung H, Park D, You H, Appl. Sci. 2021 ; 11(13) : 5857, doi:10.3390/app11135857 :
- tableau 3 : CMC du pouce, y = C × HL, C = 0,110 ± 0,003 (erreur type), IC 95 % [0,104 ; 0,116] (origine au pli distal
  du poignet, y vers la MCP du majeur — le repère de B5, § 29.1) ;
- tableau 2 : longueurs centre à centre, A × HL (erreur type, IC 95 %) — pouce : métacarpien 0,233 [0,229 ; 0,237],
  phalange proximale 0,179 [0,175 ; 0,183], phalange distale 0,137 [0,133 ; 0,141].

1. `test_base_cmc1_cao` : la base de la CMC 1 à 0,110 × longueur de main du pli du poignet, tolérance = l'IC 95 % de
   Cao (1,89 – 2,11 cm pour 18,1831 cm). Rouge sur 5e1d2f4 : 2,60 cm (0,143 HL), +0,60 cm.
2. `test_longueur_pouce_cao` : chaque segment du pouce (MC1, P1, P2) dans l'IC 95 % de Cao, total CMC -> bout 0,549 HL
   (9,98 cm). Rouge sur 5e1d2f4 : 11,00 cm (Buchholz 0,251 / 0,196 / 0,158), +1,02 cm.
Le rapport P1 + P2 du pouce / P2 + P3 de l'index : RETENU à 1,317 (§ 31.3), verrouillé par
`test_pouce_enroule.test_rapport_pouce_index_retenu` (§ 34.4 ; l'échec attendu « 1,235 de Tony à ± 5 % » est retiré).
"""
import unittest

from fr3d.articulations import b5_main as B5

CAO_CMC_Y_HL = (0.110, 0.104, 0.116)                                   # tableau 3 : moyenne, IC 95 %
CAO_POUCE_HL = ((0.233, 0.229, 0.237), (0.179, 0.175, 0.183), (0.137, 0.133, 0.141))   # tableau 2 : MC1, P1, P2


class TestProportionPouce(unittest.TestCase):

    def test_source_ecrite(self):
        self.assertEqual(B5.SOURCE_PROPORTION_POUCE, "Cao 2021 + mesure photo Tony, pouce collé")

    def test_base_cmc1_cao(self):
        p = B5.PARAMS
        hl = p.longueur_main
        c, lo, hi = (x * hl for x in CAO_CMC_Y_HL)
        u = p.cmc[0]
        self.assertTrue(lo <= u <= hi,
                        f"base de la CMC 1 à {u:.3f} cm du pli du poignet ({u / hl:.3f} HL) contre {c:.3f} cm "
                        f"(0,110 HL, Cao 2021 tableau 3, IC {lo:.3f}-{hi:.3f}) : écart {u - c:+.3f} cm "
                        f"(longueur de main {hl} cm)")

    def test_longueur_pouce_cao(self):
        p = B5.PARAMS
        hl = p.longueur_main
        L = p.longueurs("pouce")
        hors = [(nom, round(x, 3), round(lo * hl, 3), round(hi * hl, 3))
                for nom, x, (_, lo, hi) in zip(("MC1", "P1", "P2"), L, CAO_POUCE_HL)
                if not lo * hl <= x <= hi * hl]
        cible = sum(c for c, _, _ in CAO_POUCE_HL) * hl
        self.assertFalse(hors, f"pouce CMC -> bout {sum(L):.3f} cm contre {cible:.3f} cm (Cao 2021 tableau 2, "
                               f"0,549 HL) : écart {sum(L) - cible:+.3f} cm ; segments hors IC 95 % "
                               f"(nom, B5, bas, haut) : {hors}")


if __name__ == "__main__":
    unittest.main()
