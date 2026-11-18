# 24 - Le réservoir de missions de Timothée

Le cadre (`00-cadre.md`) et la méthode du 18 novembre au soir font foi : **le jeu est fini en permanence**, on lui ajoute de la durée de vie **une mission à la fois**. Ce document est la réserve où l'on pioche. Il complète `20-aventure-eleve.md` (qui reste le plan d'une année en 23 épisodes) : ici, **chaque mission se pose seule**, sans épisode autour.

Tout est fictif, sauf le nom de la ville, le collège Romain Rolland, la rue Paul Rivet et le square François Rude. Aucune donnée de santé : ce document **n'a pas** de mission « infirmerie » ni « mal au ventre », ni de mission sur le harcèlement (épisode 18 de `20`). Ce sont des décisions de l'auteur à prendre avant de les écrire (voir « Questions »).

## 1. Ce que veut dire « tenir seule »

Une mission du réservoir respecte ces six règles. Une mission qui n'en respecte pas une est **refusée du réservoir**.

1. **Elle ne lit aucun drapeau d'une autre mission** et n'en écrit aucun qui serve à une autre. Elle a sa plage (`drapeaux premier dernier`, 5 au plus : budget de `08`).
2. **Elle ne modifie aucune autre mission, aucun texte, aucun script existant.** Elle ajoute : une mission dans `donnees/missions/`, ses textes dans `donnees/textes/`, ses drapeaux **à la fin** de `donnees/drapeaux.txt`, et au plus une ligne `perso ... presence=drapeau` dans un écran existant (4 personnages par écran au plus : les écrans du collège en ont 0 à 2 aujourd'hui).
3. **Elle explique ce dont elle a besoin** : on n'a pas besoin d'avoir fait « Le sac » pour comprendre « Le chemin ». Le jeu ne la rend jamais obligatoire (la fin ne dépend pas d'elle : « plus de mission disponible »).
4. **Elle peut se jouer dans n'importe quel ordre**, et se rejouer (`depart` + `drapeaux`).
5. **Aucun chronomètre, aucune punition, aucun point perdu.** Toute réponse est acceptée ; il y a toujours « Je ne sais pas » ; un adulte sourit. Les 4 à 8 « points » que l'outil exige se donnent pour *avoir essayé* (voir « Ce qui reste à décider »).
6. **Elle tient dans le budget d'une mission** (`08`) : au plus 2,9 Ko de texte, 5 drapeaux, un script court.

**Paires : aucune.** Les 30 missions sont indépendantes. Deux liens « mous » existent, sans dépendance : A4 et le cahier oublié chez maman (`deux_maisons.txt`), A15 et A17 qui partagent Louane (chaque mission réécrit sa propre présentation de Louane).

## 2. Les trois paquets

| Paquet | Ce qu'il demande | Nombre |
|---|---|---|
| **A** | **Que** des écrans et des commandes de script qui existent déjà | **17** |
| **B** | **Un écran de plus** (ou un personnage de plus à dessiner) | **7** |
| **C** | **Une mécanique de moteur nouvelle** (un ticket de moteur d'abord) | **6** |

**Ce que « existe déjà » veut dire, mesuré dans `donnees/` et `src/`.**

- Écrans de Timothée : MOU-01, 02, 03 (rues), MOU-05 (parvis), 06 (grille et loge de Samia), 07 (cour), 08 (hall du bâtiment A : vie scolaire, plan, Karim), 09 (couloir de l'étage : A11, A12, A13, seule A12 s'ouvre), 10 (salle A12), 11 (self), 12 (bureau de Lise), INT-07 et INT-11 (chez papa), INT-09 et INT-10 (chez maman).
- Personnages déjà dessinés : Ryan, Octave, Louane, Agathe, Hugo, Lila, Malo, Samia, Karim, Lise, Mme Chartier, tonton Jean-Claude, tata Virginie, papi Jacques, mamie Myriam, papy Pierre, Rouxy, Émilie (`educatrice`), Maximilien en civil (`croise_gendarme`).
- Commandes de script : `dire`, `tourner`, `choix` + `selon`, `poser`, `oter`, `si`, `sinon`, `aller`, `sauver`, `mission`, `etape`, `note`, `finmission`, `coffre`, `son`, `musique`, `moment`, `saison`. Déclencheurs : en marchant dessus (`mode=marche`) ou avec A. Présence d'un personnage selon un drapeau (`presence=`).
- **Ce qui n'existe pas** et qui range une mission dans le paquet C : déplacer un personnage (il ne marche pas à côté de vous), changer de héros le temps d'une scène, un vrai mini-jeu (les 12 premières places de `MiniJeuxTable` sont vides, seul l'essai existe), une page d'agenda calculée depuis un emploi du temps.
- Un personnage à dessiner (Enzo, Kévin, Lola, Maria, un adulte nouveau) range la mission en B : c'est un PNG, pas du moteur.

## 3. Paquet A : écrans et mécaniques qui existent (17)

Chaque mission : **Fait** (ce qu'on fait) · **Où** · **Gagne** (objet de collection, habitude de collège, personne rencontrée). Les titres tiennent en 18 caractères.

**A1. Les trois portes**
- **Fait** : lire « A12 » dans l'agenda de Hugo, décoder (lettre = bâtiment, 1er chiffre = étage, 2e = rang de la porte), puis choisir la bonne des trois portes. Une mauvaise porte : Hugo dit juste quelle classe est là.
- **Où** : MOU-09 (couloir), MOU-10 (salle A12). Hugo y est déjà.
- **Gagne** : l'habitude de lire un numéro de salle ; la carte de Hugo (`el_carte_hugo`).

**A2. Oser demander**
- **Fait** : se retrouver devant Karim sans savoir où est le self. Choisir une phrase parmi trois (« Bonjour, je cherche... » ; « Excusez-moi, où est... ? » ; « Je ne sais pas comment demander »). Les trois marchent ; Karim rend la phrase plus courte et la répète.
- **Où** : MOU-08 (hall). Karim y est déjà.
- **Gagne** : une phrase toute faite pour demander son chemin ; la carte de Karim (`el_carte_karim`).

**A3. Le mot de retard** (la chaîne d'un retard, sans chrono)
- **Fait** : « Il est un peu tard. » Passer la grille (Samia), aller à la vie scolaire (Karim), prendre le mot, entrer en classe, le montrer, s'asseoir. Chaque adulte dit la même chose : « Ce n'est pas grave. »
- **Où** : MOU-06, MOU-08, MOU-09, MOU-10.
- **Gagne** : savoir que **la vie scolaire d'abord** règle un retard ; la carte de Samia (`el_carte_samia`).

**A4. Cahier oublié**
- **Fait** : en classe, Mme Chartier dit : « Sortez le cahier de maths. » Il n'est pas dans le sac. Trois réponses : lever la main ; le dire à Octave ; ne rien dire (alors Mme Chartier remarque et propose une feuille). Les trois finissent bien.
- **Où** : MOU-10 (salle A12). Mme Chartier et Octave y sont déjà.
- **Gagne** : l'habitude de **le dire au début du cours** ; une carte d'ami d'Octave (à ajouter à `objets.txt`, fin de fichier).

**A5. Le sac de demain**
- **Fait** : le soir, dans la chambre, répondre à quatre questions à choix : « Demain : maths, français. Qu'est-ce que je mets ? » Aucune mauvaise réponse : si on oublie, la question revient autrement. Rouxy dort sur le tapis (chez maman).
- **Où** : INT-10 (chambre chez maman). Rouxy et Émilie s'ajoutent par `presence=`.
- **Gagne** : le geste de **préparer le sac la veille** ; un porte-clés de sac (`el_acc_porte_cles`).
- *La version à cocher (mini-jeu) est C1.*

**A6. Le sac de sport**
- **Fait** : le soir, un agenda dit « EPS demain ». Choisir où est le sac de sport (par terre, sur l'armoire, rapporté depuis l'autre maison). Quand il manque, on le dit simplement : « On s'arrange, demain on le rapporte. »
- **Où** : INT-11 (chambre chez papa). Maximilien en civil y dit « bonne nuit ».
- **Gagne** : penser à la tenue de sport ; une gourde (`el_acc_gourde`). **Rien n'est jamais perdu** : les deux maisons restent un fait ordinaire.

**A7. Le bon chemin**
- **Fait** : refaire le trajet de demain matin, de la porte jusqu'à la grille : traverser au passage piéton, ne pas courir, repérer le panneau du collège. On choisit le départ : chez papa ou chez maman. Les deux chemins arrivent au même carrefour.
- **Où** : MOU-01 ou MOU-02, puis MOU-03, MOU-05, MOU-06. Déclencheurs `mode=marche` à chaque étape.
- **Gagne** : se repérer entre maison et collège ; un autocollant « le portail » (`el_portail`).

**A8. Quatre adultes**
- **Fait** : rencontrer Samia (la grille), Karim (le hall), Lise (son bureau), Mme Chartier (la classe). Chacun dit son nom et **une** chose pour laquelle on peut venir le voir. Les quatre notes (`note`) s'écrivent dans le carnet.
- **Où** : MOU-06, MOU-08, MOU-12, MOU-10.
- **Gagne** : reconnaître des adultes à qui parler, par leur nom ; les quatre cartes d'adultes (`el_carte_chartier`, `_samia`, `_karim`, et celle de Lise à ajouter).

**A9. À qui parler ?**
- **Fait** : trois petites situations dans le hall : « Je suis perdu », « J'ai oublié mon carnet », « Je voudrais un endroit calme ». À chaque fois, trois adultes visibles ; on va vers celui qu'on veut. Aucun n'est « faux » : le bon adulte oriente vers le plus utile.
- **Où** : MOU-08. Karim est là ; Lise et Mme Chartier s'ajoutent par `presence=` (3 personnages au plus avec Karim).
- **Gagne** : savoir **à qui on peut s'adresser** ; un autocollant « le guichet » (`el_guichet`).

**A10. Le premier plateau**
- **Fait** : le self a un sens : comptoir, plateau, table, sortie. Lila montre. Choisir où s'asseoir (près de Lila, au bout, seul) ; trois bonnes réponses. Rapporter le plateau à la sortie.
- **Où** : MOU-11 (self). Lila y est déjà.
- **Gagne** : l'habitude du self ; un autocollant « le self » (`el_self`) ; la carte de Lila (`el_carte_lila`).

**A11. Un coin calme**
- **Fait** : Octave a trop de bruit autour de lui. On l'accompagne (il suit, sans mot) jusqu'au bureau de Lise, qui ouvre la porte sans question. On s'assoit, on regarde un livre, on repart quand on veut. **Aucune explication, aucun mot de santé.**
- **Où** : MOU-07 (cour), MOU-08, MOU-12 (bureau de Lise).
- **Gagne** : savoir qu'**il existe un lieu calme** où l'on entre quand on veut ; l'autocollant du coin calme (`el_coin_calme`).

**A12. La récréation**
- **Fait** : la cour est pleine. Trois endroits : près d'Agathe (elle connaît déjà tout le monde), près de Malo (il montre les repères), seul sur le banc. On choisit ; chacun accueille. Un adulte surveille (on le voit).
- **Où** : MOU-07. Malo et Agathe y sont déjà.
- **Gagne** : l'habitude de la cour ; la carte d'Agathe ; Malo, « le grand qui connaît ».

**A13. Le plan du hall**
- **Fait** : lire le grand plan, puis aller **sur place** à cinq endroits que Karim nomme un par un : la vie scolaire, la salle A12, le self, le bureau de Lise, la cour. Chaque arrivée coche une étape (`etape`).
- **Où** : MOU-08, MOU-09, MOU-10, MOU-11, MOU-12, MOU-07 (déclencheurs `mode=marche`).
- **Gagne** : **lire un plan** ; un autocollant « le plan du hall » (`el_plan_hall`).

**A14. Lire le panneau**
- **Fait** : un panneau d'affichage du hall dit : « A12 : cours de français à A13 aujourd'hui. » Lire, aller à A13 (fermée comme les autres : un adulte dit « C'est ici, entrez ! » sur le seuil, sans ouvrir de nouvel écran), saluer.
- **Où** : MOU-08 (un déclencheur `mode=a` de plus), MOU-09.
- **Gagne** : **l'habitude de regarder le panneau** quand quelque chose change ; un autocollant « l'affiche » (`el_affiche`).

**A15. Aider Louane**
- **Fait** : Louane est devant le parvis et dit : « J'ai un peu peur. » Timothée peut lui dire où est la grille, la cour, le hall. Il explique **ce qu'il sait déjà**. Louane le remercie quoi qu'il dise.
- **Où** : MOU-05, MOU-06, MOU-07. Louane y est déjà (parvis).
- **Gagne** : **expliquer, c'est savoir** ; la carte de Louane.

**A16. Le jeu de rôles** (scène d'empathie, **gendarme**)
- **Fait** : heure de vie de classe. Mme Chartier propose : « Aujourd'hui, on se met à la place d'un adulte qui aide. » Ryan joue un petit perdu au marché. Timothée choisit trois questions calmes (« Comment tu t'appelles ? » ; « Tu veux t'asseoir ? » ; « On va chercher ensemble. »). Aucune n'est fausse. **Venu de `21` : « L'enfant du marché » (N16) et « Le doudou perdu ».**
- **Où** : MOU-10. Mme Chartier et Octave y sont ; Ryan arrive par `presence=`.
- **Gagne** : comprendre ce que ressent un adulte qui aide ; **si je suis perdu, je reste et je demande à un adulte** ; la carte de Ryan.

**A17. À son rythme** (scène d'empathie, **éducatrice**)
- **Fait** : Louane n'arrive pas à fermer sa trousse. Timothée a quatre gestes : attendre, encourager (« Vas-y »), montrer, faire. Chacun est bon, chacun donne une scène un peu différente. Après, Louane dit ce qui l'a aidée. **Venu de `22` : « Aider à faire seul » (partie 4.1).**
- **Où** : MOU-05 ou MOU-07 (au choix de l'auteur). Louane y est déjà.
- **Gagne** : l'habitude d'**aider sans faire à la place** ; un badge (`el_club_*` à créer en fin de fichier si l'auteur le veut).

## 4. Paquet B : un écran de plus (7)

Chaque ligne dit **l'écran** à créer (grille de texte, 20 × 18) et, s'il y a lieu, **le dessin**.

**B1. Le CDI**
- **Fait** : demander à une adulte un livre sur un sujet de l'agenda, le choisir sur une étagère, l'emprunter. Le CDI est aussi un endroit calme.
- **Où** : COL-A04 (nouveau). Une adulte du CDI (à dessiner) ou Lise.
- **Gagne** : **le CDI, un refuge et une ressource** ; un autocollant « le CDI » (`el_cdi`).

**B2. Mon casier**
- **Fait** : ouvrir le casier, y ranger les affaires de l'autre moitié de la journée, le fermer. Le soir, le vider. Deux gestes, jamais plus.
- **Où** : COL-A0E, le couloir des casiers (nouveau). (Cadenas : à vérifier, tous les collèges n'en ont pas.)
- **Gagne** : **alléger son sac** ; un autocollant « les casiers » (`el_casiers`).

**B3. Le vestiaire**
- **Fait** : avant l'EPS, se changer dans un coin du vestiaire. Malo montre où poser son sac. Trois choix, dont arriver déjà en tenue. Aucun n'est mal.
- **Où** : VEST (nouveau). Malo y est déjà dessiné.
- **Gagne** : **le vestiaire n'a rien d'effrayant** (à vérifier : organisation réelle) ; l'autocollant du gymnase (`el_gymnase`).

**B4. Le bus du soir**
- **Fait** : trouver l'arrêt, attendre à l'abri, monter, valider, s'asseoir, laisser sa place. À la station du tramway, tonton Jean-Claude fait un signe depuis sa rame. Si on rate le bus, la vie scolaire prévient la maison (mission jouable aussi comme « le bus en retard »).
- **Où** : COL-01 (arrêt, nouveau) et CEN-03 (station, nouveau).
- **Gagne** : **l'arrêt, l'horaire, le geste de monter** ; un autocollant « l'abri du bus » (`el_abri_car`) ; revoir tonton Jean-Claude (déjà dessiné).

**B5. Ma permanence**
- **Fait** : un cours est supprimé. Aller en permanence : on s'installe, on travaille ou on lit, on peut demander à l'adulte. Ce n'est pas une punition : le jeu le dit une fois.
- **Où** : COL-A05 (nouveau).
- **Gagne** : **une heure libre se gère** ; un accessoire de sac (`el_acc_etiquette`).

**B6. Un livre court**
- **Fait** : avant un exposé, aller à la médiathèque. Mamie Myriam lit à voix basse et montre où trouver un livre **court**. Choisir parmi trois ; chacun convient.
- **Où** : INT-32 (nouveau) ; mamie Myriam est déjà dessinée.
- **Gagne** : **chercher dans une bibliothèque** ; la visite de mamie Myriam ; un jouet ou une recette tirés du coffre.

**B7. Un pain, merci**
- **Fait** : à la sortie, Enzo l'attend et marche jusqu'à la boulangerie. Timothée **commande tout seul** (une phrase), tata Virginie lui rend la monnaie, puis il rentre.
- **Où** : CEN-01 et INT-30 (nouveaux) ; Enzo à dessiner ; tata Virginie déjà dessinée.
- **Gagne** : **acheter seul, dire merci** ; un croûton de pain collection (famille `jouet` ou `recette`) ; rencontrer Enzo.

## 5. Paquet C : une mécanique de moteur nouvelle (6)

Chaque ligne nomme **la mécanique** : c'est le ticket de moteur à écrire d'abord. Une fois fait, la mécanique sert à plusieurs missions.

**C1. Mon sac, tout seul** · **mécanique : un vrai mini-jeu « Mon sac »** (liste à cocher calculée depuis `emploi-du-temps.txt`, une des 12 places vides de `MiniJeuxTable`)
- **Fait** : choisir les affaires de demain sur une planche, comparer à la liste. En fermant, voir ce qui manque, recommencer.
- **Où** : INT-10 ou INT-11 (la chambre, qui existe).
- **Gagne** : refaire son sac **sans aide** ; la version à cocher de A5, avec un record sans classement.

**C2. Je respire** · **mécanique : un mini-jeu de respiration** (un cercle qui grandit et rétrécit, A quand il est grand)
- **Fait** : quatre respirations, aucun échec, B pour sortir. Proposé par un adulte après un moment bruyant.
- **Où** : MOU-12 (bureau de Lise) ou la cour.
- **Gagne** : **un geste pour se calmer**, utilisable partout ; la « carte pause » (accessoire).

**C3. Vu par Rouxy** (scène d'empathie, **chien**) · **mécanique : changer de héros le temps d'une scène, puis revenir**
- **Fait** : Timothée est Rouxy un instant. À hauteur de chien, il attend près de la porte, suit une odeur, retrouve un gant tombé. Presque sans texte. **Venu de `23`.**
- **Où** : INT-09, MOU-02 (existent).
- **Gagne** : **ce que ressent quelqu'un qui attend** ; la gamelle de Rouxy (`os` ou `jouet`) ; une scène en paire de mots seulement.

**C4. Le petit du marché** (scène d'empathie, **gendarme**, version jouée) · **mécanique : changer de héros** (la même que C3) **+ un écran de marché**
- **Fait** : en gendarme, rassurer un petit, rester avec lui, demander à deux marchands. **Maximilien n'est jamais en service en ville** : la scène se joue **au village**, par le récit de la classe ou le jeu de rôles, pas en ville. Venu de `21` (N16).
- **Où** : BOURG-04 (existe) ; pas besoin d'écran de plus.
- **Gagne** : le même repère que A16, en **vivant** la scène ; un insigne « brigadier junior » (`metier`).
- *A16 est la version sans mécanique, et elle suffit. C4 n'est utile que si l'auteur veut voir le gendarme jouer.*

**C5. Ensuite, quoi ?** · **mécanique : la page « agenda » calculée** (maintenant / ensuite depuis `emploi-du-temps.txt` et `salles.txt`)
- **Fait** : ouvrir Start, lire « maintenant » et « ensuite », répondre à trois questions simples (« Et après la récré ? »). Tout est lu dans les fichiers : changez l'emploi du temps, la page change.
- **Où** : partout ; mission lancée dans le hall (MOU-08).
- **Gagne** : **savoir ce qui vient ensuite**, le repère qui rassure le plus.

**C6. Suivre le groupe** · **mécanique : un personnage qui marche à côté ou devant le héros**
- **Fait** : la classe va en EPS. Malo marche devant ; on le suit sans courir. Si on s'arrête, il s'arrête. Aucun chrono.
- **Où** : MOU-07, MOU-03 (existent) ; le gymnase est B3.
- **Gagne** : **suivre un groupe** (EPS, alarme, sortie) ; une carte de Malo.

## 6. Les trois à faire d'abord

**1. A1 « Les trois portes » : le plus utile, le moins cher.** « Où est ma salle ? » est la première peur de la 6e. Tout existe : MOU-09, MOU-10, Hugo. Une dizaine de boîtes. Elle se joue en deux minutes, se rejoue, et sert de **modèle** pour les 16 autres du paquet A (même forme, même budget).

**2. A2 « Oser demander » : la phrase qui règle presque tout.** La plupart des missions finissent par « demande à un adulte ». Celle-ci montre **comment** dire la phrase. Un seul écran (MOU-08), un seul personnage (Karim), aucune dépendance. Elle donne envie de jouer les autres.

**3. A3 « Le mot de retard » : l'imprévu qui fait le plus peur, joué à blanc.** Elle traverse quatre écrans déjà faits et quatre adultes qui disent tous « Ce n'est pas grave ». Elle montre que **la vie scolaire d'abord** règle un retard. Elle prouve aussi que l'enchaînement de plusieurs écrans sans moteur nouveau tient.

*Ensuite : A10 « Le premier plateau », A13 « Le plan du hall », A5 « Le sac de demain ».*

## 7. Ce qui reste à décider, avant d'ajouter la première

1. **Le script de chaque mission est un fichier de `src/` (`scripts_*.asm`).** Une mission est un fichier de `donnees/` **plus** un script de 20 à 60 lignes qui n'invente aucune commande. Le rôle `auteur-contenu` n'a pas le droit d'écrire `src/`. **Il faut décider qui écrit les scripts** : le développeur de ticket (un ticket par mission, très court), ou un dossier `src/scripts_reservoir/` ouvert à l'auteur de contenu. Sans cela, le paquet A n'est pas gratuit. *(Mesuré : `src/scripts_college.asm` fait 238 lignes pour tout le collège.)*
2. **Le plafond de 40 numéros de mission est commun aux quatre héros** (`MISSIONS_MAX`, T63). Il y en a trois utilisés. Trente missions de Timothée **ne tiennent pas** avec celles du gendarme, de l'éducatrice et de Rouxy, et `20` en prévoit déjà 58. **Il faut un ticket de moteur pour relever le plafond** (la sauvegarde garde `2 × 40` octets) ou choisir lesquelles passent. C'est la limite réelle du réservoir.
3. **L'outil des missions exige 4 à 8 « points d'attention »**, et la règle de Timothée est « aucun point perdu ». Proposition : 4 points, tous donnés pour avoir joué la scène (seuil 1 pour tous les niveaux), sans écran d'appréciation chiffré. *(Non vérifié : ce que l'écran de fin montre pour l'élève.)*
4. **Les objets cités** (`el_carte_hugo`, `el_cdi`...) existent déjà ; ceux marqués « à ajouter » vont **à la fin** de `donnees/collection/objets.txt`, jamais au milieu (le rang est le bit de sauvegarde).
5. **Mots laissés de côté, à confirmer par l'auteur** : infirmerie, « mal au ventre », 3018, harcèlement, accompagnant. Ils sont dans `20` mais ne sont pas dans ce réservoir.

## 8. Points de réalisme (à vérifier)

- Un élève plus grand qui accueille les nouveaux (Malo) : à vérifier.
- Cadenas de casier, vestiaire, permanence au collège : à vérifier selon le collège.
- Qui prête des affaires de sport ; si l'on peut venir à la vie scolaire sans mot : à vérifier.
- Les adultes disent « Madame » / « Monsieur » (changement de la 6e) : écrit dans `college.txt`.
