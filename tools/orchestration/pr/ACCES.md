# ACCES : le bourg joignable a pied (jalon 6, correction)

## Fait
- `donnees/ecrans/bourg-09.txt` : tata Virginie passe de (14, 10) a (13, 12), regard haut : sur le trottoir sous la boulangerie, entre le banc
  et le lampadaire. La rue (lignes 10 et 11) est libre d'un bord a l'autre. Le commentaire « sorties aux lignes 9 a 12 » est corrige :
  la rue fait DEUX lignes, un personnage (2 x 2) la barre ; la regle est ecrite dans le fichier.
- `tools/tests/test_acces_bourg.py` (2 tests, 5 s) :
  1. du parvis MOU-05 a la mediatheque INT-14 et retour, a pied (banc, station T10, Grande Rue, Grand'Place, porte, puis a l'envers par la rame) ;
  2. les huit ecrans BOURG-09 a 16 sont relies a pied : parcours en profondeur qui franchit chaque bord declare dans donnees/ecrans/ et
     revient par le bord oppose ; liste et voisins LUS dans les donnees.
- Maquettes (rien de code) : `docs/archive/maquettes/parvis-bourg-A.png`, `-B.png`, et `parvis-bourg-avant.png` (l'etat actuel, pour comparer).
  A : plaque « BOURG » au-dessus du banc-porte (cols 1-5, ligne 10), **1 tuile neuve** (la lettre B ; O, R, G, U existent deja en p_).
  B : arret de tram (abri + panneau « T10 », cols 1-4, lignes 9-11 ; le banc de l'abri est la porte, decalee d'une case : (2,11) et (3,11)),
  **5 tuiles neuves** dans la zone interieur (abri_toit, abri_verre, t10_t, t10_1, t10_0 ; le banc existe : c_banc_g/d) et `accent tram` sur MOU-05
  pour le vert du panneau. La zone interieur est a 169/192 tuiles : A -> 170, B -> 174.

## Mesure
- Avant : dans BOURG-09, chemin a pied vers le bord est : aucun (collision lue dans la console : colonnes 14-15, lignes 10-11 bouchees).
- Controle : Virginie remise en (14, 10) -> test_acces_bourg ECHOUE (« pas de chemin jusqu'au bord right ((144, 72)) dans l'ecran 8 », et le
  parcours rend [('BOURG_09', 'est', 'BOURG_10')] et ne traverse que 3 ecrans sur 8). Remise en (13, 12) -> 2 tests OK.
- `make clean && make` : sans erreur. `verifier.py` : NUMEROS COHERENTS.
- test_acces_bourg, test_bourg, test_cartes, test_ecran*, test_habitants, test_lieux1, test_personnages, test_episode_ecrans : 71 tests, 0 en echec (49 s).
- Aucun script ni test ne lit la case de Virginie (grep sur donnees/, src/, tools/tests/).
- Le `gendarme.gbc` suivi dans git etait PERIME (les tests de test_lieux1 echouaient avec lui : « HerosPoser n'est pas revenue ») ; apres `make clean && make` ils passent.

## Suppose
- Les maquettes sont composees a partir de vraies captures (pixels de la console), pas de la cartouche modifiee : le rendu final peut differer
  d'un detail (palette de l'abri sur MOU-05, accent tram a verifier que la palette 6 n'est utilisee par aucun autre bloc de MOU-05).
- B demande de deplacer les deux `porte` du banc dans mou-05.txt (3,11)/(4,11) -> (2,11)/(3,11), et le test_college (pos(3,12)) les suit.
- Suite entiere non rejouee (seulement les modules touches).

## Ajoute sans demande
- Le test general des huit ecrans (demande « si faisable » : fait) ; la capture `parvis-bourg-avant.png`.
- Aucun changement de src/ ni tools/ ; gendarme.gbc et docs/captures/ restaures.
