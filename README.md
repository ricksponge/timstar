# game_gend

Jeu Game Boy Color écrit en assembleur, comme à l'époque : la vie d'un gendarme.

## Où on en est

Étape 1 : un écran (la brigade, la route), le gendarme marche dans les quatre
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
  `provisoire/brigade.txt` (disposition provisoire de l'écran, jusqu'au ticket T06).
- `tools/dessins.py` : l'outil de dessin. Il lit `donnees/`, refuse ce qui est
  faux (tuile à 5 couleurs, couleur hors palette, zone de plus de 192 tuiles,
  plus de 8 palettes, bloc sur une tuile qui n'existe pas) et écrit les
  données assembleur dans `build/donnees/` avec une planche de contrôle
  (`planche_<zone>.png`). Aucun fichier image dans la cartouche.
- `tools/ecran_provisoire.py` : fabrique l'écran de la brigade à partir de la
  disposition provisoire (sera remplacé par le module « cartes », T06).
- `tools/tests/` : les tests. `outils.py` (lecture des variables par leur nom
  dans `build/gendarme.sym`, touches, attente, captures), `test_marche.py`
  (déplacements et collisions), `test_dessins.py` (les refus de l'outil de
  dessin, sans émulateur), `lancer.py` (lance tous les tests, joués dans
  l'émulateur PyBoy pour la plupart).
- `gendarme.gbc` : la cartouche prête à jouer.

## Fabriquer la cartouche

Il faut [RGBDS](https://github.com/gbdev/rgbds) et Python 3 avec pillow (les tests demandent aussi pyboy).

    make          # fabrique gendarme.gbc et build/gendarme.sym
    make test     # lance tous les tests

`make test` refabrique la cartouche si besoin, puis joue les tests. Il rend un
code d'erreur si l'un d'eux échoue. Les captures vont dans `build/tests/`.
Pour repartir de zéro : `make clean && make && make test`.
