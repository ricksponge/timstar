# LIEUX1 : trois missions de l'eleve dans trois lieux nouveaux (jalon 6)

## Ce que ca apporte
Trois missions de plus pour Timothee (35, 36, 37), chacune dans un ecran neuf, sans AUCUNE tuile neuve et sans AUCUN objet cree : « Le CDI »
(MOU-13), « Ma permanence » (MOU-14), « Un livre court » (la mediatheque, INT-14). Un nouvel episode de l'eleve les range : `eleve_07_les_lieux_calmes`.

## Ce qui a change
- Ecrans : `donnees/ecrans/mou-13.txt` (CDI, copie de MOU-12), `mou-14.txt` (permanence, copie de MOU-10), `int-14.txt` (mediatheque) ;
  `mou-09.txt` (la porte A11 s'ouvre sur MOU-13), `bourg-10.txt` (la porte de la mediatheque mene a INT-14).
- Missions : `donnees/missions/le_cdi.txt` (35), `ma_permanence.txt` (36), `un_livre_court.txt` (37).
- Scripts : `donnees/scripts/le_cdi.asm`, `ma_permanence.asm`, `un_livre_court.asm` (banque 33). Textes : `donnees/textes/le_cdi.txt`, `ma_permanence.txt`, `un_livre_court.txt`.
- `donnees/drapeaux.txt` : 12 drapeaux propres a l'eleve + 3 de reserve (voir plus bas), ajoutes a la fin. `donnees/episodes/aventures.txt` : episode 7.
- `src/script_eleve.inc` : TROIS lignes `aiguiller` dans `autres_missions` (la liste unique des missions de l'eleve, demandee par le directeur).
- Test : `tools/tests/test_lieux1.py` (10 tests). Tests existants adaptes (le contenu a grandi, rien d'autre) : `test_habitants.py` et `test_ecran.py` (la place libre de l'ecran d'essai passe de $7000 a $7C00 : la banque 6 des ecrans deborde maintenant $7000), `test_carnet_episodes.py` (7 episodes finis au lieu de 6 en dur), `test_episodes.py` (15 vrais episodes, 7 pour l'eleve), `test_ordre_libre.py` (« au moins 19 missions » au lieu de 19 : eviter un conflit a chaque lot). Captures : `docs/archive/captures-lieux1/` (nouveaux ecrans, dialogues, ecrans de fin).

## IMPORTANT : ecarts avec la demande (a decider)
1. **Les portes A11 et A13 de MOU-09 ne sont pas « decoratives »** : les missions « Les trois portes » (12) et « Lire le panneau » (31) les lisent
   (plaques A11/A12/A13, tests `test_paquet_a`, `test_b3`) et la mission 31 dit que la porte A13 reste fermee (« C'est ici, entrez ! »).
   Remplacer leurs plaques par « CDI » / « PERM » casse ces deux missions et leurs tests (« si ajouter la mission N+1 oblige a modifier la mission N,
   le decoupage est mauvais »). J'ai donc : (a) ouvert **A11 sur le CDI SANS changer la plaque** (le CDI est la salle A11, la plaque dit toujours A11) ;
   (b) mis la permanence **derriere le CDI** : porte du fond du CDI, sous une plaque « PERM » de 4 cases (lettres p_p, p_e, p_r, p_m : elles existent, elle tient
   et se lit bien, voir `lieux1-cdi-entree.png`). A13 reste fermee. Si l'auteur veut la lettre : c'est un changement de 2 lignes dans mou-09, mais il faut alors reecrire les missions 12 et 31.
2. **La plaque du CDI n'affiche donc pas « CDI »** (elle dit A11). Raison ci-dessus.
3. **B6 : la mediatheque (INT-14), pas le CDI.** Mamie Myriam est du jeu de personnages « ville », le CDI est « college » : pas ensemble. INT-14 : j'ai pris
   le numero 14 de la serie INT (les numeros INT-12 a 16 etaient libres ; l'agent du foot peut en prendre un : a l'integration, verifier). Objet : `co_carte_mediatheque`
   (existe deja, jamais donne jusque-la : aucun objet cree). La porte de BOURG-10 (colonnes 12-13) est a la ligne 6 (bas de la porte dessinee), pas 5.
4. **A l'etage** (et non au rez-de-chaussee du plan d'origine) pour le CDI et la permanence : MOU-09 est l'etage.
5. Le prompt demandait de ne toucher que `donnees/` et `docs/captures/` : j'ai aussi touche `src/script_eleve.inc` (3 lignes, demandees par le directeur)
   et ajoute `tools/tests/test_lieux1.py` (demande par le directeur). A verifier par la session principale.
6. Episode 7 : titre « Les lieux calmes », saison « octobre ». Le badge d'episode existant `el_ep07` s'appelle « Un jour de monde » (objets.txt) : il ne correspond pas au titre.
   Je n'ai pas touche aux objets.

## Chiffres, avant -> apres (mesures par `tools/budget.py`, `tools/dessins.py`)
- Tuiles, zone interieur : 169 sur 192 -> 169 sur 192 (**0 tuile neuve**) ; 180 blocs -> 180.
- Banque 0 : 4 797 octets libres -> 4 788 (seuil 2 048). Banque 6 (ecrans) : 4 799 libres -> 3 494. Banque 33 (scripts) : 9 462 libres -> 7 672.
- Textes : banque 11 pleine (0 libre) -> 63 libres ; banque 12 : 6 372 -> 3 795 libres (le remplissage se redistribue ; rien n'a deborde).
- Drapeaux propres a l'eleve : 85 -> 100 (+15 = 12 utiles + 3 de reserve). Il en reste 23 dans la zone propre (127 - 100 - 4 du moteur) avant l'agent du foot.
- Objets : aucun cree (el_cdi, el_acc_etiquette, co_carte_mediatheque existaient).

## Verifie (mesure)
- `make clean && make` : sans erreur. `verifier.py` : NUMEROS COHERENTS.
- `test_lieux1.py` : 10 tests, 0 en echec, aux vraies touches (marcher jusqu'a la porte, la pousser, parler, lire, choix) : le lieu, l'offre, « Plus tard » puis « Oui »,
  la mission commencee, les points (4), l'objet recu (avant l'ecran de fin), la mission finie (niveau 3), le coffre, le compteur (1 sur 22), les textes (18 car., aucun mot medical).
- Controle « on retire le changement, le test echoue » : sans `donner_objet OBJET_EL_CDI` -> `le_cdi_parcours` echoue ; sans `poser DR_PERM_PLACE` -> les 2 tests de la permanence echouent ;
  sans la porte de BOURG-10 -> `make` REFUSE (les portes ne vont pas : l'outil des cartes le dit).
- Captures regardees : CDI, permanence, mediatheque, une boite de dialogue de chaque. Lisibles.

- Suite complete EN TRANCHES (5 tranches, 2 coeurs) : apres les 5 adaptations ci-dessus, 0 echec (tranches 1, 5 propres ; les echecs des tranches 2 a 4 venaient tous de la place $7000 et des listes en dur, rejoues propres).
  Non rejoue d'un seul bloc `make test`.

## Suppose / non verifie
- Les textes ne sont pas relus par l'auteur. `lint_gbc_dialogue` (serveur narrative-timstar) : OK sur les textes essayes ; `check_continuity` rend 0 drapeau (il ne lit pas ce depot : ce resultat ne prouve rien).
- Realisme (a verifier) : un CDI et une permanence a l'etage du meme batiment, la permanence accessible par le CDI ; la fiche d'emprunt « deux semaines » ; Karim comme surveillant de permanence.
- Pas essaye sur une vraie console ni un autre emulateur.

## Ajoute sans que ce soit demande
- 3 drapeaux de reserve (`reserve_jonction`, `_2`, `_3`) : la plage de « Un livre court » ne peut pas traverser la jonction des deux zones de drapeaux (T101). Si l'autre agent
  ajoute des drapeaux avant les miens, ou si l'ordre des fusions change, **la jonction bouge** : `make` refusera et dira quoi faire (adapter le nombre de reserves).
- Declencheurs de lecture (etageres, tables) et les textes « avant la mission / j'ai deja mon livre ».
