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
- `tools/test_emulateur.py` : joue tout seul dans l'émulateur PyBoy et vérifie
  les déplacements et les collisions.
- `gendarme.gbc` : la cartouche prête à jouer.

## Fabriquer la cartouche

Il faut [RGBDS](https://github.com/gbdev/rgbds) et Python 3.

    make
    python3 tools/test_emulateur.py gendarme.gbc build/photos   # demande pyboy et pillow
