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
| 08 | Plan de production | À écrire |
| 09 | Plan de tests | À écrire |

## Décisions prises par l'auteur

- Tout public, ton réaliste, jeu ambitieux (4 à 6 heures).
- Game Boy Color, assembleur, vue de dessus.
- Le coupable des cambriolages reste le livreur de colis.
- La façade de la brigade garde le mot « GENDARMERIE » et le drapeau.

## Décisions de travail, à confirmer par l'auteur

- Monde en écrans fixes, sans défilement.
- Héros : prénom au choix, deux dessins (homme ou femme).
- Pas de « game over » : appréciation sur trois niveaux.
- Pas d'horloge ; saisons par chapitre.
- La voiture sert de voyage rapide, elle ne se conduit pas.
- Sauvegarde au bureau de la brigade et en fin de mission.
- Dialogues : 18 caractères par ligne, 3 lignes.
- Nom du village : Saint-Aubin-sur-Vère.

## Points où les documents ne disent pas la même chose

À trancher avant le plan de production.

1. **Ouverture de la route D12.** Le concept l'ouvre au chapitre 3. Le game design propose un seul écran au chapitre 2. Le level design ouvre la moitié ouest (3 écrans) au chapitre 2.
2. **Nombre de personnages par écran.** La direction artistique autorise 6 personnages et 1 véhicule. Le level design se limite à 3 en extérieur et 4 en intérieur.
3. **Nombre d'écrans.** Le document technique raisonne sur 80 écrans. Le level design en compte 56 (41 extérieurs, 15 intérieurs). Le budget mémoire du document technique est donc plutôt large.
4. **Outil de dessin.** La direction artistique et le document technique disent tous deux que `tools/dessins.py` doit évoluer (jeu de tuiles par zone, palettes à rôle fixe). C'est cohérent, mais c'est un chantier à part entière.

## Réalisme

Les points marqués « (à vérifier) » dans les documents n'ont pas été confirmés par une source. Les principaux sont listés en section 7 de la bible narrative et en fin du game design.
