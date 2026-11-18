# La recette d'un épisode

Écrite pendant T77 (« La visite », épisode 1 de Timothée, 18 novembre 2026), le premier épisode complet du jeu. **Le modèle à copier** :
`donnees/missions/visite.txt`, `donnees/textes/visite.txt`, `src/scripts_visite.asm`, `tools/tests/test_visite.py`.
Tout ce qui suit a été mesuré en le faisant. Ce qui est supposé est marqué « supposé ».

Durée réelle de T77 (un agent) : le contenu et les scripts ont pris l'essentiel ; les tests, une heure. Compter la même chose par épisode
de deux missions.

## 0. Avant d'écrire une ligne

1. **Demander ses numéros.** Un épisode prend : **le numéro de ses missions** (0 à 39, une seule table pour les quatre aventures : T77 a pris 10 et 11,
   T78 doit en prendre d'autres : `tools/missions.py` refuse un numéro pris), **ses drapeaux** (la fin de `donnees/drapeaux.txt`), **son rang d'épisode**
   (déjà posé dans `donnees/episodes/aventures.txt`, 14 épisodes y sont déclarés) et, s'il ajoute une commande de script ou une banque, ce que le
   skill `chantier-parallele` dit. Deux épisodes écrits en même temps ne choisissent jamais « le suivant libre ».
2. **Lire le document de l'aventure** (`docs/v2/20` à `23`) : la ligne de l'épisode (missions, lieux, ce que le joueur apprend) et sa ligne « Fins ».
3. **Faire la correspondance des écrans.** Les documents disent `COL-01`, `A0H`, `SELF` ; les données disent `MOU-05`, `MOU-08`, `MOU-11`.
   La table de T77 est en tête de `src/scripts_visite.asm`. **Un écran qui n'existe pas ne s'invente pas dans un épisode** : on le dit à la session
   principale (il manque, pour l'élève, l'infirmerie, le CDI, les toilettes, le préau ; T77 les a mis « sur le plan »).
4. **Lister ce que l'épisode ne peut pas faire avec le moteur d'aujourd'hui** (section 8) avant de promettre quoi que ce soit.

## 1. Les fichiers, dans l'ordre

| # | Fichier | Ce qu'on y met | Qui le lit |
|---|---|---|---|
| 1 | `donnees/drapeaux.txt` (à la FIN) | `@propre eleve` (ou `gendarme`, `educatrice`, `rouxy`), puis une ligne par drapeau, **une plage par mission**, puis `@commun` | `tools/drapeaux.py` fabrique `DR_<NOM>` |
| 2 | `donnees/missions/<episode>.txt` | un bloc `[nom]` par mission : `numero`, `titre`, `points`, `seuils`, `script`, `drapeaux premier dernier`, `depart`, `etape`, `note`, `bilan` | `tools/missions.py` fabrique `M_<NOM>` |
| 3 | `donnees/episodes/aventures.txt` | **une ligne** `missions a, b` dans le bloc de l'épisode (le bloc existe déjà) | `tools/episodes.py` fabrique `EP_<NOM>` |
| 4 | `donnees/textes/<episode>.txt` | tous les textes, un bloc `[nom] Locuteur` par texte | `tools/textes.py` fabrique `TEXTE_<NOM>` |
| 5 | `src/scripts_<episode>.asm` | la `SECTION ... ROMX, BANK[BANQUE_SCRIPTS_SUITE]` et les scripts (`Script_Nom:`) | l'assembleur |
| 6 | `src/main.asm` | **une ligne** `INCLUDE "scripts_<episode>.asm"` après `scripts_college.asm` | |
| 7 | `donnees/ecrans/mou-xx.txt` | on **change le nom** dans `script=Nom` des personnages et des `declencheur` : c'est le point d'accroche | `tools/cartes.py` |
| 8 | `tools/tests/test_<episode>.py` | le test qui **joue l'épisode** (section 6) | `make test` |
| 9 | `docs/captures/T##-*.png` | une capture par mission, une pour l'écran de fin d'épisode, une pour le coffre doré | les yeux |

Ordre conseillé : 1, 2, 3, 4, puis `make` (les outils disent ce qui ne va pas, un message à la fois), puis 5 à 7, puis 8.
**`make` ne regarde pas le sens, seulement les limites** : les trois scripts de départ doivent être relus à la main contre la section 4.

## 2. Les limites de l'écriture (l'outil refuse, mais une à la fois : les connaître évite dix allers-retours)

- **Une ligne de boîte : 18 caractères. Une boîte : 3 lignes. Un texte : 4 boîtes.** Un `{choix}` : 2 ou 3 réponses de **16 caractères** au plus, dans la dernière boîte.
  Le point final compte. Un texte plus long se coupe en deux textes (`dire` l'un, puis `dire` l'autre).
- **Un titre de mission : 18 caractères pour le gendarme et l'éducatrice, 16 pour l'élève et Rouxy.** L'écran de fin d'épisode de l'élève dessine une coche puis le
  titre à partir de la colonne 3 (`EcLigneMission`, `episode.asm`) : un titre de 17 ou 18 caractères y est **coupé** (mesuré : « Derrière la gril », capture T77).
  `tools/missions.py` ne le dit pas. Les titres du document (« Derrière la grille », « Cinq lieux sur le plan ») sont trop longs : T77 a pris « Passer la grille » et « Les cinq lieux ».
- Une étape, une note : 18 caractères. 8 étapes, 4 notes au plus. Une phrase de bilan : 3 lignes de 18 caractères, **les trois niveaux sont obligatoires** (même si un seul peut arriver).
- Une mission a **4 à 8 points**. Des seuils (`seuils 2 3` : points pour le niveau 2, puis le niveau 3).
- Un épisode : **4 missions au plus**.
- Un nom de texte devient `TEXTE_<NOM>` : il doit être unique dans **tous** les fichiers `donnees/textes/`. Préfixer par l'épisode (`visite_...`).

## 3. Les règles de l'élève (elles valent pour les treize autres)

- Une boîte = **une consigne**. Aucun chronomètre. On peut relire avec B : chaque boîte se comprend seule.
- **On ne peut pas perdre de points** : donner les points **en avançant**, jamais en retirer. Une mauvaise réponse dit une phrase qui aide et **repose la même question**
  (`aller .question`) : on perd du temps, rien d'autre (modèle : `Script_VisitePlan`). Une mission de 4 points qui en donne 3 par construction (seuils `2 3`) donne toujours le niveau 3.
- **On ne peut pas se bloquer** : ordre libre quand le monde le permet (les drapeaux disent ce qui est fait, pas l'ordre), tout lieu et tout personnage qu'on revoit redit sans rien redonner
  (`si DR_X, .deja`), et un personnage qui attend quelque chose le redit.
- **Tout le monde découvre** : si l'épisode est une première fois (la visite, la rentrée), les autres enfants le disent aussi (Louane « Je n'y suis jamais entrée », Ryan, Lila).
  Le test `test_les_textes_de_la_visite_respectent_les_regles_d_ecriture` le vérifie par des mots-clés.
- **Aucun mot médical, aucune question sur un service** (docs/v2/20, ligne 426). Un lieu se dit par sa porte et son couloir. Le test cherche une liste de mots.

## 4. Les scripts : la structure qui marche

```
SECTION "ScriptsVisite", ROMX, BANK[BANQUE_SCRIPTS_SUITE]     ; JAMAIS en banque 0 (CLAUDE.md : T75)
; AVENTURE: eleve                                              ; en tete du fichier : sinon les drapeaux propres sont refuses
```

**a) Ouvrir l'épisode** (T77 : le macro `VisiteDebut`) : `episode EP_...`, `saison`, `moment`, `carton`, `mission M_...`, `poser DR_..._PRIS`.
`episode` est idempotent. `carton` montre le carton, **sauvegarde** et rend la main quand le joueur l'a fermé. Il n'y a **pas de mécanisme d'ouverture** :
c'est un personnage qui lance (voir 8.1). Plusieurs personnages peuvent lancer la même ouverture : la première voix qu'on entend ouvre l'épisode.

**b) Un personnage, un état.** Chaque personnage lit les drapeaux des missions, du plus ancien au plus récent :
```
Script_VisiteXxx:
    sinon DR_M1_PRIS, .debut          ; mission 1 pas commencee
    sinon DR_M1_FINI, .m1             ; mission 1 en cours
    sinon DR_M2_FINI, .m2             ; mission 2 pas finie
    aller Script_CollegeXxx           ; tout est fini : le personnage ordinaire
```
**Seuls les drapeaux des deux plages comptent, jamais un drapeau « à part »** : « Rejouer » ne baisse que les plages, et la visite doit repartir toute seule.
`aller` saute vers n'importe quel label de la **même banque** (donc vers le script de la rentrée, écrit par un autre ticket, dans `scripts_college.asm`).
**Un même écran sert à plusieurs époques** : le personnage de la visite devient celui de la rentrée quand la visite est finie.
`si` et `sinon` ne testent qu'**un** drapeau, et il n'y a **pas de sous-programme** : un bout de script répété (comme l'ouverture) s'écrit en `MACRO`.

**c) Un temps fort** (modèle : le panneau, Samia) : `dire`, puis `si DR_X, .deja`, `poser DR_X`, `points 1`, `note N`, `etape N` (sans jamais faire reculer l'étape : tester le drapeau suivant).
**d) Fin d'une mission** : `poser DR_..._FINI`, `fin_mission` (l'écran de fin, puis **le coffre de bois** : le script reprend après), puis `sauver`.
**e) Fin de l'épisode** : la dernière mission fait `fin_mission`, la scène de fin en `dire` (sans nom : `@` dans le texte), puis `fin_episode` (l'écran de fin, **la partie est gardée**,
puis **le coffre doré**). `fin_episode` refuse sans bruit si une mission n'est pas finie.

## 5. Les drapeaux et le « Rejouer »

- Dans `donnees/drapeaux.txt`, ajouter **à la fin** : `@propre eleve`, les drapeaux, `@commun`. Une mission déclare une **plage** (`drapeaux premier dernier`) ; deux missions ne se partagent aucun drapeau.
  L'outil des épisodes refuse une plage à cheval sur deux moitiés ou un `depart` sur une case bloquée ou occupée : **c'est lui qui valide le point de départ du rejeu**.
- 127 drapeaux propres par aventure (une mission en prend 4 à 8) : **12 pour T77, il en reste environ 95**. Au rythme de 6 par mission, l'élève (58 missions au document) n'y tient pas : voir 8.5.
- Un drapeau « vu » (« j'ai déjà parlé à ») sert aussi les textes du second passage. Ne pas en créer un de plus que nécessaire.

## 6. Le test : jouer l'épisode comme un enfant

Modèle : `tools/tests/test_visite.py`. Le pilote `jouer(jeu, reponses, photos)` fait tout seul : boîtes (A), choix (bas, A), carton, écran de fin de mission, coffre, écran de fin d'épisode.
Il attend des **états**, jamais un nombre d'images. Ce qui a coûté du temps :

1. **Le jeu de test démarre en gendarme.** `episode` refuse un épisode d'une autre aventure, et les drapeaux propres sont ceux du personnage joué. Pour l'élève :
   `HerosPoser A=HEROS_ELEVE`, puis `ChgPoserRetour`, puis `aller_dans` sur l'écran de départ (`eleve_chez_maman()`). Mesuré : la marche de la chambre au parvis prend moins de 3 s d'émulation.
2. **`dd.parler` (test_doudou) exige ETAT_SCRIPT.** Une conversation qui commence par `carton` passe tout de suite à ETAT_CARTON : le test échoue avec « n'a pas parlé » alors que le jeu va bien.
   Utiliser `aborder()` de `test_visite.py`.
3. **Un coffre a deux phases qui attendent A** (`COF_ATTENDRE`, `COF_FIN`) : compter un coffre « une fois par état », sinon il s'en voit deux. La sorte du coffre se lit dans `wCoffreSorte` (bois ou doré).
4. **`wEpisodeAttendue` n'est pas à jour tout de suite** (il se recalcule à la commande suivante) : ne pas l'asserter juste après une fin de mission.
5. **Un texte « déjà vu » qu'aucun test ne rejoue n'est jamais lu** : un test a trouvé que Karim disait toujours son premier texte (script faux). Chaque texte du fichier doit être vu par un test.
6. Les captures : `photo(jeu, nom)` (attend 3 images pour que les palettes partent). Elles sont à **regarder**, pas à compter : c'est comme cela qu'ont été trouvés le titre coupé et le « Cheffe Marchand » de l'écran de fin (section 8.2).
7. Tester dans le même fichier : l'épisode joué en entier, **se tromper** (mauvaises réponses, rien n'est perdu), **l'ordre libre**, **l'après** (les personnages ont repris leurs textes de la rentrée),
   **Rejouer** (les drapeaux tombent, on repart du `depart`, le même script recommence).
8. Les tests de l'écran qu'on réutilise (`test_college.py`) partent d'une partie neuve : après l'épisode, **la même partie neuve ouvre la visite**. Voir la section 7.

## 7. Ce que l'épisode change chez les autres

- Un écran dont on a changé `script=Nom` : **les tests de ses personnages** (T69, `test_college.py`) doivent poser les drapeaux de « l'après » avant de parler (`etat_visite_finie`, ajouté par T77 : un seul endroit à changer).
  Les prochains épisodes qui reprennent ces écrans font la même chose : quand la rentrée aura son épisode, ces tests passeront à l'état « rentrée ».
- La table des épisodes (`tools/tests/test_episodes.py`, `test_carnet_episodes.py`, `test_rejouer.py`) lit les vrais épisodes : un épisode qui reçoit ses missions peut changer leurs attentes.
- `docs/captures/` : un nom `T##-quoi.png` par capture.

## 8. Ce que le moteur ne sait pas faire (mesuré pendant T77) : à demander AVANT d'écrire

1. **Pas d'ouverture d'épisode.** Timothée commence dans sa chambre (T72), pas devant le portail : il faut marcher jusqu'au parvis (3 écrans), et c'est le premier personnage rencontré qui ouvre l'épisode.
   Les épisodes « du matin » (ligne `depart` dans le document : « le carton dit : Mardi matin. Chez papa. ») n'ont **aucun moyen de se lancer** : il manque une commande de script pour
   **changer d'écran** (`marcher`, `aller_a`) et un point d'entrée « nouvel épisode ». Sans cela, les treize autres épisodes de l'élève commencent par une promenade.
2. **L'écran de fin de mission est celui du gendarme, pour tous.** Pour l'élève il montre « Cheffe Marchand », trois étoiles et « Excellent travail », alors que le document dit
   « aucune appréciation » (capture T77-fin-mission-1.png). `src/fin_mission.asm` ne regarde pas le personnage joué ; l'écran de fin d'épisode, lui, le fait (`EcLigneMission`).
   **À faire par un ticket de moteur avant le jalon** : sans étoiles, sans nom, la phrase de bilan seule.
3. **Pas de décor « dans le bus »** ni de commande qui change d'écran : la scène de fin (« Dans le bus du retour, le plan plié dans la poche ») se joue en narration par-dessus la cour.
4. **Pas d'objet « plan plié »** : l'objet est une phrase. Les récompenses viennent du coffre (T46).
5. **Pas assez de drapeaux ni de numéros de mission pour le jeu complet** (docs/v2/09, partie 2) : 40 missions, 127 drapeaux propres par aventure.
6. **Pas d'écran pour l'infirmerie, le CDI, les toilettes, le préau, le casier, la vie scolaire (salle)** : tout épisode qui y va doit attendre l'écran ou le dire sur un plan.
7. **Pas de personnage « maîtresse de CM2 »** ni de « bus » (planches dans `donnees/persos/`).
8. `triggers « en marchant »` (`declencheur ... mode=marche`) ne sont **pas lus** : on ne peut pas déclencher une scène en entrant dans un écran. Tout se lance avec A.

## 9. La liste avant de rendre (la même pour chaque épisode)

    make clean && make && timeout 300 make test
    python3 -I .claude/skills/chantier-parallele/verifier.py

- Jouer l'épisode en entier **dans l'émulateur** (`test_<episode>.py`), regarder les captures une par une.
- Le coffre s'ouvre à chaque mission réussie ; **le coffre doré** s'ouvre après l'écran de fin d'épisode.
- Aucun mot médical, aucun nom d'établissement qui ne soit déjà dans le jeu, aucun secret.
- `python3 -I tools/budget.py` : la banque 0 n'a pas bougé (un épisode n'a **aucun** octet en banque 0 : ses scripts vont en `BANQUE_SCRIPTS_SUITE`, ses textes et ses missions dans leurs banques).
- La place qui reste : `BANQUE_SCRIPTS_SUITE` (T77 : voir le compte rendu), banque de textes 11 à 20, banque des titres de mission. **Remesurer** à chaque épisode : ce sont les trois murs de `docs/v2/09`.
