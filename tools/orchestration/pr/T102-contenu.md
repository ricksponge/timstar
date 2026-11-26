# T102 contenu (GitHub #229) : les 51 points dans les donnees

Branche : claude/t102-contenu. Seulement donnees/ (+ captures dans docs/archive/captures-t102-contenu/).

## Fichiers
- donnees/textes/points.txt : 51 textes `point_a01` ... `point_c15` (TEXTE_POINT_xx). Copies telles quelles de t101. Personne = son nom en locuteur ; objet = `@` en tete de chaque boite (narration).
- donnees/textes/but_du_jeu.txt : TEXTE_BUT_DU_JEU + TEXTE_BUT_DU_JEU_SUITE (le texte fait 15 lignes, un texte du jeu en tient 12 : coupe en deux, aucun mot change).
- donnees/scripts/points.asm : 51 scripts `Script_Point_xx` (dire, poser DR_LU_xx, fin), banque BANQUE_SCRIPTS_SUITE, `; AVENTURE: eleve`.
- donnees/ecrans/*.txt (32 ecrans) : points places, anciens personnages et declencheurs de mission retires.

## A savoir pour la fusion
- Les declencheurs de points sont ecrits AVANT les autres : le moteur ne lit que les 4 premiers (LIRE_MAX).
- Les petits textes sans compteur (bancs, lampes, plaques, portes fermees : `Bourg*`) restent quand il y a de la place.
- Les anciens tests de missions/ecrans ne passeront plus (leurs personnages ont disparu des ecrans) : ils sont a retirer a l'etape 3.
- Le menu (page « Le but du jeu ») doit lire TEXTE_BUT_DU_JEU puis TEXTE_BUT_DU_JEU_SUITE.
