# TROUS : les derniers trous visibles du village (donnees/ seulement + un test)

Branche `claude/derniers-trous` (depuis `claude/jalon-6`, 9faacbe). Aucun fichier de `src/` ni de `tools/` (hors `tools/tests/test_finitions.py`) touche.
Aucun drapeau, objet, etat, commande, mission ou interieur de plus. Textes : `donnees/textes/bourg.txt` (fin). Scripts : `donnees/scripts/perso_bourg.asm` (fin). Ecrans : lignes `declencheur ... mode=a` en fin de fichier.

## Ce qui est bouche
- Voiture de BOURG-01 : A devant elle dit « La voiture bleue de la brigade. Personne dedans. » (zone sur ses 4 x 3 cases ; un `script=` sur le personnage ne marche pas : la voiture n'est pas un personnage que l'on aborde).
- BOURG-11 (fresque) : A devant le mur peint (ligne 8, colonnes 1 a 18) dit deux boites ; deux bancs de l'ecran repondent aussi.
- BOURG-15 (guinguette) : A devant le vieil arbre et l'echelle (gauche) et devant le panier / la corde (droite) ; un banc, un lampadaire.
- BOURG-09 : les deux portes de la rue ne disaient rien : la porte de gauche (« fermee pour l'instant »), celle de droite reprend le texte de la boulangerie.
- Bancs, lampadaires, etals, fontaines, mat, rame, abri, panneau T10, souche, poteaux, foule : voir le tableau `SCRIPTS_PAR_ECRAN` de `test_finitions.py` (16 ecrans du bourg et du village + 3 salles du college : armoire, etagere, bureau, plante).

## Limite du moteur (a decider par l'auteur : ticket de moteur)
`src/lecture.asm` ne lit que les **4 premiers declencheurs d'un ecran** (`LIRE_MAX`, copie en WRAM ; `signal.asm` le re-verifie par un ASSERT). Un ecran qui en a 5 a un cinquieme muet (mesure : mes premiers essais, les 5e zones ne repondaient pas). Consequence : j'ai du choisir, par ecran, les 4 objets les plus utiles (le test refuse un cinquieme). Pour tout boucher il faudrait monter `LIRE_MAX` (et `SIGNAL_DECL_MAX`) a 8 : c'est un ticket de moteur, je ne l'ai pas fait.
`MOU-14` a deja 6 declencheurs (les 6 tables `PermTable`) : les deux dernieres ne peuvent pas etre lues (suppose d'apres `lecture.asm`, pas mesure en jeu).

## Reste muet (liste mesuree par l'audit a pied : A sur chaque case-objet voisine d'une case libre)
- Faute de place (4 declencheurs) : lampadaires de BOURG-04 (x2) et de BOURG-10, mats de la mairie (BOURG-04), lampadaire de MOU-01 (gauche), MOU-03 (droite), MOU-05, MOU-07 (x2), banc de MOU-07 (droite), poteaux de MOU-02 et MOU-05, foule de MOU-07, souche de BOURG-16 (inaccessible de toute facon).
- Salles du college sans place : bancs, plantes, armoires, bureaux, chaises, tables, etageres, comptoir, tableau (MOU-08, 09, 10, 11, 13, 14, 15 ; MOU-13 et MOU-15 ont deja leurs 4 declencheurs).
- Murs, haies, arbres, buissons, massifs, eau, roseaux : decor de nature, on les laisse muets (decision a confirmer).
- Les interieurs des maisons INT-01, 02, 07, 09, 10, 11, 14 : non audites (hors du « bourg et village » demande).
- Les trois interieurs INT-04, 05, 06 n'existent pas (deja dit dans FINITIONS.md).

## Verifications
`make clean && make` : OK. `verifier.py` : NUMEROS COHERENTS. Suite complete en 4 tranches : 223 + 230 + 205 + 205 = 863 tests, 0 echec (mesure, 25 novembre 2026). Retirer le declencheur de la voiture fait echouer le test (mesure). Captures regardees : `docs/captures/trous-*.png` (voiture, fresque, guinguette x2, etal, fontaine, rame).
Non verifie : le livre solution (aucun dessin change, `captures.py` non relance) ; rien essaye sur une vraie console.
