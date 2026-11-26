# V2 - 08 - Plan du jalon 2 : les systèmes communs

Ce document donne la liste numérotée des tickets du jalon 2, leurs dépendances, les chantiers qui peuvent avancer en même temps, et les questions qui bloquent le départ.

Il prolonge `docs/08-plan-de-production.md` : même méthode, mêmes colonnes, même façon de compter. Il remplace la section « Jalon 2 - Chapitre 1 complet » de ce document, qui était écrite pour un jeu à un seul personnage.

**Mis à jour le 17 novembre 2026 :** titre `TIMSTAR`, et plus de saisie de prénom ni de choix d'apparence (décisions de l'auteur). Le ticket T34 disparaît, T33 rétrécit.

**Mis à jour le 18 novembre 2026, au soir (T79, #189) : le virage.** Un seul héros est jouable (Timothée) ; les trois autres deviennent des scènes d'empathie (`24-scenes-empathie.md`). **Conséquences pour ce plan :** (1) les chantiers « Accueil : choix du personnage » (3.3) et « Changement de personnage » (3.5) **ne sont plus des fonctions visibles** : on retire l'écran de choix, on garde le moteur comme mécanisme des scènes (ticket **#190**, pas ici) ; (2) la cible de décembre est **16 missions** au lieu de 40, donc **le plafond de 25 missions (8.3.A, premier ticket) ne bloque plus décembre** : 16 missions à 5 drapeaux propres font 80 sur 95 ; il bloquera de nouveau avant l'épisode 7 si l'élève va à 58 missions ; (3) une scène d'empathie n'a ni points, ni étapes, ni coffre : le moteur doit savoir jouer un script **sans** ces trois choses (`24`, partie 6). Les sections 1 à 8 ci-dessous restent le plan d'origine et ne sont pas réécrites : **le jalon 2 est fini** (partie 8), et ce plan n'est plus que de l'historique.

Font foi, dans cet ordre : `docs/v2/00-cadre.md`, puis `docs/README.md`. La source principale du jalon 2 est `docs/v2/02-systemes-communs.md` (et sa partie 11). Les écarts tranchés sont dans `docs/v2/01-synthese-et-decisions.md`.

L'effort se compte en tickets, jamais en jours. Le dépôt est public : aucune donnée personnelle nulle part.

---

## 1. L'objectif du jalon 2, en dix lignes

1. À la fin du jalon 2, le jeu s'ouvre sur un écran titre et le joueur choisit lequel des quatre personnages il veut être.
2. Chaque personnage a un nom et une apparence fixes : il n'y a rien à saisir, rien à choisir. Les dialogues appellent l'élève « Timothée ».
3. Il joue des épisodes : un carton d'ouverture, 2 à 4 missions, une scène de fin, un écran de fin d'épisode.
4. À chaque mission terminée, il ouvre lui-même un coffre et gagne un objet qu'il n'a pas encore.
5. Il consulte son carnet : ce qu'il doit faire, la carte, la collection, ses épisodes, ses personnages.
6. Il garde sa partie, éteint, rallume, et retrouve son personnage là où il l'avait laissé.
7. Il change de personnage depuis le carnet, hors mission, et retrouve l'autre aventure où elle en était.
8. Il peut refaire une mission ou un épisode déjà fini, sans perdre sa progression.
9. Il croise les trois autres personnages dans la ville, et il entend les premiers bruitages.
10. **Le jalon 2 ne contient aucun contenu d'aventure** : pas d'épisode écrit, pas d'écran nouveau, pas de mission. Seulement le moteur qui les accueillera, et de quoi l'essayer avec un épisode d'essai.

**Ce qui n'est pas dans ce jalon** : les épisodes et les textes des quatre aventures, les écrans de la ville (collège, centre, Service), les mini-jeux eux-mêmes (seulement leur cadre), les accessoires dessinés par-dessus le personnage, le marché et l'échange des jetons, le potager.

---

## 2. Avant de commencer : ce dont le jalon 2 a besoin du jalon 1

Le jalon 2 se branche sur des tickets du jalon 1 qui ne sont pas encore fusionnés (`docs/reprise-jalon-1.md`).

| Ticket du jalon 1 | Pourquoi le jalon 2 en a besoin |
|---|---|
| T17 drapeaux et conditions | T29 coupe ces drapeaux en deux moitiés |
| T18 choix et points | Les appréciations gardées dans la sauvegarde |
| T19 mission : étapes, notes, appréciation | T35 (épisodes), T37 (rejouer) et T46 (coffre de mission) s'y accrochent |
| T20 carnet, page Missions | T39 en fait un carnet à six pages (trois depuis CARNET3, 26 nov. 2026) |
| T21 sauvegarde | T27 et T28 **remplacent** T21 : le format change avant toute diffusion |
| T23 mesure du budget | Donne les chiffres sur lesquels T59 s'appuie |

**Règle : rien du jalon 2 ne commence avant que T19, T20 et T21 soient fusionnés.** T21 peut rester volontairement simple : son format est jeté par T27.

---

## 3. Les tickets du jalon 2

La numérotation continue celle du jalon 1 (dernier ticket utilisé : T24).

**[M]** = le ticket change ce qu'on voit à l'écran : l'agent montre d'abord une maquette, l'auteur valide, puis l'agent code.
**Taille** : P petit, M moyen, G gros. Un « gros » tient encore dans une séance de travail d'un agent ; sinon on le coupe en deux.
« Dépend de » ne cite que les tickets du jalon 2, sauf mention d'un ticket du jalon 1.

### 3.1 Le socle : réservations, cartouche, sauvegarde, drapeaux

| N° | Titre | Ce que ça apporte | Dépend de | Vérifié par | Taille |
|---|---|---|---|---|---|
| T25 | Réserver d'avance les états, les banques, les plages de drapeaux et les points d'accroche | Les chantiers suivants travaillent côte à côte sans se disputer les mêmes lignes. | T23 | Test : le jeu tourne à l'identique, les 12 états répondent (les 7 nouveaux rendent la main tout de suite). `make` passe avec tous les fichiers vides en place. | M |
| T26 | Passer la cartouche à 1 Mo et poser le titre dans l'en-tête | La place pour quatre aventures, et le vrai nom du jeu. | T25, question 2 | Test : en-tête relu (taille `$05`, titre attendu). Jeu identique à l'écran. | P |
| T27 | Écrire le format de sauvegarde par blocs, à la taille élargie | Une sauvegarde qui tient les quatre progressions et ne sera plus à refaire. | T26, T21, question 1 | Test : un bloc écrit puis relu à l'identique ; les quatre blocs de personnage sont indépendants. | M |
| T28 | Deux copies, une somme de contrôle par bloc, bloc abîmé | On peut éteindre pendant la sauvegarde sans tout perdre. | T27 | Test : une copie abîmée à la main est refusée, l'autre est relue ; un personnage abîmé des deux côtés repasse à « jamais joué » sans toucher aux trois autres ni à la collection. | M |
| T29 | Couper les drapeaux en deux moitiés : 256 communs, 256 propres | Chaque aventure a ses drapeaux, sans jamais lire ceux d'une autre. | T27, T17 | Test : un drapeau propre posé par un personnage est vu à 0 par un autre ; un drapeau commun est vu par les quatre. L'outil refuse un script qui lit un drapeau propre d'une autre aventure. | M |

### 3.2 Le personnage joué

| N° | Titre | Ce que ça apporte | Dépend de | Vérifié par | Taille |
|---|---|---|---|---|---|
| T30 | [M] Rendre le héros variable : quatre jeux de dessins | On peut jouer le gendarme, l'élève, l'éducatrice ou Rouxy, et on les reconnaît. | T27, T29, T11, T13, question 9 | Test : chaque personnage marche dans les 4 directions ; les tuiles chargées correspondent au personnage de la sauvegarde. Capture des quatre. | M |
| T31 | Ajouter le type de case `bas` et l'action A propre à chaque héros | Rouxy se faufile là où personne ne passe, et A ne fait pas la même chose pour les quatre. | T30 | Test : Rouxy traverse une case `bas`, les trois autres sont arrêtés ; A devant le même objet donne quatre résultats différents. | M |

### 3.3 Chantier « Accueil » : titre et choix du personnage

| N° | Titre | Ce que ça apporte | Dépend de | Vérifié par | Taille |
|---|---|---|---|---|---|
| T32 | [M] Créer l'écran titre : `TIMSTAR`, la mention de fiction, « Appuie sur Start » | Le jeu commence comme un vrai jeu, et il a enfin son nom. | T25, T26 | Test : Start et A mènent à l'écran de choix ; l'état revient au titre après une remise à zéro ; l'en-tête de la cartouche (`$0134`) porte bien `TIMSTAR`. Capture. | M |
| T33 | [M] Créer l'écran « Qui veux-tu être ? » : quatre vignettes et la confirmation | Le joueur choisit son personnage, et voit d'un coup d'œil où en sont les quatre. | T32, T28, T30 | Test : une vignette jamais jouée affiche « Nouveau » ; une vignette commencée affiche son nom, son épisode et son nombre de coffres ; l'écran de confirmation ne revient pas au second lancement. Captures des trois états. | M |
| ~~T34~~ | ~~Saisir le prénom~~ | **Ticket supprimé.** Les noms sont fixes (décision de l'auteur) : plus de grille de lettres, plus de code « prénom » dans les textes, plus d'octets de prénom dans la sauvegarde. Un ticket et une maquette de moins | - | - | - |

### 3.4 Chantier « Épisodes » : structure et rejouer

| N° | Titre | Ce que ça apporte | Dépend de | Vérifié par | Taille |
|---|---|---|---|---|---|
| T35 | Créer la table des épisodes et la machine d'épisode | Une aventure devient une suite d'épisodes : ouverture, missions, scène de fin. | T27, T29, T19, question 4 | Test : un épisode d'essai à 2 missions se déroule en entier ; l'ordre est imposé dedans ; l'épisode est marqué terminé dans la sauvegarde. | M |
| T36 | [M] Afficher le carton d'épisode et l'écran de fin d'épisode | Un épisode a un début et une fin qu'on voit, et la partie est gardée aux deux. | T35 | Test : le carton affiche numéro, titre et saison ; l'écran de fin liste les missions avec leur appréciation, et aucune note pour l'élève ; la partie est gardée aux deux moments. Captures. | M |
| T37 | Rejouer une mission ou un épisode fini | On refait une journée pour essayer autrement, sans rien perdre. | T35, T19, question 7 | Test : après avoir rejoué, seuls les drapeaux de la mission sont revenus à zéro ; la meilleure appréciation est gardée ; on revient à l'endroit d'où l'on est parti ; le second passage ne vide pas la pioche de coffres. | G |

### 3.5 Chantier « Changement de personnage »

| N° | Titre | Ce que ça apporte | Dépend de | Vérifié par | Taille |
|---|---|---|---|---|---|
| T38 | Changer de personnage : garder, recharger, point de retour | Les quatre aventures tiennent dans une seule partie, et on passe de l'une à l'autre. | T28, T30, T35 | Test : on change, on revient, chacun est retrouvé à sa place et à son épisode ; un endroit gardé devenu inaccessible renvoie au point de retour ; le changement est refusé pendant une mission. | M |

### 3.6 Chantier « Carnet »

| N° | Titre | Ce que ça apporte | Dépend de | Vérifié par | Taille |
|---|---|---|---|---|---|
| T39 | [M] Faire du carnet un carnet à six pages (trois depuis CARNET3, 26 nov. 2026) | Le joueur tourne les pages avec gauche et droite, comme un vrai carnet. | T29, T20 | Test : Start ouvre, B ferme, les six pages (trois depuis CARNET3) s'enchaînent dans les deux sens et reviennent à la première ; le carnet ne s'ouvre ni pendant un dialogue ni pendant un mini-jeu. Capture des six onglets. | M |
| T40 | [M] Écrire la page « Personnages » : changer, garder, options, effacer | Tout ce qui touche à la partie est à un seul endroit. | T39, T38 | Test : « garder la partie » écrit bien la sauvegarde hors mission ; effacer demande deux confirmations, curseur sur « Non », et n'efface jamais la collection ; une option modifiée est relue après extinction. | M |
| T41 | [M] Écrire la page « Carte » | Le joueur se repère et voit où aller. | T39 | Test : seuls les lieux découverts s'affichent ; le lieu du personnage clignote ; le « ! » de l'épisode suivant est au bon endroit. Capture. | M |
| T42 | [M] Écrire la page « Épisodes » et lancer « Rejouer » depuis le carnet | Le joueur voit son avancement et refait ce qu'il veut. | T39, T37 | Test : seuls les épisodes finis sont proposés ; on peut choisir l'épisode entier ou une seule mission ; la page est inerte pendant une mission. Capture. | M |
| T43 | [M] Écrire les pages 1 et 2, propres à chaque personnage | Chacun a son carnet : missions, agenda, cahier, truffe. | T39, T30 | Test : les quatre personnages ouvrent bien leurs deux pages à eux ; la page 1 répond toujours à « que dois-je faire maintenant ? » ; les pages de Rouxy n'ont que des pictogrammes. Captures des huit pages. | G |

### 3.7 Chantier « Coffres »

| N° | Titre | Ce que ça apporte | Dépend de | Vérifié par | Taille |
|---|---|---|---|---|---|
| T44 | Tirer un objet sans doublon, compter les rares, donner des jetons | Un coffre ne répète jamais un objet déjà obtenu, et il y a toujours quelque chose dedans. | T27, T29, questions 5, 6 et 8 | Test : 100 coffres d'affilée ne donnent aucun doublon ; un rare tombe au premier coffre et au plus tard au 5e sans rare ; pioche vide, un jeton est donné ; aucune division dans le code. | M |
| T45 | [M] Montrer la scène d'ouverture du coffre | C'est le joueur qui ouvre son coffre, et c'est la récompense de chaque mission. | T44 | Test : la scène attend A, dure moins de 10 secondes, et la partie est gardée à la fin ; l'option « éclairs : non » enlève l'éclat. Capture des trois raretés. | M |
| T46 | Brancher les trois sortes de coffres : mission, épisode, caché | Chaque coffre arrive là où il doit arriver, et un coffre caché ne s'ouvre qu'une fois pour les quatre. | T44, T35, T36 | Test : le coffre de mission suit la fin de mission, celui d'épisode l'écran de fin ; un coffre caché ouvert par un personnage est déjà ouvert pour les trois autres. | M |

### 3.8 Chantier « Collection »

| N° | Titre | Ce que ça apporte | Dépend de | Vérifié par | Taille |
|---|---|---|---|---|---|
| T47 | Créer l'outil et le format des objets de collection | L'auteur ajoute un objet en écrivant une ligne et en posant un dessin. | T25, questions 5 et 10 | Test : l'outil refuse plus de 256 objets, un nom trop long, un texte de plus de 3 lignes de 18 caractères, et une pioche qui compte moins d'objets que de missions. | G |
| T48 | [M] Écrire la page « Collection » : grille, détail, récompenses | Le joueur voit tout ce qu'il a trouvé, avec les quatre personnages. | T39, T47, T44 | Test : une case non obtenue montre une silhouette ; A ouvre le nom et les trois lignes ; une page complétée donne bien sa récompense une seule fois. Captures des pages prévues. | G |
| T49 | [M] Porter un accessoire, en couleurs | Le personnage se personnalise sans coûter un seul dessin. | T47, T30 | Test : la palette du personnage change et revient ; seul le personnage joué porte son accessoire ; l'accessoire est relu après extinction. Captures avant et après. | P |

### 3.9 Chantier « Croisements »

| N° | Titre | Ce que ça apporte | Dépend de | Vérifié par | Taille |
|---|---|---|---|---|---|
| T50 | Afficher les trois autres héros dans la ville | Quand on joue l'un, on voit les autres vivre leur journée. | T30, T12 | Test : un seul autre héros par écran ; son apparence et son nom sont les mêmes qu'on l'ait lancé ou non ; changer de moment le déplace selon sa table ; le gendarme n'apparaît en ville qu'en civil. | P |
| T51 | Poser la convention des drapeaux d'événement commun et la faire vérifier par l'outil | Un même moment peut être vécu par plusieurs personnages, chacun de son côté. | T29 | Test : l'outil refuse un événement sans octet commun réservé, et un script qui exige qu'un événement ait déjà été vécu ; la version par défaut se joue quand personne ne l'a vécu. Aucun code moteur nouveau. | P |

### 3.10 Chantier « Temps et déplacement »

| N° | Titre | Ce que ça apporte | Dépend de | Vérifié par | Taille |
|---|---|---|---|---|---|
| T52 | [M] Ajouter les palettes de saison et de nuit, et les trois moments | Le même écran devient automne, hiver, soir ou nuit, sans un dessin de plus. | T25, T04 | Test : le même écran rendu dans chaque saison et chaque moment donne des couleurs différentes et des collisions identiques ; le changement passe par la porte d'entrée des palettes. Captures : un écran en été, en hiver, de nuit. | M |
| T53 | Faire avancer le moment et le jour de la semaine | Revenir se reposer fait passer un moment, et le samedi n'est pas un mardi. | T52, T38 | Test : l'épisode impose son jour pendant qu'il se joue ; en promenade libre, le repos au point de retour fait avancer le compteur commun, qui boucle sur sept jours et est relu après extinction. | P |
| T54 | [M] Ajouter le voyage rapide | On traverse la ville sans refaire dix écrans à pied, et le gendarme fait le trajet jusqu'à son village. | T35, T41 | Test : seuls les points de stationnement découverts sont proposés ; le voyage est propre à chaque personnage ; le trajet arrive à la bonne case ; B annule. Capture de la liste. | M |

### 3.11 Chantier « Mini-jeux » (le cadre seulement)

| N° | Titre | Ce que ça apporte | Dépend de | Vérifié par | Taille |
|---|---|---|---|---|---|
| T55 | Créer le cadre commun des mini-jeux | Les mini-jeux suivants ne seront plus qu'un fichier chacun. | T25, T27 | Test : un mini-jeu d'essai s'ouvre depuis un lieu, se quitte avec B à tout moment, garde son record ; aucun compte à rebours et aucun échec possible ; les mini-jeux fermés ne s'ouvrent pas. | M |

### 3.12 Chantier « Son »

Le contenu sonore et le choix technique sont décrits dans `docs/06-audio.md` (version 1) : voir sa partie 6 pour le choix du moteur, et sa partie 7 pour l'ordre conseillé. Ce jalon n'en fait que les deux premières marches.

| N° | Titre | Ce que ça apporte | Dépend de | Vérifié par | Taille |
|---|---|---|---|---|---|
| T56 | Allumer la puce sonore et jouer les trois premiers bruitages | Le jeu fait du bruit : curseur, valider, texte. Les menus deviennent agréables. | T25, doc 06 partie 7 | Test : les registres de son sont réglés au démarrage ; un bruitage demandé occupe une voie puis la rend ; une option « son coupé » fait silence. Écoute à la main. | M |
| T57 | Intégrer le moteur de musique et une musique d'essai | Une musique tourne pendant qu'on joue, et un bruitage ne la casse pas. | T56, doc 06 partie 6, question 12 | Test : la musique continue d'un écran à l'autre ; un bruitage emprunte une voie d'accompagnement puis la rend ; rien ne joue pendant le chargement d'un morceau. Écoute à la main, et mesure du temps pris par image. | G |

### 3.13 Chantier « Outil de dessin »

| N° | Titre | Ce que ça apporte | Dépend de | Vérifié par | Taille |
|---|---|---|---|---|---|
| T58 | Permettre une palette d'accent par écran dans l'outil de dessin | Chaque bâtiment a sa couleur : le collège de la suite en a besoin. | T05, T08 | Test : l'outil accepte une palette d'accent déclarée par écran et refuse une 7e palette de décor ; les écrans existants sortent inchangés, octet pour octet. | M |

### 3.14 Fin de jalon

| N° | Titre | Ce que ça apporte | Dépend de | Vérifié par | Taille |
|---|---|---|---|---|---|
| T59 | Mesurer la place prise et corriger la suite du plan | On sait ce que pèsent les systèmes communs avant d'écrire les aventures. | tous | Rapport ajouté à `docs/07-technique.md` et à ce document : taille des banques, mémoire vive, place de la sauvegarde, nombre de tickets réels contre prévus. Aucun test. | P |

**Total : 34 tickets** (T25 à T59, sans T34). Dont 14 marqués **[M]**. T33 passe de gros à moyen et T50 de moyen à petit : la décision de l'auteur sur les noms et les apparences retire un ticket, une maquette à valider, et allège deux autres tickets.

| Taille | Nombre |
|---|---|
| P petit | 5 |
| M moyen | 24 |
| G gros | 6 |

---

## 4. Ce qui peut se faire en parallèle

### 4.1 Les chantiers

Un chantier = un groupe de tickets qui touchent les mêmes fichiers. Deux chantiers différents peuvent avancer en même temps, chacun dans sa copie du dépôt.

| Chantier | Tickets | Fichiers qu'il touche |
|---|---|---|
| **0. Socle** | T25, T26 | `Makefile`, `src/materiel.inc`, `src/boucle.asm`, `src/main.asm`, `src/demarrage.asm`, tous les fichiers vides de départ |
| **A. Sauvegarde** | T27, T28 | `src/sauvegarde.asm`, `src/sauvegarde.inc`, `tools/tests/test_sauvegarde.py` |
| **B. Drapeaux** | T29, T51 | `src/drapeaux.asm`, `tools/drapeaux.py`, `donnees/drapeaux/` |
| **E. Héros** | T30, T31 | `src/heros.asm`, `src/joueur.asm`, `donnees/persos/` |
| **C. Accueil** | T32, T33 | `src/titre.asm`, `src/choix.asm`, `donnees/interface/titre/` (plus de `src/prenom.asm`) |
| **G. Épisodes** | T35, T36, T37 | `src/episode.asm`, `donnees/episodes/`, `tools/episodes.py` |
| **D. Changement** | T38 | `src/changement.asm` |
| **K. Carnet** | T39 à T43 | `src/carnet.asm`, puis **un fichier par page** : `src/carnet/page1.asm` ... `src/carnet/page6.asm` |
| **I. Coffres** | T44, T45, T46 | `src/coffre.asm`, `src/hasard.asm`, `donnees/coffres/` |
| **J. Collection** | T47, T48, T49 | `src/collection.asm`, `tools/collection.py`, `donnees/collection/` |
| **F. Croisements** | T50 | `src/croisements.asm`, `donnees/presence/` |
| **M. Temps** | T52, T53, T54 | `src/saisons.asm`, `src/voyage.asm`, `donnees/saisons/` |
| **N. Mini-jeux** | T55 | `src/minijeux.asm` |
| **S. Son** | T56, T57 | `src/son.asm`, `src/bruitages.asm`, `donnees/son/` |
| **Z. Outil de dessin** | T58 | `tools/dessins.py`, `donnees/tuiles/`, `donnees/palettes.txt` |

### 4.2 Dans quel ordre on ouvre les chantiers

| Vague | Chantiers ouverts en même temps | Pourquoi pas avant |
|---|---|---|
| 1 | **0 seul** (T25, T26) | Il pose les réservations dont tous les autres se servent. Un seul agent, et personne d'autre sur le code. |
| 2 | **A**, puis **Z**, **S** | A doit passer avant tout ce qui garde quelque chose. Z et S ne dépendent de rien d'autre que du socle : ils peuvent démarrer tout de suite et finir quand ils veulent. |
| 3 | **B**, **E** | Les deux attendent le format de sauvegarde. |
| 4 | **C**, **G**, **I**, **J**, **N**, **M** | Tous attendent la sauvegarde, les drapeaux et le héros variable. Ils ne se croisent plus. |
| 5 | **D**, **F** | D attend les épisodes et le héros. F n'attend plus que le héros variable : le prénom a disparu. |
| 6 | **K** | Le carnet range le travail des autres : il arrive en dernier pour ne pas être réécrit trois fois. |
| 7 | T59 | Quand tout est fusionné. |

Trois chantiers peuvent avancer sans jamais toucher au moteur, donc dès la vague 2 et jusqu'à la fin : **Z** (outil de dessin), **S** (son) et la partie « outil » de **J** (T47). Les dessins et les textes des aventures avancent à côté de tout, comme le dit `01-synthese-et-decisions.md` partie 5.2.

### 4.3 Les fichiers que plusieurs chantiers vont se disputer

Au jalon 1, trois conflits de fusion sont venus de là. Ce sont les fichiers à surveiller.

| Fichier | Qui le veut | Ce qui s'y dispute |
|---|---|---|
| `src/materiel.inc` | tous | Les numéros d'état de la boucle, les numéros de banque, les constantes |
| `src/boucle.asm` | C, G, I, K, M, N | La table des états : chaque chantier veut y ajouter une ligne |
| `src/main.asm` | tous | La liste des fichiers inclus |
| `tools/dessins.py` | Z, E, J, M | Les palettes, les planches, les limites de tuiles |
| `donnees/palettes.txt` | Z, E, M, J | Les palettes de décor, de personnages, de saison, des accessoires |
| `src/variables.inc` | tous | Les variables nouvelles |
| `src/interruptions.asm` | S, M | L'appel du son et l'envoi des palettes à la fin d'image |
| `src/banques.asm` | S, J, K | Les numéros de banque et les appels lointains |
| `src/sauvegarde.asm` | A, puis D, G, I, J, K | Chaque chantier veut ajouter son champ dans un bloc |
| `src/carnet.asm` | les cinq tickets du chantier K | Les trois pages (six avant CARNET3) |

---

## 5. La règle pour éviter ces conflits

Sept règles. Elles tiennent dans les consignes communes données à chaque agent (`tools/orchestration/consignes-agents.md`).

**Règle 1 : T25 réserve tout d'avance, et ensuite trois fichiers sont gelés.**
T25 est le **seul** ticket du jalon 2 qui écrit dans `src/materiel.inc`, `src/boucle.asm` et `src/main.asm`. Il y pose, d'un coup :
- les **douze numéros d'état** de la boucle, avec leurs trous : exploration, dialogue, carnet, transition, fin de mission (les 5 du jalon 1), puis titre, choix du personnage, coffre, carton, fin d'épisode, mini-jeu (l'état « prénom » n'existe plus, mais son trou reste réservé) ;
- la **table des états complète**, chaque ligne pointant vers la routine attendue ;
- les **numéros de banque** de chaque chantier (son, collection, carnet, épisodes, textes) ;
- les **plages de drapeaux** : qui a droit à quels numéros, communs et propres ;
- la **liste complète des fichiers inclus**, avec un fichier vide déjà créé pour chaque chantier, contenant sa routine d'état qui rend la main tout de suite.

Après T25, ces trois fichiers ne changent plus. Un chantier qui a besoin d'un numéro non réservé s'arrête et le demande : on ouvre un petit ticket qui modifie T25, et lui seul.

**Règle 2 : un fichier par chantier, un fichier par page.**
Chaque chantier écrit dans ses fichiers à lui, listés au 4.1. Le carnet va plus loin : **une page = un fichier**, pour que ses cinq tickets ne se gênent pas entre eux.

**Règle 3 : aucune variable nouvelle dans `src/variables.inc`.**
Chaque fichier déclare ses propres variables dans sa propre section, à la fin de son fichier. `variables.inc` ne garde que ce qui existe déjà.

**Règle 4 : aucune constante nouvelle dans `src/materiel.inc`.**
Chaque chantier a son `.inc` à lui (`src/coffre.inc`, `src/episode.inc`...), inclus par son fichier et par personne d'autre.

**Règle 5 : les points d'accroche sont posés par T25, jamais ajoutés après.**
L'appel du son à la fin d'image, l'appel de la sauvegarde en fin de mission, l'appel du coffre après le bilan : T25 les écrit déjà, vers une routine qui ne fait rien. Un chantier remplace le contenu de sa routine, dans son fichier. Personne ne retouche `src/interruptions.asm` ni `src/boucle.asm`.

**Règle 6 : un seul chantier touche l'outil de dessin et les palettes.**
`tools/dessins.py`, `donnees/palettes.txt` et `donnees/tuiles/` appartiennent au chantier **Z**. Les autres chantiers écrivent **leur propre outil Python** (`tools/collection.py`, `tools/episodes.py`...) qui se sert de `dessins.py` sans le modifier, et rangent leurs données dans leur propre dossier. `donnees/palettes.txt` a un bloc réservé par chantier, chacun à sa place, qu'on remplit sans toucher aux autres.

**Règle 7 : le chantier A ouvre la sauvegarde, et les autres remplissent des cases déjà prévues.**
T27 écrit le format complet, **réserves comprises**, avec un champ nommé pour chaque chantier (position, épisode, coffres, accessoires, pages du carnet, records). Les chantiers suivants écrivent dans leur champ par son nom. Personne n'ajoute un octet dans un bloc : si un champ manque, on s'arrête et on le demande.

**Et une règle de fusion** : avant de rendre son travail, un agent remet sa branche à jour depuis `main` et relance `make clean && make && make test`. Deux chantiers ne sont jamais fusionnés en même temps.

---

## 6. Ce qu'on peut couper si le temps manque

Du premier à couper au dernier. Chaque ligne laisse un jeu qui tourne et se joue à quatre personnages.

| Ordre | Ce qu'on coupe | Ce qu'on gagne |
|---|---|---|
| 1 | **Le son en entier** (T56, T57). Il était déjà prévu au jalon 3 de la version 1. | 2 tickets, dont un gros, et une banque |
| 2 | **Le voyage rapide** (T54). On marche. | 1 ticket et une maquette |
| 3 | **Les accessoires en couleurs** (T49). | 1 ticket et une maquette |
| 4 | **Le cadre des mini-jeux** (T55). Aucun mini-jeu n'est prévu dans ce jalon de toute façon. | 1 ticket |
| 5 | **Les palettes de saison et de nuit, le jour de la semaine** (T52, T53). Tout se joue en automne, de jour. | 2 tickets et une maquette |
| 6 | **La page « Carte »** (T41). La page 1 du carnet dit déjà quoi faire. | 1 ticket et une maquette |
| 7 | **Les récompenses de page complète** dans T48, et la page Collection réduite aux deux pages les plus pleines. | Du dessin et du texte, pas un ticket entier |
| 8 | **Les événements communs** (T51). Les quatre aventures se jouent côte à côte sans se répondre. | 1 ticket |
| 9 | **Les trois autres héros croisés** (T50). La ville paraît vide : c'est la coupe qui se voit le plus. | 1 ticket |
| 10 | Dans T37, **rejouer un épisode entier**. On garde seulement « rejouer une mission ». | La moitié d'un gros ticket |

**Jamais coupé** : T25 à T29 (socle, sauvegarde, drapeaux), T30 (héros variable), T32 et T33 (titre, choix), T35 et T36 (épisodes), T38 (changement de personnage), T39 (carnet à six pages (trois depuis CARNET3, 26 nov. 2026)), T40 (page Personnages), T43 (pages propres), T44 à T46 (coffres), et « rejouer une mission », que le cadre rend obligatoire pour l'élève.

Ordre inverse, pour mémoire : si on ne garde que six tickets, ce sont T25, T27, T28, T30, T33 et T35. Avec eux, le jeu choisit un personnage, joue, garde et reprend.

---

## 7. Les questions qui bloquent le départ du jalon 2

Treize questions. Les six premières bloquent le premier ticket de leur chantier : sans réponse, ce chantier ne peut pas s'ouvrir.

| N° | La question | Bloque | Venue de | Ma recommandation |
|---|---|---|---|---|
| 1 | **Élargit-on le format de sauvegarde maintenant** : 64 étapes de mission, 16 octets d'appréciations, 32 bits d'épisodes, bloc de personnage à 158 octets ? | T27, et donc presque tout | `01` q. 1, `20` q. 8, `22` q. 11 | **Oui.** Deux copies prennent 18 % des 8 Ko au lieu de 16 %. Le refaire plus tard coûterait un ticket de migration et les sauvegardes des essais |
| 2 | **Quel titre, et quel nom dans l'en-tête de la cartouche ?** | T26, T32 | `02` q. 2, `01` q. 2 | **Réglée : `TIMSTAR`**, 7 caractères sur les 11 de l'en-tête. À poser en même temps que l'écran titre, jamais après. Le fichier `gendarme.gbc` est renommé au même moment |
| 3 | **Que doit contenir, au minimum, la première version complète ?** Le jalon 2 ne fait que le moteur, mais la table des épisodes (T35) a besoin de savoir combien d'épisodes attendre par aventure. | T35 | `02` q. 1, `01` q. 3 | **Réglée : 14 épisodes — Timothée 1 à 6, gendarme 1 et 2, éducatrice 1 à 3, Rouxy 1 à 3.** La table est dimensionnée pour 32 épisodes par aventure (sauvegarde élargie) |
| 4 | **La collection est-elle commune aux quatre, ou une par personnage ?** Tout le chantier J en dépend, et la sauvegarde aussi. | T44, T47 | `02` q. 5 | **Commune.** C'est ce qui relie les quatre aventures |
| 5 | **Garde-t-on les jetons** comme petite monnaie commune, ou aucun échange du tout ? Sans eux, un coffre à pioche vide ne contient rien. | T44 | `02` q. 4 | **On garde le jeton**, mais le marché et l'échange attendent après la première version |
| 6 | **Deux apparences par humain (six planches) ou une seule ?** | T30, T33 | `02` q. 13 | **Réglée : une seule par personnage.** Décision de l'auteur. 3 planches d'humain au lieu de 6, et aucun écran de choix |

Les suivantes ne bloquent qu'un ticket chacune, et peuvent être tranchées à sa maquette.

| N° | La question | Bloque | Venue de | Ma recommandation |
|---|---|---|---|---|
| 7 | **Rejouer** donne-t-il un jeton seulement, ou un vrai coffre à chaque fois ? | T37 | `02` q. 7 | **Un jeton.** Sinon on vide la pioche en refaisant dix fois la mission la plus facile |
| 8 | **Appréciation et coffre** : le bonus du niveau 3 (le rare arrive deux fois plus vite) convient-il, ou le coffre ignore-t-il l'appréciation pour tout le monde ? | T44 | `02` q. 6 | **On garde le bonus**, et le coffre ne retire jamais rien. Pour l'élève et Rouxy, qui n'ont pas d'appréciation, le compteur avance toujours de 2 |
| 9 | **Garder la partie depuis le carnet**, hors mission : d'accord ? Cela remplace le bureau de la brigade de la version 1. | T40 | `02` q. 8, `01` écart 3.7-2 | **Oui**, plus une sauvegarde automatique au carton, à chaque coffre et en fin de mission. Les lieux de la version 1 deviennent des points de retour |
| 10 | **Combien d'objets de collection, et comment les pages se partagent les 256 cases** (80 badges proposés, un par épisode) ? | T47, T48 | `01` écart 3.3, `20` q. 9 | **Un badge par épisode, page de 80 cases**, et la récompense passe aux badges d'un seul personnage |
| 11 | **Quels noms dans les textes** pour les trois humains ? | T50 | `02` q. 3 | **Réglée en partie : l'élève s'appelle Timothée.** Les deux autres sont « le gendarme » et « l'éducatrice », sauf si l'auteur veut leur écrire un prénom d'avance. **Rouxy garde son nom** |
| 12 | **Quel moteur de musique** : hUGEDriver plus un petit moteur de bruitages maison, ou tout écrire soi-même ? | T57 | `06` q. 2 | **hUGEDriver pour la musique, maison pour les bruitages** (`06` partie 6). C'est le seul chemin qui donne une musique dans ce jalon |
| 13 | **Les trois autres héros suivent une table de présence**, et non l'endroit où on les a laissés : acceptable ? | T50 | `02` q. 9 | **Oui.** Plus simple, jamais bloquant, et on verra en jouant si cela se remarque |

**Deux points à vérifier, pas à décider.**

- Les **256 drapeaux propres** suffisent-ils aux 58 missions de l'élève et à ses 10 scènes rejouables ? Environ 3 bits par mission : c'est serré. T29 doit faire mesurer cela par l'outil au premier lot, et la réserve du bloc permet d'agrandir ensuite.
- Le jeu n'a **jamais été essayé** ailleurs que dans PyBoy, et la mémoire de sauvegarde n'a **jamais** servi (`docs/reprise-jalon-1.md`). T28 est donc le premier ticket à toucher du matériel jamais éprouvé : prévoir un essai à la main sur un second émulateur dès qu'il est fusionné, sans attendre la fin du jalon.

---

## 8. Bilan du jalon 2 (T59, 18 novembre 2026)

Mesuré le 18 novembre 2026 sur `main` après T42. Tous les chiffres, la méthode et ce qui est supposé sont dans
`docs/v2/09-mesures-jalon-2.md`. Rien n'est effacé plus haut : les sections 1 à 7 restent le plan d'origine.

### 8.1 Les tickets : réels contre prévus

| | Prévu (section 3) | Réel |
|---|---:|---:|
| Tickets du plan (T25 à T59, sans T34) | 34 | 33 fusionnés, T59 en cours |
| Ajoutés en route | 0 | **5** : T34 (le numéro supprimé est repris : prénom fixe du héros), T60 (objets communs), T61 (le son ne sortait jamais en jeu), T62 (nettoyage de la banque 0), C109 (contenu) |
| Ouverts | | 1 : #137 (suite de T49) |
| **Total** | **34** | **39 fusionnés, +15 %** |
| Tests | 343 (17 novembre au soir) | **505, en 151 s** |
| Banque 0 libre | 6 910 (T23) | 3 836, marge de 1 788 avant l'alarme |

Les 5 ajouts sont 2 corrections (T61, T62), 1 oubli du plan (T60), 1 renommage (T34) et 1 contenu (C109). Le jalon 1 avait coûté +9 % ;
le jalon 2 coûte +15 %. **Pour la suite, compter 15 à 20 % de tickets de plus que le plan.**

### 8.2 Ce qui a été coupé

Rien, à ma connaissance. Les dix lignes de la partie 6 (« Ce qu'on peut couper ») n'ont pas servi : il ne reste plus rien à couper côté moteur.
Les coupes qui restent sont du contenu (`docs/v2/01-synthese-et-decisions.md`, partie 2.3 : les replis par aventure).

### 8.3 Ce que les mesures changent pour les aventures

Le moteur tient dans la cartouche : 6 % de remplie, 27 % projetés pour le 15 décembre. **Ce qui ne tient pas, ce sont quelques limites
écrites dans les outils**, que les premières aventures vont toucher. À corriger **avant** d'écrire plus d'une ou deux missions.

**A. Cinq petits tickets de moteur à passer avant les aventures** (dans cet ordre) :

| Ticket à ouvrir | Pourquoi (mesuré) | Taille |
|---|---|---|
| **Lever le plafond de 25 missions** (`MISSIONS_MAX` dans `tools/missions.py` et `src/script.inc`) | 40 missions sont prévues en décembre, le plafond est 25 (2 tables de 25 octets en mémoire vive, `2 × 25` octets dans la sauvegarde). Les 80 octets de `SVP_ETAPES` + `SVP_APPRECIATIONS` font juste 2 × 40 | M |
| **Sortir `TableTextes` de la banque 0** (puis les blocs de zone et les poses, si besoin) | 3 octets par texte : 40 missions de 35 textes = 4,2 Ko, contre 1,8 Ko de marge avant l'alarme | M |
| **Élargir les trois banques fixes** : textes (11 à 15 → 11 à 20, réservé depuis T25), titres de mission (banque 1 seule), scripts (banque 9 seule) | à 40 missions comme « Le doudou perdu » : 93 %, 97 % et 91 % pleines | M |
| **Fermer les trous de la sauvegarde** : la reprise relit l'épisode (`EpisodeDepaqueter`), la fin de mission sauvegarde toute seule (`SauverFinMission`), le temps de jeu compte (`TempsDeJeuImage`), l'ordre des missions d'un épisode est imposé ou la règle est écrite (`EpisodeMissionPermise`). Retirer `src/prenom.asm` | quatre routines vides ou jamais appelées, mesurées dans le code ; sans cela, éteindre la console au milieu d'un épisode le fait recommencer | M |
| **Relire les 55 lignes `PROVISOIRE`**, supprimer celles dont le ticket est fusionné | 19 citent un ticket déjà fusionné | P |

**B. Règles à donner aux agents qui écrivent des missions** (dans `tools/orchestration/consignes-agents.md` et le skill `chantier-parallele`) :

1. **Un budget par mission** : au plus 2,9 Ko de texte, 300 octets de titres et de notes, 300 octets de script, **5 drapeaux propres**. C'est ce qui remplit les banques à 75 % pour 40 missions. « Le doudou perdu » (3,5 Ko, 361 octets, 8 drapeaux) est au-dessus.
2. **Les drapeaux de mission se déclarent `@propre <personnage>`**, jamais communs : il reste 8 communs ordinaires sur 48, et 95 propres par personnage. L'élève, avec 16 missions, tient à 5 drapeaux chacune.
3. **Pas de nouvelle tuile d'interface** sans en retirer une : la banque vidéo 1 est à 256 sur 256, la police a 4 cases libres.
4. **Pas plus de 16 objets de collection** de plus (240 sur 256) sans décision.
5. Mesurer à chaque mission écrite : `python3 -I tools/budget.py diff avant.map apres.map` donne son coût exact. **La deuxième mission écrite est la vraie mesure** : si elle pèse la moitié de la première, les trois banques fixes redeviennent confortables.

**C. Pour janvier et la suite**

- **Drapeaux propres** : 95 nommables par personnage ne suffisent pas à 58 missions pour l'élève (1,6 par mission). Il faudra un opérande de drapeau sur deux octets, ou un second jeu de commandes `si`/`poser`/`oter`, **avant l'épisode 7**.
- **Numéros de mission** : le jeu complet a 192 missions. Le format de sauvegarde (80 octets) n'en tient que 40 par numéro global. Décider si le numéro est propre à chaque personnage.
- **Mémoire vive** : 515 octets libres (38 par ticket en moyenne). Écrire la règle d'emploi de `$D000-$DFFF` (4 096 octets libres) avant qu'un ticket en ait besoin. Mesurer la profondeur de la pile.
- **Jeu complet** : plus de 900 Ko si chaque mission pèse 4,4 Ko. La compression du texte ou une cartouche de 2 Mo (décision 9 du document 07) se décide à la fin du lot de janvier, sur la mesure de plusieurs missions.
- **Essai sur un second émulateur** : jamais fait (lot 4). La mémoire de sauvegarde n'a jamais servi sur du matériel. T28 est le ticket le plus exposé : le faire **avant** que l'auteur n'invite quelqu'un à jouer.

### 8.4 Nombre de tickets de la suite, corrigé

Le plan du 15 décembre (`docs/v2/01`, partie 2.2) compte environ 104 tickets. Ajouter **5 tickets de moteur (A)** et **15 à 20 % de marge**
(8.1) : **environ 125 à 130**. Les 42 tickets de contenu du plan se font en parallèle et ne sont pas touchés par les cinq corrections, sauf pour la règle B.1 (budget par mission).
