# game_gend : consignes pour Claude

Jeu Game Boy Color écrit à la main en assembleur (RGBDS), fabriqué par une équipe d'agents.
L'auteur lit sur son téléphone et apprend en même temps : français simple, réponses courtes, le résultat d'abord.

## À lire d'abord

1. `docs/README.md` : les décisions de l'auteur. Elles font foi sur tout le reste.
2. `docs/reprise.md` : **où on en est, et par quoi reprendre**. Le premier fichier à lire en reprenant le projet.
3. `tools/orchestration/consignes-agents.md` : les consignes d'un ticket, et
   `tools/orchestration/consigne-commune.md` : à faire lire à **chaque** agent avant son ticket.
   `tools/orchestration/livrer.sh DOSSIER T## N "Titre"` fusionne une branche finie (il lui faut
   un fichier de notes dans `tools/orchestration/pr/T##.md`).
4. Le skill `chantier-parallele` (`.claude/skills/chantier-parallele/`) : avant de lancer plusieurs tickets,
   avant d'ajouter un numéro ou de toucher l'affichage, avant de fusionner, et dès qu'un test bloque.

## Commandes

    make                      fabrique gendarme.gbc et build/gendarme.sym
    timeout 1500 make test    tous les tests ; environ 10 min machine au repos (822 tests, 4 tranches de 166 a 314 s deux a la fois, 25 nov. apres l'episode 9 et test_fin_a_pied ; 795 tests, 4 tranches de 107 a 318 s, apres rencontres + Karim + Carte ; 787 tests, 4 tranches de 126 a 339 s, apres la fusion des quatre branches du jalon 6 ; 778 tests, 4 tranches de 201 a 259 s, apres le suivi du jalon 6 ; 721 tests, 637 s en trois tranches, apres le jalon 5 : au-dela de `timeout 598`, lancer par tranches de modules ; 686 tests en 483 s apres le jalon 4 ; 254 s pour 590 tests le 18 nov.)
    python3 -I .claude/skills/chantier-parallele/verifier.py     contrôle des numéros partagés jeu / tests
    make test-wram WRAM=FF    T97 : les tests avec la mémoire de travail pré-remplie (FF, A5, alea:3 ; HRAM=FF en plus ;
                              TESTS="carnet titre" = seulement ces modules). PyBoy la met à zéro, la vraie console non.

Il faut RGBDS et Python 3 avec `pyboy` (2.9.0) et `pillow`.

## L'équipe (`.claude/agents/`)

| Agent | Son travail | Ce qu'il ne touche pas |
|---|---|---|
| Session principale | Découpe, réserve les numéros, lance les agents, décide des fusions | le code |
| `developpeur-ticket` | Code un ticket de moteur | les fichiers des autres tickets |
| `auteur-contenu` | Écrans, textes, missions, dessins dans `donnees/`, **et le script de chaque mission dans `donnees/scripts/`** (T84) | `src/`, `tools/` |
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
- **Tout ce qui est montré ou livré à l'auteur se range dans `docs/archive/`** (consigne de l'auteur,
  18 novembre 2026) : les cartouches envoyées dans `archive/cartouches/`, les maquettes montrées avant de
  coder dans `archive/maquettes/`. Une maquette ou une cartouche qui n'existe que dans la conversation
  disparaît avec la session. On range **au moment où on le montre**, pas plus tard.
- **Banque 0 : le corps d'un module nouveau va dans une banque. Seule son entrée reste en banque 0** (T75, 18 novembre 2026).
  Ce ménage a dû être refait deux fois en deux jours (T62, T75), parce qu'un module nouveau s'installait en banque 0 par
  défaut. Un fichier nouveau s'écrit donc dès le premier jour en deux sections : `SECTION "Nom", ROM0` avec ses entrées
  (`entree_lointaine Nom`, 6 octets chacune, `src/materiel.inc`), et `SECTION "Nom_moteur", ROMX, BANK[BANQUE_...]` avec le
  corps (`Nom_corps`). Pas de « pour l'instant » : on ne déplace pas plus tard ce qu'on n'a pas posé au bon endroit.
  **Seuls ceux-ci ont le droit de rester en banque 0** : (1) la boucle et la table des états ; (2) les interruptions, la
  file d'écriture vidéo et le son ; (3) `ChangerBanque`, `AppelLointain`, `SautLointain`, `Copier`, `CopierLointain` ;
  (4) toute routine qui change de banque ou qui lit une donnée de la banque visible (`DialogueTextes`, `ChargerEcran`,
  `ScriptOctet`, une commande de script qui lit son paramètre) ; (5) toute routine appelée depuis une interruption ;
  (6) `PreparerPersonnages`
  et ce qu'elle appelle à chaque image (des tests écrivent le registre de banque à la main : un saut lointain par image le
  défait) ; (7) les tables que des tests lisent à leur adresse en banque 0 (`TableEcrans`, `TableMissions`, `TablePoses`,
  `PalettesPersos`, poses du gendarme et de l'habitant). Tout le reste va en banque. Le seuil de 2 048 octets libres ne baisse
  pas. Les cinq pièges de `entree_lointaine` sont dans `ressources-partagees.md`.
- **Livre solution** (`docs/solution/`, 26 novembre 2026) : toute mission nouvelle ou changée met à jour **sa page du livre** et **ses captures**.
  Une mission nouvelle ajoute son plan dans `PLANS` de `tools/solution/captures.py`, puis `python3 tools/solution/captures.py` (une commande :
  elle refait la cartouche et rejoue chaque mission à pied depuis le parvis). Si elle ne se rejoue pas : « capture à faire » sur sa page, sans rien inventer.
- **Le dépôt est privé** (il était public jusqu'au 18 novembre 2026). Trois règles tiennent quand même, parce
  qu'elles ne dépendent pas de la visibilité : **aucun secret ni clé**, **aucune donnée de santé** (pas de
  trouble, pas de diagnostic, pas de prise en charge, pas de sigle qui en désigne une) et aucun mot médical
  dans un texte du jeu. Un adulte qui aide un élève est « un adulte qui aide », rien de plus.
- Les prénoms de la famille, le nom de la ville et le nom du collège (Romain Rolland) sont dans le jeu : c'est la décision de l'auteur. Les
  personnages restent des personnages de jeu.

## Dispositif CI/CD & MCP Cloud (gbc-oracle)

Avant d'interroger la documentation Game Boy Color ou d'enchaîner des validations de ROM (pytest / PyBoy), **lire docs/ci-cd-mcp-oracle.md**.
- Utiliser le serveur MCP distant **gbc-oracle** (https://gbc-oracle-mcp.onrender.com/mcp) alimenté par gbc_oracle.db depuis Cloudflare R2.
- Gérer le réveil à froid possible de l'instance Render gratuite et ne jamais commiter MCP_TOKEN en clair.
