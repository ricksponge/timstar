# 05 - Direction artistique

Jeu Game Boy Color « Brigade » (titre de travail). Document de pré-production.
Il prolonge le style du premier écran, décrit dans `tools/dessins.py`. Il ne le remplace pas.
Tout est fictif. Aucun insigne, logo ou écusson officiel. « (à vérifier) » signale une limite technique dont nous ne sommes pas sûrs.

---

## 1. L'intention visuelle

- **Lisible d'abord.** On comprend l'écran en une seconde : où est le héros, où l'on marche, à qui parler.
- **Chaleureux.** Murs crème, herbe claire, toits bleus ou tuiles. Pas de gris sale, pas de noir en grande surface.
- **La campagne française.** Un bourg, une départementale, des haies, un lac. Des formes simples et basses.
- **Réaliste sans être triste.** Proportions sages, couleurs franches. Même la nuit et l'hiver restent doux.
- **Aplats nets.** Le premier écran est fait de rectangles de couleur unie. On garde cette main.

---

## 2. Les règles de dessin

| Sujet | Règle |
|---|---|
| Contours | Pas de contour noir autour des décors. Un bord se marque par une bande plus foncée de la même famille (crème puis crème ombré, toit puis bleu marine). |
| Noir | Réservé aux personnages et véhicules : yeux, chaussures, visière, pneus. C'est lui qui les détache du décor. |
| Ombres | Une seule teinte d'ombre par matière, en bande de 2 pixels, toujours à gauche et en bas. Pas d'ombre portée au sol (elle coûterait une couleur). |
| Texture | Par petits carrés de 2×2 pixels (touffes d'herbe, reflets de feuillage), jamais par pixels isolés. |
| Perspective | Vue de dessus « à façade » : on voit le toit en haut, puis la façade entière avec porte et fenêtres. Les personnages sont vus de face, de dos ou de profil. |
| Véhicules | De profil sur les routes horizontales (comme la voiture actuelle), de face ou de dos sur les routes verticales. |
| Grille | Les limites entre matières tombent sur des multiples de 8 pixels quand c'est possible. C'est ce qui garde 4 couleurs par tuile. |

**Tailles, par rapport au héros (16×16).**

| Élément | Taille en pixels | Repère |
|---|---|---|
| Porte | 16×20 | Largeur du héros, un peu plus haute. |
| Fenêtre | 12×12 | Avec un montant central de 2 pixels. |
| Maison | 48 à 64 de large, 48 de haut | La brigade, plus grande, fait 80×56. |
| Arbre | 24×24 + tronc 4×8 | Plus haut que le héros. |
| Voiture | 32×24 | Deux héros de long. |
| Fourgonnette | 32×24, toit plus haut | Se reconnaît à sa silhouette carrée. |
| Objet ou indice au sol | 8×8 | Toujours signalé par un reflet qui clignote. |

**Rester lisible en 8×8.**
1. Une tuile = une idée (un coin de toit, un morceau de haie).
2. Deux teintes voisines doivent avoir un écart de clarté net. On teste en plissant les yeux.
3. Trait minimum : 2 pixels pour les décors, 1 pixel seulement pour les yeux et les lettres.
4. Le sol où l'on marche est toujours plus clair et plus uni que ce qui bloque.
5. Un personnage se lit par sa silhouette et sa tête. Les détails de 1 pixel se perdent.

---

## 3. Les palettes

Les couleurs existantes viennent de `dessins.py`. Les nouvelles sont marquées **(nouveau)**.
La console n'a que 5 bits par composante : chaque valeur est arrondie au multiple de 8 inférieur (`#7CC66F` devient `#78C068`). Les nouvelles couleurs sont choisies directement en multiples de 8.

### 3.1 Décor, de jour (8 palettes de 4 couleurs)

Aujourd'hui l'outil range les couleurs tout seul (6 palettes de décor pour le premier écran). Pour changer de saison, il faut des **rôles fixes** : voici la table proposée. Le premier écran y entre sans retouche.

| N° | Rôle | Couleur 1 | Couleur 2 | Couleur 3 | Couleur 4 |
|---|---|---|---|---|---|
| 0 | Végétation | herbe `#7CC66F` | touffe `#5FAE55` | feuillage `#2F8A3A` | tronc `#7A4A22` |
| 1 | Route | bitume `#8D8D8D` | bord `#C9C9C9` | ligne `#FFFFFF` | gris foncé `#5F5E5A` |
| 2 | Terre et mobilier | herbe `#7CC66F` | chemin `#D9C9A3` | bois `#7A4A22` | métal `#5F5E5A` |
| 3 | Murs | crème `#F1E6C8` | crème ombré `#CDBF9A` | vitre `#8FC7EE` | marine `#26356E` |
| 4 | Portes | crème `#F1E6C8` | crème ombré `#CDBF9A` | bois `#7A4A22` | poignée `#F2D24B` |
| 5 | Toit | ardoise `#3A4F9A` | marine `#26356E` | blanc `#FFFFFF` | crème `#F1E6C8` |
| 6 | Accent de la zone | voir ci-dessous | | | |
| 7 | Interface | blanc `#FFFFFF` | bleu clair `#6FB3E8` | marine `#26356E` | noir `#111111` |

La palette 7 est réservée à la boîte de dialogue et aux menus. Il reste donc **7 palettes pour le décor**.

**Palette 6, selon la zone.**

| Zone | Contenu |
|---|---|
| Brigade | Drapeau : bleu `#2A48C8`, blanc `#FFFFFF`, rouge `#D63A3A`, métal `#5F5E5A`. |
| Bourg, lotissement, hameaux | Toit de tuiles **(nouveau)** : tuile `#C86038`, tuile ombrée `#984028`, crème, crème ombré. |
| Lac, Moulin-Neuf | Eau **(nouveau)** : eau `#4898E0`, reflet `#70B8F0`, eau profonde `#2870B8`, sable `#D9C9A3`. |
| Forêt | Sous-bois **(nouveau)** : sol `#587840`, feuillage `#2F8A3A`, sapin `#185830`, tronc `#7A4A22`. |
| Intérieurs | Plancher **(nouveau)** : bois clair `#D8A868`, bois `#A87840`, bois foncé `#7A4A22`, crème. |

### 3.2 Personnages, de jour (8 palettes de 3 couleurs + transparent)

Constat sur le code actuel : un personnage utilise **2 palettes** (une pour la tête, une pour le corps) et la voiture **3**. Le premier écran consomme déjà 7 palettes sur 8. La règle ci-dessous règle ce problème.

| N° | Rôle | Couleur 1 | Couleur 2 | Couleur 3 |
|---|---|---|---|---|
| 0 | Tête à képi | noir `#111111` | peau `#F2C9A0` | bleu képi `#1A2A6C` |
| 1 | Uniforme | noir `#111111` | bleu clair `#6FB3E8` | bleu képi `#1A2A6C` |
| 2 | Tête brune | noir `#111111` | peau `#F2C9A0` | cheveux `#6B3F1D` |
| 3 | Tête claire | noir `#111111` | peau `#F2C9A0` | gris clair `#C9C9C9` |
| 4 | Habit rouge | noir `#111111` | rouge `#D6583A` | pantalon `#5A4A3A` |
| 5 | Habit vert et jaune | noir `#111111` | vert `#2F8A3A` | jaune `#F2D24B` |
| 6 | Habit blanc et gris | noir `#111111` | blanc `#FFFFFF` | gris `#8D8D8D` |
| 7 | Véhicule ou objet | selon l'écran | | |

Palettes de rechange, à charger à la place d'une autre selon l'écran :

| Nom | Couleurs | Sert à |
|---|---|---|
| Voiture, haut | bleu `#2A48C8`, vitre `#8FC7EE`, gyrophare `#4AA3FF` | Toit et vitres de la voiture de patrouille. |
| Voiture, bas | bleu `#2A48C8`, blanc `#FFFFFF`, noir `#111111` | Caisse, bande blanche, roues. |
| Fourgonnette | crème `#F1E6C8`, noir `#111111`, rouge `#D63A3A` | Fourgonnette claire, vitres noires, feu arrière rouge (indice 6). |
| Voiture civile | noir + 2 couleurs au choix | Un seul dessin, plusieurs couleurs. |

**Règle par écran :** 2 palettes pour la brigade, 2 pour un véhicule s'il y en a un, 4 pour les habitants (2 têtes + 2 habits). Sans véhicule, la palette 7 sert aux objets et aux indices.

### 3.3 La nuit

Mêmes tuiles, autres palettes. Formule : rouge × 0,45, vert × 0,5, bleu × 0,8, puis arrondi au multiple de 8.

| Couleur de jour | La nuit | Remarque |
|---|---|---|
| herbe `#7CC66F` | `#306058` | |
| feuillage `#2F8A3A` | `#104028` | |
| bitume `#8D8D8D` | `#384070` | |
| ligne blanche `#FFFFFF` | `#7078C8` | |
| crème `#F1E6C8` | `#6870A0` | |
| ardoise `#3A4F9A` | `#182078` | |
| vitre `#8FC7EE` | **`#F8D048`** | Exception : les fenêtres s'allument en jaune. |

- Personnages : assombris moins fort (× 0,7 partout) pour rester visibles.
- Gyrophare et palette d'interface : inchangés. Le texte reste blanc et marine.
- Un lampadaire éclaire par une zone de tuiles qui gardent la palette de jour.

### 3.4 Les saisons

Seules les palettes 0 (végétation) et 2 (terre) changent, plus l'eau. Les tuiles restent les mêmes.

| Chapitre | Saison | Herbe | Touffe | Feuillage | Tronc | Effet |
|---|---|---|---|---|---|---|
| 1 | Septembre | `#7CC66F` | `#5FAE55` | `#2F8A3A` | `#7A4A22` | Référence (écran actuel). |
| 2 | Octobre | `#98B858` | `#80A048` | `#D08028` | `#704820` | Arbres orange, herbe jaunie. |
| 3 | Hiver | `#E8F0F0` | `#C0D0D8` | `#687868` | `#584030` | Sol blanc de givre, arbres gris-vert. Eau `#7090B0`. |
| 4 | Printemps | `#88D878` | `#F0A0C0` | `#38A048` | `#7A4A22` | Les touffes deviennent des fleurs roses, dans l'herbe et dans les arbres. |
| 5 | Été | `#B0C860` | `#90A848` | `#287830` | `#784820` | Herbe sèche, feuillage dense. Eau plus vive `#40A8F0`. |
| 6 | Automne suivant | `#90B860` | `#78A050` | `#C89030` | `#704820` | Doré : on reconnaît la saison de l'arrivée, un an plus tard. |

En palette 2, la couleur « herbe » suit celle de la palette 0. L'hiver, le chemin passe à `#D0D0C8`.
Une mission de nuit en hiver applique la saison d'abord, la formule de nuit ensuite.

---

## 4. Les personnages

Un personnage = 4 morceaux de 8×8 : 2 pour la tête (une palette « tête »), 2 pour le corps (une palette « habit »).
Tous les gendarmes partagent les palettes 0, 1 et 2. On les distingue donc par la **silhouette de la tête**. Les habitants se distinguent par la **couleur du haut** et un **accessoire**.

| Personnage | Signes distinctifs | Palettes |
|---|---|---|
| Héros (homme) | Képi, cheveux courts, chemise bleu clair. | 0 + 1 |
| Héros (femme) | Képi, queue de cheval qui dépasse derrière. | 0 + 1 |
| Adj.-chef Collin | Képi, moustache (2 pixels noirs), pull marine au lieu de la chemise claire, carrure large. | 0 + 1 |
| Cheffe Marchand | Képi, cheveux au carré de chaque côté du visage. | 0 + 1 |
| Benali | Tête nue, cheveux noirs courts, épaules larges. | 0 + 1 |
| Roux | Tête nue, chignon brun, lunettes (trait noir). Mallette à la main sur les constatations. | 2 + 1 |
| Petit | Tête nue, mèche brune, plus mince, col clair. | 2 + 1 |
| Monique Lambert (maire) | Carré gris, veste rouge, foulard. | 3 + 4 |
| René Girard (boulanger) | Calot blanc, tablier blanc. | 3 + 6 |
| Odile Fournier | Chignon gris, gilet rouge, petite et voûtée. | 3 + 4 |
| Paul Mercier | Casquette brune, cotte verte, bottes. | 2 + 5 |
| Nadia Morel (directrice) | Cheveux bruns longs, haut vert. | 2 + 5 |
| Jean Dupuis (garagiste) | Crâne dégarni, combinaison grise. | 3 + 6 |
| Claire Vincent (pharmacienne) | Chignon brun, lunettes, blouse blanche. | 2 + 6 |
| Sophie Garnier (factrice) | Queue de cheval brune, veste jaune, sacoche. | 2 + 5 |
| Marcel Blanc (base du lac) | Bob clair, polo rouge, short. | 3 + 4 |
| Henri Faure | Cheveux blancs, chemise à carreaux rouge, canne. | 3 + 4 |
| Thomas Leroy | Capuche ou casque de scooter, sweat gris. | 2 + 6 |
| Alain Perrin (brocanteur) | Béret brun, veste verte. | 2 + 5 |
| Léa, 8 ans | Dessinée plus petite (12 pixels de haut), deux couettes, haut jaune. | 2 + 5 |
| Julien Royer | Casquette brune, tenue grise de livreur, un carton dans les bras. Rien d'inquiétant : il doit paraître sympathique. | 2 + 6 |
| Figurants | Automobiliste, enfant, touriste, secouriste : un dessin chacun, recoloré par palette. | variable |

Règles :
- Le pull marine de Collin ne coûte rien : le marine est déjà dans la palette 1.
- Jamais deux personnages de même tête **et** même habit sur le même écran.
- L'uniforme : bleu clair en haut, bleu foncé en bas, képi bleu foncé à bande noire. Pas de galon, pas de grade dessiné, pas d'écusson.
- La voiture de patrouille : bleue à bande blanche, gyrophare bleu. Aucun texte ni logo dessus.

---

## 5. L'inventaire des éléments à dessiner

Estimations en tuiles 8×8 **uniques** (une tuile répétée ne compte qu'une fois).

### 5.1 Décors

| Jeu de tuiles | Contenu | Tuiles |
|---|---|---|
| Extérieur commun | Herbe, chemin, arbre, buisson, haie, clôture, fleurs, bordures. | 48 |
| Brigade (dehors) | Façade, enseigne, mât, drapeau, portail du garage. | 24 |
| Bourg | Murs, toits, portes, fenêtres, mairie, fontaine, étals du marché, bancs, lampadaire, devantures (boulangerie, pharmacie, école, garage). | 96 |
| Lotissement | Maisons récentes, haies taillées, portails, boîtes aux lettres. | 40 |
| Route D12 | Bitume, lignes, bas-côté, fossé, panneaux, carrefour, virage, pont. | 40 |
| Hameau des Ormes | Grange, hangar, champ, bottes de paille, barrière, mare. | 56 |
| Moulin-Neuf | Vieille pierre, roue du moulin, rivière, passerelle. | 48 |
| Forêt | Sapins, feuillus serrés, sentier, souche, rocher, cabane, cadenas. | 56 |
| Lac | Eau (2 images animées), berge, plage, ponton, barque, base de loisirs, résidences. | 64 |
| Intérieur commun | Sols, murs, portes, table, chaise, étagère, plante, tapis. | 64 |
| Intérieur brigade | Comptoir d'accueil, bureaux, écran, tableau d'enquête, casiers, garage. | 48 |
| Intérieurs propres | Boulangerie, classe, pharmacie, atelier, mairie, maison d'une victime, cabane : 16 chacun. | 112 |
| Hiver | Tas de neige, glaçons de toit. | 8 |
| **Total décors** | | **704** |

### 5.2 Personnages, véhicules, objets

Astuces comptées : la gauche est le miroir de la droite ; la tête ne change pas entre les 2 images de marche. Un personnage qui marche coûte donc 18 tuiles (3 directions × 6), un personnage immobile qui se tourne coûte environ 10.

| Groupe | Détail | Tuiles |
|---|---|---|
| Héros | 2 dessins × 18 (un seul chargé à la fois). | 36 |
| Brigade | Marchand, Benali, Petit marchent (3 × 18) ; Collin, Roux immobiles (2 × 12). | 78 |
| Habitants | 12 récurrents + Léa + Royer, 10 chacun. | 140 |
| Figurants | 4 dessins, de face et de profil. | 30 |
| Véhicules | Patrouille (profil 12, face et dos 12), fourgonnette (24), voiture civile (12), tracteur (12), dépanneuse (12), scooter (4), vélo (4). | 92 |
| Objets au sol | Doudou, montre, outils, carton, sac, cadenas, cône, triangle, papiers, avis de passage, éclat de feu, trace de pas, reflet, bulles « ! » « ? » « … ». | 24 |
| Vignettes d'indices | Les 8 indices en gros plan de 32×32 (16 tuiles chacun), pour le carnet et le tableau. | 128 |
| **Total** | | **528** |

### 5.3 Interface

| Élément | Détail | Tuiles |
|---|---|---|
| Police | Voir section 7. | 112 |
| Boîte de dialogue | Coins, bords, fond, flèche « suite », cartouche du nom. | 12 |
| Curseur | Flèche de choix, 2 images. | 2 |
| Carnet | Onglets, cases, coches, icônes de mission. | 24 |
| Carte du canton | Un écran schématique des 12 lieux. | 96 |
| Tableau d'enquête | Fiches, punaises, fils à relier. | 40 |
| Choix du héros | Deux portraits de 32×32. | 32 |
| Écran titre | Lettres « Brigade » en grand, paysage, mention « fiction ». | 160 |
| **Total interface** | | **478** |

La boîte de dialogue occupe les 5 dernières rangées de tuiles (40 pixels) : 1 rangée de bord, 3 lignes de 18 caractères, 1 rangée de bord. Le nom de celui qui parle s'écrit dans le bord du haut.

---

## 6. Le budget

**Total estimé : environ 1 710 tuiles** (704 + 528 + 478), soit environ 27 Ko de dessins sans compression (16 octets par tuile). Cela ne tient pas dans la cartouche actuelle de 32 Ko avec le code : une cartouche plus grande est nécessaire, comme prévu au concept.

**La mémoire vidéo** offre 384 tuiles par banque, 2 banques, soit 768 places. Dans chaque banque : 128 places pour les personnages seulement, 128 pour le décor seulement, 128 partagées. On ne charge donc jamais tout : on charge par zone.

| Contenu chargé | Où | Tuiles |
|---|---|---|
| **Toujours** : police, boîte, curseur, bulles | Banque 1, décor | 128 |
| **Toujours** : héros + coéquipier | Banque 0, personnages | 36 |
| Zone bourg (commun + bourg + brigade dehors) : le pire cas | Banque 0, décor | 168 |
| Zone lac (commun + lac) | Banque 0, décor | 112 |
| Zone forêt (commun + forêt) | Banque 0, décor | 104 |
| Zone D12 (commun + route) | Banque 0, décor | 88 |
| Intérieur brigade (commun + brigade) | Banque 0, décor | 112 |
| Jusqu'à 6 habitants + 1 véhicule | Banque 0, personnages | 84 |
| Écran titre, carte, tableau, carnet | Chargés seuls, à la place de la zone | 160 au plus |

**Pire cas à l'écran : environ 416 tuiles sur 768.** Il reste de la marge.

Limites à surveiller :
- L'outil actuel refuse plus de 256 tuiles au total et n'utilise qu'une banque. Le premier écran en consomme 75. À traiter dans le document technique.
- 40 morceaux de personnages à l'écran : la voiture en prend 12, un personnage 4. Règle : **6 personnages + 1 véhicule au plus** (36 morceaux), 4 morceaux gardés pour le curseur et les bulles.
- 10 morceaux par ligne : la voiture en aligne 4, un personnage 2. Pas plus de 3 personnages à la même hauteur qu'un véhicule, 5 sans véhicule.
- Deux véhicules sur un même écran (contrôle du chapitre 6) : l'un des deux est dessiné dans le décor, pas en morceaux de personnage. Sinon les palettes ne suffisent pas.

---

## 7. La police de caractères

Une lettre par tuile de 8×8, largeur fixe. Texte marine sur fond blanc dans la boîte.

| Groupe | Caractères | Nombre |
|---|---|---|
| Majuscules | A à Z | 26 |
| Minuscules | a à z | 26 |
| Chiffres | 0 à 9 | 10 |
| Minuscules accentuées | é è ê ë à â ç ù û î ï ô œ | 13 |
| Majuscules accentuées | É È Ê À Ç Î Ô | 7 |
| Ponctuation | espace . , ; : ! ? ' - ( ) « » … / " | 16 |
| Symboles | flèche suite, flèche de choix, boutons A et B, °, €, coche, cœur de réserve | 8 |
| Réserve | | 6 |
| **Total** | | **112** |

Gabarit dans la tuile :
- Lettre large de 5 pixels au plus, colonnes de droite vides pour l'espacement (m et w : 7 pixels).
- Ligne de base à la rangée 6. Minuscules hautes de 4 pixels, majuscules de 6.
- Rangée 7 pour les jambages (g, j, p, q, y, ç).
- Rangées 0 et 1 pour les accents des minuscules.
- Majuscules accentuées : la lettre est écrasée à 5 pixels pour loger l'accent. Elles servent surtout aux noms (« HÉROS »).
- Les 5×5 du mot « GENDARMERIE » sur la façade restent un dessin de décor, à part.

---

## 8. Pièges à éviter et questions ouvertes

### Pièges

1. **Une cinquième couleur dans une tuile.** Un objet posé à cheval sur herbe et route la fait vite apparaître. Aligner sur la grille.
2. **Trop de palettes de personnages.** Chaque nouvelle couleur de cheveux ou d'habit en coûte une. Rester dans la table 3.2.
3. **Laisser l'outil ranger les palettes tout seul.** Le changement de saison ne marche que si chaque palette a un rôle fixe.
4. **Bleu sur bleu.** Un gendarme devant la voiture de patrouille ou devant un toit d'ardoise se perd. Garder du sol clair autour des personnages.
5. **La nuit trop sombre.** Sur une vraie console, l'écran n'est pas éclairé et rend les couleurs plus ternes et plus sombres que l'émulateur (à vérifier sur matériel). Tester la nuit en premier.
6. **L'hiver trop blanc.** Le texte blanc de l'interface et la neige se touchent : garder le cadre marine de la boîte.
7. **Les détails officiels.** Pas de galon, d'écusson, de plaque, de marquage sur la voiture. Le mot « GENDARMERIE » sur la façade et le drapeau tricolore sont à confirmer par l'auteur.
8. **La couleur seule.** Deux personnages ne doivent pas se distinguer seulement par le rouge et le vert (joueurs daltoniens) : toujours une différence de silhouette.
9. **Les accents oubliés.** Dessiner la police complète avant d'écrire les dialogues.
10. **Dessiner trop tôt.** Finir tous les dessins du chapitre 1, mesurer le nombre réel de tuiles, puis corriger ce budget.

### Questions ouvertes pour l'auteur

1. Garde-t-on le mot « GENDARMERIE » et le drapeau sur la façade, ou un panneau « BRIGADE » neutre ?
2. Couleur de peau : une seule teinte coûte zéro palette. Une deuxième teinte en coûte une par écran. En veut-on une ?
3. Les gendarmes tête nue (Benali, Roux, Petit) : acceptable pour les distinguer, ou tous en képi ?
4. Les 8 vignettes d'indices en gros plan (128 tuiles) : les garde-t-on, ou une simple icône de 8×8 suffit ?
5. Hiver : sol blanc de givre partout, ou herbe seulement pâlie ?
6. Le bleu de la voiture (`#2A48C8`) est celui du drapeau : garde-t-on ce bleu vif, ou un bleu plus proche de l'uniforme ?
7. La factrice en jaune et le livreur en gris : assez neutres, ou trop proches d'entreprises réelles ?
8. Écran titre : un paysage du bourg (160 tuiles) ou un titre simple sur fond uni (40 tuiles) ?
9. Portraits dans la boîte de dialogue : non prévus ici (ils coûteraient 16 tuiles par personnage). À confirmer.
10. Qui dessine ? Si l'on continue par rectangles dans `dessins.py`, les formes rondes (roue du moulin, lac) seront longues à décrire.
