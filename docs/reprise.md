# Reprise — où en est TIMSTAR

Dernière mise à jour : **26 novembre 2026** (journal du 26 novembre juste après cette ligne, puis ceux du 25 ; le reste date du 18). Le plus récent : CARNET3 (carnet à 3 pages, fusionné dans `claude/jalon-6`).
À lire en entier avant de relancer le moindre agent.


### Journal du 26 novembre 2026 (CARNET3 : le carnet passe à trois pages, fusion dans `claude/jalon-6`)
Branche `claude/jalon-6` (toujours non fusionnée dans `main`). `claude/carnet-3-pages` (2db390d) fusionnée sur le pivot « découvertes » et le moteur (488b782) : un seul conflit, le binaire `gendarme.gbc` (refait). **928 tests, 0 échec**, mesurés en quatre tranches de modules contigus (246 + 238 + 235 + 209) : 161, 188, 269 et 128 s, deux à la fois sur 2 cœurs (load 0,0 au départ) : environ 457 s de mur, 746 s en tout. Avant (939 tests, relecture littéraire) : environ 430 s de mur. `make clean && make` et `verifier.py` : NUMEROS COHERENTS.
- **Le carnet n'a plus que 3 pages** : Découvertes, Carte, Réglages. Plus de pages Collection, En cours, Mes repères, Épisodes. **Le mot « mission » n'est plus montré au joueur** (« chose apprise », « À retenir »). Détail et mode d'emploi : `ressources-partagees.md`, section « CARNET3 ».
- **Ce qu'il a fallu changer pour que le mélange marche** : rien dans le jeu ni dans les tests (aucun conflit de texte ou de test ; le carnet avait déjà adapté ses tests, le pivot n'avait changé que des textes lus à leur source).
- **Places libres (mesurées par `tools/budget.py`)** : banque 0 **5 058** octets ; banques de textes **11 = 156, 12 = 77, 13 = 104, 14 = 15 781** ; banque 21 : 4 618 pris. Les banques 11 à 13 sont pleines : les textes nouveaux iront en 14 (et 16 à 20 réservées).
- **Décisions de l'auteur appliquées** : trois pages (maquette du 26 novembre, `docs/archive/maquettes/2026-11-26-carnet-3-pages-decouvertes.md`) ; plus de mot « mission » ; la fin du jeu garde le moment « Tu as bien progressé ! » avant la fin douce, à la 22e découverte (70 %).
- **Captures du mélange** (partie jouée à pied par `test_fin_a_pied`, intro, carnet) : `docs/archive/captures-melange/`.
- **`PROVISOIRE`** : 35 lignes avant, 27 après (les 8 de `src/carnet/page2.asm` sont parties avec la page). Les autres sont inchangés.
- **Pas vérifié** : jeu sur mGBA ou vraie console ; musique non écoutée ; code mort `src/carnet/page4.asm` et `rejouer.asm` (ticket de ménage à ouvrir) ; porter un accessoire n'est plus possible pour le joueur (`AccBasculer` n'est plus appelé).

---

### Journal du 25 novembre 2026 (INTRO-MUSIQUE : la musique à trois moments, et l'intro de la partie neuve)
Branche `claude/intro-musique` (depuis `claude/jalon-6`, 9faacbe), non fusionnée. **Décision de l'auteur** : plus de musique qui boucle toute la partie. La musique n'a lieu qu'au **titre** (boucle), à l'**intro** (une fois) et à l'**écran du trésor** (une fois) ; partout ailleurs, **silence** (les bruitages seuls). **Aucun état, commande de script, banque, drapeau, objet ni octet de sauvegarde de plus.** Banque 0 : 4 758 -> 4 741 octets libres.
- **Musique** : `donnees/musiques/titre.txt` (17 s, boucle), `intro.txt` (15 s, sans boucle), `fin.txt` (19 s, sans boucle), tous en do majeur, voies 1 (mélodie) et 3 (basse), percussions très discrètes au titre et à la fin ; la voie 2 reste aux bruitages. Le moteur sait finir un morceau : fin de flux `$FE` (`MUS_FINI`), ligne `sans_boucle` du fichier (`tools/musiques.py`). `MUS_ESSAI` est gardé (les tests du moteur s'en servent). Qui lance/arrête : voir l'en-tête de `src/musique.asm`.
- **Intro** (`src/intro.asm`) : 7 écrans fixes entre « Commencer » et la chambre, une nuit étoilée qui scintille, une étoile filante animée (écran 2), A = suite, B ou Start = tout passer, A sur le dernier = la partie. **Une seule fois par partie neuve** : `IntroDemarrer` regarde si Timothée a déjà joué (sauvegarde) ; une partie gardée va droit à la chambre. Textes : `donnees/interface/intro/textes.txt` ; dessins : `dessins.txt`. Maquette et captures : `docs/archive/maquettes/2026-11-25-intro/`.
- **Pièges** : WRAM0 est pleine (26 octets libres) : les 30 octets de l'intro sont en `WRAMX`. `hEtat` reste `ETAT_CHOIX` pendant l'intro (phase `CH_INTRO` de `wChPhase`) : un test qui attend `ETAT_EXPLORATION` depuis le titre doit sauter l'intro (`outils.jusqu_a_l_exploration`). Le livre solution (`tools/solution/captures.py`) part du parvis : il n'est pas touché.
- **Pas jugé à l'oreille** : l'agent ne peut pas entendre. À écouter : titre (doux ? la boucle agace-t-elle ?), intro (la gamme qui descend pendant l'étoile), fin (finit-elle bien sur le do tenu ?), et le mélange avec `BRUIT_FIN` (voie 2) au trésor et les pas (voie 4) avec les percussions du titre.

### Journal du 25 novembre 2026 (BRUITAGES : le son, sans toucher à la musique)
Branche `claude/bruitages` (depuis `claude/jalon-6`, ffac100), non fusionnée. **Onze bruitages doux de plus** (14 en tout, `BRUIT_NB` = 14), tous branchés. La musique n'est PAS touchée (voies 1 et 3 intactes, lecteur inchangé). **Aucun état, drapeau, objet, banque ni octet de sauvegarde de plus.** Banque 0 : 4 780 -> **4 758** octets libres (22 octets d appels, mesuré par `tools/budget.py`) ; banque 27 (`BANQUE_SON`) : 47 -> 221 octets pris (174 octets de partitions).
- **Section son** : les numéros sont dans `src/son.inc` (un seul endroit), les partitions dans `src/bruitages.asm` (banque 27), le lecteur dans `src/son.asm` (inchangé). Pour en ajouter un : une ligne `DEF BRUIT_xxx` (lettres seules après `BRUIT_` : `lire_constantes` lit `BRUIT_[A-Z]+`), une partition, une ligne dans `TableBruitages` (l'`ASSERT` refuse un oubli), `BRUIT_NB` + 1. Un appel = `ld a, BRUIT_xxx` puis `call DemanderBruitage` (5 octets, ne change aucun registre sauf A, qu'on vient de poser).
- **Où ils sonnent** (une action = un nombre d'appels, mesuré par un hook dans `test_bruitages.py`) :
  | Bruitage | Voie | Durée | Quand | Fichier |
  |---|---|---|---|---|
  | `BRUIT_PAS` | 4 | 3 images | tous les **16 pixels** de marche (B tenu compris) | `joueur.asm` |
  | `BRUIT_PORTE` | 4 | 10 | un changement d'écran (bord ou porte), une fois | `transition.asm` |
  | `BRUIT_OBJET` | 2 | 18 | un objet donné (jamais s'il est déjà obtenu) | `donner_objet.asm` |
  | `BRUIT_CURSEUR` | 2 | 2 | haut/bas dans un choix de réponses | `dialogue.asm` |
  | `BRUIT_MISSION` | 2 | 50 | l'écran de fin de mission s'ouvre | `fin_mission.asm` |
  | `BRUIT_MJBON` | 2 | 12 | coup réussi (karaté), but (foot), sac complet | `karate.asm`, `foot.asm`, `mon_sac.asm` |
  | `BRUIT_MJRATE` | 2 | 14 | coup raté (karaté), tir arrêté (foot) | `karate.asm`, `foot.asm` |
  | `BRUIT_PAROLE` | 2 | 5 | on adresse la parole à un habitant (A), une fois par conversation | `script.asm` |
  | `BRUIT_SAUVE` | 2 | 17 | la commande `sauver` (« Partie gardée. »), PAS la sauvegarde automatique | `sauvegarde.asm` |
  | `BRUIT_FIN` | 2 | 110 (1,8 s) | l'écran du trésor s'ouvre | `carnet/page6.asm` |
  | `BRUIT_MUR` | 4 | 3 | un appui sur la croix contre un mur (UNE fois par appui, jamais en tenant la touche) | `joueur.asm` |
- **Pas branchés** : « Je respire » (aucun coup juste ou raté dans ce mini-jeu), les menus du carnet et de l'écran titre (pas de bruit de curseur : seul le choix de réponses en a un). Le coffre garde son bruit (T61) ; le « valider » aussi.
- **Pas jugé à l'oreille** : l'agent ne peut pas entendre. Notes et durées à écouter : voir `tools/orchestration/pr/BRUITAGES.md`. Pour couper un bruitage qui agace : retirer son appel (une ligne dans le fichier du tableau) ou mettre son volume à 0 dans la partition ; le plus susceptible d'agacer est `BRUIT_PAS`.

### Journal du 25 novembre 2026 (jalon 6, fin : les quatre dernières missions, et la fin du jeu jouée à pied)
Branche `claude/jalon-6` (toujours non fusionnée dans `main`). **822 tests, 0 échec**, mesurés en quatre tranches de modules (206 + 206 + 205 + 205) : 314, 178, 166 et 294 s, deux tranches à la fois sur 2 cœurs (load 0,4 au départ) : environ 608 s de mur. `make test-wram WRAM=FF` et `WRAM=A5` sur les modules `fin`, `episodes`, `drapeaux`, `sauvegarde`, `episode9` : 117 tests, 0 échec, 169 s et 173 s.
- **Fusionnée** : `quatre-missions` (épisode 9 « Un coup de main » : « Le plan du hall » 6, « À son rythme » 7, « Le jeu de rôles » 8, « Un pain merci » 9). `make clean && make` et `verifier.py` : NUMEROS COHERENTS. L'élève a maintenant **31 missions** dans ses épisodes (le foot est la 32e, hors épisode, non comptée) ; **seuil de fin à 70 % = 22** (lu dans `src/episode.asm` et dans les données, jamais écrit en dur).
- **Nouveau test : `tools/tests/test_fin_a_pied.py` (~71 s)**. Une partie neuve depuis le titre (Start), la chambre, le parvis, puis les 31 missions JOUÉES À PIED dans un ordre libre (de 7 en 7, pas l'ordre des épisodes), avec les parcours de `tools/solution/captures.py` (PLANS) et les outils de marche des tests. Mesuré : après 21 missions, pas de fin (exploration, pas d'étoile, pas de fin douce, drapeau « aventure finie » baissé, lettre non donnée) ; la 22e déclenche la scène (fin de mission, coffre, fin douce, lettre en 6 boîtes, drapeau levé, étoile du trésor en 8 boîtes, retour à l'exploration) ; les 9 missions suivantes se jouent à pied sans que la scène se rejoue (fin douce vue une seule fois dans la partie) ; le compteur du carnet (page 2) dit « 21 », « 22 » puis « 31 choses faites », barre à 120 pixels à 31 sur 31. Captures rangées dans `docs/archive/captures-fin/` (16 images).
- **Ce qu'il a fallu changer pour que le mélange marche** : un seul fichier hors tests, `tools/solution/captures.py` : ses deux lignes qui remplaçaient les photos des tests (`tv.photo`, `tc.prendre_photo`) ne se font plus que si on LANCE l'outil (`if __name__ == "__main__"`), sinon un test qui importe l'outil changeait les photos de tous les autres tests du même lancement. Le test charge ce fichier par son chemin (il existe aussi `tools/captures.py`, les images d'écrans).
- **Le piège mesuré** : pendant la scène finale, le pilote des dialogues (`tv.jouer`) lit la boîte puis tape A dans le même tour : une capture prise « entre deux tours » ne voit rien. `test_fin_a_pied` observe AVANT chaque touche (il enveloppe `attendre` et `tenir`).
- **À savoir** : la scène finale se joue où se trouve Timothée à la fin de la 22e mission (ici la médiathèque : la boîte de la fin douce est posée sur l'écran de la médiathèque). Après la fin, `wEpisodeEnCours` n'est pas 255 (l'épisode en cours reste en cours : mesuré à 33 dans cet ordre) ; le jeu continue et les missions suivantes se jouent normalement.
- **Pas vérifié** : jeu sur mGBA ou vraie console ; un seul ordre libre joué (de 7 en 7) ; les textes des 4 missions de l'épisode 9 non relus par l'auteur (voir `tools/orchestration/pr/QUATRE.md`, « Points de réalisme ») ; le nom d'établissement lisible sur le panneau du parvis (dessin déjà dans le jeu) apparaît dans les captures du livre ; une partie « Nouveau » par-dessus une vraie sauvegarde. `PROVISOIRE` qui restent : inchangés.

---

### Journal du 25 novembre 2026 (jalon 6, par l'intégrateur : rencontres, Karim, Carte)
Branche `claude/jalon-6` (toujours non fusionnée dans `main`). **795 tests, 0 échec**, mesurés en quatre tranches de modules (213 + 187 + 204 + 191) : 211, 107, 318 et 141 s, deux tranches à la fois sur 2 cœurs (load 0,2 au départ). Fusionnées dans l'ordre, une à la fois : `rencontres`, puis `defauts-carte-karim`. `make clean && make` et `verifier.py` : NUMEROS COHERENTS après chacune.
- **Rencontres** : Timothée croise son papa (en civil) dans la rue du collège (MOU-03) et sa maman dans le square (MOU-02) : deux petites boîtes chacun, répétables, sans drapeau. Rouxy avait déjà sa rencontre au parc : rien d'ajouté. **À valider par l'auteur : « Je t'embrasse » (maman)**, et tous les textes de `donnees/textes/rencontres.txt`.
- **Karim (défaut corrigé)** : A devant le guichet lui parle (un déclencheur sur le comptoir, même script que Karim). Effet attendu : la flèche d'aide du hall va au guichet une fois le plan servi (`test_signal` mis à jour).
- **Carte (défaut corrigé)** : la page Carte liste le collège, papa (MOU-01) et maman (MOU-02) pour Timothée ; elle ne disait « Aucun lieu connu » que parce qu'aucun écran de l'élève n'avait de ligne. Seul l'élève les voit.
- **Le mélange (mesuré)** : la rue du collège (MOU-03, où est papa) n'est PAS un lieu de la carte : rien n'y clignote ; le « Papa » de la carte est sa maison (MOU-01). Maman : le square MOU-02 est à la fois son lieu de la carte et l'endroit de la rencontre, sans conflit de numéro ni de table (la suite entière passe ; le tracé exact du personnage par rapport à la porte n'a pas été mesuré à part). `test_rencontres`, `test_defauts` et `test_croisements` passent ensemble.
- **Mesuré, partie neuve depuis le titre** (Start, mémoire vierge) : lieux connus = l'écran de départ seul (121) ; le bit 0 (brigade) n'est PAS posé ; la page Carte dit « Aucun lieu connu. ». L'inquiétude du rapport DEFAUTS (« Brigade » sur la carte de Timothée) ne se produit pas ici. Rien corrigé. Le bit 0 vu dans les tests vient du jeu de test (`Jeu()` saute le titre).
- **Pas vérifié** : jeu sur mGBA ou vraie console ; partie entière à pied avec la carte ; une partie « Nouveau » par-dessus une vraie sauvegarde déjà remplie ; textes non relus par l'auteur ; pas de traits (routes) entre les trois lieux du quartier. `PROVISOIRE` qui restent : inchangés (`grep -rn PROVISOIRE src donnees`).

---

### Journal du 25 novembre 2026 (jalon 6, fusion de quatre branches : brigade, vestiaire, objets, Léa)
Branche `claude/jalon-6` (toujours non fusionnée dans `main`). **787 tests, 0 échec**, mesurés en quatre tranches de modules (197 + 197 + 197 + 196) : 126, 128, 203 et 339 s, deux tranches à la fois sur 2 cœurs. Fusionnées dans l'ordre, une à la fois : `indice-brigade`, `vestiaire`, `objets-promis`, `lea-doudou`.
- **Brigade (INDICE)** : un habitant dans le bois (BOURG-16) montre le chemin vers la brigade ; le passage ouest se voit en chemin. Aucun drapeau, aucune mission.
- **Vestiaire (mission 38, MOU-15)** : porte « EPS » dans la cour (MOU-07), proposée par Malo après le foot ; le tour de Malo porte maintenant 4 missions. Elle entre dans l'épisode de l'élève 7 (`eleve_07_les_lieux_calmes`, 4 missions) : seul le foot reste hors épisode.
- **Objets promis (OBJETS2)** : `donner_objet` branché dans 8 missions ; aucun objet neuf, 3 cartes de l'éducatrice renommées en place (Agathe, Louane, Lise). **Plus aucun PROVISOIRE d'objet.** `je_respire` et `carnet_de_liaison` restent sans objet (à confirmer par l'auteur).
- **Léa et le doudou (mission 2)** : la mission du gendarme devient celle de Timothée (Léa, Sophie, René Girard, Pompon, la grosse bille). Épisode 8 : 4 missions. L'épisode d'essai du moteur prend « Dernière place » à sa place (2 drapeaux communs `essai_rejeu_*`).
- **Ce qu'il a fallu changer pour que le mélange marche** : les drapeaux de l'élève ne tenaient plus (32 pour 28 places en zone BIS : `make` refusait). Léa (7 drapeaux) prend la place de « Ma permanence » (4) et des 3 `reserve_jonction*` (supprimées) ; « Ma permanence » passe en zone BIS ; `PLAGE_MOTEUR_PROPRE_NB` 4 vers 3 et la zone BIS passe à 29 places (`src/materiel.inc`). **Les numéros des drapeaux de la zone BIS ont changé** (une sauvegarde d'une cartouche du jalon 6 d'avant la fusion se lirait de travers). **La place de l'élève était pleine (124 sur 124) ; le ticket PLACE (25 nov.) l'a rouverte : une 3e zone de 64 places (octets de script 64 à 127), 64 libres, voir `ressources-partagees.md`.** Tout ticket qui ajoute une mission de l'élève avec des drapeaux doit d'abord libérer de la place (voir `ressources-partagees.md`, « Fusion des quatre branches »).
- **Aussi changé** : `src/script_eleve.inc` (la garde nomme 28 missions), `tools/tests/test_missions_libres.py` (place de script libre 0x200), `tools/tests/test_drapeaux_recuperes.py` (l'élève n'a plus de place libre à tester).
- **Pas vérifié** : jeu sur mGBA ou vraie console ; relecture des textes (indice, vestiaire, Léa) par l'auteur ; rendu de la porte EPS et des captures ; réalisme de la petite Léa seule sur la place ; choix « sans objet » de `je_respire` et `carnet_de_liaison` ; effet du changement de numéros de drapeaux sur une vraie sauvegarde. `PROVISOIRE` qui restent : `grep -rn PROVISOIRE src donnees` (affiche du hall, « maman n'a que le trait Maman », essai39).

---

### Journal du 25 novembre 2026 (jalon 6, suite : accès au bourg, arrêt de tram, village voisin, missions du parc)
Branche `claude/jalon-6` (toujours non fusionnée dans `main`). **778 tests, 0 échec**, mesurés en quatre tranches de modules (229 + 198 + 168 + 183) : 201, 248, 201 et 259 s, deux tranches à la fois sur 2 cœurs.
Décisions de l'auteur du 25 novembre : **Timothée est le seul héros jouable** (les adultes et Rouxy sont des personnages croisés) ; **le village du gendarme est un village voisin, à pied** ; le père est en civil ; les recoins du chien sont murés ; 3 portes muettes (voir « Pas vérifié »). Texte dans `docs/README.md`.
- **Accès au bourg (ACCES)** : tata Virginie déplacée de (14, 10) à (13, 12) dans BOURG-09 : elle barrait la Grande Rue (2 lignes de large, un personnage fait 2 x 2). Test `test_acces_bourg` : du parvis à la médiathèque et retour, et les huit écrans BOURG-09 à 16 reliés à pied.
- **Arrêt de tram (ARRET)** : abri et panneau « T10 » sur le parvis MOU-05 (5 tuiles neuves, zone intérieur à 174 sur 192). **La porte du banc est en (1, 11) et (2, 11)** ; on arrive de la rame en (1, 12). Les tests `pos(3,12)` sont devenus `pos(1,12)` (`test_acces_bourg`, `test_college`).
- **Liaison du village (VILLAGE)** : BOURG-02 est <-> BOURG-16 ouest, à pied (passage de 2 cases, lignes 14 et 15 ; buissons ailleurs). La carte du carnet et le voyage rapide montrent le village à l'élève (5 points sur `VOY_MAX` = 6 : il en reste un). Passages `bas` (trou de haie, dessous de banc, de barrière) murés : `solide`. La liste des écrans du village est `donnees/village.txt`.
- **Missions du parc** : 3 « À l'étang » (papy Pierre, BOURG-14), 4 « Aux jardins » (papi Jacques, BOURG-16), 5 « Avec Rouxy » (le parc, BOURG-13) ; épisode 8 de l'élève `eleve_08_au_grand_air`. 12 drapeaux en zone BIS après le foot : aucune jonction traversée.
- **Mélange vérifié** : `bourg-16.txt` reçoit les buissons de la liaison (colonne 0, lignes 6, 7, 16) ET le script de papi Jacques : aucune case ne se recouvre (lecture du fichier + `test_parc` et `test_acces_bourg` qui marchent dans l'écran). `du_parvis_a_la_station` attend bien la porte en (1, 12).
- **Numéros** : missions 3, 4, 5 (parc) ; 34 foot ; 35 à 37 lieux ; 38 réservée (vestiaire) ; `SC_NB` = 29 ; `MJ_NB` = 14. Rien d'autre de pris (ni état, ni banque, ni octet de sauvegarde).
- **Pas vérifié** : jeu sur mGBA ou vraie console ; relecture des textes (parc, lieux) par l'auteur ; rendu du vert de l'arrêt et des deux voies de route fermées par des buissons (BOURG-02) : à regarder ; réalisme de Rouxy seul au parc ; les 3 portes muettes sont à jouer à la main. `PROVISOIRE` qui restent : `grep -rn PROVISOIRE src donnees`, et la liste dans `ressources-partagees.md`.

---

### Journal du 25 novembre 2026 (jalon 6, par l'intégrateur : T100, T101, foot, lieux 1)
Branche `claude/jalon-6` (non fusionnée dans `main` : c'est la session principale qui décide). 758 tests, 0 échec, mesurés en quatre tranches (676 s en tout).
- **T100** : commande de script `donner_objet` (`SC_DONNEROBJET` = 28, `SC_NB` = 29). Une boîte commune « Tu as reçu un objet ! ». Branchée dans `bon_chemin`, `un_coin_calme`, `karate`, puis `le_cdi` et `un_livre_court`.
- **T101** : 28 drapeaux propres de plus par personnage (zone BIS, octets 260 à 287). Format de sauvegarde inchangé. Une mission ne traverse pas la jonction des deux zones : 3 drapeaux `reserve_jonction*` la gardent (voir `ressources-partagees.md`).
- **Foot** : mini-jeu « Tir au but » (`MJ_FOOT` = 13) et mission 34, proposée par Malo, dans aucun épisode. Le mini-jeu d'essai est retiré.
- **Lieux 1** : missions 35 « Le CDI », 36 « Ma permanence », 37 « Un livre court » (épisode 7 « Les lieux calmes »), écrans MOU-13, MOU-14, INT-14. La porte A11 mène au CDI (la plaque dit encore A11) ; la permanence est derrière le CDI ; A13 reste fermée.
- **Mission 38** : réservée (vestiaire).
- **Pas vérifié** : jeu sur émulateur autre que PyBoy (mGBA) ; rythme du foot sur un vrai joueur ; textes de Lieux 1 non relus par l'auteur ; les portes et plaques des lieux (écarts de LIEUX1 à décider). `PROVISOIRE` qui restent : voir `ressources-partagees.md`, partie « Jalon 6 ».

---

### Journal du 25 novembre 2026 (jalon 5, par l'intégrateur)
Décisions de l'auteur, toutes jouées aux vraies touches (721 tests, 0 échec, mesurés en trois tranches) :
- **Missions libres.** Aucune mission de l'élève n'est obligatoire, aucune n'est cachée derrière une autre. Chaque personnage propose la première de
  ses missions pas finie (« Tu as un moment ? / Oui / Plus tard »). Règle et macros : `docs/v2/42-un-personnage-plusieurs-missions.md`, partie 3.
- **La visite est une mission comme les autres** (deux missions : « Derrière la grille », puis « Cinq lieux » ; seul cet ordre reste). Plus de barrière « visite finie ».
- **La fin du jeu vient à 70 %** des missions de l'élève finies (M1, `FIN_POURCENT`), plus à la dernière : 19 missions, seuil de 14. Avant : 18 missions, puis 19 avec le karaté.
- **Karaté** : mini-jeu `MJ_KARATE` = 12, mission 33 (épisode `eleve_06_vendredi`, 4 missions au plus par épisode). Les 3 missions de contenu : 25, 31, 32.
- **Les épisodes ne sont PAS renommés** : l'auteur le fera.
- **PROVISOIRE qui restent** : voir `grep -rn PROVISOIRE src donnees` ; notamment la ceinture du karaté (aucun objet) et l'affiche du hall (aucune tuile dessinée).
- **Pas vérifié** : jeu sur émulateur autre que PyBoy (mGBA), relecture des textes d'offre par l'auteur, un changement de saison ou de moment quand la visite commence après d'autres missions.

---

## 1. En une phrase

**Le jeu est entier.** On allume la cartouche, on joue, on arrive jusqu'à l'étoile. Il est court
(deux missions), il a des défauts connus (partie 5), mais il tient debout tout seul.

604 tests, 0 échec. Banque 0 : 4 854 octets libres (seuil : 2 048). Cartouche remplie à 8 %.

---

## 2. Les trois décisions qui commandent tout le reste

### a. Un seul personnage jouable : Timothée

Décidé le 18 novembre au soir. Le gendarme, l'éducatrice et Rouxy ne sont plus des aventures
parallèles : ils deviennent des **scènes d'empathie** dans les missions de Timothée — quelques
minutes où il prend leur place.

Conséquence chiffrée : la cible de décembre passe de **39 missions à écrire à 16**.

L'écran de choix est retiré du chemin du joueur mais **son code est gardé** : c'est le mécanisme
des scènes d'empathie. Titre, Start, et on est dans la chambre de Timothée.

**La règle absolue** : dans une scène d'empathie, Timothée ne joue **jamais** ses parents en train
de s'occuper de lui. Il joue sa mère qui aide quelqu'un d'autre, son père qui écoute quelqu'un
d'autre. Sinon la scène devient un regard sur lui-même et l'empathie se retourne.

Documents : `docs/v2/20-aventure-eleve.md` (principal), `docs/v2/24-scenes-empathie.md`.
Les documents 21, 22 et 23 sont passés en **RÉSERVE**.

### b. Le jeu est fini en permanence, on lui ajoute de la durée de vie

On ne vise plus un nombre de missions à une date. On garde un jeu **entier** à chaque instant et on
le rallonge. Si le projet s'arrête demain, il y a quand même un cadeau à offrir.

Deux conséquences, et elles sont contraignantes :

1. **La fin ne se déclenche jamais sur un nombre écrit en dur.** Elle se déclenche sur « plus
   d'épisode de l'élève qui ait au moins une mission et qui ne soit pas fini ». Un test permanent
   le prouve : il copie le jeu, ajoute une mission bidon à l'épisode 2, et vérifie que la fin
   recule — **sans qu'aucune ligne de code change**.
2. **Une mission nouvelle s'ajoute sans toucher aux missions existantes.** Si ajouter la mission
   N+1 oblige à modifier la mission N, le découpage est mauvais : le dire au lieu de le contourner.

### c. L'enfant ne doit jamais rester bloqué

C'est la leçon du 18 novembre au soir, et elle vient de l'auteur qui a joué et n'a pas compris quoi
faire. **Le joueur a 10 ans. Bloqué, il pose la manette.**

La règle d'écriture, qui vaut pour les 16 missions à venir :

> **Chaque étape nomme une personne ET un endroit.**
> « Va voir Samia, à la grille », pas « Dire bonjour ».

Le test avant de rendre une mission : cache tout sauf l'agenda. Un enfant sait-il **quelle
personne**, **quel écran**, **quelle touche** ? Si non, l'étape n'est pas bonne.

Documents : `docs/v2/40-ne-jamais-rester-bloque.md`, `docs/v2/41-montrer-ce-qui-est-jouable.md`.

---

## 3. Ce qui a été construit le 18 novembre

| | |
|---|---|
| L'épisode 1 de Timothée | « La visite » — deux missions, ~40 textes, coffre doré |
| La chaîne de fin | aventure finie → lettre des parents → écran du trésor, **jouable** |
| Le démarrage direct | titre, Start, sa chambre |
| Les étapes réécrites | « Louane, au panneau », « Samia, à la grille »… |
| La flèche d'aide | un triangle après 6 s sans rien faire, éteint dès que ça a servi |
| La barre vers le trésor | page Découvertes du carnet (1/3), ne descend jamais |
| Les chemins ouverts | le square et le parvis ne piègent plus |

**La recette pour écrire un épisode** : `docs/v2/30-recette-d-un-episode.md`.
**Le réservoir de 30 missions**, classées par ce qu'elles coûtent : `docs/v2/25-reservoir-missions.md`.

---

## 4. Par quoi reprendre, dans cet ordre

Les tickets sont ouverts sur GitHub, prêts à lancer. L'ordre compte.

1. **#195 (T84) — un fichier de script par mission.** À faire **avant** d'écrire des missions. Aujourd'hui
   chaque mission a besoin d'un script dans `src/`, que les agents de contenu n'ont pas le droit
   d'écrire : donc une mission à la fois. Ce ticket débloque le parallélisme. Une demi-journée qui en
   fait gagner plusieurs.
2. **#206 (T92) — la sauvegarde reprend où on était.** Mesuré : après 4 lieux sur 5, éteindre et
   rallumer ramène au début avec zéro. Un enfant appelé pour le dîner perd sa partie.
3. **#210 (T95) — découper « les cinq lieux » en trois étapes.** Une étape, une personne, un endroit.
   L'auteur a demandé de **simplifier plutôt que d'agrandir le moteur** : on ne monte pas la limite
   de 18 caractères.
4. **#208 (T94) — retirer la note de fin de mission.** « Cheffe Marchand » et trois étoiles
   s'affichent pour Timothée. Le jeu existe pour qu'un enfant arrive moins inquiet en 6e : lui mettre
   une note va contre ce but.
5. **#207 (T93) — la carte et les notes.** Deux aides construites qui n'arrivent jamais à l'écran.
6. **#194 (T83) — monter le plafond de missions.** 40 pour tout le jeu, et 30 sont prévues pour
   Timothée seul. Payé par les trois blocs de personnage devenus inutiles (474 octets).
7. **#188 (T78) — l'épisode 1 du gendarme.** Fini et testé, **jamais fusionné** : branche
   `t78-gendarme-ep1`. C'est du contenu d'après décembre, et une réserve de scènes d'empathie.
   Attention : il a pris les numéros de mission 0 et 1 sans réservation.

Puis : écrire les missions, en piochant dans le paquet A du réservoir.

---

## 5. Défauts connus, non corrigés

- **Les notes de mission** existent dans les données et ne sont jamais affichées.
- **L'écran de fin d'épisode coupe les titres à 16 caractères** alors que la constante dit 18.
- **Hugo, Lise et Agathe** ressemblent à des quêtes sans suite.
- `src/scripts_visite.asm` : une ligne PROVISOIRE (le plan est une phrase, pas un objet).
  `src/voyage.asm` : deux autres.
- `lecture.asm` ignore les déclencheurs à drapeau, donc la flèche d'aide les ignore aussi.
- Le déclencheur du panneau du parvis couvre toute la largeur de l'écran (effet de bord de #205).
- **Deux Malo** : le grand élève de 4e et un des jeunes d'Émilie. À trancher par l'auteur.
- **Une élève à dessiner** (Jade), seul dessin de personnage neuf nécessaire pour décembre.
- La banque vidéo 1 est **pleine** : neuf tuiles de police libres.

---

## 6. Comment on travaille

- `tools/orchestration/consigne-commune.md` : à faire lire à **chaque** agent avant son ticket.
- `tools/orchestration/consignes-agents.md` : les consignes d'un ticket.
- `tools/orchestration/livrer.sh DOSSIER T## N "Titre"` : fusionne une branche finie. Il faut une
  branche et un fichier de notes dans `tools/orchestration/pr/T##.md`, sinon il refuse.
- Le skill `chantier-parallele` : avant de lancer plusieurs tickets, avant d'ajouter un numéro,
  avant chaque fusion, et dès qu'un test bloque.
- `gh api repos/...` uniquement : **le GraphQL est interdit** dans ces sessions (HTTP 403), donc
  `gh issue list` ne marche pas.
- Des chantiers parallèles dans des dossiers séparés (`git worktree`), un ticket de moteur à la fois
  par ressource partagée, autant de contenu qu'on veut.

### Le piège qui a mordu quatre fois

Une routine est écrite, un commentaire dit « le prochain ticket l'appellera », et **personne ne
l'appelle jamais**. Les tests ne le voient pas parce qu'ils appellent la routine directement au lieu
de jouer le jeu. C'est arrivé à `CoffreEpisode`, à `VoyageOuvrir`, aux bruitages, et à la lettre et
l'écran du trésor — qui sont restés branchés à rien pendant des jours alors qu'ils s'affichaient
parfaitement dans les tests.

**La règle qui en découle, et elle n'est pas négociable : on ne sépare jamais la routine de son
appelant.** Un ticket livre la routine **et** un script réel qui l'emploie **et** un test qui joue le
chemin aux vraies touches. Puis on retire la ligne et on vérifie que le test **échoue**. S'il passe
encore, le test ne teste rien.

---

## 7. Ce que l'auteur attend des réponses

Français simple, réponses courtes, le résultat d'abord. Il lit sur son téléphone et apprend en même
temps. Il aime les questions à choix.

Toujours dire **ce qui est vérifié**, **ce qui ne l'est pas**, et **ce qui a été ajouté sans être
demandé**.

Et le plus important : **c'est lui qui joue.** Aucun agent ne peut découvrir ce jeu pour la première
fois. Quand il dit qu'il a eu du mal, c'est une mesure, pas une impression.

### 26 novembre 2026 (soir) : T102, le nouveau jeu est branche (etape 2 sur 3)
Branche `claude/t102-brancher` (depuis `claude/t101-textes`), non fusionnee dans `main`. Ticket GitHub #229. ROM : `docs/archive/cartouches/TIMSTAR-nouveau-jeu.gbc`.
- **Le jeu** : 51 points de lecture (personnes et objets, un seul texte chacun, relisible, B ferme). Compteur « n sur 51 », fin a **36** (70 %) : `fin_douce`, lettre, tresor (inchanges). Menu Start a 4 pages : Progression, Carte, Le but du jeu, Reglages. Aucun repere lumineux (decision de l'auteur).
- **Drapeaux (mesure)** : 51 `DR_LU_*` ; 48 tiennent en `@propre eleve` (zone pleine : 0 libre, le garde-fou passe de 40 a 0 et remontera a l'etape 3), les 3 derniers (C13 a C15) sont communs.
- **Tests** : 4 tranches, 0 echec. 177 tests de l'ancien jeu sont dans `tools/tests/ancien_jeu.txt` (lu par `lancer.py`), ni reecrits ni supprimes : l'etape 3 les retire avec l'ancien code. Test neuf d'extinction/rallumage (les points lus sont gardes).
- **Texte du but du jeu** raccourci a 4 boites de 3 lignes (le brouillon en faisait 15 lignes).
- **Pas fait / a verifier** : console reelle, ancienne sauvegarde (pas de migration : lancer une partie neuve), les 5 objets (B05, B11, C12, D10, A01) sont poses sur un element existant sans dessin propre, scenes d'intro et episodes (peuvent montrer d'anciens personnages), page Progression avec une grande zone vide.
- **Etape 3** : retirer missions, episodes, mini-jeux, coffres, collection, `page4.asm`, `rejouer.asm`, anciens tests et drapeaux.
- **Erreur de livraison corrigee (26 nov., 17h30)** : la 1re cartouche envoyee (`TIMSTAR-nouveau-jeu.gbc`) etait l'ANCIENNE : apres `git checkout -- gendarme.gbc`, `make` ne reconstruit pas (le fichier est plus recent que les sources). **Toujours `make clean && make` juste avant de copier une cartouche, et verifier un symbole neuf dans `build/gendarme.sym`** (ici `BarreCompter`). L'ecran titre montre maintenant la VERSION (a la place de la mention de fiction, decision de l'auteur) : `donnees/interface/titre/textes.txt` + `src/titre.asm`, **a changer a chaque cartouche**. Cartouche : `docs/archive/cartouches/TIMSTAR-T102-2.gbc`.

### 26 novembre 2026 (soir) : T104, la fin devient fiable (GitHub #231)
Branche `claude/t104-fin-fiable` (depuis `claude/t103-etoile`), non fusionnee dans `main`. Cartouche : `docs/archive/cartouches/TIMSTAR-T104-1.gbc`. Notes de fusion : `tools/orchestration/pr/T104.md`.
- **1. Start** sur l'ecran du tresor transporte maintenant dans BOURG-16 (meme code que A et B). Cause (mesuree) : `P6Touches0` testait Start AVANT le mode tresor, donc `P6TouchesTresor` ne voyait jamais Start.
- **2. Eteindre pendant la fin** : au moment de l'ecran du tresor, la partie est gardee « devant l'etoile » (`P6SauverEtoile`, page6.asm, appelee par `CmdTresor` avant `CmdFin`) : au rallumage on est dans BOURG-16 avec l'etoile. Pendant la lettre : la sauvegarde est celle du 36e point (drapeau « aventure finie » baisse) : le premier script qui finit rejoue la fin entiere (`FinJeuControler`). Pas de rejeu au rallumage meme (il faudrait un crochet dans la reprise depuis le titre : non fait).
- **3. Rafales** : chaque page de la fin (fin douce, lettre, tresor) ignore A et B tant qu'elle s'ecrit puis `FIN_GARDE_PAGE` (60) images ; devant l'etoile, A est ignore `FIN_GARDE_ARRIVEE` (90) images d'exploration et chaque appui recommence le compte. Un seul octet de memoire de travail, `wFinGarde` (dialogue.asm). 0 partout ailleurs : le jeu normal ne change pas (point ordinaire : 242 images avant et apres).
- Aucun drapeau, octet de sauvegarde, commande de script, etat ni banque nouveau. Banque 0 : +39 octets (ROM0 : 5039 libres).
- Tests : `tools/tests/test_fin_fiable.py` (10 tests) ; adaptes (attente du delai) : `test_tresor` (2), `test_musique_moments` (1), `test_etoile` (limite et attente d'arrivee).
