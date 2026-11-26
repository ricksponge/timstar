---
name: chantier-parallele
description: À utiliser dans game_gend avant de lancer plusieurs tickets en même temps, avant de coder un ticket qui ajoute un numéro (état, commande de script, banque, octet de sauvegarde) ou qui touche l'affichage, avant chaque fusion, et dès qu'un test bloque ou dure trop longtemps. Évite que des tickets écrits en parallèle se décalent les uns les autres, et donne la marche à suivre pour trouver la vraie cause d'une panne.
---

# Travailler à plusieurs sans se marcher dessus

## Pourquoi ce skill existe

Le 17 novembre 2026, T19, T20 et T21 ont été écrits en même temps. Chacun a pris « le numéro suivant » pour sa
commande de script. À la fusion, les numéros ont glissé. Les tests, qui recopiaient ces numéros en dur, ont envoyé
« sauvegarder » au lieu de « commencer une mission », puis attendu 900 images un écran qui ne pouvait pas venir.
Résultat : 25 minutes de tests au lieu d'une.

Deux leçons, et tout le skill en découle :

1. **Un numéro n'existe qu'à un seul endroit.** Tout le reste le lit là.
2. **On mesure avant d'expliquer.** Deux causes fausses ont été annoncées (un conflit d'affichage, puis « trop de
   tests ») avant la bonne. Une lecture de `hEtat` au moment du blocage aurait donné la réponse en deux minutes.

## Les repères (mesurés sur `main`, 18 novembre 2026, 2 cœurs, PyBoy 2.9.0)

| Quoi | Valeur normale | Si c'est beaucoup plus |
|---|---|---|
| `make clean && make` | quelques secondes | une donnée fausse : lire le message de l'outil |
| `make test` (928 tests) | environ 7 a 8 min mur en quatre tranches, deux a la fois (928 tests le 26 nov. sur `claude/jalon-6` apres la fusion du carnet a 3 pages : tranches de 246, 238, 235 et 209 tests en 161, 188, 269 et 128 s, 2 coeurs, load 0,0 au depart, environ 457 s de mur ; tranches = les fichiers `test_*.py` coupes en quatre blocs contigus dans l'ordre alphabetique, `lancer.py` avec les noms COMPLETS `test_x.py` ; la somme des quatre tranches fait 746 s : un seul `make test` d'un bloc depasse la limite de 598 s d'une commande, donc on coupe ; avant : 939 tests le 26 nov. apres la relecture litteraire (le carnet retire 3 fichiers de tests et en ajoute 1) : tranches de 249, 230, 230 et 230 tests en 150, 182, 242 et 234 s, environ 430 s de mur ; avant encore : 937 tests le 26 nov. apres la fusion TEXTES-J/H/I/K et `test_textes_oui` : tranches de 251, 218, 242 et 226 tests en 132, 219, 213 et 228 s, 2 coeurs, load 0,3 au depart ; tranches = les fichiers `test_*.py` pris un sur quatre dans l'ordre alphabetique, `lancer.py` avec les noms COMPLETS `test_x.py` (un nom sans `.py` en attrape plusieurs) ; avant : 917 tests le 26 nov. apres la fusion SIMPL-A/B/C/D et `test_simpl_melange` : tranches de 233, 243, 222 et 219 tests en 165, 165, 243 et 132 s, 2 coeurs, load 0,1 au depart ; avant : 822 tests le 25 nov. apres l'episode 9 et `test_fin_a_pied` : tranches de 206, 206, 205 et 205 tests en 314, 178, 166 et 294 s, 2 coeurs, load 0,4 au depart ; `test_fin_a_pied` seul : 71 s ; avant : 795 tests le 25 nov. apres rencontres + Karim + Carte : tranches de 213, 187, 204 et 191 tests en 211, 107, 318 et 141 s, 2 coeurs, load 0,2 au depart ; avant : 787 tests le 25 nov. apres la fusion des quatre branches du jalon 6 : tranches de 126, 128, 203 et 339 s, 2 coeurs, load 0,4 au depart ; avant : 778 tests le 25 nov. apres le suivi du jalon 6 : tranches de 201, 248, 201 et 259 s, deux a la fois sur 2 coeurs, load 0,4 au depart ; avant : 758 tests : 676 s mesurees le 25 nov. apres le jalon 6 en quatre tranches de modules, 2 coeurs, machine presque seule, load 0,1 au depart ; 637 s avec 721 tests le 25 nov. apres le jalon 5 en trois tranches de modules, 2 coeurs, load moyen 0,8 : `timeout 598` ne suffit plus pour la suite entiere, la lancer en tranches ; 483 s avec 686 tests apres la fusion du jalon 4 mesurees le 25 nov. apres la fusion du jalon 4, 2 coeurs, load moyen 0,8 au depart ; 462 s avec 685 tests ; 254 s le 18 nov. avec 590 tests apres T85, machine seule ; 244 s avec 549 tests apres T65, machine seule ; 236 s avec 539 tests apres T66 et T68 ; 151 s avec 505 tests ; 90 s le 17 nov. avec 236 tests). **La suite grossit a chaque ticket : remesurer et redater cette ligne plutot que de croire un vieux repere.** | **c'est une panne, pas de la lenteur** : aller a « Un test bloque » |
| Un test seul | moins de 3 secondes | il attend quelque chose qui ne vient pas |

Mettre ces chiffres à jour quand on les remesure, avec la date.

## Moment 1 : avant de lancer des tickets en parallèle (l'orchestrateur)

1. Pour chaque ticket, écrire dans sa mission la liste de **ce qu'il ajoute de numéroté** et de **ce qu'il
   partage**. Le tableau est dans `ressources-partagees.md`.
2. **Réserver les numéros avant de lancer**, dans le fichier qui fait foi, par un petit commit sur `main` :
   la ligne `DEF ... EQU n`, la ligne de la table de sauts pointant vers une routine vide, le compteur (`_NB`).
   Les agents reçoivent leurs numéros déjà posés. Aucun agent ne choisit « le suivant libre ».
   **Pour le jalon 2, c'est fait par T25** : états, commandes de script, banques, plages de drapeaux, octets de
   sauvegarde, points d'accroche et fichiers vides sont dans `ressources-partagees.md`, section 1 bis. Un agent qui
   manque d'un numéro s'arrête et le demande ; on ouvre un petit ticket qui modifie T25, et lui seul.
3. Deux tickets qui partagent une ressource **à l'exécution** (la fenêtre, la sauvegarde, la file vidéo) ne partent
   pas ensemble, sauf si la ressource a une règle écrite dans `ressources-partagees.md` et un test de cohabitation.
4. Quand un ticket promet quelque chose à un autre (« T19 fournira la vraie mission au carnet »), l'écrire comme
   un nom de routine avec son entrée et sa sortie. Le provisoire porte le mot `PROVISOIRE` et le numéro du ticket
   qui l'enlèvera.
5. Le contenu (écrans, textes, dessins dans `donnees/`) ne touche pas `src/` : il peut toujours avancer à côté.

## Moment 2 : pendant le ticket (le développeur)

- Écrire dans ses fichiers à soi. Dans un fichier commun, une ligne au point d'accroche prévu, rien d'autre.
- Prendre les numéros réservés. S'il en manque un : s'arrêter et le demander, ne pas l'inventer.
- **Dans un test, jamais de numéro du jeu recopié.** Lire à la source avec `lire_constantes` (`tools/tests/outils.py`),
  ou par le nom dans le fichier `.sym`.
- **Dans un test, jamais d'attente au jugé.** Attendre un état (`hEtat`, une phase), avec une limite courte et un
  message d'échec qui dit ce qu'on attendait et ce qu'on a lu.
- Dans le jeu, chaque table de sauts garde ses `ASSERT` (voir `TableEtats` dans `src/boucle.asm`) : un numéro
  décalé ne s'assemble plus.
- Avant de rendre :

      make clean && make && timeout 300 make test
      python3 -I .claude/skills/chantier-parallele/verifier.py

  `timeout 300` : si les tests dépassent 5 minutes, la commande s'arrête. Le contrôle doit finir par
  `NUMEROS COHERENTS`. Les lignes `A FAIRE` qui concernent les fichiers du ticket sont à corriger dans le ticket.

## Moment 3 : à la fusion (l'intégrateur)

1. Une branche à la fois, dans l'ordre des dépendances. Jamais deux fusions en même temps.
2. Remettre la branche à jour depuis `main`, puis refaire les deux commandes ci-dessus **sur le résultat**.
   Les tests de chaque branche passaient seuls le 17 novembre : c'est le mélange qui cassait.
3. Si deux tickets fusionnés partagent une ressource à l'exécution, lancer (ou écrire) le test qui les enchaîne.
   Modèle : `test_les_trois_ecrans_s_enchainent` dans `tools/tests/test_missions.py`.
4. Lire la durée de `make test`. Plus de deux fois le repère : ne pas fusionner, chercher.
5. Mettre à jour `ressources-partagees.md` (numéros pris, nouvelles règles) et les repères ci-dessus.

## Un test bloque ou dure trop longtemps

Ne rien supposer. Dans l'ordre :

1. **Quel test ?** `lancer.py` affiche `== module.test` avant chaque test : le dernier affiché est le coupable.
2. **Où en est le jeu ?** Rejouer ce test seul et lire `hEtat`, la phase du module concerné, et prendre une
   capture (`jeu.photo`). Comparer avec ce que le test attend.
3. **Le test parle-t-il bien du jeu d'aujourd'hui ?** Lancer `verifier.py`. Une ligne `ERREUR` = un numéro du
   test n'est plus celui du jeu.
4. **Depuis quand ?** Rejouer ce test sur `main`, puis sur chaque branche fusionnée, pour trouver la fusion fautive.
5. Seulement ensuite, écrire la cause. Dans le compte rendu, séparer « mesuré » et « supposé ».

## Fichiers du skill

- `ressources-partagees.md` : ce que les tickets se disputent, qui fait foi, et la règle de chaque ressource.
- `verifier.py` : le contrôle des numéros. Il ne modifie rien.
