# V2 - 01 - Synthèse et décisions

Ce document réunit les huit documents de `docs/v2/` écrits en parallèle. Il ne les réécrit pas : il y renvoie.
Il ne décide rien contre `00-cadre.md` ni contre `docs/README.md`, qui font foi.
« Décision proposée » = proposition de ce document, à valider par l'auteur.
Écrit le 17 novembre 2026. Tout est fictif : aucune personne réelle, aucun établissement réel, aucune donnée personnelle.
**Mis à jour le 17 novembre 2026, deux fois.** Première fois : les décisions évidentes ont été appliquées aux documents de `docs/v2/`. Seconde fois : **l'auteur a tranché cinq choses** — le titre (**TIMSTAR**), le lieu (**Le Plessis-Robinson**), le héros élève (**Timothée**, prénom et apparence fixes, comme pour les trois humains), le travail du gendarme (il **habite la ville et sert au village**, qui reste inventé), et la cible du 15 décembre (**14 épisodes**). Ces décisions sont appliquées dans tout `docs/v2/` et dans `docs/README.md`. Chaque écart porte un statut : **RÉGLÉ** (décision appliquée) ou **OUVERT** (il attend l'auteur ou une vérification). Les documents de la version 1 (`docs/*.md` hors `v2/`) n'ont pas été touchés.

**Mis à jour le 18 novembre 2026, au soir (T79, #189) : le virage.** L'auteur a décidé qu'il n'y aurait plus **qu'un seul personnage jouable, Timothée**. Tout ce qui suit la partie 0 a été écrit pour quatre personnages : **la partie 0 fait foi sur les parties 1, 2.1, 2.2, 2.3 et 5.3**, qui restent comme historique (rien n'est effacé).

---

## 0. Le virage du 18 novembre au soir

### 0.1 La décision, en cinq lignes

1. **Un seul héros jouable : Timothée.** Maximilien, Émilie et Rouxy ne sont plus des aventures à choisir dans un menu.
2. **Ils deviennent des scènes d'empathie** à l'intérieur des missions de Timothée : pendant 2 à 5 minutes, il prend leur place et voit le monde par leurs yeux. La liste, la règle et les fiches sont dans **`24-scenes-empathie.md`**.
3. **La règle est absolue :** dans une scène d'empathie, **Timothée ne joue jamais ses parents en train de s'occuper de lui**. Il joue sa mère qui aide quelqu'un d'autre, son père qui écoute quelqu'un d'autre. Texte complet et six contrôles : `24`, partie 2.
4. **`20` devient le document principal du jeu.** `21`, `22` et `23` deviennent des **réserves de scènes** et de contenu pour après décembre : leur contenu n'est pas perdu.
5. **Rien du travail fait n'est jeté.** `HerosPoser`, les quatre jeux de dessins, le changement de personnage (T38) et les croisements (T50) deviennent le mécanisme des scènes. La sauvegarde garde ses quatre blocs. L'écran du trésor et la lettre des parents ne bougent pas. Le changement de moteur est le ticket **#190**.

### 0.2 Les chiffres, avant et après

| | Avant (17 nov.) | **Maintenant** |
|---|---|---|
| Personnages jouables | 4 | **1** |
| Épisodes du 15 décembre | 14 | **6** (épisodes 1 à 6 de l'élève) |
| Missions du 15 décembre | 40 | **16** |
| Coffres du 15 décembre | 40 | **16** (les scènes n'en ont pas) |
| Scènes d'empathie du 15 décembre | - | **3** (S1 à S3, `24`) |
| Écrans à faire pour le 15 décembre | 43 (cible 41) | **20 écrans pour l'arc de l'élève, dont 14 faits : 6 manquent** |
| Durée de l'arc | non chiffrée pour les quatre | **environ 2 heures** (`20`, partie 13) + 6 à 15 minutes de scènes |
| Jeu complet visé | 74 épisodes, 192 missions, 131 écrans | **23 épisodes, 58 missions** pour l'élève ; scènes en plus ; le reste est en réserve |

**L'arc de décembre est complet.** Il va de la visite en CM2 (épisode 1, « La visite ») à la fin de la première semaine de 6e (épisode 6). Il finit sur l'agenda : **« Rien d'ensuite. C'est le week-end. »**, avec 13 repères allumés sur 30 (`20`, partie 13). Une aventure finie vaut mieux que quatre commencées.

### 0.3 Combien d'écrans manquent encore pour les épisodes 1 à 6 de l'élève

**6 écrans manquent. 14 sur 20 sont faits.** Mesuré le 18 novembre en comptant les fichiers de `donnees/ecrans/` contre la liste de `20`, partie 13, et de `04`, partie 3.3.

| | Écrans du plan | Faits | Manquent |
|---|---|---|---|
| Collège | 13 : COL-01, 02, 03, A0H, A0E, A1H, A1O, VS, A04, A11, A12, SELF, WC | **7** : MOU-05 (parvis, COL-01), 06 (grille, COL-02), 07 (cour, COL-03), 08 (hall, A0H), 09 (couloir de l'étage, A1O), 10 (salle A12), 11 (self) | **6** : A0E (couloir des casiers), A1H (palier), VS (vie scolaire), A04 (CDI), A11 (une salle), WC (toilettes) |
| Trajets et maisons | 7 : MOU-01, 02, 03 et quatre pièces (INT-07, 09, 10, 11) | **7** | 0 |
| **Total** | **20** | **14** | **6** |

- **Un huitième écran existe et n'est pas dans le plan : MOU-12, le bureau de Lise** (« l'adulte qui aide », un endroit calme). S'il tient lieu de CDI ou de vie scolaire, il tombe à **5**.
- **Le palier A1H peut tomber** si l'escalier du hall mène droit au couloir de l'étage : **5**, ou **4** avec le bureau de Lise.
- **Les scènes d'empathie ne demandent aucun écran neuf** (`24`, partie 4) : elles jouent dans MOU-03, BOURG-09, BOURG-04 et d'autres écrans déjà faits. Elles demandent **un dessin de personnage neuf** (Jade, S2).
- **Ce qui manque d'autre que les écrans** : les 16 missions ne sont pas écrites (seule une mission d'essai et « Le doudou perdu » existent ; `donnees/episodes/aventures.txt` donne les six épisodes sans leurs missions), ni les 3 scènes, ni les textes des six écrans manquants.

### 0.4 Ce que le virage change dans les autres documents

| Sujet | Avant | Maintenant |
|---|---|---|
| Choix du personnage, changement depuis le carnet | Une promesse du jeu | Une **mécanique de scène** (#190). La sauvegarde garde 4 blocs, on cesse d'exposer le choix |
| Plafond de 25 missions (`08`, 8.3.A) | Bloquait : 40 missions en décembre | **Ne bloque plus** : 16 missions, à 5 drapeaux propres chacune, soit 80 sur 95. Il bloquera de nouveau avant l'épisode 7 si l'élève va à 58 missions |
| Le repli par aventure (partie 2.3) | 4 replis | Un seul : épisodes 1 à 4 de l'élève (11 missions), fin « mercredi midi » |
| Écarts 3.7 n° 10, 11, 13, 14, 18 et 20 (lots du gendarme, de l'éducatrice et de Rouxy) | À régler | **Sans objet pour décembre** : ils reviennent avec la réserve |
| Mini-jeux (13), badges (80), objets de collection (219) | Quatre aventures | À **recompter** : seuls ceux de l'élève restent pour décembre |

### 0.5 Un point à trancher, trouvé en lisant

**Deux Malo.** `00-cadre.md` a **Malo**, le grand élève de 4e qui n'est pas de la famille et qui fait visiter à l'épisode 1. `22` a **Malo, 13 ans**, un des huit jeunes accompagnés par Émilie. Même prénom, même âge à peu près. Aucune des deux scènes de décembre n'emploie le second ; mais `22` est maintenant une réserve de scènes. **À trancher par l'auteur** (renommer l'un des deux, ou en faire un seul personnage) avant la première scène qui l'emploie.

---

## 1. Le jeu en une page

**TIMSTAR** se passe au **Plessis-Robinson** (Hauts-de-Seine), une vraie ville de banlieue parisienne d'environ 30 000 habitants : une ville-jardin aux façades colorées, avec un centre commerçant, un collège, un service d'accompagnement, des quartiers de maisons et d'immeubles, un parc et son étang, des bois tout près, un tramway.

Un second endroit existe, plus petit : **Saint-Aubin-sur-Vère**, village inventé, à vingt minutes de route. C'est la brigade du gendarme, et c'est la carte de la version 1, inchangée. Le gendarme y travaille et rentre chez lui, en ville, le soir.

On joue **quatre personnages**, chacun avec sa propre aventure. On choisit au début, on change quand on veut depuis le carnet, hors mission. On ne peut pas perdre : chaque mission se termine, et un coffre surprise s'ouvre. **Les quatre ont un nom et une apparence fixes** : rien à saisir, rien à choisir.

| Personnage | Ce qu'on y fait | Son ton |
|---|---|---|
| **Timothée**, élève de 6e | Son année de 6e, de la visite en CM2 à la fête de fin d'année. Lire un emploi du temps, trouver sa salle, préparer son sac, savoir à qui parler. | Rassurant, concret, sans note ni chrono |
| **Émilie**, l'éducatrice spécialisée | Son métier : accompagner huit enfants et adolescents, pour qu'ils fassent de plus en plus de choses seuls. Fil rouge : leur stand à la fête de la ville. | Chaleureux, souvent drôle |
| **Maximilien**, le gendarme | La vie d'une brigade, au village : patrouilles, accueil, contrôles, prévention, et une enquête sur quatre cambriolages. Reprend la version 1. | Calme, réaliste, sans violence |
| **Rouxy**, le cocker | Des sorties par la chatière, dans la ville : suivre des odeurs, rapporter des objets, creuser, se faufiler. Presque sans texte. | Tendre, l'aventure de détente |

**Ce qui les relie.**

1. **Une ville commune à trois d'entre eux.** Timothée, l'éducatrice et Rouxy marchent sur la même carte. Chacun ouvre ses propres lieux. Le gendarme y habite, mais son travail est ailleurs.
2. **On se croise.** Quand on joue l'un, on voit les trois autres vivre leur journée. Ils ne révèlent jamais rien de l'aventure de l'autre. Le gendarme ne se croise en ville qu'**en civil, hors service** : la ville est en zone de police nationale.
3. **Des moments vécus des deux côtés.** Rouxy pose une moufle sur un portail ; Timothée la retrouve le lendemain. Le groupe de l'éducatrice visite la brigade ; le gendarme les reçoit. Chaque côté se joue seul et ne bloque jamais l'autre.
4. **Une collection commune.** Les coffres des quatre remplissent le même carnet.
5. **Une seule sauvegarde**, avec un bloc commun et un bloc par personnage.
6. **La fête de la ville**, à la fin, où les quatre sont sur la place du Marché en même temps. Le gendarme garde sa propre fête du village, en service, un autre week-end.

**Mise à jour du 17 novembre 2026, tard le soir : six décisions de l'auteur.** Détail dans `00-cadre.md`, « Les six décisions du soir ».
1. Léa appelle le gendarme **« tonton »** (ticket de contenu à part pour `donnees/textes/doudou.txt`).
2. Dans les bulles : **« maman » et « papa »**. Les prénoms restent pour les écrans.
3. Trois cousins au collège, d'accord ; le grand élève qui guide est **Malo** (4e), **pas de la famille**. Enzo garde un autre rôle (il attend Timothée à la sortie).
4. Un gendarme peut servir dans la commune où vit son frère : **oui**, plus de réserve.
5. La factrice s'appelle **Josiane**.
6. **On entre chez les grands-parents** : 2 écrans d'intérieur, INT-20 et INT-29. **Coût : 0 écran de plus pour le jeu complet** (ils sont déjà dans les 127). **Pour le 15 décembre : 0 obligatoire** (aucun épisode n'y entre) ; +1 (INT-20) tient dans la marge de la cible de 41 ; +2 donne 42. On recommande de n'en faire aucun avant le 15 décembre : le compte de tuiles n'a jamais été mesuré. Le plancher (34) ne change pas. Voir `04`, parties 2.4 et 3.3.

**Mise à jour du 17 novembre 2026, le soir : les quatre héros sont une famille.** L'auteur a donné les prénoms de ses personnages, et le lien est fixé (`00-cadre.md`, partie « Qui est qui ») : **Maximilien** et **Émilie** sont les parents de **Timothée**, et **Rouxy** est leur chien. Autour d'eux : deux couples de grands-parents, trois oncles et tantes, sept cousins et cousines, et deux copains de 6e. Le métier reste séparé de la famille : Émilie n'accompagne pas son fils, Maximilien n'est jamais en service en ville, et personne ne parle de son travail à la maison. **Ce sont des personnages de jeu** : aucun document ne dit qu'une personne réelle porte l'un de ces prénoms.

**Mise à jour du 18 novembre 2026 : Timothée a deux maisons.** L'auteur corrige un fait que les documents avaient écrit de travers (les quatre héros sous le même toit, `00-cadre.md` lignes 72 et 137). **Timothée vit chez son père, rue Paul Rivet, et chez sa mère, square François Rude** (vrais noms, écrits dans le jeu). **Rouxy vit chez sa mère.** Le jeu le montre comme un fait ordinaire : sans explication, sans drame, sans personne qui plaigne Timothée. Deux apports de jeu : **deux trajets différents vers le collège** (savoir d'où l'on part le matin, une vraie compétence de 6e) et **les affaires oubliées à l'autre maison**, toujours réparables, jamais punies. **Coût en écrans pour le 15 décembre : +3, soit 43 pour une cible de 41** (deux pièces de vie et deux chambres au lieu de deux écrans ; trois extérieurs au lieu de deux). Détail dans `04`, partie 3.3.

Console : Game Boy Color, assembleur, vue de dessus, écrans fixes, dialogues de 3 lignes de 18 caractères. Aucune violence, tout public.

---

## 2. Les chiffres réunis

### 2.1 Le jeu complet, tel que les documents le visaient (DÉPASSÉ par la partie 0 : un seul jeu de 23 épisodes pour l'élève, le reste en réserve)

| Aventure | Épisodes | Missions | Missions libres | Écrans qui lui sont propres | Objets de collection |
|---|---|---|---|---|---|
| Timothée (`20`) | 23 | 58 | 10 scènes d'imprévus rejouables | 38 (collège 34, maisons 4 : deux pièces de vie, deux chambres) | 73 |
| Gendarme (`21`) | 21 | 47 | 6 | 1 (sa pièce de vie chez lui, rue Paul Rivet ; au village, il reprend les 56 écrans de la version 1) | 48 (chiffré dans `21`, 6.1) |
| Éducatrice (`22`) | 18 | 48 | 4 | 9 (Service 6, maisons E et F 2, salle de l'école 1) | 54 |
| Rouxy (`23`) | 12 | 39 | 4 mini-jeux | 12 (parc 3, coulée verte 3, arrière-cours 3, maison et cachette 3) | 44 |
| Communs à la ville | - | - | - | 14 (centre-ville 3 ext. et 3 int., quartier 3 ext. + 2 ext. pour les deux adresses de Timothée, école 1 int., jardins partagés 3 ext. pour plus tard) | - |
| **Total** | **74** | **192** | **24** | **131 écrans en tout** (67 ext., 64 int.), dont 75 pour la ville et 56 pour le village. **`04`, partie 3.3, fait seul foi sur ce compte** : la colonne ci-dessus répartit à titre indicatif | **219** (hors badges d'épisode des trois autres) |

Durée : 4 à 6 heures par aventure, soit 16 à 24 heures en tout. C'est cohérent avec le cadre.

### 2.2 La version du 15 décembre 2026, telle que chaque document la proposait (DÉPASSÉ : 6 épisodes, 16 missions, voir partie 0)

**C'est la cible décidée par l'auteur : 14 épisodes, le chiffre le plus ambitieux des deux qui étaient proposés.**

| Aventure | Épisodes | Missions | Écrans demandés | Tickets moteur | Tickets contenu |
|---|---|---|---|---|---|
| Timothée (`20`, partie 13) | 1 à 6 | 16 | 16 (COL-01, 02, 03, A0H, A0E, A1H, A1O, VS, A04, A11, A12, SELF, WC, 2 chambres ; les pièces de vie et les trajets sont comptés à part) | 9 | 18 |
| Gendarme (`21`, partie 7) | 1 et 2 | 6 | 10 : 9 au village (6 ext., 3 int.), dont le lac et la maison Fournier, plus sa pièce de vie chez lui, en ville | 0 (plus le reste du jalon 2) | ~6 |
| Éducatrice (`22`, partie 10) | 1 à 3 | 9 | 6 (Service 5 + place du Marché) | 6 | 9 |
| Rouxy (`23`, partie 10) | 1 à 3 | 9 | 9 (centre-ville 3, parc 2, arrière-cours 4) + maison + cachette | 9 | 9 |
| **Total décidé** | **14** | **40** | **43** (`04`, partie 3.3 ; cible de l'auteur 41 ; plancher ~36) | **24** | **~42** |

À quoi s'ajoutent, pour tout le monde :

| Chantier | Tickets |
|---|---|
| Fin du jalon 1 (moteur de base) | 8 restants sur 23 |
| Systèmes communs (`02`, partie 11) : sauvegarde, drapeaux, titre, changement de personnage, épisodes, coffres, collection, carnet | ~23 (2 de moins : plus de saisie de prénom, plus de choix d'apparence) |
| Reste du jalon 2 de la version 1 (bourg complet, carnet Indices et Carte, fin d'épisode) | ~7 |
| **Total du 15 décembre** | **~104 tickets** |

Dessins : environ **300 tuiles de décor** si l'on ne dessine que ce que montrent les 41 écrans (5 jeux de tuiles neufs sont entamés, 550 tuiles si on les fait entiers : `04`, partie 8), plus **un seul dessin par humain** (3 planches, et non 6), 26 images pour Rouxy, et environ 56 personnages secondaires (45, plus 13 pour la famille et moins 2 dessins neutres supprimés : `04`, partie 8). Aucun de ces 13 n'est nécessaire au 15 décembre.

### 2.3 Est-ce tenable ? (écrit pour 14 épisodes ; DÉPASSÉ pour les chiffres, les trois blocages restent vrais)

**En nombre de tickets : oui, largement.** 104 tickets en 28 jours, à environ 15 tickets de moteur par jour avec des agents en parallèle, et un contenu plus rapide que le moteur. Le compte passe sans difficulté.

**En réalité : non, pas tel quel.** Trois choses ne vont pas à la vitesse des agents.

| Ce qui bloque | Pourquoi | Combien |
|---|---|---|
| **Les maquettes à valider** | Un ticket `[M]` attend l'accord de l'auteur avant d'être codé. L'auteur est une seule personne, souvent sur son téléphone. | ~8 dans la fin du jalon 1, ~19 dans les systèmes communs, ~10 dans les aventures : **près de 37 validations en 28 jours** |
| **La chaîne de dépendances** | Un seul ticket à la fois sur le code (`08`, règle 5). Le jalon 1 puis la sauvegarde puis les drapeaux puis le héros variable doivent se suivre dans l'ordre : rien ne peut commencer avant. | une chaîne d'environ **30 tickets strictement en file** |
| **Les dessins** | environ 300 tuiles montrées, 5 jeux de tuiles entamés, 50 personnages. Le moteur de dessin par zone (T05) existe, mais la palette d'accent par écran manque encore (`04`, question 8). | **non mesuré**, et jamais mesuré jusqu'ici. C'est le premier risque du calendrier |

**L'auteur a tranché : on garde les 14 épisodes.** C'était le plus ambitieux des deux chiffres proposés. Ce document recommandait 11 épisodes ; la décision de l'auteur fait foi, et la recommandation est retirée.

| Aventure | Cible du 15 décembre | Repli, si et seulement si le retard se confirme |
|---|---|---|
| Timothée | **épisodes 1 à 6** (16 missions) | épisodes 1 à 4 (11 missions) ; la fin tombe mercredi midi |
| Gendarme | **épisodes 1 et 2** (6 missions) | épisode 1 seul (3 missions) ; le lac et la maison Fournier sautent, 3 écrans de moins |
| Éducatrice | **épisodes 1 à 3** (9 missions) | épisodes 1 et 2 (6 missions) ; aucun écran hors du Service |
| Rouxy | **épisodes 1 à 3** (9 missions) | épisodes 1 et 2 (6 missions) ; la cachette passe dans l'épisode 2 |
| **Total** | **14 épisodes, 40 missions, 43 écrans (cible 41)** | 11 épisodes, 31 missions, ~36 écrans |

Les quatre documents décrivent chacun son repli : il ne s'emploie qu'au dernier moment, et aucune décision nouvelle ne sera nécessaire ce jour-là.

**L'ordre des coupes, si le retard se confirme à la fin du jalon 1** : le mini-jeu « muret » de Rouxy, les accessoires (chantier L), la page Collection (chantier J, réduite à une page), puis les replis du tableau ci-dessus, aventure par aventure, en commençant par l'éducatrice et Rouxy. On ne coupe jamais : la sauvegarde, le changement de personnage, les coffres, le mode « Rejouer » de Timothée.

**Ce que les décisions de l'auteur rendent en échange.** Elles n'ajoutent pas que du travail. Trois choses sont retirées : la saisie du prénom et le choix d'apparence (**1 ticket, 1 maquette, 3 planches de dessins** : `02` partie 2, `08` T34), les sorties et les passages bas à ajouter aux écrans du village (**8 sorties et 10 tuiles posées dans des écrans déjà codés** : `04` partie 2.7), et la dépendance « le lot 3 du gendarme attend le collège » (`21`). Le décor coûte, lui, les écrans du centre-ville (3 extérieurs, 3 intérieurs), un jeu de tuiles de ville, et une dizaine d'habitants de la ville à écrire pour Rouxy.

---

## 3. Les écarts entre documents, et la décision proposée

### 3.0 Bilan des écarts

| Écart | Statut | En une ligne |
|---|---|---|
| 3.1 Date de la fête | RÉGLÉ | Septembre, partout |
| 3.2 Format de sauvegarde | RÉGLÉ | Bloc de 158 octets, 1 488 octets pour deux copies (18 %) |
| 3.3 Badges de collection | RÉGLÉ, à mesurer | Un badge par épisode, 80 cases, plafond 256. La somme des quatre aventures peut dépasser 256 : à mesurer |
| 3.4 Lieux du collège pour l'éducatrice | RÉGLÉ | Bâtiment A du bas, CDI, self, gymnase, plateau, sur rendez-vous |
| 3.5 Trois doublons de noms | RÉGLÉ en version 2 | Hélène Lacroix, Samia, Mme Lemoine. Version 1 : ancien nom gardé, à corriger plus tard |
| 3.6 Titre du jeu | RÉGLÉ | **TIMSTAR**, 7 caractères. Décision de l'auteur |
| 3.7 n° 1 État du jalon 1 | OUVERT | Dépôt non vérifié |
| 3.7 n° 2 Où se garde la partie | RÉGLÉ | Automatique et manuelle ; lieux = points de retour |
| 3.7 n° 3 Appréciation | RÉGLÉ | Paroles seulement (gendarme, éducatrice), aucune (élève, Rouxy) |
| 3.7 n° 4 Personnages par écran | RÉGLÉ | Le héros est compris dans les 4 |
| 3.7 n° 5 Jour de la semaine | RÉGLÉ | L'épisode l'impose |
| 3.7 n° 6 Calendriers | RÉGLÉ | Chaque aventure garde le sien |
| 3.7 n° 7 Écrans de Rouxy | RÉGLÉ | Maison, panier, cachette ajoutés à `04` |
| 3.7 n° 8 Passage de la berge | RÉGLÉ | BRG-01, mise à jour 3 |
| 3.7 n° 9 BOURG-08 | RÉGLÉ | Reste dans le lot de décembre |
| 3.7 n° 10 Lot 1 du gendarme | RÉGLÉ | Épisodes 1 et 2 : l'auteur a choisi 14 épisodes |
| 3.7 n° 11 Cible d'écrans | RÉGLÉ, dépassée de 2 le 18 nov. | Cible 41 ; le plan en demande 43 depuis les deux maisons ; plancher ~36 (`04`, partie 3.3) |
| 3.7 n° 12 Chambres de décembre | RÉGLÉ | Pour Timothée : une chambre par maison (chez papa, chez maman) |
| 3.7 n° 13 Mini-jeux | RÉGLÉ | Une liste de 13 |
| 3.7 n° 14 Pioches de coffres | RÉGLÉ | Gendarme 48, éducatrice 54 |
| 3.7 n° 15 Pictogrammes | OUVERT | Attend le document de direction artistique v2 |
| 3.7 n° 16 Cartouche | RÉGLÉ | 1 Mo dans les documents v2 ; `07` et `README` à suivre |
| 3.7 n° 17 Palette d'accent | RÉGLÉ | Par écran ; ticket de l'outil à créer |
| 3.7 n° 18 Sourire du jeune | RÉGLÉ | Formule de `22` |
| 3.7 n° 19 Noms de lieux | RÉGLÉ | « Service de l'Étang », collège sans nom ; homonymie à vérifier dans une vraie ville |
| 3.7 n° 20 Maisons de départ | RÉGLÉ, corrigé le 18 nov. | Timothée a deux maisons : C (chez maman, avec Émilie et Rouxy) et H (chez papa, avec Maximilien). Les six autres maisons vont à la famille élargie (`04`, partie 2.4) |
| 3.8 Lieu du jeu | RÉGLÉ | Le Plessis-Robinson (réel) pour trois personnages ; le village inventé pour le gendarme |
| 3.9 Héros fixes | RÉGLÉ | Timothée, l'éducatrice, le gendarme : un nom, un dessin, aucune saisie |
| 3.10 Croisements avec le gendarme | RÉGLÉ, à valider | Six croisements tombent ou changent : il n'est pas en service en ville (`21`, partie 4 bis) |
| 3.11 Habitants de Rouxy | RÉGLÉ | Ce sont les grands-parents, l'oncle, la tante et les petits cousins (`23`, partie 3). Plus aucun rôle sans nom : la factrice s'appelle Josiane (décision du 17 novembre au soir), le brocanteur est Alain (bible de la version 1) |
| 3.12 Noms de lieux dans une vraie ville | OUVERT, à vérifier | Les noms inventés du jeu ne doivent désigner aucun lieu réel du Plessis-Robinson |

**26 réglés, 5 ouverts.** Les détails sont donnés sous chaque écart. Les cinq décisions de l'auteur du 17 novembre en ont réglé quatre (titre, lot du gendarme, cible d'écrans, apparences) et en ont ouvert trois nouveaux (habitants de Rouxy, croisements à valider, homonymie des noms de lieux). **Les prénoms de la famille, donnés le même jour, en ont réglé deux de plus** : les maisons de départ (3.7 n° 20) et les habitants de la ville de Rouxy (3.11).

### 3.1 La date de la fête

**Ce que disent les documents.** `21` partie 2, épisode 21 : octobre. `22` partie 6 et partie 5, épisode 18 : septembre. `23` épisode 12 : septembre. `20` partie 5 attend la décision (épisode 10 si septembre, épisode 13 si octobre). Les trois documents signalent l'écart eux-mêmes.

**Décision proposée : septembre.** Deux documents sur trois, et c'est la saison qui ferme le fil rouge de l'éducatrice (les graines d'octobre deviennent la soupe) et celui de Rouxy (l'odeur violette). L'aventure du gendarme dure 13 mois : son épisode 21 « Un an déjà » tombe en septembre de la deuxième année, ce qui marche aussi bien.

**Ce que cela oblige à changer.** `21` partie 2 (période de l'épisode 21), partie 4 (croisement n° 10), question 10. `20` partie 5 : la petite scène va dans l'épisode 10. Les palettes d'été restent celles de la fête.

**Statut : RÉGLÉ.** Septembre pour les quatre aventures. **Précision du 17 novembre** : l'événement commun est la **fête de la ville**, sur la place du Marché ; la fête du village reste la mission du gendarme, en service, un autre week-end (`21`, question 10). Corrigés : `21` (épisodes 19 à 21 en septembre, tableau de présence, croisement 10, question 10 ; l'épisode 20 passe aussi en septembre pour garder l'ordre), `20` (petite scène dans l'épisode 10), `22`, `23`, `02` (« fête du village (septembre) »).

### 3.2 Le format de sauvegarde est trop petit

**Ce que disent les documents.** `02` partie 10 prévoit, par personnage : **48 étapes de mission**, 2 bits d'appréciation × 48, **16 bits d'épisodes terminés**, 256 drapeaux propres, 6 octets de réserve, soit 136 octets. Or :

| Aventure | Épisodes | Missions | Dépasse |
|---|---|---|---|
| Élève | 23 | 58 | les 16 bits **et** les 48 étapes |
| Gendarme | 21 | 47 | les 16 bits |
| Éducatrice | 18 | 48 | les 16 bits, et pile à la limite des étapes |
| Rouxy | 12 | 39 | rien |

`20` partie 12 et question 8, et `22` partie 9 et question 11, signalent tous deux le problème et disent qu'**un seul changement de format sert les quatre**.

**Décision proposée : élargir le format maintenant, avant toute diffusion.**

| Ligne du bloc d'un personnage | Avant | Après |
|---|---|---|
| Étape de chaque mission | 48 o | **64 o** |
| Appréciations, 2 bits chacune | 12 o | **16 o** |
| Épisodes terminés | 16 bits (2 o) | **32 bits (4 o)** |
| Réserve | 6 o | 6 o |
| **Total du bloc** | **136 o** | **158 o** |

**Ce que cela coûte.** Une copie : 112 + 4 × 158 = **744 octets**. Deux copies de sécurité : **1 488 octets, soit 18 % des 8 Ko** (contre 16 % avant). Il reste de quoi doubler encore. En mémoire vive : 22 octets de plus pour le personnage joué, rien du tout. Aucun code nouveau : c'est la même routine, avec d'autres longueurs. Le numéro de version du format change. Aucune migration à écrire : `02` partie 10 dit déjà qu'une sauvegarde de la version 1 n'est pas relue.

**Condition : ce changement doit entrer dans le chantier A (sauvegarde par blocs), avant qu'il soit codé.** Le refaire après coûterait un ticket de migration et des sauvegardes perdues.

**Un point à mesurer, pas à décider tout de suite.** Les 58 missions de l'élève, plus ses 10 scènes d'imprévus rejouables (qui demandent chacune leur plage de drapeaux à part), doivent tenir dans **256 drapeaux propres**. Cela fait environ 3 bits par mission. C'est serré. Décision proposée : garder 256 pour décembre, faire mesurer par l'outil au premier lot, et agrandir ensuite si besoin (la réserve et le numéro de version le permettent). Passer à 512 drapeaux propres ferait voir 768 drapeaux au moteur, donc changerait le codage des numéros dans les scripts : à éviter si on peut.

**Statut : RÉGLÉ.** Format de la décision appliqué dans `02` partie 10 : 64 étapes, appréciations sur 16 octets, 32 bits d'épisodes, bloc de 158 octets, 744 octets par copie, 1 488 octets pour deux copies, 18 % des 8 Ko. Chiffres repris dans `20`, `22`, `02` (mémoire vive : environ 270 octets). Note : pour garder le bloc commun à 112 octets avec 13 mini-jeux, les records tiennent sur 4 bits chacun (proposition de `02`). **Reste à mesurer** (7.3) : les 256 drapeaux propres de l'élève. À poser dans le chantier A avant de coder.

### 3.3 Les badges de collection sont trop peu nombreux

**Ce que disent les documents.** `02` partie 7 : **48 badges, 12 par personnage**, un par épisode terminé, dans une collection de 208 objets. Or il y a **74 épisodes** (23 + 21 + 18 + 12). En plus, `20` partie 11 ajoute 6 badges de club et `22` partie 8 ajoute 6 badges de sortie. `20` question 9 pose la question.

**Décision proposée : un badge par épisode, et la page Badges passe à 80 cases.** Un badge qui couvrirait deux épisodes retirerait sa récompense à un épisode sur deux : c'est contraire au « on ne peut pas perdre » du cadre. Les 6 badges de club de l'élève vont dans les Autocollants, comme les 6 badges de sortie de l'éducatrice (`22` le fait déjà).

**Le plafond, lui, ne bouge pas.** La sauvegarde garde la collection sur **32 octets, soit 256 objets au maximum** (`02` partie 10). Nouveau partage proposé :

| Page | Visé à terme |
|---|---|
| Badges d'épisode | 80 |
| Autocollants (lieux, animaux, objets, clubs, sorties) | 64 |
| Habitants | 48 |
| Accessoires | 32 |
| Trophées | 16 |
| Réserve | 16 |
| **Total** | **256** |

**Ce que cela oblige à changer.** `02` partie 7 : le tableau entier, le total 208 → 256, et les récompenses de page complète (une page de 80 badges ne se complète jamais : la récompense passe aux badges d'**un** personnage). Le poids des données passe d'environ 29 Ko à **35 Ko, soit trois banques au lieu de deux** : c'est un argument de plus pour la cartouche de 1 Mo. L'affichage « Collection 37/208 » de `02` partie 2 change de chiffre. Et il faut **chiffrer la collection du gendarme**, que `21` ne donne pas : les trois autres font 165 objets, il reste donc une place de 48 pour lui et 43 pour les objets communs.

**Statut : RÉGLÉ**, avec un point à mesurer. Un badge par épisode, page Badges à 80 cases, plafond 256, tableau et récompenses réécrits dans `02` partie 7 (208 → 256, 35 Ko, trois banques) ; badges de club et de sortie dans les Autocollants ; collection du gendarme chiffrée (48 objets, `21` 6.1) et pioche de l'éducatrice portée à 54 (`22`). Nouveau partage : élève 73, éducatrice 54, Rouxy 44, gendarme 48 = 219, donc 37 pour les objets communs (et non 43 : l'éducatrice a 6 objets de plus). **Point OUVERT à mesurer** : les badges d'épisode du gendarme, de l'éducatrice et de Rouxy ne sont pas inclus dans leurs totaux. Avec eux, la somme dépasse 256 d'environ 14. L'outil de la collection le mesurera au premier lot. Si cela se confirme, deux pistes : agrandir la collection de 32 à 48 octets (16 octets de plus dans le bloc commun), ou resserrer les familles.

### 3.4 L'éducatrice n'a pas accès aux lieux du collège dont elle a besoin

**Ce que disent les documents.** `04` partie 4 ne lui ouvre, dans le collège, que l'accueil, la vie scolaire et la direction. `22` partie 2 (« deux écarts à régler ») et question 6 demandent en plus, sur rendez-vous : le couloir des casiers (COL-A0E), le self et le CDI (COL-A04) pour l'épisode 6 ; le gymnase et le plateau sportif (COL-GYM, COL-04) pour l'épisode 12 ; un couloir pour la visite des CM2 à l'épisode 15.

**Décision proposée : lui ouvrir tout le bâtiment A du bas, le CDI, le self, le gymnase et le plateau, sur rendez-vous et accompagnée du jeune.** Elle n'entre jamais dans une salle pendant un cours. C'est exactement ce que décrit son métier dans `11` : accompagner sur les lieux de vie, avec l'accord de l'intéressé.

**Ce que cela oblige à changer.** `04` partie 4, la ligne « Collège, dedans ». Aucun code nouveau : `02` partie 3 dit déjà que « les portes ouvertes suivent l'aventure de chacun », donc l'accès est une donnée par personnage et par écran. Le gymnase prêté au club hors des cours reste marqué « (à vérifier) ».

**Statut : RÉGLÉ.** Accès ouvert dans `04` (parties 2.2 et 4, note 4 bis) : bâtiment A du bas, CDI, self, gymnase, plateau, sur rendez-vous et accompagnée, jamais dans une salle pendant un cours. `22` mis à jour. Le gymnase prêté au club reste « (à vérifier) ».

### 3.5 « Rouxy » et la gendarme « Hélène Roux »

**Ce que disent les documents.** `03-bible-narrative.md` partie 3 : Hélène Roux, gendarme formée au relevé de traces, présente dans « La porte forcée » et au dénouement. `23` question 1 signale la ressemblance avec Rouxy et demande de trancher.

**Décision proposée : renommer la gendarme. « Hélène Lacroix ».** Rouxy est un nom de chien que le cadre nomme explicitement ; c'est le personnage secondaire qui doit céder. « Roux » et « Rouxy » dans le même village sont illisibles dans une boîte de 18 caractères.

**Ce que cela oblige à changer.** `03` parties 3 et 5, `21` partie 1, les missions « La porte forcée » et « Le tableau », et le texte du ticket T27 du jalon 2. Ce changement doit être fait **avant** d'écrire les textes de l'épisode 1 du gendarme, qui est dans le lot de décembre.

**Deux autres doublons de noms, trouvés en lisant, à régler en même temps.**

| Doublon | Où | Décision proposée |
|---|---|---|
| **Nadia** : l'AED du guichet (`20` partie 2, très présente, dans deux dialogues) et **Nadia Morel**, directrice de l'école (`03`, reprise par `22` et `23`) | `20` contre `03` | L'AED devient **Samia**. Elle apparaît dans tous les textes de l'élève : à changer avant le lot 1 |
| **Perrin** : Mme Perrin, l'AESH (`20` partie 2) et **Alain Perrin**, brocanteur (`03`, repris par `23`) | `20` contre `03` | L'AESH devient **Mme Lemoine** |

**Statut : RÉGLÉ dans les documents de la version 2.** Noms de remplacement : la gendarme devient **Hélène Lacroix** (`21`, `23`), l'AED du guichet devient **Samia** (`20`, 10 occurrences), l'AESH devient **Mme Lemoine** (`20`). **Reste à faire hors `docs/v2/`** : la gendarme garde l'ancien nom « Roux » dans `02-game-design.md`, `03-bible-narrative.md` (parties 3 et 5), `04-level-design.md`, `05-direction-artistique.md` et `08-plan-de-production.md` (ticket T27). Il faudra la corriger quand on touchera à ces documents (rappel dans `21`, partie 8).

### 3.6 Le titre : TIMSTAR

**Ce que disaient les documents.** `docs/README.md` : titre de travail « Brigade », en-tête de cartouche `BRIGADE`, fichier `gendarme.gbc` « tant que le titre n'est pas choisi ». `02` question 2 disait que ce titre ne convenait plus à quatre personnages. Ce document proposait « SAINT-AUBIN ».

**Décision de l'auteur : le jeu s'appelle TIMSTAR.** Sept caractères, pour onze places dans l'en-tête de cartouche : il tient, et il reste de la place.

**Ce que cela oblige à changer.** L'en-tête de la cartouche (`$0134 = TIMSTAR`), l'écran titre (chantier C des systèmes communs : à faire pendant que cet écran est codé, pas après), la première ligne de `docs/README.md`, et le nom du fichier. Le fichier peut garder le nom `gendarme.gbc` jusqu'à la fin du jalon 1, pour ne pas casser les tests et le `Makefile` en cours de route ; on le renomme au même moment que l'en-tête.

**Statut : RÉGLÉ.** `TIMSTAR` est écrit dans `00-cadre.md`, `02` (écran titre et question 2), `08` (T26, T32, décision 2) et `docs/README.md`. Il reste **deux gestes de code** : l'octet d'en-tête et le renommage du fichier, tous deux à poser par un ticket, en fin de jalon 1.

### 3.7 Les autres écarts trouvés en lisant

| N° | L'écart | Ce que disent les documents | Décision proposée | Ce que cela oblige à changer | Statut |
|---|---|---|---|---|---|
| 1 | **État réel du jalon 1** | `docs/reprise-jalon-1.md` (17 nov.) : 5 tickets fusionnés, T06 à refaire. La consigne de ce travail parle de 15 tickets sur 23. | Faire foi au dépôt. `reprise-jalon-1.md` est le seul état de référence et doit être remis à jour après chaque fusion. **Je n'ai pas pu vérifier le dépôt d'ici.** | `reprise-jalon-1.md`, et le compte de la partie 2.2 ci-dessus | **OUVERT.** Le dépôt n'a pas pu être vérifié (aucune modification). |
| 2 | **Où se garde la partie** | `02` partie 8 : depuis la page 6 du carnet, hors mission. `README` : au bureau de la brigade et en fin de mission. `04` partie 4 donne un lieu de sauvegarde par personnage (bureau, chambre, bureau, panier). | Les trois cohabitent : sauvegarde **automatique** au carton d'épisode, à chaque coffre et en fin de mission ; sauvegarde **à la main** depuis le carnet, hors mission. Les lieux de `04` deviennent seulement des **points de retour**. | `04` partie 4 (renommer la colonne), la ligne du `README`, `02` question 8 répondue | **RÉGLÉ** : `02` (parties 8 et 12, question 8) et `04` (colonne « Point de retour »). La ligne du `README` (hors `docs/v2/`) reste à aligner. |
| 3 | **L'appréciation à trois niveaux** | `README` : pour tout le monde. `02` partie 6.5 : aucune pour l'élève, peut-être aucune pour Rouxy. `21` question 2 : gardée pour le gendarme. `22` partie 4.1 : trois niveaux à elle (« Presque tout seul ! »). | Appréciation **en paroles seulement** pour le gendarme et l'éducatrice ; **aucune** pour l'élève et Rouxy. Elle n'a jamais d'effet sur ce que contient un coffre. Les 2 bits par mission restent dans la sauvegarde pour tous (valeur 0 = pas d'appréciation). | La ligne du `README`, `21` question 2 et `23` question 5 répondues | **RÉGLÉ** : `02` (6.5, question 6), `21` (question 2), `23` (question 5). Le `README` reste à aligner. |
| 4 | **Combien de personnages par écran** | `README` : 4 au plus, plus 1 véhicule. `02` partie 4.1 : un seul autre héros, « compté dans les 4 ». `04` question 13 demande si le héros est compris. `22` partie 9 : « l'éducatrice et trois jeunes font déjà 4 ». `21` partie 8, point 3 : les autres jouables comptent dans les 4. | **Le héros est compris dans les 4.** Donc : le héros, plus trois autres, dont au plus un autre personnage jouable. La foule est dans le décor. | `04` question 13 fermée, `README` précisé | **RÉGLÉ** : `02` (4.1) et `04` (question 13). Le `README` reste à préciser. |
| 5 | **Qui décide du jour de la semaine** | `02` partie 9 : un compteur commun, qui avance en fin d'épisode et au repos. `04` partie 7 : « jour de la semaine : déclaré par l'épisode ». | L'épisode impose le jour pendant qu'il se joue. Le compteur commun n'avance qu'en promenade libre. | `02` partie 9 et `04` partie 7, tous deux précisés ; `02` question 10 répondue | **RÉGLÉ** : `02` (9.2, question 10) et `04` (partie 7). |
| 6 | **Les calendriers ne coïncident pas** | `21` : 13 mois (septembre à octobre de l'année suivante). `20` : 10 mois (juin à juin). `22` : septembre à septembre. `23` : septembre à septembre. `21` question 3 pose la question. | Chaque aventure garde son calendrier. Seuls les **événements communs** sont datés pour tous : la fête de la ville en septembre, la rentrée en septembre. Changer de personnage peut faire passer d'une saison à l'autre : c'est déjà prévu (`02` partie 9). | `21` question 3 répondue | **RÉGLÉ** : `21` (question 3) et `23` (question 6). |
| 7 | **Les écrans de Rouxy manquent sur la carte** | `23` parties 2.7, 6 et 9 : la maison (dedans et jardin), le panier, **la cachette** (« un écran à part »). `04` ne liste aucun de ces écrans et donne seulement « son panier, dans sa maison de départ ». | La maison de Rouxy est l'une des maisons A à D (une lettre dans les données, comme le dit le cadre). **La cachette devient un écran hors grille**, atteint par un passage bas depuis BOURG-08. | `04` partie 2.4 et les totaux (+1 écran hors grille), partie 3 | **RÉGLÉ** : `04` (2.3, 2.4, partie 3, totaux : cachette ARC-04). Une nuance : la maison de Rouxy est A, B ou C et non A à D, car D n'a pas de jardin donc pas de chatière. |
| 8 | **Le passage du bourg au moulin par la berge** | `23` épisode 12 et question 12 : Rouxy longe la berge jusqu'au vieux moulin. Ce passage n'existe ni sur la carte de la version 1 ni dans la grille de `04`. | Une suite de passages bas le long de la Vère, ajoutée à la **mise à jour 3** de Rouxy, pas avant. Rien à faire pour décembre. | `04` partie 2.4 et la grille, au moment de la mise à jour 3 | **RÉGLÉ** : `04` 2.4 (écran BRG-01, hors grille, mise à jour 3) et `23` (question 12). Rien pour décembre. |
| 9 | **BOURG-08 est à la fois nécessaire et sacrifiable** | `04` partie 3 : si le temps manque, on retire « BOURG-05 et BOURG-08 ». Or `23` épisode 3 y place la cachette et la première bouffée d'odeur violette, dans le lot de décembre. | BOURG-08 reste dans le lot de décembre. La liste des coupes devient : l'arrière-cour, le jardin du Service, une maison, le CDI, BOURG-05. | `04` partie 3, la liste des coupes | **RÉGLÉ** : `04` partie 3 (BOURG-08 reste, nouvelle liste des coupes). |
| 10 | **Le lot 1 du gendarme demande des écrans non prévus** | `21` partie 7 demande le lac (L1) et la maison Fournier. L'ancienne version de `04` n'en prévoyait aucun. | **RÉGLÉ par l'auteur : lot 1 = épisodes 1 et 2**, avec le lac et la maison Fournier. `04` partie 3.3 les compte maintenant dans les 41 écrans. | `04` partie 3.3, `21` question 9 | **RÉGLÉ.** |
| 11 | **La cible d'écrans** | L'ancienne version de `04` visait 37, puis 38 écrans ; la somme des quatre lots en demandait 41. | **RÉGLÉ : la cible est 41**, puisque l'auteur garde 14 épisodes. Le plancher de repli est d'environ 34. | `04` parties 3.3 et 10 (question 4) | **RÉGLÉ.** |
| 12 | **Les chambres de décembre** | `04` partie 3 : « une pièce pour A, B et C » (depuis le 18 nov. : pour C et H, deux chambres). `20` : le héros part de **sa chambre**. `23` : Rouxy part de **son panier**. | En décembre, chaque maison utilisée n'a qu'**un** écran : pour l'élève c'est la chambre, pour Rouxy la pièce où est le panier. La pièce de vie attend. | `04` partie 3 | **RÉGLÉ** : `04` partie 3 (un seul écran par maison utilisée). |
| 13 | **La liste des mini-jeux n'est pas la même partout** | `02` partie 9.1 : 8 mini-jeux, dont « La piste du jour (Rouxy) ». `23` partie 7 : 4 mini-jeux de Rouxy, tous autres (balle, creuser, muret, canards). `20` partie 4.6 ajoute « la respiration ». `22` ajoute « assembler » et le jeu de l'oie de Noé. | Une seule liste : les 7 mini-jeux communs de `02` (sans « la piste du jour »), les 4 de Rouxy, la respiration, le jeu de l'oie, soit **13**. Les deux premiers à coder restent « Mon sac » et « le muret ». | `02` partie 9.1 et question 14, chantier N (de 9 à 14 tickets : 1 cadre commun + 13 mini-jeux) | **RÉGLÉ** : `02` (9.1 : 13 mini-jeux, chantier N à 14 tickets, question 14). |
| 14 | **Les pioches de coffres sont trop justes** | `02` partie 6.4 : chaque pioche doit compter au moins autant d'objets que de missions. `22` : 48 objets pour 48 missions, dont 18 réservés aux coffres d'épisode. Le gendarme : 47 missions et aucune pioche chiffrée. | Écrire la pioche du gendarme (48 objets proposés, partie 3.3), et porter celle de l'éducatrice à 54. L'outil vérifie le compte. | `21` (nouvelle partie), `22` partie 8 | **RÉGLÉ** : pioche du gendarme écrite (`21` 6.1, 48 objets), éducatrice portée à 54 (`22` partie 8). |
| 15 | **Les pictogrammes sont comptés trois fois** | `20` : 30 pictogrammes. `23` : 30. `22` : « une quinzaine, à partager avec ceux de l'élève ». Plusieurs sont les mêmes (main, cœur, flèche, maison, cartable). | Une **seule planche commune** de pictogrammes, tenue dans un fichier unique, chargée une fois. Estimation après fusion : environ 55, non 75. | Un document de direction artistique v2 (voir partie 7) | **OUVERT.** La planche unique demande le document de direction artistique v2, qui n'existe pas encore (7.1). |
| 16 | **Le nombre d'écrans contre le budget mémoire** | `README` : la technique raisonne sur 80 écrans, le level design sur 56. `04` : 117 écrans (115 avant l'ajout de la cachette et de la berge), environ 49 Ko. `02` : le texte et les dessins dépasseront 512 Ko. | **Passer la cartouche à 1 Mo maintenant.** Aucun changement de code : un seul octet d'en-tête (`$0148 = $05`) et une option de l'assembleur. | `07` partie 7, `README`, un ticket petit | **RÉGLÉ** : `04` (partie 3) et `02` (partie 11). `07` et le `README` (hors `docs/v2/`) restent à mettre à jour ; l'octet d'en-tête `$0148 = $05` est à poser par un ticket. |
| 17 | **La palette d'accent par écran** | `04` partie 8 : une couleur par bâtiment, mais l'outil n'autorise qu'une palette d'accent par zone. `04` question 8. | Faire évoluer l'outil de dessin : une palette d'accent **par écran**. C'est un ticket moyen, et il est nécessaire au collège de décembre. | `tools/dessins.py`, `04` question 8 répondue | **RÉGLÉ** : `04` (partie 8, question 8). Le ticket de l'outil de dessin reste à créer. |
| 18 | **Le sourire du jeune au lac** | `23` croisement 8 : « le jeune sourit pour la première fois ». `22` propose à la place : « lance la balle, puis invite les autres » (pas de pitié). | La formule de `22`. Elle respecte son garde-fou 11. | `23` partie 5, croisement 8 | **RÉGLÉ** : `23` (croisement 8) et `22`. |
| 19 | **Les noms de lieux ne sont pas choisis** | `04` question 1 : nom du collège et du Service. `22` proposait « Service de la Vère » et « la Maison bleue ». `20` question 14 : le collège reste « le collège ». | Pour le collège : **aucun nom dans les textes** ; le nom vit dans `textes.txt`. Pour le Service : **« Service de l'Étang »** — « de la Vère » ne va plus, la Vère étant la rivière du village. | `04` question 1, `22` question 2 | **RÉGLÉ**, avec une vérification plus sérieuse qu'avant : la ville est réelle, donc aucun nom inventé du jeu ne doit désigner un lieu réel du Plessis-Robinson (7.3). |
| 20 | **Les maisons de départ** | `04` question 3, `20` question 5, `23` question 2 : personne ne décidait, et le choix touchait aux liens entre les quatre. | L'auteur a d'abord tranché que les quatre partaient de la maison C ; **le 18 novembre il a corrigé : Timothée a deux maisons**, chez son père (rue Paul Rivet, maison H) et chez sa mère (square François Rude, maison C), et **Rouxy vit chez sa mère**. Les six autres maisons vont à la famille élargie : A les parents de Maximilien, B tonton Jean-Claude, D tata Virginie, G les parents d'Émilie ; E et F restent les deux familles visitées par Émilie. | `04` parties 2.4 et 10, `20` partie 2, `23` partie 3 | **RÉGLÉ.** **+3 écrans** pour le 15 décembre (`04`, partie 3.3), et l'appartement INT-29 reste libéré. |

---

## 4. Les questions à l'auteur

**Les trois questions qui bloquaient la fabrication sont tranchées** : le titre (TIMSTAR), le contenu du 15 décembre (14 épisodes) et les apparences (un dessin par personnage). Quatorze questions restent, dont quatre nées du changement de décor (2, 3, 8 et 14).

### 4.1 Celles qui bloquent la fabrication tout de suite (3)

| N° | La question | Venue de | Ma recommandation |
|---|---|---|---|
| 1 | Quelle maison de départ pour Timothée, l'éducatrice et Rouxy ? | `04` q. 3, `20` q. 5, `23` q. 2 | **B, D, C** (et G pour le gendarme). Cela ne dit rien des liens entre eux. Corrigé le 18 nov. : voir l'écart n° 20 |
| 2 | **Nouveau.** Les croisements avec le gendarme sont refaits : il n'est pas en service en ville. Six tombent ou changent (`21`, partie 4 bis). Accepté ? | `21`, `20`, `22`, `23` | **Accepter.** Deux croisements neufs et faciles les remplacent (le voisin, le marché), et la visite de la brigade devient le moment fort entre deux aventures |
| 3 | **Nouveau.** Les habitants de la ville que Rouxy connaît restent à écrire (une dizaine de noms et de rôles). Qui les écrit, et quand ? | `23` q. 13 | **Un seul ticket de contenu**, avant les textes de ses épisodes 1 à 3. Les 12 habitants de la bible restent au village |

### 4.2 Celles qui peuvent attendre le premier essai du jeu (4)

| N° | La question | Venue de | Ma recommandation |
|---|---|---|---|
| 4 | Les jetons : on garde cette petite monnaie commune ? | `02` q. 4 | **On garde**, mais le marché et l'échange attendent après décembre |
| 5 | La collection est-elle commune aux quatre, ou une par personnage ? | `02` q. 5 | **Commune.** À vérifier en jouant |
| 6 | Les autres héros suivent une table de présence, et non l'endroit où on les a laissés : acceptable ? | `02` q. 9 | **Oui.** Plus simple, jamais bloquant |
| 7 | L'épisode 18 de Timothée (Kévin) et la mission 39 de l'éducatrice (« Le compte n'y est pas ») : on garde, on adoucit, on retire ? | `20` q. 7, `22` q. 1 | **Décider après avoir joué le premier lot.** Une version douce est écrite d'avance |
| 8 | **Nouveau.** Combien de ville montrer ? 24 écrans extérieurs pour une ville de 30 000 habitants, c'est un morceau de ville. Faut-il un second quartier plus tard ? | `04` q. 15 | **Garder ce morceau** pour décembre. Un second quartier (immeubles, gymnase, centre commercial) ferait une belle mise à jour |

### 4.3 Celles qui sont de goût (5)

| N° | La question | Venue de | Ma recommandation |
|---|---|---|---|
| 9 | Les flèches au sol vers le prochain cours : allumées d'office tout le premier lot, puis au choix ? | `20` q. 10, `04` q. 10 | **Oui**, avec l'option dans les réglages |
| 10 | Rouxy va-t-il jusqu'à zéro texte, ou les humains gardent-ils une phrase courte ? | `23` q. 4 | **Une phrase courte**, qu'on peut ne jamais lire |
| 11 | Le fil rouge de Rouxy : une loutre, un autre animal, ou un trésor à déterrer ? | `23` q. 3 | **Un autre animal.** Une loutre dans un étang de banlieue n'est pas vraisemblable (à vérifier), et le ton du jeu est réaliste : un hérisson ou un héron tiendrait le même rôle |
| 12 | Le fil rouge de l'éducatrice : un stand à la fête, ou un spectacle ? | `22` q. 7 | **Le stand** |
| 13 | Huit jeunes accompagnés, de 7 à 16 ans, ou cinq pour alléger les dessins ? | `22` q. 3 et 4 | **Cinq pour décembre**, les huit ensuite |
| 14 | Deux fêtes (la fête de la ville pour les quatre, la fête du village pour le gendarme en service), ou une seule ? | `21` q. 10 | **Deux.** Elles ne coûtent qu'une variante d'écran chacune, et elles disent bien les deux endroits |

**Deux demandes qui ne sont pas des questions de jeu** : une relecture par un professeur principal de 6e ou un CPE (`20`), et une relecture par une éducatrice ou un éducateur en exercice (`22`). Elles sont nécessaires **avant** d'écrire les dialogues. À lancer dès maintenant.

---

## 5. L'ordre de fabrication proposé

### 5.1 Ce qui ne peut pas se faire en parallèle

| La chaîne | Pourquoi |
|---|---|
| Jalon 1 (T06 à T23) → chantier A (sauvegarde) → chantier B (drapeaux) → tout le reste | Un seul ticket à la fois sur le code (`08`, règle 5). Rien ne se branche sur une sauvegarde qui n'existe pas |
| Chantier E (héros variable, type de case `bas`) → contenu de Rouxy | Rouxy ne peut pas se faufiler avant que la collision connaisse `bas` |
| Chantiers C et D (titre, changement de personnage) → tout essai à quatre personnages | Sans eux, on ne peut même pas choisir Rouxy |
| Écrans du collège (faits pour Timothée) → lot 2 de l'éducatrice | Elle y vient sur rendez-vous. **Le gendarme n'en dépend plus** : sa prévention se fait à l'école de son village (`21`, partie 4 bis) |
| Les quatre aventures présentes → la fête de la ville | C'est le seul moment où les quatre sont ensemble |
| Les maquettes `[M]` → leur code | Elles attendent l'auteur, une par une |

### 5.2 Ce qui peut se faire en parallèle

- **Les dessins** : tuiles, personnages, pictogrammes. Rien n'attend le moteur, sauf la palette d'accent par écran.
- **Les textes** : les dialogues de tous les épisodes du lot 1 peuvent s'écrire aujourd'hui, l'outil de comptage des caractères existe (T15).
- **Les six fichiers du collège** (`04` partie 9) : du texte, à remplir tout de suite.
- **Le contenu des quatre aventures** entre lui : un agent par épisode, chacun dans son fichier.
- **Les chantiers des aventures** une fois A, B, E et G faits : l'agenda de l'élève, la truffe de Rouxy, l'aide de l'éducatrice touchent des modules différents.

### 5.3 Les lots jusqu'au 15 décembre (DÉPASSÉ : seul le lot de l'élève reste, partie 0)

| Lot | Quand | Contenu | En parallèle |
|---|---|---|---|
| **0** | tout de suite → ~24 nov. | Finir le jalon 1 : T06 à T23. **Rien d'autre sur le code.** | Décisions de la partie 4.1 ; dessins ; textes du lot 1 ; six fichiers du collège ; relectures métier lancées |
| **1** | ~24 nov. → ~1er déc. | Systèmes communs, le socle : **A** sauvegarde par blocs (format élargi), **B** drapeaux en deux moitiés, **E** héros variable et case `bas`, **G** épisodes | Dessins et textes continuent |
| **2** | ~1er → ~8 déc. | Systèmes communs, ce qu'on voit : **C** titre et choix du personnage, **D** changer de personnage, **I** coffres, **K** carnet (pages 1, 4, 5, 6), **J** collection (2 pages), **H** rejouer, **F** autres héros (version simple), **L** accessoires (couleurs) | Les quatre chantiers d'aventure : agenda et plan de l'élève, truffe et pistes de Rouxy, aide à faire seul de l'éducatrice, reste du jalon 2 du gendarme |
| **3** | ~8 → ~13 déc. | Contenu : les 11 épisodes, un agent par épisode, environ 33 tickets | Intégration continue, captures d'écran |
| **4** | ~13 → 15 déc. | Assemblage, plan de tests (`09`) passé, essai sur un second émulateur, mesure de la place mémoire | - |

Le lot 4 n'est pas facultatif : `08` dit qu'un jalon n'est terminé qu'après un essai à la main sur un émulateur plus fidèle que PyBoy, et cela n'a **jamais** été fait.

### 5.4 Les lots jusqu'à septembre 2027

L'aventure de l'élève donne le rythme : c'est la seule avec une date réelle. Les trois autres se branchent sur les écrans qu'elle ouvre.

| Quand | Élève (tête de file) | Les trois autres |
|---|---|---|
| janvier 2027 | lot 2 : épisodes 7 à 10 (foule, calme, EPS, photo, évaluations) + gymnase et vestiaires | Éducatrice lot 2 (épisodes 4 à 6, utilise le collège) · Rouxy mise à jour 1 (centre-ville et parc) · Gendarme lot 2 (épisodes 3 à 6, au village) |
| mars 2027 | lot 3 : épisodes 11 à 15 (oubli, retard, délégués, contrôle) + mode « M'entraîner » | Gendarme lot 3 (épisodes 7 à 10) · Rouxy mise à jour 2 · Éducatrice lot 3 (épisodes 7 à 9) |
| avril 2027 | lot 4 : épisodes 16 à 19 (évacuation, Devoirs faits, bulletin) | Gendarme lot 4 (épisodes 11 à 14) · Éducatrice lot 4 (épisodes 10 à 12) |
| juin 2027 | lot 5 : épisodes 20 à 23 (CDI, sortie scolaire, fête de fin d'année) | Gendarme lot 5 · Éducatrice lot 5 · Rouxy mise à jour 3 |
| **juillet et août 2027** | **lot 6 : « Mon collège ».** Les six fichiers de données, l'outil de contrôle des textes, la relecture de tous les dialogues, un mode d'emploi. Aucun épisode nouveau | **Rien.** Tous les agents sur le lot 6 |
| après septembre 2027 | - | Gendarme lot 6 (le tableau, l'interpellation) · Éducatrice lot 6 (la récolte, la fête) · les mini-jeux restants · les événements communs · le potager |

Le lot 6 est le seul qui a une date qu'on ne peut pas déplacer : `20` partie 13 explique pourquoi. **Prêt avant la fin août 2027**, pour servir avant une vraie rentrée.

---

## 6. Les règles à respecter par tous les agents qui écriront du contenu

Réunies des quatre aventures et du cadre. Elles s'appliquent à **tous** les textes du jeu.

**La forme**

1. Une boîte : 3 lignes de 18 caractères au plus. Jamais une phrase coupée entre deux boîtes.
2. Une phrase : 10 mots au plus. Une seule idée par boîte.
3. Trois boîtes au plus d'affilée sans que le joueur fasse quelque chose.
4. Aucun texte qui disparaît tout seul. Jamais.
5. Les nombres en chiffres (« 3 lieux »), jamais en lettres.
6. Un pictogramme à gauche du mot important, quand il en existe un.
7. Aucun sigle non développé. Un seul mot de vocabulaire nouveau par mission, expliqué la première fois.

**Le ton**

8. Toujours dire quoi faire, jamais quoi ne pas faire. Une boîte qui commence par « ne » est à réécrire (seule exception écrite : les deux consignes d'évacuation).
9. Aucune ironie, aucun sous-entendu, aucune devinette, aucune double négation.
10. Aucun « il faut », aucun « tu dois », aucun « tu aurais dû ». Aucun « malgré », aucune pitié.
11. Aucune réponse humiliante dans un choix, et toujours une troisième réponse neutre du type « je ne sais pas ».
12. Personne n'est méchant par nature. Les félicitations sont précises et vraies, pas répétées à chaque boîte.
13. Pas de « monsieur » ni de « madame » selon le héros : la règle survit, mais elle ne coûte plus rien, puisque les quatre personnages ont un genre fixe (Timothée et le gendarme : il ; l'éducatrice : elle). Les adultes du collège, eux, sont bien appelés « Madame » ou « Monsieur ».

**Ce qu'on ne montre pas**

14. Aucune violence, aucun cri, aucune punition, aucune sanction, aucune menace.
15. Aucun chrono, aucun décompte, aucune note, aucun pourcentage, aucun classement.
16. Aucun diagnostic, aucun nom de trouble, aucun mot médical, aucun conseil de santé. On écrit « j'ai besoin de calme », jamais une étiquette.
17. On ne dit jamais pourquoi un jeune est accompagné par un service. Aucune histoire de famille douloureuse, aucune famille fautive.
18. Les scènes délicates restent hors du cadre : une phrase, un regard, puis un adulte. Jamais un coup, jamais un écran de téléphone, jamais une scène de détresse.
19. Aucun animal blessé, chassé, abandonné ou mis en fourrière.
20. Le 3018 apparaît une seule fois, dans la page « Mes repères » de l'élève. **Ne jamais écrire le 3020** (ancien numéro).

**Ce qui est interdit parce que le dépôt est public**

21. Tout est fictif. Aucun nom de personne réelle, aucun nom d'établissement réel, aucune marque, aucun logo, aucun insigne officiel.
22. Aucune donnée personnelle, aucune donnée de santé, nulle part : ni dans un texte, ni dans un fichier de données, ni dans un ticket, ni dans un message.
23. Les données d'un vrai collège ne vont jamais dans le dépôt. Elles vivent dans un dossier privé, ignoré par git.
24. Le jeu dit que les quatre sont une famille (Maximilien et Émilie, parents de Timothée ; Rouxy, leur chien), et **rien de plus** : aucune histoire de famille, aucun passé, aucune difficulté, et le travail des parents reste dehors (`00-cadre.md`).
25. Aucun numéro de salle, aucune heure, aucun nom de bâtiment dans un dialogue. Ils n'apparaissent que dans l'agenda, sur les plaques, sur le plan et sur le panneau, qui sont fabriqués depuis les données.
26. Les prénoms et noms utilisables sont ceux des documents, et eux seuls. Le héros élève s'appelle **Timothée** : c'est un personnage de jeu, et rien d'autre ne doit être écrit à son sujet.
27. Ce qui vient d'une recherche en ligne est reformulé, avec ses sources en fin de document. Ce qui n'a pas été vérifié est marqué « (à vérifier) ».

**La règle qui tranche tout le reste**

28. **En cas de doute sur une scène, on la retire**, ou on la remplace par un moment ordinaire (récréation, CDI, atelier, promenade). Une scène de moins ne coûte rien ; une scène qui inquiète coûte le joueur.

---

## 7. Ce qui manque encore

### 7.1 Documents à écrire avant d'écrire le contenu

| Ce qui manque | Pourquoi c'est nécessaire | Quand |
|---|---|---|
| **Les six fichiers du collège fictif** (`donnees/college/`, décrits par `04` partie 9) | L'agenda, le plan, les plaques et le panneau de l'élève sont **fabriqués** depuis ces fichiers. Sans eux, le lot 1 ne peut pas s'afficher | Avant le lot 2 de fabrication |
| **Direction artistique v2** (`05` n'a pas été relu) | La palette d'accent par écran, les palettes des quatre héros, la palette des traces d'odeur de Rouxy, les accessoires en couleurs, et **la planche unique de pictogrammes** (les trois documents en comptent 75 au total, dont beaucoup en double) | Avant les dessins du collège |
| **Audio v2** (`06` n'a pas été relu) | La sonnerie du collège, le brouhaha de la cour, les 3 jingles de coffre, les 12 bruitages de Rouxy, ses deux musiques | Peut attendre après décembre |
| **Technique v2** (`07` à mettre à jour) | Le nouveau format de sauvegarde, la cartouche de 1 Mo, 117 écrans, le type de case `bas`, les 3 banques de collection, les objets d'affichage par ligne avec les traces d'odeur | Avec le chantier A |
| **Plan de production v2** (`08` est encore celui de la version 1 : 125 tickets, six chapitres) | Ce document donne des lots, pas des tickets. Il faut la liste numérotée, avec les dépendances et les `[M]` | Avant le lot 1 de fabrication |
| **Plan de tests v2** (`09`) | Quatre personnages, changement de personnage, sauvegarde par blocs, bloc abîmé, « Rejouer », mode « M'entraîner » | Avant le lot 4 de décembre |
| **Document des événements communs** (chantier O de `02`) | La liste des événements, l'octet de drapeaux communs de chacun, et quelle aventure est maîtresse de quel côté. Les quatre documents proposent des croisements, mais personne ne tient la liste | Avant le lot 5 du gendarme |

### 7.2 Décisions qui manquent

Les trois questions de la partie 4.1. Plus rien ne bloque l'écran titre (TIMSTAR) ni le lot du 15 décembre (14 épisodes) : ce sont les deux décisions qui manquaient le plus, et elles sont prises. Restent les maisons de départ, la validation des croisements refaits, et les habitants de la ville pour Rouxy.

### 7.3 Vérifications qui manquent

| Quoi | Dit par |
|---|---|
| Aucun essai sur un autre émulateur que PyBoy, ni sur une vraie console | `reprise-jalon-1.md` |
| Le temps de la fin d'image est compté à la main, pas mesuré | `reprise-jalon-1.md` |
| La mémoire de sauvegarde n'a jamais été utilisée | `reprise-jalon-1.md` |
| Le volume de texte n'est pas mesuré (110 boîtes par épisode pour l'élève, 150 pour l'éducatrice : des estimations) | `20` et `22` |
| Les 26 images de Rouxy font « une centaine de tuiles » : à confronter à la place des personnages en mémoire vidéo | `23` partie 9 |
| Une relecture par un professeur principal de 6e ou un CPE | `20` |
| Une relecture par une éducatrice ou un éducateur en exercice | `22` et `11` |
| Les points « (à vérifier) » sur la gendarmerie (21 questions dans `21` partie 9), sur le collège (`10` partie 10) et sur le métier d'éducateur (`11` partie 9) | les trois documents |
| **Que les noms inventés du jeu ne désignent aucun lieu réel du Plessis-Robinson** : « Service de l'Étang », « la Maison bleue », rue des Jardins, rue de l'École, parc de l'Étang (la rue Paul Rivet et le square François Rude sont réels, et nommés exprès). La ville est réelle : cette vérification compte plus qu'avant | `04` question 1, `00-cadre.md` |
| Que la ville est bien en zone de police nationale, et qu'un gendarme qui y habite n'y a aucune mission (décision de l'auteur, non vérifiée par une source) | `21` question 22 |
| Les chiffres et les traits de la ville marqués « (à vérifier) » dans `04` : 30 000 habitants, pas de gare, la liste des équipements publics, les limites des quartiers et du bois, la durée du trajet jusqu'au village | `04`, sources |
| Qu'une loutre ne vit pas dans un étang de banlieue (`23` question 3), et plus généralement que les animaux de Rouxy sont crédibles en ville | `23` |
| Qu'un gendarme en première affectation peut habiter à vingt minutes de sa brigade, hors caserne | `21` question 23 |
| Que le gymnase est bien prêté au club hors des cours (`04`, partie 4) | `04`, `22` |
| Les 256 drapeaux propres de l'élève (58 missions et 10 imprévus rejouables) | `02` partie 10 |
| Que la somme des collections (quatre aventures, badges compris) tient dans 256 objets | `01` 3.3 |
| Les documents hors `docs/v2/` à aligner : `README` (appréciation, 4 personnages, sauvegarde) — son titre, son lieu et son héros sont faits ; `07` ; et le nom de la gendarme dans `02`, `03`, `04`, `05`, `08` de la version 1. **À ajouter** : les documents de la version 1 parlent tous d'un village, et il faut y dire une fois que ce village est maintenant la seule brigade du gendarme, pas le lieu du jeu | `01` 3.5, 3.7 et 3.8 |

---

## 8. État au 18 novembre 2026 : le jalon 2 est fini

Les systèmes communs sont tous sur `main`. Les chiffres sont dans `09-mesures-jalon-2.md`, le bilan du plan dans `08-plan-jalon-2.md`, partie 8.

### 8.1 Ce qui a été fusionné le 18 novembre

| Ticket | Ce que ça apporte |
|---|---|
| C109 | Léa appelle le gendarme « tonton ». |
| T29 | Les drapeaux sont coupés en deux moitiés : communs, et propres au personnage joué. |
| T52 | Quatre saisons et quatre moments (matin, jour, soir, nuit) changent les couleurs d'un écran. |
| T55 | Le cadre des mini-jeux, avec un mini-jeu d'essai. |
| T41 | La page « Carte » du carnet. |
| T43 | Les pages 1 et 2 du carnet, propres à chaque personnage. |
| T51 | La convention des événements communs, vérifiée par l'outil. |
| T37 | Rejouer une mission ou un épisode fini (un jeton à la place du coffre). |
| T53 | Le moment et le jour de la semaine avancent quand on se repose. |
| T34 | Le prénom du héros joué s'écrit dans les dialogues avec `{prenom}`. |
| T49 | Porter un accessoire change les couleurs du héros joué. |
| T42 | La page « Épisodes » du carnet, d'où l'on rejoue. |
| T59 | Les mesures de fin de jalon. |

Mesuré sur `main` après T42 : 505 tests, 0 échec, 151 secondes ; `NUMEROS COHERENTS` ; banque 0 : 3 836 octets libres (seuil 2 048) ; cartouche remplie à 6 %.

### 8.2 Les arbitrages pris par le chef de projet (à confirmer par l'auteur)

1. **Les 15 drapeaux du jalon 1 restent communs**, à leur numéro. Rien n'est renuméroté.
2. **Un script nomme son drapeau sur un octet, comme avant** : 0 à 127 = commun, 128 à 254 = propre. Conséquence : un script nomme au plus 128 communs et 127 propres par personnage ; le reste se lit en assembleur. Suffisant pour décembre, à élargir avant l'épisode 7 de l'élève.
3. **Événements communs : 10 nommables par un script** sur les 16 réservés, pour la même raison.
4. **Un quatrième moment, la nuit**, a été ajouté (le plan en comptait trois). Matin et jour ont les mêmes couleurs. L'automne garde les couleurs d'origine.
5. **Rejouer donne un jeton**, jamais un vrai coffre (question 7 du plan).
6. **Se reposer = touche A sur son point de retour**, hors épisode et hors mission. Pas d'écran nouveau.
7. **T49 a été fusionné avec un défaut connu** : pour l'élève, l'éducatrice et Rouxy, l'accessoire teinte aussi ce qui partage leur palette (habitants, voitures). Le gendarme n'a pas ce défaut. Ticket de suite : #137.
8. **L'ordre des missions dans un épisode n'est pas encore imposé** (`EpisodeMissionPermise` n'est pas branchée) : c'est rangé dans le ticket #142.

### 8.3 Ce qui n'est pas vérifié

- Aucun essai hors de PyBoy : ni second émulateur, ni console. La mémoire de sauvegarde n'a jamais servi sur du matériel.
- Les couleurs du soir sont une proposition : le document 05 n'en donne pas.
- Les cases des pages du carnet de l'élève, de l'éducatrice et de Rouxy ne s'allument pas encore : aucun drapeau d'aventure n'existe.
- La carte n'a que les quatre lieux du village : la ville n'a pas encore d'écrans.
- La projection pour décembre repose sur une seule vraie mission (« Le doudou perdu »).

### 8.4 La suite : cinq petits tickets de moteur avant les aventures

**Mis à jour le 18 novembre en fin de matinée : trois de ces tickets sont faits, voir la partie 9.**

Les mesures montrent que la cartouche a la place, mais que cinq limites écrites dans les outils seront touchées dès les premières missions. Dans cet ordre :

| Ticket | Quoi |
|---|---|
| #139 (T63) | Lever le plafond de 25 missions (il en faut 40). **Le prochain à faire.** |
| #140 (T64) | Sortir la table des textes de la banque 0. |
| #141 (T65) | Élargir les banques des textes, des titres et des scripts. |
| #142 (T66) | Fermer les trous de la sauvegarde et de la reprise. |
| #143 (T67) | Relire les lignes `PROVISOIRE`. |
| #137 | Une palette à lui pour le héros joué (suite de T49). |

Le contenu (écrans, textes, dessins dans `donnees/`) peut avancer à côté, avec la règle de budget par mission de `08-plan-jalon-2.md`, partie 8.3 B.

---

## 9. État au 18 novembre 2026, fin de matinée

### 9.1 Ce qui a été fusionné dans la matinée

| Ticket | Ce que ça apporte |
|---|---|
| #139 (T63) | Le plafond passe de 25 à 40 missions. La taille de la sauvegarde ne change pas. |
| #140 (T64) | La table des textes quitte la banque 0 (elle vit en banque 11). |
| #137 (suite de T49) | L'accessoire ne teinte plus que le héros joué. |
| #142 (T66) | La fin de mission garde la partie ; la reprise relit l'épisode, les missions finies et un rejeu en cours ; le temps de jeu compte ; l'ordre des missions d'un épisode est imposé. |
| #150 | Les derniers objets de la collection, choisis par l'auteur (autre session). |
| #149 | La lettre des parents, à la fin de l'aventure de Timothée (autre session). |
| #151 (T68) | Relire un dialogue : B remonte d'une boîte, A redescend (autre session). |
| #152 | Les banques 32 et 33 sont réservées à T65 (titres de mission et scripts, suite). |

Mesuré sur `main` après toutes ces fusions : **539 tests, 0 échec, 3 min 56 s** sur une machine à 2 cœurs ; `NUMEROS COHERENTS` ;
banque 0 : **3 111 octets libres** (seuil 2 048) ; 46 lignes `PROVISOIRE` dans `src/` (55 avant).

### 9.2 Les arbitrages pris par le chef de projet (à confirmer par l'auteur)

1. **`SAUVE_VERSION` passe de 2 à 3** (T63) : la place des niveaux de mission bouge dans le bloc. Une sauvegarde d'essai d'avant repart en partie neuve.
2. **La table des textes va en banque 11**, la première des textes, plutôt que dans une banque nouvelle (T64).
3. **Le héros joué reçoit, à chaque écran, des emplacements de palette que personne d'autre n'utilise** (#137). Mesuré : au plus 5 des 8 emplacements sont pris par écran.
4. **Deux des quatre octets de réserve du bloc d'un personnage servent au rejeu en cours** (`SVP_REJEU_MISSION`, `SVP_REJEU_EPISODE`). Il en reste 2. La version reste 3 (T66).
5. **Une mission hors de l'ordre de l'épisode est refusée sans bruit** : aucun texte, aucun reproche. Règle pour le contenu : un script ne propose une mission que quand c'est son tour.
6. **`src/prenom.asm` reste**, avec sa routine vide : la table des états, gelée, la cite.
7. **Le nom « T68 » a servi deux fois** : pour #137 (commit et captures `T68-avant-*`, `T68-apres-*`) et pour #151 (relire un dialogue). T68 désigne #151.

### 9.3 Deux sessions ont travaillé en même temps

Le 18 novembre, deux sessions ont pris les mêmes tickets (#149, #150, #151) sans le savoir. Le travail en double a été jeté, rien n'a été cassé.
La règle « une branche `ticket/...` poussée depuis moins d'une heure = on s'arrête » ne l'a pas vu : l'autre session poussait des branches
`contenu/...` et ne poussait qu'à la fin. **Règle proposée** : avant de prendre un ticket, poser un commentaire « pris » sur sa fiche GitHub,
et ne jamais prendre une fiche qui en porte un de moins de deux heures.

### 9.4 Ce qui n'est pas vérifié

- Toujours aucun essai hors de PyBoy.
- Le plafond de la collection est **255 objets**, pas 256 (mesuré à l'assemblage) : elle est pleine. Un objet de plus demande un ticket de moteur.
- Rien n'appelle encore la lettre des parents : le dernier épisode de Timothée n'existe pas.
- Éteindre pile entre le bilan d'un rejeu et son coffre : non testé.
- Le test `test_hasard_tire_sous_la_borne_et_ne_s_arrete_jamais` dépend du hasard avec 255 objets : il a échoué une fois (#156) et passe sur `main` aujourd'hui. À rendre sûr.
- `docs/v2/02`, partie 10, ne nomme pas encore les deux octets du rejeu.

### 9.5 La suite

| Ticket | Quoi |
|---|---|
| #141 (T65) | Élargir les banques des textes (11 à 20), des titres de mission (banque 32) et des scripts (banque 33). **Le prochain à faire** : c'est le dernier verrou avant d'écrire les missions. |
| #143 (T67) | Relire les 46 lignes `PROVISOIRE` ; corriger le commentaire de `src/choix.asm` sur `SVP_EPISODE_NUM` et celui de `donnees/collection/tenues.txt`. |
| à ouvrir | Une commande de script pour donner un objet (la lettre en a besoin). |
| à ouvrir | Rendre sûr le test de hasard de la collection. |
