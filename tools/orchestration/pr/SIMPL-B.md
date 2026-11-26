# SIMPL-B : cinq missions simplifiees (26 novembre 2026)

Branche `claude/simpl-B-karim` (dossier /tmp/wt-simpl-B-karim). Ni commit, ni fusion. Decision de l'auteur : cadeau pour un enfant de 10 ans, 3 etapes au plus,
parler a la personne LANCE la mission (plus de « Oui / Plus tard »), aucun echec, un indice a la 3e relance. Contenu seul : `donnees/` et `tools/tests/`.
Aucun numero de plus (etat, commande, drapeau, mission, banque, octet de sauvegarde, objet) ; `src/` et `tools/` hors tests : non touches. 31 missions, seuil de fin 22 : inchanges.

## Ancien -> nouveau parcours (une ligne par mission)
- **Les trois portes (12)** : Hugo, lire les 3 plaques (points a chaque plaque), Hugo « Merci » + question « A13, quelle porte ? » (3 reponses) + « il cherche avec nous » au 2e retour
  -> **Hugo lance, lire la plaque A12 (A11 et A13 disent « Ce n'est pas A12 », sans point), retour Hugo : merci, fin.** Plus de question, plus de « cherche avec nous ».
  Indice (3e retour sans avoir lu A12) : *« Le 2, c'est la 2e / porte : celle du / milieu. Lis-la ! »* (puis la consigne). Points 1 + 2 + 1.
- **Le bon chemin (27)** : porte de papa/maman, passage, panneau, grille (4 etapes) -> **3 etapes : le depart, le passage pieton, la grille.** Le panneau du college dit son mot, ne compte plus.
  La grille finit toujours la mission et donne le point du passage si on l'a saute. Indice (3e retour sur sa porte de depart) : papa *« Va vers le haut : / le passage piéton, / puis la grille. »* ; maman *« Va à gauche : / le passage piéton, / puis la grille. »*. Points 1 + 1 + 2.
- **Quatre adultes (28)** : Samia (qui demandait « Tu as une minute ? ») puis Karim, Lise, Mme Chartier -> **Samia lance sans question, puis Karim, Lise, Mme Chartier dans l'ordre libre, sans retour chez Samia, le dernier vu finit sur place.**
  Le carnet n'a plus que 3 etapes : « Samia, à la grille », « Autres adultes », « Dernier adulte » (au lieu de 4 adultes nommes). Les 4 cartes d'objet sont gardees. Indice (3e retour chez Samia, ou 3e fois chez un adulte deja vu) : le prochain adulte pas vu, Karim *« Karim est au hall, / porte de gauche / dans la cour. »*, Lise *« Lise : son bureau, / au hall, tout en / haut à droite. »*, Mme Chartier *« Mme Chartier est / en A12, à l'étage. / Escalier du hall. »*.
- **Le mot de retard (14)** : Samia (offre), Karim (mot), Mme Chartier **avec une question** « Tu as un mot ? » (3 reponses, toutes bonnes, meme resultat) -> **Samia lance, Karim, Mme Chartier : elle remercie et dit « Tu peux t'asseoir », fin. La question est RETIREE (inutile).** Indices : Samia (pas de mot) *« Va dans la cour, / porte de gauche : / Karim t'attend. »* puis son rappel ; Karim (mot en main) *« Ta classe, A12, / est à l'étage : / escalier à droite. »* puis son rappel. Points 1 + 1 + 2.
- **Le plan du hall (6)** : Karim (offre « Tu as un moment ? ») puis TROIS endroits (tableau A12, comptoir du self, bureau de Lise) puis retour -> **Karim lance, UN seul endroit (le bureau de Lise, la porte en haut a droite du hall), retour Karim.** Le tableau et le comptoir gardent leur declencheur mais ne comptent plus (un simple mot). Indice (3e retour chez Karim sans etre alle chez Lise) : *« Lise : la porte / en haut du hall, / côté droit ! »* puis le rappel. Points 1 + 2 + 1.
- **Aiguillages (`perso_samia.asm`, `perso_karim.asm`)** : tous les `proposer_offre` sont devenus `proposer_reporte` (aucune question). La garde « On change de mission ? » (`autres_missions`) est gardee telle quelle. Les listes restent coherentes (memes lignes `aiguiller`, memes missions, meme ordre : Samia = la visite, Quatre adultes, Le mot de retard ; Karim = Oser demander, A qui parler ?, Karate, Le plan du hall).

## Fichiers ecrits
`donnees/scripts/{trois_portes,bon_chemin,quatre_adultes,mot_de_retard,le_plan_du_hall,perso_samia,perso_karim}.asm` ; `donnees/textes/{trois_portes,bon_chemin,quatre_adultes,mot_de_retard,le_plan_du_hall}.txt` ; `donnees/missions/{bon_chemin,quatre_adultes,mot_de_retard,le_plan_du_hall}.txt` (etapes et notes du carnet ; `trois_portes.txt` n'a pas change : 3 etapes deja) ;
tests : `tools/tests/test_simpl_b.py` (NOUVEAU, 11 tests) et mises a jour de `test_paquet_a.py`, `test_sac_chemin.py`, `test_quatre_coin_recre.py`, `test_paquet_a3_a9.py`, `test_episode9.py`, `test_ordre_libre.py`.

## Verifie (MESURE)
- `make clean && make` : ok ; `verifier.py` : NUMEROS COHERENTS ; budget banque 0 non touche (aucun fichier de `src/`).
- Tests (jouent les missions aux vraies touches), **0 echec** a la fin : test_simpl_b 11 ; test_paquet_a 15 ; test_sac_chemin 8 ; test_quatre_coin_recre 11 ; test_paquet_a3_a9 15 ; test_episode9 22 ; test_ordre_libre 9 ;
  puis voisins : ordre_libre, aiguillage, cinq_lieux, college, visite, b3, signal (52) ; finitions, lieux1, lea, karate, parc, donner_objet, missions_libres, relance, croisements, sauvegarde, habitants, collection, palette_heros (157) ; **fin_a_pied**, bourg, acces_bourg, ecran (20 ; la fin du jeu jouee a pied avec les 31 missions passe, les PLANS de `tools/solution/captures.py` n'ont PAS eu besoin de changer) ; rejouer, episodes, carnet, table_textes, accent, place_drapeaux, drapeaux, scripts_missions, textes, missions, budget, signal (199). **Pas la suite complete** (consigne).
- Chaque mission : `test_simpl_b` verifie ≤ 3 lignes `etape`, ≤ 3 etapes vues en jouant, aucune offre ni choix du debut a la fin, mission finie niveau 3 ; et l'indice : retours 1 et 2 sans indice, 3 et 4 avec, la mission se finit apres. Mutation controlee : retirer `relance .indice` de Hugo fait echouer `test_les_trois_portes_indice_a_la_3e_relance`.
- Les captures du carnet (agenda) montrent les nouvelles etapes sur une ligne (« Passage piéton », « Lise, son bureau »). « Le dernier adulte » (17 car.) passait a la ligne : renomme « Dernier adulte » / « Autres adultes » (14 car.).
- Tous les textes : 18 caracteres au plus par ligne (l'outil et `verifier_textes`), aucun mot medical.

## Non verifie (suppose)
- Pas de jeu sur mGBA ni sur console ; pas relu par l'auteur. Les boites des indices n'ont pas ete regardees en capture (seulement leur longueur).
- Les indications « porte de gauche dans la cour », « en haut a droite du hall », « escalier a droite », « vers le haut / a gauche » viennent des cartes (`donnees/ecrans/mou-*.txt`), pas d'un parcours a l'ecran : **(à vérifier)**.
- Le test de relance joue des retours dans le MEME ecran ; le compteur est un seul octet pour tout l'ecran (voir RELANCE.md) : deux indices dans un meme ecran se partagent le compte.
- Les pages `docs/solution/*.md` de ces 5 missions decrivent l'ancien parcours (non reecrites, non regenerees : consigne). `tools/solution/captures.py` : PLANS inchanges ; `les_trois_portes` y a `reponses=[2]` maintenant inutile (aucune question), sans effet.

## Ajoute sans demande
- Rien de visible hors des 5 missions. Deux textes d'indice pour « Le bon chemin » (papa, maman) car le chemin n'est pas le meme.
- `test_ordre_libre` : une fonction `reporter()` (pose a la main les drapeaux « plus tard », que le joueur ne peut plus poser chez Karim et Samia) ; 4 tests changes en consequence.

## Points a decider par l'auteur
1. **Ordre force chez Samia et chez Karim.** Sans question, Samia lance toujours la premiere mission pas finie (la visite, puis Quatre adultes, puis Le mot de retard) et Karim aussi (Oser demander, A qui parler ?, Karate, Le plan du hall). Aucune n'est bloquee : on les finit l'une apres l'autre, et on peut changer par « On change de mission ? ». Le « Plan du hall » est la 4e de Karim.
2. **« Quatre adultes » : 3 etapes dans le carnet, mais 4 conversations** (Samia + 3 adultes). Si l'auteur veut 3 conversations : Samia + 2 adultes (titre « Trois adultes », une carte d'objet de moins) : c'est un changement de contenu, pas de moteur.
3. `plan_salle` / `plan_self` / `portes_aide` / `portes_plaque` / `chemin_panneau` : drapeaux gardes (on ne retire rien) mais plus poses par aucun script. Il y a donc 5 drapeaux de l'eleve inutilises (a rendre un jour).
4. Karate pose toujours sa propre question « Oui / Plus tard » (`karate.asm`, hors de mes missions).
