# SIMPL-D : « Le doudou perdu » et « Un pain merci » en 3 etapes au plus (26 novembre 2026)

Branche `claude/simpl-D-lea`. Pas de commit, pas de fusion. Seuls `donnees/` et les tests de ces deux missions ont bouge (rien dans `src/`, rien dans `tools/` hors `tools/tests/`).

## Ancien -> nouveau parcours
- **Le doudou perdu** : Lea (Oui/Plus tard) -> Sophie -> Rene Girard -> Pompon -> Lea (5 etapes)  ->  **Lea (elle lance en parlant, sans question) -> Pompon dans l'herbe (BOURG-01) -> Lea** (3 etapes). Pompon apparait des que Lea a parle. Sophie et Rene bavardent librement (un indice, aucun point, aucun drapeau, aucune condition).
  Indice (3e passage chez Lea sans avancer, avant son rappel) : « Sors de la place / par le sud, puis / va tout a gauche. » puis « Pompon est dans / l'herbe, pres du / sentier. Cherche ! » (`lea_indice`), puis `aller` vers le rappel normal.
- **Un pain merci** : Sophie (Oui/Plus tard) -> Rene (phrase a choisir) -> Sophie (3 etapes)  ->  **Sophie lance en parlant (sans question) -> Rene donne le pain, phrase a choisir (3 reponses, toutes bonnes) -> retour Sophie** (3 etapes).
  Indice (3e passage chez Sophie sans pain, avant son rappel) : « Sors de la place / par le sud. Rene / t'attend la-bas. » (`pain_indice`), puis `aller` vers le rappel.

## Fait
- `donnees/scripts/doudou_perdu.asm`, `perso_sophie.asm` (aiguillage : en cours / finie / autre mission = « On change de mission ? » / sinon lance), `un_pain_merci.asm` (relance). `perso_girard.asm` : inchange (Girard donne le pain quand `pain_pris`, sinon le Girard d'avant ; l'indice de la brigade est un autre script).
- Textes : `lea_doudou.txt` (5 textes retires : lea_offre, lea_offre_non, lea_cherche, lea_sophie_deja, lea_girard_deja ; `lea_debut`, `lea_rappel` reecrits ; `lea_indice` neuf), `un_pain_merci.txt` (pain_offre, pain_offre_non retires ; `pain_debut` reecrit ; `pain_indice` neuf).
- Carnet `doudou.txt` : 3 etapes (« Lea, la place », « Pompon, l'ouest », « Rendre a Lea »), notes 1 a 4 remises dans l'ordre. `un_pain_merci.txt` (mission) : inchange (3 etapes deja).
- Points : doudou 1 (Lea) + 1 (Pompon) + 2 (Lea) = 4 ; pain inchange (1 + 2 + 1). Numeros de mission, drapeaux, nombre de missions (31), seuil 22/31 : inchanges. `lea_plus_tard`, `lea_sophie`, `lea_girard`, `pain_plus_tard` ne sont plus poses par personne (un drapeau ne se retire pas).
- Tests : `test_lea.py` (parcours en 3 etapes, Sophie/Rene libres, 2e reponse, indice a la 3e relance, finir avec Pompon, une seule mission a la fois), `test_episode9.py` (parcours du pain, Sophie lance + indice a la 3e relance), `test_drapeaux.py` (1re parole de Lea = `lea_debut`).

## Verifie (mesure)
- `make clean && make` : cartouche fabriquee ; `verifier.py` : NUMEROS COHERENTS.
- `test_lea` (8 tests), `test_episode9`, `test_drapeaux` : tous bons. Autres modules : voir le compte rendu.
- Captures regardees : `lea-debut.png` (3 lignes lisibles), `pain-2-sophie-offre.png` (devenue le debut de Sophie).

## Non verifie (suppose)
- Pas d'essai sur console reelle. Les captures de `docs/solution/` ne sont pas refaites (page non touchee ; `tools/solution/captures.py` cite encore Sophie/Rene a l'etape 2 du doudou : il faudra le mettre a jour, c'est dans `tools/`).
- Une partie sauvee en plein doudou (Lea a deja parle, Rene pas encore) : Lea remet Pompon au sol au rappel ; non joue sur une vraie sauvegarde d'avant.

## Ajoute sans demande
- Lea remet `lea_au_sol` au rappel (securite : jamais de blocage). Sophie, tant que la mission du pain n'est pas finie et sans autre mission en cours, lance le pain meme si on voulait seulement lui parler : voulu par la decision.

## A decider (non fait)
- `docs/solution/doudou_perdu.md` et `un_pain_merci.md` parlent encore de « Reponds Oui » et de Sophie/Rene a l'etape 2 : a regenerer.
- Limite connue de `relance` : un seul compteur par ecran (Lea et Sophie sont sur BOURG-04 : si on alterne les deux, le compte est partage ; sans effet car une seule mission a la fois).
