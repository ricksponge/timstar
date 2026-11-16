# 02 - Game design (GDD)

Jeu Game Boy Color « Brigade » (titre de travail). Document de pré-production.
Il décrit les règles du jeu. L'histoire, les personnages et les lieux sont dans `03-bible-narrative.md`, qui fait autorité.
Tout est fictif. « (à vérifier) » signale un point sur la gendarmerie réelle dont nous ne sommes pas sûrs. « (proposition) » signale un choix de ce document que l'auteur doit valider.

---

## 1. Le jeu en 5 lignes

1. Vous êtes un ou une jeune gendarme, en première affectation à la brigade de Saint-Aubin-sur-Vère.
2. Vue de dessus, écrans fixes de 160×144 pixels. On sort par un bord pour passer à l'écran voisin.
3. Vous enchaînez des missions courtes (5 à 15 minutes) : parler, observer, décider, rendre compte.
4. Six chapitres, une année, 25 missions, 8 indices sur une série de cambriolages.
5. Aucune violence, aucune défaite : chaque mission se termine et reçoit une appréciation.

---

## 2. Commandes et états du jeu

Le jeu est toujours dans un seul état. Chaque état lit les touches à sa façon. Select ne fait rien.

| État | Croix | A | B | Start |
|---|---|---|---|---|
| Écran titre | Haut/bas : choisir | Valider | - | Valider |
| Nouvelle partie | Déplacer le curseur | Choisir la lettre, valider | Effacer, revenir | Terminer le prénom |
| Exploration | Marcher (4 directions) | Parler, examiner | Maintenu : marcher vite | Ouvrir le carnet |
| Dialogue | - | Boîte suivante. Si le texte s'écrit encore : l'afficher d'un coup | Maintenu : texte rapide | - |
| Choix de réponse | Haut/bas : choisir | Valider | - (un choix est obligatoire) | - |
| Carnet | Gauche/droite : page. Haut/bas : ligne | Lire le détail | Revenir, fermer | Fermer |
| Mini-jeu | Selon la mission (section 4) | Action principale | Annuler, revenir | Pause : rappel de la consigne |
| Voyage rapide | Haut/bas : destination | Partir | Annuler | - |
| Sauvegarde | Haut/bas : Oui / Non | Valider | Annuler | - |
| Fin de mission, fin de chapitre | - | Page suivante | - | - |
| Générique | - | - | Maintenu : défiler vite | Passer (partie déjà finie une fois) |

Passages entre états : l'exploration est l'état central. Tous les autres y reviennent, sauf le titre et le générique.

---

## 3. Les systèmes de jeu

### 3.1 Déplacement et interaction

- Le héros marche pixel par pixel dans 4 directions, sans diagonale. Vitesse : 1 pixel par image, 2 avec B maintenu (à confirmer avec le document technique).
- Les collisions se font par tuile de 8×8 : une tuile est libre ou pleine. Les personnages et les objets sont pleins.
- **Changer d'écran** : le héros sort par un bord. L'écran voisin se charge. Le héros apparaît sur le bord opposé, à la même hauteur ou à la même colonne.
- **Bord fermé** : si la zone n'est pas encore ouverte, le héros ne sort pas. Une boîte dit pourquoi (« Pas encore. La cheffe attend. »).
- **Porte** : marcher sur une tuile de porte charge l'intérieur. La sortie ramène devant la porte.
- **A** agit sur ce qui se trouve juste devant le héros. Ordre de priorité : personnage, puis objet, puis panneau ou décor. S'il n'y a rien, A ne fait rien.
- Un personnage à qui l'on parle se tourne vers le héros.
- **Accompagnant** (Marchand, Benali, Roux, Petit) : il ne suit pas le héros pas à pas. Il est posé à un endroit fixe de chaque écran de la mission (proposition : beaucoup plus simple à programmer).
- Lui parler donne toujours un **conseil** : la prochaine chose à faire. Sans pénalité.

### 3.2 Dialogues et choix

- Boîte en bas de l'écran : 3 lignes de 18 caractères. Le nom de celui qui parle est affiché à part, au-dessus.
- Le texte s'écrit lettre par lettre. Une flèche clignote quand la boîte est complète.
- 4 boîtes au plus par réplique, puis le joueur reprend la main.
- **Choix** : 2 ou 3 réponses, 16 caractères au plus, un curseur à gauche. Le curseur démarre toujours sur la première réponse. L'ordre des réponses ne révèle pas la bonne.
- Un choix a trois effets possibles, pas plus : changer la suite du dialogue, lever ou baisser un drapeau (un fait retenu par le jeu), donner ou non un point d'appréciation.
- Le prénom du héros (8 lettres au plus) peut être inséré dans une ligne. L'auteur compte alors 8 caractères.
- Un personnage a une réplique par défaut, plus une réplique par mission où il compte. Après la mission, il a une phrase de rappel courte.

### 3.3 Carnet (Start)

Le carnet s'ouvre seulement en exploration. Il a trois pages.

| Page | Contenu | Règles |
|---|---|---|
| Missions | Mission en cours, étape en cours en une ligne (« Aller au lac »), 4 notes au plus. Dessous : missions finies du chapitre, avec leur appréciation. | Les notes s'écrivent seules, quand un témoin dit une chose utile. Elles s'effacent à la fin de la mission. |
| Indices | 8 cases numérotées. Case vide : « ??? ». A affiche 3 lignes de description. | Un indice trouvé ne se perd jamais. |
| Carte | Schéma de la commune : les 12 lieux en cases reliées. Le lieu du héros clignote. Le lieu de la mission porte un « ! ». | Un lieu jamais visité est grisé. Ce n'est pas un plan écran par écran. |

### 3.4 Missions : structure commune

Une seule mission active à la fois. À l'intérieur d'un chapitre, l'ordre est imposé (proposition : les indices arrivent dans l'ordre de la bible).

| Étape | Ce qui se passe | Règle |
|---|---|---|
| 1. Prise de mission | À la brigade (Collin ou Marchand), à l'accueil, ou par un appel radio en patrouille. | Le carnet se met à jour. La destination est ajoutée au voyage rapide. |
| 2. Déplacement | À pied dans le bourg, en voiture vers les alentours. | La carte montre le « ! ». Les bords inutiles restent ouverts : on peut flâner. |
| 3. Action | La mécanique propre au type de mission (section 4). | Le jeu compte les points d'attention. Rien n'est affiché pendant l'action. |
| 4. Compte rendu | Au bureau de la brigade. Marchand ou Collin pose 2 ou 3 questions sur les faits. | Chaque bonne réponse vaut un point d'attention. Puis écran de fin de mission et sauvegarde. |

Chaque mission garde en mémoire : son état (pas encore ouverte, ouverte, en cours, finie), son étape en cours et son appréciation.

### 3.5 Appréciation

- Chaque mission définit de 4 à 8 **points d'attention** : un geste fait dans le bon ordre, une question posée, une réponse juste, une décision mesurée.
- Chaque point vaut 0 ou 1. Le jeu les additionne à la fin.

| Niveau | Condition | Texte affiché (proposition) |
|---|---|---|
| 3 | Tous les points, ou tous sauf un | « Excellent travail » |
| 2 | Au moins la moitié | « Bon travail » |
| 1 | Moins de la moitié | « Travail correct » |

- L'appréciation est donnée au nom du chef (Collin). Marchand ajoute sa phrase de bilan, qui change selon le niveau.
- Le niveau 1 n'est jamais une punition : Marchand explique en une boîte ce qu'il fallait faire.
- **Fin de chapitre** : Collin fait le bilan. Son texte a trois variantes, selon la somme des niveaux du chapitre.
- **Confiance** (proposition, invisible) : la somme de tous les niveaux. À certains seuils, des habitants ajoutent une phrase en plus. Jamais nécessaire pour avancer.
- **Indice manqué** : au début de la mission suivante qui en a besoin, un témoin ou Roux le donne. Avant « Le tableau » (chapitre 6), le jeu vérifie que les 8 indices sont là et complète si besoin.

### 3.6 Voyage rapide

- Certaines zones ont un **point de stationnement** : la voiture y est dessinée. Proposition : brigade, lac, hameau des Ormes, Moulin-Neuf, D12, lotissement, forêt. Les autres lieux du bourg se font à pied.
- A devant la voiture ouvre la liste des zones déjà visitées. Haut/bas pour choisir, A pour partir, B pour annuler.
- Le trajet n'est pas joué : écran noir, une ligne (« Vers le lac... »), puis le héros apparaît à côté de la voiture, à l'arrivée.
- La première visite d'une zone se fait avec une mission. Ensuite la zone reste dans la liste.
- Chapitre 1 : pas de voyage libre. Le trajet vers le lac est imposé, avec Roux. Le voyage libre commence au chapitre 2, avec Benali au volant.
- Pendant une mission de nuit ou une étape imposée, la liste peut se réduire à la seule destination utile.

### 3.7 Sauvegarde

- Un seul emplacement.
- **Manuelle** : examiner le bureau du héros à la brigade. « Sauvegarder ? Oui / Non ».
- **Automatique** : à la fin de chaque mission, après l'écran d'appréciation. Le jeu l'annonce (« Partie sauvegardée. »).
- Ce qui est gardé : prénom, apparence, chapitre, état et appréciation des 25 missions, mission et étape en cours, indices, zones visitées, drapeaux de dialogue, confiance.
- Au chargement, le héros repart toujours du bureau de la brigade. Si une mission était en cours, elle reprend au début de son étape.
- Le format, la vérification des données et la pile sont décrits dans le document technique.

---

## 4. Les types de mission

Règle commune : chaque mécanique n'utilise que des listes, des compteurs et des drapeaux. Pas de calcul compliqué, pas de hasard nécessaire.

### 4.1 Contrôle routier

- **Le joueur** : se place au bord de la D12. Quand un véhicule approche, A lui fait signe de s'arrêter. Puis il suit l'ordre appris : salut, motif, papiers, décision (à vérifier). À chaque étape, il choisit le bon geste parmi 3.
- **Papiers** : permis, carte grise, assurance (à vérifier) s'affichent l'un après l'autre. Le joueur compare avec la fiche du véhicule (plaque, date du jour). Question : « Tout est en règle ? Oui / Non », puis lequel.
- **Décision** : « Bonne route », « Rappel », « Verbaliser ». 3 véhicules au chapitre 2 : un en règle, un oubli léger, un défaut réel (à vérifier : ce qui relève du rappel ou de l'amende).
- **Bonne appréciation** : ordre respecté, anomalie vue, décision mesurée, politesse. **Moins bonne** : oublier le salut, verbaliser un conducteur en règle, laisser passer un défaut.
- **À afficher** : la route, le véhicule arrêté, Benali en retrait, la fiche du véhicule en haut, le document dans la boîte de texte.
- Chapitre 6 : même mécanique, un seul véhicule. Après les papiers, Marchand prend la suite. Le seul bon choix du joueur est de rester calme et de la laisser décider.

### 4.2 Accueil et plainte

- **Accueil** : 3 visiteurs, l'un après l'autre. Le joueur écoute, puis choisit quoi faire parmi 3 : prendre la plainte, renseigner, orienter ailleurs (à vérifier : ce qui se traite en brigade ou en mairie).
- **Plainte** : le joueur pose les 5 questions (quoi, où, quand, comment, qui a vu). Elles sont présentées en plusieurs menus de 2 ou 3. Puis il remplit la fiche : pour chaque ligne, il choisit la bonne réponse parmi 3, d'après ce qui a été dit.
- **Bonne appréciation** : les 5 questions posées, la fiche juste, la victime rassurée. **Moins bonne** : question oubliée, erreur de date ou de lieu, promesse impossible (« On le retrouvera demain. »).
- **À afficher** : le comptoir, le visiteur, la fiche en plein écran (5 lignes), les notes du carnet pour s'aider.
- Chapitre 3 : même mécanique, sans Marchand à côté. La fiche compte plus de lignes.

### 4.3 Tapage

- **Le joueur** : parle à travers une suite de choix. Un compteur de **tension** va de 0 à 3 et commence à 2. Un choix apaisant le baisse de 1, un choix sec le monte de 1.
- À 0, la musique s'arrête : mission réussie. À 3, Benali prend la parole, la tension revient à 1, un point d'attention est perdu.
- Ordre attendu : calmer, rappeler la règle, avertir avant de sanctionner (à vérifier).
- **Bonne appréciation** : fin sans sanction, règle expliquée, voisin plaignant tenu au courant. **Moins bonne** : menacer d'entrée, hausser le ton, oublier le voisin.
- **À afficher** : la maison de nuit, fenêtres allumées, 3 petites notes de musique au-dessus du toit. Elles disparaissent une à une avec la tension.

### 4.4 Objet perdu

- **Le joueur** : interroge 3 habitants. Chacun donne une note (un lieu, une heure, une personne). Il recoupe, puis choisit où chercher parmi 3 lieux. Sur place, il examine avec A.
- Mauvais lieu : rien n'est perdu, un témoin précise. L'objet finit toujours par être trouvé.
- **Bonne appréciation** : les 3 témoins entendus avant de chercher, bon lieu du premier coup, objet rendu à la bonne personne (à vérifier : objets trouvés en mairie ou en brigade). **Moins bonne** : chercher au hasard, oublier de prévenir la famille.
- **À afficher** : l'objet en petit dessin sur le sol, les notes dans le carnet.
- Variantes : vélo retrouvé (chapitre 5), objets rendus aux victimes (chapitre 6).

### 4.5 Prévention à l'école

- **Le joueur** : anime une séance en trois temps. 1) Se présenter. 2) Expliquer 3 règles : pour chacune, choisir la phrase la plus simple parmi 3. 3) Quiz : 5 questions des enfants, 3 réponses possibles.
- **Bonne appréciation** : phrases simples, réponses justes, question de Léa écoutée jusqu'au bout (elle porte l'indice 4). **Moins bonne** : jargon, réponse fausse, couper la parole.
- **À afficher** : la classe vue de dessus, le tableau, un compteur « Question 2/5 ».
- Variante au lac (chapitre 5) : mêmes règles, avec des vacanciers, sans quiz.

### 4.6 Accident

Dégâts matériels seulement. Quatre temps, dans l'ordre : protéger, alerter, secourir, constater (à vérifier).

- **Protéger** : poser 3 balises sur des emplacements marqués au sol. Donner une tâche à Petit parmi 3.
- **Alerter** : message radio en 3 choix : le lieu, le nombre de véhicules, la présence ou non de blessés.
- **Secourir** : parler à chaque conducteur, vérifier que tout le monde va bien.
- **Circulation** (mini-jeu) : deux files, une de chaque côté. Gauche ou droite fait passer une voiture de ce côté. Une file qui atteint 5 voitures klaxonne et coûte un point. Fin après 12 voitures.
- **Constater** : examiner 4 points (positions, traces, dégâts, plaques).
- **Bonne appréciation** : ordre respecté, message complet, aucune file bloquée. **Moins bonne** : constater avant de protéger, message incomplet, laisser Petit sans consigne.
- **À afficher** : la D12, les deux véhicules, les balises, deux compteurs de file.

### 4.7 Recherche de personne

- **Le joueur** : 1) Écoute les proches : 3 notes. 2) Répartit les équipes : il confie 2 secteurs parmi 4 aux renforts et aux habitants, et garde le sien (à vérifier : qui dirige vraiment une recherche). 3) Fouille la forêt, écran par écran.
- Chaque trace examinée donne une direction. Après chaque trace, un choix : rendre compte par radio, ou continuer sans rien dire.
- La page Carte du carnet coche les écrans de forêt déjà vus.
- Après un certain nombre d'écrans sans trace, Benali appelle et donne une direction. M. Faure est toujours retrouvé, en bonne santé.
- **Bonne appréciation** : secteurs choisis d'après les notes, chaque trace signalée, famille tenue au courant. **Moins bonne** : oublier la radio, répartir au hasard, promettre un délai.
- **À afficher** : la forêt, les traces (casquette, pas, branche cassée), une icône radio quand un appel arrive.

### 4.8 Relevé d'indices

- **Le joueur** : entre sur les lieux avec Roux. Règle : ne rien toucher, observer, noter. Il marche et examine avec A. À chaque point : « Noter », « Toucher » ou « Laisser ».
- Noter un vrai indice fait poser un repère numéroté par Roux. Toucher coûte un point et Roux explique pourquoi.
- Certaines traces sont au sol : marcher dessus avant de les noter les abîme. Roux en trouve alors une autre plus loin. L'indice n'est jamais perdu.
- **Bonne appréciation** : tous les indices notés, rien de touché, aucune trace piétinée. **Moins bonne** : toucher, piétiner, noter des objets sans intérêt.
- **À afficher** : un compteur « Indices 2/4 », les repères numérotés, une tuile de sol un peu différente pour les traces.

### 4.9 Recoupement final (« Le tableau »)

- **Le joueur** : voit le tableau d'enquête en plein écran : 8 cartes numérotées, en 2 rangées de 4. Marchand pose 4 questions. Pour chacune, le joueur coche 2 cartes avec le curseur et A.

| Question | Indices attendus |
|---|---|
| Quel véhicule ? | 2 (fourgonnette claire) et 6 (éclat de feu arrière) |
| Qui se renseigne ? | 4 (« le monsieur des colis ») et 5 (avis de passage) |
| Quel lien entre les lieux ? | 1 et 8 (même semelle) |
| Quelles habitudes ? | 3 (mardi ou jeudi) et 7 (la cabane) |

- Mauvaise paire : Marchand donne un conseil, le joueur recommence la question. Chaque erreur coûte un point.
- Puis un choix de suspect parmi 3. En cas d'erreur, Marchand corrige avec un fait (proposition). Pas de fin perdante.
- **Bonne appréciation** : peu d'erreurs, bon suspect du premier coup. **À afficher** : les 8 cartes, la question en bas, un fil dessiné entre les cartes reliées.

### 4.10 Deux variantes sans mécanique nouvelle (proposition)

Plusieurs missions de la bible ne sont pas un des neuf types. Elles réutilisent ce qui existe.

- **Ronde** : une liste de points à visiter. À chaque point, 2 ou 3 signes à examiner (volet, portail, traces), avec un choix « Normal » ou « À signaler ». Missions : Le tour du bourg, Les maisons du lac, Le marché du samedi, Tranquillité vacances, La cabane, La surveillance (sans se montrer : rester derrière les tuiles de cachette).
- **Vérification** : interroger 2 ou 3 personnes, puis conclure : « La piste tient » ou « ne tient pas », et choisir le fait qui le prouve. Accuser avant d'avoir tout vérifié coûte un point. Missions : Le scooter de nuit, Le véhicule de prêt, Les tournées.
- « La prise de poste » est le tutoriel : se déplacer, parler, ouvrir le carnet. Elle n'est pas notée.

---

## 5. La progression

| Chapitre | Zones ouvertes | Types de mission nouveaux | Autonomie | Enquête |
|---|---|---|---|---|
| 1. Bienvenue à Saint-Aubin (septembre) | Brigade, place, boulangerie, école. Lac : trajet imposé. | Tutoriel, ronde, objet perdu, relevé d'indices | Suit Marchand. Conseils donnés d'office. Pas de voyage libre. | Indice 1 |
| 2. Le métier rentre (octobre) | Les deux hameaux. Un écran de la D12. | Accueil, contrôle routier, tapage (nuit), plainte | Binôme avec Benali. Voyage rapide ouvert. | Indices 2 et 3 |
| 3. L'hiver (novembre, décembre) | Lotissement, lac en accès libre, D12 entière | Prévention à l'école, vérification | Patrouille et plainte seul. Conseil seulement si on le demande. | Indices 4 et 5 |
| 4. Chef de patrouille (mars, avril) | Pharmacie, garage, marché du samedi | Accident | Encadre Petit : lui donne une tâche à chaque mission. | Indice 6 |
| 5. L'été au lac (juillet, août) | Forêt, base de loisirs | Recherche de personne | Répartit les équipes, organise sa tournée. | Indices 7 et 8 |
| 6. Un an déjà (septembre, octobre) | Tout | Recoupement final | Mène le raisonnement. L'OPJ décide. | Résolution |

Rien d'autre ne se débloque : pas d'objet, pas de niveau, pas de compétence. Les saisons changent le décor, pas les règles.

---

## 6. Menus et écrans

| Écran | Contenu | Règles |
|---|---|---|
| Titre | « Brigade », mention « Fiction non officielle. Toute ressemblance... », puis « Continuer » et « Nouvelle partie ». | « Continuer » est absent s'il n'y a pas de sauvegarde valide. |
| Nouvelle partie | 1) Apparence : deux dessins côte à côte, gauche/droite. 2) Prénom : grille de lettres (avec accents), « Effacer », « Fin ». 3) Confirmation. | 1 à 8 lettres. Première lettre en majuscule, les autres en minuscules, automatiquement. S'il existe une sauvegarde : « Effacer la partie ? Non / Oui », curseur sur Non. |
| Carnet | Trois pages : Missions, Indices, Carte (section 3.3). | Plein écran. Le jeu est en pause. |
| Fin de mission | Titre de la mission, appréciation (texte et 1 à 3 marques), phrase de Marchand, indice gagné s'il y en a un, « Partie sauvegardée. » | A pour continuer. Retour en exploration, à la brigade. |
| Fin de chapitre | Bilan de Collin, liste des missions avec leur niveau, tableau d'enquête mis à jour, puis carton du chapitre suivant (numéro, titre, saison). | Sauvegarde automatique après le carton. |
| Générique | Épilogue, bilan de l'année (nombre de missions par niveau), crédits, mention de fiction, « Fin ». | Retour au titre. |

Petits écrans : voyage rapide (liste), sauvegarde (Oui / Non), pause de mini-jeu (consigne).

---

## 7. Hors périmètre (volontairement)

- Combat, arme, poursuite, points de vie, fin perdante.
- Conduite de la voiture à l'écran. Défilement continu de la carte.
- Horloge, jour et nuit qui tournent, planning, météo qui change les règles.
- Inventaire, argent, équipement, expérience, compétences.
- Missions annexes au hasard, monde ouvert, plusieurs fins.
- Plusieurs sauvegardes, rejouer une mission pour améliorer sa note (voir question 4).
- Autres langues, voix, multijoueur, câble link, impression, vibration.
- Habitants qui se déplacent selon un emploi du temps.
- Droit pénal détaillé, montants d'amende, formulaires réels.
- Touche Select.

---

## 8. Questions ouvertes pour l'auteur

1. **Qui note ?** La bible fait finir chaque mission par une phrase de Marchand. Les décisions parlent de l'appréciation du chef. Ce document combine les deux. D'accord ?
2. **Textes des trois niveaux** : « Excellent travail », « Bon travail », « Travail correct ». Et quelle marque à l'écran : étoiles, points, autre ?
3. **Ordre des missions** dans un chapitre : imposé (proposé ici) ou libre ?
4. **Rejouer une mission** pour une meilleure appréciation : jamais, ou après la fin du jeu ?
5. **Confiance des habitants** : un compteur caché qui ajoute des phrases. On le garde, on le montre, on l'enlève ?
6. **Accompagnant fixe** à chaque écran, au lieu de suivre le héros : acceptable ?
7. **Se tromper de suspect** au tableau : Marchand corrige (proposé). D'accord ?
8. **Zones à pied** : les alentours sont-ils aussi reliés au bourg à pied, ou seulement par la voiture ? À trancher avec le level design.
9. **D12** : la bible y place un contrôle au chapitre 2, le concept dit qu'elle s'ouvre au chapitre 3. Proposé : un seul écran au chapitre 2, la route entière au chapitre 3.
10. **Prénom** : accents autorisés ? Faut-il un prénom par défaut, ou interdire le prénom vide (proposé) ?
11. **Après le générique** : retour au titre seulement, ou promenade libre dans le village ?
12. **Missions de nuit** : seulement « Musique au Moulin », ou d'autres ?
13. **Relecture métier** : toutes les mécaniques de la section 4 marquées « (à vérifier) » attendent l'avis de quelqu'un du métier.
