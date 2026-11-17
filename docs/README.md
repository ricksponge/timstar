# Documents de pré-production

Titre de travail : « Brigade ». Jeu Game Boy Color en assembleur, la vie d'un gendarme.

| N° | Document | Ce qu'il contient |
|---|---|---|
| 01 | [Concept](01-concept.md) | L'idée du jeu, la boucle de jeu, les piliers |
| 02 | [Game design](02-game-design.md) | Les règles, les touches, les types de mission |
| 03 | [Bible narrative](03-bible-narrative.md) | Le village, les personnages, les 6 chapitres, l'enquête |
| 04 | [Level design](04-level-design.md) | La carte du monde, écran par écran |
| 05 | [Direction artistique](05-direction-artistique.md) | Le style, les palettes, la liste des dessins |
| 06 | [Audio](06-audio.md) | Les musiques, les bruitages, le moteur sonore |
| 07 | [Technique](07-technique.md) | La cartouche, le programme, les formats de données |
| 08 | [Plan de production](08-plan-de-production.md) | Les jalons et les tickets, dans l'ordre |
| 09 | [Plan de tests](09-plan-de-tests.md) | Comment on vérifie chaque étape |
| 10 | [Mesures du jalon 1](10-mesures-jalon-1.md) | Ce que pèse une mission, un écran, un personnage ; la projection pour décembre |

## Décisions prises par l'auteur

- Tout public, ton réaliste, jeu ambitieux (4 à 6 heures).
- Game Boy Color, assembleur, vue de dessus.
- Le coupable des cambriolages reste le livreur de colis.
- La façade de la brigade garde le mot « GENDARMERIE » et le drapeau.
- Route D12 : la moitié ouest (3 écrans) s'ouvre au chapitre 2, le reste au chapitre 3. Le level design fait foi.
- 4 personnages au plus par écran, plus 1 véhicule.
- Monde en écrans fixes, sans défilement.
- Dialogues : 18 caractères par ligne, 3 lignes.
- Dessins : des images PNG converties en données assembleur par l'outil (rien que des chiffres dans la cartouche).
- Cartes : des grilles en texte.
- Textes neutres : pas de « monsieur » ni de « madame » selon le héros, pour l'instant.
- L'écran de la brigade est retouché : haies sur les bords, sentier au nord vers l'école.
- Deux copies internes de la sauvegarde.
- En-tête de cartouche `BRIGADE` ; le fichier garde le nom `gendarme.gbc` tant que le titre n'est pas choisi.

## Décisions de travail, à confirmer par l'auteur

- Héros : prénom au choix, deux dessins (homme ou femme).
- Pas de « game over » : appréciation sur trois niveaux.
- Pas d'horloge ; saisons par chapitre.
- La voiture sert de voyage rapide, elle ne se conduit pas.
- Sauvegarde au bureau de la brigade et en fin de mission.
- Nom du village : Saint-Aubin-sur-Vère.

## Écarts connus entre les documents

Les deux premiers sont tranchés (voir plus haut) ; les documents d'origine n'ont pas été réécrits.

1. **Ouverture de la route D12.** Le concept et le game design disent autre chose que le level design. Le level design fait foi.
2. **Nombre de personnages par écran.** La direction artistique autorise 6 personnages. La règle retenue est 4.
3. **Nombre d'écrans.** Le document technique raisonne sur 80 écrans, le level design en compte 56 (41 extérieurs, 15 intérieurs). Le budget mémoire est donc plutôt large.
4. **Outil de dessin.** `tools/dessins.py` doit évoluer (jeu de tuiles par zone, palettes à rôle fixe) : c'est un chantier à part entière.

## Réalisme

Les points marqués « (à vérifier) » dans les documents n'ont pas été confirmés par une source. Les principaux sont listés en section 7 de la bible narrative et en fin du game design.
