# 08 - Plan de production

Jeu Game Boy Color « Brigade » (titre de travail). Document de pré-production.
Il dit dans quel ordre on construit le jeu, et en combien de tickets.
`docs/README.md` fait foi en cas de contradiction. Les tests sont décrits dans le document 09 : ici, une ligne par ticket seulement.
L'effort se compte en tickets, jamais en jours.

---

## 1. La méthode en 10 lignes

1. Le jeu avance par **jalons**. À la fin de chaque jalon, la cartouche tourne et l'auteur peut jouer quelque chose de neuf.
2. Un jalon est découpé en **tickets** GitHub. Un ticket = une séance de travail d'un agent = une demande de fusion.
3. Un ticket est petit, autonome, et dit comment on le vérifie.
4. Un ticket marqué **[M]** change ce qu'on voit à l'écran : l'agent montre d'abord une **maquette** (image), l'auteur valide, puis l'agent code.
5. On prend les tickets dans l'ordre des dépendances, un seul à la fois sur le code. Les tickets de contenu (dessins, textes) peuvent avancer à côté.
6. Chaque demande de fusion montre : `make` réussi, `make test` réussi, une photo d'écran, la taille des banques.
7. L'auteur seul fusionne. Rien n'est fusionné sans son accord.
8. Un ticket est **terminé** quand : la cartouche se fabrique, tous les tests passent (anciens et nouveaux), aucune banque ne déborde, l'auteur a vu ou joué le résultat, les documents touchés sont à jour.
9. Un jalon est **terminé** quand ses critères (section 2) sont remplis et qu'un essai à la main a été fait sur un second émulateur plus fidèle que PyBoy.
10. À la fin de chaque jalon, on **mesure** (place mémoire, volume de texte, tickets réels) et on corrige la suite du plan.

---

## 2. Les jalons

| N° | Jalon | Objectif | Ce que l'auteur peut jouer | « Terminé » quand | Tickets |
|---|---|---|---|---|---|
| 1 | **Tranche verticale** | Le moteur minimal (étapes 1 à 9 du document technique) et la mission « Le doudou perdu » en entier. Mesurer avant de s'engager. | Marcher dans 4 écrans du bourg, entrer à la brigade, parler, choisir, retrouver le doudou, rendre compte, recevoir une appréciation, sauvegarder. | La mission se joue du début à la fin. Un test la joue tout seul. Le rapport de mesure est écrit. | 23 |
| 2 | **Chapitre 1 complet** | Titre, nouvelle partie, les 4 missions du chapitre, le bourg entier, la visite au lac, l'indice 1. | Le chapitre 1 de l'écran titre au bilan de Collin. | Les 4 missions s'enchaînent sans blocage. Reprise après extinction. Deuxième mesure faite. | 9 |
| 3 | **Ambiance et son** | Étape 10 du document technique : palettes de saison et de nuit, voyage rapide, moteur de son, 4 musiques et 8 bruitages indispensables. | Le chapitre 1 avec musique et bruitages. Un écran d'essai en hiver et de nuit. La voiture entre deux zones. | Changer d'écran ne coupe pas la musique. Un bruitage emprunte une voie puis la rend. | 12 |
| 4 | **Chapitre 2** | Accueil, contrôle routier, tapage (nuit), plainte. D12 ouest, les deux hameaux. Indices 2 et 3. | Le chapitre 2, en binôme avec Benali, en octobre. | Les 4 missions finies, 28 écrans en tout, voyage rapide libre. | 16 |
| 5 | **Chapitre 3** | Prévention à l'école, ronde, vérification, plainte seul. D12 est, lotissement, lac. Hiver. Indices 4 et 5. | Le chapitre 3. | Idem, 37 écrans en tout. | 13 |
| 6 | **Chapitre 4** | Accident et mini-jeu de circulation, pharmacie, marché, véhicule de prêt. Fin de la D12. Indice 6. | Le chapitre 4, avec Petit à encadrer. | Idem, 42 écrans en tout. | 13 |
| 7 | **Chapitre 5** | Recherche de personne, forêt, base de loisirs. Indices 7 et 8. | Le chapitre 5. | Idem, 54 écrans en tout. Les 8 indices sont trouvables ou rattrapés. | 15 |
| 8 | **Chapitre 6 et fin** | Le tableau, les tournées, la surveillance, l'interpellation, les objets rendus, épilogue, générique. | Le jeu entier, du titre au mot « Fin ». | Une partie complète sans blocage. 56 écrans. | 14 |
| 9 | **Finition** | Relecture métier, relecture des textes, musiques et bruitages « plus tard », essais sur second émulateur (et vraie console si décidé), écran « Game Boy Color seulement ». | La version à montrer. | Plus aucun « (à vérifier) » dans les textes du jeu. Plan de tests (document 09) entièrement passé. | 12 |

**Total estimé : environ 125 tickets** (fourchette : 110 à 150). Le chiffre sera recalé après le jalon 1 : c'est le but de la tranche verticale.

**Mesure du jalon 1 (T23, 17 novembre 2026).** Le jalon 1 a coûté **24 tickets fusionnés** (22 prévus fusionnés, plus T24 et un ticket de tests) plus T23, pour 6 écrans, 10 planches de personnages et 1 mission. Une mission de plus, avec ses écrans et ses personnages déjà là, coûte 1 ticket ; un écran coûte environ 0,4 ticket (2,5 écrans par ticket) ; une planche de personnage environ 0,15 ticket (7 par ticket). Avec ces rapports, le contenu des chapitres demande **25 à 60 % de tickets de plus** que le tableau de la section 4 ne le laisse croire (calcul et réserves dans `docs/10-mesures-jalon-1.md`, section 6). Une mission pèse environ 4,6 Ko, dont 90 % de texte. Le total de 125 tickets n'est pas recalé ici : il dépend de la version 2 du jeu, qui n'est pas encore sur `main`.

Écrans construits, jalon par jalon (41 extérieurs et 15 intérieurs, d'après le level design) :

| Jalon | Extérieurs | Intérieurs | Cumul |
|---|---|---|---|
| 1 | B1, B2, B4, B6 | INT-01, INT-02 | 6 |
| 2 | B3, B5, B7, B8, L1, L2 | INT-03, INT-13 | 14 |
| 4 | D1 à D3, O1 à O4, M1 à M4 | INT-10, INT-11, INT-12 | 28 |
| 5 | D4, D5, C1 à C4, L3 | INT-05, INT-06, INT-09 | 37 |
| 6 | D6, D7 | INT-04, INT-07, INT-08 | 42 |
| 7 | F1 à F6, F8, L4 à L6 | INT-14 | 54 |
| 8 | F7 | INT-15 | 56 |

**Un écart assumé avec le document technique.** Son étape 10 (saisons, nuit, voyage rapide, son) vient avant « Le doudou perdu ». Cette mission n'en a pas besoin : elle se joue de jour, en septembre, à pied. L'étape 10 passe donc au jalon 3. Les étapes 1 à 9 restent dans l'ordre.

---

## 3. Les tickets des jalons 1 et 2

Numéros provisoires. **[M]** = maquette à valider avant de coder. Taille : P petit, M moyen, G gros (un « gros » tient encore en une séance, sinon on le coupe en deux). La colonne « Vérifié par » résume ; le détail est dans le document 09.

### Jalon 1 - Tranche verticale (23 tickets)

| N° | Titre | Ce que ça apporte | Dépend de | Vérifié par | Taille |
|---|---|---|---|---|---|
| T01 | Brancher le test sur le fichier `.sym` et créer `make test` | Le test retrouve les variables par leur nom : on peut déplacer le code sans le casser. | - | Les vérifications de marche actuelles passent toujours. | P |
| T02 | Passer la cartouche en MBC5 (512 Ko, mémoire, pile) | Il y a enfin de la place, et une mémoire de sauvegarde. | T01 | Test : en-tête lu (type, taille), un appel vers la banque 1 revient. Jeu identique à l'écran. | M |
| T03 | Découper le code en modules et solidifier la boucle | États du jeu, toutes les touches, personnages copiés proprement à la fin d'image. | T02 | Test : A, B, Start lus en mémoire. Marche inchangée. | M |
| T04 | Créer la file d'écritures vidéo et l'envoi des palettes | Une seule porte d'entrée vers l'écran : plus d'image brouillée. | T03 | Test : une case demandée apparaît à l'image suivante. Essai à la main sur le second émulateur. | M |
| T05 | [M] Refaire l'outil de dessin : un jeu de tuiles par zone, palettes à rôle fixe | Tous les écrans du bourg partagent les mêmes tuiles. Les saisons deviennent possibles. | Décision 1 | L'outil refuse une tuile à 5 couleurs et une zone de plus de 192 tuiles. Planche de tuiles en image. | G |
| T06 | Ajouter le module « cartes » : une grille en texte devient un écran | L'auteur peut lire et corriger un écran dans un fichier texte. | T05, décision 2 | L'outil refuse deux voisins qui ne se répondent pas. La brigade en grille donne les mêmes collisions qu'aujourd'hui. | M |
| T07 | Charger un écran depuis les données | L'écran de la brigade n'est plus « en dur » : le moteur sait afficher n'importe quel écran. | T04, T06 | Le test de marche actuel passe sur l'écran rechargé. Photo comparée. | M |
| T08 | [M] Dessiner B2, B4, B6 et retoucher B1 | Quatre écrans du bourg existent. | T06, décision 5 | L'outil valide sorties et passages. Photos des 4 écrans. | G |
| T09 | Changer d'écran par les bords, avec fondu | On fait le tour du bourg à pied. | T07, T08 | Test : le héros fait l'anneau B1, B2, B4, B6, B1. | M |
| T10 | [M] Ouvrir les portes : tuiles d'intérieur, accueil et bureau de la brigade | On entre dans la brigade et on en ressort devant la porte. | T09 | Test : entrer, passer au bureau, ressortir. | G |
| T11 | [M] Animer le héros dans 4 directions, marche rapide avec B | Le héros regarde où il va et marche vraiment. | T03, T05 | Test : 1 pixel par image, 2 avec B, regard correct. | M |
| T12 | Afficher les habitants depuis les données de l'écran | Chaque écran a ses personnages, pleins, présents ou non selon l'histoire. | T07, T11 | Test : le héros bute sur un habitant ; un habitant « absent » ne s'affiche pas. | M |
| T13 | [M] Dessiner les 6 personnages de la mission et le doudou | Marchand, Collin, Léa, Sophie Garnier, René Girard, Nadia Morel se reconnaissent. | T05, T12 | L'outil vérifie palettes et nombre de tuiles. Photo de groupe. | M |
| T14 | [M] Dessiner la police avec accents et afficher la boîte de dialogue | Une phrase en français s'affiche en bas, sans abîmer le décor. | T04, T05 | Test : boîte ouverte puis fermée, décor intact. Photo de tous les caractères. | M |
| T15 | Ajouter le module « textes » et l'affichage lettre par lettre | L'auteur écrit les dialogues dans un fichier texte ; l'outil compte les caractères. | T14, décision 4 | L'outil refuse une ligne de 19 caractères. Test : A affiche tout, puis passe à la boîte suivante. | M |
| T16 | Créer l'interpréteur de scripts : parler avec A, `dire`, `fin` | On parle à un habitant, il se tourne et répond. | T12, T15 | Test : A devant un habitant ouvre son texte ; A dans le vide ne fait rien. | M |
| T17 | Ajouter les drapeaux et les conditions aux scripts | Un habitant change de réplique selon ce qui s'est passé. | T16 | Test : deuxième conversation différente de la première. | M |
| T18 | [M] Ajouter les choix de réponse et les points | Le joueur décide ; le jeu retient ses bons gestes. | T16 | Test : chaque réponse mène à la bonne suite, le compteur de points bouge. | M |
| T19 | [M] Gérer une mission : étapes, notes, écran de fin avec appréciation | Une mission a un début, une fin et un niveau sur trois. | T17, T18 | Test : les trois niveaux sont atteints selon les points. | M |
| T20 | [M] Ouvrir le carnet avec Start : page Missions | Le joueur sait toujours quoi faire. | T19 | Test : Start ouvre, B ferme, l'étape affichée suit le script. | M |
| T21 | Sauvegarder au bureau et en fin de mission | On peut éteindre et reprendre. | T02, T19, décision 6 | Test : sauvegarde relue à l'identique ; sauvegarde abîmée refusée. | M |
| T22 | Écrire « Le doudou perdu » : textes, script, objet à trouver, compte rendu | La première mission complète du jeu. | T10, T13, T20, T21 | Test : la mission jouée en entier par une liste de touches, avec et sans erreur. | G |
| T23 | Mesurer et corriger le budget | On sait ce que pèse une mission : code, écrans, tuiles, texte, nombre de tickets. | T22 | Rapport ajouté aux documents 07 et 08. Aucun test. | P |

Pour la tranche, la mission est donnée par Marchand devant la brigade. Ce départ provisoire sera remplacé au jalon 2 par l'enchaînement réel.

### Jalon 2 - Chapitre 1 complet (9 tickets)

| N° | Titre | Ce que ça apporte | Dépend de | Vérifié par | Taille |
|---|---|---|---|---|---|
| T24 | [M] Créer l'écran titre : « Nouvelle partie », « Continuer », mention de fiction | Le jeu commence comme un vrai jeu. | T21 | Test : « Continuer » absent sans sauvegarde valide. | M |
| T25 | [M] Créer la nouvelle partie : choix du héros et du prénom | Le joueur est appelé par son prénom dans les dialogues. | T24, décision 4 | Test : prénom de 1 à 8 lettres, refusé s'il est vide, relu dans un dialogue. | M |
| T26 | [M] Finir le bourg : B3, B5, B7, B8, garage de la brigade, bords fermés avec message | Les 8 écrans du bourg sont ouverts ; les sorties fermées disent pourquoi. | T10 | Test : un bord fermé affiche une boîte et ne laisse pas passer. | G |
| T27 | [M] Écrire « La prise de poste » et dessiner Benali, Roux, Petit | Le tutoriel : marcher, parler, ouvrir le carnet, sauvegarder. | T20, T25, T26 | Test : la mission jouée en entier ; elle n'est pas notée. | G |
| T28 | Écrire « Le tour du bourg » avec la mécanique « ronde » | Une deuxième façon de jouer : visiter des points, dire « normal » ou « à signaler ». | T27 | Test : la mission jouée en entier. | M |
| T29 | [M] Construire la visite au lac : tuiles, L1, L2, maison Fournier, trajet imposé en voiture | Une deuxième zone, avec de l'eau, et le premier trajet. | T26 | Test : aller et retour ; Roux rappelle le héros s'il s'éloigne. | G |
| T30 | [M] Écrire « La porte forcée » avec la mécanique « relevé d'indices » | Noter, toucher ou laisser : l'indice 1 entre dans l'enquête. | T29 | Test : la mission jouée en entier ; l'indice 1 n'est jamais perdu. | G |
| T31 | [M] Compléter le carnet : pages Indices et Carte | Le joueur suit l'enquête et se repère. | T20, T30 | Test : l'indice 1 s'affiche, le lieu du héros clignote. | M |
| T32 | [M] Créer la fin de chapitre : bilan de Collin, carton du chapitre suivant, deuxième mesure | Le chapitre 1 se termine et se sauvegarde. | T28, T30, T31 | Test : le chapitre 1 joué en entier depuis le titre. Rapport de mesure mis à jour. | M |

---

## 4. Les jalons suivants : grands lots

| Jalon | Lots de travail | Tickets (estimation) |
|---|---|---|
| 3. Ambiance et son | Palettes à rôle fixe pour 6 saisons et la nuit (2) · Voyage rapide et point de stationnement (2) · Premier son et 3 bruitages (2) · Moteur de musique et « Le bourg » (2) · Cohabitation musique et bruitages, priorités, fondu sonore (2) · 3 autres musiques et 5 autres bruitages indispensables (2) | 12 |
| 4. Chapitre 2 | Tuiles et écrans de la D12 ouest, des Ormes, du Moulin-Neuf (5) · Personnages et véhicules (2) · Mécaniques nouvelles : accueil, contrôle routier, tapage, plainte (4) · Scripts et textes des 4 missions (4) · Fin de chapitre et mesure (1) | 16 |
| 5. Chapitre 3 | Tuiles et écrans : D12 est, lotissement, L3, classe, boulangerie (4) · Personnages (1) · Mécaniques : prévention et quiz, vérification (2) · Scripts et textes des 4 missions (5) · Fin de chapitre et mesure (1) | 13 |
| 6. Chapitre 4 | Écrans D6, D7, mairie, pharmacie, atelier, marché (3) · Personnages et véhicules (2) · Mécaniques : accident en 4 temps, mini-jeu de circulation (3) · Scripts et textes (4) · Fin de chapitre (1) | 13 |
| 7. Chapitre 5 | Tuiles et écrans : forêt, rive et base du lac (5) · Personnages (1) · Mécanique : recherche de personne, répartition, traces, radio (3) · Scripts et textes (5) · Fin de chapitre (1) | 15 |
| 8. Chapitre 6 et fin | Mécanique « Le tableau » et vignettes d'indices (3) · Surveillance avec cachettes (1) · Scripts et textes des 5 missions (6) · Talus et cabane (1) · Épilogue, bilan de l'année, générique (2) · Partie complète jouée par un test (1) | 14 |
| 9. Finition | Corrections après relecture métier (3) · Relecture des textes et de la police (2) · Musiques et bruitages « plus tard » (4) · Essais second émulateur ou vraie console, corrections (2) · Écran « Game Boy Color seulement », crédits (1) | 12 |

Repère pour estimer un chapitre : 1 ticket par mécanique nouvelle, 1 à 2 tickets de script et texte par mission, 1 ticket pour 3 ou 4 écrans, 1 ticket par jeu de tuiles nouveau.

---

## 5. Les contenus à produire en parallèle

Ces contenus ne demandent pas de coder. L'auteur peut les préparer, les relire ou les valider depuis son téléphone pendant que les agents avancent.

| Contenu | Volume total | Dont jalons 1 et 2 | Source |
|---|---|---|---|
| Écrans | 56 (41 extérieurs, 15 intérieurs) | 14 | Doc 04 |
| Tuiles de décor | 704, en 13 jeux | environ 250 (extérieur commun, brigade, bourg, lac, intérieurs) | Doc 05 |
| Tuiles de personnages, véhicules, objets | 528 | environ 150 | Doc 05 |
| Tuiles d'interface | 478, dont police 112 | police, boîte, carnet, titre | Doc 05 |
| Personnages | 2 héros, 5 gendarmes, 14 habitants (12 récurrents, Léa, Royer), 4 figurants | 2 héros, 5 gendarmes, 5 habitants | Docs 03, 05 |
| Véhicules | 7 (patrouille, fourgonnette, voiture civile, tracteur, dépanneuse, scooter, vélo) | 1 | Doc 05 |
| Palettes | 8 de décor, 8 de personnages, 6 saisons, 1 formule de nuit | septembre, de jour | Doc 05 |
| Missions (scripts et textes) | 25, plus les répliques par défaut des habitants | 4 | Docs 02, 03 |
| Texte | estimé à 130 Ko, soit environ 130 000 caractères. Chiffre non mesuré. | à mesurer aux tickets T23 et T32 | Doc 07 |
| Indices | 8, avec 3 lignes de description et une vignette chacun | 1 | Docs 02, 05 |
| Musiques | 10, dont 4 indispensables | 0 (jalon 3) | Doc 06 |
| Bruitages | 20, dont 8 indispensables | 0 (jalon 3) | Doc 06 |

Ordre conseillé pour le contenu : la police d'abord (elle bloque tous les textes), puis les tuiles du bourg, puis les textes de la mission du jalon en cours. On ne dessine pas un chapitre d'avance : on mesure d'abord.

---

## 6. Ce qu'on peut couper

Du premier à couper au dernier. Chaque ligne laisse l'histoire entière : les 8 indices, les 6 chapitres, la résolution.

| Ordre | Ce qu'on coupe | Ce qu'on gagne |
|---|---|---|
| 1 | Les 6 musiques et les 12 bruitages « plus tard ». Les autres zones jouent « Le bourg ». | Environ 4 tickets, 15 à 20 Ko. |
| 2 | Les vignettes d'indices en gros plan (une icône suffit) et le paysage de l'écran titre. | Environ 250 tuiles. |
| 3 | La confiance des habitants (phrases en plus) et les variantes de bilan de fin de chapitre. | Du texte, 1 à 2 tickets. |
| 4 | Des saisons : garder 3 jeux de couleurs (automne, hiver, été) au lieu de 6. | Peu de tickets, moins d'essais. |
| 5 | Les écrans de passage : BOURG-08, ORM-04, LAC-04, FOR-02, et le Moulin-Neuf réduit à 2 écrans. | 6 écrans. |
| 6 | Les missions sans indice ni mécanique nouvelle : « Baignade et vélos », « Tranquillité vacances », « Les maisons du lac », « Le marché du samedi », « Le véhicule de prêt ». Leurs faits utiles sont dits en une réplique. | 5 missions sur 25, environ 10 tickets. |
| 7 | Le mini-jeu de circulation de l'accident. Les quatre temps restent, en choix. | 1 à 2 tickets. |
| 8 | « Le scooter de nuit » et « L'accueil ». | 2 missions, 1 mécanique. |
| 9 | « Musique au Moulin », avec tout le Moulin-Neuf et le mode nuit. | 1 mission, 4 écrans, 1 intérieur, les palettes de nuit. |
| 10 | Le second dessin du héros. | 18 tuiles, le mot variable dans les textes. |
| 11 | En dernier recours : fondre les chapitres 3 et 4 en un seul, et dire « Les objets rendus » dans l'épilogue. | Un chapitre de transition en moins. |

**Jamais coupé :** « La prise de poste », « Le doudou perdu », « La porte forcée » (indice 1), « Les outils de Mercier » (2 et 3), « Le permis piéton » (4), « Troisième plainte » (5), « L'alarme de la pharmacie » (6), « Accident sur la D12 » (le feu arrière neuf), « Où est M. Faure ? » et « La cabane » (7 et 8), « Le tableau », « La surveillance », le contrôle final, l'épilogue.

---

## 7. Les risques

| Risque | Comment on le réduit |
|---|---|
| **Place mémoire.** La banque 0 (16 Ko) reçoit tout le cœur du moteur. Le total est une estimation. | `make` échoue si une banque déborde. Chaque demande de fusion affiche la taille des banques. Mesure aux tickets T23 et T32. Passer de 512 Ko à 1 Mo ne change pas le code. |
| **Volume de texte.** C'est le poste le plus gros et le moins sûr. | L'outil compte les caractères par mission et par chapitre. Après T23, on fixe un plafond par mission. Compression seulement si la mesure l'exige. |
| **Outil de dessin à refaire.** Tout le contenu en dépend. | C'est le ticket T05, tôt dans le jalon 1. Preuve demandée : l'écran actuel refait avec le nouvel outil, à l'identique. Décisions 1 et 2 prises avant. |
| **Réalisme du métier.** Beaucoup de points « (à vérifier) ». | Les textes sont dans des fichiers à part, faciles à corriger. Avant d'écrire un chapitre, l'auteur relit la liste des points à vérifier de ses missions. Relecture métier au plus tard au jalon 9. Mention « fiction non officielle » dès l'écran titre. |
| **Lassitude.** Environ 125 tickets pour une personne seule. | Chaque ticket donne quelque chose à voir. Chaque jalon donne quelque chose à jouer. On peut s'arrêter à la fin de n'importe quel jalon avec un jeu qui tourne. La liste de la section 6 est prête. |
| **Erreurs invisibles dans PyBoy** (écritures vidéo hors de la fin d'image). | Une seule porte d'entrée (T04). Essai à la main sur un second émulateur à chaque fin de jalon. |
| **Régressions dues aux agents.** Un ticket casse ce qu'un autre a fait. | Tous les tests anciens tournent à chaque ticket. Tickets petits. Un seul ticket de code à la fois. |

---

## 8. Les décisions à prendre avant le jalon 1

Seules celles qui bloquent un ticket du jalon 1.

| N° | Décision | Bloque | Proposition |
|---|---|---|---|
| 1 | **Comment dessine-t-on tuiles et personnages ?** Images PNG ou description en Python comme aujourd'hui. (Doc 07 question 2, doc 05 question 10.) | T05 | Images PNG : plus rapide pour les formes rondes, et l'auteur voit le dessin. |
| 2 | **Comment décrit-on les écrans ?** Grilles en texte, éditeur Tiled, ou Python. (Doc 07 question 1.) | T06 | Grilles en texte, comme dans le level design : lisibles sur un téléphone. |
| 3 | **Confirmer les écrans fixes et la boîte de 3 lignes de 18 caractères.** (README, « à confirmer ».) | T07, T14, T15 | Confirmer : tout le plan repose dessus. |
| 4 | **Les habitants parlent-ils autrement selon le héros choisi ?** « monsieur » ou « madame », ou textes neutres. (Doc 07 question 5.) | T15, T22 | Textes neutres dans la tranche ; la question reste ouverte jusqu'à T25. |
| 5 | **Retoucher l'écran de la brigade ?** Haies sur les bords, sentier au nord vers l'école, place de la voiture. (Doc 04, section 5 et question 3.) | T08 | Oui : sans sentier, l'anneau du bourg ne se ferme pas. |
| 6 | **Deux copies de la sauvegarde ?** (Doc 07 question 4.) | T21 | Oui. |
| 7 | **Titre dans l'en-tête et nom du fichier.** `BRIGADE` et `brigade.gbc`, ou garder `gendarme.gbc`. (Doc 07 question 8.) | T02 | En-tête `BRIGADE`, fichier inchangé tant que le titre n'est pas choisi. |

Les autres questions ouvertes ne bloquent pas : les marques d'appréciation se tranchent à la maquette de T19, le moteur de son au jalon 3, la vraie console avant la fin du jalon 3, la relecture métier chapitre par chapitre.

---

## 9. Contradictions relevées (absentes du README)

1. **Banques du son.** Le document technique donne une banque au son (section 2), mais en compte 32 Ko, soit deux, dans son budget (section 7). Le document audio parle d'une à deux banques. À fixer au jalon 3.
2. **Reprise d'une partie.** Le game design dit : on repart toujours du bureau de la brigade. Le format de sauvegarde du document technique garde l'écran et la position. Il ne cite pas non plus les zones visitées ni la confiance. À fixer au ticket T21.
3. **Majuscules accentuées.** Le document technique en prévoit 4 (É È À Ç), la direction artistique 7 (É È Ê À Ç Î Ô). Proposition : la direction artistique fait foi pour la police.
4. **« Accueil du public » au chapitre 1.** Le concept le place au chapitre 1. La bible et le game design placent la mission « L'accueil » au chapitre 2. Ce plan suit la bible.
5. **Personnages par écran.** Le level design dit 3 dehors et 4 dedans (« à confirmer »). Le README dit 4 partout. Ce plan suit le README.
6. **Nombre de zones.** Le budget technique compte 8 zones de 192 tuiles. Le level design a 7 zones, la direction artistique 13 jeux de tuiles. Sans effet sur le jalon 1.
7. **Titre de la cartouche.** Le `Makefile` écrit encore `GENDARME` dans l'en-tête. Les documents disent `BRIGADE`. Corrigé par T02, selon la décision 7.
