# FR3DV2-24 — rejeu des quatre artefacts dérogés : tableau complet des écarts

Généré le 2026-12-13 par comparaison feuille à feuille de chaque artefact de `origin/main = 3f0d8a2` avec l'artefact
rejoué (hors `parametres.B5`, l'empreinte ajoutée). Mesures scalaires seulement ; les coordonnées de témoins
(points / normales), les lignes `avant_apres` et les caméras sont comptées, pas listées. Lecture et attribution :
docs/FR3DV2-24-enveloppes.md § 7.11.

### `mesures_a1_a4.json`

- empreinte : `parametres.B5` posée (150 feuilles) ; feuilles hors B5 qui changent : **264** = 84 mesures scalaires + 116 coordonnées de témoins (points / normales) + 40 lignes `avant_apres` (colonne « après » / part de la main) + 24 feuilles de caméras

| chemin | avant | après | écart |
|---|---:|---:|---:|
| `colonne/inclinaison_droite/bras/abduction_necessaire_deg` | 12.12 | 12.19 | +0.0700 |
| `colonne/inclinaison_droite/bras/inclinaison_disponible_bras_pendant_deg` | 12.31 | 12.78 | +0.4700 |
| `colonne/inclinaison_droite/distances_cm/haut_du_corps_bas_du_corps` | 0.667 | 0.5746 | -0.0924 |
| `colonne/inclinaison_gauche/bras/abduction_necessaire_deg` | 12.12 | 12.19 | +0.0700 |
| `colonne/inclinaison_gauche/bras/inclinaison_disponible_bras_pendant_deg` | 12.31 | 12.78 | +0.4700 |
| `colonne/inclinaison_gauche/distances_cm/haut_du_corps_bas_du_corps` | 0.667 | 0.5746 | -0.0924 |
| `colonne/rotation_droite/distances_cm/haut_du_corps_bas_du_corps` | 4.8886 | 5.1989 | +0.3103 |
| `colonne/rotation_droite/paires_les_plus_proches/haut_du_corps_bas_du_corps` | FR2_sq_main_pouce_p2.R / D13_thigh.R | FR2_sq_main_pouce_bout.R / D13_thigh.R |  |
| `colonne/rotation_gauche/distances_cm/haut_du_corps_bas_du_corps` | 4.8886 | 5.1989 | +0.3103 |
| `colonne/rotation_gauche/paires_les_plus_proches/haut_du_corps_bas_du_corps` | FR2_sq_main_pouce_p2.L / D13_thigh.L | FR2_sq_main_pouce_bout.L / D13_thigh.L |  |
| `degagement/A1_lombaire/centre/extension/bras_jambes/cm` | 5.1487 | 5.1991 | +0.0504 |
| `degagement/A1_lombaire/centre/extension/bras_jambes/course/cm/0` | 5.1487 | 5.1991 | +0.0504 |
| `degagement/A1_lombaire/centre/extension/bras_jambes/temoins/0/couverture_axe_deg` | 3.1 | 3.3 | +0.2000 |
| `degagement/A1_lombaire/centre/extension+rotation_gauche/bras_jambes/course/cm/0` | 5.1487 | 5.1991 | +0.0504 |
| `degagement/A1_lombaire/centre/extension+rotation_gauche/bras_jambes/course/cm/1` | 5.4464 | 5.4576 | +0.0112 |
| `degagement/A1_lombaire/centre/flexion/bras_bassin/course/cm/2` | 7.3012 | 7.1752 | -0.1260 |
| `degagement/A1_lombaire/centre/flexion/bras_bassin/course/cm/3` | 7.7622 | 7.7147 | -0.0475 |
| `degagement/A1_lombaire/centre/flexion/bras_bassin/course/cm/4` | 8.8169 | 8.8509 | +0.0340 |
| `degagement/A1_lombaire/centre/flexion/bras_bassin/course/cm/5` | 10.4758 | 10.5617 | +0.0859 |
| `degagement/A1_lombaire/centre/flexion/bras_jambes/cm` | 4.6239 | 5.0583 | +0.4344 |
| `degagement/A1_lombaire/centre/flexion/bras_jambes/course/cm/0` | 5.1487 | 5.1991 | +0.0504 |
| `degagement/A1_lombaire/centre/flexion/bras_jambes/course/cm/1` | 4.6239 | 5.0583 | +0.4344 |
| `degagement/A1_lombaire/centre/flexion/bras_jambes/course/cm/2` | 4.6239 | 5.0583 | +0.4344 |
| `degagement/A1_lombaire/centre/flexion/bras_jambes/course/cm/3` | 4.6458 | 5.187 | +0.5412 |
| `degagement/A1_lombaire/centre/flexion/bras_jambes/course/cm/4` | 6.2036 | 7.0 | +0.7964 |
| `degagement/A1_lombaire/centre/flexion/bras_jambes/course/cm/5` | 8.9492 | 9.6646 | +0.7154 |
| `degagement/A1_lombaire/centre/flexion+rotation_gauche/bras_jambes/cm` | 3.791 | 4.4898 | +0.6988 |
| `degagement/A1_lombaire/centre/flexion+rotation_gauche/bras_jambes/course/cm/0` | 5.1487 | 5.1991 | +0.0504 |
| `degagement/A1_lombaire/centre/flexion+rotation_gauche/bras_jambes/course/cm/1` | 4.2918 | 4.6995 | +0.4077 |
| `degagement/A1_lombaire/centre/flexion+rotation_gauche/bras_jambes/course/cm/2` | 3.8882 | 4.5101 | +0.6219 |
| `degagement/A1_lombaire/centre/flexion+rotation_gauche/bras_jambes/course/cm/3` | 3.791 | 4.4898 | +0.6988 |
| `degagement/A1_lombaire/centre/flexion+rotation_gauche/bras_jambes/course/cm/4` | 3.8755 | 4.6229 | +0.7474 |
| `degagement/A1_lombaire/centre/flexion+rotation_gauche/bras_jambes/course/cm/5` | 4.4838 | 5.3081 | +0.8243 |
| `degagement/A1_lombaire/centre/flexion+rotation_gauche/bras_jambes/course/cm/6` | 6.0766 | 6.6697 | +0.5931 |
| `degagement/A1_lombaire/centre/flexion+rotation_gauche/bras_jambes/temoins/1/couverture_axe_deg` | 26.9 | 28.2 | +1.3000 |
| `degagement/A1_lombaire/centre/inclinaison_droite/bras_jambes/a_la_butee/cm` | 0.667 | 0.5746 | -0.0924 |
| `degagement/A1_lombaire/centre/inclinaison_droite/bras_jambes/cm` | 0.667 | 0.5746 | -0.0924 |
| `degagement/A1_lombaire/centre/inclinaison_droite/bras_jambes/course/cm/0` | 5.1487 | 5.1991 | +0.0504 |
| `degagement/A1_lombaire/centre/inclinaison_droite/bras_jambes/course/cm/10` | 0.667 | 0.5746 | -0.0924 |
| `degagement/A1_lombaire/centre/inclinaison_droite/bras_jambes/course/cm/8` | 4.0455 | 4.0539 | +0.0084 |
| `degagement/A1_lombaire/centre/inclinaison_droite/bras_jambes/course/cm/9` | 2.2359 | 2.2595 | +0.0236 |
| `degagement/A1_lombaire/centre/inclinaison_droite/bras_jambes/temoins/0/couverture_axe_deg` | 4.4 | 4.1 | -0.3000 |
| `degagement/A1_lombaire/centre/inclinaison_droite/bras_jambes/temoins/1/couverture_axe_deg` | 27.6 | 28.7 | +1.1000 |
| `degagement/A1_lombaire/centre/inclinaison_gauche/bras_jambes/a_la_butee/cm` | 0.667 | 0.5746 | -0.0924 |
| `degagement/A1_lombaire/centre/inclinaison_gauche/bras_jambes/cm` | 0.667 | 0.5746 | -0.0924 |
| `degagement/A1_lombaire/centre/inclinaison_gauche/bras_jambes/course/cm/0` | 5.1487 | 5.1991 | +0.0504 |
| `degagement/A1_lombaire/centre/inclinaison_gauche/bras_jambes/course/cm/10` | 0.667 | 0.5746 | -0.0924 |
| `degagement/A1_lombaire/centre/inclinaison_gauche/bras_jambes/course/cm/8` | 4.0455 | 4.0539 | +0.0084 |
| `degagement/A1_lombaire/centre/inclinaison_gauche/bras_jambes/course/cm/9` | 2.2359 | 2.2595 | +0.0236 |
| `degagement/A1_lombaire/centre/inclinaison_gauche/bras_jambes/temoins/0/couverture_axe_deg` | 4.4 | 4.1 | -0.3000 |
| `degagement/A1_lombaire/centre/inclinaison_gauche/bras_jambes/temoins/1/couverture_axe_deg` | 27.6 | 28.7 | +1.1000 |
| `degagement/A1_lombaire/centre/rotation_droite/bras_jambes/a_la_butee/cm` | 4.8886 | 5.1989 | +0.3103 |
| `degagement/A1_lombaire/centre/rotation_droite/bras_jambes/a_la_butee/paire` | FR2_sq_main_pouce_p2.R / D13_thigh.R | FR2_sq_main_pouce_bout.R / D13_thigh.R |  |
| `degagement/A1_lombaire/centre/rotation_droite/bras_jambes/angle_du_min_deg` | 37.798 | 33.074 | -4.7240 |
| `degagement/A1_lombaire/centre/rotation_droite/bras_jambes/cm` | 4.5369 | 4.6253 | +0.0884 |
| `degagement/A1_lombaire/centre/rotation_droite/bras_jambes/course/cm/0` | 5.1487 | 5.1991 | +0.0504 |
| `degagement/A1_lombaire/centre/rotation_droite/bras_jambes/course/cm/1` | 5.2155 | 5.237 | +0.0215 |
| `degagement/A1_lombaire/centre/rotation_droite/bras_jambes/course/cm/10` | 4.8886 | 5.1989 | +0.3103 |
| `degagement/A1_lombaire/centre/rotation_droite/bras_jambes/course/cm/2` | 5.4435 | 5.5233 | +0.0798 |
| `degagement/A1_lombaire/centre/rotation_droite/bras_jambes/course/cm/3` | 5.6171 | 5.6814 | +0.0643 |
| `degagement/A1_lombaire/centre/rotation_droite/bras_jambes/course/cm/4` | 5.5403 | 5.6146 | +0.0743 |
| `degagement/A1_lombaire/centre/rotation_droite/bras_jambes/course/cm/5` | 5.309 | 5.3115 | +0.0025 |
| `degagement/A1_lombaire/centre/rotation_droite/bras_jambes/course/cm/6` | 4.974 | 4.9162 | -0.0578 |
| `degagement/A1_lombaire/centre/rotation_droite/bras_jambes/course/cm/7` | 4.729 | 4.6253 | -0.1037 |
| `degagement/A1_lombaire/centre/rotation_droite/bras_jambes/course/cm/8` | 4.5369 | 4.6522 | +0.1153 |
| `degagement/A1_lombaire/centre/rotation_droite/bras_jambes/course/cm/9` | 4.6698 | 4.8633 | +0.1935 |
| `degagement/A1_lombaire/centre/rotation_droite/bras_jambes/temoins/1/couverture_axe_deg` | 59.8 | 66.6 | +6.8000 |
| `degagement/A1_lombaire/centre/rotation_gauche/bras_jambes/a_la_butee/cm` | 4.8886 | 5.1989 | +0.3103 |
| `degagement/A1_lombaire/centre/rotation_gauche/bras_jambes/a_la_butee/paire` | FR2_sq_main_pouce_p2.L / D13_thigh.L | FR2_sq_main_pouce_bout.L / D13_thigh.L |  |
| `degagement/A1_lombaire/centre/rotation_gauche/bras_jambes/angle_du_min_deg` | 37.798 | 33.074 | -4.7240 |
| `degagement/A1_lombaire/centre/rotation_gauche/bras_jambes/cm` | 4.5369 | 4.6253 | +0.0884 |
| `degagement/A1_lombaire/centre/rotation_gauche/bras_jambes/course/cm/0` | 5.1487 | 5.1991 | +0.0504 |
| `degagement/A1_lombaire/centre/rotation_gauche/bras_jambes/course/cm/1` | 5.2155 | 5.237 | +0.0215 |
| `degagement/A1_lombaire/centre/rotation_gauche/bras_jambes/course/cm/10` | 4.8886 | 5.1989 | +0.3103 |
| `degagement/A1_lombaire/centre/rotation_gauche/bras_jambes/course/cm/2` | 5.4435 | 5.5233 | +0.0798 |
| `degagement/A1_lombaire/centre/rotation_gauche/bras_jambes/course/cm/3` | 5.6171 | 5.6814 | +0.0643 |
| `degagement/A1_lombaire/centre/rotation_gauche/bras_jambes/course/cm/4` | 5.5403 | 5.6146 | +0.0743 |
| `degagement/A1_lombaire/centre/rotation_gauche/bras_jambes/course/cm/5` | 5.309 | 5.3115 | +0.0025 |
| `degagement/A1_lombaire/centre/rotation_gauche/bras_jambes/course/cm/6` | 4.974 | 4.9162 | -0.0578 |
| `degagement/A1_lombaire/centre/rotation_gauche/bras_jambes/course/cm/7` | 4.729 | 4.6253 | -0.1037 |
| `degagement/A1_lombaire/centre/rotation_gauche/bras_jambes/course/cm/8` | 4.5369 | 4.6522 | +0.1153 |
| `degagement/A1_lombaire/centre/rotation_gauche/bras_jambes/course/cm/9` | 4.6698 | 4.8633 | +0.1935 |
| `degagement/A1_lombaire/centre/rotation_gauche/bras_jambes/temoins/1/couverture_axe_deg` | 59.8 | 66.6 | +6.8000 |
| `repos/distances_cm/haut_du_corps_bas_du_corps` | 5.1487 | 5.1991 | +0.0504 |

### `mesures_c1_c3.json`

- empreinte : `parametres.B5` posée (150 feuilles) ; feuilles hors B5 qui changent : **238** = 39 mesures scalaires + 0 coordonnées de témoins (points / normales) + 137 lignes `avant_apres` (colonne « après » / part de la main) + 62 feuilles de caméras

| chemin | avant | après | écart |
|---|---:|---:|---:|
| `butees/C1_hanche/L/abduction/bras/amplitude_disponible_bras_pendant_deg` | 30.62 | 30.5 | -0.1200 |
| `butees/C1_hanche/L/extension/segment_cm` | 7.0344 | 6.9737 | -0.0607 |
| `butees/C1_hanche/L/extension/segment_paire` | D13_thigh.L / FR2_sq_main_pouce_mcp_joue_r.L | D13_thigh.L / FR2_sq_main_pouce_ip_joue_r.L |  |
| `butees/C1_hanche/L/rotation_externe/segment_cm` | 4.649 | 4.5498 | -0.0992 |
| `butees/C1_hanche/L/rotation_externe/segment_paire` | D13_thigh.L / FR2_sq_main_pouce_mcp_joue_r.L | D13_thigh.L / FR2_sq_main_pouce_ip_joue_r.L |  |
| `butees/C1_hanche/L/rotation_interne/segment_cm` | 6.2322 | 6.1675 | -0.0647 |
| `butees/C1_hanche/R/abduction/bras/amplitude_disponible_bras_pendant_deg` | 30.62 | 30.5 | -0.1200 |
| `butees/C1_hanche/R/extension/segment_cm` | 7.0344 | 6.9737 | -0.0607 |
| `butees/C1_hanche/R/extension/segment_paire` | D13_thigh.R / FR2_sq_main_pouce_mcp_joue_r.R | D13_thigh.R / FR2_sq_main_pouce_ip_joue_r.R |  |
| `butees/C1_hanche/R/rotation_externe/segment_cm` | 4.649 | 4.5498 | -0.0992 |
| `butees/C1_hanche/R/rotation_externe/segment_paire` | D13_thigh.R / FR2_sq_main_pouce_mcp_joue_r.R | D13_thigh.R / FR2_sq_main_pouce_ip_joue_r.R |  |
| `butees/C1_hanche/R/rotation_interne/segment_cm` | 6.2322 | 6.1675 | -0.0647 |
| `butees/C2_genou/L/flexion/par_cible/tronc_bras/cm` | 13.9483 | 14.2201 | +0.2718 |
| `butees/C2_genou/L/flexion/par_cible/tronc_bras/paire` | D13_shin.L / FR2_sq_main_auriculaire_ipd_joue_c.L | D13_shin.L / FR2_sq_main_auriculaire_bout.L |  |
| `butees/C2_genou/R/flexion/par_cible/tronc_bras/cm` | 13.9483 | 14.2201 | +0.2718 |
| `butees/C2_genou/R/flexion/par_cible/tronc_bras/paire` | D13_shin.R / FR2_sq_main_auriculaire_ipd_joue_c.R | D13_shin.R / FR2_sq_main_auriculaire_bout.R |  |
| `degagement/C1_hanche/L/extension/segment_H` | 0.04396 | 0.04359 | -0.0004 |
| `degagement/C1_hanche/L/extension/segment_cm` | 7.0344 | 6.9737 | -0.0607 |
| `degagement/C1_hanche/L/extension/segment_paire` | D13_thigh.L / FR2_sq_main_pouce_mcp_joue_r.L | D13_thigh.L / FR2_sq_main_pouce_ip_joue_r.L |  |
| `degagement/C1_hanche/L/rotation_externe/segment_H` | 0.02906 | 0.02844 | -0.0006 |
| `degagement/C1_hanche/L/rotation_externe/segment_cm` | 4.649 | 4.5498 | -0.0992 |
| `degagement/C1_hanche/L/rotation_externe/segment_paire` | D13_thigh.L / FR2_sq_main_pouce_mcp_joue_r.L | D13_thigh.L / FR2_sq_main_pouce_ip_joue_r.L |  |
| `degagement/C1_hanche/L/rotation_interne/segment_H` | 0.03895 | 0.03855 | -0.0004 |
| `degagement/C1_hanche/L/rotation_interne/segment_cm` | 6.2322 | 6.1675 | -0.0647 |
| `degagement/C1_hanche/R/extension/segment_H` | 0.04396 | 0.04359 | -0.0004 |
| `degagement/C1_hanche/R/extension/segment_cm` | 7.0344 | 6.9737 | -0.0607 |
| `degagement/C1_hanche/R/extension/segment_paire` | D13_thigh.R / FR2_sq_main_pouce_mcp_joue_r.R | D13_thigh.R / FR2_sq_main_pouce_ip_joue_r.R |  |
| `degagement/C1_hanche/R/rotation_externe/segment_H` | 0.02906 | 0.02844 | -0.0006 |
| `degagement/C1_hanche/R/rotation_externe/segment_cm` | 4.649 | 4.5498 | -0.0992 |
| `degagement/C1_hanche/R/rotation_externe/segment_paire` | D13_thigh.R / FR2_sq_main_pouce_mcp_joue_r.R | D13_thigh.R / FR2_sq_main_pouce_ip_joue_r.R |  |
| `degagement/C1_hanche/R/rotation_interne/segment_H` | 0.03895 | 0.03855 | -0.0004 |
| `degagement/C1_hanche/R/rotation_interne/segment_cm` | 6.2322 | 6.1675 | -0.0647 |
| `poses_fonctionnelles/assise/par_jambe/L/segment_cm` | 8.4563 | 8.9214 | +0.4651 |
| `poses_fonctionnelles/assise/par_jambe/R/segment_cm` | 8.4563 | 8.9214 | +0.4651 |
| `poses_fonctionnelles/fente/par_jambe/L/segment_cm` | 8.4563 | 8.9214 | +0.4651 |
| `poses_fonctionnelles/fente/par_jambe/R/segment_cm` | 6.9782 | 6.8954 | -0.0828 |
| `poses_fonctionnelles/fente/par_jambe/R/segment_paire` | D13_thigh.R / FR2_sq_main_pouce_mcp_joue_r.R | D13_thigh.R / FR2_sq_main_pouce_ip_joue_r.R |  |
| `poses_fonctionnelles/genoux/par_jambe/L/segment_cm` | 4.9453 | 5.1991 | +0.2538 |
| `poses_fonctionnelles/genoux/par_jambe/R/segment_cm` | 4.9453 | 5.1991 | +0.2538 |

### `mesures_c4.json`

- empreinte : `parametres.B5` posée (150 feuilles) ; feuilles hors B5 qui changent : **13** = 0 mesures scalaires + 0 coordonnées de témoins (points / normales) + 0 lignes `avant_apres` (colonne « après » / part de la main) + 13 feuilles de caméras


### `mesures_b2_b4.json`

- empreinte : `parametres.B5` posée (150 feuilles) ; feuilles hors B5 qui changent : **0** = 0 mesures scalaires + 0 coordonnées de témoins (points / normales) + 0 lignes `avant_apres` (colonne « après » / part de la main) + 0 feuilles de caméras

