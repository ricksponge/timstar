# 07 - Document technique

Jeu Game Boy Color « Brigade » (titre de travail). Document de pré-production.
Il dit comment le moteur sera construit, à partir du code actuel (un écran, 32 Ko).
« (à vérifier) » : fait matériel connu mais non relu dans la documentation pour ce document.
Les faits sans cette marque ont été relus (sources en fin de document) ou viennent du code actuel, qui tourne.

---

## 1. La console en une page

| Élément | Ce qu'il faut savoir |
|---|---|
| Processeur | 8 bits, proche du Z80, environ 4 MHz (à vérifier). Pas de multiplication, pas de division. |
| Image | 160×144 pixels. 154 lignes par image, dont 10 hors écran : c'est la « fin d'image » (VBlank). Environ 59,7 images par seconde. |
| ROM | `$0000-$3FFF` : banque 0, toujours visible. `$4000-$7FFF` : une banque au choix, de 16 Ko. |
| RAM de travail | `$C000-$DFFF`. Sur Game Boy Color : 32 Ko en 8 banques de 4 Ko (à vérifier). Une seule banque nous suffit. |
| Mémoire rapide (HRAM) | `$FF80-$FFFE`, 127 octets. Le code actuel y range ses variables. |
| Mémoire de sauvegarde | `$A000-$BFFF`, dans la cartouche, gardée par la pile. |
| Mémoire vidéo (VRAM) | `$8000-$9FFF`, en deux banques choisies par `rVBK` (`$FF4F`). Banque 0 : dessins des tuiles et carte. Banque 1 : 384 tuiles de plus, et les attributs de chaque case (à vérifier pour le détail). |
| Tuile | Carré de 8×8 pixels, 4 couleurs, 16 octets. 384 tuiles par banque vidéo (à vérifier). |
| Carte de fond | Grille de 32×32 cases en `$9800`. L'écran en montre 20×18. Chaque case : un numéro de tuile (banque 0) et un attribut (banque 1) : palette, banque de la tuile, miroir, priorité. |
| Fenêtre | Seconde grille (en `$9C00`, à vérifier) posée par-dessus le fond, à partir d'une position `WX`, `WY`, jusqu'au bas de l'écran. Pas de transparence. Idéale pour la boîte de dialogue. |
| Personnages (OAM) | Table de 40 objets de 4 octets en `$FE00` : Y, X, tuile, attributs. 10 objets au plus par ligne d'écran (à vérifier). Un personnage 16×16 = 4 objets. Donc 10 personnages au plus, 5 côte à côte. |
| Palettes | 8 palettes de fond et 8 palettes d'objets, 4 couleurs chacune (3 visibles pour les objets, la couleur 0 est transparente). Couleur sur 15 bits. Écriture par `rBCPS/rBCPD` et `rOCPS/rOCPD`, comme dans le code actuel. |
| Interruptions | Fin d'image en `$0040` (utilisée aujourd'hui). Aussi : état de l'écran, minuteur, série, manette (à vérifier pour les adresses). |
| Manette | Registre `$FF00`. On choisit un groupe (croix ou boutons), puis on lit 4 bits, 0 = enfoncé. Le code actuel ne lit que la croix. |

**La règle qui commande tout.** L'écran se dessine ligne par ligne. Chaque ligne passe par trois temps : recherche des objets (mode 2), dessin (mode 3), pause (mode 0). Pendant le dessin, le programme ne peut lire ni écrire la mémoire vidéo, la table des personnages ou les palettes. La fin d'image (mode 1) dure 10 lignes, soit 1 140 cycles machine : c'est le seul moment long et sûr pour toucher à l'affichage.

---

## 2. L'organisation de la cartouche

### De 32 Ko à MBC5

Aujourd'hui : ROM seule, tout en banque 0. Demain : une puce MBC5 dans la cartouche. Elle sait changer de banque de ROM et brancher la mémoire de sauvegarde. Le programme lui parle en écrivant dans la zone de la ROM :

| Écriture en | Effet |
|---|---|
| `$0000-$1FFF` | `$0A` : ouvre la mémoire de sauvegarde. `$00` : la ferme. |
| `$2000-$2FFF` | Numéro de la banque de ROM visible en `$4000-$7FFF` (8 bits). |
| `$3000-$3FFF` | 9e bit du numéro (inutile sous 4 Mo). |
| `$4000-$5FFF` | Banque de la mémoire de sauvegarde (inutile avec 8 Ko). |

La MBC5 accepte jusqu'à 8 Mo de ROM. Nous visons 512 Ko (32 banques), avec 1 Mo en réserve.

### Qui va dans quelle banque

Règle : du code placé en banque N ne peut pas lire des données en banque M. Les deux occupent les mêmes adresses. Donc le code qui lit les données vit en banque 0.

| Banque | Contenu |
|---|---|
| 0 (16 Ko, toujours là) | Démarrage, interruptions, changement de banque, « appel lointain », copies, lecture des touches, chargeur d'écran, afficheur de texte, interpréteur de scripts, point d'entrée du son. |
| 1 | Code moins pressé : titre, carnet, sauvegarde, fin de mission, voyage rapide. |
| 2 | Moteur de son et musiques (voir le document audio). |
| 3 à 5 | Jeux de tuiles par zone, personnages, police, palettes. |
| 6 à 8 | Écrans (cartes, sorties, personnages, déclencheurs). |
| 9 à 10 | Scripts de mission. |
| 11 et plus | Textes, rangés par chapitre. |

**État réel (T23, 17 novembre 2026).** Banque 3 : police et tuiles des personnages. Banque 4 : tuiles des zones (une zone entière par banque ; la banque 5 est prévue pour la suite). Les blocs, les poses et les palettes restent en banque 0 parce que le code les relit en permanence. Voir `docs/10-mesures-jalon-1.md`.

Trois outils à écrire en banque 0 :
- `hBanque` : un octet en mémoire rapide qui garde le numéro de la banque visible.
- `ChangerBanque` : écrit le numéro dans `hBanque` puis en `$2000`.
- `AppelLointain` : change de banque, appelle, puis remet la banque d'avant.

Une interruption qui change de banque doit remettre `hBanque` en sortant.

### Mémoire de sauvegarde

8 Ko, une seule banque. On l'ouvre juste avant de lire ou d'écrire, on la referme juste après. Une écriture pendant une coupure de courant peut tout abîmer : voir la section 4.6.

### En-tête

L'en-tête (`$0100-$014F`) est rempli par `rgbfix`. Valeurs visées :

| Champ | Valeur |
|---|---|
| Titre (`$0134`) | `BRIGADE`. 15 caractères au plus pour une cartouche couleur. |
| Couleur (`$0143`) | `$C0` : Game Boy Color seulement (option `-C`, déjà utilisée). |
| Type (`$0147`) | `$1B` : MBC5 + mémoire + pile. |
| Taille ROM (`$0148`) | `$04` = 512 Ko, `$05` = 1 Mo. Rempli par l'option `-p`. |
| Taille mémoire (`$0149`) | `$02` = 8 Ko. |
| Contrôles (`$014D-$014F`) | Calculés par l'option `-v`. Si le premier est faux, la console refuse de démarrer. |

Le jeu doit afficher un écran « Game Boy Color seulement » si on le lance sur un modèle noir et blanc (à faire : le code actuel ne le teste pas).

---

## 3. L'architecture du programme

### La boucle principale

Une image = un tour de boucle. C'est déjà le principe du code actuel (`halt`, puis test de `hVBlank`).

```
Boucle:
    halt                    ; dormir jusqu'à la fin d'image
    (si hVBlank = 0, recommencer)
    call LireTouches        ; croix + boutons, et « vient d'être appuyée »
    call EtatCourant        ; saut par table selon hEtat
    call PreparerPersonnages; remplit la copie de la table en RAM
    jr Boucle
```

### Les états

Un octet `hEtat` et une table d'adresses. Un seul état actif à la fois.

| État | Ce qu'il fait | Sorties possibles |
|---|---|---|
| TITRE | Écran titre, nouvelle partie ou continuer, choix du héros et du prénom. | EXPLORATION |
| EXPLORATION | Marche, collisions, personnages, déclencheurs, touche A. | DIALOGUE, CARNET, TRANSITION |
| DIALOGUE | Fait avancer le script en cours : texte, choix, attentes. La marche est bloquée. | EXPLORATION, FIN_MISSION, TRANSITION |
| CARNET | Start : missions, indices, carte. Le jeu est en pause. | EXPLORATION |
| TRANSITION | Fondu, chargement du nouvel écran, fondu inverse. | L'état d'avant |
| FIN_MISSION | Bilan, appréciation, sauvegarde. | EXPLORATION |

### Pendant la fin d'image, et le reste du temps

| Dans l'interruption de fin d'image (court, toujours le même ordre) | Dans la boucle (le reste de l'image) |
|---|---|
| 1. Copier la table des personnages (160 cycles). | Lire les touches. |
| 2. Vider la « file d'écritures vidéo » : au plus 32 cases par image. | Logique de l'état. |
| 3. Envoyer les palettes si un drapeau le demande. | Script et texte : ils *demandent* des écritures, ils ne les font pas. |
| 4. Régler la fenêtre (`WX`, `WY`, marche/arrêt). | Calcul des positions des personnages. |
| 5. Appeler le son, puis lever `hVBlank`. | |

Le reste du programme ne touche jamais à la mémoire vidéo quand l'écran est allumé. Il écrit dans la file. Si un tour de boucle est trop long, l'image reste propre : le jeu ralentit, il ne se brouille pas.

### La copie de la table des personnages

Le code actuel écrit directement en `$FE00`. Cela marche parce qu'il le fait tout de suite après la fin d'image. Ce n'est plus sûr dès que la boucle grossit.

Méthode habituelle : on prépare une copie de 160 octets en RAM (`$C000`). À la fin d'image, on écrit `$C0` dans le registre `$FF46`. La console recopie alors les 160 octets toute seule, en 160 cycles. Pendant ce temps, le processeur doit attendre dans la mémoire rapide. On y recopie donc au démarrage une routine d'une dizaine d'octets :

```
CopieOAM:               ; recopiée en HRAM au démarrage
    ld a, HIGH(wOAM)
    ldh [$FF46], a
    ld a, 40
.attendre
    dec a
    jr nz, .attendre    ; 40 tours × 4 cycles = 160 cycles
    ret
```

---

## 4. Les formats de données

Tout est écrit dans des fichiers lisibles (texte, grilles). L'outil Python les change en assembleur. Personne ne tape ces octets à la main.

### 4.1 Jeu de tuiles par zone

Une zone (bourg, lac, forêt, intérieurs...) a un jeu de tuiles. Il contient :
- les dessins : 192 tuiles au plus, chargées en mémoire vidéo à l'entrée dans la zone ;
- une table de « blocs » : 256 blocs au plus, 3 octets chacun.

```
Blocs_Bourg:
    ;  tuile, attribut,        type
    db $12,  PAL_HERBE,       LIBRE
    db $2A,  PAL_MUR,         SOLIDE
    db $31,  PAL_BOIS,        PORTE
    db $40,  PAL_EAU,         EAU
```

Un bloc = une tuile + sa palette + ce qu'on peut y faire. Une case d'écran ne coûte ainsi qu'un octet. Les attributs et les collisions ne sont pas stockés par écran : on les déduit du bloc.

### 4.2 Écran

```
Ecran_Bourg_03:
    db ZONE_BOURG, MUS_BOURG
    db E_BOURG_01, E_BOURG_04, E_AUCUN, E_BOURG_02  ; voisins nord, est, sud, ouest
    dw .portes, .persos, .declencheurs
    ; 360 octets : 18 lignes de 20 numéros de bloc
    db 0,0,0,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0
    ...
.portes         ; case, écran d'arrivée, case d'arrivée
    db 9, 8,  E_BOULANGERIE, 10, 16
    db FIN
.persos         ; qui, case, regard, attitude, drapeau de présence, script
    db P_GIRARD, 12, 9, BAS, IMMOBILE, DR_TOUJOURS
    dw Script_Girard
    db FIN
.declencheurs   ; zone (case, largeur, hauteur), mode, drapeau, script
    db 4, 10, 2, 1, EN_MARCHANT, DR_CH1_PORTE_VUE
    dw Script_TraceDeSemelle
    db FIN
```

- Voisins : sortir par un bord charge l'écran voisin, le héros réapparaît au bord opposé. `E_AUCUN` = bord fermé.
- Portes : pour les intérieurs et les passages.
- Personnages : le « drapeau de présence » permet d'afficher quelqu'un seulement à certains moments de l'histoire.
- Déclencheurs : en marchant dessus, ou avec A (panneau, trace, objet).
- Au chargement, on construit en RAM une grille de 360 types. Les collisions y sont lues. La routine actuelle `CaseSolide` reste valable, avec 20 cases par ligne au lieu de 32.
- Un écran pèse environ 420 octets. Pas de compression au départ.

### 4.3 Texte et dialogues

Un octet par caractère. La police est à largeur fixe : un caractère = une tuile.

| Codes | Sens |
|---|---|
| `$00` | Fin du texte. |
| `$01` | Ligne suivante. |
| `$02` | Attendre A, puis vider la boîte. |
| `$03` | Prénom du héros (8 caractères au plus). |
| `$04` | Mot selon le héros choisi : deux variantes suivent (« monsieur » / « madame »). |
| `$05 n` | Pause de n images. |
| `$20-$7E` | Lettres, chiffres, ponctuation (comme en ASCII). |
| `$80-$9F` | `é è ê ë à â ç ù û î ï ô œ É È À Ç « » ’ …` et quelques signes. |

Fichier source, écrit par l'auteur :

```
[FOURNIER_PORTE] FOURNIER
On a forcé ma
porte de derrière.
---
Je n'ai touché
à rien, <M>.
```

L'outil vérifie : 18 caractères par ligne, 3 lignes par boîte, caractères connus, nom du héros compté pour 8. Il refuse de fabriquer la cartouche si une ligne dépasse. Le nom de celui qui parle est rangé à part (un octet).

Un choix n'est pas dans le texte : c'est une commande de script (4.4). Ses réponses sont des textes courts de 16 caractères.

### 4.4 Scripts de mission

Un petit langage. Chaque commande = un octet, suivi de ses paramètres. Un interpréteur en banque 0 lit une commande, l'exécute, passe à la suivante. Certaines commandes « rendent la main » jusqu'à l'image suivante (texte en cours, attente).

| Famille | Commandes |
|---|---|
| Parler | `dire texte`, `choix texte, étiquette1, étiquette2 [, étiquette3]` |
| Mémoire | `pose drapeau`, `ote drapeau`, `si drapeau, étiquette`, `si_non drapeau, étiquette`, `saut étiquette` |
| Mission | `etape mission, n`, `indice n`, `points n`, `fin_mission mission` |
| Scène | `attendre n`, `marcher perso, direction, cases`, `tourner perso, direction`, `montrer perso`, `cacher perso` |
| Monde | `aller écran, case`, `moment jour/nuit`, `saison n`, `musique n`, `son n`, `sauver` |
| Fin | `fin` |

```
Script_Lea:
    si DR_DOUDOU_RENDU, .merci
    dire TXT_LEA_PLEURE
    choix TXT_CHOIX_LEA, .rassurer, .questionner
.rassurer
    points 1
    dire TXT_LEA_RASSUREE
.questionner
    dire TXT_LEA_OU
    pose DR_LEA_INTERROGEE
    etape M_DOUDOU, 2
    fin
.merci
    dire TXT_LEA_MERCI
    fin
```

Ces mots sont des macros RGBDS : l'assembleur les change en octets. L'appréciation à trois niveaux se calcule à `fin_mission`, à partir des `points` gagnés.

### 4.5 Drapeaux d'avancement

Un drapeau = un bit. 512 drapeaux = 64 octets en RAM. Chaque drapeau a un nom, déclaré dans un seul fichier (`DR_CH1_PORTE_VUE`...). Trois routines : poser, ôter, tester. Les 8 indices de l'enquête et l'étape de chaque mission sont rangés à côté, à part. Tout le bloc part tel quel dans la sauvegarde.

### 4.6 Sauvegarde

Un emplacement visible pour le joueur. Environ 128 octets :

| Contenu | Octets |
|---|---|
| Signature `BRIG` + numéro de version du format | 5 |
| Prénom (8), dessin du héros (1) | 9 |
| Chapitre, mission en cours, saison, moment | 4 |
| Écran, position, regard | 4 |
| Étape des 25 missions | 25 |
| Appréciations (2 bits par mission) | 7 |
| Indices trouvés | 1 |
| Drapeaux | 64 |
| Temps de jeu | 4 |
| Somme de contrôle (16 bits) | 2 |

Somme de contrôle : addition de tous les octets, sur 16 bits. À la lecture, on recalcule. Si le résultat diffère, la sauvegarde est refusée.

Proposition : écrire deux copies, l'une après l'autre. Si la pile lâche ou si on éteint pendant l'écriture, l'autre copie reste bonne. Le joueur ne voit toujours qu'un emplacement.

---

## 5. L'affichage du texte

**Choix proposé : la couche « fenêtre ».**

Le décor reste intact sous la boîte : rien à sauver ni à remettre. Ouvrir ou fermer la boîte, c'est changer un registre. Avec des tuiles de fond, il faudrait réécrire 100 cases à chaque fois. La fenêtre descend toujours jusqu'au bas de l'écran : cela convient à une boîte placée en bas.

**Mise en page.** Boîte de 20×5 cases, lignes 13 à 17 de l'écran (`WY` = 104). Ligne du haut : cadre et nom de celui qui parle. Trois lignes de 18 caractères. Ligne du bas : cadre et petite flèche « suite ». Le choix s'affiche dans la même boîte, avec un curseur.

**Police.** Environ 110 signes. Elle est chargée une fois dans la banque 1 de la mémoire vidéo et y reste. Les jeux de tuiles des zones gardent toute la banque 0.

**Lettre par lettre.** Une lettre = une case à écrire. L'afficheur pose une demande dans la file d'écritures à chaque image (ou toutes les 2 images). A enfoncé : toute la boîte d'un coup, soit 54 cases réparties sur 2 images.

**Personnages et boîte.** Les objets passent devant la fenêtre. Un personnage en bas d'écran cacherait le texte. Parade : donner aux cases de la boîte l'attribut « fond prioritaire » (à vérifier), ou cacher les personnages situés sous la ligne 104.

**Contraintes de temps.**
- Fin d'image : 1 140 cycles. La copie des personnages en prend 160. Restent moins de 1 000 cycles, soit une centaine d'octets écrits. D'où la limite de 32 cases par image.
- Changer d'écran demande d'écrire 720 octets de carte, et jusqu'à 3 Ko de tuiles en changeant de zone. Impossible en une fin d'image. Méthode proposée : fondu vers le blanc par les palettes, écran éteint, copie complète, écran rallumé, fondu inverse.
- On n'éteint l'écran que pendant la fin d'image, comme le fait déjà le code actuel (l'éteindre ailleurs abîmerait une vraie console, à vérifier).
- Écran éteint, il n'y a plus d'interruption de fin d'image : la musique peut hoqueter. À traiter avec le document audio (minuteur, ou appel du son pendant la copie).

---

## 6. La chaîne de fabrication

### Dossiers proposés

```
src/        main.asm, materiel.inc, puis un fichier par module
            (banques, video, touches, ecran, perso, texte, script, carnet, sauvegarde)
donnees/    tuiles/ (un dessin par zone)   ecrans/ (une grille par écran)
            persos/ (un dessin par personnage)   textes/ (un fichier par mission)
            scripts/ (un fichier .asm par mission)   drapeaux.txt
tools/      fabrique.py (dessins, cartes, textes vers assembleur), tests/
build/      tout ce qui est fabriqué (jamais rangé dans git)
docs/       les documents de conception
```

### L'outil Python

Aujourd'hui, `dessins.py` dessine un écran entier puis le découpe. Chaque écran produirait donc ses propres tuiles. Cela ne tient pas pour 80 écrans : la mémoire vidéo n'a que 384 tuiles par banque. Il faut inverser : on dessine un jeu de tuiles par zone, puis on compose les écrans avec ces tuiles.

Évolution en trois modules, en gardant ce qui marche (découpe, rangement des couleurs en palettes, conversion en couleurs 15 bits) :
1. **Dessins** : jeu de tuiles et personnages, depuis des images PNG ou depuis du Python comme aujourd'hui. Il signale une tuile à plus de 4 couleurs.
2. **Cartes** : grille de l'écran, portes, personnages, déclencheurs, vers le format 4.2. Il vérifie que les voisins se répondent (si A a B à l'est, B a A à l'ouest).
3. **Textes** : fichiers `.txt` vers octets, avec les contrôles de 4.3. Il sort aussi le nombre de caractères par chapitre, pour suivre le budget.

Chaque module écrit un fichier `.inc` dans `build/`, avec sa banque.

### Makefile

- Une règle par type de donnée : on ne refabrique que ce qui a changé.
- `rgbasm` pour chaque module, `rgblink` range les sections dans les banques et produit les fichiers `.map` et `.sym`.
- `rgbfix -v -p 0xFF -C -t BRIGADE -m MBC5+RAM+BATTERY -r 2` (nom exact du type à confirmer avec `rgbfix -m help`).
- `make test` lance les tests. `make` échoue si une banque déborde : c'est l'alarme du budget mémoire.

### Tests automatiques

Le test actuel lit la position du héros à des adresses écrites en dur (`$FF81`, `$FF82`). Elles bougeront. Le test doit lire le fichier `.sym` et chercher les variables par leur nom.

Tests à ajouter, un par brique : changement d'écran, porte, dialogue et choix, drapeau posé par un script, sauvegarde relue, sauvegarde abîmée refusée. Plus tard : une mission entière jouée par une liste de touches.

### Second émulateur

PyBoy est pratique pour les tests, mais il ne reproduit pas les interdictions d'accès à la mémoire vidéo. Une erreur de ce genre y passe sans bruit et casse sur une vraie console. Avant chaque étape validée : essai à la main sur un émulateur réputé plus fidèle, par exemple SameBoy, ou un émulateur avec débogueur qui signale ces accès (BGB, Emulicious) (réputation à vérifier). Une vraie console avec une cartouche réinscriptible reste le juge final.

---

## 7. Le budget mémoire estimé

Estimations larges, à corriger après le chapitre 1. **Corrigées le 17 novembre 2026 (T23) : voir la fin de cette section et `docs/10-mesures-jalon-1.md`.**

**ROM**

| Contenu | Hypothèse | Taille |
|---|---|---|
| Code moteur | Banques 0 et 1 | 28 Ko |
| Son | Moteur + musiques + bruitages (voir document audio) | 32 Ko |
| Jeux de tuiles | 8 zones × (192 tuiles + table de blocs) | 32 Ko |
| Personnages | 30 personnages × 32 tuiles | 16 Ko |
| Police, titre, carnet, carte | | 10 Ko |
| Palettes | 8 zones × 4 saisons × jour, soir, nuit | 12 Ko |
| Écrans | 85 écrans × 420 octets | 36 Ko |
| Scripts | 25 missions + habitants | 30 Ko |
| Textes | 5 heures de jeu, sans compression | 130 Ko |
| **Total** | | **environ 330 Ko** |

Cela tient dans 512 Ko avec un tiers de marge. Le texte est le poste le plus incertain. S'il double, on passe à 1 Mo : aucun changement de code.

**RAM**

Copie de la table des personnages (160 o), grille des types de l'écran (360 o), personnages de l'écran (160 o), drapeaux et missions (100 o), file d'écritures et tampon de texte (200 o), états divers (100 o), son (300 o), pile (256 o). **Total : environ 1,7 Ko sur 8 Ko.**

Mémoire rapide : état, touches, banque, drapeau de fin d'image, routine de copie. Environ 40 octets sur 127.

**Mémoire de sauvegarde** : 2 copies de 128 octets = 256 octets sur 8 Ko.

**Mesure du jalon 1 (T23, 17 novembre 2026)** : ce que dit le fichier `.map` après le jalon 1. Détail et méthode dans `docs/10-mesures-jalon-1.md`.

| Ligne | Estimé ci-dessus | Mesuré | Verdict |
|---|---|---|---|
| Un écran | 420 octets | 401 | juste |
| Textes par mission | 5,2 Ko (130 Ko / 25) | 4,0 Ko (une mission : « Le doudou perdu ») | un peu large ; le texte pèse 1,3 octet par caractère, pas 1 |
| Scripts par mission | 1,2 Ko | 0,36 Ko | 3 fois trop large |
| Jeu de tuiles d'une zone | 4 Ko | 2,3 Ko (bourg), 1,4 Ko (intérieur) | trop large |
| Un personnage | 533 octets | environ 170 | 3 fois trop large |
| Code du moteur | 28 Ko | 8,1 Ko après 22 tickets, environ 400 octets par ticket | non comparable : moteur inachevé |
| Mémoire vive (sans le son) | 1,4 Ko | 2,4 Ko | **trop bas** de 70 % |
| Mémoire rapide | environ 40 octets | 29 | juste |
| Sauvegarde, une copie | 128 octets | 51 | large |
| Total ROM utilisé | environ 330 Ko pour le jeu fini | 27,5 Ko, dont la banque 0 : 9,5 Ko sur 16 Ko | |

**Le vrai risque était la banque 0** : les dessins y étaient rangés, et elle est tombée à 52 octets libres. Corrigé par T23 (6 910 octets libres), avec une alarme à 2 048 octets (`tools/tests/test_budget.py`). Prochain mur : environ 12 tickets de moteur.

---

## 8. Risques et ordre de construction

### Risques techniques

| Risque | Parade |
|---|---|
| La banque 0 déborde (16 Ko pour tout le cœur). | N'y garder que le code qui lit des données. Le reste en banque 1. Suivre la taille dans le fichier `.map`. |
| Écritures vidéo hors de la fin d'image. Invisible dans PyBoy. | Une seule porte d'entrée : la file d'écritures. Essais sur le second émulateur. |
| Volume de texte mal estimé. | Compteur dans l'outil. Mesure réelle à la fin du chapitre 1. Compression seulement si besoin. |
| Accents illisibles en 8×8. | Minuscules basses, accent dans les 2 lignes du haut. À valider avec la direction artistique avant d'écrire les textes. |
| Trop de tuiles ou de couleurs dans une zone. | L'outil compte et refuse. Limite : 192 tuiles et 8 palettes par zone. |
| Sauvegarde abîmée. | Somme de contrôle, deux copies, mémoire ouverte le moins longtemps possible. |
| Coupure de la musique aux changements d'écran. | Voir section 5. À régler dès l'étape 4, pas à la fin. |

### Ordre de construction conseillé

Chaque étape laisse un jeu qui tourne et un test qui passe.

1. **Passer en MBC5.** Banques, `AppelLointain`, en-tête, test qui lit le fichier `.sym`. Le jeu ne change pas à l'écran.
2. **Boucle solide.** Interruption complète, copie des personnages par la routine en mémoire rapide, file d'écritures, lecture de toutes les touches.
3. **Écran en données.** Jeu de tuiles par zone, format d'écran, chargeur. Module « cartes » de l'outil. L'écran actuel est refait dans ce format.
4. **Changer d'écran.** Bords, portes, fondu. Trois écrans reliés et un intérieur.
5. **Personnages.** Marche animée dans 4 directions, marche rapide avec B, habitants lus dans les données, collisions avec eux, « parler » avec A.
6. **Texte.** Police avec accents, boîte dans la fenêtre, lettre par lettre. Module « textes » de l'outil.
7. **Scripts.** Interpréteur, drapeaux, choix. Un habitant qui change de réplique selon un drapeau.
8. **Carnet et missions.** Start, étapes, indices, fin de mission avec appréciation.
9. **Sauvegarde.** Écriture, relecture, refus si abîmée. Écran titre avec « Continuer ».
10. **Ambiance.** Palettes jour, nuit, saisons, voyage rapide, puis branchement du son.

Ensuite : la mission « Le doudou perdu » jouable en entier. C'est le moment de mesurer la taille réelle du texte, des écrans et du code, et de corriger le budget.

---

## 9. Questions ouvertes pour l'auteur

1. **Comment dessiner les cartes ?** Grilles en texte dans un fichier, éditeur de cartes gratuit (Tiled), ou Python comme aujourd'hui ? Cela décide du module « cartes ».
2. **Comment dessiner les tuiles et les personnages ?** Images PNG faites dans un logiciel de dessin, ou description en Python comme aujourd'hui ?
3. **Vraie console ?** Si oui, il faut une cartouche réinscriptible et des essais réguliers dessus. Si l'émulateur suffit, on gagne du temps mais on garde le risque.
4. **Deux copies de la sauvegarde** (section 4.6) : d'accord ?
5. **Mot selon le héros** (« monsieur » / « madame », code `$04`) : les habitants s'adressent-ils au héros de façon différente selon le dessin choisi ? Sinon, on écrit des textes neutres et on retire ce code.
6. **Prénom du héros** : saisi lettre par lettre sur un petit clavier à l'écran (à programmer), ou choisi dans une liste ?
7. **Vitesse du texte** : réglable par le joueur, ou fixe avec A pour tout afficher ?
8. **Nom du fichier de la cartouche** : garder `gendarme.gbc` ou passer à `brigade.gbc` ?
9. **Compression du texte** : on attend la mesure du chapitre 1 avant de décider. D'accord ?
10. **Écran pour les modèles noir et blanc** : un simple message « Game Boy Color seulement » suffit-il ?

---

## Sources

Relues pour ce document, reformulées :

- Pan Docs, « MBC5 » - https://gbdev.io/pandocs/MBC5.html
- Pan Docs, « The Cartridge Header » - https://gbdev.io/pandocs/The_Cartridge_Header.html
- Pan Docs, « Rendering » - https://gbdev.io/pandocs/Rendering.html
- Pan Docs, « OAM DMA Transfer » - https://gbdev.io/pandocs/OAM_DMA_Transfer.html
- RGBDS, manuel de `rgbfix` - https://rgbds.gbdev.io/docs/master/rgbfix.1

Non relues cette fois, à consulter pour lever les « (à vérifier) » : pages Pan Docs sur la mémoire vidéo et ses attributs, la fenêtre, la table des objets, les palettes couleur, les interruptions, la manette ; manuel de `rgbasm` (tables de caractères, macros, banques).

---

## 10. Mesures du jalon 2 (T59, 18 novembre 2026)

Ce que dit le fichier `.map` et le code après les 39 tickets du jalon 2 (commit `930535e`, après T42). Détail, méthode, projection pour le
15 décembre et corrections du plan : `docs/v2/09-mesures-jalon-2.md` et la section 8 de `docs/v2/08-plan-jalon-2.md`.

| Quoi | Mesuré | Fin du jalon 1 |
|---|---:|---:|
| ROM utilisée | 63 464 octets sur 1 048 576 (6 %) | 27 516 sur 524 288 |
| Banque 0 libre | **3 836** (seuil d'alarme 2 048, donc 1 788 de marge) | 6 910 |
| Code en banque 0 par ticket du jalon 2 | environ 175 octets (112 au milieu) | environ 400 |
| Mémoire de travail | 3 581 sur 4 096 (**515 libres**) ; `$D000-$DFFF` jamais utilisée | 2 398 |
| Mémoire rapide | 37 sur 127 | 29 |
| Sauvegarde | 744 octets par copie, 1 488 pour deux, 22 % des 8 Ko | 51 par copie |
| Mémoire vidéo, banque 1 | **256 tuiles sur 256** (police 160, titre 36, collection 60) ; 4 cases libres dans la police | non mesuré |
| Tests | **505**, 0 échec, **151 s** | 343, environ 2 min |
| Tickets du jalon 2 | 39 fusionnés pour 34 prévus (+15 %) | 24 pour 22 (+9 %) |
| Lignes `PROVISOIRE` | 55 dans 16 fichiers | |

**Ce que les mesures changent pour la construction.** La place totale ne menace pas décembre (environ 27 % de 1 Mo projetés). Trois limites sont écrites dans les outils :
la table des textes en banque 0 (3 octets par texte), le plafond de 25 numéros de mission, les banques fixes de textes, de titres de mission et de scripts. Elles sont à lever
avant d'écrire plus de deux missions : la liste des tickets est au 8.3 du plan du jalon 2. Le seuil d'alarme de la banque 0 (2 048 octets) reste le bon.
