# T102 (GitHub #229) : le moteur du nouveau jeu (etape 2 sur 3, partie MOTEUR)

Branche `claude/t102-brancher`. Ce fichier ne couvre que le moteur (src/, tools/) ; les textes, scripts et declencheurs sur les ecrans sont
dans la branche contenu (`/tmp/wt-t102-contenu`). L'integrateur reunit les deux.

## Ce qui est fait
1. **Compteur « n sur 51 »** : `BarreCompter` (src/carnet/barre.asm) compte les 51 drapeaux `DR_LU_A01` a `DR_LU_D13` (deux suites de numeros :
   48 propres A01-C12, 3 communs C13-C15 ; constantes `LU_*` en tete de barre.asm). Un point lu leve son drapeau a la 1re lecture : relire ne compte pas.
   **Le seuil vient d'UN endroit** : `FIN_POURCENT` (70, src/episode.asm) et `LU_NB` ; `LU_SEUIL` = (51 x 70 + 99) / 100 = **36**. Le nouveau pourcentage
   REMPLACE l'ancien calcul sur les missions : `FinJeuControler` (episode.asm, inchange) lit le meme `BarreCompter`. A la 36e lecture : `Script_FinDuJeu`
   (fin douce, lettre, ecran du tresor), une seule fois (drapeau `DR_ELEVE_AVENTURE_FINIE`). Aucun texte de la fin touche (diff vide sur lettre.txt, tresor.txt).
2. **B ferme le dialogue** a n'importe quelle boite (src/dialogue.asm, `DlgFermer`) : pendant l'ecriture comme a l'attente. Le script reprend a la ligne
   d'apres : `dire` / `poser DR_LU_xx` pose donc le drapeau meme si on ferme avant la fin. Le choix de reponse garde son B de T68 (relire) : le nouveau jeu n'a aucun choix.
3. **Menu Start a 4 pages** (src/carnet.asm) : Progression (`decouvertes.asm`, sans liste), Carte (inchangee), Le but du jeu (`src/carnet/but.asm`, nouveau),
   Reglages (inchangee ; son titre reste « Réglages », sa ligne interne « Options » aussi). « n/4 » en bas.
4. **Aucun numero de plus** : zero commande de script, zero etat, zero banque, zero octet de sauvegarde. Constantes ajoutees : `CARNET_NB_PAGES` 3 -> 4,
   `CARNET_PAGE_BUT` = 2 (`CARNET_PAGE_REGLAGES` passe de 2 a 3), et des `DEF` de calcul (`LU_*`).

## A faire par l'integrateur (PROVISOIRE-T102)
- La page « Le but du jeu » lit `TEXTE_PAGE_BUT` (src/carnet/but.asm), aujourd'hui `TEXTE_PROVISOIRE_T102_BUT` (donnees/textes/provisoire_t102.txt : les 12 premieres
  lignes du texte de l'auteur). Quand l'agent contenu ajoute `TEXTE_BUT_DU_JEU` : changer la ligne `DEF TEXTE_PAGE_BUT EQU ...` et **supprimer provisoire_t102.txt**.
  Attention : « Le but du jeu » de hors-points.txt fait 15 lignes ; une boite fait 3 lignes et un texte 4 boites : 12 lignes au plus. La page, elle, en montre 15 rangees
  (4 boites + 3 rangees blanches) : le texte final doit tenir en 4 boites de 3 lignes (a decider avec l'agent contenu).
- Le test `test_la_page_le_but_du_jeu_montre_son_texte_boite_par_boite` lit le nom du texte dans but.asm : il suit le changement tout seul.

## Tests
- **Neufs** : `tools/tests/test_lecture_compteur.py` (9 tests) : 51 drapeaux en deux suites et seuil lu a un endroit ; chaque drapeau fait monter le compte de 1 (de 0 a 51) ;
  un point relu ne compte qu'une fois ; **35 lectures = pas de fin, la 36e = fin (fin douce, lettre, tresor), une seule fois** (3 points lus apres : rien ne se rejoue) ;
  **B ferme a la 1re, 2e, 3e boite** (+ pendant l'ecriture) ; menu a 4 pages (tour dans les deux sens, titres, « n/4 ») ; page Progression : « n sur 51 », barre (0, 7, 36, 51), repere ;
  page Le but du jeu : le texte, boite par boite. Ils lancent des scripts ecrits a la main (`dire` / `poser` / `fin`) avec `LancerScript` : le moteur est teste sans attendre le contenu.
- **Garde-fou de place** (`test_place_drapeaux.py`) : 0 libre (mesure : 188 sur 188, les 48 drapeaux de lecture tiennent, 51 propres non). Abaisse de 40 a 0 ; il REMONTERA a 40 a l'etape 3
  quand les 140 drapeaux des anciennes missions partiront.
- **Exclus** : `tools/tests/ancien_jeu.txt`, lu par `tools/tests/lancer.py` (un nom par ligne + la raison ; `module.*` = tout le module). **41 tests exclus** (30 tests + les 11 du module test_carnet_decouvertes) ; 896 tests lances, 0 echec (937 en tout = 928 d'avant + 9 neufs). Mesure en 4 tranches, deux a la fois, 2 coeurs : 155 + 123 puis 195 + 121 s (environ 350 s de mur, 594 s en tout).
  Chaque test a ete ajoute apres lecture de son echec (tous : compteur 0 sur 51, fin non gagnee par les missions, B ne relit plus, 4 pages).
- `lancer.py` : un module qui ne s'importe plus est maintenant un ECHEC (avant : le lanceur s'arretait net) ; une ligne de l'exclusion dont le test n'existe plus est signalee.
- `tools/budget.py` : la section `CarnetPageBut_*` est rangee dans les modules (sinon `test_budget` echouait).

## Retire (devenu inutile) et banque 0
- `BarreLire`, `wBarreEntree`, `wBarreTitre`, `wBarreListe`, `wBarreBase`, `wBarreRang`, les variables et routines de la liste de phrases (`DecInit`, `DecTouches`, `TableDecouvertes`...) :
  la page n'a plus de liste. `donnees/textes/decouvertes.txt` n'est plus lu par rien (etape 3 : a retirer). L'appel `DecInit` de demarrage.asm est retire.
- **Banque 0 : 5058 octets libres avant, 5090 apres** (mesure `tools/budget.py`). Le corps de la page Progression est en banque 21 ; `but.asm` : entree + `ButEcrireTexte` en banque 0
  (elle lit une donnee d'une autre banque : regle 4 de CLAUDE.md), corps du titre en banque 21.

## Ce qui reste a voir
- **Ancienne sauvegarde (mesure)** : les anciens drapeaux de missions (141 poses a la main) laissent le compteur a **0 sur 51** (les numeros 80 a 127 et 44 a 46 n'etaient pas pris avant).
  Un `DR_ELEVE_AVENTURE_FINIE` deja leve (partie finie) empeche la fin de se rejouer. Pas de migration.
- Non verifie : mGBA et vraie console ; une partie entiere a pied avec les vrais textes et declencheurs (attend la branche contenu) ; le rendu de la page « Progression » (grande zone blanche
  sous le repere : decision de l'auteur, pas de liste) ; le son.
