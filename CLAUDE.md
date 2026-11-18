# game_gend : consignes pour Claude

Jeu Game Boy Color écrit à la main en assembleur (RGBDS), fabriqué par une équipe d'agents.
L'auteur lit sur son téléphone et apprend en même temps : français simple, réponses courtes, le résultat d'abord.

## À lire d'abord

1. `docs/README.md` : les décisions de l'auteur. Elles font foi sur tout le reste.
2. `docs/reprise-jalon-1.md` : où on en est.
3. `tools/orchestration/consignes-agents.md` : les consignes d'un ticket.
4. Le skill `chantier-parallele` (`.claude/skills/chantier-parallele/`) : avant de lancer plusieurs tickets,
   avant d'ajouter un numéro ou de toucher l'affichage, avant de fusionner, et dès qu'un test bloque.

## Commandes

    make                      fabrique gendarme.gbc et build/gendarme.sym
    timeout 1500 make test    tous les tests ; environ 4 min machine au repos (549 tests, 244 s, 18 nov. apres T65)
    python3 -I .claude/skills/chantier-parallele/verifier.py     contrôle des numéros partagés jeu / tests

Il faut RGBDS et Python 3 avec `pyboy` (2.9.0) et `pillow`.

## L'équipe (`.claude/agents/`)

| Agent | Son travail | Ce qu'il ne touche pas |
|---|---|---|
| Session principale | Découpe, réserve les numéros, lance les agents, décide des fusions | le code |
| `developpeur-ticket` | Code un ticket de moteur | les fichiers des autres tickets |
| `auteur-contenu` | Écrans, textes, missions, dessins dans `donnees/` | `src/`, `tools/` |
| `integrateur` | Réunit les branches une à une et vérifie le mélange | les fonctions du jeu |
| `verificateur` | Rejoue et regarde, sans avoir vu le travail se faire | tout : il ne modifie rien |

Moteur : un ticket à la fois par ressource partagée. Contenu : autant qu'on veut en parallèle.

## Règles

- Un numéro (état, commande de script, banque, octet de sauvegarde) n'existe qu'à un seul endroit. Les tests
  le lisent là, jamais en dur.
- Un test attend un état du jeu, avec une limite courte. Jamais un nombre d'images au jugé.
- On mesure avant d'expliquer une panne. Dans un compte rendu : « mesuré » d'un côté, « supposé » de l'autre.
- Des tests lents viennent presque toujours de plusieurs chantiers qui testent en même temps sur deux cœurs
  (`uptime`, `ps`), pas d'un défaut. **On ne tue jamais les tests d'un chantier voisin** (`pkill`, `kill`) :
  on attend, ou on relance les siens. Un `pkill -f lancer.py` a déjà fait perdre son travail à un voisin.
- Toujours dire ce qui est vérifié, ce qui ne l'est pas, et ce qui a été ajouté sans être demandé.
- **Le dépôt est privé** (il était public jusqu'au 18 novembre 2026). Trois règles tiennent quand même, parce
  qu'elles ne dépendent pas de la visibilité : **aucun secret ni clé**, **aucune donnée de santé** (pas de
  trouble, pas de diagnostic, pas de prise en charge, pas de sigle qui en désigne une) et aucun mot médical
  dans un texte du jeu. Un adulte qui aide un élève est « un adulte qui aide », rien de plus.
- Les prénoms de la famille et le nom de la ville sont dans le jeu : c'est la décision de l'auteur. Les
  personnages restent des personnages de jeu.
