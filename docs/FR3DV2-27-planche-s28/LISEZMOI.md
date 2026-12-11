# FR3DV2-27 § 28.6 — planche corrigée (réglage retenu de la CMC 5)

`planche_s28.png` : AVANT = l'après du § 27.5 (`02b26ef`, rendus de `../FR3DV2-27-planche-construction-s27/brutes/apres_*`,
geste auriculaire à l'abduction CMC 5 11,37° — variante ÉCARTÉE, 0,314 cm de pénétration des bandes de paume 4 | 5) ;
APRÈS = MC5 os de B5, CMC 5 flexion 14,67°, rotation 27,30°, abduction 4,12° (valeur maximale sans pénétration).

`brutes/` :
- `apres_*.png`, `planche_construction_s28_apres.json` : rendus et rapport (`fr3d/blender/planche_construction_s28.py`) ;
- `mesures_s28_apres.json` : `python -m fr3d.checks.mesure_construction_s27 ... --planche "14.67|27.3|4.12,0.0|0.0|0.0"` ;
- `limite_abduction_cmc5.json` : `python -m fr3d.checks.limite_abduction_cmc5` (§ 28.3) ;
- `pose1_lecture_s28.json`, `pose1_partage_s28.json` : `python -m fr3d.checks.pose1_lecture_s28` (§ 28.5, lecture
  seule ; le fichier `pose1_lecture_s28.json` contient aussi des lignes `partage|16.5` et `partage|21.5` calculées
  AVANT la correction de `meilleure_bornee` — hors domaine, à ignorer ; les valeurs valides sont dans
  `pose1_partage_s28.json`).

Commandes complètes : `docs/FR3DV2-27-arche-palmaire-methode.md` § 28.6.
