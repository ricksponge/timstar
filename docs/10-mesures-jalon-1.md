# 10 - Mesures du jalon 1

Ticket T23. Mesuré le 17 novembre 2026 sur `main` (commit `ab512fc`, après T22) puis sur la branche `ticket/T23-budget`.
Les chiffres de place viennent du fichier `build/gendarme.map` (celui de `rgblink`) : rien n'est estimé dans les
tableaux « mesuré ». Pour les refaire : `python3 -I tools/budget.py`. Pour mesurer ce qu'un travail a ajouté :
`python3 -I tools/budget.py diff avant.map apres.map`.

Le résumé en six lignes :

1. La banque 0 était pleine (52 octets libres). Elle a maintenant **6 910 octets libres** : les dessins sont partis en banques 3 et 4.
2. Une mission complète (« Le doudou perdu ») a ajouté **4 573 octets**, dont **90 % de texte**.
3. Un écran coûte **401 octets** (1 Ko avec sa part de zone). Un personnage coûte environ **170 octets**.
4. Le jalon 1 a coûté **24 tickets** (22 prévus, 2 ajoutés), pour 6 écrans et 1 mission.
5. Pour le 15 décembre, **la place ne pose pas de problème** (environ 250 à 310 Ko sur 1 Mo). Ce qui pose problème, ce sont les tickets de contenu (sous-estimés), l'attente de l'auteur, et trois murs techniques qu'il faut abattre avant.
6. Le jeu complet de la version 2 (192 missions) **n'entre pas** dans 1 Mo si chaque mission pèse autant de texte que « Le doudou perdu ».

---

## 1. Le problème de place en banque 0 : corrigé

La banque 0 (16 Ko) est toujours visible : c'est la seule où le code peut vivre sans changer de banque.
Avant T23 elle contenait aussi tous les dessins.

| Mesuré | Avant | Après |
|---|---:|---:|
| Banque 0 utilisée | 16 332 octets | 9 474 octets |
| **Banque 0 libre** | **52 octets** | **6 910 octets** |
| Banques 3 et 4 | vides | 3 888 et 3 008 octets |

**Ce qui est parti de la banque 0** (6 896 octets de dessins, copiés une seule fois en mémoire vidéo) :

| Quoi | Octets | Où maintenant |
|---|---:|---|
| Police et cadre de la boîte | 2 560 | banque 3 |
| Tuiles des personnages (base et trois jeux) | 1 328 | banque 3 |
| Tuiles de la zone « bourg » | 1 872 | banque 4 |
| Tuiles de la zone « intérieur » | 1 136 | banque 4 |

**Ce qui est resté en banque 0**, parce que le code le relit tout le temps : les blocs de chaque zone (579 octets), les
poses et la table des personnages, les palettes, les tables du moteur. Les déplacer demanderait un changement de banque
à chaque case dessinée ou à chaque image : plus de code, plus lent, pour peu de place gagnée.

**Ce que ça a coûté en code** : 38 octets de plus en banque 0 (une routine `CopierLointain`, qui copie depuis une banque
puis remet la banque d'avant, et un octet de mémoire vive). Le jeu se comporte comme avant :

- les 227 tests d'avant passent avec les mêmes valeurs attendues. Une seule ligne de test a changé : `test_police_en_banque_video_1` cherchait les octets de la police en banque 0 dans le fichier ; elle les cherche maintenant dans la banque donnée par le fichier `.sym`. La valeur attendue est la même ;
- l'image de départ est identique pixel pour pixel à celle de `main`, et la mémoire vidéo (banques 0 et 1) a la même empreinte.

**L'alarme.** Le test `test_budget_banque0` (`tools/tests/test_budget.py`) échoue si la banque 0 a moins de
**2 048 octets libres**. Pourquoi 2 048 : sur 17 tickets de moteur mesurés, le code en banque 0 a grossi de 6 972 octets,
soit **environ 400 octets par ticket** ; le plus gros ticket (le carnet, T20) a pris 881 octets. 2 048 octets, c'est deux gros
tickets ou cinq tickets moyens : assez pour finir ce qu'on a commencé, pas assez pour qu'on l'oublie. Quand
l'alarme sonne, on déplace du code ou des données vers une autre banque, on ne baisse pas le seuil. Deux autres contrôles
dans le même fichier : aucun dessin en banque 0 (règle du document 07), et le lecteur de `.map` donne les mêmes sommes que `rgblink`.

**Le prochain mur est déjà visible.** 6 910 − 2 048 = 4 862 octets avant l'alarme, soit environ **12 tickets de moteur**.
Le plan de décembre en prévoit environ 49 (voir la section 6). Il faudra donc, avant décembre, un ticket qui range
en banque 1 le code qui n'est pas lu en permanence (par exemple le carnet, 801 octets, et la sauvegarde, 485 : supposé
déplaçable, non essayé).

---

## 2. La place prise aujourd'hui (mesuré)

Toute la cartouche : **27 516 octets** utilisés sur 524 288 (5 %).

### Par type

| Type | Octets | Dont en banque 0 |
|---|---:|---:|
| Code du moteur | 8 147 | 7 008 |
| Données d'écran (grille, portes, personnages) | 2 750 | 342 |
| Tuiles (police, personnages, zones) | 6 896 | 0 |
| Tables du décor et des personnages (blocs, poses, palettes) | 1 701 | 1 701 |
| Textes (dialogues, titres et notes des missions) | 7 256 | 198 |
| Scripts et table des missions | 766 | 225 |
| **Total** | **27 516** | **9 474** |

### Par banque

| Banque | Utilisé | Libre | Contenu |
|---:|---:|---:|---|
| 0 | 9 474 | 6 910 | code, tables, table des écrans, table des textes |
| 1 | 1 796 | 14 588 | fin de mission (code), textes des missions |
| 3 | 3 888 | 12 496 | police, tuiles des personnages |
| 4 | 3 008 | 13 376 | tuiles du bourg et de l'intérieur |
| 6 | 2 408 | 13 976 | les 6 écrans |
| 9 | 541 | 15 843 | les scripts |
| 11 | 6 400 | 9 984 | les textes |
| 31 | 1 | 16 383 | un octet, pour que la cartouche fasse 512 Ko |
| 2, 5, 7, 8, 10, 12 à 30 | 0 | 24 banques vides | |

Mémoire vive (mesuré) : 2 398 octets sur les 4 096 de la banque 0 de la mémoire de travail (1 698 libres) ; mémoire rapide : 29 sur 127.
Sauvegarde : 51 octets par copie.

### Évolution de la banque 0, ticket par ticket (mesuré : chaque version reconstruite)

| Après le ticket | Banque 0 utilisée | Code du moteur en banque 0 |
|---|---:|---:|
| T05 | 4 368 | 1 519 |
| T07 | 4 196 | 2 143 |
| T14 | 7 087 | 2 474 |
| T08 | 8 283 | 2 474 |
| T12 | 8 691 | 2 838 |
| T15 | 9 173 | 3 308 |
| T09 | 9 859 | 3 994 |
| T13 | 11 176 | 3 994 |
| T16 | 11 746 | 4 549 |
| T18 | 12 136 | 4 927 |
| T10 | 14 243 | 5 280 |
| T21 | 14 641 | 5 672 |
| T20 | 15 522 | 6 553 |
| T19 | 16 123 | 6 893 |
| T22 | 16 332 | 6 972 |

La banque 0 a grossi surtout par les dessins (T14 police, T08 écrans, T13 personnages, T10 intérieur : environ 6 900 octets sur 16 300),
pas par le code. Le code, lui, a pris environ 400 octets par ticket de moteur.

---

## 3. Ce que coûte une mission complète : « Le doudou perdu » (T22)

Mesuré en comparant les fichiers `.map` avant T22 (`5e381bd`) et après (`ad53b92`).

| Ce que T22 a ajouté | Octets | Détail |
|---|---:|---|
| Textes | **+4 097** | 35 textes, 67 boîtes, 2 712 caractères visibles = 3 543 octets ; titres, étapes, notes et bilans de la mission = 352 ; 36 entrées de table = 108 |
| Scripts | +343 | script de la mission 361 octets, un peu moins dans les scripts des habitants (−18) |
| Données d'écran | +32 | 3 écrans un peu plus gros (BOURG-01, BOURG-02, INT-02), **aucun écran nouveau** |
| Tables des personnages | +22 | la fiche de Léa a été modifiée (2 lignes) |
| Code du moteur | +79 | le chargeur du jeu de tuiles de chaque écran (T22 en a eu besoin) |
| **Total** | **+4 573** | |

Autres chiffres de la mission (mesurés dans les fichiers de données) : **8 drapeaux** (`doudou_...`), **5 étapes**, **4 notes** du carnet,
**6 points d'attention**, 3 niveaux de bilan, **5 écrans visités** (BOURG-01, 02, 04, 06 et INT-02), **7 personnages** (Léa, Sophie, Girard, Nadia, Marchand, le doudou, le gendarme).

Ce que cela veut dire : la mission est **presque entièrement du texte** (90 %). Elle n'a rien coûté en écrans ni en dessins, parce
que T08, T10 et T13 les avaient déjà faits. Une mission qui demanderait ses propres écrans et personnages coûterait en plus ce
qu'on lit aux sections 4 et 5.

Une seule vraie mission a été mesurée. La mission d'essai « Le panneau tombé » (T19) pèse 1 524 octets de texte, mais elle a été écrite
pour tester le moteur, pas pour être jouée : elle ne compte pas comme une deuxième mesure.

### Comparaison avec les estimations du document 07

| Ligne du budget (doc 07, section 7) | Estimation | Mesuré | Verdict |
|---|---|---|---|
| Un écran | 420 octets | **401 octets** (6 écrans : de 393 à 409) | **Juste** |
| Textes par mission | 130 Ko pour 25 missions = 5,2 Ko | **4,0 Ko** (« Le doudou perdu ») | Un peu large (+30 %). Une seule mission mesurée |
| Octets par caractère de texte | 1 | **1,3** (3 543 octets pour 2 712 caractères : fins de ligne, noms, fins de boîte) | **Faux** : le texte pèse 30 % de plus que les caractères |
| Caractères par mission | 130 000 / 25 = 5 200 | **2 712** | **Faux** (deux fois trop) : ça compense l'erreur du dessus |
| Scripts par mission | 30 Ko pour 25 missions = 1,2 Ko | **0,36 Ko** | **Faux** (3 fois trop large) |
| Jeu de tuiles d'une zone | 4 Ko (192 tuiles + 256 blocs) | **2,3 Ko** (bourg : 117 tuiles, 122 blocs) et **1,4 Ko** (intérieur : 71 tuiles, 71 blocs) | Trop large : les zones n'utilisent pas leurs 192 tuiles |
| Un personnage | 32 tuiles = 533 octets | **environ 170 octets** (83 tuiles de personnages pour 10 planches) | Trop large (3 fois). Les poses se partagent des tuiles et se retournent |
| Police, titre, carnet, carte | 10 Ko | police seule : 2,5 Ko | Non comparable : titre et carte n'existent pas encore |
| Code du moteur | 28 Ko (banques 0 et 1) | 8,1 Ko après 22 tickets | Non comparable : le moteur n'est pas fini (voir la section 6) |
| Palettes | 12 Ko (8 zones × 4 saisons × 3 moments) | 64 octets par jeu de couleurs d'une zone | Non comparable : saisons et nuit n'existent pas. Supposé : 6 Ko environ |
| Mémoire vive | 1,7 Ko dont 300 octets de son, soit 1,4 Ko sans le son | **2,4 Ko** | **Faux** : 70 % de plus. Les plus gros : variables des écrans (798), du carnet (570), file vidéo (384) |
| Mémoire rapide | environ 40 octets | 29 | Juste |
| Sauvegarde | 128 octets par copie | 51 | Large (le format v2 prévoit 158 par personnage) |
| **Où vivent les dessins** | banques 3 à 5 | **banque 0** jusqu'à T23 | **Le document avait raison, la fabrication s'en était écartée** : c'est ce que T23 corrige |

---

## 4. Ce que coûte un écran, ce que coûte un personnage

Mesuré sur ce qui existe : 6 écrans (4 du bourg, 2 intérieurs), 10 planches de personnages (8 personnages à poses, le doudou, la voiture).

| | Octets | Comment |
|---|---:|---|
| **Un écran, ajouté dans une zone qui existe** | **401** | moyenne de 6 écrans |
| Un écran avec sa part de zone | environ 1 020 | (2 408 d'écrans + 2 302 pour la zone « bourg » + 1 413 pour la zone « intérieur ») / 6. Ce chiffre baisse à mesure qu'on ajoute des écrans dans les mêmes zones |
| Une zone (jeu de tuiles, blocs, palettes) | 2 302 (bourg), 1 413 (intérieur) | 1 872 + 366 + 64, et 1 136 + 213 + 64 |
| Une entrée de la table des écrans | 3 | la table fait 342 octets : elle compte 114 places (numéros jusqu'à 113) |
| **Un personnage** | **environ 170** | (1 328 de tuiles + 382 de poses et de tables) / 10 planches ; plus 64 octets de palettes communes |
| Les tuiles d'un personnage | 133 (8 tuiles) | 83 tuiles pour 10 planches |

Limites vues en lisant les outils (mesuré : elles sont écrites dans le code) : les écrans ont 3 banques (6 à 8, soit environ 120 écrans) ; les
textes ont 5 banques (11 à 15, soit **80 Ko**) ; les scripts n'ont qu'**une** banque (9, soit 16 Ko) ; les tuiles de zones ont 2 banques (4 et 5).

---

## 5. Les tickets réellement dépensés (mesuré : demandes de fusion fusionnées)

| Compte | Nombre |
|---|---:|
| Tickets prévus au jalon 1 (T01 à T23) | 23 |
| Fusionnés (T01 à T22) | 22 |
| Ajoutés en route : T24 (passages du bourg), #52 (numéros des tests) | 2 |
| **Tickets réellement dépensés, T23 compris** | **25** (24 fusionnés + T23) |
| Essai perdu : T06 a été refait entièrement | 1 essai |
| Demandes de fusion hors tickets : 3 de pré-production, 1 pause, 1 méthode | 5 |

Les 24 tickets fusionnés se sont faits entre le 17 novembre à 05 h 22 et 16 h 07 (UTC), soit 10 h 45 de temps écoulé, dont 3 h 30 sans
aucune fusion. Douze fusions ont eu lieu entre 10 h 12 et 11 h 17.

| Nature des tickets fusionnés | Tickets | Ce qu'ils ont donné |
|---|---:|---|
| Moteur et outils (T01 à T07, T09, T11, T12, T14 à T21, #52) | 19 | le moteur entier |
| Écrans (T08, T10) | 2 | 5 écrans neufs et 1 retouché (2,5 écrans par ticket) |
| Personnages (T13) | 1 | 6 personnages et un objet (7 planches) |
| Mission (T22) | 1 | 1 mission |
| Correction (T24) | 1 | |

**Ce que cela donne :**

| Rapport | Chiffre |
|---|---|
| Tickets du jalon 1 pour obtenir la première mission jouable | **24** (tout compris : le moteur est payé une seule fois) |
| Tickets pour **une mission de plus**, avec écrans et personnages déjà là | **1** (T22) |
| Tickets pour une mission avec ses propres écrans et personnages | environ 1 + 0,4 par écran + 0,15 par personnage, soit environ 3 pour une mission qui demande 4 écrans et 3 personnages neufs |
| Tickets par écran | **0,4** (2 tickets pour 5 écrans) |
| Tickets par personnage | **0,15** (1 ticket pour 7 planches) |
| Tickets par jeu de tuiles de zone | 1 (compris dans T08 et T10) |

Ces rapports viennent d'une seule mission, de deux tickets d'écrans et d'un ticket de personnages. Ils sont mesurés, mais sur de petits nombres.

---

## 6. Projection pour le 15 décembre

La cible du 15 décembre est dans `docs/v2/01-synthese-et-decisions.md`, partie 2.2 (branche `docs/v2-quatre-personnages`, pas encore
sur `main`) : **14 épisodes, 40 missions, environ 41 écrans** proposés ; **11 épisodes, 31 missions, environ 32 écrans** recommandés.
Le document compte environ 106 tickets au total. Il reste 28 jours.

### La place : ça tient largement dans 1 Mo (et dans 512 Ko)

Calcul : les coûts unitaires mesurés plus haut, multipliés par les quantités de la cible. Les lignes « non mesuré » sont des estimations
du document v2 ou du document 07, reprises telles quelles.

| Poste | 11 épisodes (31 missions) | 14 épisodes (40 missions) | Base |
|---|---:|---:|---|
| Textes (4,0 Ko par mission, comme T22) | 124 Ko | 160 Ko | mesuré par mission, multiplié |
| Scripts (0,36 Ko par mission) | 11 Ko | 14 Ko | idem |
| Écrans (401 octets) | 13 Ko | 16 Ko | idem |
| 4 zones neuves (environ 2 Ko) | 8 Ko | 8 Ko | idem |
| Personnages (environ 50 planches à 170 à 300 octets) | 9 à 15 Ko | 9 à 15 Ko | idem, fourchette |
| Code du moteur (8,1 Ko + 49 tickets à 400 octets) | 28 Ko | 28 Ko | mesuré par ticket ; 49 tickets = estimation du doc v2 |
| Collection (document v2) | 35 Ko | 35 Ko | **non mesuré** |
| **Total sans le son** | **environ 235 Ko** | **environ 280 Ko** | |
| Son (document 07) | 32 Ko | 32 Ko | **non mesuré** (jalon 3) |
| **Total avec le son** | **environ 270 Ko** | **environ 310 Ko** | 27 à 30 % de 1 Mo |

Même avec une marge de 50 % sur chaque ligne, on reste sous 512 Ko. **La taille de la cartouche n'est pas ce qui menace le 15 décembre.**

### Trois murs à abattre avant de remplir (mesurés dans le code)

| Mur | Où | Quand il se produit | Remède |
|---|---|---|---|
| **Banque 0** : 4 862 octets avant l'alarme, environ 12 tickets de moteur | `src/` | avant la fin des systèmes communs (environ 49 tickets de moteur prévus) | un ticket qui range en banque 1 le code non permanent. À faire **dans le lot 1** |
| **Textes** : 5 banques (11 à 15) = 80 Ko | `tools/textes.py` | dès 20 missions à 4 Ko : 31 missions font 124 Ko | élargir à `BANQUE_DERNIERE = 30` (les banques 16 à 30 sont libres). Petit ticket |
| **Scripts** : 1 banque (9) = 16 Ko | `BANQUE_SCRIPTS` dans `src/script.inc` | 40 missions font 14 Ko : **c'est juste** ; au-delà, non | passer à plusieurs banques de scripts avant le chapitre suivant |

### Les tickets : le document v2 sous-estime le contenu

Le document v2 compte environ 106 tickets (14 épisodes), dont environ 42 de contenu. Avec les rapports **mesurés** à la section 5 :

| Poste de contenu | 11 épisodes | 14 épisodes | Calcul |
|---|---:|---:|---|
| Missions | 31 | 40 | 1 ticket par mission |
| Écrans neufs | 13 | 16 | 32 ou 41 écrans, 2,5 écrans par ticket |
| Personnages | 7 | 8 | environ 50 planches, 7 par ticket |
| Jeux de tuiles | 4 | 4 | 1 par jeu |
| **Contenu** | **55** | **68** | |
| Moteur et systèmes communs (document v2, non mesuré) | 56 | 56 | 24 moteur + 25 systèmes communs + 7 pour finir le chapitre 1 |
| **Total** | **environ 111** | **environ 124** | contre 106 dans le document v2 |
| Avec la marge mesurée (2 tickets de plus sur 22, soit 9 %) | environ 121 | environ 135 | |

### Est-ce tenable ? Réponse franche

**Les 11 épisodes recommandés : oui, probablement.** La place est là, le rythme mesuré est plus que suffisant (24 tickets fusionnés en un
jour, il en faut environ 4 à 5 par jour pendant 28 jours), et les trois murs se lèvent avec trois petits tickets.

**Les 14 épisodes : seulement si trois choses tiennent, et rien ne le garantit.**

1. **L'auteur.** Le jalon 1 s'est fait sans que l'auteur valide les maquettes. Le document v2 compte près de 40 validations en 28 jours. Ce point ne se mesure pas, et c'est le plus fragile.
2. **La file des systèmes communs.** Environ 30 tickets doivent se suivre dans l'ordre (sauvegarde, drapeaux, héros variable, épisodes). Au rythme mesuré du moteur (19 tickets de moteur fusionnés en 9 h 40, dont 3 h 30 de pause), cela fait environ deux jours si rien n'attend (supposé). Le jalon 1 a montré que la file avance vite, mais aussi qu'un ticket peut être refait entièrement (T06).
3. **Le contenu coûte 25 à 60 % de tickets de plus** que le document v2 ne le dit, si les rapports mesurés tiennent.

**Si le retard se confirme**, couper dans cet ordre (le document v2 donne déjà les premiers) : d'abord passer de 14 à 11 épisodes (économie : environ 13 tickets
de contenu) ; puis le mini-jeu « muret » de Rouxy, les accessoires, la page Collection réduite à une page, l'épisode 2 de l'éducatrice. Point de contrôle proposé : **fin du
lot 1 (environ le 1er décembre)**. Si la sauvegarde, les drapeaux, le héros variable et les épisodes ne sont pas fusionnés à cette date, passer à 11 épisodes.

### Et le jeu complet de la version 2 ?

192 missions à 4,0 Ko de texte : **768 Ko de texte**, plus environ 250 Ko d'écrans (117 écrans, 47 Ko), tuiles, scripts (69 Ko, donc 5 banques), code, son et collection.
Total : environ **1 Mo, donc la limite exacte**. Pour tenir : des textes plus courts (la moyenne doit descendre sous 2,5 Ko par mission), ou une cartouche de 2 Mo (la puce MBC5 accepte jusqu'à 8 Mo),
ou la compression du texte (décision 9 du document 07, toujours ouverte). C'est une extrapolation à partir d'**une** mission : à refaire à la mesure suivante.

---

## 7. Ce qui est mesuré, ce qui est supposé

### Mesuré

- La place de chaque section, par banque (fichier `build/gendarme.map`), avant et après T23.
- L'évolution de la banque 0 à chaque ticket : 19 versions reconstruites depuis l'historique git (`git archive` puis `make`), 15 dans le tableau. Les versions de T01 à T04 n'ont pas pu être reconstruites : elles ne sont pas dans le tableau.
- Ce que T22 a ajouté, section par section, et les chiffres de ses données (drapeaux, étapes, notes, boîtes, caractères).
- Le nombre de tickets et les dates de fusion (demandes de fusion fusionnées sur GitHub).
- Les 227 tests existants après le déplacement des dessins : 0 échec (3 tests de plus : 230). `make test` : 92 secondes.
- L'image de départ (pixels) et la mémoire vidéo après le démarrage : identiques avant et après.

### Supposé

- Qu'une mission ressemble à « Le doudou perdu » : une seule mission a été mesurée. Une autre, plus courte ou plus longue, change tout le calcul des textes.
- Que le rythme d'un jour de jalon 1 (24 tickets) se maintienne 28 jours de suite, avec des tickets de nature différente.
- Que 49 tickets de moteur et de systèmes communs coûtent 400 octets de code chacun (c'est la moyenne du jalon 1).
- Que le code du carnet et de la sauvegarde puisse passer en banque 1 sans difficulté (non essayé).
- Les postes que le jalon 1 n'a pas construits : son (32 Ko), collection (35 Ko), palettes de saisons, titre, carte, mini-jeux.
- Le nombre d'écrans, de personnages et de missions de décembre : repris du document v2, qui n'est pas encore sur `main`.

### Jamais vérifié

- Aucun essai sur un autre émulateur ni sur une vraie console. Le temps pris par la fin d'image reste compté à la main.
- Le déplacement des dessins n'a été essayé que dans PyBoy. Un changement de banque pendant la copie, écran éteint et interruptions coupées, est sans danger tant qu'aucune interruption ne change de banque : le moteur de son du jalon 3 devra le respecter.
