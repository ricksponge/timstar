# TEXTES-H : douze conversations de l'ecole, en trois voix (26 nov. 2026)

Branche `claude/textes-H-ecole`. Ni commit, ni fusion. Contenu seul : `donnees/textes`, `donnees/scripts`, `tools/tests`. Aucun drapeau, etat, commande, octet de sauvegarde de plus.

## Fait
Douze fichiers de textes reecrits : oser_demander, a_qui_parler, le_plan_du_hall, karate, ma_permanence, recreation, quatre_adultes, mot_de_retard, trois_portes, cahier_oublie, lire_le_panneau, premier_plateau. Toutes les etiquettes `[id]` gardees ; 11 ajoutees (les `*_retenir`, `karate_timo_oui`, `karate_timo_plus_tard`). Voix : personnage (« tu »), Timothée (« je », il redit son choix en 1re boite de la reponse, ou par `dire` pour le karate), narration `@` sans « tu ». Plus de « mission », « bravo », « reussi », « prouve ». Scripts : seulement des `dire` ajoutes (un par conversation, avant la fin), aucune logique changee.

## Mesure
- `make clean && make` ok ; verifier.py : NUMEROS COHERENTS.
- NB_TEXTES 487 -> 498. Textes + table : 37 816 -> environ 40 000 octets (+2,1 Ko, banques 11 a 13 ; la banque 13 n'est remplie qu'a moitie, banques 14 a 20 vides).
- Tests passes (0 echec) : textes, table_textes, budget, textes_h (nouveau : narration sans « tu », une boite Timothée et un « A retenir », aucun mot de reussite), paquet_a (+a3_a9), aiguillage, b3, episode9, karate, lieux1, ordre_libre, relance, quatre_coin, simpl_b, visite, simpl_melange, finitions, lea, college, parc. Pas la suite complete.
- Tests mis a jour (noms lus dans les fichiers, nombre de textes ajuste) : aiguillage, b3, episode9, karate, lieux1, ordre_libre, relance, paquet_a, paquet_a3_a9.

## Suppose / non verifie
Rien vu a l'ecran (pas de capture). Les usages d'ecole (prenom sur le sac mis a part) : demander de repeter, lever la main, la vie scolaire donne un mot : usages courants, pas le reglement d'un college (à vérifier). Les lieux (« en haut a droite », « escalier a droite ») viennent des cartes.

## Ajoute sans demande
Echos de Timothée dans `perm_*` (le « Oui / Plus tard » est dans une macro : l'echo est la 1re boite de la reponse). `plan_bureau` : une boite Timothée. Karim (a_qui_parler) porte l'allusion d'etoile, car Samia n'est pas toujours visitee.

## « A retenir » (Timothée) et allusion a l'etoile
- oser_demander : « Bonjour, ce que je cherche, merci. Je peux redemander. » / Karim : on lui a demande ou une etoile est tombee (episode 4).
- a_qui_parler : « Salles : Karim. Carnet : Samia. Calme : Lise. » (parler_fin) / Karim : Samia a vu une etoile tomber.
- le_plan_du_hall : « Sur un plan, je cherche d'abord ou je suis. » / Karim : une etoile et un arbre dessines sur le plan (ep. 9).
- karate : « Au college, il y a des clubs. Je peux en essayer un. » / le prof de Karim a vu une lumiere tomber.
- ma_permanence : « En permanence, je peux travailler, lire ou demander. » / etoile dessinee au-dessus d'un arbre sur la table (ep. 7).
- recreation : « En recre, je peux demander a jouer, ou rester au banc. » (recre_fin) / Karim : une etoile serait tombee au parc.
- quatre_adultes : « Samia : le carnet. Karim : la route. Lise : le calme. Mme Chartier : mon cours. » (quatre_fin) / Mme Chartier : etoiles filantes.
- mot_de_retard : « En retard, je vais a la vie scolaire, puis j'entre. » + papa ou maman m'aide a arriver a l'heure / Samia : on a beaucoup regarde le ciel.
- trois_portes : « Si je doute, je lis la plaque. Ou je demande. » / Hugo a reve d'une etoile sur la porte.
- cahier_oublie : « Un oubli ? Je leve la main, ou je demande au voisin. » / l'autocollant d'Octave est une etoile.
- lire_le_panneau : « Ma classe change ? Je lis le panneau. Si je ne comprends pas, je demande a Karim. » / « Club etoiles : jeudi ».
- premier_plateau : « Au self, je prends mon temps. Je peux demander : c'est quoi ? » / Lila : un eleve a vu une lumiere filer.

## Phrases jugees incoherentes et corrigees (relecture « scene »)
- a_qui_parler : Karim et Lise envoyaient vers Samia « a la grille » alors qu'elle est dans le hall pendant la conversation -> « Samia est la ».
- recreation : Agathe demandait « Tu veux jouer ? » puis Timothée « Je peux jouer ? » (doublon) -> Agathe dit seulement « On joue a chat ».
- lire_le_panneau : la voix disait « Le panneau disait vrai » (elle ne sait pas que Timothée l'a lu) -> « Installe-toi, on commence ».
- cahier_oublie : Octave devinait « Pas de cahier ? » sans que Timothée l'ait dit -> Timothée parle d'abord.
- mot_de_retard : Samia demandait « Pourquoi ? » (le ciel) sans suite ; « papa ou maman » sortait de nulle part -> reformule.
- le_plan_du_hall : « une etoile, la » (ou ?) -> « Sur ce plan ».
- Les allusions d'etoile sont introduites par « Au fait » / « Ces jours-ci » pour ne pas tomber du ciel.
- Bug de mon propre ecrit corrige : une boite sans `@` reprend le locuteur du texte ; les echos sont donc faits avec le texte au nom du personnage et la 1re boite `@ Timothée`.

## A revoir avec l'auteur
`a_qui_parler` : 9 reponses d'adultes imposees par le script (3 situations x 3 adultes) ; elles sont plus courtes et distinctes, mais la conversation reste longue. Aussi : le « A retenir » n'a pas d'entete visible (comme les trois modeles valides).
