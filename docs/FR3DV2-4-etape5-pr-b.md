# FR3DV2-4 — étape 5, PR B : hanche C1, genou C2, cheville C3

Branche `fr3dv2-4-etape5-pr-b`, partie de `main = 8158851` (PR A fusionnée). Tous les chiffres sortent de scripts du
dépôt, cités à chaque fois ; une valeur qui n'en sort pas est écrite « à mesurer ». H = 160,00 cm.

## 1. Avant les hanches : la rotation interne d'épaule, rejouée contre la chaîne actuelle (commit 1)

**Le défaut.** La scène de l'étape 3 (`fr3d/blender/scene_epaule_poignet.py`) montait encore la taille, l'abdomen et
le cou de Dummy 13 — trois pièces retirées de l'ossature depuis l'étape 4 (A1 et A4 les remplacent). Avec la hanche
avancée de la PR A, l'abdomen incliné de 6,32° venait à **0,0345 cm** de l'avant-bras en rotation interne : un
chiffre mesuré contre une pièce qui n'existe plus.

**Ce qui change.** La scène monte la chaîne actuelle : colonne A1 (bassin avancé, y = −9,70 cm), cou A4, tête de
Dummy 13 avancée sur l'axe du cou (4,75 cm), taille / abdomen / cou de Dummy 13 retirés (`RETIRES`, consigné dans
l'artefact). Rien d'autre ne bouge : même butée (61,97°), même pose (coude 90°).

| rotation interne d'épaule, coude 90° (`mesures_b2_b4.json`) | main 8158851 | commit 1 |
|---|---:|---:|
| membre / tronc, G = D | 0,0345 cm | **0,4236 cm (0,0026 H)** |
| paire la plus proche | `D13_forearm.L / D13_abdomen` | **`D13_upper_arm.L / D13_chest`** (bras / poitrine de Dummy 13) |
| première collision du membre avec le corps | 62,16° | 65,44° |

**0,4236 cm ≥ 0,42 cm (FR3DV2-6) : rien à corriger.** La marge est la même que dans la scène de l'étape 4
(l'assemblage réel), par la même paire : les deux scènes disent maintenant la même chose. Elle reste mince
(0,0036 cm au-dessus du minimum) et c'est désormais le bras contre la poitrine qui la fixe, plus le tronc bas.

Autres chiffres de la scène qui bougent (même cause : tronc et tête de la chaîne actuelle ; information) :
membre / tête au repos 9,05 → 11,10 cm ; en flexion 7,43 → 7,95 cm, en abduction 6,91 → 7,40 cm (bras / tête de Dummy
13 avancée, au lieu du cou de Dummy 13) ; main seule / corps en flexion du poignet 13,32 → 13,97 cm (main / plateau de
la rotule r3 de A1 au lieu de l'abdomen).

**Contrôle** `B2_epaule 5ter.` (`fr3d.checks.epaule.controle_rotation_interne_chaine`) : la scène ne monte aucune des
pièces retirées, la paire la plus proche n'en contient aucune, membre / tronc ≥ 0,42 cm des deux côtés.
Preuve du rouge (artefact de main passé au contrôle) :

```
[main 8158851] 5 erreur(s)
    - la scène monte encore D13_waist, D13_abdomen, D13_neck : ce n'est pas la chaîne actuelle (A1, A4)
    - L : paire D13_forearm.L / D13_abdomen — une pièce hors de la chaîne actuelle
    - L : rotation interne 61.969°, membre / tronc 0.0345 cm < 0.42 cm (FR3DV2-6)
    - R : paire D13_forearm.R / D13_abdomen — une pièce hors de la chaîne actuelle
    - R : rotation interne 61.969°, membre / tronc 0.0345 cm < 0.42 cm (FR3DV2-6)
[commit 1] 0 erreur(s)
```

Tests : `tests/test_epaule_poignet.py::TestE5terRotationInterneChaineActuelle` (artefact de main rouge, marge 0,41 cm
rouge, artefact vert et paire nommée).
