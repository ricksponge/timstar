# Packaging de TIMSTAR (brouillons)

Tout est dessiné **en code** (Pillow), au pixel près, avec la police, le lettrage « TIMSTAR » et les personnages du jeu (`donnees/`).
Aucune police externe, aucun logo, aucune photo. Agrandissements au plus proche voisin, par coefficient entier (jamais lissés).

## Refaire les images

    python3 docs/packaging/sources/illustrations.py   # illustrations/ (14 scènes + 7 pages de conte), x6
    python3 docs/packaging/sources/livret.py          # illustrations/personnages.png
    python3 docs/packaging/sources/planches.py        # planches/ (jaquette, étiquette, affiche, carré, bannière)

Il faut Python 3 et `pillow`. Rien d'autre. Ne touche ni `src/`, ni `donnees/`, ni `tools/` : on les lit seulement.

## Dimensions

| Pièce | Fichier | Taille réelle (mesurée sur le fichier) | Format imprimé (supposé) |
|---|---|---|---|
| Jaquette à plat | `planches/jaquette-complete.png` | 3432 x 1752 px | 280 x 140 mm fini (dos 130 + tranche 20 + face 130) + 3 mm de fond perdu |
| Jaquette, repères de coupe | `planches/jaquette-gabarit.png` | 3432 x 1752 px | idem, avec traits |
| Face A / face B | `planches/jaquette-face-A.png`, `-B.png` | 1560 x 1680 px | 130 x 140 mm |
| Dos | `planches/jaquette-dos.png` | 1560 x 1680 px | 130 x 140 mm |
| Tranche | `planches/jaquette-tranche.png` | 240 x 1680 px | 20 x 140 mm |
| Étiquette de cartouche | `planches/etiquette.png` (+ `-gabarit`) | 912 x 768 px (24 px/mm) | 36 x 30 mm + 1 mm de fond perdu |
| Affiche | `planches/affiche-A3.png` | 3564 x 5040 px | A3, 297 x 420 mm (12 px/mm) |
| Carré de famille | `planches/carre-1080.png` | 1080 x 1080 px | écran |
| Bannière | `planches/banniere-1920x640.png` | 1920 x 640 px | écran |
| Livret | doc « Livret d'instructions TIMSTAR » (outil Docs) | 12 « pages » de contenu | A5 conseillé (148 x 210 mm) ; export PDF depuis le doc |

**Supposé, à vérifier** : les mesures de la boîte (130 x 140 mm, tranche 20 mm) et de l'emplacement d'étiquette (36 x 30 mm) sont des valeurs courantes, pas mesurées sur un objet. Mesurer la vraie boîte et la vraie cartouche, puis changer les nombres en tête de `planches.py` (`jaquette()`, `etiquette()`).

## Ce qu'il y a dedans

- `illustrations/` : ciel de nuit, étoile filante, météorite qui tombe et posée, voyage dans l'espace, arrivée près de la planète bleue, silhouette de Timothée et Rouxy, carte au trésor stylisée (sans lieu), collège en silhouette (sans nom), village, arbre en quatre saisons, Timothée et Rouxy, la manette, la quête, la planche des personnages, et `conte-1.png` à `conte-7.png`.
- `conte-etoile.md` : le conte « L'étoile qui attendait », à relire.
- `planches/` : les pièces à imprimer ou à envoyer.

## Règles tenues

- Captures du jeu : seulement deux images sans panneau, prises dans `docs/archive/captures-solution/` (`a_l_etang/01-lieu`, `avec_rouxy/01-lieu`) et le coffre (`captures-fin/03-coffre`) pour le livret. Jamais l'écran du parvis (panneau d'établissement), jamais les images de la fin du jeu (lettre, trésor).
- Pas de nom d'établissement, de rue, de ville, de nom de famille, d'âge, de mot de santé. Pas de mention du métier du père. Pas de logo ni de notation officielle.
- La seule mention de console est en petit : « Pour console portable compatible Game Boy Color », sans logo.
- L'énigme de fin n'est nulle part, et rien ne dit que le trésor est réel.
- La page « Un mot de papa et maman » du livret est un cadre vide : le texte est celui de l'auteur.
