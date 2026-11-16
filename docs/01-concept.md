# 01 — Concept du jeu

Document de pré-production. Il dit ce qu'est le jeu, pour qui, et ce qu'il n'est pas.
Tout ce qui est décrit ici est fictif. « (à vérifier) » signale un point sur la gendarmerie réelle dont nous ne sommes pas sûrs.

## 1. Le jeu en bref

**En une phrase.** Vous vivez la première affectation d'un jeune gendarme dans une commune rurale, entre missions du quotidien et une enquête sur des cambriolages.

**En un paragraphe.** Vous sortez d'école et vous arrivez à la brigade territoriale de Saint-Aubin-sur-Vère. Vous choisissez votre prénom. Chaque jour, vous prenez votre service, vous patrouillez et vous répondez aux habitants : un contrôle routier, un tapage, un objet perdu, un accident, une personne disparue. En parallèle, une série de cambriolages touche le canton. Vous ramassez des indices au fil de six chapitres. Vos responsabilités grandissent, et l'enquête se résout au dernier chapitre. Le jeu se joue en vue de dessus, sur Game Boy Color, et dure environ 4 à 6 heures.

## 2. Pour qui, et pourquoi il est différent

**Public.** Tout public. Trois profils en tête :
- les amateurs de jeux d'aventure 8 bits en vue de dessus ;
- les curieux du métier de gendarme, enfants compris ;
- les passionnés de rétro qui jouent sur émulateur ou sur vraie console.

**Ce qui le rend différent.**
- Un jeu de gendarme réaliste : de vraies missions, des procédures simplifiées mais crédibles.
- Un jeu non violent : on écoute, on constate, on aide, on enquête. Pas de combat, pas de sang.
- Un vrai jeu Game Boy Color, écrit en assembleur, avec les limites de la machine.
- Un décor rare dans le jeu vidéo : la campagne française, ses hameaux, sa route départementale, sa forêt, son lac.

## 3. Ce que fait le joueur

**Minute par minute (la boucle de jeu).**
1. **Prendre une mission.** À la brigade, à l'accueil du public, ou par un appel pendant la patrouille.
2. **Se rendre sur place.** À pied dans le bourg, en véhicule vers les alentours.
3. **Observer et parler.** Examiner les lieux avec A, interroger les habitants, lire les réponses en boîtes de texte.
4. **Décider.** Choisir dans un menu court : rassurer, expliquer la règle, verbaliser, appeler du renfort, noter un indice.
5. **Rendre compte.** Retour à la brigade : un compte rendu en quelques choix. Le carnet se met à jour, la suite se débloque.

Une mission dure 5 à 15 minutes. Le carnet (touche Start) garde les missions en cours et les indices.

**Heure par heure (la progression).**

| Chapitre | Durée visée | Ce que le joueur vit |
|---|---|---|
| 1. Bienvenue à Saint-Aubin | 30 à 45 min | Découverte de la brigade et du bourg. Première patrouille accompagnée, accueil du public, objet perdu. Premier cambriolage signalé. |
| 2. Le métier rentre | 40 à 60 min | Contrôle routier, tapage nocturne. Les hameaux s'ouvrent. Premier indice de l'enquête. |
| 3. L'hiver | 40 à 60 min | Prévention à l'école, patrouille seul. La route départementale s'ouvre. Les cambriolages se suivent et se ressemblent. |
| 4. Chef de patrouille | 40 à 60 min | Accident de la route : sécuriser, alerter, constater. Une piste se dessine. |
| 5. L'été au lac | 45 à 60 min | Recherche d'une personne disparue en forêt et près du lac. Le joueur organise lui-même une partie des recherches. |
| 6. Un an déjà | 45 à 60 min | Les indices sont recoupés. L'enquête sur les cambriolages se résout, sans violence. Bilan de l'année. |

À chaque chapitre : une zone nouvelle, un type de mission nouveau, un peu plus d'autonomie.

## 4. Les piliers du jeu

1. **Le service avant tout.** Le joueur aide les gens. La récompense, c'est la confiance des habitants et de la brigade, pas un score de combat.
2. **Crédible mais simple.** Chaque mission s'inspire du vrai métier. La procédure est réduite à quelques gestes clairs. Dans le doute, on simplifie plutôt que d'inventer.
3. **Un village vivant.** Peu de lieux, mais des habitants que l'on retrouve et qui se souviennent de nos choix.
4. **Retenue.** Les sujets graves (accident, disparition, cambriolage) sont traités avec pudeur. Rien n'est montré de façon crue.
5. **La machine décide.** 160×144 pixels, texte court, peu de couleurs. Si une idée ne tient pas sur Game Boy Color, on la change.

## 5. Ce que le jeu n'est PAS

- Pas un jeu d'action : pas de tir, pas de combat, pas de course-poursuite spectaculaire.
- Pas un monde ouvert : une commune et ses alentours, ouverts peu à peu.
- Pas une simulation complète : pas de gestion de planning, de budget ou de droit pénal détaillé.
- Pas un jeu de rôle à statistiques : pas de points de vie, pas d'équipement à améliorer.
- Pas un documentaire officiel : lieux, personnes et affaires sont inventés. Aucun insigne ni logo officiel n'est reproduit.
- Pas de multijoueur, pas de voix, pas de contenu en ligne.
- Pas de sujets au-delà du tout public : pas d'homicide, pas de scène choquante.

## 6. Propositions de titre

L'en-tête de cartouche s'écrit en majuscules sans accents. Aucun titre n'est choisi à ce stade.

| Titre affiché | En-tête cartouche | Caractères |
|---|---|---|
| Brigade | `BRIGADE` | 7 |
| Patrouille | `PATROUILLE` | 10 |
| Saint-Aubin | `SAINT-AUBIN` | 11 |
| Premier Képi | `PREMIER KEPI` | 12 |
| Jeune Gendarme | `JEUNE GENDARME` | 14 |

Note technique : sur une cartouche Game Boy Color, le titre utile peut être limité à 15, voire 11 caractères selon le format d'en-tête (à vérifier). Les trois premiers titres passent dans tous les cas.

## 7. Risques et questions ouvertes

**Risques principaux.**
- **Ampleur.** 4 à 6 heures en assembleur, c'est beaucoup pour une seule personne. Parade : finir d'abord le chapitre 1 en entier, puis mesurer.
- **Mémoire.** Le texte et les cartes prennent vite de la place. La cartouche actuelle fait 32 Ko ; il faudra une cartouche plus grande avec pile de sauvegarde.
- **Répétition.** Une boucle « parler, choisir, rendre compte » peut lasser. Chaque type de mission doit apporter un geste différent.
- **Ton.** Rester réaliste sans devenir lourd ni triste, surtout pour l'accident et la disparition.
- **Exactitude.** Des erreurs sur le métier nuiraient à la crédibilité. Tout point douteux reste marqué « (à vérifier) » jusqu'à relecture.
- **Image de l'institution.** Le jeu est une fiction non officielle. Il faudra le dire clairement à l'écran titre ou dans les crédits.

**Questions ouvertes pour l'auteur.**
1. Quel titre, ou quelle autre piste de titre ?
2. Le joueur choisit-il aussi l'apparence du héros (gendarme homme ou femme), ou seulement le prénom ?
3. Peut-on rater une mission ? Si oui, que se passe-t-il : on recommence, ou l'histoire continue avec une conséquence ?
4. Y a-t-il une mesure visible de la progression (confiance des habitants, appréciation du commandant de brigade), ou tout passe par les dialogues ?
5. Le véhicule de patrouille se conduit-il à l'écran, ou sert-il seulement de voyage rapide entre les zones ?
6. Le temps passe-t-il (jour, nuit, saisons), ou chaque mission fixe-t-elle son moment ?
7. Sauvegarde : libre à tout moment, ou seulement à la brigade ?
8. Le jeu doit-il aussi tourner sur une vraie console, ou l'émulateur suffit-il ?
9. Faut-il faire relire les procédures par quelqu'un du métier avant d'écrire les missions ?
10. Langue : français seulement, ou prévoir une traduction dès le départ ?
