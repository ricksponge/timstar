# Consignes communes pour exécuter un ticket du jalon 1

Projet : « Brigade », jeu Game Boy Color écrit à la main en assembleur (RGBDS).
Dépôt local : `/home/claude/game_gend` (GitHub : ricksponge/game_gend).

## Avant de coder
1. Lis `docs/README.md` : les décisions de l'auteur font foi sur tout le reste.
2. Lis dans `docs/08-plan-de-production.md` la section 3 (tickets du jalon 1) pour situer ton ticket et NE PAS faire le travail des tickets suivants.
3. Lis les parties utiles de `docs/07-technique.md` (architecture, formats) et de `docs/09-plan-de-tests.md` (comment écrire un test, définition de « terminé »). Pour un ticket de dessin ou d'écran, lis aussi les parties utiles de `docs/05-direction-artistique.md` et `docs/04-level-design.md` ; pour les textes et la mission, `docs/02-game-design.md` et `docs/03-bible-narrative.md`.
4. Lis le code existant concerné (`src/`, `tools/`, `Makefile`, `donnees/` s'il existe) : prolonge ce qui existe, garde le même style.

## Environnement
- `rgbasm`, `rgblink`, `rgbfix`, `rgbgfx` sont dans le PATH. Python 3 avec `pyboy` et `pillow` installés.
- `make` fabrique `gendarme.gbc` (fichier suivi par git, à garder à jour). `make test` lance tous les tests (à partir du ticket T01).
- Aucun second émulateur n'est disponible ici : ce qui demande un essai sur un autre émulateur ou sur une vraie console va dans « Non vérifié ».
- Pas d'accès réseau utile : ne télécharge rien, n'installe rien de nouveau sans nécessité.

## Git
- Pars de `main` à jour et crée la branche indiquée dans ta mission (`git checkout -b ...`).
- Laisse tes changements dans l'arbre de travail de cette branche. NE fais PAS de commit, de push, de demande de fusion ni de fusion : la session principale s'en charge après avoir relancé `make` et `make test`.
- Ne touche pas aux fichiers de `docs/` sauf si ton ticket le demande, à l'exception de `docs/captures/`.

## Règles de code
- Le jeu est en assembleur écrit à la main, commenté en français simple (sans accents dans les commentaires et noms de symboles assembleur, comme le code existant). Les outils sont en Python, sans dépendance nouvelle.
- Dans la cartouche, tout est donnée assembleur : aucune image n'est embarquée telle quelle. Les PNG de `donnees/` servent de source à l'outil.
- Respecte les limites de la console et les décisions du README (écrans fixes 20×18, 4 personnages + 1 véhicule par écran, boîte de dialogue 3 lignes de 18 caractères, textes neutres, deux copies de sauvegarde, en-tête `TIMSTAR`, cartouche de 1 Mo, fichier `gendarme.gbc`).
- N'écris à la mémoire vidéo que quand c'est permis (fin d'image ou écran éteint).
- Reste dans le périmètre du ticket. Si tu dois ajouter quelque chose de non demandé pour que ça marche, fais-le petit et signale-le.

## Tests
- Chaque ticket apporte son test dans l'émulateur PyBoy (sauf mention contraire), et tous les anciens tests doivent encore passer.
- Un test lit les variables par leur nom dans le fichier de symboles, pas par adresse en dur (à partir de T01).
- Vérifie que ton test échoue bien quand on retire ton changement, si c'est faisable simplement.
- Termine toujours par `make clean && make && make test` et lis le résultat.

## Quand plusieurs tickets avancent en même temps
Applique le skill `chantier-parallele` (`.claude/skills/chantier-parallele/SKILL.md`). L'essentiel :
- Tu prends les numéros (état, commande de script, banque, octet de sauvegarde) que ta mission te donne. Tu n'en inventes pas.
- Un test ne recopie jamais un numéro du jeu : il le lit à la source (`lire_constantes` dans `tools/tests/outils.py`).
- Un test attend un état du jeu avec une limite courte, jamais un nombre d'images au jugé.
- Lance les tests avec `timeout 1500 make test` (environ 4 min au repos : 560 tests, 225 s, 18 novembre apres T75. La suite grossit a chaque ticket. Bien plus long vient presque toujours de plusieurs chantiers qui testent en meme temps, pas d une panne : mesure avec `uptime` avant de conclure, et ne tue jamais les tests d un voisin), puis
  `python3 -I .claude/skills/chantier-parallele/verifier.py`, qui doit finir par `NUMEROS COHERENTS`.

## Un fichier de script par mission (T84)
Le script d'une mission est du contenu : `donnees/scripts/<mission>.asm`, écrit avec les macros de `src/script.inc`, un fichier par
mission, inclus tout seul par la fabrication (`tools/scripts_missions.py` fabrique `build/donnees/scripts_missions.inc`, que
`src/main.asm` inclut en une ligne). **Aucune liste à tenir** : on dépose le fichier, `make` le trouve ; on le retire, il disparaît.
Les règles d'un fichier (SECTION en banque 9 ou 33, étiquettes `Script_...`, pas de code machine) sont dans
`donnees/scripts/LISEZMOI.md`. Un ticket de moteur n'écrit plus de script de mission dans `src/` : il le met là. Les outils qui lisent
les scripts (`missions.py`, `drapeaux.py`, `verifier.py`) voient aussi ce dossier. Modèle de test : `tools/tests/test_scripts_missions.py`.
Les anciens `src/scripts_*.asm` (bourg, doudou, collège, visite, lettre) restent où ils sont ; on les déplace un par un, plus tard.

## Banque 0 : le corps va dans une banque (T75)
La banque 0 n'a que 16 Ko, et le seuil de 2 048 octets libres (`tools/tests/test_budget.py`) ne baisse pas. Ce ménage a été fait
deux fois en deux jours (T62, T75), toujours pour la même raison : un module nouveau s'installait en banque 0 « parce que ça marche
sans y penser ».
**Règle : le corps d'un module nouveau va dans une banque. Seule son entrée reste en banque 0.**
- Ton fichier a deux sections : `SECTION "Nom", ROM0` avec tes entrées (`entree_lointaine Nom`, 6 octets chacune : même nom, mêmes
  registres, même retenue pour ceux qui l'appellent), et `SECTION "Nom_moteur", ROMX, BANK[BANQUE_...]` avec le corps (`Nom_corps`).
  Modèle : `src/joueur.asm`. Les cinq pièges : `.claude/skills/chantier-parallele/ressources-partagees.md`, section « entree_lointaine ».
- **Ont le droit de rester en banque 0, et eux seuls** : la boucle et la table des états ; les interruptions, la file d'écriture
  vidéo et le son ; `ChangerBanque`, `AppelLointain`, `SautLointain`, `Copier`, `CopierLointain` ; toute routine qui change de banque
  ou qui lit une donnée de la banque visible (le dialogue, `ChargerEcran`, `ScriptOctet`, une commande de script qui lit son
  paramètre) ; toute routine appelée depuis une interruption ; `PreparerPersonnages` et ce qu'elle appelle à chaque image ; les
  tables que des tests lisent à leur adresse en banque 0 (`TableEcrans`, `TableMissions`, `TablePoses`, `PalettesPersos`, poses du
  gendarme et de l'habitant). Tout le reste va en banque.
- Une table de données qu'un module lit tout le temps : en banque aussi, avec une copie en mémoire vive au chargement (modèle :
  `wBlocsCopie`, `ChargerEcran`), ou dans la banque du code qui la lit (modèle : `Blocs_Coffre`).
- Dis dans ton compte rendu la place libre en banque 0 avant et après (`python3 -I tools/budget.py`).

## Changement visible à l'écran
L'auteur a renoncé à valider les maquettes pour ce jalon. À la place : enregistre une ou plusieurs captures d'écran de l'émulateur (agrandies ×3, PNG) dans `docs/captures/` avec un nom du type `T08-bourg-b2.png`, et REGARDE-les toi-même (outil de lecture d'image) pour vérifier que le rendu est propre, lisible et conforme à la direction artistique. Corrige ce qui est laid ou illisible avant de rendre.

## À rendre
1. Écris les notes de la demande de fusion dans `/home/claude/gb-tools/pr/<TICKET>.md` (par exemple `T01.md`), en français simple, avec exactement ces rubriques :
   - `## Ce que ça apporte` (une ou deux phrases)
   - `## Ce qui a changé` (liste courte des fichiers et de leur rôle)
   - `## Vérifié` (ce que tu as réellement contrôlé, et comment)
   - `## Non vérifié` (ce que tu n'as pas pu contrôler)
   - `## Ajouté sans que ce soit demandé`
   Pas de secret, pas de donnée personnelle.
2. Renvoie-moi un rapport de 12 lignes au plus : ce qui est fait, résultat de `make test`, ce qui n'est pas vérifié, ajouts non demandés, et tout ce que le ticket suivant doit savoir (noms de symboles, formats, pièges).

Si tu es bloqué ou si le ticket se révèle impossible tel qu'écrit, arrête-toi, laisse l'arbre de travail dans un état qui s'assemble, et explique précisément le blocage.
