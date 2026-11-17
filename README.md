# game_gend

Jeu Game Boy Color écrit en assembleur, comme à l'époque : la vie d'un gendarme.

## Où on en est

Étape 1 : un écran (la brigade, la route, écrit en grille de texte), le gendarme marche dans les quatre
directions avec la croix et ne traverse pas les obstacles.

## Jouer

Ouvrir `gendarme.gbc` dans un émulateur Game Boy Color.

## Les fichiers

- `src/main.asm` : le jeu, en assembleur écrit à la main.
- `donnees/` : tout ce que l'auteur dessine et écrit, lisible et modifiable.
  `palettes.txt` (palettes à rôle fixe : 8 de décor, 8 de personnages),
  `tuiles/<zone>.png` (planche de tuiles 8×8 de la zone) et `tuiles/<zone>.txt`
  (les blocs : lettre, nom, tuile, palette, collision), `persos/<nom>.png` et
  `.txt` (morceaux 8×8 d'un personnage ou véhicule, palette de chaque morceau),
  `ecrans/<identifiant>.txt` (un fichier texte par écran : zone, voisins, grille
  de 18 lignes de 20 lettres de blocs, personnages, portes, déclencheurs ;
  par exemple `ecrans/bourg-01.txt`, lisible et corrigeable sur un téléphone).
- `tools/dessins.py` : l'outil de dessin. Il lit `donnees/`, refuse ce qui est
  faux (tuile à 5 couleurs, couleur hors palette, zone de plus de 192 tuiles,
  plus de 8 palettes, bloc sur une tuile qui n'existe pas) et écrit les
  données assembleur dans `build/donnees/` avec une planche de contrôle
  (`planche_<zone>.png`). Aucun fichier image dans la cartouche.
- `tools/cartes.py` : le module « cartes ». Il lit `donnees/ecrans/*.txt` et écrit
  `build/donnees/ecrans.inc` (chaque écran au format du document 07, rangé dans
  les banques de ROM 6 à 8, et la table des écrans `TableEcrans` en banque 0) et
  `ecran_depart.inc` (les tables que le démarrage utilise encore, jusqu'au
  ticket T07). La collision vient du type de chaque bloc et des personnages
  posés. Il REFUSE, avec un message en français : une grille qui n'est pas en
  20×18, une lettre de bloc inconnue, un voisin qui n'existe pas, deux voisins
  qui ne se répondent pas (A dit « est = B » mais B ne dit pas « ouest = A »),
  un passage au bord qui ne correspond pas (case libre d'un côté, bloquée de
  l'autre), plus de 4 personnages + 1 véhicule, un personnage posé sur une
  case solide.
- `tools/tests/` : les tests. `outils.py` (lecture des variables par leur nom
  dans `build/gendarme.sym`, touches, attente, captures), `test_marche.py`
  (déplacements et collisions), `test_dessins.py` (les refus de l'outil de
  dessin, sans émulateur), `test_cartes.py` (les refus du module cartes et la
  collision de la brigade identique à celle d'avant, sans émulateur), `lancer.py` (lance tous les tests, joués dans
  l'émulateur PyBoy pour la plupart).
- `gendarme.gbc` : la cartouche prête à jouer (TIMSTAR, 1 Mo ; le titre est posé dans l'en-tête par le `Makefile`).

## Écrire un écran

Un fichier par écran dans `donnees/ecrans/`, nommé comme son identifiant en
minuscules (`bourg-01.txt`). Les lignes qui commencent par `;` sont des
commentaires. Voir `donnees/ecrans/bourg-01.txt` : `ecran`, `zone`, les quatre
voisins (`nord`, `est`, `sud`, `ouest` : un identifiant ou `aucun`), la `grille`
fermée par `fin`, puis `perso <nom> <colonne> <ligne>`, `porte` et `declencheur`
(le moteur ne lit pas encore ces deux-là).

## Fabriquer la cartouche

Il faut [RGBDS](https://github.com/gbdev/rgbds) et Python 3 avec pillow (les tests demandent aussi pyboy).

    make          # fabrique gendarme.gbc et build/gendarme.sym
    make test     # lance tous les tests

`make test` refabrique la cartouche si besoin, puis joue les tests. Il rend un
code d'erreur si l'un d'eux échoue. Les captures vont dans `build/tests/`.
Pour repartir de zéro : `make clean && make && make test`.
