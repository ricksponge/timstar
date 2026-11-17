# Reprise du jalon 1

Mis à jour le 17 novembre 2026, au moment de la pause.

## Où on en est

Jalon 1 (« tranche verticale ») : 23 tickets, T01 à T23, soit les tickets GitHub #4 à #26 (numéro GitHub = numéro T + 3).

| Ticket | GitHub | État |
|---|---|---|
| T01 Tests par symboles, `make test` | #4 | Fusionné |
| T02 Cartouche MBC5, 512 Ko | #5 | Fusionné |
| T03 Modules et boucle | #6 | Fusionné |
| T04 File d'écritures vidéo, palettes | #7 | Fusionné |
| T05 Outil de dessin par zone (PNG) | #8 | Fusionné |
| T06 Cartes en grille de texte | #9 | **À refaire** (voir plus bas) |
| T07 à T23 | #10 à #26 | À faire, dans l'ordre |

Sur `main` : `make clean && make && make test` donne 26 tests, 0 échec.

**T06 a été interrompu.** Son travail inachevé et non testé est gardé sur la branche `ticket/T06-cartes-texte`. Le plus sûr est de repartir de `main` et de refaire T06 en entier ; la branche peut servir d'inspiration, puis être supprimée.

## La méthode suivie

L'auteur a demandé que le jalon 1 soit mené jusqu'au bout sans validation de sa part, fusion comprise.

1. Un ticket à la fois, dans l'ordre T06, T07, ... T23 (les dépendances sont dans `docs/08-plan-de-production.md`, section 3).
2. Chaque ticket est codé par un agent Sonnet qui reçoit : les consignes communes (`tools/orchestration/consignes-agents.md`), le texte du ticket, l'état laissé par les tickets précédents, et les précisions utiles.
3. L'agent travaille sur une branche `ticket/Txx-nom`, sans commit, et écrit ses notes de fusion (rubriques : ce que ça apporte, ce qui a changé, vérifié, non vérifié, ajouté sans demande).
4. La session principale relance `make` et `make test`, puis ouvre la demande de fusion, fusionne et ferme le ticket (`tools/orchestration/livrer.sh` fait ces étapes ; les chemins sont à adapter à la session).
5. Pour les tickets à maquette, des captures d'écran sont rangées dans `docs/captures/` et regardées avant de fusionner.

## Ce que les tickets suivants doivent savoir

- Outils nécessaires : RGBDS (compilé depuis https://github.com/gbdev/rgbds), Python 3 avec `pyboy` et `pillow`.
- Tests : `tools/tests/test_*.py`, fonctions `test_xxx(v)` ; les variables se lisent par leur nom dans `build/gendarme.sym`. Attendre 180 images après le démarrage avant de lire l'état ou d'appuyer sur une touche.
- Banques : `ChangerBanque` (banque dans `a`), `AppelLointain` (`a` = banque, `hl` = adresse), `hBanque`. La démonstration `hDemo` / `DemoBanque1` est provisoire.
- Boucle : `hEtat` + `TableEtats` (un seul état, `ETAT_EXPLORATION`). Touches : `hTouches` (tenues), `hTouchesNouvelles` ; bits : droite 0, gauche 1, haut 2, bas 3, A 4, B 5, Select 6, Start 7.
- Personnages : table fantôme `wOAM`, copiée à la fin d'image par `hCopieOAM`.
- Écran : `DemanderCase` (b = colonne, c = ligne, d = tuile, e = attribut ; retenue = file pleine), 32 cases par image. Palettes : modifier `wPalDecor` / `wPalPersos` puis `DemanderPalettes`. Palettes et cases ne partent pas à la même image. Un fondu se fait écran éteint.
- Dessins : `tools/dessins.py` lit `donnees/palettes.txt`, `donnees/tuiles/bourg.txt` + sa planche PNG, `donnees/persos/*.txt`, et écrit dans `build/donnees/`. Un bloc = lettre, nom, tuile, palette, collision (`libre`, `solide`, `porte`, `eau`). Limite : 192 tuiles par zone. Tuiles de zone chargées en `$8000`, personnages en `$8C00`.
- Provisoire à remplacer par T06 : `tools/ecran_provisoire.py` et `donnees/provisoire/brigade.txt`.
- Points à surveiller : les palettes de personnages sont communes à toutes les planches (la voiture en prend plusieurs) ; une seule palette d'accent (6) par zone de décor.

## Jamais vérifié jusqu'ici

- Aucun essai sur un autre émulateur que PyBoy, ni sur une vraie console.
- Le temps pris par la fin d'image est compté à la main (environ 930 cycles sur 1 140), pas mesuré.
- La mémoire de sauvegarde n'est pas encore utilisée (ticket T21).

## Texte à donner pour reprendre

> Reprends le jalon 1 du jeu Game Boy Color « Brigade » (dépôt ricksponge/game_gend). Ajoute le dépôt à la session, puis lis `docs/reprise-jalon-1.md`, `docs/README.md` et la section 3 de `docs/08-plan-de-production.md`. Installe les outils (RGBDS compilé depuis GitHub, `pyboy`, `pillow`) et vérifie que `make clean && make && make test` passe sur `main`. Ensuite reprends au ticket T06 (GitHub #9) et enchaîne jusqu'à T23 (#26), un ticket à la fois, en suivant la méthode de `docs/reprise-jalon-1.md` : un agent Sonnet par ticket avec `tools/orchestration/consignes-agents.md`, tu relances les tests toi-même, puis demande de fusion, fusion et fermeture du ticket. Tu as mon accord pour fusionner sans me demander pendant tout le jalon 1, y compris les maquettes : range des captures dans `docs/captures/`. Mets `docs/reprise-jalon-1.md` à jour après chaque ticket fusionné. À la fin, fais-moi le bilan : ce qui est jouable, ce qui est vérifié, ce qui ne l'est pas, ce que tu as ajouté sans que je le demande.
