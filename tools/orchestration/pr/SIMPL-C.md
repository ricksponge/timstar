# SIMPL-C : « Je fais mon sac », « Je respire », « Le CDI » en 3 etapes au plus (26 novembre 2026)

Branche `claude/simpl-C-lise`. Decision de l'auteur : cadeau pour un enfant de 10 ans ; parler (ou lire) lance la mission, plus de « Oui / Plus tard » avant, aucun echec.
Fichiers touches : `donnees/` (scripts, textes, missions) et `tools/tests/` de ces missions. Rien dans `src/`. Aucun drapeau, etat, commande ni octet de sauvegarde de plus.

## Ancien -> nouveau parcours (une ligne par mission)
- **Je fais mon sac** : bureau (texte du soir, mission, mini-jeu) -> sac complet = gagne ; carnet : 2 etapes -> **1 etape** (« Bureau, chambre »). Le script etait deja « lire lance tout » : seule l'etape 2 (`etape 2`) est retiree.
- **Je respire** : 3 visites de Lise (visite, « Tu veux me dire... ? », « Re-bonjour »), puis 4e visite « Veux-tu respirer ? Oui/Non » -> **des la 1re visite, sans question** : Lise se presente (une boite), explique le cercle, le mini-jeu s'ouvre, mot de la fin, mission gagnee (carnet : 2 etapes). Apres : « On respire encore un peu ? Viens. » (plus de question).
- **Le CDI** : Lise « Tu veux un livre ? Oui/Plus tard » + sujet (3 reponses), etagere, retour Lise (4 etapes) -> **Lise lance (parler, sans question), une etagere, retour Lise** (3 etapes, memes 3 lignes du carnet, 4 points inchanges).

## Indices (commande `relance`, 3e retour sans avancer ; l'indice vient AVANT le rappel, puis `aller` vers lui)
- CDI (`cdi_indice`, Lise) : « Les étagères sont / à gauche et à / droite. Va lire. » (puis le rappel « Cherche sur une étagère... »). Atteignable en jeu : 3 retours chez Lise sans prendre de livre.
- Respire (`respire_lise_indice`, Lise) : « Le cercle attend. / Quand il est grand / appuie sur A. » (puis « On reprend ? Respirons un peu ensemble. »).
- Sac : pas d'indice (pas demande ; une seule etape, le bureau).

## Ce qui est fait
- Scripts : `donnees/scripts/{mon_sac,je_respire,le_cdi}.asm` ; textes : `respire.txt` (offre/non retires ; reprise, indice ajoutes), `le_cdi.txt` (offre, offre_non, sujet_a/b/c retires ; indice ajoute, debut raccourci) ; carnet : `missions/mon_sac.txt` (etape 2 retiree).
- Lise : la garde `autres_missions` passe avant `mission` (« On change de mission ? » ; Non = la Lise d'avant, `Script_CollegeLiseBureau` de `src/scripts_college.asm`, non touche : son compteur `DR_COLLEGE_LISE_BUREAU_VU` et `DR_COLLEGE_LISE_VUE` sont poses comme avant). L'aiguillage `perso_lise.asm` n'a pas change (quatre adultes / coin calme passent toujours avant).
- Drapeaux gardes (rien retire) : `respire_bis` (plus pose, plus lu), `cdi_plus_tard` (plus pose, plus lu), `sac_...` inchanges.

## Verifie (mesure)
- `make` : cartouche fabriquee ; tests joues (aux vraies touches, numeros lus a la source) :
  `test_respire` (10 tests, dont « parcours en 3 etapes au plus », « 3e relance = indice », « autre mission en cours = Lise d'avant ») ; `test_mon_sac` (+ « parcours en 3 etapes au plus ») ; `test_lieux1` (11 tests, dont « parcours en 3 etapes au plus » et « indice a la 3e relance » pour le CDI).
- Tests mis a jour parce que Lise change : `test_college` (3 tests : Lise d'avant via « autre mission en cours + Non »), `test_quatre_coin_recre` (idem apres « Un coin calme »).
- Modules rejoues, 160 tests, 0 echec : fin_a_pied (31 missions a pied), fin_jeu, bruitages, foot, karate, relance, missions_libres, aiguillage, scripts_missions, cinq_lieux, episodes, drapeaux, table_textes, textes, budget ; avant : college, ordre_libre, paquet_a3_a9, quatre_coin_recre, b3 (56 tests, 0 echec apres correction). `make clean && make` OK ; `verifier.py` : NUMEROS COHERENTS. Suite complete NON lancee (consigne).

## Non verifie / suppose
- **Respire : l'indice n'est atteignable que si la mission est commencee et pas finie** (partie quittee en route : `mission` et le mini-jeu sont dans la meme conversation). Le test pose le drapeau `respire_pris` et regle `wRelance` a la main (comme `test_relance`) ; il ne prouve pas qu'un joueur y arrive seul. Une mission finie en une conversation ne peut pas « tourner en rond ».
- L'indice de Respire ne « dit pas ou aller » (le joueur est deja chez Lise) : il redit quoi faire.
- Rien joue sur une vraie console ; captures non regardees (aucune capture d'ecran de contenu nouveau demandee ; `docs/captures` restaure).
- Les textes ne sont pas relus par l'auteur : introduction de Lise (« Bonjour Timothée. Je m'appelle Lise. Respirons un peu. »).

## Ajoute sans demande
- Aucun nouveau texte hors indices/reprise ; la question « Oui, encore / Plus tard » apres la mission Respire est retiree (trop de questions pour un enfant de 10 ans).
- `tools/solution/captures.py` n'est PAS touche : ses plans (`je_respire` 5 conversations, `le_cdi` Lise-etagere-Lise) finissent a la 1re mission gagnee ; la page `docs/solution` n'est pas ecrite (consigne). La page `docs/solution/je_respire.md` et `le_cdi.md` decrivent encore l'ancien parcours.
