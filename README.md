# game_gend

Jeu Game Boy Color écrit en assembleur, comme à l'époque : la vie d'un gendarme.

## Où on en est

Étape 1 : un écran (la brigade, la route), le gendarme marche dans les quatre
directions avec la croix et ne traverse pas les obstacles.

## Jouer

Ouvrir `gendarme.gbc` dans un émulateur Game Boy Color.

## Les fichiers

- `src/main.asm` : le jeu, en assembleur écrit à la main.
- `tools/dessins.py` : les dessins, décrits pixel par pixel, transformés en
  chiffres assembleur (`src/gfx.inc`). Aucun fichier image dans la cartouche.
- `tools/tests/` : les tests, joués tout seuls dans l'émulateur PyBoy.
  `outils.py` (lecture des variables par leur nom dans `build/gendarme.sym`,
  touches, attente, captures), `test_marche.py` (déplacements et collisions),
  `lancer.py` (lance tous les tests).
- `gendarme.gbc` : la cartouche prête à jouer.

## Fabriquer la cartouche

Il faut [RGBDS](https://github.com/gbdev/rgbds) et Python 3.

    make          # fabrique gendarme.gbc et build/gendarme.sym
    make test     # lance tous les tests (demande pyboy et pillow)

`make test` refabrique la cartouche si besoin, puis joue les tests. Il rend un
code d'erreur si l'un d'eux échoue. Les captures vont dans `build/tests/`.
Pour repartir de zéro : `make clean && make && make test`.
