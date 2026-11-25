# FINITIONS : le jeu complet pour le test de l'auteur (sans musique, sans polissage)

Branche `claude/finitions` (depuis `claude/jalon-6`, dc2df57). Quatre commits, un par chose. Pas de push, pas de fusion.
Aucun drapeau, objet, etat, commande ni banque de plus. Banque 0 inchangee (aucun fichier de `src/` touche).

## 1. Noms d'episodes (donnees/ seulement)
| Rang | Titre | Badge `el_epNN` (avant -> apres) |
|---|---|---|
| 1 | La visite | La visite (inchange) |
| 2 | La veille | La veille (inchange) |
| 3 | La rentrée (avant : « Le jour de / la rentrée ») | La rentrée (inchange) |
| 4 | Mercredi matin | inchange |
| 5 | Jeudi | inchange |
| 6 | Vendredi | inchange |
| 7 | Les lieux calmes | « Un jour de monde » -> Les lieux calmes |
| 8 | Au grand air | « Jour d'EPS » -> Au grand air |
| 9 | Un coup de main | « Photo de classe » -> Un coup de main |
Renommage EN PLACE : memes numeros d'objets, memes bits. Test ajoute dans `test_episodes.py` : chaque titre de l'eleve fait 16 caracteres au plus, sans « jour », et son badge porte le meme nom.
Hors perimetre, non touche : les badges 10 a 23 (episodes pas encore ecrits) ; `docs/v2/20-aventure-eleve.md` (plan de depart, garde les anciens noms).

## 2. Trous visibles (donnees/ seulement, test `test_finitions.py`)
Corriges :
- 3 portes du bourg sans interieur (boulangerie BOURG-02, mairie BOURG-04, ecole BOURG-06) : A devant la porte dit pourquoi on n'entre pas (avant : rien).
- 3 habitants muets : Virginie (BOURG-09), Myriam (BOURG-10), Jean-Claude (BOURG-12) : une ou deux boites chacun.
- Panneau du hall (mission « Lire le panneau ») : le texte dit « PANNEAU DU HALL » (aucune affiche n'est dessinee, le mur porte l'enseigne VIE SCOLAIRE), l'etape dit « Panneau, au hall », et la zone de lecture couvre toute l'enseigne (colonnes 2 a 13) au lieu de 4 cases cachees.
- Commentaires PROVISOIRE retires de `lire_le_panneau.asm`, `carnet_de_liaison.asm`, `mou-08.txt`. Le « Maman » des bulles est la decision de l'auteur (17 novembre), pas un provisoire.
Aucun « PROVISOIRE » n'est visible a l'ecran (mesure : grep dans donnees/textes, missions, ecrans, scripts ; il n'y en a que dans des commentaires).
Mesure : retirer le declencheur de la mairie fait echouer le test (2 verifications + 1 erreur).

Non corriges, demandent un ticket moteur ou de dessin (bloquant pour le joueur : non, sauf mention) :
- Les interieurs INT-04 (mairie), INT-05 (boulangerie), INT-06 (ecole) n'existent pas (ticket de dessin et d'ecran). Bloquant : non, la porte le dit maintenant.
- La voiture de BOURG-01 n'a pas de script : A ne dit rien (c'est un decor). Bloquant : non.
- BOURG-11 (la fresque) et BOURG-15 (la guinguette) sont des cul-de-sac de decor, sans personne ni texte. Bloquant : non.
- Les notes de mission ne s'affichent jamais ; la page Carte ; l'ecran de fin d'episode coupe a 16 caracteres (d'ou la regle des 16) ; deux Malo : deja dans `docs/reprise.md`, section 5. Bloquant : non.
- Mission d'essai numero 39 (`donnees/missions/essai39.txt`, « PROVISOIRE T63 ») : jamais atteinte a pied (aucun ecran ne la lance). Bloquant : non.

## 3. Masque pour le livre public (`tools/solution/site.py`)
Le dessin du parvis montre « ROMAIN ROLLAND » (enseigne de droite) ; deux boites de dialogue disent le meme nom (« COLLEGE / ROMAIN ROLLAND / Plessis-Robinson » et « COLLEGE ROMAIN ROLLAND. C'est le bon panneau »).
- Le generateur repeint ces zones dans les COPIES du site seulement (`docs/archive/captures-solution` n'est pas touche, verifie par `git status`).
- Modeles : `tools/solution/masques/*.png`. Detection par le contraste encre / fond de la zone, pas par un nom de fichier.
- Mesure : 8 captures montrent l'enseigne (taux 1,0 ; les autres captures au plus 0,14), 1 capture chaque boite (les autres boites au plus 0,47). Seuil de masquage 0,9, seuil d'echec 0,6.
- Le generateur ECHOUE si une capture copiee contient encore une zone (mesure : masquage desactive -> ERREUR qui cite les 8 captures).
- Regarde avant/apres : `derriere_la_grille/03-etape.png` (enseigne + boite, le heros devant l'enseigne reste visible) et `le_bon_chemin/03-panneau.png`.
- Ajoute sans demande : le masquage des 2 boites de dialogue (le nom y etait aussi, mesure par OCR sur les 125 captures).
- Non verifie : une capture prise a une autre heure du jour (palette differente) serait detectee par le contraste, mais aucune n'existe dans le livre.
- Dependance : site.py a maintenant besoin de Pillow (deja requis par le jeu).

## 4. Livre
`docs/solution` : « 3 · La rentrée » (README + 4 pages), les noms de badges (objets.md), la page « Lire le panneau » (panneau au lieu d'affiche). Capture `lire_le_panneau/02-offre.png` refaite par `tools/solution/captures.py lire_le_panneau` ; site regenere.

## Verifications
- `make clean && make` : OK. `verifier.py` : NUMEROS COHERENTS.
- Suite complete en 4 tranches (`tranche.py`, jamais un seul `make test`) : 191 + 213 + 220 + 202 = 826 tests, 0 echec (mesure, le 25 novembre 2026).
- `make test-wram WRAM=FF` sur les modules touches (finitions, episodes, collection, bourg, b3, college) : 92 tests, 0 echec (mesure).
- Non verifie : la cartouche n'a pas ete essayee sur un vrai Game Boy ni a la main par un humain ; tout est joue par PyBoy.
