# V2 - 01 - Synthèse et décisions

Ce document réunit les huit documents de `docs/v2/` écrits en parallèle. Il ne les réécrit pas : il y renvoie.
Il ne décide rien contre `00-cadre.md` ni contre `docs/README.md`, qui font foi.
« Décision proposée » = proposition de ce document, à valider par l'auteur.
Écrit le 17 novembre 2026. Tout est fictif : aucune personne réelle, aucun établissement réel, aucune donnée personnelle.
**Mis à jour le 17 novembre 2026 :** les décisions évidentes ont été appliquées aux documents de `docs/v2/`. Chaque écart porte un statut : **RÉGLÉ** (décision appliquée) ou **OUVERT** (il attend l'auteur ou une vérification). Les documents de la version 1 (`docs/*.md` hors `v2/`) n'ont pas été touchés.

---

## 1. Le jeu en une page

Saint-Aubin-sur-Vère est une commune inventée : un bourg, deux hameaux, une rivière, un lac, une forêt, et depuis la version 2 un collège, un service d'accompagnement, un quartier de maisons, un parc.

On y joue **quatre personnages**, chacun avec sa propre aventure. On choisit au début, on change quand on veut depuis le carnet, hors mission. On ne peut pas perdre : chaque mission se termine, et un coffre surprise s'ouvre.

| Personnage | Ce qu'on y fait | Son ton |
|---|---|---|
| **Le ou la gendarme** | La vie d'une brigade : patrouilles, accueil, contrôles, prévention, et une enquête sur quatre cambriolages. Reprend la version 1. | Calme, réaliste, sans violence |
| **L'élève de 6e** | Son année de 6e, de la visite en CM2 à la fête de fin d'année. Lire un emploi du temps, trouver sa salle, préparer son sac, savoir à qui parler. | Rassurant, concret, sans note ni chrono |
| **L'éducatrice spécialisée** | Son métier : accompagner huit enfants et adolescents, pour qu'ils fassent de plus en plus de choses seuls. Fil rouge : leur stand à la fête du village. | Chaleureux, souvent drôle |
| **Rouxy, le cocker** | Des sorties par la chatière : suivre des odeurs, rapporter des objets, creuser, se faufiler. Presque sans texte. | Tendre, l'aventure de détente |

**Ce qui les relie.**

1. **Une seule commune.** Les quatre marchent sur la même carte. Chacun ouvre ses propres lieux.
2. **On se croise.** Quand on joue l'un, on voit les trois autres vivre leur journée. Ils ne révèlent jamais rien de l'aventure de l'autre.
3. **Des moments vécus des deux côtés.** Rouxy pose une moufle sur un portail ; l'élève la retrouve le lendemain. Le gendarme écoute des jeunes au lavoir ; l'éducatrice les y a préparés. Chaque côté se joue seul et ne bloque jamais l'autre.
4. **Une collection commune.** Les coffres des quatre remplissent le même carnet.
5. **Une seule sauvegarde**, avec un bloc commun et un bloc par personnage.
6. **La fête du village**, à la fin, où les quatre sont sur la place en même temps.

Le jeu ne dit jamais qui est de la famille de qui, ni à qui appartient Rouxy (`00-cadre.md`). Les quatre se connaissent et se saluent, c'est tout.

Console : Game Boy Color, assembleur, vue de dessus, écrans fixes, dialogues de 3 lignes de 18 caractères. Aucune violence, tout public.

---

## 2. Les chiffres réunis

### 2.1 Le jeu complet, tel que les documents le visent

| Aventure | Épisodes | Missions | Missions libres | Écrans qui lui sont propres | Objets de collection |
|---|---|---|---|---|---|
| Élève (`20`) | 23 | 58 | 10 scènes d'imprévus rejouables | 40 (collège 34, quartier 2, maisons 4) | 73 |
| Gendarme (`21`) | 21 | 47 | 6 | 0 (reprend les 56 écrans de la version 1) | 48 (chiffré dans `21`, 6.1) |
| Éducatrice (`22`) | 18 | 48 | 4 | 8 (Service 6, maisons E et F 2) | 54 |
| Rouxy (`23`) | 12 | 39 | 4 mini-jeux | 11 (parc 2, rive 3, arrière-cours 3, maison et cachette 3) | 44 |
| **Total** | **74** | **192** | **24** | **117 écrans en tout** (60 ext., 57 int., `04`, avec la cachette et la berge de Rouxy) | **219** (hors badges d'épisode des trois autres) |

Durée : 4 à 6 heures par aventure, soit 16 à 24 heures en tout. C'est cohérent avec le cadre.

### 2.2 La version du 15 décembre 2026, telle que chaque document la propose

| Aventure | Épisodes | Missions | Écrans demandés | Tickets moteur | Tickets contenu |
|---|---|---|---|---|---|
| Élève (`20`, partie 13) | 1 à 6 | 16 | 14 (COL-01, 02, 03, A0H, A0E, A1H, A1O, VS, A04, A11, A12, SELF, WC, 1 chambre) | 9 | 18 |
| Gendarme (`21`, partie 7) | 1 et 2 | 6 | 9 (6 ext., 3 int.), dont le lac et la maison Fournier | 0 (plus le reste du jalon 2) | ~6 |
| Éducatrice (`22`, partie 10) | 1 à 3 | 9 | 6 (Service 5 + place de la Mairie) | 6 | 9 |
| Rouxy (`23`, partie 10) | 1 à 3 | 9 | 10 (le bourg) + maison + cachette | 9 | 9 |
| **Total proposé** | **14** | **40** | **~41** (`04` en prévoit 38, plancher ~30) | **24** | **~42** |

À quoi s'ajoutent, pour tout le monde :

| Chantier | Tickets |
|---|---|
| Fin du jalon 1 (moteur de base) | 8 restants sur 23 |
| Systèmes communs (`02`, partie 11) : sauvegarde, drapeaux, titre, changement de personnage, épisodes, coffres, collection, carnet | ~25 |
| Reste du jalon 2 de la version 1 (bourg complet, carnet Indices et Carte, fin d'épisode) | ~7 |
| **Total du 15 décembre** | **~106 tickets** |

Dessins : environ **300 tuiles de décor** (4 jeux de tuiles neufs), plus le héros et ses 2 dessins pour chacun des 3 humains, 26 images pour Rouxy, et environ 45 personnages secondaires.

### 2.3 Est-ce tenable ?

**En nombre de tickets : oui, largement.** 106 tickets en 28 jours, à environ 15 tickets de moteur par jour avec des agents en parallèle, et un contenu plus rapide que le moteur. Le compte passe sans difficulté.

**En réalité : non, pas tel quel.** Trois choses ne vont pas à la vitesse des agents.

| Ce qui bloque | Pourquoi | Combien |
|---|---|---|
| **Les maquettes à valider** | Un ticket `[M]` attend l'accord de l'auteur avant d'être codé. L'auteur est une seule personne, souvent sur son téléphone. | ~8 dans la fin du jalon 1, ~20 dans les systèmes communs, ~10 dans les aventures : **près de 40 validations en 28 jours** |
| **La chaîne de dépendances** | Un seul ticket à la fois sur le code (`08`, règle 5). Le jalon 1 puis la sauvegarde puis les drapeaux puis le héros variable doivent se suivre dans l'ordre : rien ne peut commencer avant. | une chaîne d'environ **30 tickets strictement en file** |
| **Les dessins** | 300 tuiles, 4 jeux de tuiles, 50 personnages. Le moteur de dessin par zone (T05) existe, mais la palette d'accent par écran manque encore (`04`, question 8). | **non mesuré**, et jamais mesuré jusqu'ici |

**Décision proposée : réduire la cible du 15 décembre.**

| Aventure | Proposé par son document | Cible recommandée | Ce qu'on garde |
|---|---|---|---|
| Élève | épisodes 1 à 6 (16 missions) | **épisodes 1 à 6** | priorité du cadre, et seule aventure avec une date réelle |
| Gendarme | épisodes 1 et 2 (6 missions) | **épisode 1 seul** (3 missions) | supprime le lac et la maison Fournier, 3 écrans de moins |
| Éducatrice | épisodes 1 à 3 (9 missions) | **épisodes 1 et 2** (6 missions) | aucun écran hors du Service |
| Rouxy | épisodes 1 à 3 (9 missions) | **épisodes 1 et 2** (6 missions) | la cachette passe dans l'épisode 2 |
| **Total** | 14 épisodes, 40 missions, 41 écrans | **11 épisodes, 31 missions, ~32 écrans** | quatre vrais débuts, quatre vraies fins |

Les quatre documents prévoient déjà exactement ces replis. Aucune décision nouvelle n'est nécessaire.

**Si le retard se confirme à la fin du jalon 1**, on coupe dans cet ordre : le mini-jeu « muret » de Rouxy, les accessoires (chantier L), la page Collection (chantier J, réduite à une page), l'épisode 2 de l'éducatrice. On ne coupe jamais : la sauvegarde, le changement de personnage, les coffres, le mode « Rejouer » de l'élève.

---

## 3. Les écarts entre documents, et la décision proposée

### 3.0 Bilan des 26 écarts

| Écart | Statut | En une ligne |
|---|---|---|
| 3.1 Date de la fête | RÉGLÉ | Septembre, partout |
| 3.2 Format de sauvegarde | RÉGLÉ | Bloc de 158 octets, 1 488 octets pour deux copies (18 %) |
| 3.3 Badges de collection | RÉGLÉ, à mesurer | Un badge par épisode, 80 cases, plafond 256. La somme des quatre aventures peut dépasser 256 : à mesurer |
| 3.4 Lieux du collège pour l'éducatrice | RÉGLÉ | Bâtiment A du bas, CDI, self, gymnase, plateau, sur rendez-vous |
| 3.5 Trois doublons de noms | RÉGLÉ en version 2 | Hélène Lacroix, Samia, Mme Lemoine. Version 1 : ancien nom gardé, à corriger plus tard |
| 3.6 Titre du jeu | OUVERT | Choix de l'auteur |
| 3.7 n° 1 État du jalon 1 | OUVERT | Dépôt non vérifié |
| 3.7 n° 2 Où se garde la partie | RÉGLÉ | Automatique et manuelle ; lieux = points de retour |
| 3.7 n° 3 Appréciation | RÉGLÉ | Paroles seulement (gendarme, éducatrice), aucune (élève, Rouxy) |
| 3.7 n° 4 Personnages par écran | RÉGLÉ | Le héros est compris dans les 4 |
| 3.7 n° 5 Jour de la semaine | RÉGLÉ | L'épisode l'impose |
| 3.7 n° 6 Calendriers | RÉGLÉ | Chaque aventure garde le sien |
| 3.7 n° 7 Écrans de Rouxy | RÉGLÉ | Maison, panier, cachette ajoutés à `04` |
| 3.7 n° 8 Passage de la berge | RÉGLÉ | BRG-01, mise à jour 3 |
| 3.7 n° 9 BOURG-08 | RÉGLÉ | Reste dans le lot de décembre |
| 3.7 n° 10 Lot 1 du gendarme | OUVERT | Dépend du contenu du 15 décembre |
| 3.7 n° 11 Cible de 37 écrans | OUVERT | Même dépendance (38 écrans, plancher ~30) |
| 3.7 n° 12 Chambres de décembre | RÉGLÉ | Un écran par maison utilisée |
| 3.7 n° 13 Mini-jeux | RÉGLÉ | Une liste de 13 |
| 3.7 n° 14 Pioches de coffres | RÉGLÉ | Gendarme 48, éducatrice 54 |
| 3.7 n° 15 Pictogrammes | OUVERT | Attend le document de direction artistique v2 |
| 3.7 n° 16 Cartouche | RÉGLÉ | 1 Mo dans les documents v2 ; `07` et `README` à suivre |
| 3.7 n° 17 Palette d'accent | RÉGLÉ | Par écran ; ticket de l'outil à créer |
| 3.7 n° 18 Sourire du jeune | RÉGLÉ | Formule de `22` |
| 3.7 n° 19 Noms de lieux | RÉGLÉ | « Service de la Vère », collège sans nom ; homonymie à vérifier |
| 3.7 n° 20 Maisons de départ | OUVERT | Choix de l'auteur |

**20 réglés, 6 ouverts.** Les détails sont donnés sous chaque écart.

### 3.1 La date de la fête du village

**Ce que disent les documents.** `21` partie 2, épisode 21 : octobre. `22` partie 6 et partie 5, épisode 18 : septembre. `23` épisode 12 : septembre. `20` partie 5 attend la décision (épisode 10 si septembre, épisode 13 si octobre). Les trois documents signalent l'écart eux-mêmes.

**Décision proposée : septembre.** Deux documents sur trois, et c'est la saison qui ferme le fil rouge de l'éducatrice (les graines d'octobre deviennent la soupe) et celui de Rouxy (l'odeur violette). L'aventure du gendarme dure 13 mois : son épisode 21 « Un an déjà » tombe en septembre de la deuxième année, ce qui marche aussi bien.

**Ce que cela oblige à changer.** `21` partie 2 (période de l'épisode 21), partie 4 (croisement n° 10), question 10. `20` partie 5 : la petite scène va dans l'épisode 10. Les palettes d'été restent celles de la fête.

**Statut : RÉGLÉ.** Septembre pour les quatre aventures. Corrigés : `21` (épisodes 19 à 21 en septembre, tableau de présence, croisement 10, question 10 ; l'épisode 20 passe aussi en septembre pour garder l'ordre), `20` (petite scène dans l'épisode 10), `22`, `23`, `02` (« fête du village (septembre) »).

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

### 3.6 Le titre « Brigade » ne convient plus

**Ce que disent les documents.** `docs/README.md` : titre de travail « Brigade », en-tête de cartouche `BRIGADE`, fichier `gendarme.gbc` « tant que le titre n'est pas choisi ». `02` question 2 dit que ce titre ne convient plus à quatre personnages.

**Décision proposée : « SAINT-AUBIN ».** Onze caractères, soit exactement la place de l'en-tête de cartouche. Le lieu est le seul point commun des quatre aventures, et il est fictif. Le nom du personnage ne peut plus servir de titre.

**Ce que cela oblige à changer.** L'en-tête de la cartouche (`$0134`), l'écran titre (chantier C des systèmes communs : à faire pendant que cet écran est codé, pas après), la première ligne de `docs/README.md`. Le fichier peut garder le nom `gendarme.gbc` jusqu'à la fin du jalon 1, pour ne pas casser les tests et le `Makefile` en cours de route ; on le renomme au même moment que l'en-tête.

**Statut : OUVERT.** Choix de goût de l'auteur : aucune modification. Les chiffres « 11 caractères » et la liste des endroits à changer restent valables.

### 3.7 Les autres écarts trouvés en lisant

| N° | L'écart | Ce que disent les documents | Décision proposée | Ce que cela oblige à changer | Statut |
|---|---|---|---|---|---|
| 1 | **État réel du jalon 1** | `docs/reprise-jalon-1.md` (17 nov.) : 5 tickets fusionnés, T06 à refaire. La consigne de ce travail parle de 15 tickets sur 23. | Faire foi au dépôt. `reprise-jalon-1.md` est le seul état de référence et doit être remis à jour après chaque fusion. **Je n'ai pas pu vérifier le dépôt d'ici.** | `reprise-jalon-1.md`, et le compte de la partie 2.2 ci-dessus | **OUVERT.** Le dépôt n'a pas pu être vérifié (aucune modification). |
| 2 | **Où se garde la partie** | `02` partie 8 : depuis la page 6 du carnet, hors mission. `README` : au bureau de la brigade et en fin de mission. `04` partie 4 donne un lieu de sauvegarde par personnage (bureau, chambre, bureau, panier). | Les trois cohabitent : sauvegarde **automatique** au carton d'épisode, à chaque coffre et en fin de mission ; sauvegarde **à la main** depuis le carnet, hors mission. Les lieux de `04` deviennent seulement des **points de retour**. | `04` partie 4 (renommer la colonne), la ligne du `README`, `02` question 8 répondue | **RÉGLÉ** : `02` (parties 8 et 12, question 8) et `04` (colonne « Point de retour »). La ligne du `README` (hors `docs/v2/`) reste à aligner. |
| 3 | **L'appréciation à trois niveaux** | `README` : pour tout le monde. `02` partie 6.5 : aucune pour l'élève, peut-être aucune pour Rouxy. `21` question 2 : gardée pour le gendarme. `22` partie 4.1 : trois niveaux à elle (« Presque tout seul ! »). | Appréciation **en paroles seulement** pour le gendarme et l'éducatrice ; **aucune** pour l'élève et Rouxy. Elle n'a jamais d'effet sur ce que contient un coffre. Les 2 bits par mission restent dans la sauvegarde pour tous (valeur 0 = pas d'appréciation). | La ligne du `README`, `21` question 2 et `23` question 5 répondues | **RÉGLÉ** : `02` (6.5, question 6), `21` (question 2), `23` (question 5). Le `README` reste à aligner. |
| 4 | **Combien de personnages par écran** | `README` : 4 au plus, plus 1 véhicule. `02` partie 4.1 : un seul autre héros, « compté dans les 4 ». `04` question 13 demande si le héros est compris. `22` partie 9 : « l'éducatrice et trois jeunes font déjà 4 ». `21` partie 8, point 3 : les autres jouables comptent dans les 4. | **Le héros est compris dans les 4.** Donc : le héros, plus trois autres, dont au plus un autre personnage jouable. La foule est dans le décor. | `04` question 13 fermée, `README` précisé | **RÉGLÉ** : `02` (4.1) et `04` (question 13). Le `README` reste à préciser. |
| 5 | **Qui décide du jour de la semaine** | `02` partie 9 : un compteur commun, qui avance en fin d'épisode et au repos. `04` partie 7 : « jour de la semaine : déclaré par l'épisode ». | L'épisode impose le jour pendant qu'il se joue. Le compteur commun n'avance qu'en promenade libre. | `02` partie 9 et `04` partie 7, tous deux précisés ; `02` question 10 répondue | **RÉGLÉ** : `02` (9.2, question 10) et `04` (partie 7). |
| 6 | **Les calendriers ne coïncident pas** | `21` : 13 mois (septembre à octobre de l'année suivante). `20` : 10 mois (juin à juin). `22` : septembre à septembre. `23` : septembre à septembre. `21` question 3 pose la question. | Chaque aventure garde son calendrier. Seuls les **événements communs** sont datés pour tous : la fête du village en septembre, la rentrée en septembre. Changer de personnage peut faire passer d'une saison à l'autre : c'est déjà prévu (`02` partie 9). | `21` question 3 répondue | **RÉGLÉ** : `21` (question 3) et `23` (question 6). |
| 7 | **Les écrans de Rouxy manquent sur la carte** | `23` parties 2.7, 6 et 9 : la maison (dedans et jardin), le panier, **la cachette** (« un écran à part »). `04` ne liste aucun de ces écrans et donne seulement « son panier, dans sa maison de départ ». | La maison de Rouxy est l'une des maisons A à D (une lettre dans les données, comme le dit le cadre). **La cachette devient un écran hors grille**, atteint par un passage bas depuis BOURG-08. | `04` partie 2.4 et les totaux (+1 écran hors grille), partie 3 | **RÉGLÉ** : `04` (2.3, 2.4, partie 3, totaux : cachette ARC-04). Une nuance : la maison de Rouxy est A, B ou C et non A à D, car D n'a pas de jardin donc pas de chatière. |
| 8 | **Le passage du bourg au moulin par la berge** | `23` épisode 12 et question 12 : Rouxy longe la berge jusqu'au vieux moulin. Ce passage n'existe ni sur la carte de la version 1 ni dans la grille de `04`. | Une suite de passages bas le long de la Vère, ajoutée à la **mise à jour 3** de Rouxy, pas avant. Rien à faire pour décembre. | `04` partie 2.4 et la grille, au moment de la mise à jour 3 | **RÉGLÉ** : `04` 2.4 (écran BRG-01, hors grille, mise à jour 3) et `23` (question 12). Rien pour décembre. |
| 9 | **BOURG-08 est à la fois nécessaire et sacrifiable** | `04` partie 3 : si le temps manque, on retire « BOURG-05 et BOURG-08 ». Or `23` épisode 3 y place la cachette et la première bouffée d'odeur violette, dans le lot de décembre. | BOURG-08 reste dans le lot de décembre. La liste des coupes devient : l'arrière-cour, le jardin du Service, une maison, le CDI, BOURG-05. | `04` partie 3, la liste des coupes | **RÉGLÉ** : `04` partie 3 (BOURG-08 reste, nouvelle liste des coupes). |
| 10 | **Le lot 1 du gendarme demande des écrans non prévus** | `21` partie 7 demande le lac (L1) et la maison Fournier. `04` partie 3 prévoit **0 écran** de lac et de lotissement pour décembre. | Lot 1 du gendarme = **épisode 1 seul** (c'est son propre repli). Le lac attend janvier. | `21` question 9 répondue | **OUVERT.** Dépend du contenu de la version du 15 décembre (choix de l'auteur). |
| 11 | **La cible de 37 écrans est déjà dépassée** | `04` partie 3 : 37 écrans en décembre, plancher 28. La somme des quatre lots proposés en demande environ 41. | Avec les replis de la partie 2.3, on retombe à environ 32 écrans : entre le plancher et la cible. | `04` question 4 répondue | **OUVERT.** Même dépendance. `04` annonce maintenant 38 écrans (cachette ajoutée) et un plancher d'environ 30. |
| 12 | **Les chambres de décembre** | `04` partie 3 : « une pièce pour A, B et C ». `20` : le héros part de **sa chambre**. `23` : Rouxy part de **son panier**. | En décembre, chaque maison utilisée n'a qu'**un** écran : pour l'élève c'est la chambre, pour Rouxy la pièce où est le panier. La pièce de vie attend. | `04` partie 3 | **RÉGLÉ** : `04` partie 3 (un seul écran par maison utilisée). |
| 13 | **La liste des mini-jeux n'est pas la même partout** | `02` partie 9.1 : 8 mini-jeux, dont « La piste du jour (Rouxy) ». `23` partie 7 : 4 mini-jeux de Rouxy, tous autres (balle, creuser, muret, canards). `20` partie 4.6 ajoute « la respiration ». `22` ajoute « assembler » et le jeu de l'oie de Noé. | Une seule liste : les 7 mini-jeux communs de `02` (sans « la piste du jour »), les 4 de Rouxy, la respiration, le jeu de l'oie, soit **13**. Les deux premiers à coder restent « Mon sac » et « le muret ». | `02` partie 9.1 et question 14, chantier N (de 9 à 14 tickets : 1 cadre commun + 13 mini-jeux) | **RÉGLÉ** : `02` (9.1 : 13 mini-jeux, chantier N à 14 tickets, question 14). |
| 14 | **Les pioches de coffres sont trop justes** | `02` partie 6.4 : chaque pioche doit compter au moins autant d'objets que de missions. `22` : 48 objets pour 48 missions, dont 18 réservés aux coffres d'épisode. Le gendarme : 47 missions et aucune pioche chiffrée. | Écrire la pioche du gendarme (48 objets proposés, partie 3.3), et porter celle de l'éducatrice à 54. L'outil vérifie le compte. | `21` (nouvelle partie), `22` partie 8 | **RÉGLÉ** : pioche du gendarme écrite (`21` 6.1, 48 objets), éducatrice portée à 54 (`22` partie 8). |
| 15 | **Les pictogrammes sont comptés trois fois** | `20` : 30 pictogrammes. `23` : 30. `22` : « une quinzaine, à partager avec ceux de l'élève ». Plusieurs sont les mêmes (main, cœur, flèche, maison, cartable). | Une **seule planche commune** de pictogrammes, tenue dans un fichier unique, chargée une fois. Estimation après fusion : environ 55, non 75. | Un document de direction artistique v2 (voir partie 7) | **OUVERT.** La planche unique demande le document de direction artistique v2, qui n'existe pas encore (7.1). |
| 16 | **Le nombre d'écrans contre le budget mémoire** | `README` : la technique raisonne sur 80 écrans, le level design sur 56. `04` : 117 écrans (115 avant l'ajout de la cachette et de la berge), environ 49 Ko. `02` : le texte et les dessins dépasseront 512 Ko. | **Passer la cartouche à 1 Mo maintenant.** Aucun changement de code : un seul octet d'en-tête (`$0148 = $05`) et une option de l'assembleur. | `07` partie 7, `README`, un ticket petit | **RÉGLÉ** : `04` (partie 3) et `02` (partie 11). `07` et le `README` (hors `docs/v2/`) restent à mettre à jour ; l'octet d'en-tête `$0148 = $05` est à poser par un ticket. |
| 17 | **La palette d'accent par écran** | `04` partie 8 : une couleur par bâtiment, mais l'outil n'autorise qu'une palette d'accent par zone. `04` question 8. | Faire évoluer l'outil de dessin : une palette d'accent **par écran**. C'est un ticket moyen, et il est nécessaire au collège de décembre. | `tools/dessins.py`, `04` question 8 répondue | **RÉGLÉ** : `04` (partie 8, question 8). Le ticket de l'outil de dessin reste à créer. |
| 18 | **Le sourire du jeune au lac** | `23` croisement 8 : « le jeune sourit pour la première fois ». `22` propose à la place : « lance la balle, puis invite les autres » (pas de pitié). | La formule de `22`. Elle respecte son garde-fou 11. | `23` partie 5, croisement 8 | **RÉGLÉ** : `23` (croisement 8) et `22`. |
| 19 | **Les noms de lieux ne sont pas choisis** | `04` question 1 : nom du collège et du Service. `22` propose « Service de la Vère » et « la Maison bleue ». `20` question 14 : le collège reste « le collège ». | Accepter la proposition de `22`. Pour le collège : **ne pas lui donner de nom dans les textes**. `20` partie 8 interdit déjà de nommer un lieu dans un dialogue, et le nom vit dans `textes.txt`. L'écart disparaît tout seul. | `04` question 1 répondue | **RÉGLÉ** : `04` (question 1) et `22` (question 2). La vérification d'homonymie reste à faire (7.3). |
| 20 | **Les maisons de départ** | `04` question 3, `20` question 5, `23` question 2 : personne ne décide, et le choix touche aux liens entre les quatre. | Par défaut, et sans rien dire des liens : élève = **maison B** (lotissement, il prend le car, ce qui sert deux croisements avec le gendarme), Rouxy = **maison C** (jardin et haie trouée, donc chatière et passage bas), éducatrice = **maison D** (appartement au-dessus d'un commerce, sans jardin). | `04` partie 2.3, `20` partie 2, `23` partie 3 | **OUVERT.** Choix de l'auteur, qui touche aux liens entre les personnages. Défaut proposé inchangé : B, D, C. |

---

## 4. Les questions à l'auteur

Treize questions restent. Les sept questions déjà réglées (format de sauvegarde, cartouche, noms, palette par écran, badges, accès de l'éducatrice, date de la fête) ont été retirées : voir la partie 3.

### 4.1 Celles qui bloquent la fabrication tout de suite (4)

| N° | La question | Venue de | Ma recommandation |
|---|---|---|---|
| 1 | Le titre, et le nom dans l'en-tête de la cartouche ? | `02` q. 2 | **« SAINT-AUBIN »**, 11 caractères, posé en même temps que l'écran titre |
| 2 | Que contient la version du 15 décembre ? | `02` q. 1, `20` q. 2, `21` q. 9 | **Élève 1 à 6, gendarme 1, éducatrice 1 et 2, Rouxy 1 et 2** : 11 épisodes, 31 missions, ~32 écrans |
| 3 | Quelle maison de départ pour l'élève, l'éducatrice et Rouxy ? | `04` q. 3, `20` q. 5, `23` q. 2 | **B, D, C.** Cela ne dit rien des liens entre eux |
| 4 | Deux dessins par humain (six planches) ou un seul pour commencer ? | `02` q. 13 | **Deux pour l'élève**, **un seul** pour le gendarme et l'éducatrice jusqu'en janvier |

### 4.2 Celles qui peuvent attendre le premier essai du jeu (4)

| N° | La question | Venue de | Ma recommandation |
|---|---|---|---|
| 5 | Les jetons : on garde cette petite monnaie commune ? | `02` q. 4 | **On garde**, mais le marché et l'échange attendent après décembre |
| 6 | La collection est-elle commune aux quatre, ou une par personnage ? | `02` q. 5 | **Commune.** À vérifier en jouant |
| 7 | Les autres héros suivent une table de présence, et non l'endroit où on les a laissés : acceptable ? | `02` q. 9 | **Oui.** Plus simple, jamais bloquant |
| 8 | L'épisode 18 de l'élève (Kévin) et la mission 39 de l'éducatrice (« Le compte n'y est pas ») : on garde, on adoucit, on retire ? | `20` q. 7, `22` q. 1 | **Décider après avoir joué le premier lot.** Une version douce est écrite d'avance |

### 4.3 Celles qui sont de goût (5)

| N° | La question | Venue de | Ma recommandation |
|---|---|---|---|
| 9 | Les flèches au sol vers le prochain cours : allumées d'office tout le premier lot, puis au choix ? | `20` q. 10, `04` q. 10 | **Oui**, avec l'option dans les réglages |
| 10 | Rouxy va-t-il jusqu'à zéro texte, ou les humains gardent-ils une phrase courte ? | `23` q. 4 | **Une phrase courte**, qu'on peut ne jamais lire |
| 11 | Le fil rouge de Rouxy mène à une loutre amie, ou à un trésor à déterrer ? | `23` q. 3 | **La loutre** |
| 12 | Le fil rouge de l'éducatrice : un stand à la fête, ou un spectacle ? | `22` q. 7 | **Le stand** |
| 13 | Huit jeunes accompagnés, de 7 à 16 ans, ou cinq pour alléger les dessins ? | `22` q. 3 et 4 | **Cinq pour décembre**, les huit ensuite |

**Deux demandes qui ne sont pas des questions de jeu** : une relecture par un professeur principal de 6e ou un CPE (`20`), et une relecture par une éducatrice ou un éducateur en exercice (`22`). Elles sont nécessaires **avant** d'écrire les dialogues. À lancer dès maintenant.

---

## 5. L'ordre de fabrication proposé

### 5.1 Ce qui ne peut pas se faire en parallèle

| La chaîne | Pourquoi |
|---|---|
| Jalon 1 (T06 à T23) → chantier A (sauvegarde) → chantier B (drapeaux) → tout le reste | Un seul ticket à la fois sur le code (`08`, règle 5). Rien ne se branche sur une sauvegarde qui n'existe pas |
| Chantier E (héros variable, type de case `bas`) → contenu de Rouxy | Rouxy ne peut pas se faufiler avant que la collision connaisse `bas` |
| Chantiers C et D (titre, changement de personnage) → tout essai à quatre personnages | Sans eux, on ne peut même pas choisir Rouxy |
| Écrans du collège (faits pour l'élève) → lot 2 de l'éducatrice, lot 3 du gendarme | Ils y jouent tous les trois |
| Les quatre aventures présentes → la fête du village | C'est le seul moment où les quatre sont ensemble |
| Les maquettes `[M]` → leur code | Elles attendent l'auteur, une par une |

### 5.2 Ce qui peut se faire en parallèle

- **Les dessins** : tuiles, personnages, pictogrammes. Rien n'attend le moteur, sauf la palette d'accent par écran.
- **Les textes** : les dialogues de tous les épisodes du lot 1 peuvent s'écrire aujourd'hui, l'outil de comptage des caractères existe (T15).
- **Les six fichiers du collège** (`04` partie 9) : du texte, à remplir tout de suite.
- **Le contenu des quatre aventures** entre lui : un agent par épisode, chacun dans son fichier.
- **Les chantiers des aventures** une fois A, B, E et G faits : l'agenda de l'élève, la truffe de Rouxy, l'aide de l'éducatrice touchent des modules différents.

### 5.3 Les lots jusqu'au 15 décembre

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
| janvier 2027 | lot 2 : épisodes 7 à 10 (foule, calme, EPS, photo, évaluations) + gymnase et vestiaires | Éducatrice lot 2 (épisodes 4 à 6, utilise le collège) · Rouxy mise à jour 1 · Gendarme lot 2 (épisodes 3 à 6) |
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
13. Pas de « monsieur » ni de « madame » selon le héros (règle du dépôt). Les adultes du collège, eux, sont bien appelés « Madame » ou « Monsieur ».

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
24. Le jeu ne dit rien des liens de famille entre les quatre personnages, ni à qui appartient Rouxy.
25. Aucun numéro de salle, aucune heure, aucun nom de bâtiment dans un dialogue. Ils n'apparaissent que dans l'agenda, sur les plaques, sur le plan et sur le panneau, qui sont fabriqués depuis les données.
26. Les prénoms et noms utilisables sont ceux des documents, et eux seuls.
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

Les quatre questions de la partie 4.1. Sans elles, deux choses ne peuvent pas commencer : l'écran titre (question 1) et le lot du 15 décembre (question 2). Le format de sauvegarde et les noms des textes du lot 1 ne bloquent plus.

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
| Que « Service de la Vère », « Maison bleue » et le nom du collège ne désignent aucun lieu réel | `04` question 1 |
| Que le gymnase est bien prêté au club hors des cours (`04`, partie 4) | `04`, `22` |
| Les 256 drapeaux propres de l'élève (58 missions et 10 imprévus rejouables) | `02` partie 10 |
| Que la somme des collections (quatre aventures, badges compris) tient dans 256 objets | `01` 3.3 |
| Les documents hors `docs/v2/` à aligner : `README` (appréciation, 4 personnages, sauvegarde, titre, cartouche), `07`, et le nom de la gendarme dans `02`, `03`, `04`, `05`, `08` de la version 1 | `01` 3.5 et 3.7 |
