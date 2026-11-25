# KARATE : mini-jeu « Karate » + mission 33 « Karaté »

## Fait
- Mini-jeu : une barre de 16 cases, une zone verte de 4 cases au milieu, un trait sombre qui va et vient (1 case / 10 images). A dans le vert = un coup reussi (le heros tend le bras, compteur +1). 5 coups : « Ceinture jaune ! ». Coup rate : rien n'est retire, message gentil, la barre repart. Pas de chrono, B sort a tout moment. Score rendu au cadre = coups reussis (0 a 5) = record.
- Fichiers : `src/karate.asm` (section `MiniJeux_karate`, banque `BANQUE_MINIJEUX`, 0 octet de corps en banque 0), `donnees/scripts/karate.asm`, `donnees/missions/karate.txt`, `donnees/textes/karate.txt`, `tools/tests/test_karate.py` (11 tests), 3 captures dans `docs/archive/captures-minijeux/KARATE-*.png`.
- Numeros : mission **33**, mini-jeu **MJ_KARATE = 12**, drapeaux `karate_bis`, `karate_pris`, `karate_fini` (fin de `drapeaux.txt`, une plage). Rien d'autre.
- Ou : Karim, hall (MOU-08), par son aiguillage (`perso_karim.asm`, 2 lignes : `aiguiller` + `proposer`). Fichier d'ecran inchange. Pas de prof de sport dans le jeu : Karim (adulte) a ete choisi.
- Gardes « une seule mission a la fois » : 1 ligne `aiguiller DR_KARATE_...` dans `quatre_adultes`, `un_coin_calme`, `recreation`, `sac_de_sport`, `bon_chemin` (x2), `perso_samia` ; `karate` ajoutee a `PRIS_ET_FINI` de `test_quatre_coin_recre.py` (filet).

## Banque 0
4 801 libres avant, 4 801 apres (0 octet). Seuil 2 048 inchange. WRAM0 : 0 octet de plus. Banque video 1 : **0 tuile de plus** (disque_plein $01 et disque_coin $02 de « Je respire » : tete, corps, bras, barre ; la couleur vient de 4 palettes ecrites dans `wPalDecor`).

## Mesure
- `make test-wram WRAM=FF TESTS="karate"` et `WRAM=A5 HRAM=FF` : 11 tests, 0 echec.
- On retire `minijeu_ouvre` du script : `test_karate` echoue (3 verifications : mini-jeu non lance, record 0, mini-jeu non ouvert). Mesure.
- `make test` : **598 s coupes par `timeout 598`** (machine a 2 coeurs partagee, load 1,4 a 2,2) : tous les modules d'avant `test_socle` passes, 1 echec (test_minijeux : « 13 mini-jeux », corrige). Les 12 modules restants (de `test_socle` a `test_voyage`) + `test_minijeux` relances a part : 44 s, 1 echec (test_visite : Karim proposait « Karate » apres la visite, corrige : `karate_fini` ajoute a l'etat « visite finie »). Les deux modules corriges, relances : 0 echec. **Pas de run unique complet a 0 echec apres les corrections.**
- `verifier.py` : NUMEROS COHERENTS.

## Suppose / pas verifie
- Non joue sur mGBA (aucune ROM d'essai passee dans le banc /tmp/pp). Vu seulement dans PyBoy (captures).
- Duree du coup a la main d'un enfant (vitesse 10 images/case, zone 4 cases = 0,7 s) : choisie, pas mesuree sur un joueur.
- Karim propose « Karate » apres « Oser demander » et « A qui parler ? » (les `proposer` se suivent) : la mission n'est donc PAS libre pour Karim tant que ces deux-la ne sont pas finies. Mesure par le test (je les finis d'abord). Si le ticket « missions libres » change l'ordre des `proposer`, c'est la ligne a deplacer.
- Pas de rejeu apres la mission : Karim redevient ordinaire ; le mini-jeu reste ouvert (carnet).

## Ajoute sans etre demande
- **`MJ_NB` passe de 13 a 14.** La place 12 etait celle du mini-jeu d'ESSAI (cadre T55) : il passe en 13 (`MJ_ESSAI = 13`) pour garder `test_minijeux` entier. SVC_MINIJEUX (9 octets) tient deja 14 records de 4 bits : aucun octet de sauvegarde de plus. `ASSERT MJ_NB <= 14`. A reconcilier si un autre ticket touche `MJ_NB`/`MJ_ESSAI`. Le commentaire de `src/sauvegarde.inc` ligne 32 dit encore « 13 » (pas touche).
- 3 petites lignes dans des tests existants : `test_minijeux` (13 -> 14), `test_visite` (`karate_fini` dans « visite finie »), `test_quatre_coin_recre` (`PRIS_ET_FINI`).
- Rappel : la maquette validee n'est pas copiee ici (elle est dans /tmp/wt-b3, branche d'un autre agent).

## PROVISOIRE
- `donnees/scripts/karate.asm` : aucune ceinture / objet de collection (ticket d'accessoires). Pas d'episode (a ranger par l'auteur du plan).

## Pour la suite
- Un autre mini-jeu qui voudrait la place de l'essai : MJ_NB reste 14 (maximum du champ).
- Autres missions a garder : toute nouvelle mission qui commence chez un adulte doit ajouter sa ligne `aiguiller` dans les 7 fichiers ci-dessus + `PRIS_ET_FINI`. Les ajouts des missions 25, 31, 32 toucheront les memes lignes (conflits attendus, sans gravite).
