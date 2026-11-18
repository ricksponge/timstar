# V2 - 04 - Le monde commun

Ce document donne la carte que les quatre aventures utilisent. Le cadre (`00-cadre.md`) fait foi. La carte de la version 1 (`docs/04-level-design.md`) reste la base : ses règles de construction d'un écran s'appliquent ici sans changement.

**Troisième mise à jour du 17 novembre 2026, le soir : on entre chez les grands-parents** (INT-20 et INT-29, partie 2.4 ; coût pour le 15 décembre, partie 3.3).

**Mis à jour le 17 novembre 2026 : le jeu se passe au Plessis-Robinson.** *Seconde mise à jour du même jour : les prénoms de la famille sont posés, et chaque personnage a maintenant son lieu (`00-cadre.md`, « Qui est qui »). Les sept maisons A à G sont attribuées (partie 2.4). Aucun écran nouveau : la famille remplit des lieux qui existaient déjà.* La commune rurale n'est plus le lieu du jeu ; elle reste le village où le gendarme est affecté. Il y a donc **deux endroits**, reliés par un trajet.

Le nom de la ville est réel. Quelques recherches en ligne ont servi à rendre son allure crédible (sources en fin de document) ; elles sont reformulées, et ce qui n'a pas pu être confirmé est marqué « (à vérifier) ». **Tous les lieux précis du jeu sont inventés** : rues, places, parc, service, commerces. Le collège est fictif et n'a pas de nom. Ce qui touche au fonctionnement réel d'un collège ou d'un service est marqué « (à vérifier) » et relève des documents de recherche.

---

## 1. Les deux endroits en dix lignes

1. **La ville : Le Plessis-Robinson** (Hauts-de-Seine, Île-de-France), au sud de Paris, environ 30 000 habitants (à vérifier). C'est le lieu principal : Timothée, l'éducatrice et Rouxy y vivent.
2. Son allure : une ville-jardin. Des maisons mitoyennes à façades colorées et des jardinets, des immeubles de quelques étages, beaucoup d'arbres, un étang, des bois juste à côté, un tramway récent et des bus.
3. Dans la ville : un **centre commerçant** autour d'une grande rue et d'une place de marché, un **collège**, un **quartier de maisons**, le **service** d'Émilie, un **parc avec son étang**, des **jardins partagés**, et les lieux de Rouxy.
4. **Le village : Saint-Aubin-sur-Vère**, commune rurale inventée, à une vingtaine de minutes en voiture (à vérifier : la distance n'est pas fixée, et ne doit pas l'être). C'est la brigade du gendarme.
5. Le village **ne change pas** : les 41 écrans extérieurs et les 15 intérieurs de la version 1 sont gardés tels quels, identifiants compris. **Aucune sortie ne leur est ajoutée.** Les quatre écrans du bourg et les deux intérieurs de la brigade déjà codés sont les siens.
6. Le gendarme habite la ville et travaille au village. Il fait le **trajet** matin et soir : une transition jouée toute seule, en voiture, sans écran de route.
7. Les trois autres personnages ne vont au village que par exception : une sortie scolaire, une sortie du service, une visite de la brigade.
8. Dans la ville, derrière les façades du centre : les **arrière-cours** et la **cachette de Rouxy**, que seul Rouxy connaît.
9. Partout dans la ville : des **passages bas** (trous de haie, dessous de bancs, buses, grillages soulevés) que seul un chien emprunte. Le village, lui, n'en a aucun : Rouxy n'y va pas.
10. Total visé : **131 écrans** (67 extérieurs, 64 intérieurs), dont 75 pour la ville (127 avant les deux maisons de Timothée, 18 novembre). Pour le 15 décembre : cible 41, **plan à 43**.

Deux nouveautés de règle, seulement :
- un **bâtiment à plusieurs écrans** (le collège) : ses couloirs se touchent par les bords, comme des écrans extérieurs ;
- des **écrans hors grille** : des extérieurs qu'on atteint par une porte ou un passage, pas par un bord (jardin du service, arrière-cours, cachette de Rouxy, berge).

**Ce que la ville a de plus qu'un village, et qui sert au jeu** (reformulé de recherches, voir les sources) : une ville-jardin récompensée pour son centre reconstruit, aux façades colorées et aux styles mêlés ; un étang d'environ 3 hectares et une promenade au bord de l'eau ; de grands parcs et des bois à la lisière de la commune ; une maison des arts sur une place ; une grande rue commerçante avec une horloge et une brasserie ; un tramway mis en service en 2023, qui relie quatre communes et donne des correspondances vers un RER et un autre tramway. Il n'y a pas de gare dans la commune (à vérifier). Les équipements habituels d'une ville de cette taille (médiathèque, piscine, gymnases, marché couvert, salle de spectacle) sont supposés présents : le jeu n'en montre que ce qu'il lui faut, et sous des noms inventés (à vérifier).

---

## 2. Les zones de la ville et leurs écrans

Sorties : N, S, E, O. **P** = point de stationnement. **bas** = passage bas (chien seulement).

### 2.1 Le centre-ville (CEN, lettre V) : 3 extérieurs, 3 intérieurs

Le cœur commerçant. C'est le carrefour des quatre personnages, comme la place du bourg l'était en version 1.

| Id | Nom | On y voit | Sorties | Intérieur |
|---|---|---|---|---|
| CEN-01 | La Grande Rue | Façades colorées, boulangerie, brasserie, horloge, bancs, logement au-dessus d'un commerce | E CEN-02, O CEN-03 ; bas vers ARC-01 | INT-30 **la boulangerie de tata Virginie**, INT-26 (maison D, son logement au-dessus) |
| CEN-02 | Place du Marché | Mairie, fontaine, halle du marché, kiosque, arbres taillés | O CEN-01, S SRV-01, E CEN-03 (par le mail) ; bas vers ARC-02 et ARC-03 | INT-31 accueil de la mairie, INT-32 médiathèque. **P** |
| CEN-03 | Station du tramway | Quai, abri, poteau d'arrêt, passage piéton, rame à l'arrêt. **Tonton Jean-Claude** conduit la rame | O CEN-01, N COL-01, E QUA-03 | **P** (tramway) |

- La **place du Marché** remplace la place de la Mairie du bourg comme lieu commun des quatre. Marché le samedi matin.
- La **médiathèque** est un second lieu calme, en ville, ouvert à tous les personnages.
- Le logement de la maison D est au-dessus de la boulangerie, dans la Grande Rue, sans jardin : c'est celui de **tata Virginie** et de ses trois enfants (Enzo, Agathe, Louane).
- La **boulangerie** (INT-30) sert aux quatre aventures : le croûton de Rouxy, le pain que Jade apprend à acheter seule (`22`), le pain que Timothée rapporte le soir.

### 2.2 Le collège (COL, lettre K) : 5 extérieurs, 29 intérieurs

Nom de travail : « le collège ». **Il n'a pas de nom dans les textes** (question 1), et il est entièrement fictif, même si la ville est réelle.

**Extérieurs**

| Id | Nom | On y voit | Sorties | Intérieur |
|---|---|---|---|---|
| COL-01 | Parvis et arrêt de bus | Abri, poteau d'arrêt, bus de ville, passage piéton, panneau du collège, garage à vélos | S CEN-03, N COL-02, E QUA-03 | **P** (bus) |
| COL-02 | Portail et cour | Grille, portail, garage à vélos, bancs, façade du self | S COL-01, O COL-03 | COL-SELF |
| COL-03 | Préau et cour du haut | Bâtiment A (bandeau bleu) à gauche, bâtiment B (bandeau orange) à droite, préau, horloge | E COL-02, O COL-05, S COL-04 | COL-A0H, COL-B0C |
| COL-04 | Plateau sportif | Terrain tracé, paniers, façade du gymnase | N COL-03 | COL-GYM |
| COL-05 | Le coin calme | Petit jardin, un arbre, deux bancs, pas de ballon | E COL-03 | - |

Le coin calme est l'endroit où Timothée peut toujours aller dehors. Dedans, c'est le CDI.

**En ville, on vient au collège à pied, à vélo, en bus ou en tramway.** Il n'y a plus de car scolaire de ramassage : la station du tramway est à un écran du parvis, et l'arrêt de bus est sur le parvis. C'est un changement de décor à reporter dans `20` (le « car » devient le « bus ») et dans `21` (la mission du car scolaire reste au village).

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

### 2.3 Le service d'accompagnement (SRV, lettre S) : 2 extérieurs, 4 intérieurs

Nom de travail : « le Service ». Un service qui accompagne des enfants et des jeunes, dans ses locaux et là où ils vivent. Nom proposé par `22` : **« Service de l'Étang »**, surnom **« la Maison bleue »** (volets bleus). Le nom de « Service de la Vère » est abandonné : la Vère est la rivière du village, pas de la ville.

| Id | Nom | On y voit | Sorties | Intérieur |
|---|---|---|---|---|
| SRV-01 | Devant le Service | Maison de ville rénovée aux volets bleus, plaque, rampe d'accès, voiture de service | N CEN-02 | INT-16. **P** |
| SRV-02 | Le jardin (hors grille) | Bacs de potager, cabane à outils, table dehors, haie | porte INT-17 ; bas vers CEN-02 | - |
| INT-16 | Accueil | Comptoir, coin d'attente, jeux, tableau des rendez-vous | S SRV-01, portes INT-17, 18, 19 | |
| INT-17 | Salle d'activités | Grande table, tapis, étagères de jeux | INT-16, jardin | |
| INT-18 | Atelier | Établi, outils rangés, cuisine d'apprentissage | INT-16 | |
| INT-19 | Bureau | Bureau, téléphone, classeurs. **Point de retour** de l'éducatrice | INT-16 | |

**Les lieux où elle se rend** (aucun écran nouveau) : les maisons (2.4), l'école élémentaire du quartier (INT-33), le collège (voir ci-dessous), la boulangerie et le marché (apprendre à acheter seul), la station du tramway et l'arrêt de bus (apprendre un trajet), le parc, la médiathèque, la mairie, les jardins partagés. Pour une sortie à la campagne ou une visite de la brigade, le minibus du service va au village (voir 2.8).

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

**Variantes d'écran demandées par `22`** (aucun écran nouveau) : le mur des dessins et le tableau du projet sur INT-16 ; le stand de la fête sur CEN-02.

### 2.4 Quartier et lieux de vie : 3 extérieurs, 11 intérieurs

**Qui habite où est décidé** (décision de l'auteur, `00-cadre.md`). Les maisons gardent leur lettre : les données disent toujours « maison de départ de tel personnage = telle lettre », et une lettre suffit à tout déplacer.

**Timothée a deux maisons** (décision de l'auteur, 18 novembre ; elle corrige « les quatre héros sous le même toit ») : **chez papa, rue Paul Rivet** (maison **H**, nouvelle lettre : pièce de vie INT-34, chambre INT-35) et **chez maman, square François Rude** (maison **C** : pièce de vie et panier INT-24, chambre INT-25). **Maximilien vit chez papa. Émilie et Rouxy vivent chez maman.** Les deux rues sont réelles, leurs noms sont écrits dans le jeu (même décision que pour le collège). C'est un fait ordinaire : aucun texte ne l'explique ni ne plaint Timothée (`00-cadre.md`, règle 3). **Coût : +3 écrans pour le 15 décembre** (partie 3.3). **Dans les données**, les identifiants de `cartes.py` n'ont que 16 numéros par préfixe : INT-24, 25, 34, 35 s'écrivent **INT-09, INT-10, INT-07, INT-11** (INT-08 est laissé vide : le test de sauvegarde, `tools/tests/test_sauvegarde.py`, prend l'écran n° 119 pour un écran qui n'existe pas) ; MOU-01 (rue Paul Rivet), MOU-02 (square François Rude) et MOU-03 (la rue du collège, côté maisons) sont les trois extérieurs du trajet.

**Quartier des Jardins (QUA, lettre Q)** : la ville-jardin. Maisons mitoyennes, jardinets, haies, quelques immeubles de trois étages.

| Id | Nom | On y voit | Sorties | Intérieur |
|---|---|---|---|---|
| QUA-01 | Rue des Jardins | Maisons mitoyennes à façades colorées, jardinets, **la boîte à livres de mamie Myriam** | O QUA-03 | Maison A |
| QUA-02 | **Supprimé le 18 nov.** : l'impasse du Verger n'existe plus. Ses deux rôles passent à **MOU-01** (rue Paul Rivet, devant chez papa : maison H, immeubles et un passage vers le nord) et **MOU-02** (square François Rude, devant chez maman : maison C, square avec bancs). Les deux mènent à **MOU-03** (la rue du collège, côté maisons, qui monte au passage piéton et au parvis MOU-05) | MOU-01 : N MOU-03. MOU-02 : O MOU-03 | Maison H (INT-34, 35) et maison C (INT-24, 25). **P** (voiture de Maximilien) devant chez papa, à voir |
| QUA-03 | Rue de l'École | Grille et façade de l'école élémentaire (celle de Maria et de Lola), panneau, immeubles de trois étages, places de stationnement | N COL-01, O CEN-03, E QUA-01 | INT-33 (salle de réunion de l'école), maisons B, E et G. **P** |

**Les maisons**

| Maison | Où | Écrans | Qui y habite |
|---|---|---|---|
| A | QUA-01 | INT-20 pièce de vie, INT-21 chambre | **Papi Jacques et mamie Myriam** (les parents de Maximilien). À pied du collège |
| B | QUA-03, immeuble | INT-22 pièce de vie, INT-23 chambre | **Tonton Jean-Claude**, Giovanni, Maria et Lola |
| C | MOU-02 (square François Rude) | INT-24 pièce de vie **avec le panier et la gamelle de Rouxy**, INT-25 **chambre de Timothée chez maman** | **Émilie et Rouxy.** Timothée y a sa chambre. Le jardin et la chatière ne sont pas dessinés (attendent) |
| H | MOU-01 (rue Paul Rivet) | INT-34 pièce de vie, INT-35 **chambre de Timothée chez papa** | **Maximilien.** Timothée y a sa chambre |
| D | CEN-01, au-dessus de la boulangerie | INT-26 appartement | **Tata Virginie**, Enzo, Agathe et Louane. Sans jardin |
| E | QUA-03, immeuble | INT-27 pièce de vie | Domicile visité par Émilie (la famille de Jade) |
| F | PRC-01, résidence au bord du parc | INT-28 pièce de vie | Domicile visité, à l'autre bout de la ville |
| G | QUA-03, immeuble, premier étage | INT-29 pièce de vie | **Papy Pierre et mamie Claudine** (les parents d'Émilie). Même immeuble que tonton Jean-Claude |

- Les huit maisons (A à H) servent maintenant toutes. C'est l'ancien logement du gendarme (INT-29) qui devient celui de papy Pierre et de mamie Claudine : Maximilien rentre chez lui, dans la maison H, rue Paul Rivet.
- **Mamie Claudine est « la voisine du premier »** que Rouxy connaît (`23`) : le parapluie oublié, le poireau tombé du panier.
- Les visites d'Émilie (maisons E et F) ne sont **jamais** chez un membre de la famille : son travail et sa famille ne se mélangent pas (`00-cadre.md`).

**On entre chez les grands-parents** (décision de l'auteur, 17 novembre au soir). Cela demande **deux écrans d'intérieur**, les deux pièces de vie :

| Écran | Maison | Qui | Ce qu'on y voit | Entrée |
|---|---|---|---|---|
| **INT-20** | A, rue des Jardins | Papi Jacques et mamie Myriam | Table, fauteuil, étagère de livres, un coin d'établi où papi bricole, la boîte à livres vue par la fenêtre | Porte de la maison A, depuis QUA-01 |
| **INT-29** | G, premier étage de l'immeuble | Papy Pierre et mamie Claudine | Table de cuisine, fauteuil, pelotes de laine, la canne à pêche dans un coin, un parapluie oublié | Porte de l'immeuble, depuis QUA-03 |

- **Les chambres ne s'ouvrent pas** : INT-21 (chambre de la maison A) reste dans le compte mais aucun épisode n'y entre. Elle peut sortir du compte (131 devient 130) si l'auteur le préfère.
- **Ces deux écrans étaient déjà comptés** dans les écrans du jeu complet (64 intérieurs avec les deux maisons de Timothée). Le total ne change donc pas : ce qui change, c'est qu'ils passent de « maisons qu'on ne voit que de dehors » à « écrans à construire ».
- **Ils ne demandent presque aucune tuile** : toutes les pièces de vie partagent deux plans (voir plus haut). Seuls les meubles et les couleurs changent. À dessiner en plus (supposé, jamais mesuré) : une dizaine de tuiles de petits objets (établi, pelotes, canne à pêche, étagère), à prendre dans les 48 tuiles de « maisons » déjà prévues.
- **Rouxy** entre chez papi Jacques et mamie Myriam par la porte ouverte (règle 15, qui garde son jardin). Il attend toujours en bas dans l'immeuble de papy Pierre et de mamie Claudine : INT-29 lui reste fermé.
- **Chaque entrée est une petite scène de 3 à 6 boîtes**, sans mission obligatoire : le goûter du mercredi chez mamie Claudine (Timothée), une histoire lue par mamie Myriam, un outil à rapporter à papi Jacques (Rouxy), une photo de famille (collection). Ces scènes arrivent avec les lots qui suivent décembre.

Toutes les chambres partagent un plan. Toutes les pièces de vie en partagent deux. Seuls les meubles et les couleurs changent.

**La maison de Rouxy est la maison C, chez maman** (square François Rude), celle d'Émilie : Rouxy y vit, et Timothée y a sa chambre. Maximilien, lui, vit rue Paul Rivet (maison H) et Rouxy ne s'y rend pas. Elle n'a aucun écran propre à Rouxy :

| Id | Nom | On y voit | Sorties |
|---|---|---|---|
| INT-24 (donnée INT-09) | La pièce de vie de chez maman | Le panier dans un coin, la gamelle, un paillasson, un cahier resté sur la table. Le jardin n'est pas dessiné | Porte du square (MOU-02) ; porte vers INT-25 |
| (même pièce, dans le coin) | Le panier | Un panier et un coussin. Rouxy s'y couche : « zzz ». C'est son **point de retour** et le début et la fin de chaque épisode | - |
| (plus tard) | Le jardin de chez maman | Pelouse, un trou dans la haie, une pantoufle oubliée. Demande un bloc « passage bas » dans la zone des intérieurs (pas de ticket de moteur : un jeu de tuiles) | Chatière (bas) vers la maison ; trou dans la haie (bas) vers la rue |

### 2.5 Les lieux de Rouxy : 11 extérieurs (hors la maison, voir 2.4)

**Parc de l'Étang (PRC, lettre P)**

| Id | Nom | On y voit | Sorties |
|---|---|---|---|
| PRC-01 | Entrée du parc | Grille ouverte, kiosque, allée, bancs, façade d'une résidence (maison F) | N CEN-01, E PRC-02, S RIV-01 | 
| PRC-02 | La pelouse et l'étang | Aire de jeux (Lola et Maria y jouent), pontons (**papy Pierre y pêche**), roseaux, un grand saule, canards | O PRC-01, E PRC-03 ; bas S RIV-02 (portillon) ; bas vers ARC-04 ; bas vers BRG-01 (plus tard) |
| PRC-03 | La lisière du bois | Grands arbres, souches, sentier, écureuil | O PRC-02 ; bas S RIV-03 |

L'étang et sa promenade sont la touche la plus reconnaissable de la vraie ville. Le bois est à la lisière de la commune (à vérifier : la limite exacte n'est pas reproduite).

**Coulée verte et jardins partagés (RIV, lettre R)**

| Id | Nom | On y voit | Sorties |
|---|---|---|---|
| RIV-01 | Le petit pont | Passerelle au-dessus d'une tranchée verte, haies, bancs | N PRC-01, E RIV-02 |
| RIV-02 | Le terrain en friche | Grillage soulevé, palettes, herbes hautes, vieille remorque | O RIV-01, E RIV-03 ; bas N PRC-02 |
| RIV-03 | Les jardins partagés | Parcelles (**celle de papi Jacques**), cabanes à outils, poules dans un enclos, **Biscotte, sa vieille chienne, qui dort**, tuyau d'arrosage | O RIV-02 ; bas N PRC-03 |

**Arrière-cours (ARC, hors grille)**

| Id | Nom | On y voit | On y entre par |
|---|---|---|---|
| ARC-01 | Cour de la boulangerie | Sacs de farine, caisses, chat sur le mur | bas en CEN-01 ; bas vers ARC-02 |
| ARC-02 | Cour aux fils à linge | Linge, bacs à fleurs, vélo | bas en CEN-02 ; bas vers ARC-01 |
| ARC-03 | Derrière la mairie | Remise du marché, étals rangés | bas en CEN-02 |
| ARC-04 | La cachette de Rouxy | Terre meuble sous le grand saule de l'étang, trous de creusage, une vieille boîte cabossée. Les trésors sont posés un à un, bien visibles | bas en PRC-02 |

Les arrière-cours forment « l'envers du centre » : Rouxy va de la Grande Rue à la place sans passer par la rue. La cachette (ARC-04) est un écran à part : c'est la collection de Rouxy, sans liste ni texte. Elle compte pour décembre (épisode 2 ou 3 de `23`).

**Le passage de la berge (BRG, hors grille).** Réservé au chien, il longe l'étang sous les saules jusqu'à une vieille écluse oubliée (épisode 12 de `23`). **Mise à jour 3 de Rouxy : rien à construire pour décembre.**

| Id | Nom | On y voit | On y entre par |
|---|---|---|---|
| BRG-01 | La berge basse | Berge sous les saules, roseaux, une buse, une planche sur un fossé, l'étang à droite, la vieille écluse au bout | bas en PRC-02 ; bas en RIV-01 (le petit pont) |

**La règle technique du passage bas.**
- Un cinquième type de case s'ajoute à `libre`, `solide`, `porte`, `eau` : **`bas`**.
- Pour le chien, une case `bas` est libre. Pour les trois autres, elle est solide. C'est un seul test de plus dans la routine de collision.
- Une porte ou une sortie de bord posée sur des cases `bas` devient donc, sans rien ajouter, un passage réservé au chien.
- Le passage se voit toujours : un trou sombre au pied d'une haie, un dessous de banc, une buse sous une allée, un grillage soulevé, une chatière. Cinq dessins, les mêmes partout.
- Largeur : 2 cases, comme tout passage (règle 6). Deux cases libres derrière (règle 8).
- Si un humain pousse contre un passage bas, une seule boîte : « Trop bas pour toi. »
- **Les écrans du village n'ont aucun passage bas** : Rouxy n'y va pas. C'est un allègement par rapport à la version précédente de ce document, qui en posait dans la D12, le lotissement et le lavoir.

### 2.6 Les lieux communs de la ville

| Lieu | Écran | Ce qui s'y passe pour les quatre | Qui de la famille y est |
|---|---|---|---|
| Place du Marché | CEN-02 | Le carrefour de tous. Fontaine au centre | Toute la famille à la fête de la ville |
| Marché | CEN-02 | Étals sous la halle le samedi matin (section 7) | Mamie Claudine, son panier et son tricot |
| Boulangerie | CEN-01, INT-30 | Humains à l'intérieur. Rouxy attend dehors, près d'un anneau | Tata Virginie derrière le comptoir ; Giovanni qui porte les cagettes |
| Médiathèque | CEN-02, INT-32 | Lieu calme en ville. Rouxy attend dehors | Mamie Myriam ; Agathe au rayon des bandes dessinées |
| Parc | PRC-01, PRC-02 | Mercredi, soir, week-end | Papy Pierre aux pontons ; Maria et Lola à l'aire de jeux |
| Station du tramway et arrêt de bus | CEN-03, COL-01 | Matin et fin d'après-midi | Tonton Jean-Claude aux commandes de la rame |
| Jardins partagés | RIV-03 | Plus tard pour les humains, tout de suite pour Rouxy | Papi Jacques sur sa parcelle, avec Biscotte |
| Les deux maisons de Timothée | MOU-01, INT-34, INT-35 (chez papa, rue Paul Rivet) ; MOU-02, INT-24, INT-25 (chez maman, square François Rude) | Le soir : on rentre, on fait son sac, on dort | Timothée (les deux) ; Maximilien (chez papa) ; Émilie et Rouxy (chez maman) |

Sur chaque lieu commun, **une des 4 places de personnage est réservée à un autre héros** qui passe. C'est ainsi que les quatre se croisent. **Maximilien n'y passe qu'en civil, hors service** (voir 2.8). Un parent, un grand-parent ou un cousin compte comme n'importe quel autre personnage : jamais plus de 4 à l'écran, héros compris.

### 2.7 Le village du gendarme : rien de neuf

Le village **Saint-Aubin-sur-Vère** garde exactement la carte de la version 1 : bourg (8 extérieurs, dont les 4 déjà codés), lotissement, route D12, hameaux des Ormes et de Moulin-Neuf, lac, forêt, et ses 15 intérieurs (dont l'accueil et le bureau de la brigade, déjà codés). **Aucun écran n'est ajouté, aucune sortie n'est ajoutée, aucun passage bas n'est posé.** C'est le lieu de l'aventure du gendarme, et de lui seul.

Les trois autres n'y viennent que par exception, et toujours amenés par un adulte : la sortie scolaire au lac (`20`, lot 5), la sortie du service et la visite de la brigade (`22`, épisodes 13 et 15). Rouxy n'y va jamais.

**La famille du village**, sur des écrans qui existent déjà : **tonton Mathieu** travaille à l'accueil de la base de loisirs du lac (LAC-05) ; sa fille **Léa** vit au village, va à l'école des Tilleuls (BOURG-06) et joue sur la place de la Mairie (BOURG-04), où elle donne la mission « Le doudou perdu » (déjà codée). Sa grand-mère est **Odile Fournier**, de la maison du lac (LAC-02), inchangée. **Aucun écran, aucune sortie, aucun dessin nouveau** : Léa est déjà dessinée.

### 2.8 Le trajet entre la ville et le village

- Maximilien part de chez lui (maison H, rue Paul Rivet, MOU-01) ou de la place du Marché, et arrive devant la brigade (BOURG-01). Le soir, l'inverse : il rentre dans la pièce de vie de chez lui (INT-34), où Timothée est là certains soirs.
- **Aucun écran de route.** C'est la mécanique du voyage rapide de la version 1 : un carton, un bruit de moteur, un fondu. Une vingtaine de minutes dans l'histoire, deux secondes à l'écran.
- Les deux points de stationnement du trajet (**MOU-01** en ville, devant chez lui, rue Paul Rivet, et BOURG-01 au village) sont découverts dès son épisode 1. Le **P** de QUA-03 reste celui du quartier.
- La voiture du Service d'Émilie fait le même trajet pour une sortie (`22`). Les deux voitures ne partent jamais ensemble : aucun trajet de famille n'est joué.
- Le trajet est aussi un moment d'histoire : **le gendarme change de tenue**. En ville, il est en civil ; au village, en uniforme. C'est la règle qui dit ce qu'il peut faire où (section 4).

---

## 3. Les deux grilles

Nord en haut. `-` et `|` : passage. `~` : ouvert plus tard. `:` : passage bas. `.` : pas d'écran.

### 3.1 La ville

Lettres : `V` centre-ville, `K` collège, `Q` quartier, `S` service, `P` parc, `R` coulée verte et jardins.

```
     A    B    C    D    E    F
1    .    K5 - K3 - K2   .    .
                    |    |
2    .    .    K4   K1 - Q1 - Q2
                    |    |
3    V1 - V2 - V3 - Q3   .    .
     |    |    |
4    S1   P1 - P2 - P3   .    .
          |    :    :
5    R1 - R2 - R3   .    .    .
```

- `K3` est au-dessus de `K4` ; `K2` est au-dessus de `K1`, le parvis.
- `V3` (station du tramway) est la porte d'entrée de la ville : le collège au nord, le quartier à l'est, le centre à l'ouest.
- `P1` et `R1` se touchent par le bord (le petit pont). Les deux `:` sont des passages bas : `P2`→`R2` (portillon des jardins) et `P3`→`R3` (grillage soulevé).
- Hors grille : le jardin du Service (SRV-02), les quatre arrière-cours (dont la cachette ARC-04), la berge (BRG-01, plus tard), tous les intérieurs.
- **Trois boucles** : centre, collège, quartier ; centre, parc, coulée verte ; l'envers du centre par les arrière-cours (chien seulement).

### 3.2 Le village

Inchangé : voir `docs/04-level-design.md`. La grille de la version 1 n'est pas recopiée ici, et **rien ne lui est ajouté**.

### 3.3 Totaux

| Zone | Jeu complet : ext. | int. | 15 décembre : ext. | int. |
|---|---|---|---|---|
| **Ville** | | | | |
| Centre-ville | 3 | 3 | 3 | 0 |
| Collège | 5 | 29 | 3 | 10 |
| Quartier, maisons et trajets de Timothée (dont l'école) | 5 | 13 | 3 | **4** |
| Service | 2 | 4 | 2 | 3 |
| Parc | 3 | 0 | 2 | 0 |
| Coulée verte et jardins partagés | 3 | 0 | 0 | 0 |
| Arrière-cours, cachette et berge | 5 | 0 | 4 | 0 |
| *Total ville* | *26* | *49* | *17* | *17* |
| **Village (version 1, inchangé)** | 41 | 15 | 6 | 3 |
| **Total** | **67** | **64** | **23** | **20** |

- **Jeu complet : 131 écrans** (127 avant les deux maisons de Timothée). À 420 octets l'écran, environ 55 Ko. La cartouche de 1 Mo le permet (décision de `01` : le texte et les dessins dépassent 512 Ko).
- **15 décembre : 43 écrans à faire, pour une cible de 41 (+3 depuis le 18 novembre).** Avant les deux maisons, le plan comptait 40 : deux écrans de maison (INT-24, INT-25) et deux extérieurs de quartier. Maintenant : **quatre intérieurs** (INT-24 et 25 chez maman, INT-34 et 35 chez papa ; données INT-09, 10, 07, 11) et **trois extérieurs** (MOU-01, 02, 03) = **+2 intérieurs, +1 extérieur**. **Le marge de un écran n'existe plus et la cible est dépassée de deux.** Ces sept écrans sont déjà écrits (ticket #166) : le reste du plan ne change pas. Collège : COL-01, 02, 03, puis A0H, A0E, A1H, A1O, VS, A04, A11, A12, SELF, WC. Le bâtiment B et le gymnase sont visibles mais fermés (« Pas de cours ici cette semaine. »). Centre : les trois extérieurs. Service : accueil, salle d'activités, bureau, jardin. Rouxy : les quatre arrière-cours avec la cachette, et les deux écrans du parc. Village : les 6 extérieurs et les 3 intérieurs des épisodes 1 et 2 du gendarme.
- **(Ancien paragraphe, avant le 18 nov.) L'écran gagné** pouvait rester en marge (c'est la prudence, vu l'avertissement ci-dessous) ou servir à une pièce de vie de grands-parents. **Depuis la décision de l'auteur du 17 novembre au soir (on entre chez les grands-parents)**, voici le compte pour le 15 décembre : aucun des 14 épisodes de décembre n'entre chez eux, donc **rien n'est obligatoire**. Si on veut les deux pièces (INT-20 et INT-29) : **+2 écrans, soit 42 pour une cible de 41**, un de plus que la marge. Si on n'en veut qu'une : **INT-20 (+1)** tient dans la marge (41 pour 41). **Recommandation : aucune avant le 15 décembre**, parce que le compte de tuiles n'a jamais été mesuré ; elles arrivent avec le premier lot qui suit. Le plancher de repli (environ 34) ne change pas. Les 127 écrans du jeu complet ne changent pas non plus (partie 2.4).
- **Si le temps manque**, on retire dans cet ordre : l'arrière-cour ARC-01 (la cachette reste), le jardin du Service, le CDI, la maison Fournier et l'arrivée au lac (l'épisode 2 du gendarme se replie sur l'épisode 1). **PRC-02 reste** : l'épisode 3 de Rouxy y place le passage vers la cachette et la première odeur violette. Plancher : environ **36 écrans** (34 + les deux pièces de vie, supposé : le plan de repli n'a pas été remesuré).
- Avertissement : au 17 novembre, un seul écran existe et le format des cartes (ticket T06) est à refaire. 41 écrans en quatre semaines est une cible haute. C'est le chiffre le plus ambitieux des deux proposés, et c'est celui que l'auteur a choisi.

---

## 4. Qui va où

`oui` : libre. `rdv` : seulement quand une mission ou un rendez-vous y mène. `tard` : dans une mise à jour. `non` : fermé, avec une raison visible.

### 4.1 Dans la ville

| Zone | Timothée | Émilie | Maximilien (hors service) | Rouxy |
|---|---|---|---|---|
| Centre-ville | oui | oui | oui | oui |
| Commerces, mairie, médiathèque | oui | oui | oui | non (1) |
| Collège, dehors | oui, aux heures (5) | rdv (4) | non (11) | parvis seul (6) |
| Collège, dedans | oui | rdv, accompagnée : bâtiment A du bas, CDI, self, gymnase, plateau (4 bis) | non (11) | non (6) |
| Chez les grands-parents, l'oncle, la tante (A, B, D, G) | oui, hors mission | oui, hors mission | oui, hors mission | oui, s'il y a un jardin ou une porte ouverte (15) |
| École élémentaire | non (3) | rdv | non (11) | non (1) |
| Quartier des Jardins | oui | oui | oui | oui |
| Maisons | la maison H (chez papa) et la maison C (chez maman) | la maison C, chez elle ; E et F sur rdv | la maison H, chez lui | la maison C, chez maman |
| Service | accueil seul (7) | oui | accueil seul (7) | jardin, par le passage bas |
| Parc | oui | oui | oui | oui |
| Coulée verte, jardins partagés | tard | rdv (atelier jardin) | tard | oui |
| Arrière-cours et cachette | non (8) | non (8) | non (8) | oui |
| Berge (passage bas) | non (8) | non (8) | non (8) | tard (mise à jour 3) |

### 4.2 Au village

| Zone | Timothée | Émilie | Maximilien (en service) | Rouxy |
|---|---|---|---|---|
| Bourg, commerces, mairie | tard, sortie (9) | rdv, sortie du service | oui | non (12) |
| Brigade | non (2) | accueil seul, sur rendez-vous (épisode 13 de `22`) | oui | non (12) |
| École des Tilleuls | non (3) | non | rdv | non (12) |
| Lotissement, D12, hameaux | non | tard, voiture de service | oui, en voiture | non (12) |
| Lac, forêt | tard, sortie scolaire | tard, sortie | oui, par épisode | non (12) |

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
9. Le village est à vingt minutes de route : Timothée n'y va qu'avec sa classe.
10. Hors de la ville, Rouxy s'arrête au panneau et fait demi-tour.
11. **Le gendarme n'est pas en service dans sa ville.** En ville, il est en civil : il fait ses courses, il rentre chez lui, il salue. Il n'y mène aucune mission, il n'entre ni au collège ni à l'école pour son travail, et il ne porte pas l'uniforme. C'est la conséquence directe du lieu (`00-cadre.md`) : la ville est en zone de police nationale.
12. Rouxy ne va jamais au village : c'est trop loin pour un chien, et aucune de ses missions ne l'y mène.
13. **Les maisons de la famille ne sont pas des lieux de mission** : on y entre entre deux missions, pour une ou deux boîtes. Aucune progression n'en dépend.
14. **Léa et tonton Mathieu ne font pas venir Timothée au village** : la raison 9 tient toujours. Ce sont les cousins du village qui montent en ville pour une fête.
15. Chez les grands-parents, Rouxy entre par la porte ouverte de la maison A (INT-20) ; dans les immeubles (B, D, G), il attend en bas. **Les héros entrent chez les grands-parents** : INT-20 et INT-29 (partie 2.4).

**Points de départ**

| Personnage | Départ | Point de retour |
|---|---|---|
| Timothée | Sa chambre, chez papa (INT-35) ou chez maman (INT-25), selon l'épisode. Puis à pied : de chez papa MOU-01, MOU-03 ; de chez maman MOU-02, MOU-03 ; puis MOU-05 ; ou en bus jusqu'au collège | Sa chambre (celle d'où il est parti ce jour-là), et l'agenda en fin de journée |
| Émilie | SRV-01, devant le Service | Bureau INT-19 |
| Maximilien | BOURG-01, devant la brigade (inchangé) | Bureau INT-02 au village ; sa pièce de vie INT-34 (chez lui, rue Paul Rivet) en ville, le soir |
| Rouxy | Son panier, dans la pièce de vie INT-24 (chez maman). Sortie par la chatière (passage bas), quand le jardin existera | Son panier |

La partie se garde automatiquement (carton d'épisode, coffre, fin de mission) et à la main depuis le carnet (`02`, partie 8) : ces lieux ne sont que des **points de retour**. La maison de départ reste une simple lettre dans les données : pour les quatre héros, c'est **C** (question 3, réglée).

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
- **Jour, soir, nuit** : trois jeux de palettes, comme en version 1. Le collège ne se joue que de jour. En hiver, l'arrêt de bus du matin est en palette « soir » : il fait encore sombre.

| Lieu | Ce qui change | Quand |
|---|---|---|
| Place du Marché (CEN-02) | Quatre étals sous la halle, un marchand, des paniers | Samedi matin |
| Cour (COL-02, COL-03) | Vide ; pleine ; rangs sous le préau | Cours ; récréation et midi ; sonnerie |
| Couloirs | Vides ; sacs le long du mur et portes ouvertes | Cours ; intercours |
| Self | Fermé (rideau baissé) ; ouvert et plein | Hors midi ; midi |
| Portail | Fermé ; ouvert avec un surveillant | Cours ; entrées et sorties |
| Arrêt de bus et station du tramway | Le bus ou la rame est là ; l'abri est vide | Matin et fin d'après-midi ; le reste du temps |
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

Limite : 192 tuiles par jeu. Les 10 tuiles de passages bas entrent dans l'« extérieur commun » de la ville, qui passe de 48 à 58 tuiles. **Le pire cas de la version 1 (le bourg, 168 tuiles) ne bouge pas** : le village n'a aucun passage bas, donc ses jeux de tuiles restent tels quels. C'est un allègement par rapport à la version précédente de ce document.

| Nouveau jeu de tuiles | Sert à | Repris | À dessiner | Total |
|---|---|---|---|---|
| Ville, dehors | CEN-01 à 03, QUA-01 à 03, SRV-01, SRV-02 | 58 (commun) | 120 : façades de ville 44, trottoirs et bordures 8, vitrines et enseignes 12, mobilier et lampadaires 6, rame et rails 12, bus 10, haies et jardinets 12, halle et étals 12, fontaine 4 | 178 |
| Collège, dehors | COL-01 à 05 | 58 (commun) | 114 : façades 40, grille 8, préau 8, sols et tracés 12, vélos 6, abri 8, bus 10, bancs et paniers 6, foule 16 | 172 |
| Collège, bâtiment A | Hall, couloirs A, salles A, vie scolaire | 64 (intérieur commun) | 106 : sols 8, murs 8, portes 6, casiers 8, escalier 8, pictogrammes 32, plan 6, classe 18, CDI 8, infirmerie 4 | 170 |
| Collège, bâtiment B et vie collective | Couloirs B, salles spécialisées, self, gymnase, vestiaires, toilettes | 64 + 46 du bâtiment A | 70 : sciences 8, technologie 8, arts 8, musique 8, self 16, gymnase 16, vestiaires et toilettes 6 | 180 |
| Parc, étang, jardins, arrière-cours | PRC, RIV, ARC, BRG | 58 (commun) | 118 : parc 36, étang et pontons 16, bois et souches 12, friche et grillage 14, jardins partagés 18, arrière-cours 22 | 176 |
| Ville, dedans | INT-16 à 33 (Service, maisons, boulangerie, mairie, médiathèque, école) | 64 | 100 : Service 40, maisons 48, commerces et médiathèque 12 | 164 |
| Passages bas | Tous les extérieurs de la ville | - | 10 | - |

- **6 jeux de tuiles nouveaux**, soit 14 avec les 8 de la version 1 (qui ne changent pas). **Environ 620 tuiles à dessiner** pour le décor de la ville.
- **Pour le 15 décembre** : 5 jeux (ville dehors, collège dehors, bâtiment A avec le self, parc et arrière-cours, ville dedans). Dessinés entièrement, cela fait environ **550 tuiles**. En ne dessinant que ce que montrent les 41 écrans de décembre, on tombe plutôt vers **300**. Ce compte écran par écran n'a **jamais été mesuré** : c'est le plus gros risque du calendrier (voir `01`, partie 2.3).
- **Les numéros de salle ne coûtent rien** : les plaques sont écrites avec la police, qui reste toujours chargée.
- **Les couleurs de bâtiment ne coûtent aucune tuile** : c'est la palette d'accent. Mais l'outil n'en permet qu'une par zone. Il faut pouvoir la choisir par écran (question 8).
- **Ce que le prénom et l'apparence fixes font gagner** : un seul dessin par humain au lieu de deux, donc **3 planches de héros au lieu de 6**. Pas d'écran de saisie du prénom, pas d'écran de choix d'apparence, pas de grille de lettres à dessiner.
- Les personnages nouveaux (élèves, professeurs, jeunes du Service, Rouxy) ne sont pas comptés ici.
- **La famille coûte 13 dessins de personnage, et en rend 2 : +11 en tout.** À dessiner : 4 grands-parents, 3 oncles et tantes, 6 cousins. **Léa est déjà dessinée** (ticket T13 de la version 1) : elle ne coûte rien. En moins : les **2 dessins neutres** des « humains » de Rouxy (`23`), qui n'ont plus de raison d'être — à la maison, ce sont Maximilien, Émilie et Timothée, déjà dessinés.
- **Aucune tuile de décor nouvelle** : la famille n'ajoute aucun écran. Elle habite des maisons, des commerces et des parcelles déjà prévus.
- Pour le **15 décembre**, la famille ne coûte **aucun dessin nouveau** : les épisodes de décembre ne font voir que les quatre héros, Léa (déjà dessinée) et les personnages déjà prévus. Les grands-parents, les oncles, les tantes et les cousins arrivent avec les lots suivants.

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

1. **Noms.** *Réglée en partie.* Le Service s'appelle « Service de l'Étang », surnom « la Maison bleue ». Le collège s'appelle Romain Rolland (nom réel, écrit sur son panneau) ; la rue Paul Rivet et le square François Rude sont réels aussi, et nommés exprès (18 novembre). Le village garde son nom inventé, Saint-Aubin-sur-Vère. **Reste à vérifier** qu'aucun lieu réel du Plessis-Robinson ne porte les noms inventés du jeu (Service de l'Étang, Maison bleue, rue des Jardins, impasse du Verger, rue de l'École, parc de l'Étang). La ville est réelle : cette vérification compte plus qu'avant.
2. **Taille du collège.** 5 écrans dehors et 29 dedans, sur deux bâtiments et deux niveaux : est-ce la bonne taille pour « s'y perdre un peu » sans décourager ?
3. **Maisons de départ.** *Réglée, corrigée le 18 novembre.* **Timothée a deux maisons** : chez papa (maison H, rue Paul Rivet) et chez maman (maison C, square François Rude, avec le panier de Rouxy). Maximilien part de chez papa ; Émilie et Rouxy de chez maman. Les six autres maisons sont attribuées en 2.4 : A les parents de Maximilien, B tonton Jean-Claude, D tata Virginie, G les parents d'Émilie, E et F les deux familles visitées par Émilie.
4. **Cible du 15 décembre.** *Réglée, puis dépassée.* 41 écrans, pour 14 épisodes ; le plan en demande **43** depuis les deux maisons de Timothée (partie 3.3). Le plancher est d'environ 36 si le temps manque. Le bâtiment B et le gymnase sont fermés au début.
5. **Sorties ajoutées au village** : *réglée, et annulée.* La ville est un endroit à part : le village de la version 1 ne reçoit **aucune sortie nouvelle** et **aucun passage bas**. C'est du travail en moins.
6. **Rouxy au collège.** Interdit, sauf un passage secret vers le plateau sportif plus tard : oui ou non ?
7. **La cour pleine** peut inquiéter. Faut-il une option « cour calme » (moins de groupes, moins de bruit), ou le coin calme suffit-il ?
8. **Couleur par bâtiment** : *réglée.* L'outil de dessin évolue : une palette d'accent par écran (ticket moyen, nécessaire au collège de décembre).
9. **Numéros de salle.** Le modèle « A12 » convient-il, ou préfère-t-on des numéros à trois chiffres (« 102 ») comme dans beaucoup de collèges (à vérifier) ?
10. **Flèches au sol** vers le prochain cours : aide utile, ou trop de guidage ?
11. **Le tramway et le bus.** Un trajet joué tout seul, comme la voiture. Veut-on un écran « dans le tramway » ou « dans le bus » pour s'y préparer aussi ? C'est une situation très utile dans une ville, et elle remplace le car scolaire de la version précédente.
12. **Le Service.** Un jardin et un atelier lui donnent du caractère, mais est-ce fidèle au métier ? À confronter au document de recherche.
13. **Règle des 4 personnages** : *réglée.* Le héros est compris dans les 4 : le héros, plus trois autres, dont au plus un autre personnage jouable.
14. **Écrans hors grille et bâtiment à plusieurs écrans** : deux exceptions aux règles de la version 1. Acceptées ?
15. **Nouveau : combien de ville montrer ?** Une vraie ville de 30 000 habitants a bien plus que 24 écrans extérieurs. Le jeu en montre un morceau : le centre, un quartier, le collège, le parc. Est-ce assez pour qu'elle paraisse une ville, ou faut-il un deuxième quartier (immeubles, centre commercial, gymnase) dans une mise à jour ?
16. **Nouveau : le gendarme hors service en ville.** Il n'y a aucune mission : il y fait ses courses, il rentre chez lui, il salue. Cela convient-il, ou veut-on lui donner un rôle en ville (par exemple la prévention au collège, en partenariat) ? Dans la réalité, le collège de cette ville ne relève pas d'une brigade de gendarmerie (à vérifier).
17. **Nouveau : la famille dans la ville.** Les grands-parents, les oncles, les tantes et les cousins occupent des lieux qui existaient déjà (boulangerie, médiathèque, pontons de l'étang, jardins partagés, station du tramway, école élémentaire). Est-ce la bonne répartition, ou veut-on déplacer quelqu'un ? *Réglée en partie par l'auteur (17 novembre, soir) : on entre chez les grands-parents.* Deux écrans, INT-20 et INT-29 (partie 2.4), déjà comptés dans les 127. La répartition des lieux, elle, reste à confirmer.
18. **Nouveau : le stationnement devant la maison.** Le trajet de Maximilien part maintenant de la rue Paul Rivet (MOU-01 gagnerait un **P**, pas encore posé dans les données) et non plus de la rue de l'École. Cela convient-il, ou préfère-t-on qu'il laisse sa voiture au **P** de QUA-03, comme avant ?
19. **Nouveau : quelle fête finale ?** Les quatre se retrouvent à la **fête de la ville**, sur la place du Marché, en septembre. Le gendarme y est en civil. Sa propre mission « fête du village » reste au village, en service, un autre week-end. Deux fêtes : d'accord, ou une seule ?

## Sources

**Sur la ville.** Trois recherches et quatre pages consultées le 17 novembre 2026. Tout est reformulé. Aucune adresse, aucun établissement, aucune personne n'est reprise.

| Source | Ce qu'elle a servi à écrire |
|---|---|
| « À 30 min de Paris, se trouve cette splendide cité-jardin perchée sur l'eau et pleine de trésors », Paris ZigZag, https://www.pariszigzag.fr/sortir-paris/balade-paris/plessis-robinson/ | L'allure de la ville : cité-jardin, façades colorées, styles mêlés, étang d'environ 3 hectares, promenade au bord de l'eau, grande rue avec horloge et brasserie, maison des arts sur une place, parcs voisins. C'est un article de promenade, au ton enthousiaste : l'allure générale en vient, pas les chiffres |
| « Île-de-France : mise en service du tramway T10 entre Antony et Clamart », Transbus, https://www.transbus.org/actualite/actu-2023-06-mise-en-service-tramway-t10.html | Le tramway : mis en service en juin 2023, 13 stations, quatre communes dont Le Plessis-Robinson, correspondances avec un autre tramway, un RER et un bus en site propre |
| Site de la ville, page des zones d'activités, https://www.plessis-robinson.com/decouvrir-la-ville/vie-economique/le-plessis-robinson-business-center.html | Confirme l'accès par autoroute et des parcs d'activités avec jardins. Ne donne ni population, ni transports, ni quartiers |
| Pages de recherche (listes de résultats) sur les quartiers et les espaces verts de la ville | Ont servi à choisir les pages ci-dessus. Les documents de la ville et du département n'ont pas été lus en détail |

**Marqué « (à vérifier) », faute de source lue :** les 30 000 habitants (chiffre donné par l'auteur) ; l'absence de gare dans la commune ; la liste des équipements publics (médiathèque, piscine, gymnases, marché couvert, salle de spectacle) ; les noms et les limites exacts des quartiers, des parcs et du bois ; la distance et la durée du trajet jusqu'au village ; le fait que la ville soit en zone de police nationale (décision de l'auteur, non vérifiée ici) ; tout ce qui touche au fonctionnement d'un collège ou d'un service, qui relève de `10` et de `11`.

**Documents du dépôt utilisés :** `docs/v2/00-cadre.md`, `docs/README.md`, `docs/04-level-design.md`, `docs/03-bible-narrative.md`, `docs/05-direction-artistique.md`, `docs/07-technique.md`, `docs/reprise-jalon-1.md`.
