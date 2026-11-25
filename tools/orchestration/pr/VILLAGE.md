# VILLAGE : le village du gendarme, village voisin a pied (jalon 6, decision de l'auteur du 25 nov. 2026)

## Fait
1. **Liaison a pied BOURG-02 est <-> BOURG-16 ouest** (`donnees/ecrans/bourg-02.txt`, `bourg-16.txt`). Pour que les deux bords coincident
   (l'outil refuse sinon) : buisson `B` en (19,12) et (19,13) de BOURG-02, et en (0,6), (0,7), (0,16) de BOURG-16 (les cases 6 et 7 :
   l'outil les a refusees en plus de la 16 ; elles n'ont aucune autre fonction). Passage restant : **2 cases** (lignes 14 et 15).
   0 tuile neuve. Les 3 portes vers INT-04/05/06 : non touchees.
2. **Carte du carnet et voyage rapide pour l'eleve** : `src/carnet/page3_donnees.inc` (constante `MASQUE_VILLAGE` = gendarme + eleve, pour les 4 `CARTE_LIEU`
   et les 4 `CARTE_TRAIT`), `src/voyage.asm` (2 lignes `VOYAGE_POINT HEROS_ELEVE` : brigade, rue). Aucun code, aucune sauvegarde changee, aucune banque touchee.
   L'eleve a maintenant 5 points de voyage (limite VOY_MAX = 6 : il en reste UN pour l'arret de tram).
3. **Passages `bas` murés** : `donnees/tuiles/bourg.txt`, `trou_haie`, `dessous_banc`, `dessous_barriere` passent en `solide`. Code moteur et outil
   (`HerosTypeBloque`, `passages_bas`) intacts. Les tests de mecanique de test_heros jouent sur une COPIE jetable du jeu ou les trois blocs sont remis
   en `bas` (`jeu_avec_passages_bas` : copie de l'arbre + `make`, ~15 s).
4. **Tests** :
   - `test_croisements.ecrans_du_village` lit maintenant `donnees/village.txt` (BOURG-01, 02, 04, 06, INT-01, INT-02) au lieu de « zone bourg + ce qu'on atteint a pied »
     (qui aurait classe le bourg de l'eleve BOURG-09 a 16 dans le village). Deux tests adaptes : `test_le_controle_de_la_table_mord` (l'ecran « hors village »
     est pris dans les donnees : avec une porte, sans jeu de tuiles a lui).
   - `test_acces_bourg` : 2 tests de plus, a pied (BFS sur les bords lus dans les donnees, sans teleportation) : (a) la liaison franchie dans les deux sens, avec capture des deux
     bords ; (b) de bout en bout, du parvis MOU-05 jusqu'a la brigade (on entre dans INT-01 et on en sort), la place de la Mairie, puis le retour au parvis ;
     et, sur la partie jouee a pied : la carte du carnet montre brigade, rue, mairie (pas l'ecole, jamais vue) et le voyage rapide propose brigade et rue.
   - `test_carnet_carte.test_l_eleve_voit_le_village_voisin_sur_sa_carte`, `test_voyage.test_l_eleve_voyage_jusqu_au_village_voisin` (le voyage amene l'eleve dans la rue).
   - `test_bourg` (anneau de 4 ecrans ferme a l'interieur, BOURG-02 est = BOURG-16), `test_voyage` (liste de l'eleve, liste vide testee avec l'educatrice),
     `test_carnet_carte` (« heros sans lieu » = l'educatrice), `test_transition` (BOURG-02 n'a plus son bord est sans voisin), `test_animation` (course vers la droite).
   - `test_heros.test_les_passages_bas_sont_mures_dans_les_vraies_donnees` : plus aucune case `bas`, l'eleve et Rouxy butent sur la grille de BOURG-06.
5. Captures reelles (console, pas des maquettes) dans `docs/archive/captures-village/` : `liaison-bord-est-de-BOURG-02.png` (arrivee a pied depuis BOURG-16),
   `liaison-bord-ouest-de-BOURG-16.png` (arrivee a pied depuis BOURG-02), `carte-de-l-eleve-au-village.png`, `voyage-de-l-eleve-au-village.png`.

## Mesure
- `make clean && make` : sans erreur. `verifier.py` : NUMEROS COHERENTS (0 erreur, 0 a faire).
- Controles « on retire le changement, le test echoue » (tous rejoues) :
  - liaison remise a `aucun` des deux cotes : 2 tests de test_acces_bourg en erreur, `test_bourg` (2 echecs) ;
  - masques et lignes de voyage remis comme avant : `test_l_eleve_voit_le_village...` (11 verifications), `test_l_eleve_voyage...` (2), test du bout en bout (3), `test_le_voyage_est_propre...` (1) ;
  - `trou_haie` remis en `bas` : `test_les_passages_bas_sont_mures...` (2 echecs), les tests de mecanique (erreur : ils attendent `solide` dans les vraies donnees pour le remettre en `bas`).
- Un test de marche a pied (BFS, 0 teleportation entre ecrans) : parvis MOU-05 -> station -> Grande Rue -> Grand'Place -> BOURG-13 -> BOURG-16 -> BOURG-02 -> BOURG-01 -> INT-01 (entree et sortie) -> BOURG-02 -> BOURG-04 -> retour par la meme route -> rame -> parvis.
- Avant/apres, **mesure** sur la course vers la droite de test_animation : arret a x = 144 (HEAD), x = 140 apres (la course traverse BOURG-01 puis BOURG-02 et bute sur le buisson (19,13)).
- Suite entiere (`make clean && make`, puis lancer.py en 4 tranches de modules lancees EN MEME TEMPS sur 2 coeurs, un voisin testait aussi) : 179 + 190 + 205 + 191 = **765 tests, 0 en echec** ; tranches en 412, 285, 509 et 289 s (mur, machine partagee). Pas de mesure d'un seul `make test` : il depasse 598 s ici.
- `make test-wram WRAM=FF` sur test_acces_bourg, test_croisements, test_heros, test_carnet_carte, test_voyage, test_bourg : 61 tests, 0 en echec (37 s).

## Suppose
- Le buisson sur la route (19,12)/(19,13) de BOURG-02 et le buisson (0,6)/(0,7)/(0,16) de BOURG-16 ont ete poses tels que demandes ; **le rendu est a regarder par l'auteur** : sur la capture
  `liaison-bord-est-de-BOURG-02.png` la route se termine en deux voies sur quatre (les deux du haut sont fermees par des buissons). Je n'ai pas fait de maquette avant de coder
  (la tache donnait les cases exactes).
- Le test de mecanique de test_heros (copie du jeu avec `make`) suppose `make` disponible dans l'environnement des tests : vrai ici, non verifie ailleurs (CI).
- Le texte de la carte ne distingue pas « village voisin » : l'eleve voit « La rue », « Brigade », « Mairie », « Ecole » comme le gendarme ; la carte ne montre pas la liaison vers le bourg de l'eleve (pas de lieu BOURG-09 a 16 dans la carte).

## Ajoute sans demande
- `donnees/village.txt` (la liste ecrite des 6 ecrans du village).
- `tools/captures.py` : `placer` ignore un voisin hors de la liste donnee (sinon l'image d'ensemble des 4 ecrans plantait avec la liaison).
- Les cases (0,6) et (0,7) de BOURG-16 fermees par un buisson (demandees : seulement (0,16)) : l'outil refuse un bord ouvert d'un seul cote.
- Commentaires des en-tetes de bourg-02, bourg-16 et bourg.txt mis a jour.
- Rien dans `mou-05.txt` ni `donnees/tuiles/interieur.*` (reserves a l'arret de tram).

## Pour la suite
- Le voyage de l'eleve a 5 points sur 6 : l'arret de tram en prend un, puis il faudra monter `VOY_MAX`.
- Tout ticket qui veut un personnage « croise » dans un ecran BOURG-09 a 16 : c'est maintenant autorise (ils ne sont plus classes village). La liste du village est `donnees/village.txt`.
- Si l'arret de tram change `test_acces_bourg` : `du_parvis_a_la_station` suppose le banc/porte en (3,12) de MOU-05.
