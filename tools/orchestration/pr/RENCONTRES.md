# RENCONTRES : papa et maman sur la carte (25 novembre 2026)
## Ce que ca apporte
Timothee, seul heros jouable, croise son papa (en civil) dans la rue du college et sa maman dans le square devant chez elle : un court echange chacun, repetable, sans aucun drapeau. Rouxy avait deja sa rencontre au parc : rien ajoute pour lui (voir plus bas).

## Fichiers
- `donnees/textes/rencontres.txt` (4 textes), `donnees/scripts/rencontres.asm` (`Script_RencontrePapa`, `Script_RencontreMaman` ; deux `dire` puis `fin`, banque 33, aucune macro de plus).
- `donnees/ecrans/mou-03.txt` : une ligne `perso croise_gendarme 6 8 regard=droite script=RencontrePapa` (pelouse de gauche, contre la rue qu'on suit en montant).
- `donnees/ecrans/mou-02.txt` : une ligne `perso croise_educatrice 11 7 regard=bas script=RencontreMaman` (a droite de la maison, au-dessus du dallage).
- `tools/tests/test_rencontres.py` (3 tests). Captures montrees : `docs/archive/captures-rencontres/` (4 images agrandies x3).
- Rien dans `src/`, `tools/` (hors le test), `donnees/drapeaux.txt`. Aucun objet, aucune commande, aucun etat, aucune banque, aucune tuile, aucun dessin.

## Rouxy : pas de nouvelle rencontre
Rouxy est DEJA au parc (BOURG-13, `croise_rouxy`, `Script_ParcRouxy`) : il offre la mission 5 « Avec Rouxy », puis repond `parc_ordinaire` sans etat, a l'infini. Les jardins (BOURG-16) et l'etang (BOURG-14) ont deja un jeu de personnages « ville » (Jacques, Pierre) : un seul jeu par ecran, donc pas de place pour Rouxy. Un second Rouxy au parc ou a la guinguette (BOURG-15) ferait doublon. Les recoins muraux de Rouxy ne sont pas touches. Son parcours a pied est teste par `test_parc.py`.

## Pourquoi ces lieux
Papa : MOU-03, la rue du college, carrefour des deux trajets, sur le chemin du parvis (« village voisin » exclu : `test_croisements` interdit un heros croise dans un ecran de `donnees/village.txt`). Maman : MOU-02, le square. Pas de lieu de travail dessine : « Je pars au travail » suffit, sans dire lequel. BOURG-12 (arret du T10) aurait ete plus « pres du travail » mais Jean-Claude y a deja le jeu « ville ».

## TOUS les textes (a relire par l'auteur)
```
[rencontre_papa] Papa
Salut, Timothée !
Je fais une petite
course par ici.
---
Regarde bien des
deux côtés avant
de traverser.

[rencontre_papa_re] Timothée
Promis, papa !
À bientôt !

[rencontre_maman] Maman
Coucou, Timothée !
Je pars au travail
dans un instant.
---
Amuse-toi bien !
Je t'embrasse.

[rencontre_maman_re] Timothée
Bon travail,
maman !
```

## Mesure (mesuré)
- `make clean && make` : sans erreur. `verifier.py` : NUMEROS COHERENTS.
- `test_rencontres.py` : 3 tests, 0 echec. Deux PARCOURS A PIED depuis le parvis MOU-05 (par le bord sud vers MOU-03 ; puis par le bord est vers MOU-02), on parle deux fois, on compare les 32 octets de drapeaux propres, les 32 communs et la mission en cours avant/apres : identiques. Un test des textes : lignes <= 18, aucun mot de gendarmerie, de sante ou de vie privee.
- « On retire le changement, le test echoue » : sans la ligne `perso croise_gendarme` de MOU-03, `le personnage (6, 8) n'a pas parle` (1 echec sur 3). Ligne remise.
- Modules lies (rencontres, croisements, chemin, acces_bourg, parc, ecran, habitants, budget) : 68 tests, 0 echec.
- Suite entiere en 4 tranches de modules (deux a la fois, 2 coeurs) : 239 + 185 + 200 + 166 = 790 tests (787 + 3 nouveaux), 0 echec.
- `lint_gbc_dialogue` : les lignes sont bonnes (il refuse seulement la ligne d'en-tete `[nom] Locuteur`, lue comme du texte, et plus de 4 boites en un seul appel : j'ai passe les corps sans en-tete). Captures REGARDEES : papa et maman dans leur ecran, les deux boites : lisibles.

## Suppose / non verifie
- Pas essaye sur une vraie console. Textes non relus par l'auteur.
- Realisme (a verifier) : le dessin `croise_gendarme` est un homme tete nue, haut bleu clair : lu comme « en civil » ; maman en haut blanc. Un parent qui croise son enfant dans la rue du quartier.
- « Je t'embrasse » (maman) : doux, a valider par l'auteur. « À bientôt » (Timothee a papa) : neutre.

## Ajoute sans demande
- Un test des textes (longueur, mots interdits) en plus des deux parcours.
- Aucune autre modification.
