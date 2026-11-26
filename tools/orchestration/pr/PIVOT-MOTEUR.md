# PIVOT-MOTEUR : le moteur ne parle plus de missions reussies (26 novembre 2026)

Branche `claude/pivot-moteur` (partie de `claude/pivot-textes`). Seuls des TEXTES affiches changent : aucun etat, drapeau,
commande de script, octet de sauvegarde, nom de constante ou d'etiquette.

## Ce qui change (texte affiche)
| Fichier | Avant | Apres |
|---|---|---|
| src/intro.asm ecrans 5 et 6 | « Timothee, c'est toi. » / « Fais des missions. Trouve les indices. » | comme donnees/interface/intro/textes.txt : « ... Tu vas au college. » / « Parle aux gens. Decouvre des choses utiles. » |
| src/fin_mission.asm | « Mission terminee », « Cheffe Marchand », Travail correct / Bon travail / Excellent travail | « Chose apprise ! », « En bref : », les 3 niveaux = « Bien vu ! » |
| src/episode.asm (fin d'episode) | « Episode termine », « A suivre », 3 libelles de note | « Chose apprise ! », « La suite arrive », 3 niveaux = « Bien vu ! » |
| src/choix.asm + donnees/interface/choix/textes.txt | « Termine » (aventure finie) | « Tout vu » |
| src/karate.asm | « Bravo ! » | « Bien joue ! » |
| src/foot.asm | « Bravo, 5 tirs ! » | « 5 tirs, bien joue! » (18 caracteres) |

« Cheffe Marchand » est la cheffe qui signe le bilan chez le gendarme et l'educatrice : remplacee par un mot neutre.
Quand ces ecrans s'affichent : l'ecran de fin de mission et la fin d'episode viennent des scripts (SC_FINMISSION, CmdFinEpisode),
donc ils sont encore joues si un script les appelle ; la logique n'est pas touchee. Pour l'eleve (Timothee) ni note ni signature
n'etaient deja montrees.

## Tests adaptes
- `outils.py` : nouvelle fonction `texte_source(fichier, etiquette)` (lit un texte du jeu dans src/, plus de copie).
- test_missions, test_episode_ecrans, test_visite, test_foot : lisent les textes changes avec `texte_source`.
- test_intro : « college » n'est plus un mot interdit (l'ecran 5 dit « Tu vas au college. »). C'est un ASSOUPLISSEMENT, voulu :
  le mot est generique ; « romain », « plessis », etc. restent interdits. Le test lisait deja le fichier de textes (pas de copie).
- test_choix_heros lisait deja donnees/interface/choix/textes.txt : il suit le fichier.
- Nouveau : tools/tests/test_pivot_mots.py (4 tests : chaines de src/ sans « Mission/Travail/Bravo/Excellent », trois libelles
  identiques, intro 5 et 6 = fichier, ecran de fin JOUE a 0, 2 et 4 points sans mot interdit).

## Mesure / suppose / non verifie
- Mesure : make clean && make ; verifier.py = NUMEROS COHERENTS (0 erreur) ; suite complete en 4 tranches, 943 tests, 0 echec
  (tranches de 4 min 30 a 6 min 22, deux a la fois sur 2 cœurs).
- Mesure : captures dans docs/archive/captures-pivot/ (intro 5, intro 6, « Chose apprise »).
- Non verifie : la lisibilite sur une vraie console ; l'ecran d'episode et l'ecran de choix avec « Tout vu » n'ont pas de capture
  (testes par lecture des rangees seulement).
- Reste visible (non change, a decider) : les TROIS ETOILES de l'ecran de fin (gendarme, educatrice) sont encore un grade visuel ;
  « Episode N » (carton, choix) ; « Record : » et « Coups : » des mini-jeux (score de mini-jeu, pas de mission) ; les bilans des
  fichiers donnees/missions/*.txt (ex. « Tout est juste ! ») restent a l'autre chantier ; le test et les noms internes parlent
  encore de « niveau », « points ».
- src/carnet/* et carnet.asm : non touches.
