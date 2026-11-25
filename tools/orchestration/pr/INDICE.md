# INDICE : ou est la brigade ? (jalon 6, decision de l'auteur du 25 nov. 2026)
## Ce que ca apporte
Le joueur ne trouvait pas la brigade (seul chemin a pied : parc BOURG-13, bois BOURG-16, bord ouest lignes 14-15, rue BOURG-02, BOURG-01, INT-01). Maintenant un habitant du bois montre le chemin et le passage ouest se voit comme un chemin. 0 tuile neuve, 0 dessin neuf, 0 drapeau, 0 octet de moteur.

## Fichiers
- `donnees/ecrans/bourg-16.txt` : un PNJ `habitant` en (12,12) (script=IndiceBrigade, au bord de l'allee) ; les cases (9,13), (10,13), lignes 14 et 15 colonnes 0 a 10 passent de bois a `chemin` (`:`, la tuile de l'allee).
- `donnees/scripts/indice_brigade.asm` (banque 33, `Script_IndiceBrigade` : `dire` + `fin`, aucun drapeau), `donnees/textes/indice_brigade.txt`.
- `tools/tests/test_indice_brigade.py` (2 tests). Captures : `docs/archive/captures-brigade/` (avant-BOURG-16, apres-BOURG-16, indice-brigade-boite).

## Choix du point d'accroche (justifie)
- Papi Jacques n'a PAS ete retenu. Mesure : j'ai ecrit l'indice dans ses repliques (apres « Plus tard », rappel, ordinaire) ; `test_parc` attend la liste exacte des boites (`commence_par(...) == []`) : les repliques de Jacques (et de papy Pierre) ne peuvent donc pas recevoir de boite de plus sans modifier test_parc, ce que la consigne interdit. J'ai annule ces changements.
- Retenu : un NOUVEAU personnage (`habitant`, sprite existant, deja charge ailleurs : aucune tuile neuve) dans le bois, a cote de l'allee que le joueur descend, regard a gauche (vers la sortie). Il redit la meme chose a chaque fois, sans drapeau, sans mission, sans garde « une seule mission » : aucun effet sur les missions 3 a 5.
- Un declencheur qui « parle seul » (mode=marche) n'est pas possible : le moteur ne lit pas ce mode (`src/lecture.asm`, « PROVISOIRE »). Ce serait un ticket de moteur.
- 2e replique (papy Pierre / Rouxy) : NON faite. Meme raison (test_parc) ; Rouxy a un dessin d'ecran qui prend le seul jeu de personnages du parc. Autre option : un 2e habitant au parc, a decider.

## Mesure
- `make clean && make` sans erreur ; `verifier.py` : NUMEROS COHERENTS.
- test_indice_brigade, test_acces_bourg, test_parc, test_ordre_libre, test_aiguillage, test_bourg : 43 tests, 0 echec. Puis test_croisements, test_heros, test_signal, test_carnet_carte, test_voyage, test_transition, test_animation, test_cartes, test_textes, test_missions : 138 tests, 0 echec.
- Le test joue A PIED depuis le bois : parle a l'habitant (3 boites, ni drapeau ni mission touches), bord ouest, BOURG-02, BOURG-01, entre dans INT-01.
- Voyage rapide : une fois INT-01/BOURG-01 visite, le voyage rapide du carnet propose la brigade (verifie dans le meme test ; deja prevu par VILLAGE.md).
- Controle « on retire le changement, le test echoue » : avec l'ancien bourg-16.txt, les 2 tests echouent (le personnage n'existe pas ; lignes 14-15 pas en chemin).
- Les 3 boites et la capture avant/apres ont ete REGARDEES : lisible. Collision inchangee (`:` est libre comme le bois, 2 cases de large, BOURG-02 non touche : ses lignes 14-15 sont deja de la route).
- `gendarme.gbc` et `docs/captures/*` restaures.

## Suppose / non verifie
- Pas essaye sur console ni par un enfant : on ne sait pas si l'habitant et le chemin suffisent. Les textes ne sont pas relus par l'auteur. `lint_gbc_dialogue` non utilise (tools/textes.py refuse deja > 18 car. et > 3 lignes).
- Un joueur qui entre dans le bois et file vers l'est (guinguette) peut ne pas passer pres de l'habitant. Le chemin visible aide, pas de garantie.
- Realisme (a verifier) : un habitant qui se promene dans le bois et indique la brigade du village voisin « a pied, pas loin ».

## Ajoute sans demande
- Le changement visible du chemin (demande de l'auteur transmise ensuite, minimal : 2 + 22 cases). Raccord avec BOURG-02 : sa route finit deja par deux voies (lignes 14-15) face au chemin : rien a changer.
- 1 test sur le dessin du chemin dans les donnees.
- Captures de la route : `docs/archive/captures-brigade/`.

## Texte ajoute (a relire par l'auteur)
```
[indice_brigade] Habitant
La brigade ? C'est
au village voisin.
Pas loin d'ici !
---
Passe par le bas
du bois, à gauche.
Suis le chemin.
---
Puis va tout droit
dans la rue.
Bonne balade !
```
