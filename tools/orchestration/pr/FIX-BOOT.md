# FIX-BOOT : le titre est la premiere image du jeu

**Bug.** Au demarrage, la facade de la brigade (BOURG-01) se voyait 8 images (79 a 86), puis le titre.
**Cause (mesuree, `tools/mesurer_boot.py`).** `Demarrage` charge l'ecran de depart et rallume l'ecran ;
le titre attend `TI_DELAI_DEBUT` (8 images) avant de s'eteindre pour se dessiner. Ces 8 images montraient la carte.
Le bug existe aussi avec une sauvegarde presente (reprise) : 8 images, mesure avec `td.ram_avec(...)`.

**Correction.**
- `src/titre.asm` : `TitreVoile` (en banque BANQUE_ACCUEIL) met les palettes de la CONSOLE au blanc, ecran eteint, seulement si `hEtat = ETAT_TITRE`. Les copies de travail ne changent pas ; le titre pose ses couleurs dans `TiCharger`.
- `src/demarrage.asm` : 3 lignes (appel lointain) avant de rallumer l'ecran. Rien en banque 0 en plus, a part ces lignes. Chargement de l'ecran de depart inchange (reprise et partie neuve).
- `tools/tests/outils.py` (`laisser_demarrer`) : quand les tests sautent le titre, ils redemandent l'envoi des couleurs (`hPalettes = 1`), sinon leurs captures seraient blanches.
- Aucun nouvel etat, drapeau, octet de sauvegarde.

**Tests.** `tools/tests/test_boot_titre.py` (partie neuve + reprise) : 8 images avant la correction, 0 apres. Lances : titre, boot, depart, sauvegarde, intro, choix, budget, banques (89 tests, 1 min 26 s) et ecran, bourg, cartes, palette_heros, relance, effacer (46 tests). 0 echec. `verifier.py` : NUMEROS COHERENTS.

**Non verifie.** Suite complete (non lancee, machine chargee). Rendu sur une vraie console : mesure sous PyBoy seulement ; la console peut montrer une image blanche au lieu du noir pendant les premieres images (voulu). `tools/mesurer_boot.py` ajoute sans demande.
