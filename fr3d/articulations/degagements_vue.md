# Dégagements, du plus serré au plus large — VUE GÉNÉRÉE, NE PAS ÉDITER

Vue de `fr3d/articulations/degagements.json` (la donnée), triée par distance croissante (module, côté, mouvement, paire à égalité). Régénérée par `python -m fr3d.checks.degagement --ecrire` ; le build (`étape 8 — 11.`) échoue si elle diffère de la table. Aucune valeur n'y est saisie : pour citer un chiffre, citer la table.

326 entrées ; 190 au format étendu (A1, A4, B2, B3, B4) ; provisoires 168 ; conditionnelles 140 ; sous l'incertitude du centre de hanche 20.

Colonnes : distance en cm (`cm` de la table) ; nature (`radiale` / `locale`, « à mesurer » pour C1–C4 et B5) ; classe (`intrinsèque` / `conditionnelle` et les articulations du chemin, posées ou au repos) ; provisoire (pièces `D13_*` de la paire) ; incertitude du centre de hanche (± 1.59 cm ; **sous** = la distance est plus petite que l'incertitude) ; avant / après (ligne de base 5c91e7a → publié, cause mesurée ; règle de la borne : cause « indéterminée » (le chiffre bouge aux deux pas : main, puis miroir) : borne = |part miroir| lue dans la section avant_apres de l'artefact (après − main_b5), au quantum d'arrondi de l'artefact (1e-4 cm) ; elle borne ce que le miroir change sur l'ossature publiée (main B5), pas ce qu'il changerait avec la main de Dummy 13 (non mesuré : 4e configuration). Libellé : « indéterminée, bornée à <borne> cm »).

| rang | cm | module | côté | mouvement | paire | nature | classe | provisoire | incertitude hanche | avant / après |
|---:|---:|---|---|---|---|---|---|---|---|---|
| 1 | 0.1601 | C4_orteils | L | extension | `FR2_sq_orteils_joue_mediale.L / FR2_sq_cheville_avant_pied.L` | à mesurer | intrinsèque | non | — | inchangé |
| 2 | 0.1601 | C4_orteils | R | extension | `FR2_sq_orteils_joue_mediale.R / FR2_sq_cheville_avant_pied.R` | à mesurer | intrinsèque | non | — | inchangé |
| 3 | 0.1604 | C4_orteils | L | flexion | `FR2_sq_orteils_joue_mediale.L / FR2_sq_cheville_avant_pied.L` | à mesurer | intrinsèque | non | — | inchangé |
| 4 | 0.1604 | C4_orteils | R | flexion | `FR2_sq_orteils_joue_mediale.R / FR2_sq_cheville_avant_pied.R` | à mesurer | intrinsèque | non | — | inchangé |
| 5 | 0.2467 | B5_main | L | majeur_mcp_flexion | `FR2_sq_main_majeur_bout.L / D13_thigh.L` | à mesurer | conditionnelle : A1, B2.L, B3.L, B4.L, C1.L | oui (D13_thigh.L) | **sous ± 1.59** | non mesuré |
| 6 | 0.2467 | B5_main | R | majeur_mcp_flexion | `FR2_sq_main_majeur_bout.R / D13_thigh.R` | à mesurer | conditionnelle : A1, B2.R, B3.R, B4.R, C1.R | oui (D13_thigh.R) | **sous ± 1.59** | non mesuré |
| 7 | 0.3171 | B5_main | L | annulaire_ipp_flexion | `FR2_sq_main_annulaire_p2.L / FR2_sq_main_annulaire_p1.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 8 | 0.3171 | B5_main | L | auriculaire_ipp_flexion | `FR2_sq_main_auriculaire_p2.L / FR2_sq_main_auriculaire_p1.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 9 | 0.3171 | B5_main | L | index_ipp_flexion | `FR2_sq_main_index_p2.L / FR2_sq_main_index_p1.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 10 | 0.3171 | B5_main | L | majeur_ipp_flexion | `FR2_sq_main_majeur_p2.L / FR2_sq_main_majeur_p1.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 11 | 0.3171 | B5_main | R | annulaire_ipp_flexion | `FR2_sq_main_annulaire_p2.R / FR2_sq_main_annulaire_p1.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 12 | 0.3171 | B5_main | R | auriculaire_ipp_flexion | `FR2_sq_main_auriculaire_p2.R / FR2_sq_main_auriculaire_p1.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 13 | 0.3171 | B5_main | R | index_ipp_flexion | `FR2_sq_main_index_p2.R / FR2_sq_main_index_p1.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 14 | 0.3171 | B5_main | R | majeur_ipp_flexion | `FR2_sq_main_majeur_p2.R / FR2_sq_main_majeur_p1.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 15 | 0.3466 | B5_main | L | annulaire_mcp_flexion | `FR2_sq_main_annulaire_p1.L / FR2_sq_main_annulaire_mc.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 16 | 0.3466 | B5_main | L | auriculaire_mcp_flexion | `FR2_sq_main_auriculaire_p1.L / FR2_sq_main_auriculaire_mc.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 17 | 0.3466 | B5_main | L | index_mcp_flexion | `FR2_sq_main_index_p1.L / FR2_sq_main_index_mc.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 18 | 0.3466 | B5_main | L | majeur_mcp_flexion | `FR2_sq_main_majeur_p1.L / FR2_sq_main_majeur_mc.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 19 | 0.3466 | B5_main | R | annulaire_mcp_flexion | `FR2_sq_main_annulaire_p1.R / FR2_sq_main_annulaire_mc.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 20 | 0.3466 | B5_main | R | auriculaire_mcp_flexion | `FR2_sq_main_auriculaire_p1.R / FR2_sq_main_auriculaire_mc.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 21 | 0.3466 | B5_main | R | index_mcp_flexion | `FR2_sq_main_index_p1.R / FR2_sq_main_index_mc.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 22 | 0.3466 | B5_main | R | majeur_mcp_flexion | `FR2_sq_main_majeur_p1.R / FR2_sq_main_majeur_mc.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 23 | 0.3594 | B5_main | L | annulaire_mcp_flexion | `FR2_sq_main_annulaire_bout.L / D13_thigh.L` | à mesurer | conditionnelle : A1, B2.L, B3.L, B4.L, C1.L | oui (D13_thigh.L) | **sous ± 1.59** | non mesuré |
| 24 | 0.3594 | B5_main | R | annulaire_mcp_flexion | `FR2_sq_main_annulaire_bout.R / D13_thigh.R` | à mesurer | conditionnelle : A1, B2.R, B3.R, B4.R, C1.R | oui (D13_thigh.R) | **sous ± 1.59** | non mesuré |
| 25 | 0.4095 | B3_coude | L | flexion | `D13_forearm.L / D13_upper_arm.L` | locale | intrinsèque | oui (D13_forearm.L, D13_upper_arm.L) | — | hors avant / après |
| 26 | 0.4095 | B3_coude | L | flexion+pronation | `D13_forearm.L / D13_upper_arm.L` | locale | intrinsèque | oui (D13_forearm.L, D13_upper_arm.L) | — | hors avant / après |
| 27 | 0.4095 | B3_coude | R | flexion | `D13_forearm.R / D13_upper_arm.R` | locale | intrinsèque | oui (D13_forearm.R, D13_upper_arm.R) | — | hors avant / après |
| 28 | 0.4095 | B3_coude | R | flexion+pronation | `D13_forearm.R / D13_upper_arm.R` | locale | intrinsèque | oui (D13_forearm.R, D13_upper_arm.R) | — | hors avant / après |
| 29 | 0.4228 | B2_epaule | L | rotation_externe | `D13_upper_arm.L / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_upper_arm.L) | — | hors avant / après |
| 30 | 0.4228 | B2_epaule | R | rotation_externe | `D13_upper_arm.R / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_upper_arm.R) | — | hors avant / après |
| 31 | 0.4236 | B2_epaule | L | rotation_interne | `D13_upper_arm.L / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_upper_arm.L) | — | hors avant / après |
| 32 | 0.4236 | B2_epaule | R | rotation_interne | `D13_upper_arm.R / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_upper_arm.R) | — | hors avant / après |
| 33 | 0.4313 | B5_main | L | pouce_ip_flexion | `FR2_sq_main_pouce_p2.L / FR2_sq_main_pouce_p1.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 34 | 0.4313 | B5_main | R | pouce_ip_flexion | `FR2_sq_main_pouce_p2.R / FR2_sq_main_pouce_p1.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 35 | 0.5223 | B5_main | L | annulaire_ipd_flexion | `FR2_sq_main_annulaire_p3.L / FR2_sq_main_annulaire_p2.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 36 | 0.5223 | B5_main | L | auriculaire_ipd_flexion | `FR2_sq_main_auriculaire_p3.L / FR2_sq_main_auriculaire_p2.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 37 | 0.5223 | B5_main | L | index_ipd_flexion | `FR2_sq_main_index_p3.L / FR2_sq_main_index_p2.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 38 | 0.5223 | B5_main | L | majeur_ipd_flexion | `FR2_sq_main_majeur_p3.L / FR2_sq_main_majeur_p2.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 39 | 0.5223 | B5_main | R | annulaire_ipd_flexion | `FR2_sq_main_annulaire_p3.R / FR2_sq_main_annulaire_p2.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 40 | 0.5223 | B5_main | R | auriculaire_ipd_flexion | `FR2_sq_main_auriculaire_p3.R / FR2_sq_main_auriculaire_p2.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 41 | 0.5223 | B5_main | R | index_ipd_flexion | `FR2_sq_main_index_p3.R / FR2_sq_main_index_p2.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 42 | 0.5223 | B5_main | R | majeur_ipd_flexion | `FR2_sq_main_majeur_p3.R / FR2_sq_main_majeur_p2.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 43 | 0.5339 | B5_main | L | pouce_mcp_flexion | `FR2_sq_main_pouce_p1.L / FR2_sq_main_pouce_mc.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 44 | 0.5339 | B5_main | R | pouce_mcp_flexion | `FR2_sq_main_pouce_p1.R / FR2_sq_main_pouce_mc.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 45 | 0.55 | B5_main | L | index_mcp_extension | `FR2_sq_main_index_ipp_axe.L / FR2_sq_main_majeur_ipp_axe.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 46 | 0.55 | B5_main | L | majeur_mcp_extension | `FR2_sq_main_majeur_ipp_axe.L / FR2_sq_main_index_ipp_axe.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 47 | 0.55 | B5_main | R | index_mcp_extension | `FR2_sq_main_index_ipp_axe.R / FR2_sq_main_majeur_ipp_axe.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 48 | 0.55 | B5_main | R | majeur_mcp_extension | `FR2_sq_main_majeur_ipp_axe.R / FR2_sq_main_index_ipp_axe.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 49 | 0.559 | C3_cheville | L | inversion | `FR2_sq_cheville_joue_st_avant.L / FR2_sq_cheville_joue_mediale.L` | à mesurer | intrinsèque | non | — | inchangé |
| 50 | 0.559 | C3_cheville | R | inversion | `FR2_sq_cheville_joue_st_avant.R / FR2_sq_cheville_joue_mediale.R` | à mesurer | intrinsèque | non | — | inchangé |
| 51 | 0.5603 | C3_cheville | L | eversion | `FR2_sq_cheville_joue_st_avant.L / FR2_sq_cheville_joue_mediale.L` | à mesurer | intrinsèque | non | — | inchangé |
| 52 | 0.5603 | C3_cheville | R | eversion | `FR2_sq_cheville_joue_st_avant.R / FR2_sq_cheville_joue_mediale.R` | à mesurer | intrinsèque | non | — | inchangé |
| 53 | 0.5847 | B5_main | L | auriculaire_ipp_extension | `FR2_sq_main_auriculaire_ipd_axe.L / FR2_sq_main_annulaire_ipp_axe.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 54 | 0.5847 | B5_main | R | auriculaire_ipp_extension | `FR2_sq_main_auriculaire_ipd_axe.R / FR2_sq_main_annulaire_ipp_axe.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 55 | 0.585 | B5_main | L | auriculaire_mcp_extension | `FR2_sq_main_auriculaire_ipd_axe.L / FR2_sq_main_annulaire_ipp_axe.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 56 | 0.585 | B5_main | R | auriculaire_mcp_extension | `FR2_sq_main_auriculaire_ipd_axe.R / FR2_sq_main_annulaire_ipp_axe.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 57 | 0.5859 | B5_main | L | annulaire_mcp_extension | `FR2_sq_main_annulaire_ipp_axe.L / FR2_sq_main_auriculaire_ipd_axe.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 58 | 0.5859 | B5_main | R | annulaire_mcp_extension | `FR2_sq_main_annulaire_ipp_axe.R / FR2_sq_main_auriculaire_ipd_axe.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 59 | 0.6 | B5_main | L | index_ipp_extension | `FR2_sq_main_index_ipd_joue_c.L / FR2_sq_main_majeur_ipd_axe.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 60 | 0.6 | B5_main | L | majeur_ipp_extension | `FR2_sq_main_majeur_ipd_axe.L / FR2_sq_main_index_ipd_joue_c.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 61 | 0.6 | B5_main | R | index_ipp_extension | `FR2_sq_main_index_ipd_joue_c.R / FR2_sq_main_majeur_ipd_axe.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 62 | 0.6 | B5_main | R | majeur_ipp_extension | `FR2_sq_main_majeur_ipd_axe.R / FR2_sq_main_index_ipd_joue_c.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 63 | 0.6009 | B5_main | L | annulaire_ipp_extension | `FR2_sq_main_annulaire_ipd_axe.L / FR2_sq_main_majeur_ipd_pont.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 64 | 0.6009 | B5_main | R | annulaire_ipp_extension | `FR2_sq_main_annulaire_ipd_axe.R / FR2_sq_main_majeur_ipd_pont.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 65 | 0.7158 | C1_hanche | L | abduction | `D13_thigh.L / FR2_sq_main_majeur_bout.L` | à mesurer | conditionnelle : B2.L (abduction 7.0°), A1, B3.L, B4.L, B5.L | oui (D13_thigh.L) | **sous ± 1.59** | articulation 0.3441 → 0.7158 (main) ; segment 0.3441 → 0.7158 (main) |
| 66 | 0.7158 | C1_hanche | R | abduction | `D13_thigh.R / FR2_sq_main_majeur_bout.R` | à mesurer | conditionnelle : B2.R (abduction 7.0°), A1, B3.R, B4.R, B5.R | oui (D13_thigh.R) | **sous ± 1.59** | articulation 0.3441 → 0.7158 (main) ; segment 0.3441 → 0.7158 (main) |
| 67 | 0.8116 | A1_lombaire | centre | inclinaison_droite | `FR2_sq_main_index_ipd_bec_flexion.R / D13_thigh.R` | locale | conditionnelle : B2.R (abduction 13.0°), B3.R, B4.R, B5.R, C1.R | oui (D13_thigh.R) | **sous ± 1.59** | hors avant / après |
| 68 | 0.8116 | A1_lombaire | centre | inclinaison_gauche | `FR2_sq_main_index_ipd_bec_flexion.L / D13_thigh.L` | locale | conditionnelle : B2.L (abduction 13.0°), B3.L, B4.L, B5.L, C1.L | oui (D13_thigh.L) | **sous ± 1.59** | hors avant / après |
| 69 | 0.85 | B5_main | L | annulaire_ipp_flexion | `FR2_sq_main_annulaire_ipp_tenon.L / FR2_sq_main_auriculaire_ipd_axe.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 70 | 0.85 | B5_main | L | auriculaire_ipd_extension | `FR2_sq_main_auriculaire_ipd_tenon.L / FR2_sq_main_annulaire_ipp_axe.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 71 | 0.85 | B5_main | L | auriculaire_ipd_flexion | `FR2_sq_main_auriculaire_ipd_tenon.L / FR2_sq_main_annulaire_ipp_axe.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 72 | 0.85 | B5_main | L | index_ipp_flexion | `FR2_sq_main_index_ipp_tenon.L / FR2_sq_main_majeur_ipp_axe.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 73 | 0.85 | B5_main | L | majeur_ipp_flexion | `FR2_sq_main_majeur_ipp_tenon.L / FR2_sq_main_index_ipp_axe.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 74 | 0.85 | B5_main | R | annulaire_ipp_flexion | `FR2_sq_main_annulaire_ipp_tenon.R / FR2_sq_main_auriculaire_ipd_axe.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 75 | 0.85 | B5_main | R | auriculaire_ipd_extension | `FR2_sq_main_auriculaire_ipd_tenon.R / FR2_sq_main_annulaire_ipp_axe.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 76 | 0.85 | B5_main | R | auriculaire_ipd_flexion | `FR2_sq_main_auriculaire_ipd_tenon.R / FR2_sq_main_annulaire_ipp_axe.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 77 | 0.85 | B5_main | R | index_ipp_flexion | `FR2_sq_main_index_ipp_tenon.R / FR2_sq_main_majeur_ipp_axe.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 78 | 0.85 | B5_main | R | majeur_ipp_flexion | `FR2_sq_main_majeur_ipp_tenon.R / FR2_sq_main_index_ipp_axe.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 79 | 0.8878 | B5_main | L | index_ipd_extension | `FR2_sq_main_index_ipd_tenon.L / FR2_sq_main_majeur_ipd_axe.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 80 | 0.8878 | B5_main | L | majeur_ipd_extension | `FR2_sq_main_majeur_ipd_tenon.L / FR2_sq_main_index_ipd_axe.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 81 | 0.8878 | B5_main | R | index_ipd_extension | `FR2_sq_main_index_ipd_tenon.R / FR2_sq_main_majeur_ipd_axe.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 82 | 0.8878 | B5_main | R | majeur_ipd_extension | `FR2_sq_main_majeur_ipd_tenon.R / FR2_sq_main_index_ipd_axe.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 83 | 0.8881 | B5_main | L | index_ipd_flexion | `FR2_sq_main_index_ipd_tenon.L / FR2_sq_main_majeur_ipd_axe.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 84 | 0.8881 | B5_main | L | majeur_ipd_flexion | `FR2_sq_main_majeur_ipd_tenon.L / FR2_sq_main_index_ipd_axe.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 85 | 0.8881 | B5_main | R | index_ipd_flexion | `FR2_sq_main_index_ipd_tenon.R / FR2_sq_main_majeur_ipd_axe.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 86 | 0.8881 | B5_main | R | majeur_ipd_flexion | `FR2_sq_main_majeur_ipd_tenon.R / FR2_sq_main_index_ipd_axe.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 87 | 0.9 | B5_main | L | annulaire_ipd_extension | `FR2_sq_main_annulaire_ipd_tenon.L / FR2_sq_main_majeur_ipd_pont.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 88 | 0.9 | B5_main | L | annulaire_ipd_flexion | `FR2_sq_main_annulaire_ipd_tenon.L / FR2_sq_main_majeur_ipd_pont.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 89 | 0.9 | B5_main | R | annulaire_ipd_extension | `FR2_sq_main_annulaire_ipd_tenon.R / FR2_sq_main_majeur_ipd_pont.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 90 | 0.9 | B5_main | R | annulaire_ipd_flexion | `FR2_sq_main_annulaire_ipd_tenon.R / FR2_sq_main_majeur_ipd_pont.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 91 | 0.9076 | B5_main | L | pouce_mcp_extension | `FR2_sq_main_pouce_p1.L / FR2_sq_main_pouce_mc.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 92 | 0.9076 | B5_main | R | pouce_mcp_extension | `FR2_sq_main_pouce_p1.R / FR2_sq_main_pouce_mc.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 93 | 0.9078 | B5_main | L | pouce_ip_extension | `FR2_sq_main_pouce_p2.L / FR2_sq_main_pouce_p1.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 94 | 0.9078 | B5_main | R | pouce_ip_extension | `FR2_sq_main_pouce_p2.R / FR2_sq_main_pouce_p1.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 95 | 0.9081 | B5_main | L | annulaire_ipd_extension | `FR2_sq_main_annulaire_p3.L / FR2_sq_main_annulaire_p2.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 96 | 0.9081 | B5_main | L | auriculaire_ipd_extension | `FR2_sq_main_auriculaire_p3.L / FR2_sq_main_auriculaire_p2.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 97 | 0.9081 | B5_main | L | index_ipd_extension | `FR2_sq_main_index_p3.L / FR2_sq_main_index_p2.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 98 | 0.9081 | B5_main | L | majeur_ipd_extension | `FR2_sq_main_majeur_p3.L / FR2_sq_main_majeur_p2.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 99 | 0.9081 | B5_main | R | annulaire_ipd_extension | `FR2_sq_main_annulaire_p3.R / FR2_sq_main_annulaire_p2.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 100 | 0.9081 | B5_main | R | auriculaire_ipd_extension | `FR2_sq_main_auriculaire_p3.R / FR2_sq_main_auriculaire_p2.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 101 | 0.9081 | B5_main | R | index_ipd_extension | `FR2_sq_main_index_p3.R / FR2_sq_main_index_p2.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 102 | 0.9081 | B5_main | R | majeur_ipd_extension | `FR2_sq_main_majeur_p3.R / FR2_sq_main_majeur_p2.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 103 | 0.9882 | B5_main | L | index_mcp_flexion | `FR2_sq_main_index_bout.L / D13_thigh.L` | à mesurer | conditionnelle : A1, B2.L, B3.L, B4.L, C1.L | oui (D13_thigh.L) | **sous ± 1.59** | non mesuré |
| 104 | 0.9882 | B5_main | R | index_mcp_flexion | `FR2_sq_main_index_bout.R / D13_thigh.R` | à mesurer | conditionnelle : A1, B2.R, B3.R, B4.R, C1.R | oui (D13_thigh.R) | **sous ± 1.59** | non mesuré |
| 105 | 0.9904 | B5_main | L | auriculaire_ipp_flexion | `FR2_sq_main_auriculaire_ipp_tenon.L / FR2_sq_main_annulaire_ipp_pont.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 106 | 0.9904 | B5_main | R | auriculaire_ipp_flexion | `FR2_sq_main_auriculaire_ipp_tenon.R / FR2_sq_main_annulaire_ipp_pont.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 107 | 1.1049 | C1_hanche | L | adduction | `FR2_sq_hanche_coque_fond.L / D13_hips` | à mesurer | intrinsèque | oui (D13_hips) | **sous ± 1.59** | inchangé |
| 108 | 1.1049 | C1_hanche | R | adduction | `FR2_sq_hanche_coque_fond.R / D13_hips` | à mesurer | intrinsèque | oui (D13_hips) | **sous ± 1.59** | inchangé |
| 109 | 1.1068 | C1_hanche | L | rotation_externe | `FR2_sq_hanche_coque_bande.L / D13_hips` | à mesurer | intrinsèque | oui (D13_hips) | **sous ± 1.59** | inchangé |
| 110 | 1.1068 | C1_hanche | R | rotation_externe | `FR2_sq_hanche_coque_bande.R / D13_hips` | à mesurer | intrinsèque | oui (D13_hips) | **sous ± 1.59** | inchangé |
| 111 | 1.1072 | C1_hanche | L | rotation_interne | `FR2_sq_hanche_coque_bande.L / D13_hips` | à mesurer | intrinsèque | oui (D13_hips) | **sous ± 1.59** | inchangé |
| 112 | 1.1072 | C1_hanche | R | rotation_interne | `FR2_sq_hanche_coque_bande.R / D13_hips` | à mesurer | intrinsèque | oui (D13_hips) | **sous ± 1.59** | inchangé |
| 113 | 1.1375 | C2_genou | L | flexion | `D13_shin.L / D13_thigh.L` | à mesurer | intrinsèque | oui (D13_shin.L, D13_thigh.L) | — | inchangé |
| 114 | 1.1375 | C2_genou | R | flexion | `D13_shin.R / D13_thigh.R` | à mesurer | intrinsèque | oui (D13_shin.R, D13_thigh.R) | — | inchangé |
| 115 | 1.1552 | B5_main | L | auriculaire_mcp_flexion | `FR2_sq_main_auriculaire_mcp_tenon.L / FR2_sq_main_annulaire_mcp_tenon.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 116 | 1.1552 | B5_main | R | auriculaire_mcp_flexion | `FR2_sq_main_auriculaire_mcp_tenon.R / FR2_sq_main_annulaire_mcp_tenon.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 117 | 1.277 | C1_hanche | L | extension | `FR2_sq_hanche_coque_fond.L / D13_hips` | à mesurer | intrinsèque | oui (D13_hips) | **sous ± 1.59** | inchangé |
| 118 | 1.277 | C1_hanche | L | flexion | `FR2_sq_hanche_coque_fond.L / D13_hips` | à mesurer | intrinsèque | oui (D13_hips) | **sous ± 1.59** | inchangé |
| 119 | 1.277 | C1_hanche | R | extension | `FR2_sq_hanche_coque_fond.R / D13_hips` | à mesurer | intrinsèque | oui (D13_hips) | **sous ± 1.59** | inchangé |
| 120 | 1.277 | C1_hanche | R | flexion | `FR2_sq_hanche_coque_fond.R / D13_hips` | à mesurer | intrinsèque | oui (D13_hips) | **sous ± 1.59** | inchangé |
| 121 | 1.4229 | B2_epaule | L | abduction+rotation_externe | `D13_forearm.L / D13_head` | locale | conditionnelle : B3.L (90°), A4 | oui (D13_forearm.L, D13_head) | — | hors avant / après |
| 122 | 1.4229 | B2_epaule | R | abduction+rotation_externe | `D13_forearm.R / D13_head` | locale | conditionnelle : B3.R (90°), A4 | oui (D13_forearm.R, D13_head) | — | hors avant / après |
| 123 | 1.7372 | B2_epaule | R | flexion+rotation_interne | `D13_forearm.R / D13_head` | locale | conditionnelle : B3.R (90°), A4 | oui (D13_forearm.R, D13_head) | — | hors avant / après |
| 124 | 2.1437 | B2_epaule | L | flexion+rotation_interne | `D13_forearm.L / D13_head` | locale | conditionnelle : B3.L (90°), A4 | oui (D13_forearm.L, D13_head) | — | hors avant / après |
| 125 | 2.2287 | B5_main | L | pouce_ip_extension | `FR2_sq_main_pouce_ip_bec_extension.L / FR2_sq_main_pouce_mcp_joue_r.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 126 | 2.2287 | B5_main | R | pouce_ip_extension | `FR2_sq_main_pouce_ip_bec_extension.R / FR2_sq_main_pouce_mcp_joue_r.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 127 | 2.2297 | B5_main | L | pouce_ip_flexion | `FR2_sq_main_pouce_ip_bec_flexion.L / FR2_sq_main_pouce_mcp_joue_c.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 128 | 2.2297 | B5_main | R | pouce_ip_flexion | `FR2_sq_main_pouce_ip_bec_flexion.R / FR2_sq_main_pouce_mcp_joue_c.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 129 | 2.679 | B2_epaule | L | extension | `D13_upper_arm.L / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_upper_arm.L) | — | hors avant / après |
| 130 | 2.679 | B2_epaule | R | extension | `D13_upper_arm.R / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_upper_arm.R) | — | hors avant / après |
| 131 | 2.6793 | C1_hanche | L | adduction | `D13_shin.L / D13_shin.R` | à mesurer | conditionnelle : C1.R, C2.L, C2.R | oui (D13_shin.L, D13_shin.R) | dépend (± 1.59) | inchangé |
| 132 | 2.6793 | C1_hanche | R | adduction | `D13_shin.R / D13_shin.L` | à mesurer | conditionnelle : C1.L, C2.L, C2.R | oui (D13_shin.L, D13_shin.R) | dépend (± 1.59) | inchangé |
| 133 | 2.7102 | B2_epaule | L | abduction | `D13_upper_arm.L / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_upper_arm.L) | — | hors avant / après |
| 134 | 2.7102 | B2_epaule | L | abduction+rotation_externe | `D13_upper_arm.L / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_upper_arm.L) | — | hors avant / après |
| 135 | 2.7102 | B2_epaule | L | flexion | `D13_upper_arm.L / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_upper_arm.L) | — | hors avant / après |
| 136 | 2.7102 | B2_epaule | L | flexion+rotation_interne | `D13_upper_arm.L / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_upper_arm.L) | — | hors avant / après |
| 137 | 2.7102 | B2_epaule | R | abduction | `D13_upper_arm.R / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_upper_arm.R) | — | hors avant / après |
| 138 | 2.7102 | B2_epaule | R | abduction+rotation_externe | `D13_upper_arm.R / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_upper_arm.R) | — | hors avant / après |
| 139 | 2.7102 | B2_epaule | R | flexion | `D13_upper_arm.R / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_upper_arm.R) | — | hors avant / après |
| 140 | 2.7102 | B2_epaule | R | flexion+rotation_interne | `D13_upper_arm.R / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_upper_arm.R) | — | hors avant / après |
| 141 | 2.7332 | A4_cou | centre | extension | `D13_head / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_head) | — | hors avant / après |
| 142 | 2.8419 | A4_cou | centre | extension+rotation_gauche | `D13_head / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_head) | — | hors avant / après |
| 143 | 3.0962 | B2_epaule | L | rotation_externe | `D13_upper_arm.L / D13_clavicle.L` | locale | intrinsèque | oui (D13_clavicle.L, D13_upper_arm.L) | — | hors avant / après |
| 144 | 3.0962 | B2_epaule | R | rotation_externe | `D13_upper_arm.R / D13_clavicle.R` | locale | intrinsèque | oui (D13_clavicle.R, D13_upper_arm.R) | — | hors avant / après |
| 145 | 3.0967 | B2_epaule | L | rotation_interne | `D13_upper_arm.L / D13_clavicle.L` | locale | intrinsèque | oui (D13_clavicle.L, D13_upper_arm.L) | — | hors avant / après |
| 146 | 3.0967 | B2_epaule | R | rotation_interne | `D13_upper_arm.R / D13_clavicle.R` | locale | intrinsèque | oui (D13_clavicle.R, D13_upper_arm.R) | — | hors avant / après |
| 147 | 3.1152 | B5_main | L | pouce_mcp_flexion | `FR2_sq_main_pouce_mcp_bec_flexion.L / FR2_sq_main_pouce_cmc_axe.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 148 | 3.1152 | B5_main | R | pouce_mcp_flexion | `FR2_sq_main_pouce_mcp_bec_flexion.R / FR2_sq_main_pouce_cmc_axe.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 149 | 3.3133 | B5_main | L | pouce_mcp_extension | `FR2_sq_main_pouce_mcp_bec_extension.L / FR2_sq_main_pouce_cmc_bras.L` | à mesurer | intrinsèque | non | — | non mesuré |
| 150 | 3.3133 | B5_main | R | pouce_mcp_extension | `FR2_sq_main_pouce_mcp_bec_extension.R / FR2_sq_main_pouce_cmc_bras.R` | à mesurer | intrinsèque | non | — | non mesuré |
| 151 | 3.3835 | A1_lombaire | centre | extension+rotation_gauche | `FR2_sq_main_auriculaire_mcp_joue_c.L / D13_thigh.L` | locale | conditionnelle : B2.L, B3.L, B4.L, C1.L | oui (D13_thigh.L) | dépend (± 1.59) | hors avant / après |
| 152 | 3.5852 | A1_lombaire | centre | inclinaison_droite | `D13_forearm.R / FR2_sq_hanche_rotule.R` | locale | conditionnelle : B2.R (abduction 13.0°), B3.R | oui (D13_forearm.R) | — | hors avant / après |
| 153 | 3.5852 | A1_lombaire | centre | inclinaison_gauche | `D13_forearm.L / FR2_sq_hanche_rotule.L` | locale | conditionnelle : B2.L (abduction 13.0°), B3.L | oui (D13_forearm.L) | — | hors avant / après |
| 154 | 4.1554 | A1_lombaire | centre | extension+rotation_gauche | `FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_butee_extension.L` | locale | conditionnelle : B2.L, B3.L, B4.L | non | — | hors avant / après |
| 155 | 4.2869 | C3_cheville | L | flexion_plantaire | `FR2_sq_cheville_bec_plantaire.L / D13_shin.L` | à mesurer | intrinsèque | oui (D13_shin.L) | — | inchangé |
| 156 | 4.2869 | C3_cheville | R | flexion_plantaire | `FR2_sq_cheville_bec_plantaire.R / D13_shin.R` | à mesurer | intrinsèque | oui (D13_shin.R) | — | inchangé |
| 157 | 4.3479 | C3_cheville | L | flexion_dorsale | `FR2_sq_cheville_bec_dorsal.L / D13_shin.L` | à mesurer | intrinsèque | oui (D13_shin.L) | — | inchangé |
| 158 | 4.3479 | C3_cheville | R | flexion_dorsale | `FR2_sq_cheville_bec_dorsal.R / D13_shin.R` | à mesurer | intrinsèque | oui (D13_shin.R) | — | inchangé |
| 159 | 4.452 | B2_epaule | L | extension | `D13_upper_arm.L / D13_clavicle.L` | locale | intrinsèque | oui (D13_clavicle.L, D13_upper_arm.L) | — | hors avant / après |
| 160 | 4.452 | B2_epaule | R | extension | `D13_upper_arm.R / D13_clavicle.R` | locale | intrinsèque | oui (D13_clavicle.R, D13_upper_arm.R) | — | hors avant / après |
| 161 | 4.4539 | B2_epaule | L | flexion | `D13_upper_arm.L / D13_clavicle.L` | locale | intrinsèque | oui (D13_clavicle.L, D13_upper_arm.L) | — | hors avant / après |
| 162 | 4.4539 | B2_epaule | R | flexion | `D13_upper_arm.R / D13_clavicle.R` | locale | intrinsèque | oui (D13_clavicle.R, D13_upper_arm.R) | — | hors avant / après |
| 163 | 4.5497 | B2_epaule | L | abduction | `D13_upper_arm.L / D13_clavicle.L` | locale | intrinsèque | oui (D13_clavicle.L, D13_upper_arm.L) | — | hors avant / après |
| 164 | 4.5497 | B2_epaule | L | abduction+rotation_externe | `D13_upper_arm.L / D13_clavicle.L` | locale | intrinsèque | oui (D13_clavicle.L, D13_upper_arm.L) | — | hors avant / après |
| 165 | 4.5497 | B2_epaule | L | flexion+rotation_interne | `D13_upper_arm.L / D13_clavicle.L` | locale | intrinsèque | oui (D13_clavicle.L, D13_upper_arm.L) | — | hors avant / après |
| 166 | 4.5497 | B2_epaule | R | abduction | `D13_upper_arm.R / D13_clavicle.R` | locale | intrinsèque | oui (D13_clavicle.R, D13_upper_arm.R) | — | hors avant / après |
| 167 | 4.5497 | B2_epaule | R | abduction+rotation_externe | `D13_upper_arm.R / D13_clavicle.R` | locale | intrinsèque | oui (D13_clavicle.R, D13_upper_arm.R) | — | hors avant / après |
| 168 | 4.5497 | B2_epaule | R | flexion+rotation_interne | `D13_upper_arm.R / D13_clavicle.R` | locale | intrinsèque | oui (D13_clavicle.R, D13_upper_arm.R) | — | hors avant / après |
| 169 | 4.6003 | B3_coude | L | flexion | `D13_forearm.L / D13_chest` | locale | conditionnelle : B2.L | oui (D13_chest, D13_forearm.L) | — | hors avant / après |
| 170 | 4.6003 | B3_coude | L | flexion+pronation | `D13_forearm.L / D13_chest` | locale | conditionnelle : B2.L | oui (D13_chest, D13_forearm.L) | — | hors avant / après |
| 171 | 4.6003 | B3_coude | R | flexion | `D13_forearm.R / D13_chest` | locale | conditionnelle : B2.R | oui (D13_chest, D13_forearm.R) | — | hors avant / après |
| 172 | 4.6003 | B3_coude | R | flexion+pronation | `D13_forearm.R / D13_chest` | locale | conditionnelle : B2.R | oui (D13_chest, D13_forearm.R) | — | hors avant / après |
| 173 | 4.7476 | A4_cou | centre | inclinaison_droite | `D13_head / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_head) | — | hors avant / après |
| 174 | 4.7476 | A4_cou | centre | inclinaison_gauche | `D13_head / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_head) | — | hors avant / après |
| 175 | 5.0012 | A1_lombaire | centre | flexion+rotation_gauche | `D13_forearm.R / FR2_sq_hanche_butee_flexion.R` | locale | conditionnelle : B2.R, B3.R | oui (D13_forearm.R) | — | hors avant / après |
| 176 | 5.0494 | A1_lombaire | centre | rotation_droite | `FR2_sq_poignet_secteur_butee.L / FR2_sq_hanche_butee_flexion.L` | locale | conditionnelle : B2.L, B3.L | non | — | hors avant / après |
| 177 | 5.0494 | A1_lombaire | centre | rotation_gauche | `FR2_sq_poignet_secteur_butee.R / FR2_sq_hanche_butee_flexion.R` | locale | conditionnelle : B2.R, B3.R | non | — | hors avant / après |
| 178 | 5.2863 | A1_lombaire | centre | extension | `FR2_sq_poignet_fond.L / FR2_sq_hanche_coque_haut.L` | locale | conditionnelle : B2.L, B3.L, B4.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 179 | 5.3551 | B3_coude | L | flexion | `FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L` | locale | conditionnelle : A1, B2.L, B4.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 180 | 5.3551 | B3_coude | R | flexion | `FR2_sq_poignet_butee_flexion.R / FR2_sq_hanche_coque_bande.R` | locale | conditionnelle : A1, B2.R, B4.R, C1.R | non | dépend (± 1.59) | hors avant / après |
| 181 | 5.4296 | A1_lombaire | centre | rotation_droite | `FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L` | locale | conditionnelle : B2.L, B3.L, B4.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 182 | 5.4296 | A1_lombaire | centre | rotation_gauche | `FR2_sq_poignet_butee_flexion.R / FR2_sq_hanche_coque_bande.R` | locale | conditionnelle : B2.R, B3.R, B4.R, C1.R | non | dépend (± 1.59) | hors avant / après |
| 183 | 5.4514 | A1_lombaire | centre | flexion | `FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L` | locale | conditionnelle : B2.L, B3.L, B4.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 184 | 5.4514 | A1_lombaire | centre | flexion+rotation_gauche | `FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L` | locale | conditionnelle : B2.L, B3.L, B4.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 185 | 5.4514 | B2_epaule | L | abduction | `FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L` | locale | conditionnelle : A1, B3.L, B4.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 186 | 5.4514 | B2_epaule | L | extension | `FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L` | locale | conditionnelle : A1, B3.L, B4.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 187 | 5.4514 | B2_epaule | L | flexion | `FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L` | locale | conditionnelle : A1, B3.L, B4.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 188 | 5.4514 | B2_epaule | R | abduction | `FR2_sq_poignet_butee_flexion.R / FR2_sq_hanche_coque_bande.R` | locale | conditionnelle : A1, B3.R, B4.R, C1.R | non | dépend (± 1.59) | hors avant / après |
| 189 | 5.4514 | B2_epaule | R | extension | `FR2_sq_poignet_butee_flexion.R / FR2_sq_hanche_coque_bande.R` | locale | conditionnelle : A1, B3.R, B4.R, C1.R | non | dépend (± 1.59) | hors avant / après |
| 190 | 5.4514 | B2_epaule | R | flexion | `FR2_sq_poignet_butee_flexion.R / FR2_sq_hanche_coque_bande.R` | locale | conditionnelle : A1, B3.R, B4.R, C1.R | non | dépend (± 1.59) | hors avant / après |
| 191 | 5.4514 | B3_coude | L | flexion+pronation | `FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L` | locale | conditionnelle : B4.L (pronation 81.938°), A1, B2.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 192 | 5.4514 | B3_coude | L | hyperextension | `FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_coque_bande.L` | locale | conditionnelle : A1, B2.L, B4.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 193 | 5.4514 | B3_coude | R | flexion+pronation | `FR2_sq_poignet_butee_flexion.R / FR2_sq_hanche_coque_bande.R` | locale | conditionnelle : B4.R (pronation 81.938°), A1, B2.R, C1.R | non | dépend (± 1.59) | hors avant / après |
| 194 | 5.4514 | B3_coude | R | hyperextension | `FR2_sq_poignet_butee_flexion.R / FR2_sq_hanche_coque_bande.R` | locale | conditionnelle : A1, B2.R, B4.R, C1.R | non | dépend (± 1.59) | hors avant / après |
| 195 | 5.9136 | A1_lombaire | centre | extension | `FR2_sq_poignet_fond.L / FR2_sq_hanche_butee_flexion.L` | locale | conditionnelle : B2.L, B3.L, B4.L | non | — | hors avant / après |
| 196 | 6.0864 | A1_lombaire | centre | flexion | `FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_rotule.L` | locale | conditionnelle : B2.L, B3.L, B4.L | non | — | hors avant / après |
| 197 | 6.0864 | B3_coude | L | hyperextension | `FR2_sq_poignet_butee_flexion.L / FR2_sq_hanche_rotule.L` | locale | conditionnelle : A1, B2.L, B4.L | non | — | hors avant / après |
| 198 | 6.0864 | B3_coude | R | hyperextension | `FR2_sq_poignet_butee_flexion.R / FR2_sq_hanche_rotule.R` | locale | conditionnelle : A1, B2.R, B4.R | non | — | hors avant / après |
| 199 | 6.5667 | A4_cou | centre | rotation_droite | `D13_head / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_head) | — | hors avant / après |
| 200 | 6.5667 | A4_cou | centre | rotation_gauche | `D13_head / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_head) | — | hors avant / après |
| 201 | 6.5752 | B3_coude | L | flexion | `FR2_sq_main_pouce_bout.L / FR2_sq_cou_r1_couronne` | locale | conditionnelle : A4, B2.L, B4.L, B5.L | non | — | hors avant / après |
| 202 | 6.5752 | B3_coude | R | flexion | `FR2_sq_main_pouce_bout.R / FR2_sq_cou_r1_couronne` | locale | conditionnelle : A4, B2.R, B4.R, B5.R | non | — | hors avant / après |
| 203 | 6.7248 | C1_hanche | L | rotation_interne | `D13_thigh.L / FR2_sq_main_majeur_mcp_joue_c.L` | à mesurer | conditionnelle : A1, B2.L, B3.L, B4.L | oui (D13_thigh.L) | dépend (± 1.59) | segment 3.3893 → 6.7248 (main) |
| 204 | 6.7248 | C1_hanche | R | rotation_interne | `D13_thigh.R / FR2_sq_main_majeur_mcp_joue_c.R` | à mesurer | conditionnelle : A1, B2.R, B3.R, B4.R | oui (D13_thigh.R) | dépend (± 1.59) | segment 3.3893 → 6.7248 (main) |
| 205 | 6.7491 | A4_cou | centre | flexion | `D13_head / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_head) | — | hors avant / après |
| 206 | 6.7491 | A4_cou | centre | flexion+rotation_gauche | `D13_head / D13_chest` | locale | intrinsèque | oui (D13_chest, D13_head) | — | hors avant / après |
| 207 | 6.7715 | C1_hanche | L | rotation_externe | `D13_thigh.L / FR2_sq_main_pouce_cmc_axe.L` | à mesurer | conditionnelle : A1, B2.L, B3.L, B4.L | oui (D13_thigh.L) | dépend (± 1.59) | segment 4.9989 → 6.7715 (main) |
| 208 | 6.7715 | C1_hanche | R | rotation_externe | `D13_thigh.R / FR2_sq_main_pouce_cmc_axe.R` | à mesurer | conditionnelle : A1, B2.R, B3.R, B4.R | oui (D13_thigh.R) | dépend (± 1.59) | segment 4.9989 → 6.7715 (main) |
| 209 | 7.4013 | B2_epaule | L | abduction | `D13_upper_arm.L / D13_head` | locale | conditionnelle : A4 | oui (D13_head, D13_upper_arm.L) | — | hors avant / après |
| 210 | 7.4013 | B2_epaule | R | abduction | `D13_upper_arm.R / D13_head` | locale | conditionnelle : A4 | oui (D13_head, D13_upper_arm.R) | — | hors avant / après |
| 211 | 7.5415 | C2_genou | L | extension | `FR2_sq_genou_bec.L / D13_thigh.L` | à mesurer | intrinsèque | oui (D13_thigh.L) | — | inchangé |
| 212 | 7.5415 | C2_genou | R | extension | `FR2_sq_genou_bec.R / D13_thigh.R` | à mesurer | intrinsèque | oui (D13_thigh.R) | — | inchangé |
| 213 | 7.6836 | C1_hanche | L | flexion | `D13_thigh.L / D13_forearm.L` | à mesurer | conditionnelle : A1, B2.L, B3.L | oui (D13_forearm.L, D13_thigh.L) | dépend (± 1.59) | inchangé |
| 214 | 7.6836 | C1_hanche | R | flexion | `D13_thigh.R / D13_forearm.R` | à mesurer | conditionnelle : A1, B2.R, B3.R | oui (D13_forearm.R, D13_thigh.R) | dépend (± 1.59) | inchangé |
| 215 | 7.7961 | A4_cou | centre | extension | `D13_head / D13_clavicle.L` | locale | intrinsèque | oui (D13_clavicle.L, D13_head) | — | hors avant / après |
| 216 | 7.7974 | B2_epaule | L | rotation_interne | `FR2_sq_main_pouce_ip_joue_r.L / D13_upper_arm.R` | locale | conditionnelle : B3.L (90°), B2.R, B4.L, B5.L | oui (D13_upper_arm.R) | — | hors avant / après |
| 217 | 7.7974 | B2_epaule | R | rotation_interne | `FR2_sq_main_pouce_ip_joue_r.R / D13_upper_arm.L` | locale | conditionnelle : B3.R (90°), B2.L, B4.R, B5.R | oui (D13_upper_arm.L) | — | hors avant / après |
| 218 | 7.9456 | B2_epaule | L | flexion | `D13_upper_arm.L / D13_head` | locale | conditionnelle : A4 | oui (D13_head, D13_upper_arm.L) | — | hors avant / après |
| 219 | 7.9456 | B2_epaule | R | flexion | `D13_upper_arm.R / D13_head` | locale | conditionnelle : A4 | oui (D13_head, D13_upper_arm.R) | — | hors avant / après |
| 220 | 8.0024 | A4_cou | centre | extension+rotation_gauche | `D13_head / D13_clavicle.R` | locale | intrinsèque | oui (D13_clavicle.R, D13_head) | — | hors avant / après |
| 221 | 8.197 | C1_hanche | L | extension | `D13_thigh.L / FR2_sq_main_paume.L` | à mesurer | conditionnelle : A1, B2.L, B3.L, B4.L | oui (D13_thigh.L) | dépend (± 1.59) | segment 2.9279 → 8.197 (main) |
| 222 | 8.197 | C1_hanche | R | extension | `D13_thigh.R / FR2_sq_main_paume.R` | à mesurer | conditionnelle : A1, B2.R, B3.R, B4.R | oui (D13_thigh.R) | dépend (± 1.59) | segment 2.9279 → 8.197 (indéterminée, bornée à 1e-4 cm) |
| 223 | 9.3564 | A4_cou | centre | inclinaison_droite | `D13_head / FR2_sq_epaule_butee_flexion.R` | locale | intrinsèque | oui (D13_head) | — | hors avant / après |
| 224 | 9.3564 | A4_cou | centre | inclinaison_gauche | `D13_head / FR2_sq_epaule_butee_flexion.L` | locale | intrinsèque | oui (D13_head) | — | hors avant / après |
| 225 | 10.6559 | B4_poignet | L | flexion | `FR2_sq_main_pouce_cmc_manchon.L / D13_forearm.L` | locale | conditionnelle : B5.L | oui (D13_forearm.L) | — | hors avant / après |
| 226 | 10.6559 | B4_poignet | R | flexion | `FR2_sq_main_pouce_cmc_manchon.R / D13_forearm.R` | locale | conditionnelle : B5.R | oui (D13_forearm.R) | — | hors avant / après |
| 227 | 10.6574 | B2_epaule | L | abduction+rotation_externe | `FR2_sq_main_pouce_bout.L / FR2_sq_epaule_cuvette_haut_avant.R` | locale | conditionnelle : B3.L (90°), B2.R, B4.L, B5.L | non | — | hors avant / après |
| 228 | 10.6574 | B2_epaule | R | abduction+rotation_externe | `FR2_sq_main_pouce_bout.R / FR2_sq_epaule_cuvette_haut_avant.L` | locale | conditionnelle : B3.R (90°), B2.L, B4.R, B5.R | non | — | hors avant / après |
| 229 | 10.9375 | B4_poignet | L | flexion+inclinaison_cubitale | `FR2_sq_main_pouce_cmc_manchon.L / D13_forearm.L` | locale | conditionnelle : B5.L | oui (D13_forearm.L) | — | hors avant / après |
| 230 | 10.9375 | B4_poignet | R | flexion+inclinaison_cubitale | `FR2_sq_main_pouce_cmc_manchon.R / D13_forearm.R` | locale | conditionnelle : B5.R | oui (D13_forearm.R) | — | hors avant / après |
| 231 | 11.5203 | A4_cou | centre | flexion+rotation_gauche | `D13_head / D13_clavicle.L` | locale | intrinsèque | oui (D13_clavicle.L, D13_head) | — | hors avant / après |
| 232 | 11.6464 | B4_poignet | L | extension+inclinaison_radiale | `FR2_sq_main_paume.L / D13_forearm.L` | locale | intrinsèque | oui (D13_forearm.L) | — | hors avant / après |
| 233 | 11.6464 | B4_poignet | R | extension+inclinaison_radiale | `FR2_sq_main_paume.R / D13_forearm.R` | locale | intrinsèque | oui (D13_forearm.R) | — | hors avant / après |
| 234 | 11.7493 | A4_cou | centre | rotation_droite | `D13_head / FR2_sq_epaule_butee_flexion.L` | locale | intrinsèque | oui (D13_head) | — | hors avant / après |
| 235 | 11.7493 | A4_cou | centre | rotation_gauche | `D13_head / FR2_sq_epaule_butee_flexion.R` | locale | intrinsèque | oui (D13_head) | — | hors avant / après |
| 236 | 11.9425 | A4_cou | centre | flexion | `D13_head / D13_clavicle.L` | locale | intrinsèque | oui (D13_clavicle.L, D13_head) | — | hors avant / après |
| 237 | 12.011 | B3_coude | L | flexion+pronation | `FR2_sq_main_pouce_ip_joue_c.L / FR2_sq_cou_r1_ergot` | locale | conditionnelle : B4.L (pronation 81.938°), A4, B2.L, B5.L | non | — | hors avant / après |
| 238 | 12.011 | B3_coude | R | flexion+pronation | `FR2_sq_main_pouce_ip_joue_c.R / FR2_sq_cou_r1_ergot` | locale | conditionnelle : B4.R (pronation 81.938°), A4, B2.R, B5.R | non | — | hors avant / après |
| 239 | 12.0342 | B4_poignet | L | extension | `FR2_sq_main_paume.L / D13_forearm.L` | locale | intrinsèque | oui (D13_forearm.L) | — | hors avant / après |
| 240 | 12.0342 | B4_poignet | R | extension | `FR2_sq_main_paume.R / D13_forearm.R` | locale | intrinsèque | oui (D13_forearm.R) | — | hors avant / après |
| 241 | 12.2181 | B4_poignet | L | inclinaison_radiale | `FR2_sq_main_pouce_cmc_axe.L / D13_forearm.L` | locale | intrinsèque | oui (D13_forearm.L) | — | hors avant / après |
| 242 | 12.2181 | B4_poignet | R | inclinaison_radiale | `FR2_sq_main_pouce_cmc_axe.R / D13_forearm.R` | locale | intrinsèque | oui (D13_forearm.R) | — | hors avant / après |
| 243 | 12.4238 | B4_poignet | L | inclinaison_cubitale | `FR2_sq_main_paume.L / D13_forearm.L` | locale | intrinsèque | oui (D13_forearm.L) | — | hors avant / après |
| 244 | 12.4238 | B4_poignet | R | inclinaison_cubitale | `FR2_sq_main_paume.R / D13_forearm.R` | locale | intrinsèque | oui (D13_forearm.R) | — | hors avant / après |
| 245 | 12.9985 | C2_genou | L | extension | `D13_shin.L / D13_shin.R` | à mesurer | conditionnelle : C1.L, C1.R, C2.R | oui (D13_shin.L, D13_shin.R) | dépend (± 1.59) | inchangé |
| 246 | 12.9985 | C2_genou | R | extension | `D13_shin.R / D13_shin.L` | à mesurer | conditionnelle : C1.L, C1.R, C2.L | oui (D13_shin.L, D13_shin.R) | dépend (± 1.59) | inchangé |
| 247 | 13.7085 | B4_poignet | L | pronation | `FR2_sq_main_pouce_cmc_axe.L / D13_forearm.L` | locale | intrinsèque | oui (D13_forearm.L) | — | hors avant / après |
| 248 | 13.7085 | B4_poignet | L | supination | `FR2_sq_main_pouce_cmc_axe.L / D13_forearm.L` | locale | intrinsèque | oui (D13_forearm.L) | — | hors avant / après |
| 249 | 13.7085 | B4_poignet | R | pronation | `FR2_sq_main_pouce_cmc_axe.R / D13_forearm.R` | locale | intrinsèque | oui (D13_forearm.R) | — | hors avant / après |
| 250 | 13.7085 | B4_poignet | R | supination | `FR2_sq_main_pouce_cmc_axe.R / D13_forearm.R` | locale | intrinsèque | oui (D13_forearm.R) | — | hors avant / après |
| 251 | 14.4751 | B2_epaule | L | rotation_interne | `D13_forearm.L / FR2_sq_hanche_coque_pole.L` | locale | conditionnelle : B3.L (90°), A1, C1.L | oui (D13_forearm.L) | dépend (± 1.59) | hors avant / après |
| 252 | 14.4751 | B2_epaule | R | rotation_interne | `D13_forearm.R / FR2_sq_hanche_coque_pole.R` | locale | conditionnelle : B3.R (90°), A1, C1.R | oui (D13_forearm.R) | dépend (± 1.59) | hors avant / après |
| 253 | 15.2406 | B2_epaule | L | abduction+rotation_externe | `D13_forearm.L / FR2_sq_hanche_coque_pole.L` | locale | conditionnelle : B3.L (90°), A1, C1.L | oui (D13_forearm.L) | dépend (± 1.59) | hors avant / après |
| 254 | 15.2406 | B2_epaule | L | flexion+rotation_interne | `D13_forearm.L / FR2_sq_hanche_coque_pole.L` | locale | conditionnelle : B3.L (90°), A1, C1.L | oui (D13_forearm.L) | dépend (± 1.59) | hors avant / après |
| 255 | 15.2406 | B2_epaule | L | rotation_externe | `D13_forearm.L / FR2_sq_hanche_coque_pole.L` | locale | conditionnelle : B3.L (90°), A1, C1.L | oui (D13_forearm.L) | dépend (± 1.59) | hors avant / après |
| 256 | 15.2406 | B2_epaule | R | abduction+rotation_externe | `D13_forearm.R / FR2_sq_hanche_coque_pole.R` | locale | conditionnelle : B3.R (90°), A1, C1.R | oui (D13_forearm.R) | dépend (± 1.59) | hors avant / après |
| 257 | 15.2406 | B2_epaule | R | flexion+rotation_interne | `D13_forearm.R / FR2_sq_hanche_coque_pole.R` | locale | conditionnelle : B3.R (90°), A1, C1.R | oui (D13_forearm.R) | dépend (± 1.59) | hors avant / après |
| 258 | 15.2406 | B2_epaule | R | rotation_externe | `D13_forearm.R / FR2_sq_hanche_coque_pole.R` | locale | conditionnelle : B3.R (90°), A1, C1.R | oui (D13_forearm.R) | dépend (± 1.59) | hors avant / après |
| 259 | 16.0758 | B2_epaule | L | flexion+rotation_interne | `FR2_sq_main_pouce_bout.L / FR2_sq_epaule_cuvette_haut_arriere.R` | locale | conditionnelle : B3.L (90°), B2.R, B4.L, B5.L | non | — | hors avant / après |
| 260 | 16.0758 | B2_epaule | R | flexion+rotation_interne | `FR2_sq_main_pouce_bout.R / FR2_sq_epaule_cuvette_haut_arriere.L` | locale | conditionnelle : B3.R (90°), B2.L, B4.R, B5.R | non | — | hors avant / après |
| 261 | 16.4839 | B2_epaule | L | rotation_interne | `D13_upper_arm.L / FR2_sq_cou_r1_bout_gauche` | locale | conditionnelle : A4 | oui (D13_upper_arm.L) | — | hors avant / après |
| 262 | 16.4839 | B2_epaule | R | rotation_interne | `D13_upper_arm.R / FR2_sq_cou_r1_bout_droit` | locale | conditionnelle : A4 | oui (D13_upper_arm.R) | — | hors avant / après |
| 263 | 16.4851 | B2_epaule | L | rotation_externe | `D13_upper_arm.L / FR2_sq_cou_r1_bout_gauche` | locale | conditionnelle : A4 | oui (D13_upper_arm.L) | — | hors avant / après |
| 264 | 16.4851 | B2_epaule | R | rotation_externe | `D13_upper_arm.R / FR2_sq_cou_r1_bout_droit` | locale | conditionnelle : A4 | oui (D13_upper_arm.R) | — | hors avant / après |
| 265 | 16.6846 | A1_lombaire | centre | flexion+rotation_gauche | `D13_chest / FR2_sq_hanche_butee_flexion.R` | locale | intrinsèque | oui (D13_chest) | — | hors avant / après |
| 266 | 17.1148 | A1_lombaire | centre | flexion | `D13_chest / FR2_sq_hanche_butee_flexion.L` | locale | intrinsèque | oui (D13_chest) | — | hors avant / après |
| 267 | 17.2264 | B2_epaule | L | extension | `D13_upper_arm.L / FR2_sq_cou_r1_bout_gauche` | locale | conditionnelle : A4 | oui (D13_upper_arm.L) | — | hors avant / après |
| 268 | 17.2264 | B2_epaule | R | extension | `D13_upper_arm.R / FR2_sq_cou_r1_bout_droit` | locale | conditionnelle : A4 | oui (D13_upper_arm.R) | — | hors avant / après |
| 269 | 17.3168 | A1_lombaire | centre | inclinaison_droite | `D13_chest / FR2_sq_hanche_butee_flexion.R` | locale | intrinsèque | oui (D13_chest) | — | hors avant / après |
| 270 | 17.3168 | A1_lombaire | centre | inclinaison_gauche | `D13_chest / FR2_sq_hanche_butee_flexion.L` | locale | intrinsèque | oui (D13_chest) | — | hors avant / après |
| 271 | 17.3492 | B3_coude | L | hyperextension | `D13_forearm.L / D13_upper_arm.L` | locale | intrinsèque | oui (D13_forearm.L, D13_upper_arm.L) | — | hors avant / après |
| 272 | 17.3492 | B3_coude | R | hyperextension | `D13_forearm.R / D13_upper_arm.R` | locale | intrinsèque | oui (D13_forearm.R, D13_upper_arm.R) | — | hors avant / après |
| 273 | 17.4973 | B4_poignet | L | flexion+inclinaison_cubitale | `FR2_sq_main_auriculaire_ipd_joue_c.L / FR2_sq_hanche_butee_flexion.L` | locale | conditionnelle : B3.L (90°), A1, B2.L, B5.L | non | — | hors avant / après |
| 274 | 17.4973 | B4_poignet | R | flexion+inclinaison_cubitale | `FR2_sq_main_auriculaire_ipd_joue_c.R / FR2_sq_hanche_butee_flexion.R` | locale | conditionnelle : B3.R (90°), A1, B2.R, B5.R | non | — | hors avant / après |
| 275 | 18.1728 | A1_lombaire | centre | inclinaison_droite | `D13_chest / FR2_sq_hanche_coque_pole.R` | locale | conditionnelle : C1.R | oui (D13_chest) | dépend (± 1.59) | hors avant / après |
| 276 | 18.1728 | A1_lombaire | centre | inclinaison_gauche | `D13_chest / FR2_sq_hanche_coque_pole.L` | locale | conditionnelle : C1.L | oui (D13_chest) | dépend (± 1.59) | hors avant / après |
| 277 | 19.0522 | B4_poignet | L | flexion | `FR2_sq_main_pouce_mcp_joue_r.L / FR2_sq_lombaire_r4_couronne` | locale | conditionnelle : B3.L (90°), B2.L, B5.L | non | — | hors avant / après |
| 278 | 19.0522 | B4_poignet | R | flexion | `FR2_sq_main_pouce_mcp_joue_r.R / FR2_sq_lombaire_r4_couronne` | locale | conditionnelle : B3.R (90°), B2.R, B5.R | non | — | hors avant / après |
| 279 | 19.4699 | B2_epaule | L | rotation_externe | `D13_upper_arm.L / D13_upper_arm.R` | locale | conditionnelle : B2.R | oui (D13_upper_arm.L, D13_upper_arm.R) | — | hors avant / après |
| 280 | 19.4699 | B2_epaule | R | rotation_externe | `D13_upper_arm.R / D13_upper_arm.L` | locale | conditionnelle : B2.L | oui (D13_upper_arm.L, D13_upper_arm.R) | — | hors avant / après |
| 281 | 20.2055 | B4_poignet | L | flexion+inclinaison_cubitale | `FR2_sq_main_auriculaire_ipd_joue_c.L / FR2_sq_hanche_coque_haut.L` | locale | conditionnelle : B3.L (90°), A1, B2.L, B5.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 282 | 20.2055 | B4_poignet | R | flexion+inclinaison_cubitale | `FR2_sq_main_auriculaire_ipd_joue_c.R / FR2_sq_hanche_coque_haut.R` | locale | conditionnelle : B3.R (90°), A1, B2.R, B5.R, C1.R | non | dépend (± 1.59) | hors avant / après |
| 283 | 20.4665 | A1_lombaire | centre | extension+rotation_gauche | `D13_chest / D13_hips` | locale | intrinsèque | oui (D13_chest, D13_hips) | — | hors avant / après |
| 284 | 20.5453 | A1_lombaire | centre | flexion+rotation_gauche | `D13_chest / FR2_sq_hanche_coque_haut.R` | locale | conditionnelle : C1.R | oui (D13_chest) | dépend (± 1.59) | hors avant / après |
| 285 | 20.5623 | A1_lombaire | centre | flexion | `D13_chest / FR2_sq_hanche_coque_haut.L` | locale | conditionnelle : C1.L | oui (D13_chest) | dépend (± 1.59) | hors avant / après |
| 286 | 20.7395 | A1_lombaire | centre | extension | `D13_chest / D13_hips` | locale | intrinsèque | oui (D13_chest, D13_hips) | — | hors avant / après |
| 287 | 20.755 | B4_poignet | L | inclinaison_cubitale | `FR2_sq_main_paume.L / FR2_sq_hanche_butee_flexion.L` | locale | conditionnelle : B3.L (90°), A1, B2.L | non | — | hors avant / après |
| 288 | 20.755 | B4_poignet | R | inclinaison_cubitale | `FR2_sq_main_paume.R / FR2_sq_hanche_butee_flexion.R` | locale | conditionnelle : B3.R (90°), A1, B2.R | non | — | hors avant / après |
| 289 | 20.9284 | A1_lombaire | centre | extension+rotation_gauche | `D13_chest / FR2_sq_hanche_coque_pole.R` | locale | conditionnelle : C1.R | oui (D13_chest) | dépend (± 1.59) | hors avant / après |
| 290 | 21.0176 | A1_lombaire | centre | rotation_droite | `D13_chest / FR2_sq_hanche_butee_flexion.L` | locale | intrinsèque | oui (D13_chest) | — | hors avant / après |
| 291 | 21.0176 | A1_lombaire | centre | rotation_gauche | `D13_chest / FR2_sq_hanche_butee_flexion.R` | locale | intrinsèque | oui (D13_chest) | — | hors avant / après |
| 292 | 21.6615 | A1_lombaire | centre | extension | `D13_chest / FR2_sq_hanche_coque_haut.L` | locale | conditionnelle : C1.L | oui (D13_chest) | dépend (± 1.59) | hors avant / après |
| 293 | 21.7996 | B2_epaule | L | abduction | `D13_upper_arm.L / D13_upper_arm.R` | locale | conditionnelle : B2.R | oui (D13_upper_arm.L, D13_upper_arm.R) | — | hors avant / après |
| 294 | 21.7996 | B2_epaule | L | extension | `D13_upper_arm.L / D13_upper_arm.R` | locale | conditionnelle : B2.R | oui (D13_upper_arm.L, D13_upper_arm.R) | — | hors avant / après |
| 295 | 21.7996 | B2_epaule | L | flexion | `D13_upper_arm.L / D13_upper_arm.R` | locale | conditionnelle : B2.R | oui (D13_upper_arm.L, D13_upper_arm.R) | — | hors avant / après |
| 296 | 21.7996 | B2_epaule | R | abduction | `D13_upper_arm.R / D13_upper_arm.L` | locale | conditionnelle : B2.L | oui (D13_upper_arm.L, D13_upper_arm.R) | — | hors avant / après |
| 297 | 21.7996 | B2_epaule | R | extension | `D13_upper_arm.R / D13_upper_arm.L` | locale | conditionnelle : B2.L | oui (D13_upper_arm.L, D13_upper_arm.R) | — | hors avant / après |
| 298 | 21.7996 | B2_epaule | R | flexion | `D13_upper_arm.R / D13_upper_arm.L` | locale | conditionnelle : B2.L | oui (D13_upper_arm.L, D13_upper_arm.R) | — | hors avant / après |
| 299 | 21.9343 | B4_poignet | L | inclinaison_radiale | `FR2_sq_main_pouce_ip_joue_r.L / D13_chest` | locale | conditionnelle : B3.L (90°), B2.L, B5.L | oui (D13_chest) | — | hors avant / après |
| 300 | 21.9343 | B4_poignet | R | inclinaison_radiale | `FR2_sq_main_pouce_ip_joue_r.R / D13_chest` | locale | conditionnelle : B3.R (90°), B2.R, B5.R | oui (D13_chest) | — | hors avant / après |
| 301 | 21.9619 | B4_poignet | L | extension+inclinaison_radiale | `FR2_sq_main_pouce_ip_joue_c.L / D13_chest` | locale | conditionnelle : B3.L (90°), B2.L, B5.L | oui (D13_chest) | — | hors avant / après |
| 302 | 21.9619 | B4_poignet | R | extension+inclinaison_radiale | `FR2_sq_main_pouce_ip_joue_c.R / D13_chest` | locale | conditionnelle : B3.R (90°), B2.R, B5.R | oui (D13_chest) | — | hors avant / après |
| 303 | 22.2124 | B4_poignet | L | extension | `FR2_sq_main_paume.L / FR2_sq_hanche_butee_flexion.L` | locale | conditionnelle : B3.L (90°), A1, B2.L | non | — | hors avant / après |
| 304 | 22.2124 | B4_poignet | R | extension | `FR2_sq_main_paume.R / FR2_sq_hanche_butee_flexion.R` | locale | conditionnelle : B3.R (90°), A1, B2.R | non | — | hors avant / après |
| 305 | 22.4261 | A1_lombaire | centre | rotation_droite | `D13_chest / FR2_sq_hanche_coque_pole.L` | locale | conditionnelle : C1.L | oui (D13_chest) | dépend (± 1.59) | hors avant / après |
| 306 | 22.4261 | A1_lombaire | centre | rotation_gauche | `D13_chest / FR2_sq_hanche_coque_pole.R` | locale | conditionnelle : C1.R | oui (D13_chest) | dépend (± 1.59) | hors avant / après |
| 307 | 22.6443 | B4_poignet | L | pronation | `FR2_sq_main_pouce_cmc_manchon.L / FR2_sq_lombaire_r4_plateau` | locale | conditionnelle : B3.L (90°), B2.L, B5.L | non | — | hors avant / après |
| 308 | 22.6443 | B4_poignet | R | pronation | `FR2_sq_main_pouce_cmc_manchon.R / FR2_sq_lombaire_r4_plateau` | locale | conditionnelle : B3.R (90°), B2.R, B5.R | non | — | hors avant / après |
| 309 | 22.8876 | B4_poignet | L | supination | `FR2_sq_main_paume.L / FR2_sq_hanche_butee_flexion.L` | locale | conditionnelle : B3.L (90°), A1, B2.L | non | — | hors avant / après |
| 310 | 22.8876 | B4_poignet | R | supination | `FR2_sq_main_paume.R / FR2_sq_hanche_butee_flexion.R` | locale | conditionnelle : B3.R (90°), A1, B2.R | non | — | hors avant / après |
| 311 | 23.162 | B4_poignet | L | flexion | `FR2_sq_main_auriculaire_mcp_joue_c.L / FR2_sq_hanche_coque_haut.L` | locale | conditionnelle : B3.L (90°), A1, B2.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 312 | 23.162 | B4_poignet | R | flexion | `FR2_sq_main_auriculaire_mcp_joue_c.R / FR2_sq_hanche_coque_haut.R` | locale | conditionnelle : B3.R (90°), A1, B2.R, C1.R | non | dépend (± 1.59) | hors avant / après |
| 313 | 23.9551 | B4_poignet | L | inclinaison_cubitale | `FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L` | locale | conditionnelle : B3.L (90°), A1, B2.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 314 | 23.9551 | B4_poignet | R | inclinaison_cubitale | `FR2_sq_main_paume.R / FR2_sq_hanche_coque_haut.R` | locale | conditionnelle : B3.R (90°), A1, B2.R, C1.R | non | dépend (± 1.59) | hors avant / après |
| 315 | 25.3991 | B4_poignet | L | extension | `FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L` | locale | conditionnelle : B3.L (90°), A1, B2.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 316 | 25.3991 | B4_poignet | R | extension | `FR2_sq_main_paume.R / FR2_sq_hanche_coque_haut.R` | locale | conditionnelle : B3.R (90°), A1, B2.R, C1.R | non | dépend (± 1.59) | hors avant / après |
| 317 | 26.066 | B4_poignet | L | supination | `FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L` | locale | conditionnelle : B3.L (90°), A1, B2.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 318 | 26.066 | B4_poignet | R | supination | `FR2_sq_main_paume.R / FR2_sq_hanche_coque_haut.R` | locale | conditionnelle : B3.R (90°), A1, B2.R, C1.R | non | dépend (± 1.59) | hors avant / après |
| 319 | 26.1261 | B4_poignet | L | extension+inclinaison_radiale | `FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L` | locale | conditionnelle : B3.L (90°), A1, B2.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 320 | 26.1261 | B4_poignet | L | inclinaison_radiale | `FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L` | locale | conditionnelle : B3.L (90°), A1, B2.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 321 | 26.1261 | B4_poignet | L | pronation | `FR2_sq_main_paume.L / FR2_sq_hanche_coque_haut.L` | locale | conditionnelle : B3.L (90°), A1, B2.L, C1.L | non | dépend (± 1.59) | hors avant / après |
| 322 | 26.1261 | B4_poignet | R | extension+inclinaison_radiale | `FR2_sq_main_paume.R / FR2_sq_hanche_coque_haut.R` | locale | conditionnelle : B3.R (90°), A1, B2.R, C1.R | non | dépend (± 1.59) | hors avant / après |
| 323 | 26.1261 | B4_poignet | R | inclinaison_radiale | `FR2_sq_main_paume.R / FR2_sq_hanche_coque_haut.R` | locale | conditionnelle : B3.R (90°), A1, B2.R, C1.R | non | dépend (± 1.59) | hors avant / après |
| 324 | 26.1261 | B4_poignet | R | pronation | `FR2_sq_main_paume.R / FR2_sq_hanche_coque_haut.R` | locale | conditionnelle : B3.R (90°), A1, B2.R, C1.R | non | dépend (± 1.59) | hors avant / après |
| 325 | 40.6287 | B3_coude | L | hyperextension | `D13_forearm.L / FR2_sq_cou_r1_bout_gauche` | locale | conditionnelle : A4, B2.L | oui (D13_forearm.L) | — | hors avant / après |
| 326 | 40.6287 | B3_coude | R | hyperextension | `D13_forearm.R / FR2_sq_cou_r1_bout_droit` | locale | conditionnelle : A4, B2.R | oui (D13_forearm.R) | — | hors avant / après |
