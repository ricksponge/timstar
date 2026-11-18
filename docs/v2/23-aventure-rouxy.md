# 23 - L'aventure de Rouxy

**Depuis le 18 novembre 2026, au soir (T79) : ce document est une RÉSERVE.** Le jeu n'a plus qu'un seul personnage jouable, Timothée ; Rouxy n'a plus d'aventure à part. Son contenu **n'est pas perdu** : il fournit des **scènes d'empathie** de 2 à 5 minutes dans les missions de Timothée (`24-scenes-empathie.md`), où l'on joue un chien qui vit sa journée. Scènes qui puisent ici : S1 (« Le coin de la rue », décembre), S5 (« Le torchon tombé »), et, en réserve, « Le parapluie », « Biscotte », « Le caneton ». Le reste de ce document (épisodes, missions, écrans, coffres, collection, lots) **n'est plus la cible de décembre** : il attend les mises à jour d'après décembre. **Règle absolue : Timothée ne joue jamais ses parents en train de s'occuper de lui.** Les chiffres de ce document décrivent l'aventure complète d'origine.

Version 2, jeu à quatre personnages. Document de pré-production.
`00-cadre.md` fait foi. Les lieux et les habitants viennent de `03-bible-narrative.md` et de `04-level-design.md`.
« (proposition) » : choix de ce document, à valider. « (à caler) » : dépend d'un autre document de `docs/v2/` écrit en parallèle (systèmes communs, monde commun, autres aventures).
**Mis à jour le 17 novembre 2026 :** Rouxy vit au **Plessis-Robinson**, une vraie ville de banlieue, et non plus dans un village de campagne. Ses lieux et ses amis animaux changent de décor ; ses mécaniques, ses mini-jeux et son fil rouge ne changent pas. La partie 11 dit ce que le changement a coûté.
**Troisième mise à jour du 17 novembre 2026, le soir :** la factrice s'appelle **Josiane** (le dernier rôle sans nom de l'aventure) ; les grands-parents ont maintenant un intérieur qu'on peut visiter (`04`, partie 2.4). Voir `00-cadre.md`, « Les six décisions du soir ».

**Seconde mise à jour du 17 novembre 2026 :** on sait maintenant à qui est le chien. **Rouxy est le chien de la famille** : **Maximilien** (le gendarme), **Émilie** (l'éducatrice) et **Timothée** (l'élève de 6e). Ses « humains » ne sont plus deux dessins neutres : ce sont les trois autres héros, déjà dessinés (**2 dessins en moins**). Et la dizaine d'habitants de la ville qui restaient à écrire (question 13) sont maintenant la famille : grands-parents, oncle, tante, cousins. Ses mécaniques ne changent pas d'une ligne.

Tout est fictif, sauf le nom de la ville. Aucune recherche en ligne n'a servi à ce document : pas de liste de sources.

---

## 1. L'aventure en dix lignes

1. Rouxy est un cocker roux aux longues oreilles. Il vit au Plessis-Robinson, **chez maman** (Émilie), square François Rude, dans une maison avec son panier. Timothée y a sa chambre ; Maximilien, lui, vit ailleurs (rue Paul Rivet) et Rouxy ne s'y rend pas.
2. Chaque épisode est une sortie : il passe par la chatière et suit sa truffe.
3. Il suit des odeurs, rapporte des objets, creuse, se faufile là où personne ne passe.
4. Il se fait des amis : un chat, des canards, une poule, une vieille chienne, un écureuil.
5. Les habitants le connaissent tous, et la moitié sont de sa famille. Ils le caressent et lui glissent un petit quelque chose.
6. Sans le savoir, il rend service aux trois autres : il rapporte, il déterre, il attend au coin de la rue.
7. Il range ses trouvailles dans sa cachette : c'est sa collection.
8. Une odeur revient partout, qu'il ne connaît pas. Elle est violette. C'est le fil rouge.
9. Au fil des saisons, il en trouve six morceaux. Le soir de la fête de la ville, il la suit jusqu'au bout.
10. Au bout de la berge, près d'une vieille écluse, il trouve un animal timide. Il devient son ami secret (question 3 : la loutre est peu vraisemblable dans un étang de ville).

**Le ton.** Tendre et drôle, jamais triste. C'est l'aventure qu'on lance quand lire fatigue.

- Rouxy ne se perd jamais vraiment : la maison est toujours à une odeur de là.
- Il ne risque rien : pas de voiture qui roule près de lui, pas de chute qui fait mal, pas d'animal méchant.
- Il n'est jamais grondé durement. Au pire : un doigt levé, un sourire, et le paillasson.
- Aucun chrono, aucune note, aucun échec. Chaque mission se termine et ouvre un coffre.
- Aucun animal blessé ni chassé pour de vrai. Pas de fourrière, pas d'abandon, pas de feu d'artifice.

---

## 2. Jouer un chien

Ce qui ne change pas : écrans fixes, 4 directions, collisions par case, sortie par un bord, scripts et drapeaux.

### 2.1 Les touches

| Touche | Humains (version 1) | Rouxy |
|---|---|---|
| Croix | Marcher | Trotter (même vitesse) |
| B maintenu | Marcher vite | Courir, oreilles au vent |
| A | Parler, examiner | Une action, selon ce qu'il y a devant (2.4) |
| Start | Le carnet | La truffe (2.7) |

Il n'y a pas de dialogue à choix. Rouxy ne parle pas : il aboie, remue la queue, penche la tête.

### 2.2 L'odorat : la piste d'odeur

**Le principe.** Rouxy renifle une source (un objet, une personne, un endroit). Une piste s'allume. Elle mène, écran après écran, jusqu'à l'arrivée.

**Ce qu'on voit.** Des petites traces flottent au ras du sol : 6 au plus par écran, de la position de départ jusqu'à la bonne sortie. Elles ondulent sur 2 images. Chaque famille d'odeur a une couleur **et** une forme, pour qu'on la reconnaisse même sans les couleurs.

| Famille | Couleur | Forme de la trace |
|---|---|---|
| À manger | Jaune | Petite volute ronde |
| Les gens | Bleu | Semelle |
| Les animaux | Vert | Patte |
| L'odeur inconnue | Violet | Étoile |

**Comment elle guide sans frustrer.**

- La piste ne s'efface jamais. Pas de temps limité.
- Sur le bon écran, les traces sont là dès l'arrivée. La dernière touche la sortie à prendre.
- Sur un mauvais écran, pas de trace. Rouxy s'arrête, penche la tête (bulle « ? ») et se tourne vers le bon côté.
- A dans le vide : Rouxy lève la truffe et la pointe vers la suite de la piste. C'est l'aide, toujours disponible.
- À l'arrivée : la source clignote, petit air joyeux, la queue remue.
- Une seule piste active à la fois. Elle se rallume toute seule si on reprend la partie.

**Pour le programme.** Une piste est une petite table : pour chaque écran traversé, la liste des cases des traces et la direction de la sortie. Les écrans hors piste donnent seulement une direction. Les traces sont des objets 8×8 (pas des tuiles de fond) : rien à remettre en place quand la piste s'éteint. Elles ne sont jamais à plus de 2 sur la même ligne, pour respecter la limite de 10 objets par ligne.

Variantes sans code nouveau : sous la pluie, la piste est coupée dehors et reprend sous les abris ; dans la neige, les traces sont des pas dessinés dans le blanc.

### 2.3 Les passages bas

Un nouveau type de bloc : `BAS`. Libre pour Rouxy, plein pour les humains. Un seul test en plus dans la routine de collision.

- On le reconnaît toujours : une ouverture sombre et basse, avec une petite patte dessinée à côté.
- Quatre dessins : chatière, trou dans la haie, dessous de barrière, buse sous le chemin.
- Un passage bas relie deux écrans voisins, ou deux coins d'un même écran. Jamais de labyrinthe.
- Les humains qui essaient reçoivent une boîte de texte amusante (« Trop bas pour toi. »).
- La liste des passages est dans le document du monde commun (à caler).

### 2.4 Le bouton A

Une seule règle : A agit sur ce qui est juste devant. Une petite icône en haut à droite montre à l'avance ce que A va faire.

| Devant Rouxy | A fait | Icône |
|---|---|---|
| Une personne, gueule vide | Se faire caresser (cœur, la queue remue) | Main |
| Une personne ou un panier, objet en gueule | Donner, poser | Flèche vers le bas |
| Un animal, une porte fermée | Aboyer doucement (« ouaf ») | Ondes |
| Un objet à porter | Le prendre dans la gueule | Gueule |
| Une source d'odeur | Renifler : la piste s'allume | Truffe |
| De la terre meuble | Creuser (3 appuis) | Patte |
| Rien, gueule pleine | Poser l'objet par terre | Flèche vers le bas |
| Rien, gueule vide | Flairer : pointer vers la piste | Truffe |

Ordre de priorité : personne, animal, objet, odeur, terre. C'est une table de 8 lignes, lue de haut en bas.

### 2.5 Porter dans la gueule

- Un seul objet à la fois. Un octet en mémoire : « rien » ou le numéro de l'objet.
- L'objet se voit : un petit dessin 8×8 collé devant le museau.
- Prendre un deuxième objet pose le premier à la place.
- Un objet posé reste où il est (3 octets : écran, colonne, ligne). On ne peut pas le perdre.
- Gag récurrent : si l'objet se mange (croûton, saucisse), Rouxy bave. Il ne le mange jamais avant la livraison.

### 2.6 Les réactions des gens et des animaux

| Qui | Réaction | Pour le programme |
|---|---|---|
| Habitants | Se tournent vers Rouxy, bulle cœur. Certains donnent une friandise la première fois de chaque épisode. | Script d'habitant ordinaire, sans texte |
| Habitant pressé | Bulle « ! », puis sourire. Il ne gronde pas. | Idem |
| Chats | Dos rond si on arrive en courant, puis saut sur un muret. Si on arrive au pas : ronron. | Test « B est-il tenu ? » à l'approche |
| Canards | Un aboiement les fait avancer de 2 cases, tout droit, en file. | Commande `marcher` existante |
| Poules | S'écartent d'une case en caquetant, puis reviennent. | Idem, aller et retour |
| Vieille chienne, loutre | Ne bougent pas. Truffe contre truffe. | Mimique seule |

Règle d'or : un animal ne fuit jamais loin et n'a jamais peur longtemps. Courir après quelqu'un ne rapporte rien.

### 2.7 La truffe (Start)

Elle remplace le carnet. Trois pages, sans un mot.

| Page | Ce qu'on voit | Règle |
|---|---|---|
| Odeurs | Une grille de 16 pictogrammes, entourés de la couleur de leur famille. En haut : la mission en cours en trois dessins (objet, flèche, personne). | Une odeur inconnue est une silhouette grise. L'odeur violette se remplit par sixièmes. |
| Cachettes | Le schéma de la commune du carnet, avec un os sur chaque cachette trouvée et une patte sur chaque passage bas connu. | La maison est toujours marquée. |
| Amis | Les portraits des amis, avec 0 à 3 cœurs. | Un cœur par épisode partagé. Jamais de cœur perdu. |

Les pages communes (collection, changer de personnage) viennent des systèmes communs (à caler).
Le panier de Rouxy, chez maman, est son point de sauvegarde : il s'y couche, « zzz ».

---

## 3. Les personnages

### Rouxy

Cocker roux, longues oreilles qui traînent, queue toujours en mouvement. Joyeux, gourmand, curieux, très attaché aux gens. Il a peur d'une seule chose : l'aspirateur (gag, jamais montré de près).

### Ses humains

**C'est la famille des quatre héros** (décision de l'auteur, `00-cadre.md`) : **Maximilien**, **Émilie** et **Timothée**. Ils sont déjà dessinés : les deux dessins neutres de la version précédente de ce document **ne sont plus nécessaires**.

À hauteur de chien, chacun est d'abord une odeur et une habitude :

| Son humain | Pour Rouxy, c'est... | Sa bulle habituelle |
|---|---|---|
| **Timothée** | Le cartable et le tapis de la chambre. Il part le matin, il revient l'après-midi : c'est pour cela que Rouxy va l'attendre au coin de la rue | Cartable, cœur |
| **Émilie** | Le sac qui sent le pain d'épices et la terre du jardin. Elle dit « toi encore ? » et elle ouvre quand même | Main, cœur |
| **Maximilien** | La voiture qui s'arrête devant le square, les clés. Maximilien passe déposer Timothée : Rouxy l'entend arriver avant tout le monde | Clés, « ! » puis cœur |

Règle de ton : **aucun des trois ne gronde**. Au pire, un doigt levé et le paillasson (partie 1). La maison reste le lieu calme où l'épisode commence et finit.

### Ses amis animaux (6)

| Nom | Animal | Où | Caractère |
|---|---|---|---|
| Moustache | Chat gris | Boulangerie, arrière-cours | Digne, boudeur, câlin en secret |
| Plume | Cane | Les pontons de l'étang | Cheffe de file, autoritaire, compte ses canetons |
| Cocotte | Poule rousse | L'enclos des jardins partagés | Étourdie, s'affole pour rien, oublie tout de suite |
| Biscotte | La vieille chienne de papi Jacques | Cabane de sa parcelle, aux jardins partagés | Calme, sage, dort beaucoup |
| Noisette | Écureuil | La lisière du bois, au bout du parc | Farceur, chipe ce qui roule |
| Gribouille | Loutre (à revoir, question 3) | La berge basse, la vieille écluse | Timide, joueuse, ne se montre qu'à Rouxy |

### Les gens de la ville, à hauteur de chien

**Ce sont les gens de la ville, et non plus ceux du village.** Les 12 habitants de la bible narrative restent au village, avec le gendarme : Rouxy ne les rencontre plus. **La question 13 est maintenant réglée** : la dizaine d'habitants de la ville qui restaient à nommer, c'est **la famille**. Rouxy les connaît par leur odeur et par ce qu'ils ont dans les poches. Il reste seulement deux rôles sans nom, qui n'en ont pas besoin.

| Qui | Où | Pour Rouxy, c'est... | Sa bulle habituelle |
|---|---|---|---|
| **papi Jacques** | Sa parcelle, aux jardins partagés (RIV-03) | La musette du casse-croûte, et Biscotte qui dort. Il gratte derrière l'oreille sans arrêter de parler. | Os |
| **mamie Myriam** | La médiathèque (CEN-02, INT-32), la boîte à livres (QUA-01) | Les meilleures caresses, un gilet qui sent la lavande. Elle sort toujours avec un biscuit. | Main |
| **papy Pierre** | Les pontons de l'étang (PRC-02) | Le bâton. Il le lance sans se lever, pendant des heures. | Balle |
| **mamie Claudine** | Le marché du samedi (CEN-02), l'immeuble de la rue de l'École | Un panier qui perd ses légumes, un parapluie oublié quelque part. | Lettre, cœur |
| **tata Virginie** | La boulangerie de la Grande Rue (CEN-01) | L'odeur du pain. Un croûton tombe toujours. | Pain |
| **tonton Jean-Claude** | La station du tramway (CEN-03) | Un bruit énorme et une main par la fenêtre. Rouxy ne monte pas : panneau « chien barré ». | « ! » puis cœur |
| **Maria** et **Lola**, 9 et 6 ans | L'aire de jeux du parc (PRC-02), la rue de l'École | La balle, la carotte du bonhomme de neige. Toujours partantes. | Balle |
| **Giovanni**, 16 ans | La Grande Rue, devant la boulangerie | Des cagettes à porter, et un morceau qui tombe « par hasard ». | Pain |
| **Josiane**, la factrice | Toute la ville (sa tournée) | La sacoche aux biscuits. Il l'adore. | Lettre, cœur |
| Le brocanteur | Le stand du marché (CEN-02) | Mille vieilles odeurs. Il échange des trésors. | Os |

- **Les cousins du collège** (Enzo, Agathe, Louane) se croisent au coin de la rue, à l'heure de la sortie, avec Timothée. Enzo y attend Timothée pour rentrer avec lui ; **Malo**, le grand élève du collège, n'est pas de la famille et ne croise pas Rouxy.
- **Léa** est la cousine du village : Rouxy ne la rencontre jamais, parce qu'il ne va jamais au village. Il la rencontre une fois par an, à la **fête de la ville** (épisode 12), quand la famille du village monte en ville.
- Rouxy croise aussi les trois autres héros, qui sont ses humains (section 5). Il ne croise pas le livreur : l'enquête reste dans l'aventure du gendarme.

---

## 4. Les épisodes (12)

Chaque épisode dure 15 à 30 minutes. Il commence et finit dans le panier. 39 missions en tout, donc 39 coffres.
« Maison » : la maison de Rouxy est **la maison C, chez maman** (`04`, partie 2.4) : la pièce du panier (INT-24, donnée INT-09). **Le jardin et la chatière ne sont pas dessinés** (la zone des intérieurs n'a pas de passage bas) : ils attendent un ticket, et le panier suffit pour décembre. La lettre est une donnée, pas un écran neuf.

### Épisode 1 - « La truffe au vent » (centre-ville, septembre)

| Mission | Le joueur fait | Mécanique |
|---|---|---|
| La chatière | Sort de la maison, trotte, court | Déplacement, passage bas |
| La bonne odeur | Renifle l'air, suit le pain jusqu'à la boulangerie (CEN-01) | Piste jaune |
| La pantoufle | Rapporte au jardin la pantoufle de Maximilien, oubliée dehors | Prendre, porter, donner |

**Fin.** Caresse de Timothée, panier, « zzz ». La page Odeurs s'ouvre avec deux dessins.

### Épisode 2 - « Le gant de Josiane » (tour du centre et du quartier, septembre)

| Mission | Le joueur fait | Mécanique |
|---|---|---|
| Le gant tombé | Voit le gant tomber sur la place du Marché, le prend, le renifle | Prendre, renifler |
| La tournée | Suit Josiane, la factrice : CEN-02, CEN-03, QUA-03, QUA-01, CEN-01 | Piste bleue |
| Le biscuit | Lui rend le gant devant la boulangerie | Donner |

**Fin.** Elle le caresse. Première carte d'ami. On a fait le tour du quartier sans s'en rendre compte.

### Épisode 3 - « Moustache » (boulangerie, arrière-cours, bord de l'étang, octobre)

| Mission | Le joueur fait | Mécanique |
|---|---|---|
| Le chat sur le muret | Approche au pas, sans courir | Réaction du chat |
| Le cadeau | Va chercher un bouchon derrière la haie et le lui apporte | Passage bas, porter |
| Les funambules | Suit Moustache sur le muret de l'arrière-cour (ARC-01, ARC-02) | Mini-jeu « muret » |
| La cachette | Passe par le passage bas de la pelouse (PRC-02) et creuse sous le grand saule (ARC-04) : sa cachette | Creuser |

**Fin.** Sieste à deux sur le seuil de la boulangerie. Au bord de l'étang, une étoile violette : première bouffée de l'odeur inconnue (1/6). **Fin de la version du 15 décembre.**

### Épisode 4 - « Jour de pluie » (centre-ville, novembre)

| Mission | Le joueur fait | Mécanique |
|---|---|---|
| Les flaques | Saute dans cinq flaques, pour le plaisir | Déplacement |
| Le parapluie | Porte à mamie Claudine le parapluie qu'elle a oublié à la mairie, d'abri en abri | Piste coupée par la pluie |
| Pattes propres | S'essuie sur le paillasson avant d'entrer | Bulle, tuile « paillasson » |

**Fin.** Une serviette, un radiateur. Dans la vase du bord de l'étang : une patte palmée (2/6).

### Épisode 5 - « Tout blanc » (centre-ville, parc, janvier)

| Mission | Le joueur fait | Mécanique |
|---|---|---|
| Les pas dans la neige | Suit des pas jusqu'à l'aire de jeux du parc (PRC-02) | Piste en traces de pas |
| La moufle | Déterre une moufle et la pose sur le portail | Creuser, poser |
| Le bonhomme | Apporte une carotte, puis un bâton, à Maria et à Lola | Livrer deux fois |

**Fin.** Le bonhomme de neige porte le foulard de Rouxy. Pas de morceau d'odeur : la neige cache tout.

### Épisode 6 - « La nuit du boulanger » (centre-ville, nuit d'hiver)

| Mission | Le joueur fait | Mécanique |
|---|---|---|
| Sans bruit | Traverse le centre au pas. S'il court, une fenêtre s'allume : « chut ». | Test de B, bulle |
| Le torchon | Rapporte à tata Virginie le torchon tombé devant la boulangerie | Porter, donner |
| Le scooter | Suit le bruit d'un scooter de livraison jusqu'à l'arrière-cour | Piste bleue |

**Fin.** Deux yeux brillent sous un ponton, puis « plouf » (3/6). Croissant tiède, retour au panier avant le réveil de la maison.

### Épisode 7 - « Le marché du samedi » (place du Marché, mars)

| Mission | Le joueur fait | Mécanique |
|---|---|---|
| Mille odeurs | Renifle trois étals : trois dessins de plus dans la truffe | Renifler |
| Le poireau | Rattrape le poireau tombé du panier de mamie Claudine | Piste, porter |
| La balle | Rapporte la balle de Maria, cinq fois | Mini-jeu « balle » |
| Le troc | Échange un vieil os contre une médaille au stand du brocanteur | Porter, donner |

**Fin.** La médaille au collier. Un étal de poisson sent un peu le violet (4/6).

### Épisode 8 - « Les canards de l'étang » (parc, avril)

| Mission | Le joueur fait | Mécanique |
|---|---|---|
| Combien sont-ils ? | Compte les canetons de Plume | Mini-jeu « canards » |
| Le petit dernier | Ramène un caneton vers la file, par petits aboiements | Réaction des canards |
| Sous le ponton | Passe sous le ponton, trouve un coquillage ouvert | Passage bas, renifler |

**Fin.** Toute la file défile devant Rouxy. Le coquillage sent le violet (5/6).

### Épisode 9 - « Les jardins partagés » (RIV-03, mai)

| Mission | Le joueur fait | Mécanique |
|---|---|---|
| Cocotte | Ramène trois poules dans leur enclos, sans courir | Réaction des poules |
| Le casse-croûte | Porte la musette de papi Jacques jusqu'à sa parcelle, en bavant | Livrer |
| Biscotte | Déterre un os près de la cabane et l'offre à la vieille chienne | Creuser, donner |

**Fin.** Sieste sous la cabane avec Biscotte.

### Épisode 10 - « L'été à l'étang » (parc et berge, juillet)

| Mission | Le joueur fait | Mécanique |
|---|---|---|
| Le bâton | Rapporte le bâton lancé par papy Pierre, depuis son ponton | Mini-jeu « balle » |
| Le chapeau envolé | Suit le chapeau le long de la rive, de PRC-02 à RIV-02 | Piste bleue |
| Les roseaux | Se faufile dans les roseaux : un nid d'herbes, vide et tiède | Passage bas, renifler |

**Fin.** Rouxy se secoue : tout le monde est mouillé, tout le monde rit. Le nid sent le violet (6/6) : l'étoile est complète.

### Épisode 11 - « Le bois qui sent bon » (lisière du bois, fin d'été)

| Mission | Le joueur fait | Mécanique |
|---|---|---|
| Au voleur ! | Noisette a chipé la balle : suivre sa piste | Piste verte |
| Les noisettes | Retrouve trois noisettes enterrées | Mini-jeu « creuser » |
| La casquette | Trouve une casquette, la porte, la pose sur le sentier (PRC-03) | Porter, poser |

**Fin.** Noisette rend la balle et garde une noisette. Retour au crépuscule.

### Épisode 12 - « La fête de la ville » (place du Marché, berge, vieille écluse, septembre)

| Mission | Le joueur fait | Mécanique |
|---|---|---|
| Les lampions | Tire la guirlande de la mairie à la fontaine | Porter |
| Le buffet | Raccompagne les canards venus au buffet | Réaction des canards |
| La grande piste | Suit enfin l'étoile violette : place, parc, berge basse, vieille écluse (BRG-01) | Piste violette, passages bas |
| Gribouille | Offre un trésor de sa cachette à la loutre | Porter, donner |

**Fin.** Truffe contre truffe. Retour sur la place : tous les amis sont là, toute la famille aussi — même Léa, venue du village —, musique. Rouxy s'endort sous la table. Dans la truffe, l'étoile devient le portrait de Gribouille.

---

## 5. Les croisements avec les trois autres aventures

Règle : chaque côté se joue seul et se termine seul. Si l'autre côté a déjà été joué, un petit détail en plus apparaît (des traces de pattes, un peu de bave). Rien n'est jamais bloqué. Côté Rouxy, ce sont de petites scènes en plus dans l'épisode, sans coffre.

**Les trois autres sont ses humains**, et cela ne change rien à ses mécaniques : Rouxy ne comprend ni les métiers, ni les liens. Il reconnaît une odeur, il veut une caresse. Deux croisements nouveaux naissent de la famille (n° 9 et n° 10), et **la question 8 est réglée** : il y a bien un croisement avec le gendarme en ville, hors service — le soir, quand il rentre.

| N° | Épisode | Côté Rouxy | Côté de l'autre personnage |
|---|---|---|---|
| 1 | 1 | Il trouve un doudou près de la fontaine, le promène, le pose sur le seuil de la Maison bleue contre un croûton. | **Émilie** : le doudou d'un petit, perdu la veille, attend sur le seuil. Personne ne sait comment il est arrivé là. |
| 2 | 4 | Il trouve un carnet sous la pluie et le pose sur le paillasson de la mairie. | Aucun autre personnage. Une bonne action pour rien, un peu mâchouillée : c'est le gag. |
| 3 | - | *(supprimé)* La casquette du promeneur de la forêt. | **Rouxy ne croise jamais son humain au travail** : Maximilien est en service au village, où le chien ne va jamais. Sa mission « Où est M. Faure ? » garde la casquette, trouvée par un chien du village, sans nom (`21`, partie 4 bis). |
| 4 | 2 | Il ramasse une carte tombée d'un cartable et la donne à l'adulte de la grille du collège. | **Timothée**, scène « objet perdu » : la carte est à l'accueil. On apprend à qui demander. |
| 5 | 5 | Il déterre une moufle et la pose sur le portail. | **Timothée** : la moufle perdue la veille est sur le portail, sur le chemin du collège. |
| 6 | Tous | Il attend, assis au coin de la rue, à l'heure de la sortie. | **Timothée** : on peut le caresser en rentrant. Un moment calme, sans enjeu. |
| 7 | 7 | Il rapporte un trousseau de clés tombé au marché, jusqu'à une porte qu'il ne connaît pas (la Maison bleue est à l'angle de la place). | **Émilie** : ses clés sont sur le seuil de son lieu de travail. |
| 8 | 10 | Il pose sa balle aux pieds d'un jeune assis à l'écart, et attend. | **Émilie** : au bord de l'étang, le jeune lance la balle, puis invite les autres à jouer. Elle dit en une boîte que c'est son chien, et rien de plus. |
| 9 | 4, et tous les soirs | Il entend la voiture devant le square, court à la porte, saute sur **Maximilien** qui dépose Timothée. Une bulle, deux images. | **Maximilien** (21, n° 1) : il passe, en civil, avant de rentrer chez lui, rue Paul Rivet. Le chien le repère avant tout le monde. |
| 10 | Libre | Il rencontre un chien perdu, sans collier, et le conduit jusqu'à sa propre porte, où son humain le prend en charge. | **Maximilien** (21, n° 8, mission libre L4) : en civil, devant chez lui, il conduit le chien trouvé à la mairie. |

Rouxy ne comprend rien de tout cela. Il voulait une caresse ou un croûton. C'est ce qui est drôle. **Il ne va jamais au village** : même quand son humain y travaille toute la journée, le chien reste en ville (`04`, partie 4.2, raison 12).

---

## 6. Les coffres et la collection

Un coffre par mission (règle commune). Pour Rouxy, le coffre est une vieille boîte qu'il ouvre du museau.

| Famille | Nombre | Exemples | À quoi ça sert |
|---|---|---|---|
| Os | 10 | Petit os, os à moelle, os en corde, os géant | Trésor : se range dans la cachette |
| Jouets | 10 | Balle, canard qui couine, corde à nœuds, vieux chiffon | Trésor. Certains s'essaient à la maison (2 images, un bruit). |
| Colliers | 6 | Rouge, bleu, vert, à pois, à médaille, de fête | Change la couleur du collier (une couleur de palette) |
| Foulards | 6 | Carreaux, pois, rayures, de neige, de fête, de pluie | Un petit dessin 8×8 au cou |
| Cartes d'amis | 12 | Les 6 animaux, puis papi Jacques, mamie Myriam, papy Pierre, mamie Claudine, tata Virginie et tonton Jean-Claude | Remplit la page Amis |
| **Total** | **44** | | |

- 39 coffres de mission, plus 5 trésors enterrés (les cachettes), donnent les 44 objets. On peut tout avoir. **Le total ne change pas** : les 6 cartes d'habitants deviennent 6 cartes de famille, une pour une. Ses humains n'ont pas de carte : on les voit tous les jours.
- **Coffres rares** (4) : chacun rend un mini-jeu rejouable depuis la maison.
- **Le badge de chaque épisode** (12) va dans la page Badges et s'ajoute aux 44 objets (`02`, partie 7).
- **La cachette** : un écran à part (ARC-04, atteint par un passage bas depuis la pelouse du parc, PRC-02). Les trésors y sont posés un à un, bien visibles. C'est la collection, sans liste ni texte.

---

## 7. Les mini-jeux (4)

Aucun chrono, aucune défaite. On peut arrêter avec B.

| Mini-jeu | Règle | Pour le programme |
|---|---|---|
| Rapporter la balle | La balle tombe sur un point parmi trois. Courir, la prendre, la ramener. Cinq lancers. | Objet porté, un tirage parmi 3 |
| Creuser | Six carrés de terre. On renifle : 1, 2 ou 3 volutes disent si c'est loin ou près. Trois trésors. | Une table de 6 cases, un compteur |
| Le muret | Rouxy avance sur le muret. Il penche à gauche ou à droite : appuyer de l'autre côté. S'il tombe, c'est dans l'herbe, et il repart du dernier poteau. | Un compteur d'équilibre de -3 à +3 |
| Compter les canards | Des canetons passent derrière les roseaux. Puis trois cartes à points : choisir la bonne. Mauvaise carte : ils repassent, plus lentement. | Un compteur, un choix à 3 |

---

## 8. Tout dire sans texte

### Les bulles

- Une bulle = un pictogramme de 16×16 au-dessus de la tête, pendant 1 seconde ou jusqu'à A.
- Deux bulles de suite au plus. Exemple : « gant » puis « ? » = « As-tu vu mon gant ? ».
- Les humains ont droit à une phrase courte, dans la boîte habituelle : une seule boîte, une ligne ou deux (« Bon chien ! »). Elle double toujours une bulle. On peut finir tout le jeu sans la lire.

### Les pictogrammes (30)

| Groupe | Pictogrammes |
|---|---|
| Actions (6) | Truffe, gueule, patte, ondes d'aboiement, main, flèche vers le bas |
| Humeurs (6) | Cœur, « ? », « ! », note de musique, « zzz », goutte de bave |
| Objets et odeurs (10) | Pain, os, balle, pantoufle, lettre, poisson, gant, clé, doudou, étoile violette |
| Lieux et sens (5) | Maison au panier, flèche de direction, cartable, eau, cachette |
| Divers (3) | « Chut », paillasson, carte à points (1 à 5) |

Un épisode charge 12 pictogrammes au plus (48 tuiles).

### Les mimiques de Rouxy (26 images de 16×16)

| Mimique | Images | Mimique | Images |
|---|---|---|---|
| Trot (bas, haut, côté) | 6 | Queue qui remue, assis | 2 |
| Course, oreilles en arrière | 6 | Tête penchée | 1 |
| Renifler | 2 | Dormir | 2 |
| Creuser | 2 | Se secouer | 2 |
| Aboyer | 2 | Sauter de joie | 1 |

La gauche est le miroir de la droite. L'objet en gueule et le foulard sont des petits dessins posés par-dessus : aucune image en plus.

### Les bruitages (12)

Aboiement joyeux, « ouaf » doux, reniflement, grattement, « plouf », jouet qui couine, ronron, coin-coin, cot-cot, petit air « odeur trouvée », petit air « ami », tintement de médaille. Le bruit du coffre est commun. Deux musiques propres : le thème de Rouxy (léger, sautillant) et la berceuse du panier.

---

## 9. Ce que cela demande

### Au moteur, en plus du jalon 1

| N° | Travail | Tickets |
|---|---|---|
| 1 | Héros « chien » : planche de dessins, type de bloc `BAS` | 1 |
| 2 | Action du bouton A selon ce qu'il y a devant, icône d'action | 1 |
| 3 | Objet en gueule : prendre, poser, donner, objets au sol | 2 |
| 4 | Pistes d'odeur : format de données, affichage, flairer | 2 |
| 5 | Bulles à pictogramme, mimiques (commandes de script `bulle`, `mimique`, `piste`, `si_porte`) | 1 |
| 6 | Animaux : trois comportements (s'écarte et revient, avance en file, saute sur le muret) | 2 |
| 7 | La truffe : trois pages | 2 |
| 8 | Mini-jeux | 4 |
| 9 | Pluie et neige (palettes, quelques tuiles, piste coupée) | 1 |
| | **Total moteur** | **16** |

Contenu : environ 3 tickets par épisode (écrans et pistes, scripts, dessins). Soit 9 tickets pour les trois premiers, 36 pour les douze.

Points à surveiller :
- Le budget d'objets : Rouxy (4), 3 autres personnages (12), l'objet en gueule (1), une bulle (4), l'icône (4), 6 traces (6) = 31 sur 40. Cela tient, de peu.
- Les 26 images de Rouxy font une centaine de tuiles : à vérifier avec la place prévue pour les personnages en mémoire vidéo.
- Les traces d'odeur demandent une palette d'objets à elles (jaune, bleu, vert). Le violet prend la place du vert pendant les scènes du mystère (à voir avec la direction artistique).
- Sauvegarde de Rouxy : épisode, mission, étape, odeurs connues (2 octets), amis (3), collection (6), morceaux violets (1), objet posé (3), piste active (1). Environ 24 octets.

### Aux dessins

| Quoi | Détail |
|---|---|
| Rouxy | 26 images, plus un portrait pour le choix du personnage |
| Animaux | Moustache, Plume, Cocotte, Biscotte, Noisette, Gribouille : 2 à 4 images chacun. Canetons en 8×8. |
| Ses humains | **Rien à dessiner** : ce sont Maximilien, Émilie et Timothée, les trois autres héros, déjà dessinés. Les deux dessins neutres de la version précédente sont supprimés |
| Objets 8×8 | Une vingtaine : pantoufle, gant, bouchon, parapluie, moufle, carotte, torchon, poireau, musette, bâton, casquette, clés... |
| Pictogrammes | 30 |
| Tuiles | 4 passages bas, terre meuble (2 états), flaque, paillasson, panier, gamelle, muret, roseaux ouverts, pas dans la neige, boîte-coffre |
| Écrans propres | La maison (dedans, jardin : écrans de `04`, partie 2.3), la cachette (ARC-04, hors grille). Le reste réutilise la carte commune. |

---

## 10. Le découpage

| Lot | Contenu | Zones |
|---|---|---|
| **15 décembre 2026** | Épisodes 1 à 3 : début (la chatière), fin (la cachette, la sieste, l'étoile violette). Moteur : lignes 1 à 5, la truffe à une page (Odeurs), le mini-jeu « muret ». | Centre-ville, arrière-cours, parc |
| Mise à jour 1 | Épisodes 4 à 6 : pluie, neige, nuit. Truffe complète. | Centre-ville, parc |
| Mise à jour 2 | Épisodes 7 à 9 : marché, canards, jardins partagés. Mini-jeux « balle » et « canards ». | Place, parc, coulée verte |
| Mise à jour 3 | Épisodes 10 à 12 : étang, bois, fête et fin du mystère. Mini-jeu « creuser ». | Berge, lisière du bois, place |

L'aventure de Timothée passe en premier dans la fabrication (cadre). L'auteur a décidé **3 épisodes pour décembre** (et non 2). Si le temps manque vraiment, on garde les épisodes 1 et 2, et la cachette passe dans l'épisode 2.

## 11. Ce que le changement de décor coûte et rapporte

**Ce que cela coûte.**

| Ce qui change | Combien |
|---|---|
| ~~Une dizaine d'habitants de la ville à nommer et à écrire~~ : **réglé par la famille**, et la factrice s'appelle **Josiane**. Le brocanteur est **Alain**, déjà nommé dans la bible de la version 1 (`docs/03`) | plus rien à inventer |
| Trois croisements avec le gendarme supprimés : le doudou, le carnet, la casquette | 3 scènes à remplacer, dont 2 le sont ci-dessus |
| Les amis animaux changent de lieu : la cane sur l'étang, la poule et la vieille chienne aux jardins partagés, l'écureuil au bois | aucun dessin de plus |
| La loutre devient peu vraisemblable | question 3, au choix de l'auteur |
| Les lieux de 9 épisodes sur 12 sont renommés | fait dans ce document |

**Ce que cela rapporte.**

1. **Tous les lieux de Rouxy sont dans la ville**, à deux ou trois écrans de chez lui. Plus de hameau, plus de forêt, plus de lac : son monde est plus serré, donc plus lisible pour l'aventure de détente.
2. **Un seul jeu de tuiles** porte le parc, l'étang, les jardins et les arrière-cours (`04`, partie 8), au lieu de piocher dans la forêt, le lac et la ferme du village.
3. **Le village ne reçoit aucun passage bas** : les écrans déjà codés du bourg ne sont pas touchés (`04`, partie 2.7).
4. Les mécaniques, les quatre mini-jeux, la truffe, la cachette et les 44 objets **ne changent pas d'une ligne**.
5. **La famille remplit la ville sans rien coûter** : les gens que Rouxy connaît ont un nom, un lieu et une poche, et les 6 cartes d'habitants de sa collection sont écrites. Ses « humains » ne demandent plus aucun dessin (−2).

---

## Questions ouvertes pour l'auteur

1. **Le nom.** *Réglée.* La gendarme de la version 1 s'appelait Roux, trop proche de « Rouxy ». Elle devient **Hélène Lacroix** dans les documents de la version 2. Rouxy garde son nom.
2. **Ses humains.** *Réglée, corrigée le 18 novembre.* Rouxy vit chez Émilie, square François Rude (maison C, `04` partie 2.4) ; Timothée y vit aussi, à son tour ; Maximilien vit chez lui. **Sa maison de départ est celle de la mère** : INT-24 (donnée : INT-09), avec le panier. Les trois humains sont déjà dessinés ; les deux dessins neutres sont supprimés.
3. **Le fil rouge.** L'odeur inconnue mène à une loutre amie. **Une loutre dans un étang de banlieue est peu vraisemblable (à vérifier)** : le ton du jeu est réaliste. Trois possibilités : garder la loutre quand même (c'est un jeu) ; la remplacer par un animal crédible en ville (un hérisson, un héron, une famille de canards sauvages, une chatte et ses petits) ; ou un trésor à déterrer.
4. **Zéro texte ou presque ?** Ici, les humains ont une phrase courte, jamais nécessaire. Faut-il aller jusqu'à aucun mot du tout ?
5. **Pas de note.** *Réglée.* L'appréciation disparaît pour Rouxy (comme pour l'élève) : seul le coffre récompense.
6. **Les saisons.** *Réglée.* Chaque aventure garde son calendrier ; seuls les événements communs sont datés pour tous (la fête de la ville, la rentrée : septembre).
7. **Les intérieurs.** Rouxy entre-t-il dans les commerces (boulangerie, mairie), ou reste-t-il sur le seuil ? Ici : sur le seuil, sauf à la maison.
8. **Les croisements.** *Réglée.* Il en a maintenant **huit** : trois avec Timothée, trois avec Émilie, et deux avec Maximilien **en ville, hors service** — le soir où il passe déposer Timothée (n° 9) et le chien perdu conduit jusqu'à sa porte (n° 10). Au village, il n'y en a toujours aucun : Rouxy n'y va jamais.
9. **Le doudou.** Dans le croisement 1, c'est Rouxy qui a déplacé le doudou d'un petit du service. Drôle, ou gênant ? (Ce n'est plus le doudou de la mission du gendarme, qui se passe au village, et ce n'est pas celui de Lola : on ne mélange pas la famille et le travail d'Émilie.)
10. **L'eau.** Rouxy ne nage pas dans ce document (plus simple). Un cocker qui ne va pas à l'eau, est-ce acceptable ?
11. **La collection.** 44 objets, tous obtenables. Assez, trop ?
12. **Le passage de la berge** (épisode 12) : *réglée.* C'est l'écran BRG-01 de `04` (hors grille, passage bas), qui longe l'étang jusqu'à une vieille écluse. Il est construit à la mise à jour 3, pas avant.
13. **Les habitants de la ville.** *Réglée.* Ce sont les grands-parents, la tante, l'oncle et les petits cousins (partie 3). *Réglée aussi pour la factrice :* elle s'appelle **Josiane** (décision de l'auteur, 17 novembre au soir). Plus aucun rôle de l'aventure n'est anonyme : le brocanteur est Alain, de la bible de la version 1 (à confirmer avec l'auteur, qui a seulement parlé de la factrice).
14. **Nouveau : un chien en ville.** Il traverse des rues, il croise des voitures à l'arrêt, des poussettes, des livreurs. La règle « aucune voiture ne roule près de lui » tient-elle en ville, ou faut-il la rendre visible (passages piétons, laisse tenue par personne, grilles) ?
