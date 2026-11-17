# 09 - Plan de tests

Jeu Game Boy Color « Brigade » (titre de travail). Document de pré-production.
Il dit comment on vérifie le jeu, qui vérifie quoi, et quand.
`docs/README.md` fait foi en cas de contradiction. Les jalons et les tickets (T01, T02...) sont ceux du document 08.
« (à vérifier) » : point non confirmé. « (proposition) » : choix de ce document, à valider par l'auteur.

---

## 1. Le principe en 10 lignes

1. Une machine vérifie tout ce qui se compte ou se compare : tailles, limites, positions, drapeaux, images.
2. Un humain juge ce qui se ressent : plaisir, lisibilité, rythme, ton, justesse du métier, son.
3. L'erreur la moins chère est celle que la fabrication refuse. Les outils bloquent donc `make` dès qu'une donnée est fausse.
4. Chaque ticket apporte son test. Tous les anciens tests tournent à chaque ticket : c'est la parade aux régressions.
5. Un test attend un **état** du jeu, jamais un nombre d'images choisi au jugé.
6. Un test lit les variables par leur **nom**, dans le fichier de symboles, jamais à une adresse écrite en dur.
7. Les images de référence ne changent qu'avec l'accord de l'auteur, qui voit l'avant et l'après.
8. PyBoy est pratique mais indulgent. À chaque fin de jalon, essai à la main sur un second émulateur plus fidèle.
9. L'auteur joue chaque jalon sur son téléphone, avec la grille de la section 5.
10. L'agent écrit toujours ce qu'il a vérifié et ce qu'il n'a pas pu vérifier. « Non vérifié » est une réponse acceptée, le silence non.

---

## 2. Les niveaux de test

Du plus automatique au plus humain.

| N° | Niveau | Qui | Quand | Ce que ça attrape |
|---|---|---|---|---|
| 1 | Contrôles à la fabrication | `make` et les outils | À chaque fabrication | Données fausses, place qui manque |
| 2 | Tests dans l'émulateur PyBoy | `make test` | À chaque ticket | Règles du jeu cassées |
| 3 | Comparaison de captures d'écran | `make test` | À chaque ticket | Affichage changé sans le vouloir |
| 4 | Second émulateur plus fidèle | Auteur ou agent, à la main | Fin de jalon, et ticket T04 | Erreurs que PyBoy laisse passer |
| 5 | Essai sur téléphone | Auteur | Fin de jalon | Jouabilité, lisibilité, rythme, français |
| 6 | Vraie console (si décidé) | Auteur | Jalon 9 ; décision avant la fin du jalon 3 | Son du haut-parleur, écran réel, sauvegarde sur pile |

### Niveau 1 : contrôles à la fabrication

Règle : si un contrôle échoue, la cartouche n'est pas fabriquée, et le message dit le fichier, la ligne et la limite.

| Contrôle | Fait par | Limite |
|---|---|---|
| Assemblage sans erreur ni avertissement | `rgbasm` (option « avertissement = erreur » à vérifier) | - |
| Banque qui déborde ; banque 0 au-dessus de 90 % (proposition) | `rgblink`, puis lecture du fichier `.map` | 16 Ko par banque |
| En-tête de la cartouche | `rgbfix -v` | MBC5, couleur seulement |
| Texte trop long ou caractère inconnu | Module « textes » | 18 caractères par ligne (prénom compté pour 8), 3 lignes par boîte, 4 boîtes par réplique, 16 caractères par réponse |
| Trop de couleurs, de tuiles ou de palettes | Module « dessins » | 4 couleurs par tuile, 192 tuiles par zone, 8 palettes de décor (dont 1 pour l'interface), 8 de personnages |
| Carte incohérente | Module « cartes » | Voisins qui se répondent ; sortie de 2 tuiles, aux mêmes colonnes des deux côtés ; chaque porte, sortie et personnage atteignable (proposition) ; rien d'utile sous la ligne 12 |
| Trop de personnages | Module « cartes » | 4 par écran plus 1 véhicule ; 4 sur une même ligne, héros compris |
| Script incohérent (proposition) | Outil | Texte ou drapeau inconnu ; drapeau testé mais jamais posé |

Chaque contrôle a lui-même un test : un petit fichier volontairement faux, que l'outil doit refuser (ligne de 19 caractères, tuile à 5 couleurs, zone de 193 tuiles).

### Niveau 2 : tests dans l'émulateur

Le script lance la cartouche sans fenêtre, appuie sur des touches et lit la mémoire. Un test par brique, ajouté par le ticket qui crée la brique.

| Famille | Ce qu'on vérifie | Arrive avec |
|---|---|---|
| Déplacement, collisions | Vitesse, regard, murs, personnages pleins, habitant « absent » | T01, T11, T12 |
| Changement d'écran, portes | Bon voisin, bonne arrivée, anneau du bourg, bord fermé avec message | T09, T10, T26 |
| Dialogues | A ouvre, affiche tout, passe ; décor intact après | T14 à T16 |
| Drapeaux, choix, points | Drapeau posé, réplique qui change, compteur | T17, T18 |
| Missions, carnet | Mission jouée en entier par une liste de touches ; trois appréciations ; étape affichée | T19, T20, T22 |
| Sauvegarde, titre, prénom | Relue à l'identique ; abîmée refusée ; « Continuer » absent sans sauvegarde | T21, T24, T25 |
| Chapitre, puis jeu entier | Joués depuis le titre | T32, jalon 8 |
| Son | Un bruitage emprunte une voie puis la rend ; la musique continue au changement d'écran | Jalon 3 |

Chaque mission est jouée au moins **deux fois** par les tests : le meilleur parcours et le pire (toutes les mauvaises réponses, indice manqué). Les deux doivent aller jusqu'au bout.

### Niveau 3 : captures d'écran comparées

- Les images de référence sont rangées dans `tools/tests/references/`, à la taille réelle (160×144).
- Le test compare pixel par pixel. S'il y a un écart, il écrit l'image obtenue et une image des différences dans `build/tests/`.
- On photographie des instants fixes : écran chargé, boîte pleine, carnet ouvert. Jamais pendant un fondu ou une animation.
- Une référence ne se remplace que par une commande volontaire (`make references`, proposition). La demande de fusion montre l'avant et l'après : c'est l'auteur qui valide.
- La version de PyBoy est fixée (2.9.0 aujourd'hui) : un changement de version peut changer les couleurs (à vérifier).

### Niveau 4 : second émulateur

PyBoy ne reproduit pas les interdictions d'accès à la mémoire vidéo (doc 07, à vérifier). Une faute de ce genre y passe et casse sur une vraie console. D'où un essai à la main sur SameBoy, ou sur un émulateur avec débogueur comme BGB ou Emulicious (réputation à vérifier). On y refait la grille de la section 5, et on regarde en plus : image brouillée, musique qui hoquette aux changements d'écran, personnages qui clignotent, sauvegarde relue après fermeture. Automatiser ce niveau : possible plus tard (à vérifier), pas prévu.

### Niveaux 5 et 6

Téléphone : voir la section 5. Vraie console : cartouche réinscriptible, mêmes essais, plus le volume sur le haut-parleur et la sauvegarde après extinction.

---

## 3. Écrire un test d'émulateur

### Ce que PyBoy permet

| Besoin | Moyen (PyBoy 2.9.0) | État |
|---|---|---|
| Lancer sans fenêtre, avancer | `PyBoy(rom, window="null", cgb=True)`, `tick(n)` | Vérifié (test actuel) |
| Lire et écrire la mémoire | `pb.memory[adresse]`, ou `pb.memory[banque, adresse]` | Essayé ; forme avec banque : lue seulement |
| Touches | `button_press`, `button_release` ; `button("a", n)` relâche après n images | Essayé |
| Capture | `pb.screen.image`, 160×144 | Essayé |
| Variable par son nom | `PyBoy(..., symbols="build/gendarme.sym")`, puis `pb.symbol_lookup("hJoueurX")` rend (banque, adresse) | Essayé avec un fichier écrit à la main ; à refaire avec celui de `rgblink` |
| Mémoire de sauvegarde | Paramètre `ram_file` ; sinon PyBoy prend un fichier `.ram` à côté de la cartouche | Lu, à vérifier au ticket T21 |
| Repartir d'un point précis | `save_state`, `load_state` | Enregistrement essayé, rechargement non |
| Modèle noir et blanc | `cgb=False` | À vérifier |

Deux pièges :
- Un fichier `.ram` oublié à côté de la cartouche fausse les tests. Chaque test fournit sa propre mémoire de sauvegarde.
- Le fichier `.sym` liste les étiquettes (variables, routines). Les constantes, comme le numéro d'un drapeau, n'y sont peut-être pas (à vérifier). Les tests lisent ces numéros dans `donnees/drapeaux.txt`, la même source que le jeu.

### Dossier conseillé

```
tools/tests/
    outils.py              la classe Jeu : tout ce qui parle à PyBoy
    lancer.py              lance tous les tests, écrit le bilan, code de sortie 0 ou 1
    test_marche.py         le test actuel, converti (ticket T01)
    test_ecrans.py  test_dialogue.py  test_script.py  test_sauvegarde.py ...
    missions/              une mission = un fichier : la liste des touches
    fabrication/           les petits fichiers faux que les outils doivent refuser
    references/            images de référence (rangées dans git)
build/tests/               captures et images de différences (jamais dans git)
```

Un test = une fonction `test_...` qui utilise `assert` avec un message en français. Chaque test démarre sa propre cartouche : aucun test ne dépend d'un autre. Pas de dépendance nouvelle ; ce format reste compatible avec `pytest` si on l'adopte un jour.

### Fonctions utilitaires de `outils.py`

| Fonction | Rôle |
|---|---|
| `Jeu(sauvegarde=None)` | Lance la cartouche avec ses symboles. Sans argument : mémoire de sauvegarde vierge. |
| `lire(nom)`, `position()`, `etat()` | Lecture par nom. Nom inconnu : le test échoue en le disant. |
| `tenir(touche, images)`, `appuyer(touche)` | Touche tenue, ou appui bref. |
| `attendre_etat("DIALOGUE", max_images=600)` | Avance jusqu'à l'état voulu. Délai dépassé : échec, avec une capture. |
| `marcher_jusqu_au_blocage(direction)` | Tient la touche tant que la position change. |
| `drapeau("DR_...")` | Lit un bit du bloc des drapeaux. |
| `passer_dialogue(choix=())` | A jusqu'au retour en exploration ; répond aux choix dans l'ordre donné. |
| `photo(nom)`, `comparer(nom)` | Capture ; comparaison avec la référence. |
| `eteindre_et_rallumer()` | Arrête, garde la mémoire de sauvegarde, relance. |
| `jouer("missions/doudou_parfait.txt")` | Joue une liste de touches et d'attentes. |

La lecture par nom tient en quelques lignes :

```python
def adresse(self, nom):
    banque, adr = self.pb.symbol_lookup(nom)   # erreur claire si le nom n'existe pas
    return adr

def lire(self, nom):
    return self.pb.memory[self.adresse(nom)]
```

### Exemple : parler à un habitant et vérifier qu'un drapeau est posé

Les noms (`DR_HABITANT_SALUE`, les états) sont des exemples : ils existeront après les tickets T03 et T17.

```python
from outils import Jeu

def test_parler_pose_un_drapeau():
    jeu = Jeu()                                # cartouche, symboles, sauvegarde vierge
    jeu.attendre_etat("EXPLORATION")
    assert not jeu.drapeau("DR_HABITANT_SALUE"), "drapeau déjà posé au départ"
    jeu.tenir("down", 10)
    jeu.marcher_jusqu_au_blocage("left")       # le héros bute sur l'habitant
    jeu.appuyer("a")
    jeu.attendre_etat("DIALOGUE")              # échec net si la boîte ne s'ouvre pas
    jeu.comparer("habitant_boite_ouverte")
    jeu.passer_dialogue()
    assert jeu.etat() == "EXPLORATION", "le joueur n'a pas repris la main"
    assert jeu.drapeau("DR_HABITANT_SALUE"), "drapeau non posé après le dialogue"
    jeu.comparer("habitant_boite_fermee")      # le décor est intact
    jeu.fin()
```

---

## 4. Les cas limites à couvrir

Tout est testé dans l'émulateur, sauf mention « main ».

**Déplacement**
- Bords et coins d'un écran sans voisin : le héros s'arrête, la position ne passe pas de 0 à 255.
- Passage étroit (2 tuiles, et 1 tuile, que le code actuel permet) et coin d'obstacle : on passe, sans accroc ni blocage.
- Deux touches opposées : le héros ne bouge pas (essayé sur le code actuel : c'est le cas). Deux touches voisines : pas de diagonale après T11.
- B relâché contre un mur : jamais dans le mur à 2 pixels par image.
- Touches au hasard pendant 10 000 images par écran : jamais d'état inconnu, jamais coincé (proposition).

**Changement d'écran**
- Touche maintenue pendant le changement : un seul écran changé, pas d'aller-retour, arrivée sur une case libre. Pareil pour une porte.
- A ou Start pendant le fondu : ignorés.
- Dialogue déclenché sur la case d'arrivée : il s'ouvre après le fondu, pas pendant.
- Bord fermé : le message s'affiche une fois, pas à chaque image.

**Dialogue et carnet**
- A martelé pendant l'écriture : aucune boîte sautée, aucun choix validé par erreur. B pendant un choix : rien.
- Start au mauvais moment (dialogue, choix, fondu, fin de mission, sauvegarde) : le carnet ne s'ouvre pas.
- Carnet vide, puis plein (4 notes, 8 indices).

**Texte et prénom**
- Le texte le plus long : 3 lignes de 18 caractères, 4 boîtes d'affilée, dont une ligne avec un prénom de 8 lettres.
- Toute la police sur une planche, accents compris (capture, puis œil de l'auteur).
- Prénom vide : refusé. Une lettre : accepté. 8 lettres avec accents (« Éléonore ») : accepté, 9e lettre refusée, relu juste dans un dialogue et après rechargement.

**Sauvegarde**
- Première mise sous tension ou sauvegarde absente : mémoire pleine de `$00`, de `$FF`, puis de valeurs au hasard. Jamais de « Continuer », jamais de plantage.
- Sauvegarde corrompue : signature, version ou somme de contrôle fausse d'un seul bit : refusée. Une copie abîmée sur deux : l'autre est relue (si la décision 6 du doc 08 est confirmée).
- Extinction pendant l'écriture : au rallumage, l'ancienne partie ou la nouvelle, jamais un mélange.

**Affichage**
- Nombre maximal de personnages sur une ligne : 4 à la même hauteur, héros compris, puis 3 à hauteur d'un véhicule. Aucun ne disparaît (capture ; à confirmer sur le second émulateur).
- Personnage en ligne 11 ou 12, boîte ouverte : celui qui parle reste visible.
- Lancement en noir et blanc : message « Game Boy Color seulement » (jalon 9).

---

## 5. La grille de recette de l'auteur

À faire à chaque fin de jalon, sur téléphone, en 20 à 30 minutes. L'agent fournit la cartouche et la liste de ce qui est nouveau. Réponse par ligne : oui, non, ou une phrase.

**Jouabilité**
- [ ] J'ai joué le nouveau contenu du début à la fin sans aide.
- [ ] J'ai toujours su quoi faire ensuite. Sinon, le carnet me l'a dit.
- [ ] Le héros répond tout de suite. Je ne me coince nulle part.
- [ ] J'ai fait exprès de mal répondre une fois : la mission se termine quand même.
- [ ] J'ai éteint au milieu, puis repris : je retrouve ma partie.

**Lisibilité sur petit écran**
- [ ] Je lis chaque boîte sans plisser les yeux, accents compris.
- [ ] Je vois en une seconde où est le héros, où je peux marcher, à qui parler.
- [ ] Je reconnais chaque personnage sans lire son nom.
- [ ] Les sorties et les bords fermés se voient.

**Rythme**
- [ ] Le texte ne va ni trop vite ni trop lentement.
- [ ] Aucun trajet ne m'a paru long. Aucun dialogue ne m'a paru bavard.
- [ ] La mission dure entre 5 et 15 minutes.

**Français et ton**
- [ ] Aucune faute vue. Sinon : capture d'écran envoyée.
- [ ] Aucun mot coupé, aucune ligne qui déborde.
- [ ] Le ton est juste : réaliste, tout public, jamais moqueur.

**Son (à partir du jalon 3)**
- [ ] La musique ne se coupe pas quand je change d'écran. Aucun bruitage ne m'agace.

**Verdict** : jalon validé, ou liste des tickets à ouvrir. Sur le second émulateur, la même grille, plus les points du niveau 4.

---

## 6. La définition de « terminé » pour un ticket

Elle complète la règle 8 du document 08. L'agent copie cette liste dans sa demande de fusion et la remplit. Une case vide s'explique en une phrase.

```
## Terminé ?
- [ ] `make` réussit, sans avertissement.
- [ ] `make test` réussit : X tests, dont Y nouveaux. Aucun test retiré ni assoupli.
- [ ] Le ticket a son test, ou j'explique pourquoi il n'en a pas.
- [ ] Le nouveau test échoue bien si je retire le changement (je l'ai essayé).
- [ ] Taille des banques : banque 0 = ... octets sur 16 384 ; les autres : ...
- [ ] Capture(s) d'écran jointe(s). Images de référence modifiées : aucune / liste, avec avant et après.
- [ ] Ticket [M] : la maquette a été validée par l'auteur avant le code.
- [ ] Aucune adresse en dur dans les tests. Aucune limite contournée dans les outils.
- [ ] Documents mis à jour : liste, ou « aucun ».

## Vérifié
- ... (ce que j'ai lancé ou regardé moi-même, et comment)

## Non vérifié
- ... (ce que je n'ai pas pu vérifier, et pourquoi : second émulateur, son, vraie console...)

## Ajouté sans que ce soit demandé
- ... ou « rien »

## À essayer par l'auteur (2 minutes)
- ...
```

Règles pour l'agent :
- « Vérifié » veut dire lancé ou vu pendant cette séance. Une supposition va dans « Non vérifié ».
- Un test qui gêne ne se supprime pas et ne s'assouplit pas : on le signale et l'auteur décide.
- L'auteur seul fusionne.

---

## 7. Les tests de contenu

### Textes

- **Longueurs et caractères** : l'outil, à chaque fabrication (niveau 1). Il compte aussi le volume par mission ; plafond fixé après T23.
- **Orthographe et ponctuation** : l'auteur relit une « feuille de relecture » fabriquée par l'outil, mission par mission, boîte par boîte (proposition). Lisible sur téléphone.
- **Ton** : phrases courtes, pas de jargon non expliqué, vouvoiement constant, respect des habitants, aucune violence.
- **Noms et grades** : les mêmes partout, d'après la bible narrative. Contrôle à chaque fin de chapitre.
- **Relecture complète** à voix haute au jalon 9.

### Cohérence de l'enquête et des missions

- **Chaque indice est trouvable** : un test joue la mission et vérifie l'indice dans le carnet.
- **Chaque indice manqué est rattrapé** : un second test le rate exprès. Avant « Le tableau », les 8 indices sont là quel que soit le parcours.
- **Aucune mission ne bloque** : meilleur et pire parcours joués par les tests ; contrôle des scripts à la fabrication.
- **Reprise** : sauvegarder à chaque étape, recharger, finir. Rien de perdu, rien de donné deux fois.
- **Ouvertures** : pour chaque chapitre, bords ouverts et fermés conformes au level design (section 3).
- **« Le tableau »** : les 4 bonnes paires acceptées, une mauvaise refusée avec un conseil, les 3 suspects mènent à la fin.

### Réalisme des procédures

- L'outil dresse la liste de tous les « (à vérifier) » des documents et des fichiers de textes, par mission (proposition).
- Avant d'écrire un chapitre, l'auteur relit la liste de ses missions (doc 08).
- Une personne du métier relit une fiche courte par mission : ce que fait le joueur, dans quel ordre, ce que disent les gendarmes. Elle répond : juste, à corriger, ou à retirer.
- Aucun insigne, logo, formulaire réel ni montant d'amende : contrôle visuel de l'auteur à chaque maquette.
- Au jalon 9 : plus aucun « (à vérifier) » dans les textes du jeu.

---

## 8. Ce qu'on ne teste pas, et pourquoi

| On ne teste pas | Pourquoi |
|---|---|
| Le plaisir de jeu et la qualité des musiques, par une machine | Seul un humain peut en juger : section 5. Le test vérifie seulement que le moteur de son joue et rend les voies. |
| Toutes les combinaisons de choix | Trop nombreuses. On joue les deux extrêmes de chaque mission, et chaque branche au moins une fois. |
| La durée exacte de chaque instruction | PyBoy n'est pas fait pour ça. Le second émulateur sert de garde-fou. |
| Tous les modèles de console et tous les émulateurs | Un émulateur de test, un second plus fidèle, une vraie console si décidé. |
| Ce qui est hors périmètre (doc 02, section 7) | Câble link, autres langues, plusieurs sauvegardes : rien à tester. |
| Les scripts d'un seul usage | Ils se relisent. Les trois modules de fabrication, eux, sont testés. |
| L'usure de la pile sur des années | Impossible à essayer. Parade : somme de contrôle et deux copies. |

---

## Sources

- PyBoy, documentation (page d'accueil, version 2.9.0) - https://docs.pyboy.dk/ : lancement, `tick`, `button`, lecture de la mémoire, capture. Lue en partie.
- PyBoy 2.9.0 installé dans l'environnement de travail : textes d'aide de `symbol_lookup`, `save_state`, `stop` et de la mémoire avec banque. Courts essais faits sur une copie de la cartouche actuelle (colonne « État » de la section 3).
- Documents 02, 04, 05, 06, 07 et 08 du projet, pour toutes les limites citées.

Non confirmé dans ce document : options d'avertissement de `rgbasm`, contenu exact du fichier `.sym` de `rgblink` (constantes), fidélité comparée des émulateurs, mode noir et blanc de PyBoy, limite de 10 objets par ligne dans PyBoy, images identiques d'une version de PyBoy à l'autre.
