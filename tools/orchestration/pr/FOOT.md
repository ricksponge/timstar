# FOOT : mini-jeu « Foot : tir au but » + mission 34 « Tir au but »

## Fait
- Mini-jeu : un but (barre et deux poteaux, sombres), un gardien vert qui change de coin toutes les 60 images (1 s : coins 0, 1, 2, 1, 0...), trois « v » au-dessus du but (le coin choisi est sombre), le ballon devant. GAUCHE / DROITE choisissent le coin, A tire. Coin sans gardien = but (le ballon va au fond du but) ; coin du gardien = arrete (le ballon disparait). 5 tirs ; une barre de 15 cases (3 par tir) se remplit ; « Tirs N/5 », « Buts N ». Fin : « Bravo, 5 tirs ! » + un mot doux selon les buts (0-1 « On s'entraîne ! », 2-3 « Beau match ! », 4-5 « Quel tireur ! »). Aucun echec (un tir arrete ne retire rien), aucun chrono, B sort a tout moment. Score rendu au cadre = buts (0 a 5) = record.
- Fichiers : `src/foot.asm` (section `MiniJeux_foot`, banque `BANQUE_MINIJEUX`, 0 octet de corps en banque 0), `donnees/scripts/foot.asm`, `donnees/missions/foot.txt`, `donnees/textes/foot.txt`, `tools/tests/test_foot.py` (16 tests), 5 captures `docs/archive/captures-minijeux/FOOT-*.png`, la maquette `docs/archive/maquettes/minijeu-foot.png`.
- Numeros : mission **34**, **MJ_FOOT = 13**, drapeaux `foot_bis`, `foot_pris`, `foot_plus_tard`, `foot_fini` (fin de `drapeaux.txt`, une plage). Rien d'autre.
- Ou : Malo, la cour (MOU-07), par son aiguillage (`perso_malo.asm` : `aiguiller` + `proposer_reporte`). Fichier d'ecran inchange. La mission pose sa propre question (« Veux-tu essayer un tir avec moi ? »), comme « Karate ». Dans `autres_missions` (`src/script_eleve.inc`) : 1 ligne. Dans aucun episode.
- Mini-jeu d'ESSAI retire (decision du directeur) : `src/minijeux_essai.asm` supprime, plus de `MJ_ESSAI`, de ligne de table ni d'INCLUDE. `MJ_NB` reste 14, aucun octet de sauvegarde en plus. `test_minijeux` reecrit : il essaye le cadre avec « Karate » (le score est fixe dans `wMjLocal + KA_COUPS`, le cadre le lit comme un vrai score).

## Banque 0 et tuiles
- Banque 0 : 4 833 libres avant, 4 833 apres (0 octet). Seuil 2 048 inchange. Banque 26 (mini-jeux) : 5 127 octets utilises (tous mini-jeux).
- WRAM0 : 0 octet de plus (`wMjLocal` reste a 16 octets : `FO_LOT` est le 16e).
- Banque video 1 : **0 tuile de plus** (`disque_plein` $01 et `disque_coin` $02 : but, gardien, ballon, barre ; lettres de la police pour les « v »). Couleurs : 3 palettes ecrites dans `wPalDecor`.

## Mesure
- `make test-wram WRAM=FF TESTS="foot"` et `WRAM=A5 HRAM=FF` : 16 tests, 0 echec.
- On retire `minijeu_ouvre MJ_FOOT` du script : 2 tests echouent (3 verifications : mini-jeu non lance, record 0, mini-jeu non ouvert). Mesure.
- Verifications aux vraies touches (touches `left`, `right`, `a`, `b` de PyBoy) : 5 tirs de bout en bout par Malo (offre, explication, mini-jeu, fin, ecran de fin de mission, coffre) ; un tir arrete sans perte puis un but ; A pendant la pause ignore ; B sort pendant une pause et le record est garde, une partie plus basse ne le baisse pas ; 0 but et 2 buts donnent chacun leur mot doux ; 600 images sans toucher : rien ne change.
- `verifier.py` : NUMEROS COHERENTS, 0 erreur, 0 a faire.
- `make clean && make && python3 -I tools/tests/lancer.py` (un seul passage, la suite entiere) : **737 tests, 0 echec, 624 s** (machine a 2 coeurs partagee : plus que les 598 s / 300 s des consignes ; pas lance en tranches). Un premier passage (880 s) avait 11 echecs, tous dus a l'offre de Malo (corriges, voir « Ajoute »).

## Suppose / pas verifie
- **Non joue sur mGBA** (le banc /tmp/pp n'a pas ete lance pour ce ticket). Vu seulement dans PyBoy (captures).
- Le rythme (1 s par pas du gardien, 1,5 s de pause, 5 tirs) est choisi pour un enfant de 10 ans, **pas mesure sur un joueur**. Il suffit de viser un coin autre que celui du gardien : le but est donc toujours possible.
- La maquette : lue dans `/tmp/mq/foot.png` (le chemin donne, `/tmp/wt-b3/docs/archive/maquettes/minijeu-foot.png`, n'existait pas). Ecarts : pas de `< >` (la police n'a pas ces signes : le message dit « Gauche ou droite, puis appuie sur A »), le but est plus large (3 coins de 4 cases) et tient dans la zone du cadre (rangees 3 a 13) ; la barre est celle des tirs faits (15 cases).
- Malo propose le foot AVANT la visite (ordre libre, regle de `test_ordre_libre` : aucune garde « visite finie »). « Plus tard » : la fois suivante Malo est comme avant (il ouvre la visite) et baisse `foot_plus_tard` ; la fois d'apres il repropose. Une conversation sur deux, donc.

## Ajoute sans etre demande
- Garde `autres_missions` etendue au test : `test_ordre_libre` connait maintenant `HORS_EPISODE = ("foot",)` (la garde nomme les missions des episodes + celles-la ; « Tir au but » ne doit etre dans aucun episode).
- Lignes de tests existants (une ligne chacune) : `foot_fini` pose dans `test_college.etat_visite_finie`, `test_visite` (3 endroits : l'episode joue, `etat_apres_la_mission_1`, « un personnage croise avant Louane »), `test_fin_jeu.jouer_l_episode_1`, `("foot_pris", "foot_fini")` dans `test_quatre_coin_recre.PRIS_ET_FINI` ; `MJ_ESSAI` remplace par `MJ_FOOT` dans `test_karate`, `test_respire`, `test_mon_sac`.
- Commentaires de `src/minijeux.inc` et `src/minijeux.asm` (PROVISOIRE T55 retire).

## PROVISOIRE
- `donnees/scripts/foot.asm` : aucun ballon / objet de collection (ticket d'accessoires). Pas d'episode (a ranger par l'auteur du plan, si l'auteur le veut ; ranger la mission change le seuil de fin a 70 %).
- Plus aucun `PROVISOIRE T55` (l'essai est retire).

## Pour la suite
- **Un 15e mini-jeu (la course d'obstacles) demande un ticket de sauvegarde** : `SVC_MINIJEUX` fait 9 octets (16 bits « ouvert » + 14 records de 4 bits), `ASSERT MJ_NB <= 14`. Les places 0 a 9 de `MiniJeuxTable` sont vides mais le numero 14 ou plus ne tient pas : verifier d'abord si la course peut prendre une place libre de 1 a 9 (la table et le champ la gardent sans octet de plus).
- Le commentaire de `src/sauvegarde.inc` ligne 32 dit encore « 13 mini-jeux » (pas touche).
- La capture `docs/captures/T55-mini-jeu-essai.png` (suivie par git) montre l'ancien essai, qui n'existe plus : a retirer par l'integrateur si on veut.
- `docs/reprise.md` et `ressources-partagees.md` (numeros pris : mission 34, `MJ_FOOT` = 13, drapeaux `foot_*`) : a mettre a jour par l'integrateur (je n'y ai pas touche).
- Malo : une autre mission pour lui = une ligne `aiguiller` + une ligne de proposition dans `perso_malo.asm`.
