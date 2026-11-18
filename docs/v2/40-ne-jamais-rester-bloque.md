# V2 - 40 - Ne jamais rester bloqué

**Écrit le 18 novembre 2026.** Réflexion de conception, pas un ticket. Le cadre (`00-cadre.md`) fait foi, et ses règles de confort aussi : phrases courtes, **une seule consigne à la fois**, aucun chronomètre, droit à l'erreur sans punition, pouvoir relire.
« (proposition) » : choix de ce document, à valider par l'auteur. Les durées sont des propositions, à régler en jouant avec Timothée.

**Le point de départ.** Après l'épisode 1, l'auteur écrit : « j'ai eu du mal à comprendre ce qu'il fallait faire ». Sa demande : « je veux pas que ce soit trop dur dans le sens il a pas cliqué là donc il avance pas dans le jeu ». Le joueur réel est un enfant de 10 ans. Un adulte qui a fabriqué le jeu s'est perdu : un enfant se perdra plus vite.

---

## 0. Ce que j'ai mesuré dans le dépôt

Tout vient de `src/`, de `donnees/` et de `tools/`. Rien n'a été lancé (pas de `make test`).

| Constat | Où | Ce que ça veut dire |
|---|---|---|
| Le carnet s'ouvre avec **Start**, et **toujours sur la page 1** | `src/carnet.asm` (« on ouvre toujours sur la première page ») | Pour l'élève, la page 1 est l'**Agenda** : « Maintenant » puis « Ensuite ». Le geste existe déjà |
| **Nulle part le jeu ne dit d'appuyer sur Start** (sauf à l'écran titre) | recherche dans `donnees/textes/`, `src/episode.asm`, `src/titre.asm` | Un enfant ne sait pas que l'agenda existe. **C'est le trou principal** |
| Les étapes de l'épisode 1 : « Lire le panneau », « Dire bonjour », « Regarder la cour », « Trouver 5 lieux », « Retrouver Malo » | `donnees/missions/visite.txt` | **Aucune ne nomme à la fois un endroit et une personne.** Quatre sur cinq ne nomment aucun endroit. Une étape tient en 18 caractères (`TITRE_MAX`, `tools/missions.py`) |
| Le panneau du parvis se lit par **A**, en le regardant de face, depuis la rangée 9 | `donnees/ecrans/mou-05.txt` (`declencheur … mode=a`), `src/lecture.asm` | Rien ne dit à l'enfant d'appuyer sur A, ni que ce mur-là se lit. Rien ne le marque à l'écran |
| Les déclencheurs `mode=marche` (on marche dessus) et ceux qui ont un `drapeau=` **ne sont pas lus** par le moteur | `src/lecture.asm`, en-tête (« PROVISOIRE ») | Seul **A** déclenche une chose du décor. 4 déclencheurs au plus par écran |
| **Aucun marqueur** à l'écran : ni point d'exclamation, ni flèche, ni pastille | recherche dans `src/perso.asm`, `joueur.asm`, `ecran.asm` | Un personnage qui a quelque chose à dire a l'air d'un personnage qui n'en a pas |
| Le « ! » de la carte montre **l'épisode suivant**, pas l'étape en cours | `src/carnet/page3.asm` | Pendant une mission, la carte ne dit pas où aller |
| Les personnages clés **redisent l'objectif** quand on leur reparle (Louane : « Lis le grand panneau, devant nous. ») | `src/scripts_visite.asm`, `donnees/textes/visite.txt` | Le bon réflexe existe déjà. Il faut en faire une règle |
| **Select** est pris : sauvegarde provisoire | `src/boucle.asm` (`EssayerSauver`) | On ne s'en sert pas pour l'aide |
| Une étape est une ligne de texte. Le moteur n'a **aucune donnée** « où » ni « qui » par étape | `donnees/missions/*.txt`, `src/script.inc` | Le jeu ne peut pas aider tout seul : il ne sait pas où est la suite |
| Le carnet range une étape sur **2 lignes de 16 caractères** | `src/carnet.asm` (`wCarnetEtape`) | Le carnet peut afficher 32 caractères, mais l'outil en refuse plus de 18 |
| Un compteur d'images existe (`wTempsImages`, sauvegarde) | `src/sauvegarde.asm` | Pas de chronomètre à inventer, mais un compteur « sans progrès » reste à écrire |

---

## 1. Que fait le joueur quand il ne sait plus quoi faire ?

**Il appuie sur Start. Toujours. Partout.**

- Start ouvre l'**Agenda** : « Maintenant : (l'étape) », « Ensuite : (l'étape d'après) ». B referme et ramène exactement où on était. C'est déjà construit (`T43`) : il n'y a presque rien à fabriquer.
- Un seul geste, le même dans tout le jeu et le même dans les 16 missions. Si on en ajoute un deuxième (un bouton « aide », une touche de plus), l'enfant doit choisir lequel : on a recréé le problème.
- **Pourquoi Start et pas un autre :**
  - il ne sert qu'à ça, donc il n'est jamais pris par erreur ;
  - sur une console, Start veut dire « menu » : un enfant qui a déjà joué le cherche de lui-même ;
  - Start marche depuis tous les écrans en exploration, sans personne à côté (un conseiller à qui parler n'est pas toujours là) ;
  - A reste « parler et lire », B reste « relire et fermer » : chaque touche garde un seul sens ;
  - le mini-jeu a déjà « Start : rappel de la consigne » (`02-game-design.md`, partie 2). Même touche, même sens.
- **Select** n'est pas retenu : il porte la sauvegarde provisoire, et il est loin du pouce.

**Ce qui manque, et c'est le plus important : l'enfant ne sait pas que Start existe.** Il faut le lui apprendre une fois, **dans l'histoire**, dans la première minute de l'épisode 1 :

> Louane : « Regarde ton agenda. / Appuie sur Start. / Il dit quoi faire. »

et une seule fois, à un moment où l'agenda a quelque chose à montrer. À la fin de cette boîte, le jeu ouvre l'agenda tout seul (sans attendre l'enfant) : il voit à quoi ça ressemble, appuie sur B, et le geste est appris. Ensuite, **le jeu fait le geste à sa place** quand l'enfant tourne en rond (partie 2). C'est la même chose, vue de deux côtés.

**À la reprise d'une partie** (l'enfant revient le lendemain, ou une semaine après) : le jeu ouvre l'agenda tout seul au chargement. C'est le moment où l'on ne sait le plus pas quoi faire.

---

## 2. Le jeu doit-il aider tout seul ?

**Oui, mais en silence d'abord, et en faisant le geste de la partie 1 à la place du joueur.** Jamais « tu es perdu ? ». Jamais de personnage qui parle de l'enfant (c'est le défaut de la fée qui crie « Hé ! Écoute ! » d'un jeu célèbre, de mémoire : on la fait taire en une heure).

**Ce que le jeu mesure.** Un compteur d'images « sans progrès » : il compte **seulement en exploration**, et repart à zéro dès que quelque chose avance (une étape, une note, un drapeau d'étape) ou que **le joueur ouvre lui-même l'agenda** (il est en train de chercher la bonne chose : on le laisse). Il ne compte ni pendant un dialogue, ni dans un mini-jeu, ni dans le carnet. L'enfant ne le voit jamais : ce n'est pas un chronomètre de jeu, il ne limite rien et ne punit rien.

**L'échelle** (proposition, à régler en jouant). Chaque palier **précise plus**, il n'insiste pas plus.

| Sans progrès depuis | Ce qui se passe | Mot dit |
|---|---|---|
| 0 à 2 minutes | Rien. On laisse chercher : c'est le jeu | aucun |
| 2 minutes | Une **pastille** bat doucement au-dessus de la personne qui fait avancer l'étape (voir partie 3). Elle reste tant que l'étape dure | aucun |
| 4 minutes | L'**agenda s'ouvre tout seul**, page 1, une fois. B le ferme | aucun, c'est l'agenda qui parle |
| 7 minutes | L'agenda s'ouvre sur la **page Carte**, avec le « ! » sur le lieu de l'étape | aucun |
| au-delà | On ne fait rien de plus. La personne de l'étape est **toujours** capable de finir l'étape elle-même (partie 4, règle 3) | - |

- **Jamais plus d'une aide à la fois, jamais deux aides à moins de deux minutes l'une de l'autre.** Cela reste vrai si l'enfant ferme l'agenda aussitôt : on ne la relance pas avant le palier suivant.
- **Aucun texte ajouté, aucun ton.** Rien ne peut être vexant : l'agenda est celui que l'enfant a ouvert tout seul au début.
- **Réglage dans la page Personnages (options)** : « Aide : toujours / au besoin / jamais ». Défaut : **au besoin** (le tableau ci-dessus). « Toujours » garde la pastille allumée en permanence (pour un enfant qui préfère, ou pour un parent qui veut un jeu sans accroc). « Jamais » coupe tout, sauf Start. L'épisode 1 démarre en « toujours » pour apprendre le langage de la pastille, et passe en « au besoin » à la fin de la mission 1 (proposition).
- Ce que ça remplace : le « une seule boîte d'aide, toutes les trois minutes » du document 20 (partie 4.1). Même esprit, mais l'aide est une **page à relire**, pas une boîte de plus à faire défiler.

---

## 3. Comment distingue-t-on ce avec quoi on peut jouer du décor ?

**Ce que le moteur sait faire aujourd'hui** (mesuré, partie 0) : parler à un personnage (A, 6 pixels devant les pieds), lire une zone du décor (A, déclencheur `mode=a`, 4 par écran), passer une porte (marcher dessus). C'est tout. Rien ne se voit.

**Du moins cher au plus cher.**

**3.1 Contenu seul, tout de suite**

1. **Une personne avant une chose.** *L'étape qui fait avancer l'histoire passe toujours par une personne.* Un enfant sait parler à quelqu'un (il marche dessus et appuie sur A : il l'a fait au premier écran). Il ne sait pas qu'un mur se lit. Les panneaux et les plans restent dans le jeu, comme **bonus** (une note, un point), jamais comme porte. Pour l'épisode 1 : Louane lit le panneau **avec** l'élève, quand on lui parle une seconde fois.
2. **Toute personne dessinée parle.** Aucun personnage « décor » : il serait pris pour un bloqueur. (Un contrôle de l'outil des écrans peut le refuser : un `perso` sans `script=`.)
3. **Les personnes clés se tiennent sur le chemin**, pas dans un coin : la ligne que le héros suit en entrant dans l'écran passe à moins de deux cases d'elles. Elles regardent vers l'entrée (`regard=`).
4. **Les zones A sont larges.** Toute zone de lecture dépasse l'objet d'une case de chaque côté. Le panneau du parvis le fait déjà (16 × 4) : c'est la règle, pas l'exception.
5. **Une couleur pour ce qui s'utilise** : un écran a déjà une palette d'**accent** (`accent …` dans le fichier d'écran). On la réserve à ce qui se lit ou s'ouvre (panneaux, plans, plaques, poignées). **Le décor ne l'utilise jamais.** À la longue l'enfant apprend : « ce qui est de cette couleur, c'est pour moi ». Même chose pour les portes : un cadre clair partout.

**3.2 Petit ticket de moteur**

6. **La pastille.** Un seul dessin de 8 × 8 qui bat doucement au-dessus de la personne dont le script fait avancer l'étape. Elle n'apparaît **jamais** sans raison (partie 2) et elle n'est jamais sur un décor. Il reste de la place : un personnage prend 4 morceaux, 4 personnages au plus, donc 16 des 40 places, plus le héros (à confirmer : le moteur compte aussi 10 morceaux par ligne d'écran).
7. **Le déclencheur `mode=marche` lu par le moteur.** Il existe dans le format, pas dans le moteur. Avec lui, une zone qu'on traverse peut dire « regarde » sans qu'on ait à appuyer sur A. Utile pour les endroits où la bonne action est d'être là (« Regarder la cour »).

**3.3 Moyen**

8. **Les données « où » et « qui » par étape.** Dans le fichier de mission, deux champs : l'**écran** et le **personnage** de l'étape. De là, **tout** se fabrique sans écrire de texte en plus : la pastille, le « ! » de la carte, le contrôle de l'outil qui dit « cette étape n'a pas de sortie » (partie 4). C'est la pièce centrale : sans elle, le jeu ne sait pas où est la suite, donc il ne peut pas aider.

---

## 4. Le pire cas : peut-on rester bloqué pour de bon ?

**Aujourd'hui : oui, au moins de trois façons** (déduit de la lecture ; non rejoué) : l'enfant ne sait pas qu'il faut A sur le panneau ; il ne sait pas que l'agenda existe ; une étape se termine par un geste que personne ne dit. **Par construction, on veut zéro.** Six règles, que l'on peut presque toutes **faire vérifier par un outil**.

1. **Toujours une page qui dit quoi faire** : l'agenda (Start). Même sans mission, il dit « Parle aux gens autour de toi » (déjà écrit, `P1TxtEleveSans1`). Le jeu l'ouvre à la reprise et après 4 minutes sans progrès.
2. **Aucune étape sans sortie.** Chaque étape N a au moins un script qui lance l'étape N + 1, porté par **une personne présente sur l'écran déclaré** de l'étape. *Contrôle d'outil* (ticket moyen) : pour chaque mission, on cherche cette personne et ce script, et on refuse sinon.
3. **La personne de l'étape peut toujours la finir elle-même.** On lui parle une première fois : elle redit l'objectif. Une deuxième : elle dit **où** (« Je suis dans la cour, viens me voir. » / « Le panneau est devant le collège »). Une troisième : **elle le fait avec l'élève** (elle lit le panneau à voix haute, elle montre la porte) et l'étape passe. L'enfant ne perd rien et n'a pas été grondé : il a demandé trois fois, on l'a aidé. (Contenu seul : trois petites boîtes et deux drapeaux par étape.)
4. **Aucun ordre piège.** Une étape ne dépend jamais d'un ordre caché : tout ce qui peut se faire dans le désordre est accepté, et l'étape ne recule jamais (la mission « La visite » le fait déjà : `si DR_VISITE_SAMIA, .fin`).
5. **Aucun objet qu'on peut perdre ou rater.** Un objet de mission est un drapeau (règle de la version 1). Un indice raté est redonné à l'étape suivante par la personne de l'étape.
6. **Aucune porte ni aucun bord fermé sans une phrase.** « Pas encore. » ne suffit pas : la boîte dit **quoi faire d'abord**, avec une personne et un endroit (voir la règle d'écriture, partie 5). Le voyage rapide ne se vide jamais complètement : il reste au moins le lieu de l'étape en cours (`depart`).

**Et si l'enfant quitte le jeu en plein milieu ?** À la reprise, la mission repart **au début de son étape** (déjà le cas, document 02 partie 3.7) et l'agenda s'ouvre tout seul : on retrouve son fil sans rien lire d'autre.

---

## 5. La règle d'écriture pour les seize missions

**À coller en tête de chaque fichier de mission, et à relire avant de rendre.**

> ### Règle de l'objectif : un verbe, une personne, un endroit
>
> **1. Chaque étape nomme une personne ET un endroit.** « Va voir Samia, à la grille. » Si l'un des deux manque, on réécrit. S'il n'y a pas de personne, c'est qu'il y a un défaut dans la mission : on en ajoute une.
> **2. Le verbe d'abord, à l'impératif, simple** : va voir, parle à, rejoins, cherche. Pas de « il faudrait », « tu dois », « essaie de ». Pas de question à deviner.
> **3. Le nom en toutes lettres, chaque fois.** Pas de « elle », « là-bas », « ça », « le truc ». « Samia » et « la grille » se répètent, et s'écrivent **comme sur la carte et sur le panneau**.
> **4. Une seule consigne par boîte** et **une seule par étape.** Pas de « puis ». Le « ensuite » vit dans l'agenda, pas dans la bouche du personnage.
> **5. C'est une personne qui fait avancer.** Une chose (panneau, plan, porte) peut ajouter un point ou une note, jamais faire passer l'étape à elle seule.
> **6. Celui qui donne l'objectif le redit.** Quand on lui reparle : 1) l'objectif ; 2) où le trouver ; 3) il le fait avec l'élève. L'objectif se **dit en dernier** dans la dernière boîte (l'enfant garde en tête ce qu'il a lu en dernier).
> **7. Le texte de l'agenda et celui du personnage sont les mêmes mots.** L'enfant les compare sans y penser.
> **8. Chaque étape finit par un signe qu'on voit** : « Bien ! » ou une courte phrase, et l'agenda change. L'enfant doit sentir qu'il avance.
> **9. Un bord ou une porte fermé dit quoi faire** en une boîte : verbe, personne, endroit.
> **10. Test avant de rendre.** On cache tout sauf l'agenda. Un enfant qui n'a pas joué sait-il : *quelle personne*, *dans quel écran*, *quelle touche* ? Si une réponse manque, on réécrit.

**Exemples sur l'épisode 1** (18 caractères au plus par étape aujourd'hui, tant que l'outil n'a pas bougé) :

| Étape aujourd'hui | Réécrite : verbe, personne, endroit |
|---|---|
| Lire le panneau | « Louane, au panneau » (18) |
| Dire bonjour | « Samia, à la grille » (18) |
| Regarder la cour | « Malo, dans la cour » (18) |
| Trouver 5 lieux | « Cinq lieux, Malo » (17) |

Quand la limite passe de 18 à 32 (le carnet range déjà 2 lignes de 16), on écrit la phrase entière : « Va voir Samia, à la grille. » Au passage, **deux champs** s'ajoutent par étape (`ou`, `qui`, partie 3.3), pour que le jeu sache où est la suite.

**Pour l'auteur qui écrit sans pouvoir vérifier :** il écrit d'abord la mission en une ligne, avant tout dialogue.

> Donneur (lieu) → étape 1 : personne (lieu) → étape 2 : personne (lieu) → … → fin : personne (lieu)

Si une flèche n'a pas de lieu **et** de personne, la mission n'est pas prête.

---

## 6. Ce que chaque chose coûte

*C = contenu seul (`donnees/`). P = petit ticket de moteur (un chantier court). M = ticket moyen. Aucun chiffre en heures : je ne l'ai pas mesuré.*

| N° | Ce qu'on propose | Coût | Qui |
|---|---|---|---|
| 1 | Louane apprend Start dans la première minute, et l'agenda s'ouvre tout seul à la fin de la boîte | C pour le texte ; **P** pour l'ouverture automatique | contenu, puis moteur |
| 2 | Règle d'écriture (partie 5), appliquée aux deux missions déjà écrites et aux seize à venir | C (relecture des 2 missions : quelques lignes chacune) | contenu |
| 3 | Guide en trois niveaux sur la personne de chaque étape critique | C : 3 boîtes et 2 drapeaux par étape | contenu |
| 4 | Panneaux et plans : bonus, jamais porte. Personnes qui parlent, sur le chemin, zones A larges | C | contenu |
| 5 | Accent réservé à ce qui s'utilise (écrans, tuiles) | C : par écran, petite retouche | contenu (art) |
| 6 | Agenda ouvert tout seul à la reprise de partie | **P** | moteur |
| 7 | Limite d'étape portée de 18 à 32 caractères | **P** : `tools/missions.py` (`TITRE_MAX`) ; à vérifier : les autres pages du carnet | moteur (outils) |
| 8 | Compteur « sans progrès », agenda qui s'ouvre seul à 4 min, carte à 7 min, réglage « Aide » | **M** (boucle, carnet, options, un champ de sauvegarde) | moteur |
| 9 | La pastille au-dessus de la personne de l'étape | **P** (un dessin, une place d'affichage) ; **M** avec le champ `qui` | moteur |
| 10 | `mode=marche` lu par le moteur | **P** | moteur |
| 11 | Champs `ou` et `qui` par étape : pastille, « ! » de la carte, contrôle d'outil « aucune étape sans sortie » | **M** (format, outil, carte) | moteur (outils) |
| 12 | Contrôle d'outil : tout `perso` a un `script=` | **P** | moteur (outils) |

**L'ordre que je propose.** Les lignes 2 à 5 d'abord : elles ne coûtent que du contenu, et elles règlent déjà une bonne part du problème de l'auteur. Puis 1 et 6 (apprendre et retrouver Start). Puis 7 et 11, qui rendent le reste possible. 8, 9, 10 viennent après.

**Une limite honnête.** Le contenu seul suffit à ne **jamais** bloquer (règles 2 et 3 de la partie 4). Il ne suffit pas à ne **jamais** perdre du temps : sans la pastille et le compteur, un enfant peut tourner longtemps avant de se décider à demander. Ce sont des **confort**, pas des garde-fous.

---

## 7. Ce qui n'est pas vérifié

- **Aucun enfant n'a joué.** Tout vient de la lecture du code et des données. Les durées (2, 4, 7 minutes) sont des propositions.
- **Je n'ai rien lancé** : ni `make` ni `make test` (la machine sert aux autres). L'affirmation « Start ouvre l'agenda en page 1 » vient du code (`carnet.asm`), pas d'une capture.
- **Les « tout seul » ci-dessus supposent** qu'on peut ouvrir le carnet depuis la boucle d'exploration sans toucher aux numéros d'état. Je n'ai pas lu `src/boucle.asm` jusqu'au bout pour le garantir.
- **Les jeux cités** (la fée qui crie, la carte de la ville des jeux de monstres, les indices à la demande) le sont de mémoire, non vérifiés. Ils servent d'exemple, pas de source.
- Le comptage des places d'affichage (partie 3.2, point 6) est une estimation à confirmer.

## 8. Questions pour l'auteur

1. **Le test du silence.** Accepteriez-vous de poser la console devant Timothée, sans rien dire, et de noter chaque fois qu'il s'arrête plus de vingt secondes ? C'est la seule vraie mesure.
2. **Aide « toujours » par défaut ?** Pour un enfant de 10 ans qui découvre, faut-il garder la pastille allumée tout l'épisode 1 (proposition), ou toujours ?
3. **L'agenda qui s'ouvre tout seul**, c'est une main qui se pose sur la page. Est-ce que cela vous semble doux, ou intrusif ?
4. **Les 18 caractères d'une étape.** Acceptez-vous que l'outil passe à 32 pour écrire « Va voir Samia, à la grille. » en entier ?
