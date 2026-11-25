# Livre solution de TIMSTAR

Comment finir chaque mission. Français simple, une page par mission, lisible sur téléphone.

## Comment lire

- Chaque page dit d'abord **ce qu'on reçoit**, puis **qui propose** la mission, le **chemin à pied** depuis le parvis du collège, les **étapes**, et 2 à 4 **captures**.
- Les codes comme `MOU-05` sont les numéros d'écran. La carte est dans [lieux.md](lieux.md). Les objets sont dans [objets.md](objets.md).
- **A** parle ou lit. Quand un personnage demande « Tu as un moment ? », **Oui** commence la mission, **Plus tard** passe à une autre offre.
- Aucune mission n'est obligatoire. On en fait **une seule à la fois**. Les réponses aux choix sont presque toutes bonnes. Quand une réponse est la bonne (le plan du hall, la question de Hugo), la page le dit : se tromper ne coûte que du temps.
- Après chaque mission finie, un **coffre surprise** s'ouvre (un objet au hasard).
- Le jeu est fini quand 70 % des missions des épisodes sont faites (règle `FIN_POURCENT`, lue dans les sources, pas rejouée ici).

## Les missions par épisode

**1 · La visite** (juin, en CM2)
- [Passer la grille](derriere_la_grille.md)
- [Les cinq lieux](cinq_lieux.md)

**2 · La veille** (fin août)
- [Je fais mon sac](mon_sac.md)
- [Le sac de sport](le_sac_de_sport.md)
- [Je respire](je_respire.md)

**3 · Le jour de la rentrée** (mardi 1er sept.)
- [Le bon chemin](le_bon_chemin.md)
- [Les trois portes](les_trois_portes.md)
- [Quatre adultes](quatre_adultes.md)
- [Le mot de retard](mot_de_retard.md)

**4 · Mercredi matin** (septembre)
- [Oser demander](oser_demander.md)
- [À qui parler ?](a_qui_parler.md)
- [Carnet à signer](carnet_de_liaison.md)

**5 · Jeudi** (septembre)
- [Cahier oublié](cahier_oublie.md)
- [Premier plateau](premier_plateau.md)
- [Lire le panneau](lire_le_panneau.md)

**6 · Vendredi** (septembre)
- [La récréation](la_recreation.md)
- [Un coin calme](un_coin_calme.md)
- [Aider Louane](aider_louane.md)
- [Karaté](karate.md)

**7 · Les lieux calmes** (octobre)
- [Le CDI](le_cdi.md)
- [Ma permanence](ma_permanence.md)
- [Un livre court](un_livre_court.md)
- [Le vestiaire](le_vestiaire.md)

**8 · Au grand air** (octobre)
- [À l'étang](a_l_etang.md)
- [Aux jardins](aux_jardins.md)
- [Avec Rouxy](avec_rouxy.md)
- [Le doudou perdu](doudou_perdu.md)

**9 · Un coup de main** (novembre)
- [Le plan du hall](le_plan_du_hall.md)
- [À son rythme](a_son_rythme.md)
- [Le jeu de rôles](le_jeu_de_roles.md)
- [Un pain merci](un_pain_merci.md)

**Hors épisode**
- [Tir au but](foot.md)

Deux missions d'essai du moteur (`panneau_ecole`, `derniere_place`) existent dans les données : aucun personnage ni aucun écran ne les propose (mesuré : leur script n'est cité par aucun écran). Elles n'ont pas de page.

## Aussi

- [Les lieux](lieux.md) : tous les écrans et leurs passages.
- [Les objets](objets.md) : ce que donne chaque mission, et la collection de Timothée.

## Mettre le livre à jour

- Les captures et les chemins se refont d'une commande : `python3 tools/solution/captures.py` (elle refait la cartouche, rejoue chaque mission à pied depuis le parvis, range les images dans `docs/archive/captures-solution/` et écrit `parcours.json`).
- Les pages sont écrites à la main. Une mission nouvelle ou changée met à jour sa page et ses captures (règle de `CLAUDE.md`).
