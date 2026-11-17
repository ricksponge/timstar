# V2 - 04 - Le monde commun

Ce document donne la carte que les quatre aventures utilisent. Le cadre (`00-cadre.md`) fait foi. La carte de la version 1 (`docs/04-level-design.md`) reste la base : ses règles de construction d'un écran s'appliquent ici sans changement.

Aucune recherche en ligne n'a été faite pour ce document. Ce qui touche au fonctionnement réel d'un collège ou d'un service est marqué « (à vérifier) » et relève des documents de recherche. Tous les noms sont inventés.

---

## 1. La commune en dix lignes

1. Saint-Aubin-sur-Vère reste la même commune : un bourg, deux hameaux, une rivière, une forêt, un lac.
2. Les 41 écrans extérieurs et les 15 intérieurs de la version 1 sont gardés. Leurs identifiants ne changent pas.
3. Huit écrans de la version 1 gagnent une sortie de plus, pour raccorder les nouvelles zones (liste en section 3). Un seul écran est construit aujourd'hui (BOURG-01) : il n'est pas touché.
4. Au nord du bourg, derrière l'école : **le collège**, avec sa rue, son arrêt de car et ses deux bâtiments.
5. Entre le collège et le lotissement : **le quartier des Écoles**, des rues de maisons.
6. À l'est du bourg, derrière la pharmacie : **le service d'accompagnement**, lieu de travail de l'éducatrice.
7. Au sud, le long de la Vère : **le parc**, puis **la rive sud** avec son terrain vague.
8. Derrière les façades du bourg : **les arrière-cours** et **la cachette de Rouxy**, que seul Rouxy connaît.
9. Partout : des **passages bas** (trous de haie, dessous de bancs, fossés) que seul un chien emprunte.
10. Total visé : 60 écrans extérieurs et 57 intérieurs. Pour le 15 décembre : 18 et 20.

Deux nouveautés de règle, seulement :
- un **bâtiment à plusieurs écrans** (le collège) : ses couloirs se touchent par les bords, comme des écrans extérieurs ;
- des **écrans hors grille** : des extérieurs qu'on atteint par une porte ou un passage, pas par un bord (jardin du service, arrière-cours, cachette de Rouxy, berge).

---

## 2. Les nouvelles zones et leurs écrans

Sorties : N, S, E, O. **P** = point de stationnement. **bas** = passage bas (chien seulement).

### 2.1 Le collège (COL, lettre K sur la grille) : 5 extérieurs, 29 intérieurs

Nom de travail : « le collège ». Un nom fictif est à choisir (question 1).

**Extérieurs**

| Id | Nom | On y voit | Sorties | Intérieur |
|---|---|---|---|---|
| COL-01 | Parvis et arrêt de car | Abri, poteau d'arrêt, car scolaire, passage piéton, panneau du collège | S B6, N COL-02, E QUA-01 | **P** (car) |
| COL-02 | Portail et cour | Grille, portail, garage à vélos, bancs, façade du self | S COL-01, O COL-03 | COL-SELF |
| COL-03 | Préau et cour du haut | Bâtiment A (bandeau bleu) à gauche, bâtiment B (bandeau orange) à droite, préau, horloge | E COL-02, O COL-05, S COL-04 | COL-A0H, COL-B0C |
| COL-04 | Plateau sportif | Terrain tracé, paniers, façade du gymnase | N COL-03 | COL-GYM |
| COL-05 | Le coin calme | Petit jardin, un arbre, deux bancs, pas de ballon | E COL-03 | - |

Le coin calme est l'endroit où l'élève peut toujours aller dehors. Dedans, c'est le CDI.

**Intérieurs : la circulation (8 écrans)**

| Id | Nom | On y voit | Sorties |
|---|---|---|---|
| COL-A0H | Hall du bâtiment A | Guichet de la vie scolaire, plan du collège, panneau des absences, escalier | S COL-03, O A0O, E A0E, escalier A1H, porte COL-VS |
| COL-A0O | Couloir A, bas, ouest | Trois portes : A01, A02, A03. Une plante | E A0H |
| COL-A0E | Couloir A, bas, est | Portes A04, A05, toilettes. Les casiers | O A0H |
| COL-A1H | Palier du bâtiment A | Escalier, grand « 1 », salle des professeurs (porte fermée) | O A1O, E A1E, escalier A0H |
| COL-A1O | Couloir A, haut, ouest | Portes A11, A12, A13. Une affiche | E A1H |
| COL-A1E | Couloir A, haut, est | Portes A14, A15, A16. Une fontaine à eau | O A1H |
| COL-B0C | Couloir B, bas | Portes B01, B02, B03, toilettes, escalier | S COL-03, escalier B1C |
| COL-B1C | Couloir B, haut | Portes B11, B12, réserve (fermée), escalier | escalier B0C |

**Intérieurs : les salles (21 écrans)**

| Id | Salle | On y voit |
|---|---|---|
| COL-VS | Vie scolaire | Bureau des surveillants, banc d'attente, carnets |
| COL-A01 | Secrétariat | Comptoir, classeurs |
| COL-A02 | Direction | Bureau, table de réunion (rendez-vous des adultes) |
| COL-A03 | Infirmerie | Lit, armoire, chaise |
| COL-A04 | CDI | Rayonnages, tables, coin lecture. **Lieu calme** |
| COL-A05 | Permanence | Tables en rangs, bureau du surveillant |
| COL-A11 à A16 | Salles banalisées (6) | Tables, tableau, bureau. Deux plans de salle seulement, réutilisés |
| COL-B01 | Technologie | Établis, ordinateurs |
| COL-B02 | Arts plastiques | Grandes tables, évier, dessins au mur |
| COL-B03 | Musique | Chaises en arc, clavier |
| COL-B11 | Sciences (SVT) | Paillasses, squelette |
| COL-B12 | Sciences (physique-chimie) | Paillasses, armoire vitrée |
| COL-SELF | Self | Rampe, tables, dépose-plateaux |
| COL-GYM | Gymnase | Parquet tracé, bancs, porte des vestiaires |
| COL-VEST | Vestiaires | Bancs, patères. Un seul écran, deux portes |
| COL-WC | Toilettes | Un seul écran, atteint depuis trois couloirs |

**Deux étages avec des écrans fixes.** Chaque niveau est une rangée d'écrans. On ne voit jamais deux niveaux à la fois.
- L'escalier est une « porte » au sens des données : monter dessus charge l'écran de l'autre niveau.
- **Les deux niveaux se superposent.** Le palier A1H a la même forme que le hall A0H. On arrive sur la case de l'escalier d'où l'on est parti. La salle A12 est juste au-dessus de la salle A02.
- **Le niveau se lit de trois façons** : le sol (damier en bas, uni en haut), un grand chiffre peint à côté de l'escalier, et le chiffre du milieu sur chaque plaque de salle.
- **Les portes des salles sont toujours sur le mur du haut** (règle 11 de la version 1). Le mur du bas d'un couloir a des fenêtres : elles donnent toujours sur la cour. C'est un repère d'orientation constant.
- Un couloir = 3 portes au plus, aux mêmes colonnes partout (3-4, 9-10, 15-16).

### 2.2 Le service d'accompagnement (SRV, lettre S) : 2 extérieurs, 4 intérieurs

Nom de travail : « le Service ». Un service qui accompagne des enfants et des jeunes, dans ses locaux et là où ils vivent.

| Id | Nom | On y voit | Sorties | Intérieur |
|---|---|---|---|---|
| SRV-01 | Devant le Service | Maison de bourg rénovée, plaque, rampe d'accès, voiture de service | O B7, S D4 | INT-16. **P** |
| SRV-02 | Le jardin (hors grille) | Bacs de potager, cabane à outils, table dehors, haie | porte INT-17 ; bas vers B7 | - |
| INT-16 | Accueil | Comptoir, coin d'attente, jeux, tableau des rendez-vous | S SRV-01, portes INT-17, 18, 19 | |
| INT-17 | Salle d'activités | Grande table, tapis, étagères de jeux | INT-16, jardin | |
| INT-18 | Atelier | Établi, outils rangés, cuisine d'apprentissage | INT-16 | |
| INT-19 | Bureau | Bureau, téléphone, classeurs. **Point de retour** de l'éducatrice | INT-16 | |

**Les lieux où elle se rend** (aucun écran nouveau) : les maisons (2.3), l'école des Tilleuls (INT-06), le collège (voir ci-dessous), la boulangerie et le marché (apprendre à acheter seul), l'arrêt de car COL-01 (apprendre un trajet), le parc, la mairie, la base de loisirs (sortie).

**Les lieux du collège dont elle a besoin** (aucun écran nouveau, seulement l'accès : voir la section 4) :

| Pour | Écrans | Épisodes de `22` |
|---|---|---|
| Accueillir, parler à la vie scolaire et à la direction | COL-A0H (hall), COL-VS, COL-A02 | 3, 6 |
| Les casiers | COL-A0E (couloir A, bas, est) | 6 |
| Le CDI, lieu calme | COL-A04 | 6 |
| Le self | COL-SELF | 6 |
| Le gymnase et le plateau sportif (prêtés au club hors des cours : à vérifier) | COL-GYM, COL-04 | 12 |
| La visite des CM2 | le hall et les couloirs du bas du bâtiment A (COL-A0H, A0O, A0E) | 15 |

Toujours sur rendez-vous et accompagnée du jeune. Elle n'entre jamais dans une salle pendant un cours.

**Variantes d'écran demandées par `22`** (aucun écran nouveau) : le mur des dessins et le tableau du projet sur INT-16 ; le stand de la fête sur BOURG-04. L'intérieur du car dépend de la question 11.

### 2.3 Maisons et lieux de vie : 2 extérieurs, 9 intérieurs

Qui habite où n'est pas décidé. Les maisons portent une lettre. Les données disent seulement « maison de départ de tel personnage = telle lettre ».

**Quartier des Écoles (QUA, lettre Q)**

| Id | Nom | On y voit | Sorties | Intérieur |
|---|---|---|---|---|
| QUA-01 | Rue des Écoles | Maisons mitoyennes, jardinets, boîte à livres | O COL-01, E C1, N QUA-02 | Maison A |
| QUA-02 | Impasse du Verger | Maison avec jardin, pommier, haie trouée | S QUA-01, E C3 | Maison C |

**Les maisons**

| Maison | Où | Écrans | Rôle |
|---|---|---|---|
| A | QUA-01 | INT-20 pièce de vie, INT-21 chambre | Lieu de vie possible. À pied du collège |
| B | COT-02 (lotissement) | INT-22 pièce de vie, INT-23 chambre | Lieu de vie possible. Trajet en car ou à pied |
| C | QUA-02 | INT-24 pièce de vie, INT-25 chambre. Jardin sur l'écran extérieur | Lieu de vie possible. Jardin avec passage bas |
| D | BOURG-02, au-dessus d'un commerce | INT-26 appartement | Lieu de vie possible. Sans jardin |
| E | COT-04 (l'impasse) | INT-27 pièce de vie | Domicile visité par l'éducatrice |
| F | MOU-02 (Moulin-Neuf) | INT-28 pièce de vie | Domicile visité, loin du bourg |

Toutes les chambres partagent un plan. Toutes les pièces de vie en partagent deux. Seuls les meubles et les couleurs changent.

**La maison de Rouxy** est l'une des maisons A à C, avec une lettre dans les données (la maison D n'a pas de jardin, or la chatière donne sur le jardin). Elle n'a aucun écran nouveau :

| Id | Nom | On y voit | Sorties |
|---|---|---|---|
| Pièce de vie de sa maison (INT-20, 22 ou 24 selon la lettre) | La maison de Rouxy | Le panier dans un coin, la gamelle, un paillasson, des pantoufles. Une chatière dans la porte du jardin | Porte de la rue ; chatière (bas) vers le jardin |
| (même pièce, dans le coin) | Le panier | Un panier et un coussin. Rouxy s'y couche : « zzz ». C'est son **point de retour** et le début et la fin de chaque épisode | - |
| Écran extérieur de la maison (QUA-01, COT-02 ou QUA-02) | Le jardin | Pelouse, un trou dans la haie, une pantoufle oubliée | Chatière (bas) vers la maison ; trou dans la haie (bas) vers la rue |

### 2.4 Les lieux de Rouxy : 10 extérieurs (hors la maison, voir 2.3)

**Parc de la Vère (PRC, lettre P)**

| Id | Nom | On y voit | Sorties |
|---|---|---|---|
| PRC-01 | Entrée du parc | Grille ouverte, kiosque, allée, bancs | N B3, O B8, E PRC-02 |
| PRC-02 | Grande pelouse | Aire de jeux, bassin, saule, la Vère au sud | O PRC-01 ; bas S RIV-03 (gué) ; E L1 (plus tard) |

**Rive sud (RIV, lettre R)**

| Id | Nom | On y voit | Sorties |
|---|---|---|---|
| RIV-01 | La passerelle | Passerelle sur la Vère, sentier de berge, roseaux | N B8, E RIV-02 |
| RIV-02 | Le terrain vague | Grillage soulevé, palettes, herbes hautes, vieille remorque | O RIV-01, E RIV-03 |
| RIV-03 | Le vieux verger | Pommiers, cabane effondrée, gué | O RIV-02 ; bas N PRC-02 |

**Arrière-cours (ARC, hors grille)**

| Id | Nom | On y voit | On y entre par |
|---|---|---|---|
| ARC-01 | Cour de la boulangerie | Sacs de farine, caisses, chat sur le mur | bas en B2 ; bas vers ARC-02 |
| ARC-02 | Cour aux fils à linge | Linge, bacs à fleurs, vélo | bas en B7 ; bas vers ARC-01 |
| ARC-03 | Derrière la mairie | Remise du marché, étals rangés | bas en B4 |
| ARC-04 | La cachette de Rouxy | Terre meuble sous un vieux saule, trous de creusage, une vieille boîte cabossée. Les trésors sont posés un à un, bien visibles | bas en B8 (lavoir) |

Les arrière-cours forment « l'envers du bourg » : Rouxy va de B2 à B7 sans passer par la rue. La cachette (ARC-04) est un écran à part : c'est la collection de Rouxy, sans liste ni texte. Elle compte pour décembre (épisode 2 ou 3 de `23`).

**Le passage de la berge (BRG, hors grille).** Réservé au chien, il relie le lavoir au vieux moulin le long de la Vère (épisode 12 de `23`). **Mise à jour 3 de Rouxy : rien à construire pour décembre.**

| Id | Nom | On y voit | On y entre par |
|---|---|---|---|
| BRG-01 | La berge basse | Berge sous les saules, roseaux, une buse, une planche sur un fossé, la Vère à droite | bas en B8 (lavoir) ; bas en MOU-03 (vieux moulin) |

**La règle technique du passage bas.**
- Un cinquième type de case s'ajoute à `libre`, `solide`, `porte`, `eau` : **`bas`**.
- Pour le chien, une case `bas` est libre. Pour les trois autres, elle est solide. C'est un seul test de plus dans la routine de collision.
- Une porte ou une sortie de bord posée sur des cases `bas` devient donc, sans rien ajouter, un passage réservé au chien.
- Le passage se voit toujours : un trou sombre au pied de la haie, un dessous de banc, une buse sous la route, un grillage soulevé, une chatière. Cinq dessins, les mêmes partout.
- Largeur : 2 cases, comme tout passage (règle 6). Deux cases libres derrière (règle 8).
- Si un humain pousse contre un passage bas, une seule boîte : « Trop bas pour toi. »
- Des passages bas sont aussi posés dans les écrans de la version 1 : fossés de la D12 (D12-03, D12-06), haies du lotissement, lavoir de BOURG-08. Les sorties de ces écrans ne changent pas.

### 2.5 Les lieux communs

| Lieu | Écran | Ce qui s'y passe pour les quatre |
|---|---|---|
| Place de la Mairie | BOURG-04 | Le carrefour de tous. Fontaine au centre |
| Marché du samedi | BOURG-04 | Étals le samedi matin (section 7) |
| Boulangerie | BOURG-02, INT-05 | Humains à l'intérieur. Rouxy attend dehors, près d'un anneau |
| Parc | PRC-01, PRC-02 | Mercredi, soir, week-end |
| Arrêt de car | COL-01 | Matin et fin d'après-midi |

Sur chaque lieu commun, **une des 4 places de personnage est réservée à un autre héros** qui passe. C'est ainsi que les quatre se croisent.

---

## 3. La grille du monde mise à jour

Nord en haut. Nouveaux écrans : `K` collège, `Q` quartier, `S` service, `P` parc, `R` rive sud. `-` et `|` : passage. `~` : ouvert plus tard. `:` : passage bas. `.` : pas d'écran.

```
     A    B    C    D    E    F    G    H    I    J    K
1    .    .    K5 - K3 - K2   Q2 - C3 - C4   F5 - F6 - F8
                    |    |    |    |    |    |    |    |
2    O3 - O4   .    K4   K1 - Q1 - C1 - C2 ~ F3 - F4 ~ F7
     |    |              |         |         |    |
3    O1 - O2   .    .    B6 - B4 - B7 - S1   F1 - F2   .
     |                   |    |    |    |    |
4    D1 - D2 - D3 - B5 - B1 - B2 - B3 - D4 - D5 - D6 - D7
     |                        |    |         |
5    M1 - M2   .    .    .    B8 - P1 - P2 ~ L1 - L2 - L3
     |    |                   |         :    |         |
6    M3 - M4   .    .    .    R1 - R2 - R3   L4 - L5 - L6
```

Hors grille : le jardin du Service (SRV-02), les quatre arrière-cours (dont la cachette ARC-04), la berge (BRG-01, plus tard), tous les intérieurs.

**Sorties ajoutées à des écrans de la version 1** (8) : B6 nord (collège), C1 ouest et C3 ouest (quartier), B7 est et D4 nord (Service), B3 sud et B8 est (parc), B8 sud (passerelle). Plus tard : L1 ouest.

**Trois nouvelles boucles** : bourg, collège, quartier, lotissement, ruelle ; bourg, parc, bord de Vère ; ruelle, Service, D12, sortie est.

**Totaux**

| Zone | Jeu complet : ext. | int. | 15 décembre : ext. | int. |
|---|---|---|---|---|
| Bourg | 8 | 8 | 8 | 4 |
| Lotissement, D12, Ormes, Moulin-Neuf, lac, forêt | 33 | 7 | 0 | 0 |
| Collège | 5 | 29 | 3 | 10 |
| Quartier des Écoles et maisons | 2 | 9 | 1 | 3 |
| Service | 2 | 4 | 2 | 3 |
| Parc | 2 | 0 | 2 | 0 |
| Rive sud | 3 | 0 | 0 | 0 |
| Arrière-cours, cachette et berge | 5 | 0 | 2 | 0 |
| **Total** | **60** | **57** | **18** | **20** |

- **Jeu complet : 117 écrans.** À 420 octets l'écran, environ 49 Ko. La cartouche de 1 Mo le permet (décision de `01` : le texte et les dessins dépassent 512 Ko).
- **15 décembre : 38 écrans** (37 avant l'ajout de la cachette de Rouxy). Collège : COL-01, 02, 03, puis A0H, A0E, A1H, A1O, VS, A04, A11, A12, SELF, WC. Le bâtiment B et le gymnase sont visibles mais fermés (« Pas de cours ici cette semaine. »). Maisons : **un seul écran par maison utilisée** : la chambre pour l'élève, la pièce du panier pour Rouxy. La pièce de vie attend. Service : accueil, salle d'activités, bureau, jardin. Rouxy : la cachette. Bourg : les intérieurs dont l'aventure du gendarme a besoin.
- **Si le temps manque**, on retire dans cet ordre : l'arrière-cour ARC-01 (la cachette reste), le jardin du Service, une maison, le CDI, BOURG-05. **BOURG-08 reste dans le lot de décembre** : l'épisode 3 de Rouxy y place le passage vers la cachette et la première odeur violette. Plancher : environ 30 écrans (28 avant le maintien de BOURG-08 et l'ajout de la cachette).
- Avertissement : au 17 novembre, un seul écran existe et le format des cartes (ticket T06) est à refaire. 38 écrans en quatre semaines est une cible haute.

---

## 4. Qui va où

`oui` : libre. `rdv` : seulement quand une mission ou un rendez-vous y mène. `tard` : dans une mise à jour. `non` : fermé, avec une raison visible.

| Zone | Gendarme | Élève | Éducatrice | Rouxy |
|---|---|---|---|---|
| Bourg (dehors) | oui | oui | oui | oui |
| Commerces, mairie | oui | oui | oui | non (1) |
| Brigade | oui | accueil seul (2) | accueil seul (2) | non (1) |
| École des Tilleuls | rdv | non (3) | rdv | non (1) |
| Collège, dehors | rdv (4) | oui, aux heures (5) | rdv (4) | parvis seul (6) |
| Collège, dedans | rdv (4) | oui | rdv, accompagnée : bâtiment A du bas, CDI, self, gymnase, plateau (4 bis) | non (6) |
| Quartier, lotissement | oui | oui | oui | oui |
| Maisons | rdv | sa maison de départ | rdv | sa maison de départ |
| Service | accueil seul | accueil seul (7) | oui | jardin, par le passage bas |
| Parc | oui | oui | oui | oui |
| Rive sud | tard | tard | tard | oui |
| Arrière-cours et cachette | non (8) | non (8) | non (8) | oui |
| Berge (passage bas) | non (8) | non (8) | non (8) | tard (mise à jour 3) |
| D12, hameaux | oui, en voiture | tard, en car (9) | tard, voiture de service | fossés, tard (10) |
| Lac, forêt | oui, par chapitre | tard, sortie scolaire | tard, sortie | tard |

Les raisons, telles que le jeu les donne (une seule boîte, ou un pictogramme pour Rouxy) :
1. Panneau « chien barré » sur la porte. Rouxy s'assoit et attend. Aucun texte.
2. « Le bureau est réservé aux gendarmes. »
3. « Tu n'es plus à l'école primaire ! »
4. Au portail : « Visiteurs : sonnez. » On entre accompagné jusqu'à la vie scolaire (à vérifier).
4 bis. L'éducatrice entre avec le jeune, sur rendez-vous, et jamais dans une salle pendant un cours. Le gymnase prêté au club hors des cours reste « (à vérifier) ».
5. Hors des heures, la grille est fermée : « Le collège est fermé. » Pendant la journée : « On sort à la fin des cours. » (à vérifier selon les règles de sortie).
6. Un adulte au portail fait non de la tête. Un passage bas vers le plateau sportif peut devenir un lieu secret de coffre rare.
7. « C'est sur rendez-vous. »
8. « Trop bas pour toi. »
9. « C'est trop loin à pied. » Le car part de COL-01 et s'arrête à COT-01 et à l'abribus de D12-01. Le trajet se joue tout seul.
10. Hors du bourg, la route n'a pas de trottoir : Rouxy s'arrête au panneau et fait demi-tour.

**Points de départ**

| Personnage | Départ | Point de retour |
|---|---|---|
| Gendarme | BOURG-01, devant la brigade (inchangé) | Bureau INT-02 |
| Élève | La chambre de sa maison de départ. Puis à pied ou en car jusqu'à COL-01 | Sa chambre, et l'agenda en fin de journée |
| Éducatrice | SRV-01, devant le Service | Bureau INT-19 |
| Rouxy | Son panier, dans sa maison de départ. Sortie par une chatière (passage bas) | Son panier |

La partie se garde automatiquement (carton d'épisode, coffre, fin de mission) et à la main depuis le carnet (`02`, partie 8) : ces lieux ne sont que des **points de retour**. La maison de départ de chacun est une simple lettre dans les données. Proposition par défaut, sans rien dire des liens : à décider (question 3).

---

## 5. Le collège en détail

### Légende (en plus de celle du level design)

| Signe | Sens | Signe | Sens |
|---|---|---|---|
| `G` | grille (bloque) | `g` | portail ouvert (libre) |
| `p` | sol de cour (libre) | `v` | râtelier à vélos (bloque) |
| `e` | groupe d'élèves dessiné (bloque, récréation seulement) | `c` | banc (bloque) |
| `n` | plaque de salle, sur le mur | `i` | plan ou panneau à examiner |
| `C` | guichet (bloque, on parle avec A) | `S` | escalier (porte vers l'autre niveau) |
| `k` | casiers (bloque) | `:` | hors du bâtiment (bloque) |
| `r` | rampe du self (bloque) | `d` | dépose-plateaux (bloque) |
| `t` | table (bloque) | `>` `<` `^` | flèche au sol (libre) |
| `a` | borne du badge (bloque) | `h` | personnage |

### Écran 1 : COL-02, portail et cour

```
    01234567890123456789
 0  HTTTTTTTTTTTTTTTTTTH
 1  HTTTTTTTTTTTTTTTTTTH
 2  HBBBBBBEEEEEEBBBBBBH
 3  HBFFBFFBBPPBBFFBFFBH
 4  HBFFBFFBBPPBBFFBFFBH
 5  H.pppppppppppppppp.H
 6  H.ppppppppppppppppAH
 7  Hcppeeppppppppeepp.H
 8  H.ppeeppppppppeeppcH
 9  ppppppppppppppppp..H
10  pppppppppppppppppA.H
11  Hvvvvppppppppppcpp.H
12  Hvvvvpppppppppppp..H
13  H.AA.pppppppppp.AA.H
14  H.AA.pppppppppp.AA.H
15  GGGGGGGGGggGGGGGGGGG
16  ....sssssppsssss....
17  ....sssssppsssss....
```

- Sorties : sud (colonnes 9-10) vers le parvis, par le portail ; ouest (lignes 9-10) vers le préau.
- Repère unique : le portail. La façade du haut est le self (enseigne avec le pictogramme « couverts »).
- Le garage à vélos est à gauche. Un surveillant se tient à droite du portail, colonne 13, ligne 12.
- Les deux groupes `e` n'existent qu'à la récréation et à midi. Les allées restent libres.

### Écran 2 : COL-A0H, hall et vie scolaire

```
    01234567890123456789
 0  BBBBBBBBBBBBBBBBBBBB
 1  BnnnnnnBiiiiBBBnnBBB
 2  BFFFFPPBiiiiBBSSSSBB
 3  BCCCCPPBiiiiBBSSSSBB
 4  B..................B
 5  B..h...............B
 6  B..................B
 7  B..................B
 8  ....................
 9  ....................
10  B..................B
11  B.cc............cc.B
12  B..................B
13  B..................B
14  BFFFBFFFB..BFFFBFFFB
15  BBBBBBBBB..BBBBBBBBB
16  ::::::::B..B::::::::
17  ::::::::B..B::::::::
```

- Sorties : sud (colonnes 9-10) vers le préau ; ouest et est (lignes 8-9) vers les couloirs.
- À gauche : le guichet de la vie scolaire (plaque « VIE SCO ») et sa porte. L'adulte repère se tient devant, ligne 5.
- Au centre : le plan du collège et le panneau des absences. On les examine depuis la ligne 4.
- À droite : l'escalier, avec la plaque « 1 ». Monter dessus mène au palier, sur la même case.
- Le palier COL-A1H a exactement ce plan : la porte de gauche devient la salle des professeurs, le plan reste au centre, la sortie du bas devient une baie vitrée.

### Écran 3 : COL-A1O, un couloir et ses salles

```
    01234567890123456789
 0  BBBBBBBBBBBBBBBBBBBB
 1  BBBnnBBBBnnBBBBnnBBB
 2  BFBPPBFFBPPBFFBPPBFB
 3  BFBPPBFFBPPBFFBPPBFB
 4  B..................B
 5  B..................B
 6  B..................B
 7  B.....h............B
 8  B...................
 9  B...................
10  B..................B
11  BiikkkkkkcckkkkkkkkB
12  BFFFBFFFBFFFBFFFBFFB
13  BBBBBBBBBBBBBBBBBBBB
14  ::::::::::::::::::::
15  ::::::::::::::::::::
16  ::::::::::::::::::::
17  ::::::::::::::::::::
```

- Sortie : est (lignes 8-9) vers le palier. Le bout ouest est fermé.
- Trois portes, de gauche à droite : A11, A12, A13. La plaque est au-dessus de chaque porte.
- Repère unique de ce couloir : l'affiche `i`, en bas à gauche.
- Le sol est uni : on est à l'étage. Au rez-de-chaussée, le couloir A0O a le même plan avec un sol en damier, et les portes A01, A02, A03.

### Écran 4 : COL-SELF, le self

```
    01234567890123456789
 0  BBBBBBBBBBBBBBBBBBBB
 1  BiiBBBBBBBBBBBBBBBBB
 2  BaarrrrrrrrrrrrBddBB
 3  B>>>>>>>>>>>>>>....B
 4  B^.................B
 5  B^.tttt..tttt..tt..B
 6  B^.tttt..tttt..tt..B
 7  B^.................B
 8  B^......h..........B
 9  B^.tttt..tttt..tt..B
10  B^.tttt..tttt..tt..B
11  B^.................B
12  B^<<<<<<<<.........B
13  B..................B
14  BBBBBBBBB..BBBBBBBBB
15  BBBBBBBBB..BBBBBBBBB
16  ::::::::B..B::::::::
17  ::::::::B..B::::::::
```

- Entrée et sortie : en bas (colonnes 9-10), depuis la cour.
- Le sens ne change jamais : on suit les flèches à gauche, on passe le badge (`a`), on longe la rampe, on s'assoit, on pose son plateau (`d`), on sort.
- Le menu du jour est affiché en pictogrammes (`i`), en haut à gauche.
- À midi, des élèves assis sont dessinés dans le décor des tables. Deux ou trois vrais personnages au plus.

### Une journée type

| Étape | Trajet | Changements d'écran |
|---|---|---|
| Arrivée | COL-01, COL-02 (portail), COL-03 (préau) | 2 |
| Monter en classe | COL-03, A0H, A1H, A1O, salle A12 | 4 |
| Cours suivant, même couloir | A12, A1O, A13 | 2 |
| Récréation | A13, A1O, A1H, A0H, COL-03 | 4 |
| Cours dans l'autre aile | COL-03, A0H, A1H, A1E, A15 | 4 |
| Aller au self | A15, A1E, A1H, A0H, COL-03, COL-02, SELF | 6 |
| Cours de l'après-midi au bâtiment B | SELF, COL-02, COL-03, B0C, B02 | 4 |
| Le plus long trajet entre deux cours | A12 à B11 : A1O, A1H, A0H, COL-03, B0C, B1C, B11 | 7 |
| Sortie | B02, B0C, COL-03, COL-02, COL-01 | 4 |

Entre deux cours : **2 à 4 écrans le plus souvent, jamais plus de 7** (environ 25 secondes de marche). Une journée complète fait environ 35 changements d'écran. Le premier jour, un adulte ou un élève guide marche devant.

---

## 6. Se repérer

**Le numéro de salle : une lettre, deux chiffres. Toujours.**

| Partie | Sens | Exemple : A12 |
|---|---|---|
| Lettre | Le bâtiment | Bâtiment A |
| Premier chiffre | Le niveau : 0 en bas, 1 en haut | À l'étage |
| Second chiffre | Le rang de la porte, de gauche à droite sur tout le niveau | Deuxième porte |

- Les numéros se lisent comme une ligne de texte : 01, 02, 03 dans le couloir ouest, 04, 05, 06 dans le couloir est.
- A12 est au-dessus de A02. Qui connaît le bas connaît le haut.
- Les lieux sans numéro ont un **pictogramme fixe** de 16×16 : self, toilettes, infirmerie, CDI, vie scolaire, gymnase, sortie, escalier.

**Les couleurs.** Une couleur par bâtiment : A bleu, B orange, self et gymnase vert. Elle est sur le bandeau du mur, sur la plaque et sur le plan. La couleur n'est jamais le seul indice : la lettre est toujours écrite.

**Le niveau.** Sol en damier en bas, sol uni en haut. Grand chiffre à chaque escalier.

**Un repère par écran** (règle 1 de la version 1) : la plante, l'affiche, la fontaine à eau, l'horloge. Il ne bouge jamais, d'un jour à l'autre ni d'un épisode à l'autre.

**Le plan du hall.** On l'examine avec A. Il s'ouvre en plein écran : chaque écran du collège est une case de couleur, avec ses numéros. Un point clignote : « Tu es ici ». La salle du prochain cours est encadrée. Deux pages : niveau 0, niveau 1.

**Le plan dans l'agenda.** C'est le même écran, ouvert avec Start, partout et à tout moment. L'agenda dit « Maintenant : Maths, A12 » et le plan encadre A12.

**Le panneau des absences**, à côté du plan : c'est là qu'on apprend un changement de salle ou une absence. Rien ne change dans le collège sans que ce panneau le dise.

**Aide réglable (ajout proposé).** Des flèches au sol vers le prochain cours, que l'on peut allumer ou éteindre dans les options. Allumées par défaut le premier jour.

---

## 7. Le temps dans le monde

- **Pas d'horloge qui tourne.** Le temps avance par « moments », quand l'histoire ou l'agenda le dit. Personne n'est jamais en retard parce qu'il a marché lentement.
- **Saison** : une par épisode, déclarée dans les données de l'épisode. Mêmes cartes, autres palettes (règle 5 de la version 1).
- **Jour de la semaine** : déclaré par l'épisode, qui l'impose pendant qu'il se joue. Le compteur commun (`02`, partie 9) n'avance qu'en promenade libre. Il sert au marché (samedi) et au mercredi après-midi libre.
- **Jour, soir, nuit** : trois jeux de palettes, comme en version 1. Le collège ne se joue que de jour. En hiver, l'arrêt de car du matin est en palette « soir » : il fait encore sombre.

| Lieu | Ce qui change | Quand |
|---|---|---|
| Place (BOURG-04) | Quatre étals, un marchand, des paniers | Samedi matin |
| Cour (COL-02, COL-03) | Vide ; pleine ; rangs sous le préau | Cours ; récréation et midi ; sonnerie |
| Couloirs | Vides ; sacs le long du mur et portes ouvertes | Cours ; intercours |
| Self | Fermé (rideau baissé) ; ouvert et plein | Hors midi ; midi |
| Portail | Fermé ; ouvert avec un surveillant | Cours ; entrées et sorties |
| Arrêt de car | Le car est là ; l'abri est vide | Matin et fin d'après-midi ; le reste du temps |
| Parc | Enfants à l'aire de jeux ; promeneurs ; vide | Mercredi et week-end ; soir ; nuit |
| Service | Jardin utilisé ; volets fermés | Beau temps ; soir et week-end |

**Une cour pleine avec 4 personnages.** La foule est dans le décor, pas dans les personnages.
1. **Des groupes d'élèves dessinés en tuiles** (2×2 cases, type solide). Ils ne coûtent aucune place de personnage.
2. **Deux images par groupe**, échangées en mémoire vidéo comme l'eau du lac : toute la cour remue d'un seul coup.
3. **Des variantes d'écran** : la même carte, plus une courte liste « à tel moment, telle case devient tel bloc ». Vide et pleine partagent la même grille.
4. **Trois vrais personnages** qui marchent ou parlent, plus le héros. Un seul sert à l'histoire.
5. **Le son** : brouhaha, ballon, sonnerie. Et des objets : sacs posés, ballon.
6. **Les allées restent les mêmes** : la foule ne bouche jamais un passage. Le chemin appris dans la cour vide marche dans la cour pleine.

La même méthode sert au marché, au self et à l'aire de jeux.

---

## 8. Budget de dessin

Limite : 192 tuiles par jeu. Les 10 tuiles de passages bas entrent dans l'« extérieur commun », qui passe de 48 à 58 tuiles. Le pire cas de la version 1 (le bourg) passe de 168 à 178.

| Nouveau jeu de tuiles | Sert à | Repris | À dessiner | Total |
|---|---|---|---|---|
| Collège, dehors | COL-01 à 05 | 58 (commun) | 116 : façades 40, grille 8, préau 8, sols et tracés 12, vélos 6, abri 8, car 12, bancs et paniers 6, foule 16 | 174 |
| Collège, bâtiment A | Hall, couloirs A, salles A, vie scolaire | 64 (intérieur commun) | 106 : sols 8, murs 8, portes 6, casiers 8, escalier 8, pictogrammes 32, plan 6, classe 18, CDI 8, infirmerie 4 | 170 |
| Collège, bâtiment B et vie collective | Couloirs B, salles spécialisées, self, gymnase, vestiaires, toilettes | 64 + 46 du bâtiment A | 70 : sciences 8, technologie 8, arts 8, musique 8, self 16, gymnase 16, vestiaires et toilettes 6 | 180 |
| Quartier et Service, dehors | QUA, SRV | 58 + 40 (lotissement) | 56 : façade du Service 24, jardin 16, maisons 16 | 154 |
| Parc, rive, arrière-cours | PRC, RIV, ARC | 58 + 16 (rivière) | 104 : parc 40, berge 8, terrain vague 32, arrière-cours 24 | 178 |
| Service et maisons, dedans | INT-16 à 28 | 64 | 88 : Service 40, maisons 48 | 152 |
| Passages bas | Tous les extérieurs | - | 10 | - |

- **6 jeux de tuiles nouveaux**, soit 14 avec ceux de la version 1. **Environ 550 tuiles à dessiner** pour le décor.
- **Pour le 15 décembre** : 4 jeux (collège dehors, bâtiment A avec le self, parc, Service et maisons dedans), environ 300 tuiles. Le Service et le quartier, dehors, empruntent le jeu du bourg.
- **Les numéros de salle ne coûtent rien** : les plaques sont écrites avec la police, qui reste toujours chargée.
- **Les couleurs de bâtiment ne coûtent aucune tuile** : c'est la palette d'accent. Mais l'outil n'en permet qu'une par zone. Il faut pouvoir la choisir par écran (question 8).
- Les personnages nouveaux (élèves, professeurs, jeunes du Service, Rouxy) ne sont pas comptés ici.

---

## 9. Un collège adaptable à un vrai établissement

**Les fichiers à remplacer**, dans un dossier `donnees/college/` :

| Fichier | Contenu |
|---|---|
| `batiments.txt` | Lettre, nom court, couleur, nombre de niveaux |
| `salles.txt` | Numéro affiché (4 signes au plus), type de salle, couloir, rang de la porte |
| `ecrans/*.txt` | Les grilles 20×18 des cours et des couloirs |
| `emploi-du-temps.txt` | Jour, heure, matière, salle, nom du professeur |
| `horaires.txt` | Sonneries, récréations, heure du self |
| `textes.txt` | Nom du collège, noms des lieux, rôles des adultes repères |

**Ce que cela impose à la conception.**
1. **Des gabarits, pas des écrans uniques.** Couloir à 1, 2 ou 3 portes ; hall ; palier ; une salle type par sorte (banalisée, sciences, technologie, arts, musique). Un vrai collège se compose en assemblant ces gabarits.
2. **Aucun numéro dans les dessins.** Plaques, plan du hall et agenda sont fabriqués à partir de `salles.txt`.
3. **Les scripts ne nomment jamais une salle.** Ils disent « la salle du cours en cours », « la salle du cours suivant », « la vie scolaire ». L'emploi du temps fait le lien.
4. **Le plan du hall est calculé**, pas dessiné : une case par écran, rangée par bâtiment et par niveau.
5. **On reproduit l'ordre, pas les mesures.** Quel bâtiment, quel niveau, quelle porte après quelle porte, quel repère au coin. Pas les distances réelles.
6. **Limites à annoncer** : 4 bâtiments, 3 niveaux, 3 portes par écran de couloir, portes sur un seul côté. Un couloir réel à deux côtés devient deux écrans.
7. **Les données d'un vrai établissement ne vont pas dans le dépôt public.** Elles vivent dans un dossier privé, ignoré par git, choisi au moment de fabriquer la cartouche. Le dépôt ne contient que le collège fictif.
8. Les textes des scènes (imprévus, adultes repères) doivent rester vrais quel que soit le plan : ils parlent de rôles, pas de lieux précis.

---

## 10. Questions ouvertes pour l'auteur

1. **Noms.** *Réglée.* Le Service s'appelle « Service de la Vère », surnom « la Maison bleue » (proposition de `22`). Le collège n'a pas de nom dans les textes : le nom vit dans `textes.txt`. Il reste à vérifier qu'aucun établissement réel ne porte ces noms.
2. **Taille du collège.** 5 écrans dehors et 29 dedans, sur deux bâtiments et deux niveaux : est-ce la bonne taille pour « s'y perdre un peu » sans décourager ?
3. **Maisons de départ.** Quelle lettre pour l'élève, l'éducatrice et Rouxy ? Ce choix dit qui prend le car, et il touche aux liens entre les personnages.
4. **Cible du 15 décembre.** 38 écrans, ou le plancher d'environ 30 ? Le bâtiment B et le gymnase fermés au début, est-ce acceptable ?
5. **Sorties ajoutées** à huit écrans de la version 1 : d'accord ? L'école (B6) devient le passage vers le collège.
6. **Rouxy au collège.** Interdit, sauf un passage secret vers le plateau sportif plus tard : oui ou non ?
7. **La cour pleine** peut inquiéter. Faut-il une option « cour calme » (moins de groupes, moins de bruit), ou le coin calme suffit-il ?
8. **Couleur par bâtiment** : *réglée.* L'outil de dessin évolue : une palette d'accent par écran (ticket moyen, nécessaire au collège de décembre).
9. **Numéros de salle.** Le modèle « A12 » convient-il, ou préfère-t-on des numéros à trois chiffres (« 102 ») comme dans beaucoup de collèges (à vérifier) ?
10. **Flèches au sol** vers le prochain cours : aide utile, ou trop de guidage ?
11. **Le car scolaire** : un trajet joué tout seul, comme la voiture de la brigade. Veut-on un écran « dans le car » pour s'y préparer aussi ?
12. **Le Service.** Un jardin et un atelier lui donnent du caractère, mais est-ce fidèle au métier ? À confronter au document de recherche.
13. **Règle des 4 personnages** : *réglée.* Le héros est compris dans les 4 : le héros, plus trois autres, dont au plus un autre personnage jouable.
14. **Écrans hors grille et bâtiment à plusieurs écrans** : deux exceptions aux règles de la version 1. Acceptées ?

## Sources

Aucune source en ligne. Documents du dépôt utilisés : `docs/v2/00-cadre.md`, `docs/README.md`, `docs/04-level-design.md`, `docs/03-bible-narrative.md`, `docs/05-direction-artistique.md`, `docs/07-technique.md`, `docs/reprise-jalon-1.md`.
