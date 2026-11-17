# Ce que les tickets se disputent

État de `main` au 17 novembre 2026 (après T19, commit 4643e13). **Le code fait foi** : si ce tableau et le code
ne disent pas la même chose, on corrige le tableau dans la même demande de fusion.

## 1. Les numéros qui se suivent

Deux tickets en parallèle qui prennent chacun « le suivant » donnent le même numéro à deux choses.
L'orchestrateur les réserve donc avant de lancer (SKILL.md, moment 1).

| Famille | Où elle fait foi | Table qui doit suivre | Garde-fou déjà en place |
|---|---|---|---|
| États du jeu `ETAT_` (0 à 5, `ETAT_NB` = 6) | `src/materiel.inc` | `TableEtats` dans `src/boucle.asm` | `ASSERT` avant chaque ligne de la table ; `verifier.py` |
| Commandes de script `SC_` (0 à 15, `SC_NB` = 16) | `src/script.inc` | `TableCommandes` dans `src/script.asm` | `ASSERT` avant chaque ligne de la table ; `verifier.py` |
| Phases `PH_`, `FM_`, `DLG_`, `SCA_`, `COTE_` | le fichier `.asm` du module | - | tests à brancher sur `lire_constantes` (lignes `A FAIRE` de `verifier.py`) |
| Drapeaux `DR_` | `donnees/drapeaux.txt` (le rang = le numéro) | la sauvegarde range par numéro | `tools/drapeaux.py` ; on ajoute **à la fin**, on ne retire rien |
| Missions `M_` (25 au plus) | `donnees/missions/` | les tables de la sauvegarde | `ASSERT` dans `src/script.inc` |
| Banques de ROM | voir plus bas | - | `rgblink` refuse une banque qui déborde |
| Octets de la sauvegarde `SV_` | `src/sauvegarde.asm` (format en tête de fichier) | `SAUVE_TAILLE`, `SAUVE_VERSION` | `ASSERT SV_SOMME + 2 == SAUVE_TAILLE` |

Banques prises : 0 le moteur · 1 fin de mission et textes des missions · 3 police et tuiles des personnages ·
4 tuiles des zones (`tools/dessins.py` : `BANQUE_TUILES_FIXES`, `BANQUE_ZONES_PREMIERE` à `BANQUE_ZONES_DERNIERE`, 4 et 5) ·
6 à 8 les écrans (`tools/cartes.py`) · 9 les scripts (`BANQUE_SCRIPTS`) · 11 à 15 les textes (`tools/textes.py`) ·
31 la fin de cartouche. Libres : 2, 10, 16 à 30 (et 5 tant que la zone suivante n'y est pas).

**Place en banque 0** (T23) : `tools/budget.py` la mesure dans `build/gendarme.map`, `tools/tests/test_budget.py` échoue sous
2 048 octets libres. Le code et les données que le code relit en permanence restent en banque 0 ; un dessin qu'on copie une
fois en mémoire vidéo va en banque 3 à 5 et se copie avec `CopierLointain` (a = banque, hl, de, bc comme `Copier`).

Règle pour la sauvegarde : un champ nouveau prend une place gardée, sans changer la taille. Si la taille doit
changer, `SAUVE_VERSION` monte, et c'est un ticket à lui seul.

## 2. Les fichiers que tout le monde veut modifier

| Fichier | Ce qu'on y ajoute | Règle |
|---|---|---|
| `src/main.asm` | une ligne `INCLUDE` | une ligne par ticket, à la fin de la liste |
| `src/materiel.inc`, `src/script.inc` | des numéros | posés par l'orchestrateur avant de lancer |
| `src/boucle.asm` | une ligne de table, un appel par image | la ligne de table est posée avec le numéro ; pas d'autre appel sans l'écrire dans la mission |
| `src/interruptions.asm` | le réglage de la fenêtre | lire d'abord son encadré « QUI TOUCHE A LCDC » ; voir section 3 |
| `src/variables.inc` | des variables | **ne plus rien y ajouter** : chaque module déclare les siennes dans sa propre `SECTION` |
| `Makefile` | une dépendance | une ligne à la fin, avec le numéro du ticket en commentaire |
| `tools/tests/outils.py` | une fonction utilitaire | ajouter à la fin ; ne pas changer une fonction existante sans relancer tous les tests |
| `gendarme.gbc` | la cartouche | jamais fusionnée à la main : on la refabrique après la remise à jour depuis `main` |

## 3. Ce qui se partage pendant que le jeu tourne

Ces conflits-là ne se voient pas à la fusion : les fichiers se mélangent sans erreur, et c'est le jeu qui casse.

| Ressource | Qui s'en sert | La règle |
|---|---|---|
| **La couche fenêtre** (carte `$9C00`, registres `WX`, `WY`, bits 5 et 6 de `LCDC`) | la boîte de dialogue (`hBoite`), le carnet (`hCarnet`) | Seule la fin d'image écrit ces registres. Un écran qui veut la fenêtre passe par `hBoite` ou `hCarnet`. Celui qui ouvre redessine **tout** ce qu'il montre, fenêtre éteinte, puis l'allume : il ne compte jamais sur ce qu'un autre a laissé dans `$9C00`. |
| **L'écran entier, éteint puis redessiné** | les transitions, la fin de mission | Avec `di`, fenêtre éteinte, `hBoite` et `hCarnet` à 0. Au retour, l'écran d'avant est rechargé en entier. Chaque écran de ce genre écrit son « CONTRAT » en tête de fichier, comme `src/fin_mission.asm`. |
| **L'état du jeu `hEtat`** | tout le monde | Qui ouvre un écran sait à qui il rend la main. Un script reste le chef pendant ses textes (`CmdDire` remet `ETAT_SCRIPT`). Le carnet ne s'ouvre que depuis l'exploration. |
| **Les personnages cachés** (`wOAM`) | `CacherSousBoite`, `CarnetCacher`, appelées par la boucle | Chaque routine ne fait rien quand son écran est fermé. Un écran nouveau qui cache des personnages les rend à la fermeture. |
| **La file d'écritures vidéo** (64 places, 32 par image) | tout ce qui dessine | On dépose, on n'écrit jamais en direct écran allumé. Une routine qui attend la file (`halt`) ne s'appelle que depuis la boucle du jeu. |
| **Police, cadre, étoiles** (tuiles de la banque vidéo 1, table dans `donnees/interface/police.txt`) et **palette de décor 7** (interface) | boîte, carnet, fin de mission | Un écran nouveau ajoute ses tuiles par `tools/police.py`, à la suite, sans déplacer celles qui existent : le numéro d'une tuile est l'octet du texte. |
| **La mémoire de sauvegarde** (`$A000`) | `src/sauvegarde.asm` seul | Personne d'autre ne l'ouvre. |

**Dette connue.** Chaque écran a son propre drapeau et sa propre ligne dans la fin d'image et dans la boucle. À
deux écrans, ça tient. Les prochains écrans plein cadre (titre, choix du personnage, coffre, mini-jeux) en
ajouteraient chacun une. Avant d'ouvrir ces chantiers en parallèle, prévoir un ticket « socle » : une seule
variable qui dit à la fin d'image comment régler la fenêtre, et une seule routine qui cache les personnages.

## 4. Le test de cohabitation

Quand deux tickets touchent une même ligne de la section 3, un test les enchaîne dans les deux sens et vérifie
après chaque passage : l'état est celui attendu, la fenêtre est éteinte si plus rien ne la demande, aucun
personnage n'est resté caché, la file est vide, l'image est identique à celle d'avant.
Modèle : `test_les_trois_ecrans_s_enchainent` (`tools/tests/test_missions.py`).
