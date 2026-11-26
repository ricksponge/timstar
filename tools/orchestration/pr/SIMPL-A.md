# SIMPL-A : « Passer la grille » et « Le vestiaire » en 3 etapes (26 novembre 2026)

Branche `claude/simpl-A-visite`. Pas de commit, pas de fusion. Decision de l'auteur : 3 etapes au plus, parler lance la mission (plus de « Oui / Plus tard »), aucun echec, indice a la 3e relance.

## Ancien parcours -> nouveau parcours
- **Passer la grille** (mission 10) : Louane (offre « Tu as un moment ? ») -> panneau -> Samia (offre) -> Malo = 4 etapes. **Maintenant** : Louane LANCE la mission en parlant (sans question) -> Samia -> Malo (« Qu'est-ce que tu vois ? », toutes bonnes reponses, fin). Etapes : « Louane, au parvis » / « Samia, à la grille » / « Malo, dans la cour ». Louane, Samia et Malo la lancent tous les trois sans question. Le panneau se lit encore, sans rien changer. 3 points, seuils 2 3 : inchanges. Indice (3e retour de suite) : Louane « Samia est à la / grille. Marche / vers le haut. » ; Samia « Malo est dans la / cour. Passe la / grille, en haut. » ; Malo (Samia pas vue) « Samia est en bas : / sors de la cour / par le bas. ».
- **Le vestiaire** (mission 38) : Malo (offre Oui / Plus tard) -> Malo au vestiaire (question) -> banc -> Malo (conclusion) = 4 etapes. **Maintenant** : Malo LANCE la mission en parlant (sans question) -> Malo au vestiaire (« Ton sport ? », toutes bonnes, il dit de poser le sac) -> un banc : le sac, Malo dit merci, l'autocollant, fin SUR PLACE. Etapes : « Malo, la cour » / « Malo, vestiaire » / « Un banc, vestiaire ». 4 points, seuils 1 1 : inchanges (cour 1, reponse 1, banc 2). Indice : Malo (cour) « Regarde en haut : / la porte EPS est / au milieu du mur. » ; Malo (vestiaire) « Il y a quatre / bancs. Lis-en un / avec A. Simple ! ».

## Fait
- Scripts : `src/scripts_visite.asm` (VisiteDebut donne le 1er point + etape 2 ; panneau sans effet ; Samia sans branche « panneau » ; `relance` chez Louane, Samia, Malo), `donnees/scripts/le_vestiaire.asm`, `perso_louane.asm` et `perso_samia.asm` (`proposer` direct a la place de `proposer_offre` pour la grille), `perso_malo.asm`.
- Donnees : `donnees/missions/visite.txt` (etapes, note 1), `le_vestiaire.txt` (3 etapes) ; textes `visite.txt` (5 textes retires, 4 ajoutes) et `le_vestiaire.txt` (3 retires : offre, offre_non, banc_deja ; 2 ajoutes : 2 indices ; `vest_debut` reprend « On a sport demain »).
- Malo : une priorite ajoutee, car le vestiaire ne se refuse plus : la grille finie et les cinq lieux pas commences, Malo propose d'abord les cinq lieux (sinon le vestiaire, lance d'office, les aurait caches derriere lui). « Plus tard » aux cinq lieux leve `visite_grille_plus_tard` (drapeau libere : la grille ne se propose plus), pour que le tir au but et le vestiaire restent atteignables ; le tour baisse ce drapeau.
- Tests : nouveau `tools/tests/test_simpl_a.py` (8 tests : donnees <= 3 etapes de 18 caracteres ; parcours en 3 etapes sans question ; indice a la 3e relance, pas avant, chez Louane / Samia / Malo, cour et vestiaire ; Malo lance le vestiaire). Mis a jour : `test_visite`, `test_vestiaire`, `test_ordre_libre`, `test_b3`, `test_foot` (1 attendu : etape 2), `test_sauvegarde_auto` (le panneau n'ecrit plus ; on eteint apres Samia), `tools/solution/captures.py` (PLANS de mes deux missions : plus de panneau, plus de 4e pas).

## Verifie (mesure)
- `make clean && make` : ok ; `verifier.py` : NUMEROS COHERENTS. Aucun etat, drapeau, octet de sauvegarde ni commande de plus.
- Modules joues, 0 echec : test_simpl_a, test_vestiaire, test_visite, test_cinq_lieux, test_relance, test_b3 (derniere passe, 72 s) ; avant cela, test_ordre_libre, test_foot, test_sauvegarde_auto, test_college, test_paquet_a3_a9, test_episode9, test_quatre_coin_recre, test_lieux1, test_missions_libres ; test_fin_a_pied (31 missions a pied dans un ordre libre), test_fin_jeu, test_textes, test_missions, test_scripts_missions, test_aiguillage, test_signal, test_drapeaux, test_episodes (122 tests, 158 s).
- Controle : sans la ligne `relance` de Louane, le test d'indice echoue (« 2e relance : obtenu compteur 0, attendu 2 »).

## Non verifie (suppose)
- La suite complete n'a pas ete lancee (consigne). Pas de `make test-wram`. Pas de vraie console ni d'ecoute/lecture a l'ecran des textes (relire : « Samia est à la grille. Marche vers le haut. »).
- `tools/solution/captures.py` modifie mais pas lance : la page `docs/solution` des deux missions est a regenerer (elle parle encore de panneau, de question, de 4 etapes).
- Le comportement de `visite_panneau` : le drapeau est maintenant leve au lancement (il ne dit plus « panneau lu ») ; il est garde pour ne rien renumeroter.

## Ajoute sans demande
- La priorite des cinq lieux chez Malo et la reutilisation de `visite_grille_plus_tard` (voir plus haut) ; `vest_plus_tard` et `visite_*_plus_tard` de la grille ne servent plus (restent declares).
- Le test `test_ordre_libre` accepte une ligne `sinon DR_VISITE_GRILLE_FINI, .hors_visite` (une priorite, pas une garde).
- `test_ordre_libre` : `test_le_mot_de_retard_se_joue_sans_quatre_adultes_ni_la_visite` devient `..._sans_quatre_adultes` (la visite n'est plus une offre de Samia).

## A savoir pour la suite
- Consequence de « parler lance » : un personnage qui porte plusieurs missions lance la 1re pas finie, sans « Plus tard » : Louane et Samia lancent la visite avant Aider Louane / Quatre adultes ; Malo lance le vestiaire apres le foot (sa propre question, voir SIMPL-B). Si SIMPL-B rend le foot direct aussi, Malo ne mene a la visite qu'avec la priorite de `MaloAiguillage` (la visite d'abord) : a garder.
- Les cinq lieux demandent encore « Je te montre cinq lieux utiles ? Oui / Plus tard » (`.debut2` de `Script_VisiteMalo`, ticket CINQLIEUX, non touche comme demande) : c'est la seule question restante de la visite. A retirer par le ticket qui s'en charge ; il faudra alors retirer la ligne `poser DR_VISITE_GRILLE_PLUS_TARD` de `.nonLieux` et la priorite de Malo.
- `PROVISOIRE` : aucune ligne ajoutee ni retiree (celles de `src/scripts_visite.asm` restent, ticket « changement d'ecran en script »).
