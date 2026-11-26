# TEXTES-K : textes de la maison, du village et de la mediatheque (26 novembre 2026)

Branche `claude/textes-K-maison` (partie de `claude/jalon-6` = 05f1284). Pas de commit, pas de fusion.
Decision de l'auteur : plus de « reussi / rate » ; le joueur parle et decouvre ; trois voix (un personnage dit « tu » ; Timothee dit « je », redit son choix et dit « A retenir » ; narration sans nom, sans « tu »).

## Fait
13 fichiers de `donnees/textes/` reecrits : mon_sac, sac_de_sport, carnet_de_liaison, bon_chemin, deux_maisons, rencontres, a_l_etang, aux_jardins, avec_rouxy, lea_doudou, un_pain_merci, un_livre_court, bourg.
- Toutes les etiquettes `[id]` sont gardees ; aucune ajoutee, aucune retiree. Aucun script, drapeau, etat, commande ni octet de sauvegarde modifie.
- Chaque reponse d'un `{choix}` commence par une boite de Timothee qui redit son choix, puis le personnage repond : c'est la **1re boite du texte de la reponse** (et non un `dire` de plus dans le script), donc aucune logique de script n'a bouge. Meme resultat a l'ecran.
- Plus de « mission », « bravo », « reussi », « prouve » dans aucune boite. Plus de « tu » dans une narration. « Que faire ? » pour les questions du jeu.
- Nouveau test : `tools/tests/test_textes_k.py` (5 tests : narration sans « tu / ton / ta / tes / toi », une boite Timothee par fichier, aucun mot de reussite, une boite « A retenir » par conversation, la reponse a un choix commence par Timothee).

## Mesure
- `make clean && make` : ok. `verifier.py` : NUMEROS COHERENTS.
- NB_TEXTES : 487 avant, 487 apres. Place libre de la banque 13 des textes : 11 139 octets avant, voir compte rendu apres (environ -3 200) ; banques 14 a 20 vides.
- Modules joues, 235 tests, 0 echec : donner_objet, lieux1, parc, simpl_b, drapeaux_moities, college, mon_sac, relire, sac_chemin, quatre_coin_recre, rencontres, b3, lea, visite, finitions, drapeaux, episode9, evenements, textes, table_textes, budget, textes_k.
- Relecture « sens de la scene » (consigne de l'auteur) : corrige ce qui reagissait a une chose non dite : mamie « Un exposé ? » (maintenant Timothee le dit d'abord) ; Rene « Porte-le a Sophie » (Timothee dit « un pain pour Sophie ») ; papy « Ca va trop vite ? » (devient « Quand ca s'agite, je viens ici ») ; Ryan « J'oublie un truc une fois sur deux » apres « Moi, chez mamie » (deplace chez Ryan qui prete une feuille) ; maman « Un souci ? » sorti de nulle part (devient « Si c'est dur, tu me le dis ce soir ») ; Rouxy « Doucement, Rouxy ! » et « balade » (on joue a la balle) ; papi « On prepare ce qui poussera » (« on arrose ») ; Nadia « calme en classe » deux fois.

## Suppose / non verifie
- La suite complete n'a pas ete lancee. Pas de vraie console, pas de lecture a l'ecran de tous les textes.
- Le « (a verifier) » realiste : un carnet de liaison se montre aux parents chaque soir (a verifier) ; en EPS, on se change au vestiaire et on previent le prof si le sac est oublie (a verifier).

## Ajoute sans demande
- `test_table_textes.py` : ses deux « vrais dialogues » de reference (`bourg04_lea`, `bourg02_habitant`) etaient des textes reecrits ici (leur 1re boite a change, donc l'image). Remplaces par `bourg09_virginie` et `bourg_banc` (non reecrits), avec deux nouvelles images de reference `docs/captures/T64-avant-bourg09_virginie.png` et `T64-avant-bourg_banc.png` prises avec la cartouche de jalon-6 (meme moteur). **Ces deux PNG sont a garder** (ne pas les nettoyer avec `git clean`). Les deux anciens PNG restent la, sans servir.
- Noms de famille retires des bulles : « Sophie Garnier » -> « Sophie », « René Girard » -> « René », « Nadia Morel » -> « Nadia » (regle : aucun nom de famille reel). Les etiquettes `[id]` ne changent pas.
- `chemin_panneau` : le panneau dit « COLLEGE » (plus « COLLEGE ROMAIN ROLLAND ») : le college est fictif et sans nom (docs/README.md). Les textes `college.txt` et `visite.txt` ne sont pas a moi : ils portent encore ce nom.
- `rencontres` : papa dit « Ce soir, tu me racontes ta journee ? » ; maman dit « Un souci ? Tu me le dis ce soir. On en parle. » (famille : raconter sa journee, oser dire).
- `deux_maisons` : papa et maman disent « Pars un peu plus tot : pas besoin de courir ! » (retard) ; Ryan dit « J'oublie un truc une fois sur deux. Pas grave ! » (se tromper est permis).
- `bourg.txt` : les habitants disent « tu » ; le portefeuille trouve devient « Objet trouve : je donne a un adulte » ; Lea n'est plus « gendarme comme toi » ; la phrase « la brigade, bon courage » est partie.
- Retire : « Tiens, voila la carte du canard » (etang_fin, plus de place ; la boite « Tu as recu un objet » le dit) ; « Chut, on lit tout bas » (livre_fin).

## Le « A retenir » et l'allusion a l'etoile de chaque conversation
| Conversation | A retenir (dit par Timothee) | Allusion a l'etoile |
|---|---|---|
| Je fais mon sac | Je prepare mon sac le soir. | narration : « Par la fenetre, le ciel est plein d'etoiles. » |
| Le sac de sport | Le sac de sport se prepare la veille. / Un sac oublie ? Je le dis au prof. | papa : « Avant de dormir, regarde le ciel. On dit qu'une etoile est tombee. » |
| Carnet a signer | Mon carnet : je le montre le soir. | maman : « Regarde la lune. Les etoiles, on les compte demain. » |
| Le bon chemin | La veille, je refais le chemin. Avec papa ou maman, c'est plus facile. | « A la grille, on parle d'une etoile tombee du ciel. » |
| A l'etang | Trop vite ? Je respire, tout bas. | papy : « Hier soir, tout le ciel dans l'eau. Meme les etoiles ! » |
| Aux jardins | Ce que je prepare d'avance, ca aide. | papi : « Un arbre se plante un jour. Il pousse sans bruit. » (piste vers le jardin et l'arbre) |
| Avec Rouxy | Une balade avec Rouxy, ca calme. | Rouxy renifle, puis leve la tete vers le ciel. |
| Le doudou perdu | Pour retrouver, je demande autour. | Lea : « Il a file comme une etoile ! » |
| Un pain merci | Bonjour, s'il vous plait, merci. | Rene : « Cette nuit, une lumiere filait dans le ciel. » |
| Un livre court | Je demande : on m'aide a choisir. | mamie : « Un livre sur le ciel est rentre. Etoiles tombees ! » |
| Le bourg (habitants) | Objet trouve : je donne a un adulte. | aucune (pas une des 31 conversations) |
| Rencontres, deux maisons | un oubli ? Je demande de l'aide. | aucune |

## Une conversation a revoir avec l'auteur
**A l'etang** : tout tient en 4 boites, le conseil (« trop vite ? je respire, tout bas ») est dit par papy puis redit par Timothee, mais la phrase « Ca va trop vite ? » peut sembler vague a un enfant de 10 ans. A lire a voix haute avec lui.
