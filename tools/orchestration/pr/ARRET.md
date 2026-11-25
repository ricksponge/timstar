# ARRET : l'arret de tram du parvis (option B, choisie par l'auteur)

## Fait
- `donnees/tuiles/interieur.png` + `.txt` : 5 tuiles neuves (180 a 184), copiees de la station du T10 (bourg 158-160, 162, 165). Blocs `a_t10_t`, `a_t10_1`,
  `a_t10_0` (palette 6), `a_abri_toit` (5), `a_abri_verre` (3). Prefixe `a_` : `BLOC_T10_T` etc. existent deja dans la zone bourg (erreur de rgbasm sinon).
  Les 3 du panneau sont dessinees avec les couleurs de l'accent `plancher` (regle de la zone) ; l'accent `tram` de l'ecran les fait vertes.
- `donnees/ecrans/mou-05.txt` : `accent tram` (au lieu de `college`) ; abri aux colonnes 0 a 3, lignes 9 a 11 ; banc c_banc_g/d en (1,11)-(2,11) ;
  les deux `porte` en (1,11) et (2,11) vers BOURG-12 (8,7) et (9,7). Le lampadaire de gauche et l'ancien banc sont retires ; commentaire mis a jour.
- `donnees/ecrans/bourg-12.txt` : la rame arrive en (1,12) et (2,12) (devant le banc).
- Tests : `test_acces_bourg.py` et `test_college.py` (ligne 278) : `pos(3,12)` -> `pos(1,12)`.
- Captures : `docs/archive/captures-acces/arret-parvis.png`, `arret-arrivee-par-la-rame.png`.

## Ecarts avec la maquette B
- L'abri est decale d'UNE colonne a gauche (colonnes 0-3, pas 1-4) : en 1-4, `make` refuse (« passage d'une seule case, colonne 0, lignes 10-11 » :
  la colonne 0 restait une allee d'une case). Collé au bord, comme les panneaux du college. Panneau T10 aux colonnes 0-2, toit colonne 3.
- Le banc est donc aux colonnes 1-2 (pas 2-3) et les portes aussi. Sinon identique : meme panneau vert, vitres, banc dans l'abri.
- La capture montre Timothee (cheveux sombres), la maquette montrait le gendarme : seul le personnage change.

## Mesure
- `make clean && make` : OK. Zone interieur : 174 tuiles sur 192 (avant 169). `verifier.py` : NUMEROS COHERENTS.
- Palette : `tram` = FFFFFF 2F8A3A 8FC7EE 26356E ; vert = couleur 1. Aucun bloc de MOU-05 n'est en palette 6 en dehors des 3 du panneau (liste lue dans interieur.txt).
- Arrivee par la rame (BOURG-12 -> MOU-05) : le heros tombe en (1,12), juste sous le banc (capture).
- Suite entiere : 760 tests lances, 0 en echec (une seule passe, environ 11 min : machine au repos mais la suite a grossi).
  Modules cibles seuls : 76 tests, 0 en echec (74 s).

## Suppose
- Pas rejoue sur une vraie console ni mGBA (PyBoy seulement). Le rendu du vert est celui de PyBoy.

## Ajoute sans demande
- Rien hors de la demande, sauf la modification de test_college.py (la meme case de depart) et le decalage d'une colonne.
- `gendarme.gbc` et `docs/captures/` restaures.
