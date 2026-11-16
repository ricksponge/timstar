# 04 - Level design

Jeu Game Boy Color « Brigade » (titre de travail). Document de pré-production.
Il dit où sont les lieux, comment les écrans se touchent, et par où passe le joueur.
Les documents 01 (concept) et 03 (bible narrative) font autorité. Ici, aucun lieu ni personnage nouveau : les noms d'écrans sont de simples étiquettes de travail.

Rappels : écrans fixes de 20×18 tuiles, sortie par un bord, intérieurs à part. La boîte de dialogue cache les lignes 13 à 17 (on compte de 0 à 17).

---

## 1. La carte du monde

**7 zones, 41 écrans extérieurs, 15 intérieurs.**

| Zone | Code | Écrans | Lieux de la bible |
|---|---|---|---|
| Le bourg | BOURG (B) | 8 | Brigade, place de la Mairie, boulangerie, école, pharmacie, garage |
| Lotissement des Coteaux | COT (C) | 4 | Lotissement |
| Route départementale | D12 (D) | 7 | D12 |
| Hameau des Ormes | ORM (O) | 4 | Ferme Mercier |
| Hameau du Moulin-Neuf | MOU (M) | 4 | Moulin-Neuf, la Vère |
| Forêt de la Grande Vère | FOR (F) | 8 | Forêt, cabane de chasse |
| Lac de Vère | LAC (L) | 6 | Résidences, base de loisirs |

Schéma (nord en haut). `B1` = BOURG-01, etc. `-` et `|` : passage. `~` : passage ouvert tard. `.` : pas d'écran.

```
     A    B    C    D    E    F    G    H    I    J    K
1    .    .    .    .    .    .    C3 - C4   F5 - F6 - F8
                                   |    |    |    |    |
2    O3 - O4   .    .    .    .    C1 - C2 ~ F3 - F4 ~ F7
     |    |                        |         |    |
3    O1 - O2   .    .    B6 - B4 - B7   .    F1 - F2   .
     |                   |    |    |         |
4    D1 - D2 - D3 - B5 - B1 - B2 - B3 - D4 - D5 - D6 - D7
     |                        |              |
5    M1 - M2   .    .    .    B8   .    .    L1 - L2 - L3
     |    |                                  |         |
6    M3 - M4   .    .    .    .    .    .    L4 - L5 - L6
```

À retenir :
- La D12 traverse tout d'ouest en est. La rue de la brigade en fait partie.
- Le bourg forme un anneau : B1, B2, B3, B7, B4, B6, puis retour à B1. On fait le tour sans revenir sur ses pas.
- Chaque hameau, le lotissement et la forêt forment aussi une boucle.
- La Vère coule au sud : Moulin-Neuf, bas du bourg, puis le lac.
- Traverser un écran à pied prend environ 3 secondes (moins avec B).

---

## 2. Les écrans, zone par zone

Sorties : N, S, E, O. **P** = point de stationnement de la zone (voyage rapide).

### Le bourg (8)

| Id | Nom | On y voit | Sorties | Intérieur |
|---|---|---|---|---|
| BOURG-01 | La brigade | Brigade, mât, arbre, route. **Déjà réalisé.** | O B5, E B2, N B6 | INT-01. **P** |
| BOURG-02 | Rue principale | Boulangerie Girard, maisons | O B1, E B3, N B4, S B8 | INT-05 |
| BOURG-03 | Sortie est | Pharmacie Vincent, panneau de sortie | O B2, N B7, E D4 | INT-07 |
| BOURG-04 | Place de la Mairie | Mairie, fontaine, bancs, marché du samedi | S B2, O B6, E B7 | INT-04 |
| BOURG-05 | Entrée ouest | Garage Dupuis, fourgonnette de prêt | E B1, O D3 | INT-08 |
| BOURG-06 | École des Tilleuls | Grille, cour, grand tilleul | S B1, E B4 | INT-06 |
| BOURG-07 | Ruelle de la pharmacie | Porte de service, maisons, scooter | O B4, S B3, N C1 | - |
| BOURG-08 | Bord de Vère | Lavoir, bancs, remise du brocanteur | N B2 | - |

### Lotissement des Coteaux (4)

| Id | Nom | On y voit | Sorties | Intérieur |
|---|---|---|---|---|
| COT-01 | Entrée du lotissement | Panneau, boîtes aux lettres groupées | S B7, E C2, N C3 | **P** |
| COT-02 | Rue du bas | Maisons récentes, volets fermés | O C1, N C4, E F3 (ch. 5) | - |
| COT-03 | Rue du haut | Maison du couple cambriolé | S C1, E C4 | INT-09 |
| COT-04 | L'impasse | Aire de jeux, maisons de vacanciers | O C3, S C2 | - |

### Route départementale D12 (7)

| Id | Nom | On y voit | Sorties | Note |
|---|---|---|---|---|
| D12-01 | Carrefour des hameaux | Panneaux, abribus | N O1, S M1, E D2 | Ouest fermé : limite de commune |
| D12-02 | Aire de contrôle | Accotement large, ligne droite | O D1, E D3 | **P**. Contrôle du ch. 2 |
| D12-03 | Ligne droite ouest | Champs, panneau d'entrée du bourg | O D2, E B5 | Chantier au ch. 1 |
| D12-04 | Ligne droite est | Champs, vue sur les coteaux | O B3, E D5 | - |
| D12-05 | Carrefour du lac | Panneaux « lac » et « forêt » | O D4, E D6, N F1, S L1 | - |
| D12-06 | Le virage | Glissière, fossé | O D5, E D7 | Accident du ch. 4 |
| D12-07 | Limite de commune | Aire d'arrêt, panneau | O D6 | Interpellation du ch. 6 |

### Hameau des Ormes (4)

| Id | Nom | On y voit | Sorties | Intérieur |
|---|---|---|---|---|
| ORM-01 | Entrée du hameau | Ormes, boîtes aux lettres | S D1, E O2, N O3 | **P** |
| ORM-02 | Cour de la ferme Mercier | Maison, remise, tracteur | O O1, N O4 | INT-10, INT-11 |
| ORM-03 | Ferme du voisin | Portail, potager. Le témoin de la fourgonnette | S O1, E O4 | - |
| ORM-04 | Chemin des champs | Clôtures, vue sur la D12 | O O3, S O2 | - |

### Hameau du Moulin-Neuf (4)

| Id | Nom | On y voit | Sorties | Intérieur |
|---|---|---|---|---|
| MOU-01 | Descente du hameau | Chemin en pente, murets | N D1, E M2, S M3 | **P** |
| MOU-02 | Rue du hameau | Vieilles maisons. Le voisin qui se plaint | O M1, S M4 | - |
| MOU-03 | Le vieux moulin | Roue, bief, la Vère | N M1, E M4 | - |
| MOU-04 | Bord de Vère | Passerelle, maison de la fête | O M3, N M2 | INT-12 |

### Lac de Vère (6)

| Id | Nom | On y voit | Sorties | Intérieur |
|---|---|---|---|---|
| LAC-01 | Arrivée au lac | Panneau, chemin des résidences, portail de la base | N D5, E L2, S L4 (ch. 5) | **P** |
| LAC-02 | Maison Fournier | Maison, jardin côté lac, porte arrière | O L1, E L3 | INT-13 |
| LAC-03 | Résidences fermées | Trois maisons aux volets clos | O L2, S L6 (ch. 5) | - |
| LAC-04 | Rive ouest | Roseaux, pêcheurs | N L1, E L5 | - |
| LAC-05 | Base de loisirs | Accueil, pédalos, râtelier à vélos | O L4, E L6 | INT-14 |
| LAC-06 | Plage et ponton | Baignade surveillée | O L5, N L3 | - |

### Forêt de la Grande Vère (8)

| Id | Nom | On y voit | Sorties | Intérieur |
|---|---|---|---|---|
| FOR-01 | La lisière | Barrière forestière, panneau | S D5, N F3, E F2 | **P** |
| FOR-02 | Chemin forestier | Tas de bois | O F1, N F4 | - |
| FOR-03 | Carrefour des chemins | Poteau indicateur | S F1, E F4, N F5, O C2 (ch. 5) | - |
| FOR-04 | La clairière | Point de rassemblement des recherches | O F3, S F2, N F6, E F7 (ch. 6) | - |
| FOR-05 | Le ruisseau | Sous-bois dense. M. Faure y est retrouvé | S F3, E F6 | - |
| FOR-06 | Sentier boueux | Empreintes | O F5, S F4, E F8 | - |
| FOR-07 | Le talus | Poste d'observation caché | O F4, N F8 | - |
| FOR-08 | La cabane de chasse | Cabane, cadenas neuf, fenêtre | O F6, S F7 | INT-15 |

### Les intérieurs (15)

- **Brigade** : INT-01 accueil (entrée, public), INT-02 bureau (**sauvegarde**, tableau d'enquête, Collin), INT-03 garage (Benali, la voiture).
- **Bourg** : INT-04 mairie, INT-05 boulangerie Girard, INT-06 salle de classe, INT-07 pharmacie Vincent, INT-08 atelier du garage Dupuis.
- **Lotissement** : INT-09 maison du couple cambriolé.
- **Ormes** : INT-10 cuisine de la ferme Mercier (plainte), INT-11 remise (lieu du vol).
- **Moulin-Neuf** : INT-12 maison de la fête.
- **Lac** : INT-13 maison Fournier, INT-14 accueil de la base de loisirs.
- **Forêt** : INT-15 cabane de chasse (on n'y entre qu'au chapitre 6).

INT-02 et INT-03 s'atteignent depuis INT-01, pas depuis l'extérieur.

---

## 3. Ce qui s'ouvre, et quand

| Chapitre | S'ouvre | Ce qui bloquait avant | Total ouvert |
|---|---|---|---|
| 1 | Le bourg (8). Le lac en visite guidée : L1 et L2 seulement, avec Roux | - | 8 (+2) |
| 2 | D12 ouest (D1 à D3), Ormes, Moulin-Neuf | Chantier en D3 : route barrée, feu de chantier | 19 |
| 3 | D12 est (D4, D5), lotissement, lac côté résidences (L1 à L3) | Sortie est : consigne de Collin, « pas hors du bourg sans ordre ». Lotissement : rue en tranchée, barrières | 28 |
| 4 | Fin de la D12 (D6, D7) | Route barrée pour verglas, puis rouverte | 30 |
| 5 | Forêt (sauf F7), base de loisirs (L4 à L6), sentier C2-F3 | Forêt : barrière fermée, panneau « chasse en cours » puis « coupe de bois ». Base : portail, « fermeture hivernale ». Sentier : portillon cadenassé | 40 |
| 6 | Le talus (F7) | Arbre tombé en travers du sentier | 41 |

Règles :
- Une barrière se voit toujours à l'écran (barrière, panneau, personne). Jamais de mur invisible.
- Si le joueur insiste, une seule boîte de texte explique. Exemple : « Route barrée. Demi-tour. »
- Les bords du monde (ouest de D1, est de D7) restent fermés : « Fin du secteur. »
- Au ch. 1, au lac, Roux rappelle le héros s'il s'éloigne. Le lac n'entre dans le voyage rapide qu'au ch. 3.

---

## 4. Le parcours du joueur, chapitre par chapitre

« Écrans » = nombre de changements d'écran à pied. « Voiture » = voyage rapide, ou trajet joué tout seul quand un collègue conduit.

### Chapitre 1 (10 écrans)

| Mission | Départ | Trajet | Écrans |
|---|---|---|---|
| La prise de poste | B1 | Entre dans la brigade : INT-01, 02, 03 | 0 |
| Le tour du bourg | B1 | B1, B2 (boulangerie), B4 (place). Fin sur la place | 2 |
| Le doudou perdu | B4 | Sophie Garnier (B4), René Girard (B2), puis B1, Nadia Morel (B6), retour à Léa (B4), retour brigade | 6 |
| La porte forcée | INT-01 | Voiture avec Roux. L1, L2, maison, retour L1. Voiture | 2 |

Le doudou fait faire le tour de l'anneau du bourg : le joueur apprend la carte sans s'en rendre compte.

### Chapitre 2 (8 écrans)

| Mission | Départ | Trajet | Écrans |
|---|---|---|---|
| L'accueil | INT-01 | Sur place | 0 |
| Contrôle sur la D12 | B1 | Voiture avec Benali jusqu'à D2. Sur place | 0 |
| Musique au Moulin (nuit) | B1 | Voiture. M1, M2 (voisin), M4 (fête), M3, M1 | 4 |
| Les outils de Mercier | B1 | Voiture. O1, O2 (ferme), O4, O3 (voisin), O1 | 4 |

### Chapitre 3 (18 écrans)

| Mission | Départ | Trajet | Écrans |
|---|---|---|---|
| Le permis piéton | B1 | B6 (école), retour | 2 |
| Les maisons du lac | B1 | Voiture. L1, L2, L3, retour. Au retour, M. Blanc attend en L2 | 4 |
| Le scooter de nuit | B1 | B2, B3, B7 (scooter), B4, B2 (boulangerie), B1 | 6 |
| Troisième plainte | B1 | À pied : B2, B3, B7, C1, C3. Retour C1, voiture | 6 |

### Chapitre 4 (16 écrans)

| Mission | Départ | Trajet | Écrans |
|---|---|---|---|
| Accident sur la D12 | B1 | Voiture jusqu'à D6. Balisage en D5, puis en D7, retour D6 | 4 |
| L'alarme de la pharmacie | B1 | B2, B3 (pharmacie), B7 (porte de service), B4, B6, B1 | 6 |
| Le marché du samedi | B1 | B6, B4 (marché), retour | 4 |
| Le véhicule de prêt | B1 | B5 (garage), retour | 2 |

### Chapitre 5 (16 écrans)

| Mission | Départ | Trajet | Écrans |
|---|---|---|---|
| Tranquillité vacances | B1 | Voiture. C1, C2, C4, C3, C1. Voiture. L1, L2, L3 | 6 |
| Baignade et vélos | L3 | L6 (plage, vélo trouvé), L5 (vélo rendu), L4, L1 | 4 |
| Où est M. Faure ? | B1 | Voiture. F1, F2, F4 (répartition), F6 (traces), F5 | 4 |
| La cabane | F5 | F6, F8. Marchand et Roux arrivent. Retour joué tout seul | 2 |

Le sentier C2-F3 reste un raccourci libre. Aucune mission ne l'impose.

### Chapitre 6 (15 écrans)

| Mission | Départ | Trajet | Écrans |
|---|---|---|---|
| Le tableau | INT-02 | Sur place | 0 |
| Les tournées | B1 | B2 (Mme Fournier), B4 (Sophie Garnier), B7, C1, C3 (le couple), C1. Voiture. O1, O2 (Mercier), O1 | 8 |
| La surveillance | B1 | Voiture. F1, F2, F4, F7 (talus) | 3 |
| Contrôle sur la D12 | F7 | Retour et voiture joués tout seuls, jusqu'à D7 | 0 |
| Les objets rendus | INT-01 | Mercier et le couple viennent à l'accueil. Voiture : L1, L2 (la montre), L1. Puis B6, B4 : fête sur la place | 4 |

**Bilan.** 83 changements d'écran en tout, soit 14 par chapitre en moyenne. Aucune mission ne dépasse 8. Le plus long trajet d'une traite fait 5 écrans (première visite du lotissement, chapitre 3). Les retours se font par une boucle ou par la voiture.

---

## 5. Le chapitre 1 en détail

### Légende commune

| Signe | Sens | Signe | Sens |
|---|---|---|---|
| `.` | herbe (libre) | `T` | toit (bloque) |
| `s` | chemin de terre (libre) | `B` | mur (bloque) |
| `p` | pavés (libre) | `F` | fenêtre (bloque) |
| `=` | chaussée (libre) | `E` | enseigne (bloque) |
| `-` | bordure de route (libre) | `P` | porte |
| `A` | arbre (bloque) | `H` | haie ou clôture (bloque) |
| `b` | buisson (bloque) | `M` `D` | mât, drapeau (bloque) |
| `h` | habitant | `V` | voiture de patrouille |
| `O` | fontaine (bloque) | `c` | banc (bloque) |
| `g` | portillon (libre) | `m` | boue (indice) |
| `j` | massif de fleurs (bloque) | `~` | eau (bloque) |

### Écran 1 : BOURG-01, la brigade (tel qu'il existe aujourd'hui)

```
    01234567890123456789
 0  ....................
 1  ....................
 2  .....TTTTTTTTTT.....
 3  .AAA.TTTTTTTTTTMD...
 4  .AAA.BBEEEEEEBBM....
 5  .AAA.BBBBBBBBBBM....
 6  ..A..BFFBBBBFFBM....
 7  .....BFFBPPBFFBM....
 8  .....BBBBPPBBBBM....
 9  .........ss.........
10  ...hh....ss.........
11  ...hh....ss.........
12  --------------------
13  =============VVVV===
14  =============VVVV===
15  -------------VVVV---
16  .................bb.
17  .................bb.
```

Le héros démarre sur le chemin, colonnes 9-10, lignes 9-10.

Retouches proposées (rien n'est modifié dans le code) :
1. Fermer les bords par une haie, sauf trois sorties : la route à l'ouest et à l'est (lignes 12 à 15), et un sentier au nord (colonnes 17-18) vers l'école.
2. Rendre la porte « active » : monter dessus fait entrer dans INT-01.
3. La voiture est sous la boîte de dialogue (lignes 13 à 15). Ce n'est pas gênant si A ouvre un menu plein écran. Sinon, la monter d'un cran est impossible ici : à trancher.

### Écran 2 : BOURG-04, la place de la Mairie

```
    01234567890123456789
 0  HHHHHHHHHHHHHHHHHHHH
 1  HHHHTTTTTTTTTTTTHHHH
 2  HAA.TTTTTTTTTTTT.AAH
 3  HAA.BBBBEEEEBBBB.AAH
 4  H...BFFBBPPBBFFB...H
 5  H...BFFBBPPBBFFB...H
 6  H..pppppppppppppp..H
 7  H.cppppppppppppppc.H
 8  H..ppppppOOpppppp..H
 9  H..ppppppOOpppppp..H
10  pppppppppppppppppppp
11  pppppppppppppppppppp
12  H..pppppppppppppp..H
13  H.AA....pppp....AA.H
14  H.AA....pppp....AA.H
15  HHHHHHHHHppHHHHHHHHH
16  HHHHHHHHHppHHHHHHHHH
17  HHHHHHHHHppHHHHHHHHH
```

- Sorties : ouest (lignes 10-11) vers l'école, est (lignes 10-11) vers la ruelle, sud (colonnes 9-10) vers la rue principale.
- Léa pleure à gauche de la fontaine (colonnes 7-8, lignes 8-9). Sophie Garnier est près du banc de droite.
- Le samedi (ch. 4), quatre étals se posent sur les pavés, lignes 6-7 et 12. Le stand de M. Perrin est à droite.
- Tout ce qui compte est au-dessus de la ligne 13.

### Écran 3 : LAC-02, la maison Fournier

```
    01234567890123456789
 0  AAAAAAAAAAAAAAAAAAAA
 1  AAAAAAAAAAAAAAAAAAAA
 2  ssssssssssssssssssss
 3  ssssssssssssssssssss
 4  HHHHHHHHHHHHHHggHHHH
 5  H...TTTTTTTT..ss...H
 6  H...TTTTTTTT..ss...H
 7  H.A.BBBBBBBB..ss...H
 8  H.A.BFFBPPBB..ss...H
 9  H...BFFBPPBB..ss...H
10  H.......mmssssss...H
11  H..jj...mm.........H
12  H..jj..........c...H
13  H..................H
14  HHHHHHHHHHHHHHHHHHHH
15  ~~~~~~~~~~~~~~~~~~~~
16  ~~~~~~~~~~~~~~~~~~~~
17  ~~~~~~~~~~~~~~~~~~~~
```

- Le chemin passe au nord (lignes 2-3). On entre dans le jardin par le portillon, puis on fait le tour.
- La porte visible est la porte arrière, côté lac : c'est elle qui a été forcée.
- La boue est juste devant. La trace de semelle (indice 1) s'examine avec A.
- Si le héros veut marcher dans la boue avant le relevé, Roux l'arrête. C'est la leçon « ne rien toucher ».
- Roux se tient à gauche de la boue, Mme Fournier près du banc.

### La première mission pas à pas : « La prise de poste »

Durée visée : 5 à 8 minutes. Aucun changement d'écran extérieur.

1. Écran titre, choix du prénom. Deux boîtes de texte : septembre, premier jour.
2. Le héros apparaît sur le chemin de BOURG-01. Le joueur a la main. Il apprend la croix tout seul.
3. L'habitant à gauche sert d'essai : A pour parler. Il indique la brigade. Ce n'est pas obligatoire.
4. Le joueur monte vers la porte. Il entre dans l'accueil (INT-01).
5. La cheffe Marchand l'accueille. Elle demande de la suivre. Le gendarme adjoint Petit salue depuis le comptoir.
6. Bureau (INT-02). L'adjudant-chef Collin dit trois phrases. La gendarme Roux se présente.
7. Marchand fait examiner le tableau d'enquête avec A. Il est vide : « Pour l'instant. »
8. Garage (INT-03). Benali montre la voiture : elle servira plus tard à rejoindre les autres zones.
9. Retour au bureau. Collin remet le carnet. Le jeu demande d'appuyer sur Start. Le carnet s'ouvre : une ligne, « Prise de poste : faite ».
10. Marchand montre le bureau du héros : c'est le point de sauvegarde. Première sauvegarde.
11. Phrase de bilan de Marchand. La mission « Le tour du bourg » s'ajoute au carnet. Marchand attend dehors, devant la brigade.

Ce que le joueur sait à la fin : marcher, parler, examiner, ouvrir le carnet, sauvegarder.

---

## 6. Règles de construction d'un écran

**Lisibilité**
1. Un repère unique par écran (fontaine, moulin, mât). On doit savoir où l'on est en un coup d'œil.
2. Trois sortes de sol au plus par écran. Le chemin montre toujours la sortie.
3. Quatre sorties au plus. Chaque sortie est un trou visible dans le bord (haie, clôture, eau, arbres).
4. Ce qui bloque a l'air de bloquer. Ce qui est libre a l'air libre. Une tuile = libre ou bloquée, jamais à moitié.
5. Même carte pour toutes les saisons et pour la nuit : seules les couleurs et quelques tuiles changent.

**Passages (héros de 16×16)**
6. Largeur minimale d'un passage : 2 tuiles (16 pixels). Rues et chemins principaux : 3 ou 4 tuiles.
7. Une sortie fait 2 tuiles au moins. Elle est aux mêmes colonnes (ou lignes) des deux côtés du bord.
8. Deux tuiles libres derrière chaque sortie : le héros n'arrive jamais collé à un obstacle.
9. Pas de cul-de-sac sans raison (une porte, un personnage, un objet).
10. Aujourd'hui, le code ne teste que les pieds du héros (8×8). Il passe donc dans 1 tuile, mais c'est laid : on garde 2.

**Portes et intérieurs**
11. Porte de 2 tuiles, sur le mur du bas d'un bâtiment, avec 2 tuiles libres devant.
12. Une porte = un intérieur. L'intérieur tient sur un écran, pièce centrée, sortie en bas au milieu.

**Personnages**
13. Trois personnages au plus par écran extérieur, quatre en intérieur (à confirmer avec le document technique).
14. Jamais dans un passage de 2 tuiles, ni à moins de 2 tuiles d'une sortie ou d'une porte.
15. Une tuile libre tout autour, pour pouvoir leur parler de trois côtés.
16. Pas plus de quatre personnages sur une même ligne horizontale, héros compris (limite de la console, à vérifier).

**Boîte de dialogue**
17. Personnages, portes, objets à examiner et indices : lignes 0 à 12 seulement.
18. Lignes 13 à 17 : décor, passage et sorties. Rien qu'on doive voir pendant qu'on lit.
19. Un personnage en ligne 11 ou 12 s'aborde par le côté ou par le haut, pour que le héros reste visible.

**Voiture**
20. Un point de stationnement par zone, au bord de la route, près de l'entrée de la zone. Place de 4×3 tuiles.

**Avant de valider un écran**
- Toutes les sorties mènent au bon voisin, dans les deux sens.
- On peut atteindre chaque porte et chaque personnage.
- On ne peut se coincer nulle part.
- Avec la boîte ouverte, on voit encore celui qui parle.

---

## 7. Questions ouvertes pour l'auteur

1. **D12.** Le concept l'ouvre au chapitre 3, la bible y place un contrôle dès le chapitre 2. Proposition retenue ici : moitié ouest au chapitre 2, moitié est au chapitre 3. D'accord ?
2. **Chapitres 4 et 6.** Le concept veut une zone nouvelle par chapitre. Ici, le chapitre 4 n'ouvre que 2 écrans de route et le chapitre 6 un seul. Suffisant ?
3. **Sentier nord de la brigade.** Il ferme l'anneau du bourg, mais demande de retoucher l'écran déjà fait. On le fait ?
4. **Voiture.** Est-elle dessinée à tous les points de stationnement à la fois (plus simple), ou seulement là où on l'a laissée ?
5. **Arrivées « en mission ».** Pour le contrôle, l'accident et l'interpellation, la voiture se gare sur le lieu de la mission, hors du point de stationnement. Accepté ?
6. **Bord de Vère (BOURG-08)** et **Moulin-Neuf à 4 écrans.** Ce sont les premiers à réduire si le temps manque. On les garde ?
7. **Quatrième vol (ch. 5).** La bible ne dit pas où. Proposition : une maison de l'impasse (COT-04). À valider.
8. **Objets rendus.** Ici, deux victimes viennent à l'accueil et le héros ne se déplace que chez Mme Fournier. La bible dit « brigade, village ». Cela convient-il ?
9. **L'habitant de l'écran de la brigade.** Qui est-ce ? Proposition : Sophie Garnier, en tournée.
10. **Cabane.** Au chapitre 5, on voit l'intérieur par la fenêtre (une image fixe ou un texte ?). On n'y entre qu'au chapitre 6.
11. **Barrières.** « Chasse en cours », « verglas », « fermeture hivernale » : formulations à relire pour le réalisme (à vérifier).
12. **Taille totale.** 41 écrans extérieurs et 15 intérieurs : est-ce tenable, ou vise-t-on moins pour une première version ?
