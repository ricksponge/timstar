# V2 - 09 - Mesures du jalon 2

Ticket T59. Mesuré le 18 novembre 2026 sur `main` (commit `930535e`, après T42), puis sur 50 versions reconstruites
de l'historique. Même méthode que `docs/10-mesures-jalon-1.md` : les chiffres de place viennent du fichier
`build/gendarme.map` (celui de `rgblink`), rien n'est estimé dans les tableaux « mesuré ». Pour les refaire :
`make clean && make`, puis `python3 -I tools/budget.py`.

Le résumé en dix lignes :

1. **La cartouche est à 6 % de remplie** : 63 464 octets sur 1 048 576. La place totale ne menace rien pour le 15 décembre, même si chaque mission pèse comme « Le doudou perdu ».
2. **La banque 0 a 3 836 octets libres** (seuil d'alarme : 2 048). Le moteur y a pris en moyenne **175 octets par ticket**, deux fois moins que prévu (400). Mais les tables du contenu y vivent aussi, et elles ne tiennent pas (voir le point 7).
3. **Mémoire vive : 515 octets libres sur 4 096** (3 581 pris). Elle a grossi de 1 183 octets depuis le jalon 1.
4. **Sauvegarde : 744 octets par copie, 1 488 pour les deux**, soit 1 768 octets de la mémoire de la cartouche sur 8 192 (22 %). Elle est à l'aise.
5. **Mémoire vidéo, banque 1 : 256 tuiles sur 256. Elle est pleine.** La police a 4 cases libres.
6. **505 tests, 0 échec, 151 secondes** (2 min 31) sur la machine presque au repos. Le jalon 1 en avait 343 pour environ 2 minutes (repère de CLAUDE.md).
7. **Trois murs pour décembre, mesurés dans le code** : les tables de contenu en banque 0 (3 octets par texte : environ 4,2 Ko pour 40 missions, contre 1,8 Ko de marge) ; le plafond de **25 numéros de mission** (il en faut 40) ; **95 drapeaux propres nommables par personnage** (l'élève a 16 missions en décembre, 58 au jeu complet).
8. **Tickets : 34 prévus, 33 fusionnés + celui-ci, 5 ajoutés en route** (T34 reprend un numéro supprimé, T60, T61, T62, C109), et 1 ouvert (#137).
9. **38 lignes `PROVISOIRE` restent dans 13 fichiers** (55 au bilan ; T66 a fermé les quatre trous du moteur, T67 a relu le reste). Trois trous vrais restent : le coffre doré de fin d'épisode n'est jamais ouvert, « Effacer » touche aux drapeaux des autres personnages, et les points de départ et de retour sont tous devant la brigade.
10. Le plan pour décembre tient **si cinq petits tickets de moteur passent avant les aventures** (section 8 du plan : `docs/v2/08-plan-jalon-2.md`).

---

## 1. La place en banque 0 (mesuré)

| Mesuré | Fin du jalon 1 (T23) | Aujourd'hui | Écart |
|---|---:|---:|---:|
| Banque 0 utilisée | 9 474 | 12 548 | +3 074 |
| **Banque 0 libre** | **6 910** | **3 836** | −3 074 |
| Marge avant l'alarme (seuil 2 048, `test_budget_banque0`) | 4 862 | **1 788** | −3 074 |

### Évolution, ticket par ticket (mesuré : chaque version reconstruite avec `git archive` puis `make` : 50 versions, de T21 à T42, toutes assemblées)

| Après le ticket | Banque 0 utilisée | Écart |
|---|---:|---:|
| T23 (fin du jalon 1) | 9 474 | |
| T25 (réservations) | 9 614 | +140 |
| T27 (sauvegarde par blocs) | 10 019 | +196 |
| T56 (puce sonore) | 10 263 | +244 |
| T30 (héros variable) | 11 675 | **+843** |
| T45 (scène du coffre) | 11 980 | +305 |
| T57 (musique) | 12 864 | +517 |
| T50 (autres héros en ville) | 14 335 | **+1 033** (il restait **2 049** octets libres : un de marge) |
| T62 (grand nettoyage) | 12 239 | **−2 096** |
| T43 (pages 1 et 2 du carnet) | 12 156 | −252 |
| T42 (page « Épisodes ») | 12 548 | +134 |

Sur les 31 versions du jalon 2 où la banque 0 a grossi : **5 422 octets au total, soit 175 octets par ticket
en moyenne, et 112 au milieu** (la moitié des tickets prennent moins de 112 octets). Le jalon 1 en prenait 400. La
différence : le jalon 2 range le corps de chaque chantier dans sa banque (`BANQUE_CARNET`, `BANQUE_COFFRES`...) et ne
laisse en banque 0 que la routine d'entrée. Deux tickets seulement ont fait un grand bond (T30 et T50), et T62 a dû
rattraper T50.

**Ce qui reste en banque 0** (mesuré, plus gros morceaux) : `TablesMoteur` 1 882 (palettes et listes de morceaux),
`DessinsPersos` 1 105 (poses), `DialogueTextes` 924, `Video` 820 (file vidéo), `Carnet` 638, `Ecran` 679,
`TableEcrans` 342, `TableMissions` 225, `TableTextes` 216 (3 octets par texte).

---

## 2. Toute la cartouche (mesuré)

**63 464 octets utilisés sur 1 048 576 (6,05 %).** 20 banques sur 64 contiennent quelque chose (la banque 63 n'a qu'un octet :
elle fait la taille du fichier). 44 banques sont vides.

### Par type (`python3 -I tools/budget.py`)

| Type | Octets | Dont en banque 0 | Fin du jalon 1 |
|---|---:|---:|---:|
| Code du moteur | 8 861 | 5 394 | 8 147 |
| Modules du jalon 2 (titre, choix, épisodes, carnet, coffres, collection, saisons, voyage, mini-jeux, son...) | 30 583 | 2 655 | 0 |
| Données d'écran | 2 750 | 342 | 2 750 |
| Tuiles (police, personnages, zones) | 9 376 | 0 | 6 896 |
| Tables du décor et des personnages | 3 716 | 3 716 | 1 701 |
| Textes | 7 412 | 216 | 7 256 |
| Scripts et table des missions | 766 | 225 | 766 |
| **Total** | **63 464** | **12 548** | 27 516 |

### Par banque

| Banque | Utilisé | Libre | Contenu |
|---:|---:|---:|---|
| 0 | 12 548 | **3 836** | moteur, tables, entrées des modules |
| 1 | 1 803 | 14 581 | fin de mission, **titres et notes des missions** |
| 2 | 3 268 | 13 116 | titre, choix du personnage |
| 3 | 5 568 | 10 816 | police, tuiles des personnages |
| 4 | 3 808 | 12 576 | tuiles des zones (bourg, intérieur, coffre) |
| 6 | 2 408 | 13 976 | les 6 écrans |
| 9 | 541 | 15 843 | les scripts (**une seule banque**) |
| 10 | 3 669 | 12 715 | épisodes, changement de personnage |
| 11 | 6 538 | 9 846 | les textes (**banques 11 à 15 seulement**) |
| 21 | 5 950 | 10 434 | les six pages (trois depuis CARNET3) du carnet |
| 22 | 1 942 | 14 442 | coffres |
| 23 | 9 042 | 7 342 | collection |
| 24 | 78 | 16 306 | autres héros en ville |
| 25 | 2 310 | 14 074 | saisons, voyage |
| 26 | 1 260 | 15 124 | cadre des mini-jeux |
| 27 | 47 | 16 337 | bruitages |
| 28 | 362 | 16 022 | musique |
| 29 | 846 | 15 538 | sauvegarde (corps) |
| 30 | 1 475 | 14 909 | héros, transition, script |
| 63 | 1 | 16 383 | fin de cartouche |
| 5, 7, 8, 12 à 20, 31 à 62 | 0 | 44 banques vides | |

---

## 3. La mémoire vive (mesuré dans `build/gendarme.map`)

| Zone | Prise | Libre | Total | Fin du jalon 1 |
|---|---:|---:|---:|---:|
| Mémoire de travail, banque 0 (`$C000-$CFFF`) | **3 581** | **515** | 4 096 | 2 398 |
| Mémoire rapide (`$FF80-$FFFE`) | 37 | 90 | 127 | 29 |

Les plus gros occupants de la mémoire de travail : variables des écrans 798, du carnet 570, file vidéo 384, sauvegarde 271
(le tampon d'un bloc), coffre 210, page Collection 198, saisons 152, transition 150. Le total a grossi de **1 183 octets en 31 tickets
(environ 38 par ticket)**. À ce rythme, les 515 octets libres durent 13 tickets de moteur.

À savoir :

- La zone `$D000-$DFFF` (4 096 octets, banque 1 de la mémoire de travail) **n'est utilisée par aucune section** : le
  `.map` n'en montre aucune. C'est la réserve si la zone du bas se remplit. Aucune règle écrite ne dit encore comment s'en servir (supposé : sans difficulté, non essayé).
- La pile du processeur démarre en `$FFFE` et descend dans la mémoire rapide : les 90 octets « libres » sont aussi sa place. **Sa profondeur n'est pas mesurée.**

---

## 4. La sauvegarde (mesuré dans `src/sauvegarde.inc`)

| Quoi | Octets |
|---|---:|
| Bloc commun (collection 32, lieux 16, drapeaux communs 32, mini-jeux 9, options, jour, graine, temps...) | 112 |
| Bloc d'un personnage (étapes 64, appréciations 16, drapeaux propres 32, carnet 8, position 4...) | 158 |
| **Une copie** : 112 + 4 × 158 | **744** |
| **Les deux copies** (A en `$A000`, B en `$A400`) | **1 488** |
| Place occupée dans les 8 192 octets de la cartouche (de `$A000` à `$A6E8`) | 1 768 (22 %) |
| Jamais utilisé | 6 424 (78 %) |

Fin du jalon 1 : 51 octets par copie (format de T21, jeté par T27). Le format de décembre a été choisi large, et il l'est :
**réserves libres** : 6 octets dans le bloc commun, 4 par personnage, plus 8 octets de l'ancien prénom gardés. Les deux copies
sont espacées de 1 024 octets : le format peut grandir de 280 octets sans déplacer la copie B.

---

## 5. La mémoire vidéo (mesuré dans `src/` et `tools/`)

### Banque vidéo 1 : pleine

| Tuiles | Numéros | Nombre |
|---|---|---:|
| Police et cadre de la boîte | 0 à 159 | 160 |
| Lettrage du titre (`src/titre.asm`) | 160 à 195 | 36 |
| Dessins de la page Collection (15 images de 4 tuiles) | 196 à 255 | 60 |
| **Total** | | **256 sur 256** |

Le test du code (`ASSERT ... <= 256`) passe **à égalité** : il ne reste pas une tuile. L'écran de choix du personnage
réutilise les tuiles du titre (160 à 176) ; le titre ne s'affiche plus à ce moment-là. Tout nouveau dessin d'interface
doit **en remplacer un** ou prendre la place d'un écran qui ne sert plus au même moment.

### La planche de police

160 cases (10 lignes de 16). **139 sont dessinées.** Les 21 vides : 16 codes de contrôle (`$00` à `$0F`, jamais affichés),
l'espace (`$20`), et **4 cases libres** pour de nouveaux caractères (`$24`, `$25`, `$26`, `$2B`, qui seraient `$ % & +`).
Pour en avoir plus, il faut agrandir la planche, ce qui pousse le titre et la collection de 16 tuiles par ligne ajoutée :
impossible tant que la banque est pleine.

### Banque vidéo 0 (les zones)

Une zone a au plus 192 tuiles (`TUILES_MAX`, `tools/dessins.py`). Mesuré : bourg 120, intérieur 71, coffre 47. Les
tuiles des personnages : 188 (3 008 octets), dont 15 à 19 par héros.

---

## 6. Les tests (mesuré, machine à 2 cœurs, PyBoy 2.9.0)

| | Fin du jalon 1 | Aujourd'hui |
|---|---:|---:|
| Fichiers de test | non relevé | 53 |
| Tests | 343 (17 nov. au soir) | **505, 0 échec** |
| Vérifications « OK » | | 4 523 |
| `timeout 900 make test` | environ 2 minutes | **151 secondes** (2 min 31) |
| Par test | environ 0,35 s | 0,30 s |

Mesuré seul : charge de la machine entre 0,3 et 0,8 pendant la mesure, aucun autre chantier lancé par moi.
`python3 -I .claude/skills/chantier-parallele/verifier.py` : 0 erreur, 0 point à faire, `NUMEROS COHERENTS`.
Le repère « 1 minute 30 » du skill `chantier-parallele` n'est plus le bon : **2 min 30 est la valeur normale pour 505 tests** ;
le seuil du `timeout 300` de la consigne laisse encore une marge de 2 fois.

---

## 7. Les tickets : réels contre prévus (mesuré : fiches et demandes de fusion)

| Compte | Nombre |
|---|---:|
| Tickets prévus par le plan (T25 à T59, sans T34) | **34** |
| Dont fusionnés | 33 (T25 à T33, T35 à T58) |
| Dont celui-ci | 1 (T59) |
| Ajoutés en route et fusionnés | **5** : T34 (le numéro supprimé est repris pour « afficher le prénom fixe du héros »), T60 (objets communs et `@missions`), T61 (le son ne sortait jamais en jeu), T62 (nettoyage de la banque 0), C109 (contenu : « tonton ») |
| Ouvert au moment de la mesure | 1 : #137, suite de T49 (palette du héros joué) |
| **Total à la fin de T59** | **39** fusionnés (+ #137 en cours) pour 34 prévus : **+15 %** |
| Demandes de fusion sans ticket (documents, décisions) | 4 : #93, #95, #99, #110 |

Deux demandes de fusion (T48, T54) portent « travail en cours » dans leur titre : leur fiche est bien fermée, mais le titre
n'a jamais été remis à jour.

**Ce que disent les ajouts :** T61 et T62 sont des **corrections** (un son jamais audible, une banque 0 presque pleine
après T50) ; T60 est un oubli du plan (un coffre doit pouvoir donner un objet) ; T34 est un renommage ; C109 est du
contenu. Aucun n'est un système commun oublié, sauf T60.

**Temps (mesuré, heure UTC des fermetures de fiches).** Première fusion du jalon : T25, le 17 novembre à 17 h 06. Dernière avant
cette mesure : T42, le 18 novembre à 05 h 51. **12 h 45 d'écart**, avec deux creux sans fusion : 3 h 08 (de 20 h 06 à
23 h 14) et 4 h 32 (de 00 h 20 à 04 h 52). Une fusion toutes les 20 minutes en moyenne.

Le plan prévoyait 5 petits, 24 moyens et 6 gros. Les tailles réelles ne sont pas remesurées : personne n'a noté le temps passé par ticket. **Non mesuré.**

**Ce qui a été coupé.** Rien, à ma connaissance. La liste « Ce qu'on peut couper » (partie 6 du plan) n'a pas servi : les fiches des 10 lignes
sont fermées par une fusion, y compris le son (T56, T57), le voyage rapide (T54), les accessoires (T49) et les croisements (T50, T51).

---

## 8. Ce que pèsent les choses aujourd'hui (mesuré sur le contenu présent)

Le contenu n'a presque pas bougé depuis le jalon 1 : toujours 6 écrans, une seule vraie mission (« Le doudou perdu »), une mission d'essai.
Les chiffres du document `10` se remesurent donc presque à l'identique, ce qui est une bonne nouvelle : ils étaient justes.

| | Jalon 1 | Aujourd'hui | Comment |
|---|---:|---:|---|
| **Un écran** | 401 | **401** | 2 408 octets pour 6 écrans (de 393 à 409), en banque 6 |
| **Un texte** (35 textes de la mission) | 101 | **101** | 3 548 octets / 35 textes ; 1,31 octet par caractère (2 716 caractères) |
| **Les textes d'une mission** | 4 097 | 3 548 + 105 (table, 3 octets par texte) + 352 (titre, étapes, notes, bilans) = **4 005** | `Mission_doudou_perdu` : adresses `$4474` à `$45d4` en banque 1 |
| **Le script d'une mission** | 361 | **361** | `ScriptsDoudou` |
| **Une mission complète** | 4 573 (dont 133 d'écrans et de code) | **4 366** | textes + table + titres + script (sans écran ni personnage) |
| **Un épisode, le carton seul** | n'existait pas | **environ 35** | 9 octets dans `TableEpisodes` + titre et saison (26 en moyenne) |
| **Une table d'épisodes** | | 891 (99 places de 9 octets) | un épisode pèse donc surtout ses missions : 3 missions = 13 Ko |
| **Un personnage** (tuiles + poses, par planche) | 170 | **environ 240** | (3 008 de tuiles + 1 105 de poses) / 17 planches. Les héros ont 15 à 19 tuiles chacun |
| **Une zone** (tuiles + blocs) | 2 302 (bourg) | 2 295 (bourg), 1 349 (intérieur), 893 (coffre) | tuiles + blocs, sans palettes |
| **Un objet de collection** | n'existait pas | **29** | 7 019 octets pour 240 objets |

Le coût d'un texte compte deux fois : une fois dans les banques de textes (101 octets), et **3 octets dans `TableTextes`, en banque 0**.
Ce second coût est celui qui compte pour décembre (section 9).

---

## 9. La projection pour le 15 décembre (14 épisodes, 40 missions, 41 écrans)

La cible vient de `docs/v2/01-synthese-et-decisions.md`, parties 2.2 et 2.3. Calcul : les coûts mesurés à la section 8, multipliés
par les quantités de la cible. **Tout le tableau est supposé**, sauf la colonne « aujourd'hui » : la seule mission mesurée est une enquête avec
35 textes ; une mission plus courte change le calcul.

### La place totale : ça tient très largement

| Poste | Calcul | Octets |
|---|---|---:|
| 40 missions : textes (3 548) | 40 × 3 548 | 142 Ko |
| 40 missions : titres et notes (352), scripts (361) | 40 × 713 | 29 Ko |
| 41 écrans (401) | 41 × 401 | 16 Ko |
| 5 zones neuves (environ 2 300) | 5 × 2 300 | 12 Ko |
| Une vingtaine de planches de personnages (240) | 20 × 240 | 5 Ko |
| Une dizaine de tickets de moteur | 10 × 1 Ko | 10 Ko |
| **À ajouter** | | **environ 214 Ko** |
| **Total avec l'existant (63 Ko)** | | **environ 277 Ko, soit 27 % de 1 Mo** |

Même en doublant chaque ligne, la cartouche tient. **La taille n'est pas ce qui menace décembre.** Ce qui menace, ce sont les
banques où chaque chose est rangée.

### Où ça tient, où c'est serré, où ça casse

| Ressource | Aujourd'hui | Besoin de décembre (supposé) | Verdict |
|---|---|---|---|
| ROM totale | 63 Ko sur 1 024 | environ 277 Ko | **Tient** (27 %) |
| **Banque 0** | 3 836 libres, **1 788 avant l'alarme** | moteur : 10 tickets × 175 = 1 750. **Contenu : 1 400 textes × 3 octets = 4 200 ; 5 blocs de zone ≈ 1 500 ; 20 planches de poses ≈ 760 ; table des missions 40 × 9 − 225 = 135** | **Ne tient pas** : le contenu seul prend 6 600 octets. Il faut sortir `TableTextes` (et les blocs de zone) de la banque 0 avant les missions |
| **Numéros de mission** | 25 (0 à 24), dont 2 pris | 40 | **Ne tient pas** : plafond dans `tools/missions.py`, `src/script.inc`, deux tables de 25 octets en mémoire vive, et `2 × 25` octets dans la sauvegarde. Voir ci-dessous |
| **Drapeaux propres** | 1 pris sur **95** nommables par personnage | élève : 16 missions ; doudou en prend 8 | **Serré** : l'élève a 5,9 drapeaux par mission au plus. Au jeu complet (58 missions) : 1,6 |
| Drapeaux communs ordinaires | **40 pris sur 48** | quelques-uns pour les croisements | **Serré** : 8 libres. Les drapeaux de mission ne doivent pas y aller |
| Événements communs nommables | 1 sur **10** | 3 à 6 (supposé) | Tient |
| Coffres cachés | 64 places (T46) | 20 environ (supposé) | Tient |
| **Textes (banques 11 à 15)** | 6,5 Ko sur 80 | **148 Ko** | **Ne tient pas** avec 80 Ko. À 160 Ko (banques 11 à 20, réservées, un seul chiffre à changer dans `tools/textes.py`) : **93 %, serré** |
| **Titres de mission (banque 1 seule)** | 658 octets sur 14,6 Ko libres | 1 803 + 40 × 352 = 15,9 Ko | **Serré** : 97 % de la banque. Une seule banque, fixée par `MISSIONS_BANQUE = 1` |
| **Scripts (banque 9 seule)** | 541 octets | 40 × 361 = 14,4 Ko + 0,5 | **Serré** : 91 % de la banque (16 Ko) |
| Écrans (banques 6 à 8) | 6 sur environ 120 | 47 | Tient (47 × 401 = 19 Ko sur 48 Ko) |
| Table des écrans | 114 places | 47 | Tient |
| Tuiles de zone (banques 4 et 5) | 3,8 Ko sur 32 Ko | 3,8 + 12 Ko | Tient |
| Tuiles de personnages (banque 3) | 5,6 Ko sur 16 Ko | + 5 Ko | Tient |
| Collection | **240 objets sur 256** | 16 de plus au plus | **Serré** : 94 % du maximum du format |
| Lieux découverts | 128 places (16 octets) | 47 écrans | Tient |
| Mémoire vive | 515 libres | 10 tickets × 38 = 380 | **Serré** : 135 octets de marge (mais `$D000` est libre) |
| **Mémoire vidéo, banque 1** | **256 / 256** | pas de nouveau dessin d'interface prévu | **Pleine** : toute tuile nouvelle en remplace une |
| Sauvegarde | 22 % | inchangée | Tient |
| Tests | 151 s | environ 600 tests, 3 minutes | Tient (3 minutes pour une limite de 300 s : la marge passe de 2 à 1,7) |

### Les trois points les plus serrés

**1. La banque 0 : le moteur n'est plus le problème, le contenu l'est.** Un texte coûte 3 octets dans la table, en banque 0,
parce que le dialogue la lit sans changer de banque. 40 missions de 35 textes : 4,2 Ko, pour 1,8 Ko de marge. Même à 20 textes par mission
(800 textes), 2,4 Ko. Les blocs de décor de chaque zone neuve (200 à 375 octets) et les poses de chaque planche (environ 38 octets) y sont aussi.
Un ticket doit ranger `TableTextes` (et idéalement les blocs et les poses) dans une banque, comme T62 l'a fait pour le code.

**2. Les numéros de mission et les drapeaux propres.** Le plafond de 25 missions est écrit à 2 endroits (`tools/missions.py` et `src/script.inc`) et lu par 4 fichiers de `src/`. L'espace pour passer à 40 existe
dans la sauvegarde : `SVP_ETAPES` (64 octets) + `SVP_APPRECIATIONS` (16 octets, qui semblent inutilisés : supposé) font **80 octets de suite, soit juste 2 × 40**
(une étape et une appréciation par mission). C'est juste, et rien n'a été essayé. Pour les drapeaux propres, T29 les a limités à **127 numéros nommables
par script** (l'octet de drapeau n'a que 7 bits utiles) : 32 pour le moteur, **95 pour l'aventure d'un personnage**. L'élève, avec 16 missions, a de quoi faire à 5 drapeaux
par mission. « Le doudou perdu » en prend 8, et ses drapeaux sont communs aujourd'hui : **les missions d'aventure devront déclarer les leurs propres** (recommandation).

**3. Les banques de textes, de titres de mission et de scripts.** Les trois sont des banques fixes, écrites dans un outil (`BANQUE_DERNIERE = 15`,
`MISSIONS_BANQUE = 1`, `BANQUE_SCRIPTS = 9`). À 40 missions de la taille de « Le doudou perdu », elles sont remplies à 93 %, 97 % et 91 %.
Si les missions sont deux fois plus courtes, tout redevient confortable. C'est la donnée à regarder à la deuxième mission écrite.

### Est-ce que le jeu complet entre ? (rappel, supposé)

Le jeu complet compte 192 missions. À 4,4 Ko chacune : 840 Ko de missions, plus environ 100 Ko d'écrans, de zones, de collection et de code : **plus de 900 Ko, donc la limite du 1 Mo**. Les trois banques fixes ci-dessus
ne tiennent pas non plus (le format de sauvegarde ne tient que 40 missions par numéro global). La place totale n'est pas un problème pour décembre ; elle l'est pour septembre 2027.

---

## 10. Les lignes `PROVISOIRE` qui restent (relues par T67, le 18 novembre : `grep` dans `src/`)

**Le compte a baissé : 55 au bilan de T59, 46 au début de T67 (des tickets précédents, surtout T66, en avaient déjà enlevé 9), 38 à la fin de T67, dans 13 fichiers.** `verifier.py` les affiche (information, pas erreur). T67 n'a changé que des commentaires : la cartouche est identique octet pour octet avant et après (même empreinte).

### Les quatre trous du bilan : fermés par T66 (mesuré dans le code)

`SauverFinMission` appelle `SauverPartie` ; `TempsDeJeuImage` compte les secondes ; `EpisodeMissionPermise` est appelée par `CmdMission` ; `EpisodeDepaqueter` est appelé à la reprise (`ReprendreOuCommencer` puis `ChgApresLecture`). `src/prenom.asm` ne porte plus le mot.

### Enlevées par T67 (8 lignes : le travail est fait, lu dans le code)

| Fichier | Lignes | Pourquoi |
|---|---:|---|
| `src/choix.asm` | 2 | T28 : la lecture bloc par bloc est bonne (`PersoValable`, copie A puis B). T35/T28 : `SauverPartie` écrit l'épisode et les coffres |
| `src/coffre.asm` | 3 | T27/T40 : l'option « éclairs » est relue (`OptionsAppliquer`). T44 : la collection sème le hasard |
| `src/heros.asm` | 1 | T30 : `HerosPoser` écrit `wHerosJoue` (choix, reprise, changement) |
| `src/script.inc` | 2 | les neuf commandes sont remplies avec un octet de paramètre : c'est devenu une règle, plus une dette |

### Celles qui survivent (38) : la raison

| Fichier | Lignes | Ce qui manque | Ticket attendu |
|---|---:|---|---|
| `src/heros.asm` | 13 | actions de Rouxy : porter, renifler, creuser, aboyer, animaux, odeurs. Aucune cible n'est détectée | tickets « porter », « pistes d'odeur », « creuser », « animaux » (n'existent pas) |
| `src/carnet/page2.asm` | 8 | indices, repères, fiches, odeurs : tables vides. T43 a fait la page, pas le contenu | contenu des épisodes |
| `src/minijeux*.asm`, `.inc` | 4 | le mini-jeu d'essai tient la place 12 | ticket du 13e vrai mini-jeu |
| `src/voyage.asm` | 3 | action A devant la voiture non branchée ; **les écrans du collège et des deux maisons existent (T162, T166) mais aucune ligne de voyage ne les cite** ; l'élève garde l'école du village | ticket « P » ; ticket du contenu de la ville |
| `src/changement.asm` | 2 | les quatre points de retour sont devant la brigade. **T50 ne les a pas posés** (il montre les autres héros) | ticket des écrans de départ (chambre, bureau, panier) : à créer |
| `src/choix.asm` | 1 | un personnage neuf commence devant la brigade, sans carton | le même ticket |
| `src/croisements_table.inc` | 1 | table vide. **Piège : `test_croisements.py` classe `MOU` parmi le village**, alors que `MOU-01 à 03` et `05 à 12` sont des écrans de la ville : une ligne `croise` dessus serait refusée | ticket des croisements (corriger d'abord le classement) |
| `src/coffre.asm` | 2 | **`CoffreEpisode` n'est appelée par personne** (seul un test l'appelle) : le coffre doré de fin d'épisode n'arrive jamais. T46 devait la brancher dans `EcFermer`. Et `coffre N` tire un objet au hasard, alors que le doc veut un objet commun fixé (T60 a écrit les objets communs) | un ticket qui branche `EcFermer` ; un ticket qui donne un paramètre à `coffre N` |
| `src/carnet/page6.asm` | 1 | **« Effacer » vide encore les octets communs d'avant les événements (jalon 1, moteur)**, donc aussi ceux des trois autres personnages. T29 devait l'affiner. Lu, pas essayé | aucun |
| `src/sauvegarde.asm` | 2 | `EssayerSauver` (SELECT sauve) attendait le bureau de la brigade, que la décision n° 9 a remplacé par le carnet (T40) | aucun : décision de l'auteur |
| `src/scripts_lettre.asm` | 1 | aucune commande « appeler un script » ni « donner un objet » ; rien n'appelle `LancerLettre` dans le jeu | dernier épisode de l'élève |

## 11. Ce qui est mesuré, ce qui est supposé

### Mesuré

- La place de chaque section et de chaque banque (`build/gendarme.map`, `tools/budget.py`), la mémoire vive et la mémoire rapide (sections `WRAM0` et `HRAM` du même fichier).
- L'évolution de la banque 0, de la mémoire vive et de la place totale : **50 versions reconstruites** (de T21 à T42, `git archive` puis `make` ; 50 sur 50 ont été assemblées).
- Le coût d'un texte, d'une boîte, d'une mission (la table de ses adresses dans le `.sym`, les sorties de `tools/textes.py` en isolant chaque fichier).
- La taille de la sauvegarde et la place de ses champs (`src/sauvegarde.inc`, avec ses `ASSERT`).
- Les tuiles de la banque vidéo 1 (constantes `TI_`, `CH_`, `CC_` et leurs `ASSERT`) et les cases vides de la police (lecture de la planche).
- Les plafonds : 25 missions, 127 / 128 drapeaux nommables, 48 drapeaux communs ordinaires, 10 événements, 256 objets de collection, banques de textes 11 à 15 (lus dans les outils et dans `materiel.inc`).
- Les 505 tests, 0 échec, 151 secondes ; le contrôle des numéros.
- Les tickets : fiches fermées sur GitHub, titres des demandes de fusion.

### Supposé

- Que chaque mission des aventures ressemble à « Le doudou perdu » (35 textes, 3,5 Ko). Une seule a été mesurée.
- Que 10 tickets de moteur de plus coûtent 175 octets de banque 0 et 38 de mémoire vive chacun (moyenne du jalon 2).
- Le nombre de zones neuves (5), de planches (20), d'événements communs et de coffres cachés de décembre.
- Que `TableTextes` peut sortir de la banque 0 sans coût en vitesse (non essayé) ; que `$D000` est utilisable (non essayé).
- Les 38 lignes qui restent : relues dans le code par T67, mais **aucune n'a été essayée dans le jeu** (le trou d'« Effacer » est lu, pas joué).

### Jamais vérifié

- Aucun essai sur un autre émulateur que PyBoy ni sur une vraie console (c'est le lot 4 du plan, `docs/v2/01`, partie 5.3). La mémoire de sauvegarde n'a jamais servi sur du matériel.
- La profondeur de la pile et le temps pris par la fin d'image (compté à la main depuis le jalon 1).
- Le temps passé par chaque ticket : personne ne le note.
