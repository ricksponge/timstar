# Reprise du jalon 1

Mis à jour le 17 novembre 2026, au moment de la pause.

## Où on en est

Jalon 1 (« tranche verticale ») : 23 tickets, T01 à T23, soit les tickets GitHub #4 à #26 (numéro GitHub = numéro T + 3).
Le jeu est jouable de bout en bout : « Le doudou perdu ». Mesures : `docs/10-mesures-jalon-1.md`.

| Ticket | GitHub | Demande de fusion | État |
|---|---|---|---|
| T01 Tests par symboles, `make test` | #4 | #27 | Fusionné |
| T02 Cartouche MBC5, 512 Ko | #5 | #28 | Fusionné |
| T03 Modules et boucle | #6 | #29 | Fusionné |
| T04 File d'écritures vidéo, palettes | #7 | #30 | Fusionné |
| T05 Outil de dessin par zone (PNG) | #8 | #31 | Fusionné |
| T06 Cartes en grille de texte | #9 | #33 | Fusionné (refait en entier) |
| T07 Charger un écran depuis les données | #10 | #35 | Fusionné |
| T08 Dessiner B2, B4, B6 et retoucher B1 | #11 | #37 | Fusionné |
| T09 Changer d'écran par les bords | #12 | #41 | Fusionné |
| T10 Portes, accueil et bureau de la brigade | #13 | #47 | Fusionné |
| T11 Animer le héros | #14 | #34 | Fusionné |
| T12 Habitants depuis les données | #15 | #39 | Fusionné |
| T13 Dessiner les 6 personnages et le doudou | #16 | #42 | Fusionné |
| T14 Police et boîte de dialogue | #17 | #36 | Fusionné |
| T15 Module textes, lettre par lettre | #18 | #40 | Fusionné |
| T16 Interpréteur de scripts | #19 | #43 | Fusionné |
| T17 Drapeaux et conditions | #20 | #46 | Fusionné |
| T18 Choix de réponse et points | #21 | #45 | Fusionné |
| T19 Gérer une mission, écran de fin | #22 | #50 | Fusionné |
| T20 Carnet (Start), page Missions | #23 | #49 | Fusionné |
| T21 Sauvegarder au bureau et en fin de mission | #24 | #48 | Fusionné |
| T22 « Le doudou perdu » | #25 | #53 | Fusionné |
| T23 Mesurer et corriger le budget | #26 | à ouvrir | **Terminé, en attente de fusion** |
| T24 Passages du bourg élargis (ajouté) | #38 | #44 | Fusionné |
| Tests : numéros lus à la source (ajouté) | #52 | #54 | Fusionné |

Sur `main` avant T23 : 227 tests, 0 échec. Avec T23 : 230 tests, 0 échec (`make test` : 92 secondes).
Banque 0 : 52 octets libres avant T23, 6 910 après (les dessins sont en banques 3 et 4). Un test échoue sous 2 048 octets libres.

Branche `ticket/T06-cartes-texte` : travail inachevé de la première tentative de T06, plus utile ; elle peut être supprimée.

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
