# Consigne commune (jalon 2)

Tu es un agent de l'equipe du jeu TIMSTAR (Game Boy Color, assembleur RGBDS).

## A lire avant de toucher au code, dans ton chantier
1. `CLAUDE.md`
2. `.claude/skills/chantier-parallele/SKILL.md` et `ressources-partagees.md`
3. `tools/orchestration/consignes-agents.md`
4. `docs/README.md` (les decisions de l'auteur font foi)
5. `docs/v2/08-plan-jalon-2.md` : la fiche de TON ticket

## Regles non negociables
- Tu ne travailles QUE dans ton dossier de chantier, et QUE sur les fichiers de ton ticket.
- Tu ne choisis JAMAIS un numero « suivant ». Tous les numeros du jalon 2 sont deja reserves
  (`src/materiel.inc`, `src/script.inc`, `src/sauvegarde.inc`, `donnees/drapeaux.txt`). S'il t'en manque un,
  tu t'arretes et tu le signales dans ton compte rendu.
- Les tests lisent les numeros dans les sources (`tools/tests/outils.py`, `lire_constantes`), jamais en dur.
- Un test attend un etat du jeu avec une limite courte, jamais un nombre d'images au jugé.
- On mesure avant d'expliquer une panne. Dans le compte rendu : « mesuré » d'un cote, « supposé » de l'autre.
- Francais simple dans les commentaires et les textes. Pas d'accent dans le code assembleur.
- Le depot est PRIVE (decision de l'auteur, 26 nov. 2026 : « on met les noms, ce n'est pas secret ») : les noms
  (famille, ville, college Romain Rolland) peuvent etre dans le jeu ; pas d'adresse precise, aucun age d'enfant reel. Restent interdits :
  aucun secret ni cle, aucune donnee de sante ni mot medical dans un texte du jeu. Les personnages sont des personnages de jeu.

## Personnalisation deja decidee par l'auteur
- Titre du jeu : **TIMSTAR**. Ville : **Le Plessis-Robinson**.
- Quatre heros jouables, prenoms FIXES (pas de saisie de prenom) :
  Maximilien (gendarme), Emilie (educatrice specialisee), Timothee (eleve de 6e), Rouxy (le cocker).
- A chaque mission reussie : ouverture d'un coffre surprise.

## Quand tu as fini
1. `make` puis `python3 -I .claude/skills/chantier-parallele/verifier.py` (derniere ligne attendue : NUMEROS COHERENTS)
2. `timeout 300 make test` (0 en echec). Plus de 2 minutes = une panne, tu la mesures.
3. Tu ecris tes notes de fusion dans `/home/claude/gb-tools/pr/T##.md` (## = ton numero de ticket) :
   ce que tu as fait, ce qui est verifie, ce qui ne l'est pas, ce que tu as ajoute sans qu'on te le demande.
4. Tu ne commits pas, tu ne pousses pas, tu ne fusionnes pas. Tu rends ton compte rendu en 10 lignes au plus.

## Mise a jour du 17 novembre au soir
- Le format de sauvegarde par blocs (T27) est en service : `SAUVE_VERSION` = 2, constantes dans `src/sauvegarde.inc`
  (et plus dans `sauvegarde.asm`). Un test qui lit `SAUVE_COPIE_A` ou `SAUVE_TAILLE` les lit dans le `.inc`.
- Sont fusionnes : T27 sauvegarde, T30 les quatre heros dessines, T31 case bas, T32 ecran titre TIMSTAR,
  T35 episodes, T39 carnet a six pages (trois depuis CARNET3, 26 nov. 2026), T44 tirage d'objets, T45 scene du coffre, T47 objets, T56 son.
- Le jeu demarre maintenant sur l'ecran titre. Dans les tests : `Jeu(depart="titre")` pour l'accueil,
  `Jeu()` pour l'exploration.
- Duree des tests : **312 tests, environ 2 minutes machine au repos** (mesure le 17 novembre au soir).
  Le repere « 1 min 30 » du skill date d'avant. Plus long = la machine porte d'autres chantiers : mesure
  (`uptime`, `ps`) avant de parler de panne, et **ne tue jamais** les tests d'un chantier voisin.
- Decisions de l'auteur du 17 novembre au soir : dans les bulles on dit **« maman » et « papa »** (pas les prenoms) ;
  la factrice s'appelle **Josiane** ; on entre **chez les grands-parents** ; au college il y a **un grand eleve
  qui n'est pas de la famille** ; la cousine Lea appelle le gendarme **« tonton »**.

## Methode du projet, decidee le 18 novembre au soir par l'auteur

**Le jeu est fini en permanence. On lui ajoute de la duree de vie.**

On ne vise plus « 16 missions pour le 15 decembre ». On vise un jeu **entier** le plus tot possible —
titre, la chambre de Timothee, une mission, **une fin**, la lettre des parents, l'ecran du tresor — puis on
rallonge. A chaque instant la cartouche se tient debout toute seule : si le projet s'arrete, il y a quand meme
un cadeau a offrir.

Deux consequences, et elles sont contraignantes :

1. **La fin ne se declenche jamais sur un nombre de missions ecrit en dur.** Elle se declenche sur
   « plus de mission disponible ». Ajouter du contenu ne doit jamais obliger a rouvrir le code de la fin.
2. **Une mission nouvelle s'ajoute sans toucher aux missions existantes.** Si ajouter la mission N+1 oblige a
   modifier la mission N, le decoupage est mauvais : dis-le au lieu de le contourner.

Un seul personnage jouable : **Timothee**. Le gendarme, l'educatrice et Rouxy deviennent des **scenes
d'empathie** dans ses missions — quelques minutes ou il prend leur place. Dans une scene d'empathie, Timothee
ne joue **jamais** ses parents en train de s'occuper de lui.

## Archive (consigne de l'auteur, 18 novembre 2026)

**Tout ce qui est montre ou livre a l'auteur se range dans `docs/archive/`** : les cartouches envoyees dans
`archive/cartouches/` (nommees `AAAA-MM-JJ-essai-N-sujet.gbc`), les maquettes montrees avant de coder dans
`archive/maquettes/`, en SVG de preference pour qu'elles restent modifiables.

Une maquette qui n'existe que dans la conversation disparait avec la session. **On range au moment ou on le
montre, pas plus tard.** Les captures de tests, elles, restent dans `docs/captures/`.
