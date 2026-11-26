# Ce que les tickets se disputent

État de `main` au 17 novembre 2026, **après T25** (le socle du jalon 2). **Le code fait foi** : si ce tableau et le
code ne disent pas la même chose, on corrige le tableau dans la même demande de fusion.

**Depuis T25, tout ce que le jalon 2 numérote est déjà réservé** (section 1 bis) : un agent ne choisit jamais « le
numéro suivant ». Il prend le numéro de sa mission, et s'il lui en manque un, il s'arrête et le demande : on ouvre un
petit ticket qui modifie T25, et lui seul.

## 1. Les numéros qui se suivent

Deux tickets en parallèle qui prennent chacun « le suivant » donnent le même numéro à deux choses.
L'orchestrateur les réserve donc avant de lancer (SKILL.md, moment 1).

| Famille | Où elle fait foi | Table qui doit suivre | Garde-fou déjà en place |
|---|---|---|---|
| États du jeu `ETAT_` (0 à 12, `ETAT_NB` = 13) | `src/materiel.inc` | `TableEtats` dans `src/boucle.asm` | `ASSERT` avant chaque ligne de la table ; `verifier.py` |
| Commandes de script `SC_` (0 à 29, `SC_NB` = 30) | `src/script.inc` | `TableCommandes` dans `src/script.asm` | `ASSERT` avant chaque ligne de la table ; `verifier.py` |
| Phases `PH_`, `FM_`, `DLG_`, `SCA_`, `COTE_` | le fichier `.asm` du module | - | tests à brancher sur `lire_constantes` (lignes `A FAIRE` de `verifier.py`) |
| Drapeaux `DR_` | `donnees/drapeaux.txt` (le rang = le numéro) ; les **plages** `PLAGE_` / `MOITIE_` dans `src/materiel.inc` | la sauvegarde range par numéro | `tools/drapeaux.py` ; on ajoute **à la fin**, on ne retire rien ; `verifier.py` contrôle les plages ; **depuis T29** l'outil les fait respecter (`@commun` / `@propre <qui>` dans `donnees/drapeaux.txt`, octet de drapeau : 0 à 63 commun, 64 à 127 propre (zone haute, ticket PLACE ; 0 à 127 commun avant), 128 à 254 propre) |
| Missions `M_` (25 au plus) | `donnees/missions/` | les tables de la sauvegarde | `ASSERT` dans `src/script.inc` |
| Banques de ROM | `BANQUE_` de `src/materiel.inc` (chantiers du jalon 2), `src/script.inc` (scripts), les outils `dessins.py`, `cartes.py`, `textes.py` (tuiles, écrans, textes) | - | `rgblink` refuse une banque qui déborde ; `verifier.py` refuse une banque prise deux fois |
| Octets de la sauvegarde `SVC_` et `SVP_` (format en service depuis T27, version 2) | `src/sauvegarde.inc` | `SVC_TAILLE` = 112, `SVP_TAILLE` = 158, `SAUVE_VERSION` = 2 | un `ASSERT` entre chaque champ et le suivant, et `== 744` pour une copie |

Banques prises : 0 le moteur · 1 fin de mission et textes des missions · 3 police et tuiles des personnages ·
4 tuiles des zones (`tools/dessins.py` : `BANQUE_TUILES_FIXES`, `BANQUE_ZONES_PREMIERE` à `BANQUE_ZONES_DERNIERE`, 4 et 5) ·
6 à 8 les écrans (`tools/cartes.py`) · 9 les scripts (`BANQUE_SCRIPTS`) · 11 à 15 les textes (`tools/textes.py`) ·
63 la fin de cartouche (un octet, pour que le fichier fasse 1 Mo : `src/banques.asm`) · **et, depuis T25, toutes les autres jusqu'à 30** (tableau de la section 1 bis).
Depuis T26 (cartouche de 1 Mo, 64 banques), **les banques 31 et 34 à 62 sont libres** (32 et 33 prises par T65) : à demander (petit ticket qui modifie T25), jamais à prendre. La 31, qui servait de bourrage à 512 Ko, ne sert plus.
Seule la banque 5 n'est à personne (« tant que la zone suivante n'y est pas » : `tools/dessins.py` la prend si besoin).

**Place en banque 0** (T23) : `tools/budget.py` la mesure dans `build/gendarme.map`, `tools/tests/test_budget.py` échoue sous
2 048 octets libres. Le code et les données que le code relit en permanence restent en banque 0 ; un dessin qu'on copie une
fois en mémoire vidéo va en banque 3 à 5 et se copie avec `CopierLointain` (a = banque, hl, de, bc comme `Copier`).

Règle pour la sauvegarde : un champ nouveau prend une place gardée, sans changer la taille. Si la taille doit
changer, `SAUVE_VERSION` monte, et c'est un ticket à lui seul.

**Les trois banques élargies (T65, 18 novembre 2026).** Mesure avant : banque 0 3 111 libres, banque 1 14 463, banque 9 15 836, banque 11 9 411 ; 16 à 20, 32 et 33 vides.
Mesure après : banque 0 **3 095** libres (MissionTextes : -16 octets), banque 1 14 441 (code de l'écran de fin : +22), le reste inchangé. La place gagnée : textes 5 banques (80 Ko), titres de mission 1 banque (16 Ko), scripts 1 banque (16 Ko).
- **Textes** : 11 à 15, puis 16 à 20, dans l'ordre des numéros. Rien à changer pour écrire un texte.
- **Titres et textes de mission** : `tools/missions.py` remplit la banque 1 jusqu'à `PLACE_BANQUE_PREMIERE` (14 336 octets : le code de l'écran de fin vit aussi en banque 1), puis la 32. Une mission ne coupe jamais une banque. **Le moteur ne lit plus jamais `MI_TEXTES` à la main** : `MissionTextes` (missions.asm, banque 0) rend HL et la banque. Son piège : une routine qui vit en banque 1 ne peut pas lire la banque 32. `fin_mission.asm` copie donc la table, le titre et le bilan dans la mémoire (`wFmTable`, `wFmTampon`, 69 octets) avant de les écrire ; le carnet garde la banque dans `wCarnetBanque`.
- **Scripts** : un script va en banque 9 ou 33, selon la `SECTION` du fichier. L'adresse stockée dans l'écran (personnage) ou dans `TableMissions` a son **bit 15 levé** pour la banque 33 : l'outil écrit `dw Script_X + ((BANK(Script_X) == BANQUE_SCRIPTS_SUITE) * SUITE_DRAPEAU)`, l'éditeur de liens choisit, `EssayerParler` retire le bit. `LancerScript` prend toujours A = banque : tout appel écrit à la main (sauvegarde, lettre) reste en banque 9. Dans un script, `aller` ne sort pas de sa banque (ASSERT existant).
- Un nouveau fichier de scripts n'a besoin que de sa `SECTION`. **Depuis T84**, le script d'une mission se dépose dans `donnees/scripts/<mission>.asm` : `tools/scripts_missions.py` le contrôle (pas de code machine, pas de banque 0, étiquettes `Script_` et sections sans doublon) et fabrique `build/donnees/scripts_missions.inc`, inclus par UNE ligne de `main.asm`. Aucune liste. Une banque pleine : `make` dit comment passer en banque 33 (`donnees/scripts/LISEZMOI.md`). Les `src/scripts_*.asm` d'avant gardent leur `INCLUDE` dans `main.asm`. Cartouche d'essai : `tools/tests/test_banques_suite.py` ; inclusion automatique : `tools/tests/test_scripts_missions.py`.

**Place en banque 0 : le grand nettoyage (T62, 18 novembre 2026).** Mesure avant : **2 049 octets libres** (seuil 2 048 : un octet de marge).
Mesure après : **4 145 octets libres**. Déplacé : `Sauvegarde` (870 → 175 octets restés), `Transition` (933 → 105), `joueur.asm` (314 → 18),
`script.asm` (EssayerParler, TrouverParleur, RegardVersJoueur : 687 → 415) et, de `missions.asm`, `InitMissions` et `CmdFinMission`. Le seuil de 2 048 n'a pas bougé.
Les plus gros restes en banque 0 (`python3 -I tools/budget.py`, puis la liste des sections) : `TablesMoteur` 1 882 (palettes et listes de morceaux ;
**les listes `Morceaux_` de tous les personnages à poses ne servent plus : seule la voiture lit la sienne**, bon candidat pour le prochain nettoyage, côté `tools/cartes.py`),
`DessinsPersos` 1 105 (poses, lues par les tests dans la mémoire : à déplacer avec leurs tests), `DialogueTextes` 856 (tourne avec la banque du texte visible :
reste en banque 0), `Video` 820 (file vidéo : reste), `Ecran` 670, `Carnet` 638, `Son_musique_banque0` 509.

**Place en banque 0 : le deuxième ménage (T75, 18 novembre 2026).** Mesure avant : **2 068 octets libres**. Mesure après : **5 028**. Fait :
- `tools/cartes.py` n'écrit plus les listes `Morceaux_` des personnages à poses (leur entrée de `TableMorceaux` vaut `dw 0`) : 1 743 octets, sans
  toucher un seul octet de code (seule la voiture, sans poses, lit sa liste).
- Les **blocs** des zones sortent de la banque 0 (`tools/dessins.py`) : chaque table est en tête de la section de banque de ses tuiles, et
  `ChargerEcran` en recopie `ZONES_BLOCS_MAX` octets dans `wBlocsCopie` (mémoire vive, `SECTION ... WRAMX`, première utilisation de la
  banque 1 de la mémoire vive). `wZoneBlocs` vaut donc toujours `wBlocsCopie` : les lecteurs (`LireBlocCase`, `RecalculerCollision`, le
  dessin de l'écran) n'ont pas changé. La zone « coffre » n'est jamais chargée par `ChargerEcran` : ses blocs sont en banque `BANQUE_COFFRES`, avec `CoffreBloc`.
- **Un déplacement essayé puis défait** : le corps de `perso.asm` (`DessinerPerso`, `DessinerJoueur`...) en banque `BANQUE_HEROS`. Il passait
  (268 octets) mais deux tests (`test_accessoire`, `test_carnet_episodes`) échouaient : ils écrivent le registre de banque à la main puis
  appellent une routine au début d'un tour de boucle ; tout saut lointain exécuté entre-temps (ici un par image dans `PreparerPersonnages`)
  remet la banque que `hBanque` croit visible et la leur disparaît. **Mesuré** : un `hook` sur les routines n'a jamais été atteint.
  Même raison que le piège 4 ci-dessous. Les poses (`*_POSES`) sont liées à ce corps : elles restent en banque 0.
Les plus gros restes en banque 0 : `DessinsPersos` 1 705 (poses : lues par `DessinerPerso` à chaque image, et par les tests), `DialogueTextes` 1 102
(tourne avec la banque du texte visible), `Video` 820, `Ecran` 710, `Carnet` 640, `Son_musique_banque0` 509, `TablesMoteur` 491, `Script` 415.
Pour aller plus loin il faudra d'abord changer les tests qui écrivent le registre de banque à la main (`appeler_en_banque`).

**`entree_lointaine` (T62) : comment sortir une routine de la banque 0 sans rien changer pour ceux qui l'appellent.** La macro (`src/materiel.inc`) écrit
la routine d'entrée (6 octets, même nom qu'avant) ; le corps s'appelle `Nom_corps` et vit dans une `SECTION ... ROMX, BANK[BANQUE_...]`.
Elle passe par `SautLointain` (`src/banques.asm`), qui, contrairement à `AppelLointain`, **ne change ni A, B, HL ni la retenue**, à l'aller comme au retour.
Cinq pièges, tous mesurés pendant T62 :
1. Un **corps ne doit pas changer de banque lui-même** (`ChangerBanque`) : il se couperait la branche. Ce qui lit une autre banque (`ChercherPorte`, `CopierLointain`...) reste en banque 0 ou passe par `CopierLointain`.
2. Une **commande de script qui lit son paramètre** (`ScriptOctet`) doit rester en banque 0 : le paramètre est lu dans la banque du script, que le saut remplacerait (`CmdMission`, `CmdEtape`, `CmdNote` ont été essayées : le jeu s'arrête). Une commande sans paramètre peut partir.
3. Rien de ce qui est appelé **depuis une interruption** ne part (`SautLointain` utilise `hSaut...` en HRAM).
4. Un test qui lit `hBanque` à un instant au hasard (`test_ecran_absent_refuse`) échoue si le corps qui tournait à cet instant est dans une autre banque : `PreparerPersonnages` et `DessinerPersonnagesEcran` sont donc restés en banque 0.
5. Une entrée qu'aucun autre fichier n'appelle doit quand même être visible des tests (fichier `.sym`) : la macro l'exporte.
Ajouter une section de ce genre à `tools/budget.py` : son nom finit par `_moteur` (classée « code du moteur »).

## 1 bis. Ce que T25 a réservé pour le jalon 2

Tout est dans `src/materiel.inc` (états, banques, plages de drapeaux), `src/script.inc` (commandes) et
`src/sauvegarde.inc` (octets de sauvegarde). Chaque numéro pointe vers une routine **vide** qui rend la main : le
ticket qui l'écrit remplace le contenu de la routine, dans son fichier, et rien d'autre.

**États** (13 : 6 du jalon 1, puis 7 réservés). Le plan dit « 12 » parce qu'il oublie `ETAT_SCRIPT`.

| Numéro | État | Ticket | Routine (banque 0, fichier) |
|---:|---|---|---|
| 0 à 5 | `ETAT_EXPLORATION`, `_DIALOGUE`, `_TRANSITION`, `_SCRIPT`, `_CARNET`, `_FIN_MISSION` | jalon 1 | inchangées |
| 6 | `ETAT_TITRE` | T32 | `EtatTitre` (`titre.asm`) |
| 7 | `ETAT_CHOIX` | T33 | `EtatChoix` (`choix.asm`) |
| 8 | `ETAT_PRENOM` | T34 | `EtatPrenom` (`prenom.asm`) |
| 9 | `ETAT_COFFRE` | T45 | `EtatCoffre` (`coffre.asm`) |
| 10 | `ETAT_CARTON` | T36 | `EtatCarton` (`episode.asm`) |
| 11 | `ETAT_FIN_EPISODE` | T36 | `EtatFinEpisode` (`episode.asm`) |
| 12 | `ETAT_MINIJEU` | T55 | `EtatMiniJeu` (`minijeux.asm`) |

Une routine d'état est en **banque 0** (le saut de la table ne change pas de banque). Son corps peut vivre dans la
banque du chantier : la routine d'état appelle alors `AppelLointain`. Pour l'écran : les sept nouveaux écrans
plein cadre prennent le **modèle de `fin_mission.asm`** (écran éteint, décor redessiné, personnages éteints par
`rLCDC`, un « CONTRAT » en tête de fichier). Ils n'ont besoin d'aucune ligne dans `interruptions.asm` ni `boucle.asm`.
Pour une boîte de dialogue ou un carnet par-dessus : `hBoite` et `hCarnet`, comme avant.

**Commandes de script** (9 nouvelles, 16 à 24). Chaque macro est déjà dans `script.inc` ; chaque routine vide lit son
octet de paramètre (s'il y en a un) et passe à la suite. **Le format du paramètre est PROVISOIRE** : un ticket qui
veut un autre format le dit à la session principale (un script déjà écrit se décalerait).

| Numéro | Commande | Paramètre | Ticket | Routine (fichier) |
|---:|---|---|---|---|
| 16 | `SC_EPISODE` | 1 octet : numéro d'épisode | T35 | `CmdEpisode` (`episode.asm`) |
| 17 | `SC_CARTON` | aucun | T36 | `CmdCarton` (`episode.asm`) |
| 18 | `SC_FINEPISODE` | aucun | T36 | `CmdFinEpisode` (`episode.asm`) |
| 19 | `SC_COFFRE` | 1 octet : sorte ou numéro de coffre | T46 | `CmdCoffre` (`coffre.asm`) |
| 20 | `SC_MINIJEU` | 1 octet : numéro de mini-jeu | T55 | `CmdMiniJeu` (`minijeux.asm`) |
| 21 | `SC_SON` | 1 octet : numéro de bruitage | T56 | `CmdSon` (`son.asm`) |
| 22 | `SC_MUSIQUE` | 1 octet : numéro de morceau | T57 | `CmdMusique` (`son.asm`) |
| 23 | `SC_MOMENT` | 1 octet : le moment | T52 | `CmdMoment` (`saisons.asm`) |
| 24 | `SC_SAISON` | 1 octet : la saison | T52 | `CmdSaison` (`saisons.asm`) |
| 28 | `SC_DONNEROBJET` | 1 octet : numéro d'objet (`OBJET_xxx`) | T100 (réservé par le directeur) | `CmdDonnerObjet` (`donner_objet.asm`, banque 0 : elle lit son paramètre) |
| 29 | `SC_RELANCE` | 2 octets : adresse de l'indice (même banque) | RELANCE | `CmdRelance` (`relance.asm`, banque 0 : elle lit son paramètre) |

`donner_objet OBJET_xxx` (T100) : ajoute l'objet à la collection (une fois ; déjà obtenu = rien) et montre UNE boîte commune `objet_recu` (« Tu as reçu un objet ! », `donnees/textes/objet.txt`). À mettre avant `fin_mission` (qui sauve).

`relance .etiquette` (RELANCE, `src/relance.asm`) : numéro **29** pris (mesuré : `SC_NB` valait 29, donc 29 était le suivant libre ; `SC_NB` = 30). Au 3e passage de suite sans avoir avancé, saute à l'indice. **WRAM prise : `wRelance`, 1 octet, non sauvegardé** (remis à zéro par `mission`, `etape`, `fin_mission`, `ChargerEcran`). Banque 0 : 37 octets (4 720 → 4 683 libres). Mode d'emploi : `tools/orchestration/pr/RELANCE.md`. Prochain numéro libre : 30.


Un nom de commande n'a que des lettres (`SC_FINEPISODE`, pas `SC_FIN_EPISODE`) : `tools/tests/test_drapeaux.py` lit `SC_[A-Z]+`.

**Banques** (une par chantier de code ; le corps du chantier y vit, jamais en banque 0).

| Banque | Constante | Chantier | Tickets |
|---:|---|---|---|
| 2 | `BANQUE_ACCUEIL` | C : titre, choix, prénom | T32 à T34 |
| 10 | `BANQUE_EPISODES` | G et D : épisodes, changement de personnage | T35 à T38 |
| 16 à 20 | `BANQUE_TEXTES_SUITE_PREMIERE` à `_DERNIERE` | textes des aventures : **depuis T65** `tools/textes.py` remplit 11 à 15, puis 16 à 20 (il lit 16 et 20 dans `materiel.inc`) | T65 |
| 21 | `BANQUE_CARNET` | K : les trois pages du carnet (Découvertes, Carte, Réglages ; CARNET3, 26 nov. 2026) | T39 à T43, T48, CARNET3 |
| 22 | `BANQUE_COFFRES` | I : coffre, hasard | T44 à T46 |
| 23 | `BANQUE_COLLECTION` | J : collection | T47 à T49 |
| 24 | `BANQUE_CROISEMENTS` | F : autres héros, événements communs | T50, T51 |
| 25 | `BANQUE_TEMPS` | M : saisons, moments, voyage | T52 à T54 |
| 26 | `BANQUE_MINIJEUX` | N : cadre des mini-jeux | T55 |
| 27 | `BANQUE_SON` | S : moteur de son, bruitages | T56 |
| 28 | `BANQUE_MUSIQUE` | S : moteur de musique, morceaux | T57 |
| 29 | `BANQUE_SAUVEGARDE` | A : sauvegarde (corps : écriture, lecture, sommes, `EffacerSauvegarde`), `InitMissions` et `CmdFinMission` | T27, T28, T62 |
| 30 | `BANQUE_HEROS` | E : les quatre héros ; depuis T62 aussi les corps du déplacement du joueur (`joueur.asm`), des transitions (`transition.asm`) et de la recherche du parleur (`script.asm`) | T30, T31, T62 |
| 32 | `BANQUE_MISSIONS_SUITE` | seconde banque des titres, notes et textes de mission (section `MissionsTextesSuite`, fabriquée par `tools/missions.py`) | T65 |
| 33 | `BANQUE_SCRIPTS_SUITE` | seconde banque des scripts : un fichier de scripts écrit `SECTION ..., ROMX, BANK[BANQUE_SCRIPTS_SUITE]` | T65 |

**Plages de drapeaux** (512 numéros : 256 communs, puis 256 propres au personnage joué). Ce sont des réservations :
rien ne les fait respecter avant T29 (l'outil), mais `verifier.py` contrôle qu'elles se suivent sans trou ni
chevauchement. Les 4 aventures ont chacune **les mêmes** numéros propres 256 à 511 : elles ne se disputent pas.

| Numéros | Plage | À qui |
|---|---|---|
| 0 à 31 | `PLAGE_JALON1` | les 15 drapeaux déjà écrits au jalon 1 (bourg, panneau, doudou). T29 a tranché : ils **restent communs**, à leur numéro |
| 32 à 47 | `PLAGE_MOTEUR_COMMUN` | moteur et essais, communs |
| 48 à 175 | `PLAGE_EVENEMENTS` | événements communs : **un octet chacun** (4 bits « vécu par », 4 bits de détail) : 16 événements (T51) |
| 176 à 239 | `PLAGE_COFFRES` | coffres cachés, un drapeau chacun, ouvert une fois pour les quatre : 64 coffres (T46) |
| 240 à 255 | `PLAGE_RESERVE_COMMUN` | à demander |
| 256 à 259 | `PLAGE_MOTEUR_PROPRE` | moteur et essais propres au personnage (épisode d'essai, rejouer) : 4 places (T101 : 32 -> 4, un seul drapeau en servait) |
| 260 à 287 | `PLAGE_AVENTURE_BIS` | T101 : 28 places rendues à l'aventure. L'outil y range les drapeaux `@propre <personnage>` quand `PLAGE_AVENTURE` (décalages jusqu'à 126, ce qu'un script atteint) est pleine. Une mission tient dans UNE zone |
| 288 à 511 | `PLAGE_AVENTURE` | l'aventure du personnage : **une plage par mission**, que la mission déclare (T37) |
| *(octets 64 à 127)* | `ZONE_HAUTE_*` (ticket PLACE, 25 nov.) | **3e zone de l'aventure** : les octets de script 64 à 127 ne sont plus des communs mais les propres de décalage 127 à 190 (numéros 383 à 446, dans `PLAGE_AVENTURE`). 64 places par personnage, dans le bloc de sauvegarde qui existe déjà. Ce ne sont pas des `PLAGE_` (elles recouvrent le milieu de `PLAGE_AVENTURE`) |

**Événements communs (T51).** `@evenement <nom> <commentaire>` dans `donnees/drapeaux.txt` réserve **un octet** de
`PLAGE_EVENEMENTS` (8 numéros de suite, dans l'ordre des déclarations) et fabrique `DR_<NOM>_VU_GENDARME / _ELEVE /
_EDUCATRICE / _ROUXY` (chacun ne pose que le sien) et `DR_<NOM>_DETAIL0 à 3`. **Limite** : un script ne nomme que les
communs 0 à 127, donc **10 événements** (octets 48 à 127) ; l'outil refuse le 11e, les 6 derniers octets (128 à 175) ne
s'atteignent que par l'assembleur (`TesterDrapeau` avec le numéro). **Règle** : un script ne lit « vécu par un autre »
que pour choisir une **variante** : `si` / `sinon` portant `; SUITE: .etiquette`, version par défaut et variante qui se
rejoignent et font avancer pareil (`tools/drapeaux.py`, `verifier_evenements` ; la lecture en assembleur n'est pas vue).

**Octets de sauvegarde** : voir `src/sauvegarde.inc`, qui recopie à la lettre les deux tableaux de `docs/v2/02`,
partie 10 : un bloc commun de 112 octets (`SVC_...`), un bloc de 158 octets par personnage (`SVP_...`), une copie =
744 octets. Chaque champ a son nom, sa place, sa taille et le ticket qui l'écrit. **T27 met ce format en service**
(le code lit encore l'ancien) ; personne d'autre n'ajoute un octet dans un bloc.

**Depuis le 18 novembre (T63, T64, T66)** : `MISSIONS_MAX` = 40 et `SAUVE_VERSION` = 3 ; les deux tables des missions (2 × 40 octets) remplissent
`SVP_ETAPES` + `SVP_APPRECIATIONS` et sont rangées par la sauvegarde elle-même ; deux octets de `SVP_RESERVE` sont pris par le rejeu en cours
(`SVP_REJEU_MISSION`, `SVP_REJEU_EPISODE`), il en reste 2. `TableTextes` vit en banque 11 : on la lit par `LireEntreeTexte` (`src/dialogue.asm`,
bc = numéro, rend a = banque et hl = adresse), jamais en direct. La collection est pleine : 255 objets, le plafond du tirage.

**Points d'accroche** (tous en banque 0, tous vides, tous marqués `PROVISOIRE` avec le ticket qui les remplit).

| Routine | Appelée par | Entrée | Sortie | Ticket |
|---|---|---|---|---|
| `SonImage` (`son.asm`) | `InterruptionVBlank`, une fois par image, après la file ou les palettes et le réglage de la fenêtre, avant de lever `hVBlank` | aucune | rend **tous** les registres ; ne laisse jamais une autre banque visible ; son temps est à compter | T56 |
| `SauverFinMission` (`sauvegarde.asm`) | `FmFermer` (`fin_mission.asm`), quand le joueur a appuyé sur A sur le bilan | aucune | `ret` ; modifie tout ; n'affiche rien | T28 |
| `CoffreFinMission` (`coffre.asm`) | `FmFermer`, juste après `SauverFinMission` | `wFmMission` = la mission finie | retenue 0 = pas de coffre, la fermeture continue ; retenue 1 = le coffre a pris la main (`hEtat` change), `FmFermer` ne fait rien de plus, le coffre remettra `ETAT_FIN_MISSION` et `wFmPhase = FM_ATTENTE` et rendra alors retenue 0 | T46 |
| `EtatDeDepart` (`titre.asm`) | `Demarrage`, tout à la fin, écran de jeu déjà chargé | aucune | A = l'état où le jeu commence (`ETAT_EXPLORATION` aujourd'hui) | T32 |
| `NoterRepere` et `SauverSiChange` (`sauvegarde.asm`, corps en banque `BANQUE_SAUVEGARDE`) | `LancerScript` (`script.asm`, dernière instruction : `jp NoterRepere`) et `CmdFin` (`script.asm`, juste avant `scf`) | aucune | modifient tout ; `SauverSiChange` appelle `SauverPartie` **seulement si** le repère de l'avancement (drapeaux communs et propres, mission en cours, étape, notes, points, tables des étapes et des appréciations) n'est plus celui du début du script | T92 |
| `TempsDeJeuImage` (`sauvegarde.asm`) | `Boucle`, une fois par image, tous les états | aucune | `ret` ; très court | T28 par défaut : **aucun ticket du plan ne compte le temps de jeu** |
| `InitHeros`, `InitAccueil`, `InitEpisode`, `InitChangement`, `InitCoffre`, `InitCollection`, `InitCroisements`, `InitTemps`, `InitMiniJeux`, `InitSon` (fichier de leur chantier) | `Demarrage`, dans cet ordre, après `InitMissions` (écran éteint, interruptions coupées) | aucune | `ret` ; mettent à zéro les variables du chantier | T30, T32, T35, T38, T44, T48, T50, T52, T55, T56 |
| `CarnetPage3` (Carte, `page3.asm`), `CarnetPage6` (Réglages, `page6.asm`) et la page Découvertes (`decouvertes.asm`) ; **`CarnetPage1`, `2`, `5` n'existent plus (CARNET3)** ; avant : `CarnetPage1` à `CarnetPage6` (`src/carnet/pageN.asm`) | `CarnetComposer` (`carnet.asm`) quand T39 aura écrit la table des pages | `wCarnetImage` rempli par `CarnetFond` | `ret` ; n'écrit que dans `wCarnetImage` | T43 (1 et 2), T41 (3), T48 (4), T42 (5), T40 (6) |

**Fichiers vides, un par chantier** (tous déjà inclus par `main.asm`) : `heros.asm`, `titre.asm`, `choix.asm`,
`prenom.asm`, `episode.asm`, `changement.asm`, `coffre.asm`, `hasard.asm`, `collection.asm`, `croisements.asm`,
`saisons.asm`, `voyage.asm`, `minijeux.asm`, `son.asm`, `bruitages.asm`, `carnet/decouvertes.asm`, `carnet/page3.asm`, `carnet/page6.asm` (CARNET3 : `page1.asm`, `page2.asm`, `page5.asm` ont disparu).

**Deux pièges trouvés en le faisant**
- Une étiquette que rien n'appelle n'entre pas dans le fichier `.sym` si elle n'est pas dans un `EXPORT` : un test qui la
  cherche par son nom ne la trouve pas. Chaque fichier vide a son `EXPORT`.
- `tools/budget.py` refuse (test `test_budget`) une section ROM dont le nom n'est dans aucun type. Les sections des
  chantiers s'appellent `<Module>_xxx` (`Coffre_banque0`, `Son_musique`...) : elles sont rangées dans « Modules du jalon 2 ».
  Un tout petit bout de code peut être rangé par l'éditeur de liens sous `$0100` (dans les trous des vecteurs) : pour
  lire une table de banque 0 dans un test, lire le fichier `.gbc`, pas la mémoire de PyBoy.

## 2. Les fichiers que tout le monde veut modifier

**Gelés depuis T25, pour tout le jalon 2** : `src/materiel.inc`, `src/boucle.asm`, `src/main.asm`, et, une fois chacun,
`src/interruptions.asm` (l'appel `SonImage`) et `src/demarrage.asm` (les `Init...` et `EtatDeDepart`). La table
`TableCommandes` de `script.asm` et les numéros de `script.inc` sont gelés de la même façon (la routine d'une commande
vit dans le fichier du chantier). Un ticket qui croit devoir y toucher s'arrête et le dit.

| Fichier | Ce qu'on y ajoute | Règle |
|---|---|---|
| `src/main.asm` | **gelé** : tous les fichiers du jalon 2 y sont déjà | un fichier nouveau = un ticket qui modifie T25 |
| `src/materiel.inc`, `src/script.inc` | des numéros | **posés par T25** ; le contenu d'une commande est dans le fichier de son chantier |
| `src/boucle.asm` | une ligne de table, un appel par image | **gelé** : la table est complète (13 états) ; l'appel par image est `TempsDeJeuImage` |
| `src/interruptions.asm` | le réglage de la fenêtre | lire d'abord son encadré « QUI TOUCHE A LCDC » ; voir section 3. Gelé : l'appel du son (`SonImage`) y est posé |
| `src/variables.inc` | des variables | **ne plus rien y ajouter** : chaque module déclare les siennes dans sa propre `SECTION` |
| `Makefile` | une dépendance | une ligne à la fin, avec le numéro du ticket en commentaire. Les sous-dossiers de `src/` (`src/carnet/`) sont déjà suivis |
| `tools/tests/outils.py` | une fonction utilitaire | ajouter à la fin ; ne pas changer une fonction existante sans relancer tous les tests |
| `gendarme.gbc` | la cartouche | jamais fusionnée à la main : on la refabrique après la remise à jour depuis `main` |

## 3. Ce qui se partage pendant que le jeu tourne

Ces conflits-là ne se voient pas à la fusion : les fichiers se mélangent sans erreur, et c'est le jeu qui casse.

| Ressource | Qui s'en sert | La règle |
|---|---|---|
| **La couche fenêtre** (carte `$9C00`, registres `WX`, `WY`, bits 5 et 6 de `LCDC`) | la boîte de dialogue (`hBoite`), le carnet (`hCarnet`) | Seule la fin d'image écrit ces registres. Un écran qui veut la fenêtre passe par `hBoite` ou `hCarnet`. Celui qui ouvre redessine **tout** ce qu'il montre, fenêtre éteinte, puis l'allume : il ne compte jamais sur ce qu'un autre a laissé dans `$9C00`. |
| **L'écran entier, éteint puis redessiné** | les transitions, la fin de mission | Avec `di`, fenêtre éteinte, `hBoite` et `hCarnet` à 0. Au retour, l'écran d'avant est rechargé en entier. Chaque écran de ce genre écrit son « CONTRAT » en tête de fichier, comme `src/fin_mission.asm`. |
| **L'état du jeu `hEtat`** | tout le monde | Qui ouvre un écran sait à qui il rend la main. Un script reste le chef pendant ses textes (`CmdDire` remet `ETAT_SCRIPT`). Le carnet ne s'ouvre que depuis l'exploration. |
| **Les personnages cachés** (`wOAM`) | `CacherSousBoite`, `CarnetCacher`, appelées par la boucle | Chaque routine ne fait rien quand son écran est fermé. Un écran nouveau qui cache des personnages les rend à la fermeture. |
| **La file d'écritures vidéo** (64 places, 32 par image) | tout ce qui dessine | On dépose, on n'écrit jamais en direct écran allumé. Une routine qui attend la file (`halt`) ne s'appelle que depuis la boucle du jeu. |
| **Police, cadre, étoiles** (tuiles de la banque vidéo 1, table dans `donnees/interface/police.txt`) et **palette de décor 7** (interface) | boîte, carnet, fin de mission | Un écran nouveau ajoute ses tuiles par `tools/police.py`, à la suite, sans déplacer celles qui existent : le numéro d'une tuile est l'octet du texte. |
| **La mémoire de sauvegarde** (`$A000`) | `src/sauvegarde.asm` seul | Personne d'autre ne l'ouvre. |

**Dette connue.** Chaque écran a son propre drapeau et sa propre ligne dans la fin d'image et dans la boucle. À
deux écrans, ça tient. Les prochains écrans plein cadre (titre, choix du personnage, coffre, mini-jeux) en
ajouteraient chacun une. **T25 ne la rembourse pas** (pas de variable unique pour la fenêtre) : il la contourne. Les
sept nouveaux écrans prennent le modèle `fin_mission.asm` (écran éteint, aucune fenêtre, personnages éteints par
`rLCDC`) et n'ajoutent rien à la fin d'image ni à la boucle. **Un écran qui voudrait la fenêtre autrement que par
`hBoite` ou `hCarnet`** (un nouveau réglage de `WX`/`WY`, un nouvel état de personnages cachés) a besoin d'une ligne
dans `interruptions.asm` ou `boucle.asm` : il s'arrête et le demande ; ce serait alors le moment du ticket « socle »
(une variable qui dit à la fin d'image comment régler la fenêtre).

## 4. Le test de cohabitation

Quand deux tickets touchent une même ligne de la section 3, un test les enchaîne dans les deux sens et vérifie
après chaque passage : l'état est celui attendu, la fenêtre est éteinte si plus rien ne la demande, aucun
personnage n'est resté caché, la file est vide, l'image est identique à celle d'avant.
Modèle : `test_les_trois_ecrans_s_enchainent` (`tools/tests/test_missions.py`).

## T85 : la fin du jeu n'a plus d'echafaudage (18 novembre 2026)
- La mission d'essai numero 38, l'episode d'essai de la fin et le script du bureau sont retires : **le numero de mission 38 est libre** (le test
  `test_fin_jeu.test_une_mission_de_plus_a_l_episode_2_fait_reculer_la_fin` en prend un libre dans une COPIE du jeu, jamais dans le depot).
- Regle : le dernier script de chaque episode finit par `fin_episode` puis `apres_episode`. Rien d'autre. Le premier episode de l'eleve
  qui a des missions et n'est pas fini passe avant ; la fin du jeu ne vient qu'apres le dernier.

## T90 : la barre « VERS LE TRESOR » (18 novembre 2026)
- Elle vit en **page Decouvertes du carnet** (premiere des trois pages depuis CARNET3 ; avant : page 2), rangees 13 a 15 (`src/carnet/barre.asm`, incluse par `decouvertes.asm`, section `CarnetBarre_moteur` en banque `BANQUE_CARNET` : **0 octet de plus en banque 0**). Ses deux regles : la barre ne descend jamais, elle vit dans le carnet.
- Elle compte les missions **des episodes du heros joue** qui ont une appreciation (`wMissionNiveaux`, gardee en rejeu) ou l'etape `MISSION_FINIE` : calcule, jamais un total ecrit en dur. Un episode ou une mission de plus : rien a toucher.
- **Tuiles prises dans la police** (`donnees/interface/police.txt`, mot `tuile`, sans passer par un caractere) : `barre_0` a `barre_8` = `$07` a `$0F` (zone de controle des TEXTES, mais ces tuiles ne sont jamais ecrites dans un texte : on les pose une a une dans `wCarnetImage`), `barre_debut` = `$24`. Il reste `$00` a `$06`, `$25`, `$26`, `$2B` de libres. **La banque video 1 est pleine** (police 0-159, titre 160-195, collection 196-255) : tout dessin de plus passe par une tuile libre de la police ou demande de la place.


## Réservations du jalon 3 (24 novembre 2026, par le directeur)

Un agent qui manque d'un numéro s'arrête et le demande ; il n'en choisit jamais « le suivant libre ».

| Numéros de mission | Réservé à | Remarque |
|---|---|---|
| 12 à 17 | Paquet A du réservoir (contenu) : A1 « Les trois portes » = 12, puis A2, A3, A4, A9 = 13 à 16 ; 17 en réserve | agent contenu, branche `claude/contenu-paquet-a` |
| 18 à 23 | Ticket T95 (découpage des « cinq lieux ») et tickets de moteur du jalon 3 | prendre 18 en premier |
| 0 et 1 | Gendarme (branche `t78-gendarme-ep1`, non fusionnée) | ne pas prendre |
| 24, 38, 39 | Essais et tests | ne pas prendre |
| 25 à 37 | Pris (voir « Jalon 6 » plus bas) | - |
| 38 | Réservée : vestiaire | ne pas prendre |

## T98 : un personnage, plusieurs missions (25 novembre 2026)
- Aucun numero pris : deux macros de `src/script.inc` (`aiguiller`, `proposer`), qui n'ecrivent que des `si`, `sinon`, `aller`. **0 octet de plus en banque 0** (4 821 libres avant et apres).
- Un personnage qui sert plusieurs missions a un fichier `donnees/scripts/perso_<nom>.asm` (son aiguillage) : le fichier d'ecran nomme celui-la.
  Une mission de plus = deux lignes dans l'aiguillage. Regle : `docs/v2/42-un-personnage-plusieurs-missions.md` (qui dit aussi : pas de missions en parallele).
- `tools/missions.py` : `TITRE_MAX` = 16 (la limite du carnet) ; les etapes, notes et lignes de bilan restent a 18.

## Fusion du jalon 4 (25 novembre 2026, par l'integrateur)
- **Numeros de mission pris** : 14 (A3), 16 (A9), 26 (A6), 27 (A7), 28 (A8), 29 (A11), 30 (A12). Non pris : 25 (A5, doublon de « Mon sac », non ecrite). Aucun numero d'etat, de commande ni de banque de plus ; `src/` non touche.
- **Un seul aiguillage Samia** (`perso_samia.asm`, MOU-06) : A8 « Quatre adultes » et A3 « Le mot de retard » commencent tous deux chez elle. Ordre fixe : la visite (tant qu'elle n'est pas finie), puis A8, puis A3. Une seule mission commence a la fois : la mission « en cours » passe en premier (`aiguiller`), puis le garde-fou, puis les `proposer`.
- **Regle pour la prochaine mission** : une mission qui peut COMMENCER chez un adulte garde une liste ecrite a la main de TOUTES les autres missions de l'eleve (`aiguiller DR_X_PRIS, DR_X_FINI, <script ordinaire>`). Il y en a 15 (visite grille, visite lieux, portes 12, oser 13, retard 14, cahier 15, parler 16, plateau 17, respire 18, sac 19, sport 26, chemin 27, quatre 28, coin 29, recre 30), donc 14 lignes par liste. Mission de plus = 1 ligne dans chacun de ces fichiers : `quatre_adultes.asm`, `un_coin_calme.asm`, `recreation.asm`, `sac_de_sport.asm`, `bon_chemin.asm` (2 listes), `perso_samia.asm`, `perso_karim.asm`. Pas de contrôle automatique : le filet est `test_quatre_coin_recre.PRIS_ET_FINI`, a completer aussi.
- **Etat « visite finie » des tests** : `test_college.etat_visite_finie` et `test_visite` levent aussi `quatre_fini`, `coin_fini`, `retard_fini`, `parler_fini` (Samia, Octave et Karim proposent une mission des la visite finie).
- **Tests : ne jamais ecrire un script de test dans `wTempsBloc`** (`test_saisons.jouer_commande` le faisait). `moment N` y lance le calcul des palettes, qui ecrase `wTempsR/G/B` juste apres : l'octet `SC_FIN` etait ecrase, et le script finissait ou non selon ce qui suivait en memoire. On utilise `wCoffreTampon`.
- **Pas encore gardes contre une mission en cours** (non touches : scripts d'autres tickets) : Hugo (`portes`), Lila (`plateau`), Lise (`je_respire.asm`), Mme Chartier (`cahier`). On peut y commencer une mission pendant une autre.


## Jalon 5 : missions libres, fin a 70 %, karate (25 novembre 2026, par l'integrateur)
- **Numeros pris** : mission 25 (A5bis « Un carnet a signer »), 31 (A14 « Lire le panneau »), 32 (A15 « Aider Louane »), 33 (karate) ; mini-jeu `MJ_KARATE` = 12 ; `FIN_POURCENT` (M1, fin du jeu a 70 %). Karate dans l'episode `eleve_06_vendredi` (4 missions au plus par episode).
- **Drapeaux** : 7 drapeaux `*_plus_tard` de plus, DANS la plage de leur mission (sinon « Rejouer » ne les baisse pas). Ils servent aux offres des personnages a plusieurs missions.
- **Garde « une seule mission a la fois » : un seul endroit** (`MACRO autres_missions`, `src/script_eleve.inc`, balise `; AVENTURE: eleve`). **Ceci REMPLACE la regle du jalon 4** (listes ecrites a la main dans chaque fichier). Mission de plus = UNE ligne dans la macro + sa propre ligne `proposer`/`proposer_offre`. `test_ordre_libre.test_la_garde_couvre_toutes_les_missions_de_l_eleve` echoue si une mission de l'eleve manque. Hugo, Lila, Lise, Mme Chartier, l'affiche du hall et `mon_sac` sont gardes aussi (le « pas encore gardes » du jalon 4 est regle).
- **CINQ-LIEUX (25 nov. 2026) : la garde ne BLOQUE plus, elle DEMANDE.** `autres_missions` pose « On change de mission ? » (texte `changer_mission`, propositions.txt) : Non = le script ordinaire du personnage (comme avant), Oui = on continue vers la proposition du personnage. Quand une mission commence (`mission N`, missions.asm) alors qu'une autre est en cours, `AbandonnerMission` (rejouer.asm, banque des episodes) la LAISSE : ses drapeaux (toute sa plage `drapeaux`) sont baisses, son etape revient a 0, son donneur la repropose. Regle : une garde `autres_missions` n'est ecrite qu'UNE fois par chemin (dans l'aiguillage du personnage, pas encore dans le script de sa mission : sinon la question est posee deux fois) ; et la cible de la garde est le script ORDINAIRE du personnage, jamais un script qui commence une mission. Test : `test_cinq_lieux.py`. Aucun numero de plus (ni etat, ni commande, ni drapeau, ni octet de sauvegarde).
- **Plus de barriere « visite finie »** dans les scripts ni les ecrans. La visite garde SON ordre interne (grille puis cinq lieux), rien d'autre. `test_ordre_libre.test_plus_aucune_garde_visite_finie_dans_les_scripts_ni_les_ecrans` le garde.
- **Offres** : `proposer_offre` / `proposer_reporte` (`src/script.inc`), textes `donnees/textes/propositions.txt` (6 textes de 3 lignes de 18 signes au plus). Un personnage a plusieurs missions : « Plus tard » finit la conversation (pas de choix en cascade). Regle complete : `docs/v2/42-...`, partie 3.
- **Pour les tests** : `test_visite.jouer` / `pilote` acceptent les offres tout seuls (`refus=N` pour dire « Plus tard » N fois ; `j.boites_brutes` garde les offres, `j.boites` non) et **ignorent une phase CHOIX a boite vide** (la boite des reponses, validee, est effacee une ou deux images avant la fin de la phase). `tc.etat_visite_finie` leve aussi `karate_fini`.
- **Banques** : `trois_portes.asm` et `lire_le_panneau.asm` passent en `BANQUE_SCRIPTS_SUITE` (33) pour pouvoir viser un aiguillage de la meme banque (`aller` ne change pas de banque). Banque 0 : 4 833 octets libres (seuil 2 048) ; aucun octet de plus en banque 0 pour ce jalon.
- **Signal (T89)** : depuis l'affiche du hall (declencheur de la mission 31), la fleche du hall va a l'affiche avant Karim une fois le plan lu (la chose jouable la plus proche). `test_signal` attend l'affiche (centre X 88), puis Karim apres un aller-retour (depuis l'entree).
- **Mesure de la fusion** : 721 tests distincts en trois tranches de modules (637 s en tout), 0 echec. Mutation controlee : retirer `autres_missions` de `lire_le_panneau.asm` n'echouait AUCUN test avant `test_une_mission_en_cours_l_affiche_du_hall_ne_commence_pas_la_sienne` ; il echoue maintenant.

## Jalon 6 : donner un objet, drapeaux de plus, foot, lieux 1 (25 novembre 2026, par l'integrateur)
- **Numeros pris** : commande `SC_DONNEROBJET` = 28 (`SC_NB` = 29, T100) ; missions 34 (foot « Tir au but »), 35 (« Le CDI »), 36 (« Ma permanence »), 37 (« Un livre court ») ; mission 38 reservee (vestiaire : PRISE depuis, voir « Fusion des quatre branches » plus bas) ; `MJ_FOOT` = 13 (`MJ_NB` reste 14, le mini-jeu d'essai est retire) ; ecrans MOU-13, MOU-14, INT-14 ; episode de l'eleve 7 `eleve_07_les_lieux_calmes`. Aucun octet de sauvegarde, aucune banque, aucun etat de plus.
- **Drapeaux de l'eleve (T101 + lieux 1 + foot)** : la zone principale (decalages 32 a 126) est pleine apres les 8 drapeaux du CDI et de la permanence et les 3 `reserve_jonction*` (octets 244 a 254). « Un livre court » (132 a 135) et le foot (136 a 139) sont dans la zone BIS. **Une mission ne traverse jamais la jonction 254 -> 132** : si on ajoute des drapeaux de l'eleve AVANT les `reserve_jonction*`, ou si l'ordre des fusions change, `make` refuse et dit combien de reserves enlever ou ajouter. Les 3 reserves sont a retirer (ou a utiliser) des qu'une mission a venir est rangee sur le bon cote.
- **Placement de `donnees/drapeaux.txt`** : l'ordre des blocs `@propre eleve` COMPTE (premier arrive, premier place). Ordre actuel (apres la fusion Lea, voir plus bas) : ... karate, CDI, Lea, livre, foot, etang, jardins, parc, vestiaire, permanence. **Les `reserve_jonction*` n'existent plus.**
- **Foot** : Malo (MOU-07) par `perso_malo.asm` ; mission hors episode : `HORS_EPISODE = ("foot",)` dans `test_ordre_libre` (22 missions dans les episodes, 23 avec le foot, mesure) ; la garde `autres_missions` la nomme. Le test garde un seuil « au moins 19 » pour les episodes.
- **Ecrans** : la banque 6 des ecrans deborde `$7000` : la place libre de l'ecran d'essai est a `$7C00` (`test_habitants`, `test_ecran`). Un 15e mini-jeu demande un ticket de sauvegarde (`SVC_MINIJEUX` = 9 octets, `MJ_NB` <= 14).
- **Objets** : T100 branche `donner_objet` dans `bon_chemin`, `un_coin_calme`, `karate`, `le_cdi` (OBJET_EL_CDI), `un_livre_court` (co_carte_mediatheque). ~~PROVISOIRE restants (objet)~~ **PERIME** : branches par OBJETS2 (voir « Fusion des quatre branches » plus bas) ; il n'en reste plus aucun d'objet.
- **Repere de duree (mesure le 25 nov., machine presque seule, 2 coeurs)** : 758 tests distincts, **676 s en quatre tranches de modules** (147 + 215 + 152 + 162 s), 0 echec. Un seul `make test` depasse maintenant 598 s : on lance par tranches (`python3 -I tools/tests/lancer.py test_a.py test_b.py ...`).

## Jalon 6, suite : bourg a pied, arret de tram, village voisin, missions du parc (25 novembre 2026, par l'integrateur)
- **Numeros pris** : missions 3 (« A l'etang »), 4 (« Aux jardins »), 5 (« Avec Rouxy »), episode de l'eleve 8 `eleve_08_au_grand_air`. Inchanges : `SC_NB` = 29, `MJ_NB` = 14, missions 34 (foot), 35 a 37 (lieux), 38 reservee (vestiaire). Aucun etat, aucune banque, aucun octet de sauvegarde de plus. Scripts des 3 missions en banque 33.
- **Drapeaux** : 12 drapeaux de l'eleve ajoutes A LA FIN de `donnees/drapeaux.txt` (zone BIS, apres le foot) : les 3 `reserve_jonction*` ne bougent pas, aucune plage ne traverse la jonction 254 -> 132. Meme regle qu'avant : un drapeau de l'eleve ajoute AVANT les reserves fait refuser `make`.
- **Garde « une seule mission a la fois »** : 3 lignes `aiguiller` de plus dans `autres_missions` (`src/script_eleve.inc`) : 26 missions de l'eleve a nommer maintenant (les 3 du parc comprises).
- **Voyage rapide** : `VOY_MAX` = 6 ; l'eleve a 5 points (BOURG-01, BOURG-02, MOU-01, MOU-02, MOU-05). **Il en reste UN**. Un sixieme point de plus demande de monter `VOY_MAX` (un tableau `wVoyListe` de plus).
- **Ecrans partages entre tickets** : `bourg-16.txt` (buissons de la liaison colonne 0 + script de papi Jacques + 3 declencheurs), `bourg-13.txt` (Rouxy + bancs), `mou-05.txt` (abri du T10 : portes en (1,11) et (2,11) ; les tests arrivent en (1,12)). Un test qui marche dans ces ecrans lit les cases, il ne les recopie pas.
- **Village voisin** : la liste des ecrans du village est `donnees/village.txt` (BOURG-01, 02, 04, 06, INT-01, INT-02). Un personnage « croise » peut etre pose dans BOURG-09 a 16. Le jeu de tuiles `interieur` : 174 sur 192.
- **Tests** : `test_heros` joue ses tests de mecanique sur une COPIE du jeu (`make`, ~15 s) ou les trois passages `bas` sont remis. Tout test de marche a pied part du parvis (`test_acces_bourg.au_parvis`).
- **Repere de duree (mesure le 25 nov., 2 coeurs, 2 tranches a la fois)** : 778 tests distincts, 4 tranches de modules (229, 198, 168, 183 tests) en 201, 248, 201 et 259 s, 0 echec ; `make test-wram WRAM=FF` sur parc, acces_bourg, lieux1, foot, donner_objet, drapeaux_recuperes : 54 tests, 91 s, 0 echec. Un seul `make test` depasse 598 s : toujours par tranches.

## Fusion des quatre branches du jalon 6 : brigade, vestiaire, objets, Lea (25 novembre 2026, par l'integrateur)
- **Ordre fusionne** : indice-brigade, vestiaire, objets-promis, lea-doudou (une a la fois ; `make clean && make` + `verifier.py` = NUMEROS COHERENTS apres chacune). Seule la 4e a eu des conflits (3 fichiers, resolus a la main ; `gendarme.gbc` jamais touche a la main).
- **Numeros pris** : mission 38 « Le vestiaire » (ecran MOU-15, porte EPS de MOU-07, Malo) ; mission 2 « Le doudou perdu » devient la mission de Timothee par Lea (episode de l'eleve 8, 4 missions : 3, 4, 5, 2). Aucun etat, aucune commande, aucune banque, aucun octet de sauvegarde de plus. `SC_NB` = 29, `MJ_NB` = 14 inchanges. La mission 38 vit dans l'episode de l'eleve 7 (4 missions) ; le foot reste la seule mission de l'eleve hors episode.
- **Drapeaux de l'eleve : LA PLACE EST PLEINE (124 sur 124).** Mesure : zone principale 95 places + zone BIS 29 = 124 ; l'eleve en declare 124 (reserves retirees). Avec les 4 branches, il y avait 32 drapeaux pour 28 places en zone BIS : `make` refusait. Repartition changee a la fusion (un seul commit, le merge Lea) :
  1. `lea_*` (7) est place en zone principale, juste apres le CDI, a la place de « Ma permanence » (4) + les 3 `reserve_jonction*` (retirees : 7 places pour 7 drapeaux, la plage ne traverse pas la jonction) ;
  2. « Ma permanence » (`perm_*`) passe en zone BIS, EN DERNIER dans `drapeaux.txt` ;
  3. `src/materiel.inc` : `PLAGE_MOTEUR_PROPRE_NB` 4 -> 3, `PLAGE_AVENTURE_BIS_DEBUT` 260 -> 259, `PLAGE_AVENTURE_BIS_NB` 28 -> 29 (la chaine des plages reste sans trou ; un seul drapeau du moteur sert : `moteur_propre_essai`).
  **Consequence : les numeros de tous les drapeaux de la zone BIS (livre, foot, etang, jardins, parc, vestiaire) ont baisse d'un cran, et ceux de `perm_*` ont change** (ils etaient en zone principale). Une sauvegarde faite avec une cartouche du jalon 6 d'avant cette fusion les lirait de travers ; aucune cartouche de `main` n'est touchee (le jalon 6 n'est pas fusionne). **(Resolu le meme jour par le ticket PLACE : 64 places de plus, voir « Place des drapeaux de l'eleve : la zone haute ».) La prochaine mission de l'eleve qui a besoin d'un drapeau n'avait plus de place** : il faut un ticket (rendre des places, ou passer des drapeaux de l'eleve en communs, ou agrandir la zone). C'est la ressource la plus tendue du jeu.
  Ne pas remettre de `reserve_jonction*` : plus aucune plage n'est coupee. Tout test qui nomme « des drapeaux de plus » pour l'eleve doit accepter zero (`test_drapeaux_recuperes`, corrige).
- **Garde « une seule mission a la fois »** : `autres_missions` (`src/script_eleve.inc`) nomme maintenant 28 missions de l'eleve : les 26 d'avant + `DR_VEST_*` + `DR_LEA_*`. `test_ordre_libre` la controle.
- **Malo (`perso_malo.asm`)** : l'aiguillage porte 4 missions (recreation, foot, la visite, vestiaire). Le vestiaire est propose par `proposer_offre` apres le foot. Le tour qui tourne : voir l'en-tete du fichier et `test_vestiaire` (3 tests d'enchainement).
- **Objets (OBJETS2)** : `donner_objet` est branche dans `lire_le_panneau`, `mon_sac`, `sac_de_sport`, `foot`, `quatre_adultes` (3 cartes), `recreation`, `aider_louane`, et dans Lea (`co_bille`). 3 cartes de l'educatrice sont RENOMMEES en place dans `donnees/collection/objets.txt` (Agathe, Louane, Lise) : seul le nom change. `je_respire` et `carnet_de_liaison` restent SANS objet (decision, voir OBJETS2.md). La ligne « PROVISOIRE restants (objet) » du jalon 6 est perimee : aucun PROVISOIRE d'objet ne reste.
- **PROVISOIRE qui restent** (hors `src/heros.asm`, `src/voyage.asm`, `src/changement.asm`, `src/choix.asm`, `src/croisements_table.inc`, `src/sauvegarde.asm`, `src/scripts_visite.asm`, `src/signal.asm`, `src/lecture.asm`, `src/coffre.asm`, qui n'ont pas change) : `donnees/scripts/lire_le_panneau.asm` et `donnees/ecrans/mou-08.txt` (aucune tuile d'affiche), `donnees/scripts/carnet_de_liaison.asm` (maman n'a que le trait « Maman »), `donnees/missions/essai39.txt` (T63).
- **Ecrans partages entre tickets** : `bourg-16.txt` (buissons de la liaison + papi Jacques + l'habitant de l'indice en (12, 12)) ; `mou-07.txt` (la porte EPS remplace une fenetre) ; `bourg-01/02/04.txt` (Lea). `test_lea` marche a pied par la liaison de BOURG-16 et passe a cote de l'habitant sans etre bloque (mesure).
- **Tests changes pour que le melange marche** (voir le rapport) : `test_missions_libres` (place de script libre 0x200), `test_drapeaux_recuperes` (l'eleve n'a plus de place libre), `src/script_eleve.inc` (deux lignes de garde), `donnees/drapeaux.txt` (ordre des blocs).
- **Repere de duree (mesure le 25 nov. 2026, 2 coeurs, tranches lancees deux a la fois)** : **787 tests distincts, 0 echec** en quatre tranches de modules de 197, 197, 197 et 196 tests : 126, 128, 203 et 339 s (environ 467 s de mur). Avant la fusion : 778 tests, tranches de 201, 248, 201 et 259 s. `make test-wram WRAM=FF` sur vestiaire, lea, indice_brigade, donner_objet, drapeaux_recuperes, foot : 43 tests, 54 s, 0 echec. Un seul `make test` depasse `timeout 598` : toujours par tranches.

## Place des drapeaux de l'eleve : la zone haute (ticket PLACE, 25 novembre 2026)
- **Probleme (mesure)** : 124 drapeaux sur 124 pour l'eleve (zone principale 95 + zone BIS 29), 30 missions prevues dont 4 sans place.
- **Ce qui a ete mesure** : un script nomme 255 octets (128 communs 0 a 127, 127 propres 128 a 254). Les communs declares : **44** (rangs 0 a 43), plus 1 evenement d'essai (octets 48 a 55). Les octets 56 a 127 (72) ne servaient a rien : ils etaient gardes a des evenements qui n'existent pas. Dans le bloc de sauvegarde du personnage (256 bits), les decalages 127 a 255 existaient mais aucun script ne pouvait les nommer. Aucun drapeau de l'eleve n'est inutilise (les 124 sont lus par un script, un ecran ou un test).
- **Fait** : les octets `ZONE_HAUTE_OCTET` (64) a 127 designent maintenant les propres de decalage `ZONE_HAUTE_DECALAGE` (127) a 190. `src/materiel.inc` (3 constantes), `AdresseOctet` dans `src/drapeaux.asm` (+8 octets), `tools/drapeaux.py` (3e zone, `NB_MAX` lu dans `materiel.inc`, `places_aventure()`).
- **Gain** : 64 places de plus par personnage. L'eleve : 124 declares, **64 libres**. Banque 0 : 4 788 -> 4 780 libres (seuil 2 048).
- **Prix** : les communs nommables s'arretent a l'octet 63, donc **2 evenements** nommables dans un script au lieu de 10 (un seul existe, celui des tests). Les octets 128 a 175 des evenements et les coffres (176 a 239) n'ont pas bouge : ils ne s'atteignent que par l'assembleur.
- **Regles** : un drapeau `@propre <qui>` va dans la zone haute quand les deux autres zones sont pleines (ordre du fichier : AUCUN numero deja declare ne bouge). Une mission tient dans UNE zone (le controle de `episodes.table_rejouer` dit « deux zones differentes »). Un drapeau commun ne peut plus avoir un numero >= 64. Un octet de drapeau ecrit a la main dans un `.asm` (pas un `DR_`) doit suivre la meme carte.
- **Sauvegardes** : `SAUVE_VERSION` inchangee, `SVP_DRAPEAUX` inchange (32 octets). Une sauvegarde faite avant ce ticket se relit **a l'identique** : les 124 drapeaux deja declares gardent leur numero et leur octet (verifie, voir `test_place_drapeaux`). Les bits de la zone haute valent 0 dans une vieille sauvegarde (le bloc n'a jamais ecrit ces decalages). Seule exception : une sauvegarde de l'eleve qui aurait ECRIT un commun d'octet 64 a 127 (aucun n'existe dans le jeu : mesure).
- **Test** : `tools/tests/test_place_drapeaux.py` : l'eleve garde au moins 40 drapeaux libres (`PLACE_LIBRE_MIN`) ; les 40+ drapeaux de plus passent l'outil ; PoserOctet / TesterOctet / OterOctet, un script, la sauvegarde et « Rejouer » sur la zone haute. Retire le `add` de `AdresseOctet` : ces tests echouent (verifie).
- **A savoir pour les 4 dernieres missions** : leurs drapeaux se declarent a la FIN de `donnees/drapeaux.txt`, dans un bloc `@propre eleve`, comme avant ; l'outil les met en zone haute tout seul. Quand elles auront pris plus de 24 places (64 - 40), `test_place_drapeaux` echouera : c'est le signal pour redonner de la place, pas pour baisser le seuil.

## Rencontres, Karim, Carte (25 novembre 2026, par l'integrateur)
- **Aucun numero pris** (ni etat, ni commande, ni mission, ni drapeau, ni banque, ni octet de sauvegarde). Donnees seulement : `donnees/scripts/rencontres.asm` (papa en MOU-03, maman en MOU-02, deux boites chacun, sans drapeau), un declencheur sur le comptoir de MOU-08 (Karim), et trois lieux de la carte du quartier de l'eleve dans `src/carnet/page3_donnees.inc` (college MOU-05, papa MOU-01, maman MOU-02 ; masque `MASQUE_QUARTIER` = l'eleve seul).
- **Regle** : un ecran de l'eleve n'est un « lieu » de la carte que s'il a une ligne dans `CarteTableLieux` ; la rue du college (MOU-03) n'en a pas, rien n'y clignote. Un seul jeu de personnages par ecran : MOU-02 et MOU-03 en ont maintenant un chacun (les rencontres), donc un ticket qui veut un autre croise dans ces deux ecrans doit s'en servir ou le remplacer.
- **Tests changes pour que le melange marche** : aucun par l'integrateur (`test_signal` avait ete mis a jour par la branche Karim : la fleche d'aide du hall va au guichet).
- **Repere de duree (mesure le 25 nov. 2026, 2 coeurs, deux tranches a la fois, load 0,2 au depart)** : **795 tests, 0 echec** en quatre tranches de 213, 187, 204 et 191 tests : 211, 107, 318 et 141 s (environ 529 s de mur : 211 s pour la premiere paire, 318 s pour la seconde).

## Episode 9 « Un coup de main » et la fin jouee a pied (25 novembre 2026, par l'integrateur)
- **Numeros pris** : missions 6 (« Le plan du hall »), 7 (« A son rythme »), 8 (« Le jeu de roles »), 9 (« Un pain merci ») ; episode de l'eleve 9 `eleve_09_un_coup_de_main` (4 missions). 16 drapeaux de l'eleve de plus (`@propre eleve`, fin de `donnees/drapeaux.txt`, zone haute) : **140 declares sur 188 places, 48 libres** (seuil `PLACE_LIBRE_MIN` = 40 ; quand il restera moins de 40, `test_place_drapeaux` echouera : redonner de la place, ne pas baisser le seuil). Aucun etat, aucune commande, aucune banque, aucun octet de sauvegarde, aucun objet de plus. `SC_NB` = 29, `MJ_NB` = 14 inchanges. Numeros de mission libres : 20 a 23.
- **Nombre de missions** : 31 dans les episodes de l'eleve (le foot, 34, est hors episode : non compte), seuil de fin 70 % = **22** (`FIN_POURCENT` dans `src/episode.asm` ; le test le recalcule, ne le recopie pas).
- **Offres** : Louane, Karim, Agathe, Sophie et Rene Girard (nouveaux aiguillages `perso_sophie.asm`, `perso_girard.asm`) proposent la nouvelle offre EN DERNIER dans leur liste. Un titre de mission ne contient pas de virgule (le site du livre decoupe sur « , »).
- **Regle de test** : `tools/tests/test_fin_a_pied.py` est LE test de bout en bout de la fin. Une mission nouvelle de l'eleve doit avoir un parcours dans `PLANS` (`tools/solution/captures.py`), sinon ce test echoue en disant laquelle. `tools/solution/captures.py` s'importe dans un test PAR SON CHEMIN (il y a un autre `captures.py` dans `tools/`) ; ses remplacements de photos ne se font que lance a la main.
- **Repere de duree (mesure le 25 nov. 2026, 2 coeurs, deux tranches a la fois, load 0,4 au depart)** : **822 tests, 0 echec** en quatre tranches de 206, 206, 205 et 205 tests : 314, 178, 166 et 294 s (environ 608 s de mur). `test_fin_a_pied` seul : environ 71 s (31 missions a pied). `make test-wram` WRAM=FF et A5 (modules fin, episodes, drapeaux, sauvegarde, episode9 : 117 tests) : 169 et 173 s.
- **PROVISOIRE qui restent** : inchanges (voir la ligne « PROVISOIRE qui restent » de la fusion des quatre branches).


## BRUITAGES : onze bruitages de plus (25 novembre 2026)
- **Numeros pris** : `BRUIT_PAS` 3, `BRUIT_PORTE` 4, `BRUIT_OBJET` 5, `BRUIT_CURSEUR` 6, `BRUIT_MISSION` 7, `BRUIT_MJBON` 8, `BRUIT_MJRATE` 9, `BRUIT_PAROLE` 10, `BRUIT_SAUVE` 11, `BRUIT_FIN` 12, `BRUIT_MUR` 13 ; `BRUIT_NB` = 14. **Prochain numero libre : 14.** Ils vivent dans `src/son.inc` (un seul endroit) ; la table `TableBruitages` (`src/bruitages.asm`, banque `BANQUE_SON`) garde son `ASSERT`. Un nom `BRUIT_xxx` n'a que des lettres apres `BRUIT_` (comme les `SC_` : `lire_constantes` lit `BRUIT_[A-Z]+`).
- **Aucun** etat, drapeau, objet, banque, octet de sauvegarde ni commande de plus. Banque 0 : 4 780 -> 4 758 octets libres (seuil 2 048 inchange). Un appel de bruitage = `ld a, BRUIT_xxx` + `call DemanderBruitage` (5 octets, banque 0 ; ne change aucun registre autre que A).
- **Regles** : un bruitage fait 60 images au plus (`BRUIT_FIN` : 120), sur la voie 2 ou 4, volume de depart 10 au plus, enveloppe descendante ; `test_bruitages.py` le mesure sur TOUS les bruitages. **Jamais** de bruitage lance a chaque image : un geste = un nombre d'appels connu (le pas : 1 par 16 pixels ; le mur : 1 par appui, `hTouchesNouvelles`). Un bruitage de plus se branche avec un test qui compte les appels (`compter(jeu)` dans `test_bruitages.py`).
- **Une demande par image** (la derniere gagne) : deux bruitages de la meme voie dans la meme image, le premier est perdu ; sans danger (mesure : `test_un_bruitage_lance_pendant_un_autre_ne_plante_pas`).


## INTRO-MUSIQUE : la musique a trois moments, et l'intro de la partie neuve (25 novembre 2026)
- **Regle de l'auteur : la musique n'a lieu qu'a TROIS moments** (le titre, l'intro, l'ecran du trésor). Partout ailleurs : silence, les bruitages seuls. Qui la demande (et qui l'arrete) : `TiCommencer` / `TiSortir` (`titre.asm`, `MUS_TITRE`, boucle), `InCharger` / `InPasser` (`intro.asm`, `MUS_INTRO`, une fois), `P6TresorEntrer` / `P6TresorSortir` (`carnet/page6.asm`, `MUS_FIN`, une fois). Un ticket qui veut de la musique ailleurs demande d'abord a l'auteur. `test_musique_moments.py` mesure les trois moments ET le silence d'exploration (il lit `hMusPhase` et `wMusMorceau` par leur nom dans le `.sym`).
- **Numeros pris** : `MUS_FIN` 1, `MUS_INTRO` 2, `MUS_TITRE` 3 (`MUS_ESSAI` reste 0 ; `MUS_NB` = 4). Ils sont fabriques par `tools/musiques.py` dans `build/donnees/musique_numeros.inc` (un seul endroit, ordre alphabetique des fichiers de `donnees/musiques/`) : **un morceau de plus peut decaler ces numeros**, les tests les lisent par leur nom. **Fin de flux `$FE`** (`MUS_FINI`, `src/musique.asm`) : le morceau ne reboucle pas, la voie se tait pour de bon ; on l'ecrit avec la ligne `sans_boucle` dans le fichier du morceau (`intro.txt`, `fin.txt`). `$FF` (`MUS_BOUCLE`) reboucle, comme avant.
- **L'intro** (`src/intro.asm`, incluse a la fin de `choix.asm` : `main.asm` est gele) : **aucun etat de plus** (`hEtat` reste `ETAT_CHOIX`), aucune commande de script, aucune banque, aucun drapeau, aucun objet, aucun octet de sauvegarde. Un seul numero local : `CH_INTRO` = 7, une phase de `wChPhase` (dans `choix.asm`, apres `CH_REENTREE` : les six autres n'ont pas bouge). Les phases `IN_xxx` et `wIn...` sont a l'intro seule. Elle commence quand `IntroDemarrer` (appelee par `ChCharger`, chemin T80) voit que Timothee n'a jamais joue (`SVP_JAMAIS`) ; elle rend la main a `ChLancer` (`wChPhase = CH_LANCE`, ecran allume et tout blanc). Son contrat est en tete de `intro.asm`. Une partie gardee (rallumee avec sa sauvegarde) ne la voit jamais.
- **Memoire** : **WRAM0 est pleine** (26 octets libres le 25 novembre, avant l'intro). Les variables de l'intro (30 octets) sont en `SECTION "VariablesIntro", WRAMX` : la banque 1 de la memoire vive (`rSVBK` n'est jamais touche), comme `wBlocsCopie`. Un ticket qui a besoin de variables de plus les met en WRAMX tant que WRAM0 reste pleine.
- **Tuiles** : l'intro charge 6 tuiles en banque video 1 a partir de la tuile `POLICE_NB_TUILES` (160, les memes places que le titre et le choix : l'ecran est detruit par `ChLancer`, comme apres le titre). Dessins : `donnees/interface/intro/dessins.txt` ; textes : `textes.txt` ; `test_intro.py` compare les deux a la cartouche.
- **Tests qui partent du titre** : une partie neuve passe maintenant par l'intro. Les tests attendent l'exploration avec `outils.jusqu_a_l_exploration(jeu)` (elle saute l'intro avec B) ; `outils.intro_attend(jeu)` dit que l'intro attend une touche. Banque 0 : 4 758 -> 4 741 octets libres (17 octets : le `$FE` du moteur et quatre appels de `LancerMusique`) ; seuil 2 048 inchange.


## SIMPL : quatre branches fusionnees (26 novembre 2026, par l'integrateur)
- **Ordre des fusions** : SIMPL-C (Lise : sac, respire, CDI), SIMPL-D (Lea, Sophie : doudou, pain), SIMPL-B (Karim, Samia, Hugo : trois portes, bon chemin, quatre adultes, retard, plan du hall), SIMPL-A (visite, vestiaire). Contenu seul (`donnees/`, `tools/tests/`, une mission de `src/scripts_visite.asm`) : **aucun numero de plus** (etat, commande, drapeau, mission, banque, objet, octet de sauvegarde). Banque 0 : 4 683 octets libres, inchange (mesure sur `build/gendarme.map`, seuil 2 048).
- **Regles nouvelles** : (1) parler a la personne LANCE la mission (`proposer` : sans question et sans report possible ; `proposer_reporte` : sans question, mais un drapeau « plus tard » LEVE passe son tour). Un personnage a plusieurs missions lance la **premiere pas finie**, sans « Plus tard » : Samia = la visite (`proposer`, A), puis Quatre adultes, puis Le mot de retard (`proposer_reporte`, B) ; Karim = Oser demander, A qui parler ?, Karate (sa propre question), Le plan du hall ; Malo = les cinq lieux (priorite de A, pose sa question), Tir au but (sa question), Le vestiaire (lance). (2) Les drapeaux « plus tard » de Karim et de Samia ne sont plus poses par aucun joueur : les tests les posent a la main (`reporter()` de `test_ordre_libre.py`). (3) `visite_grille_plus_tard` sert a Malo (les cinq lieux reportes) ; `panneau`, `plan_salle`, `plan_self`, `portes_aide`, `portes_plaque`, `chemin_panneau`, `lea_*_plus_tard`, `pain_plus_tard`, `respire_bis`, `cdi_plus_tard` : declares, plus poses (un drapeau ne se retire pas). (4) `relance` : un seul compteur par ecran (Lea et Sophie, BOURG-04, le partagent).
- **Conflits resolus a la main** : `tools/tests/test_episode9.py` (nombre de textes : plan du hall 9 de B, pain 9 de D) ; `donnees/scripts/perso_samia.asm` (la visite en `proposer` de A + les deux autres en `proposer_reporte` de B) ; `tools/tests/test_ordre_libre.py` (docstring, test du mot de retard : on joue d'abord « sans report la visite est lancee », puis « report de Quatre adultes -> retard » avec la visite posee finie ; `cas` : Samia 2 missions + report, Louane 1 mission). `perso_malo`, `perso_karim`, `donnees/drapeaux.txt`, `test_college`, `test_quatre_coin_recre` : fusion automatique sans conflit.
- **Test de cohabitation** : `tools/tests/test_simpl_melange.py` (4 tests : Malo recreation en cours avant les cinq lieux ; Samia visite -> quatre adultes -> retard sans question ; Lise pendant Quatre adultes puis « Je respire » lance sans question ; une mission de Lise en cours, Samia et Karim passent par « On change de mission ? »).
- **Decisions de l'auteur, NON tranchees** : (a) « Quatre adultes » : 3 etapes de carnet mais 4 conversations (Samia + 3 adultes) ; 3 conversations = « Trois adultes », une carte de moins ; (b) Samia et Karim lancent la premiere mission pas finie sans « Plus tard » (le Plan du hall est la 4e de Karim).
- **A regenerer** : `docs/solution/*.md` des missions touchees (ancien parcours) ; `tools/solution/captures.py` : PLANS de Lea/Lise a verifier (notes C et D).

## TEXTES : quatre branches fusionnees (26 novembre 2026, par l'integrateur)
- **Ordre des fusions** : TEXTES-J (visite, college, propositions), TEXTES-H (douze conversations de l'ecole), TEXTES-I (huit conversations calmes), TEXTES-K (maison, village, mediatheque). Aucun conflit de fichier (chaque branche avait ses fichiers de textes ; `test_lieux1.py` : H et I, fusion automatique). Contenu seul, plus un `dire` de plus dans deux scripts (voir ci-dessous).
- **Les trois voix** (regle pour tout texte nouveau) : (1) un PERSONNAGE a son nom en etiquette et dit « tu » ; (2) TIMOTHEE (etiquette ou `@ Timothée`) dit « je » : il redit son choix, puis dit son « A retenir » ; (3) la NARRATION est `@` seul et ne dit JAMAIS « tu » (ses questions sont « Que faire ? »). Plus de « mission », « bravo », « reussi », « prouve » dans une boite. Tests : `test_textes_j/h/i/k.py`.
- **Piege : une boite sans `@` reprend le locuteur de l'etiquette** (`[id] Louane` : toutes les boites suivantes sont a Louane tant qu'une boite n'ecrit pas `@ Autre`). Pour qu'une reponse commence par Timothee : soit l'etiquette est `Timothée` (puis `@ Personnage` pour la reponse), soit la 1re boite est `@ Timothée`. Un `{choix}` a une suite : la suite COMMENCE par la boite de Timothee qui redit son choix ; aucun script ne bouge pour ca.
- **Exception, deux `dire` de plus** : apres « Oui » d'une offre, le script enchaine directement. `proposer_offre_echo` (src/script.inc, 7e parametre = texte de Timothee) sert a Louane (`offre_louane_oui`) ; Malo a un `dire TEXTE_OFFRE_MALO_OUI` dans `.ouiLieux` (src/scripts_visite.asm). Karim et Samia ne posent plus de question depuis SIMPL-B : `offre_karim` et `offre_samia` ne servent plus (textes gardes, `test_visite` les lit). Les autres `proposer_offre` : l'echo est la 1re boite du texte de la mission. Test : `tools/tests/test_textes_oui.py`. Le pilote de `test_visite.py` retire ces deux boites avec les offres (`retirer_les_offres`).
- **Noms permis** (decision de l'auteur, depot prive : « on met les noms, c'est pas secret ») : « COLLEGE ROMAIN ROLLAND » sur les panneaux (college, visite, bon chemin), « Sophie Garnier », « René Girard », « Nadia Morel » en toutes lettres. Restent interdits dans le jeu : secret ou cle, donnee de sante, mot medical, adresse precise, age d'enfant reel. `docs/README.md`, `CLAUDE.md`, `consigne-commune.md`, `.claude/agents/auteur-contenu.md` corriges.
- **Place des banques de textes** (octets libres ; une banque ne coupe jamais un texte) : avant (jalon-6, 05f1284) 11 = 172, 12 = 25, 13 = 11 139 ; apres J 49 / 77 / 8 588 ; apres H 155 / 44 / 6 352 ; apres I 107 / 100 / 4 500 ; apres K 125 / 30 / 1 298 ; **final (avec les echos « Oui ») 39 / 0 / 1 182**. Les banques 14 et 15 (puis 16 a 20, `BANQUE_TEXTES_SUITE_*`) sont vides et servent de debordement : mesure avec 60 textes de plus, le surplus passe en banque 14 (reste libre 3 392) et le jeu se fabrique. Ces trois banques sont pleines : le prochain lot de textes ira en 14, sans rien changer.
- **Tests** : `test_choix.py` (le client du bourg) lisait « Qu'en dites-vous ? » et « Je m'en occupe » ; K a reecrit ce texte : le test lit maintenant « Que faire ? » / « À la brigade » et la 2e ligne de la boite de Timothee. **Retenir** : un test qui recopie une phrase du jeu casse des qu'un lot de textes passe ; le lot de textes lance toute la suite, pas seulement les modules « textes ».
- **Captures** : `docs/captures/T64-avant-bourg09_virginie.png` et `T64-avant-bourg_banc.png` (images de reference de `test_table_textes`) sont SUIVIES : ne jamais les nettoyer avec `git clean`.

## CARNET3 : le carnet a trois pages, et le mot « mission » n'est plus montre (26 novembre 2026, par l'integrateur)
- **Branche fusionnee dans `claude/jalon-6`** : `carnet-3-pages` (apres le pivot « decouvertes » et le moteur). Un seul conflit : le binaire `gendarme.gbc` (refait par `make clean && make`). Aucun conflit de test ni de texte ; **aucun test n'a eu besoin d'etre modifie par l'integrateur** (le carnet avait deja adapte les siens, le pivot n'avait deja change que des textes lus a leur source).
- **Le carnet n'a plus que TROIS pages** : 1/3 Decouvertes (`CARNET_PAGE_DECOUVERTES` = 0), 2/3 Carte (= 1), 3/3 Reglages (= 2). **Plus de pages Collection, En cours, Mes reperes (Agenda), Episodes.** Fichiers disparus : `page1.asm`, `page2.asm`, `page5.asm`, `pages12.inc`, et les tests `test_carnet_pages12`, `test_carnet_collection`, `test_carnet_episodes`. Les numeros de page sont lus dans `src/carnet.asm` (jamais recopies).
- **Le mot « mission » n'est plus montre au joueur** (pivot + carnet) : le joueur voit « chose apprise », « decouverte », « a retenir ». Le mot reste dans le code, les numeros et les noms de fichiers. `test_carnet_decouvertes` verifie que les 31 details n'ecrivent pas « mission ». **Regle pour tout texte nouveau** : pas de « mission », pas de mot de reussite ou d'echec.
- **Phrases du carnet** : `donnees/textes/decouvertes.txt` (31 textes) + `TableDecouvertes`. Elles sont en double de celles des conversations (cout connu, voir `tools/orchestration/pr/CARNET3.md`). **Une mission de l'eleve de plus = une phrase de plus dans ce fichier** (`test_carnet_decouvertes.test_chaque_decouverte_a_sa_phrase_et_sa_ligne` echoue sinon).
- **Mesure apres fusion (26 nov. 2026)** : banque 0 **5 058** octets libres (4 675 avant le carnet) ; banque 21 : 4 618 octets pris ; **banques de textes : 11 = 156, 12 = 77, 13 = 104, 14 = 15 781 libres** (la 14 est presque vide : la place des textes est la, pas dans 11 a 13). Seuil de 2 048 en banque 0 : tient.
- **Rien d'atteignable de moins pour le joueur, a savoir** : porter / enlever un accessoire (`AccBasculer`, personne ne l'appelle) ; « Changer de personnage » (retire des Reglages, d'apres `CARNET3.md` et ses tests). « Rejouer une mission » : non verifie par l'integrateur. Code mort a ranger (ticket de menage) : `src/carnet/page4.asm` (donnees de collection), `rejouer.asm`. Les 8 lignes `PROVISOIRE` de `page2.asm` sont parties avec elle.
