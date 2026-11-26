# Documents de pré-production

**TIMSTAR.** Jeu Game Boy Color en assembleur, à quatre personnages : Maximilien (gendarme), Émilie (éducatrice spécialisée), Timothée (élève de 6e) et Rouxy le cocker. La ville est Le Plessis-Robinson.
Les documents de la version 2 (`docs/v2/`) font foi sur ceux-ci, qui ont été écrits pour un jeu de gendarme seul. Commencer par `docs/v2/00-cadre.md`.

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

**Les cinq décisions du 17 novembre 2026** (appliquées dans `docs/v2/`) :

- **Titre : TIMSTAR.** L'en-tête de cartouche porte `TIMSTAR` (7 caractères sur 11). Reste à poser : l'octet d'en-tête et le renommage du fichier.
- **Lieu : Le Plessis-Robinson**, vraie ville des Hauts-de-Seine, environ 30 000 habitants (à vérifier). Une ville de banlieue, pas un village : centre commerçant, collège, quartiers, parc et étang, tramway. Tous les lieux précis du jeu sont inventés ; le collège s'appelle Romain Rolland, au Plessis-Robinson (décision de l'auteur du 26 novembre 2026 : « on met les noms, ce n'est pas secret », dépôt privé) ; seules les adresses précises restent hors du jeu.
- **Prénoms fixes pour les quatre héros :** Maximilien (gendarme), Émilie (éducatrice spécialisée), Timothée (élève de 6e), Rouxy (le cocker). Un seul dessin chacun, aucun choix garçon ou fille, aucun écran de saisie de prénom.
- **Le gendarme habite la ville et travaille ailleurs.** La ville est en zone de police nationale : son aventure se passe dans **Saint-Aubin-sur-Vère**, village inventé qui garde la carte de la version 1 (les quatre écrans du bourg et les deux intérieurs de la brigade déjà codés sont les siens). Il rentre chez lui le soir ; le trajet est une transition, sans écran de route.
- **Version du 15 décembre 2026 : 14 épisodes** (Timothée 1 à 6, gendarme 1 et 2, éducatrice 1 à 3, Rouxy 1 à 3), 40 missions, 41 écrans.

**Décision du 18 novembre 2026, au soir : un seul personnage jouable, Timothée (T79).** Le gendarme, l'éducatrice et Rouxy ne sont plus des aventures parallèles : ils deviennent des **scènes d'empathie** de 2 à 5 minutes dans les missions de Timothée (pas de points, pas d'étapes, pas de coffre). La cible du 15 décembre passe de 40 missions à **16** (épisodes 1 à 6 de l'élève, jusqu'à « Rien d'ensuite. C'est le week-end. »). **Règle absolue : Timothée ne joue jamais ses parents en train de s'occuper de lui** ; il joue sa mère qui aide quelqu'un d'autre, son père qui écoute quelqu'un d'autre. Les documents `v2/21`, `22` et `23` deviennent des réserves de scènes. Voir `v2/24-scenes-empathie.md` et `v2/01-synthese-et-decisions.md`, partie 0. La sauvegarde garde ses quatre blocs ; le changement de moteur est le ticket #190. *(Les lignes ci-dessus sur « les quatre personnages » et « 14 épisodes » sont l'état d'avant cette décision.)*

**Décision du 25 novembre 2026 : Timothée est le seul héros jouable, et il se promène sur toute la carte.** Les adultes (gendarme, éducatrice, père, mère, etc.) et Rouxy sont des **personnages croisés**, jamais joués. Le village du gendarme est un « village voisin à pied » : on y va depuis le bourg de l'élève (BOURG-16 ouest vers BOURG-02 est), sans voyage ni transition. Voir `docs/reprise.md`, journal du 25 novembre (jalon 6).

**Décision du 18 novembre 2026 : Timothée a deux maisons.** Chez son père, rue Paul Rivet, et chez sa mère, square François Rude (vrais noms, écrits dans le jeu). **Rouxy vit chez sa mère.** Ça corrige les documents qui mettaient les quatre héros sous le même toit. Le jeu le traite comme un fait ordinaire : jamais expliqué, jamais plaint. Deux trajets vers le collège, et des affaires parfois oubliées à l'autre maison (toujours réparables, jamais de points perdus). Coût : +3 écrans pour le 15 décembre (43 pour une cible de 41). Voir `v2/00-cadre.md` et `v2/04-monde.md`.

Les décisions plus anciennes, toujours valables :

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
- Textes neutres : pas de « monsieur » ni de « madame » selon le héros. La règle ne coûte plus rien, les quatre personnages ayant un genre fixe.
- L'écran de la brigade est retouché : haies sur les bords, sentier au nord vers l'école.
- Deux copies internes de la sauvegarde.
- En-tête de cartouche `TIMSTAR` (15 caractères au plus, mesuré en T26). Le fichier garde le nom `gendarme.gbc` : décision de l'auteur, on ne le renomme pas. Cartouche de 1 Mo.

## Décisions de travail, à confirmer par l'auteur

- Pas de « game over » : appréciation sur trois niveaux. En version 2, elle est en paroles seulement pour le gendarme et l'éducatrice, et absente pour Timothée et Rouxy (`v2/01`).
- Pas d'horloge ; saisons par épisode.
- La voiture sert de voyage rapide, elle ne se conduit pas. Elle sert aussi au trajet du gendarme entre la ville et son village.
- Sauvegarde automatique (carton d'épisode, coffre, fin de mission) et à la main depuis le carnet. Le bureau, la chambre et le panier ne sont plus que des points de retour (`v2/01`, écart 3.7-2).
- Nom du village du gendarme : Saint-Aubin-sur-Vère (inventé). Ce n'est plus le lieu du jeu, seulement sa brigade.

## Écarts connus entre les documents

Les deux premiers sont tranchés (voir plus haut) ; les documents d'origine n'ont pas été réécrits.

1. **Ouverture de la route D12.** Le concept et le game design disent autre chose que le level design. Le level design fait foi.
2. **Nombre de personnages par écran.** La direction artistique autorise 6 personnages. La règle retenue est 4.
3. **Nombre d'écrans.** Le document technique raisonne sur 80 écrans, le level design en compte 56 (41 extérieurs, 15 intérieurs) : ce sont ceux du village. La version 2 en compte **127 en tout** (`v2/04`, partie 3.3), dont 71 pour la ville, soit environ 53 Ko : la cartouche passe à 1 Mo.
4. **Outil de dessin.** `tools/dessins.py` doit évoluer (jeu de tuiles par zone, palettes à rôle fixe) : c'est un chantier à part entière.

## Réalisme

Les points marqués « (à vérifier) » dans les documents n'ont pas été confirmés par une source. Les principaux sont listés en section 7 de la bible narrative, en fin du game design, et — pour la ville, qui est réelle — en fin de `v2/04`, avec ses sources.
