# TEXTES-J : college.txt, visite.txt, propositions.txt reecrits dans les trois voix (26 novembre 2026)

Branche `claude/textes-J-visite` (partie de `claude/jalon-6`, 05f1284). Pas de commit, pas de fusion. Ni `src/`, ni `tools/` hors `tools/tests/`, ni script.

## Fait
- `donnees/textes/college.txt` (32 textes), `visite.txt` (28), `propositions.txt` (9) : meme nombre d'etiquettes, aucune retiree (NB_TEXTES 487 avant et apres).
- Trois voix : personnage (« tu »), Timothee (etiquette `Timothée`, « je »), narration (`@` seul, aucun « tu »). Apres chaque `{choix}` qui a une suite, la suite
  COMMENCE par une boite de Timothee qui redit sa reponse (la boite est dans le texte de reponse : aucun script touche). Fin de conversation : boite de Timothee a la 1re personne.
- Retire : « mission » (sauf commentaires de scripts, pas a moi), « bravo », « reussi », « prouve », « infirmerie » (A03 devient « un adulte qui aide »), « le college est reel » (4 fois).
- Nouveau : `tools/tests/test_textes_j.py` (5 tests : etiquettes gardees, narration sans « tu », Timothee sans « tu », aucun mot interdit, suites de choix qui commencent par Timothee).

## Mesure
- `make clean && make` : ok. NB_TEXTES 487 -> 487. Boites : 782 apres (avant : 728 dans l'audit, tous fichiers ; non remesure ici).
- Place libre des banques de textes (octets) : banque 11 : 172 -> 49 ; banque 12 : 25 -> 77 ; banque 13 : 11 139 -> 8 595 ; banques 14 a 20 : vides. Les textes pesent environ +2,6 Ko.
- `verifier.py` : NUMEROS COHERENTS.
- Modules joues, 0 echec : test_textes_j, test_visite, test_cinq_lieux, test_college, test_ordre_libre, test_textes, test_table_textes, test_budget, test_paquet_a3_a9, test_simpl_a, test_defauts, test_lea. Un test a echoue au premier passage (`test_visite` exige « tout le monde / personne / premiere fois » dans Ryan) : texte corrige, pas le test.
- Une capture regardee (panneau du parvis) : lisible. Les captures des tests sont restaurees (`git checkout`).

## Suppose (non verifie)
- Les conseils (« tu repetes ? », sac et prenom, plateau, vie scolaire pour tout) sont des usages courants de college, pas le reglement de CE college (a verifier).
- Je n'ai vu a l'ecran que le panneau ; les boites de Timothee (nom « Timothée » dans le cadre) ne sont pas regardees une a une.
- Pas de suite complete lancee (consigne) ; pas de test des textes d'autres chantiers.

## Ajoute sans demande
- Textes d'accueil que d'autres conversations disent en premier mot (`college_hugo_couloir`, `college_chartier_classe`, `college_lila_self`, `college_karim_hall`) : reecrits aussi. Seul celui de Mme Chartier a une boite de Timothee en plus (« Pas compris ? Je peux demander de repeter. ») ; elle suit l'accueil et precede le script de `cahier_oublie` : a relire avec ce chantier.
- Une phrase de plus dans des textes de college : Agathe (cantine), Louane (respirer, vie scolaire), Samia (« la vie scolaire, c'est pour tout »).

## Ce que chaque conversation fait retenir (boite de Timothee) et allusion a l'etoile
| Conversation | A retenir (Timothee, « je ») | Etoile |
|---|---|---|
| Passer la grille (visite) | Grille, cour, deux portes ; si je ne sais pas, je demande a Samia ou a Malo ; sur le plan je cherche d'abord ou je suis | Ryan : « Ma mamie dit qu'une etoile est tombee par ici. » |
| Les cinq lieux (visite) | Un plan m'aide a trouver mon chemin ; pour tout, je vais d'abord a la vie scolaire ; au self je peux demander | Lila : « Ici, tout le monde parle d'une etoile tombee du ciel. » |
| Parvis, Louane (college) | J'ai peur ? Je le dis a la vie scolaire ; un peu de peur c'est normal, je respire ; un copain a peur, je lui parle | aucune (rentree) |
| Grille, Samia | Je montre mon carnet et je le garde ; si je ne sais pas, je demande d'abord a la vie scolaire | aucune |
| Cour, Malo et Agathe | Gauche le hall, droite le self ; je lis les panneaux, a la cantine je peux demander | aucune |
| Hall, Karim | A12 = batiment A, premier etage, porte 2 ; la vie scolaire c'est pour tout ; sur un plan je cherche ou je suis | aucune |
| Couloir, Lise | Perdu : je demande a un adulte ; je cherche d'abord, sinon je demande ; Lise est dans le hall | Lise : « une etoile au mur » (texte d'avant, garde) |
| Classe, Mme Chartier et Octave | Pas compris : je demande de repeter ; un voisin c'est quelqu'un a qui demander ; je choisis ma place | aucune |
| Bureau de Lise | L'agenda m'aide a trouver ma salle ; trop de bruit : chez Lise et je respire ; je peux passer dire bonjour | « Cherche l'etoile au mur » (texte d'avant, garde) |

## Ce qui n'a pas pu etre fait sans toucher aux scripts
- « Oui » (Oui, je t'ecoute / Oui, je viens / Oui, bien sur / Oui, allons-y) : le script enchaine directement sur la mission sans texte de reponse, donc pas de boite de Timothee qui redit « Oui ». Il faudrait un `dire` de plus dans `perso_karim.asm`, `perso_samia.asm`, `perso_louane.asm` et `src/scripts_visite.asm` (Malo). Pour « Plus tard », la boite est faite (offre_*_non).
- Les « A retenir » du carnet (`donnees/missions/*.txt`, bilans « Bravo ») ne sont pas a moi.

## A trancher par l'auteur
1. Le panneau dit « COLLEGE ROMAIN ROLLAND / Plessis-Robinson » (`college_panneau`, `visite_panneau`) alors que le README dit « college fictif et sans nom ». Je n'ai pas tranche.
2. « A03, un adulte qui aide » sur le plan : accepte a la place d'« infirmerie » ? (la donnee `DR_VISITE_INFIRMERIE` garde son nom, ce n'est pas un texte).
3. La boite de Timothee « a retenir » n'a pas d'en-tete (comme les trois modeles de l'audit) : on la reconnait a son nom. Faut-il un signe (coche) ?
4. Samia dit « Les CM2 ... » puis « Demande-moi ! » : le groupe puis Timothee, en gardant le « tu » du personnage.
