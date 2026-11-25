# LEA : « Le doudou perdu » (mission 2) devient la mission de TIMOTHEE (jalon 6, decision de l'auteur du 25 nov. 2026)

## Ce que ca apporte
Timothee est le seul heros jouable : la mission 2, ecrite pour le gendarme (enquete, comptes rendus a Marchand), est reecrite pour lui. Il aide Lea, une petite
fille du village voisin, a retrouver son ours Pompon : Lea (BOURG-04) -> Sophie (BOURG-04) -> Rene Girard (BOURG-02) -> Pompon dans l'herbe (BOURG-01) -> Lea.
Aucune enquete, aucune police, aucun rapport. 12 boites sur le chemin normal (13 avec « Tu as recu un objet »), 15 textes en tout (rappels, « deja », « ordinaire »).
Aucune tuile neuve, aucun personnage neuf, aucun objet neuf. Numero 2 repris (aucun autre). Episode 8 de l'eleve (`eleve_08_au_grand_air`, 4e mission).
**Objet donne : `co_bille` (« La grosse bille », famille jouet, courant, commun)** : existant, jamais donne par un script (verifie dans ce depot ET dans les
chantiers /tmp/wt-* : aucun ne la nomme) ; `donner_objet` AVANT `fin_mission`. Le foot de Malo prend `co_ballon_foot`, pas la bille.

## Qui est sur quel ecran (un seul jeu de personnages par ecran, rien de change)
BOURG-04 : Lea + Sophie Garnier (jeu « place ») ; BOURG-02 : Rene Girard (« place ») + habitant (base) ; BOURG-01 : habitant + voiture + doudou (base) ;
BOURG-06 : Nadia (« ecole ») et INT-02 : Marchand + Collin ne servent plus a la mission (leurs scripts d'avant donnent leur texte ordinaire, les drapeaux doudou_* ne sont plus leves).
Le doudou de BOURG-01 (`perso doudou 16 6`) apparait quand `lea_au_sol` est leve (par Rene Girard), disparait quand on le ramasse.

## Fichiers (donnees/, tests, un fichier de src/ : une ligne)
- Ecrits : `donnees/scripts/doudou_perdu.asm` (banque 9 : `BANQUE_SCRIPTS`, comme la mission d'essai ; en banque 33 le test du panneau, qui echange des adresses de script sans changer de banque, ne marchait plus), `donnees/textes/lea_doudou.txt`.
- Modifies : `donnees/missions/doudou.txt` (reecrit : 4 points, 4 etapes, 4 notes, seuils 1 1, plage `lea_pris` a `lea_fini`), `donnees/drapeaux.txt` (a la FIN : 7 drapeaux `@propre eleve` lea_... + 2 drapeaux COMMUNS d'essai, voir plus bas),
  `donnees/ecrans/bourg-01.txt` (ligne du doudou : presence + script), `bourg-02.txt` (script de Girard), `bourg-04.txt` (scripts de Lea et Sophie) : seules les lignes `perso` et leurs commentaires,
  `donnees/episodes/essai.txt` (le doudou en sort), `donnees/episodes/aventures.txt` (le doudou entre dans l'episode 8), `src/script_eleve.inc` (UNE ligne `aiguiller DR_LEA_PRIS, DR_LEA_FINI` dans `autres_missions`).
- Non touches : vestiaire (38, MOU-07, perso_malo), `donnees/scripts/*` des autres missions, bourg-16, tout `src/` sauf la ligne ci-dessus.

## Le gendarme : l'episode d'essai
L'episode d'essai `essai_moteur` n'a plus le doudou. Pour que les tests du moteur (episodes, rejeu, reprise) gardent une episode a DEUX missions dont une a plage de drapeaux, il prend
`derniere_place` (mission d'essai 39, deja dans les donnees) en premiere position (39 puis 24 : l'ordre n'est toujours pas celui des numeros). Pour cela `essai39.txt` recoit
`drapeaux essai_rejeu_pris essai_rejeu_fini` et `depart BOURG-04 6 8`, et `drapeaux.txt` deux drapeaux COMMUNS `essai_rejeu_*` (ajoutes a la fin). **Aucun numero de mission pris.**

## Mesure (mesure)
- `make clean && make` : sans erreur. `verifier.py` : NUMEROS COHERENTS (0 erreur).
- `tools/tests/test_lea.py` (nouveau, 6 tests) : le parcours entier A PIED depuis le parvis MOU-05 (station, Grande Rue, liaison BOURG-16 -> BOURG-02, place, rue, brigade, retour) sans teleportation entre ecrans : offre, rappel, Sophie, Girard, Pompon (choix), retour, Lea,
  objet recu (« Tu as recu un objet »), ecran de fin, coffre, mission finie niveau 3, compteur 1/26, textes d'apres ; Sophie facultative et 2e reponse ; Lea qui encourage ; « Plus tard » puis « Oui » ; les 13 autres missions en cours bloquent l'offre ; le doudou en cours bloque papy Pierre.
- Controle « on retire le changement, le test echoue » (mesure) : sans `donner_objet` -> le parcours echoue ; sans `poser DR_LEA_AU_SOL` -> 2 tests echouent ; sans la ligne de `autres_missions` -> `test_ordre_libre.test_la_garde_couvre_toutes_les_missions_de_l_eleve` et le test « une autre mission en cours » echouent.
- `lint_gbc_dialogue` : OK sur les 5 textes a plusieurs boites (essayes un par un, le serveur compte un texte a la fois) ; mon script Python a verifie les 18 signes de TOUS les textes.
- Captures REGARDEES : offre de Lea, brigade avec Pompon dans l'herbe, boite de Pompon, ecran de fin (lisibles). `docs/archive/captures-lea/` (9 images x4).
- Suite entiere : voir le rapport (tranches).

## Tests existants changes (ils etaient ecrits pour le gendarme)
- `test_doudou.py` : les 7 tests de la mission du gendarme sont RETIRES (ils jouaient l'enquete) ; les outils de marche (`marcher`, `parler`, `sortir`...) restent, 4 autres modules les importent. Remplace par `test_lea.py`.
- `test_episodes.py` (M1/M2 = derniere_place, panneau), `test_rejouer.py` et `test_reprise.py` (l'episode d'essai : derniere_place puis panneau ; la partie « Lea donne la mission au depart » retiree : le doudou n'est plus au gendarme).
- `test_carnet_pages12.py` : le doudou n'a plus que 4 etapes (« Etape 2/4 », 4 cases pour Rouxy, derniere etape = 4).
- `test_drapeaux.py` : Lea propose maintenant (texte `lea_offre`), puis `lea_rappel` ; le drapeau « Lea vue » de T17 n'est plus leve par personne.
- `test_missions.py` : le panneau d'essai echange le script de Sophie : `Script_DoudouSophie`.
- `test_missions_libres.py` : le script des 26 missions de l'eleve fait 261 octets : la place libre testee passe de 0x100 a 0x200.
- `test_parc.py` : l'episode 8 a 4 missions (3, 4, 5, 2) ; le doudou est ajoute a la liste « une autre mission en cours ».

## Suppose / non verifie
- Les textes ne sont pas relus par l'auteur. Pas essaye sur une vraie console (PyBoy seulement).
- **A relire** : le batiment de BOURG-01 porte l'ecriteau « GENDARMERIE » (dessin existant). Pour Timothee c'est « le batiment a l'ouest » : aucun texte ne le nomme, mais l'enfant le voit.
- Realisme (a verifier) : une petite fille seule sur la place ; Sophie, la factrice, qui l'a vue le matin ; le boulanger qui sait qu'elle a couru vers le sentier de l'ecole ; Pompon tombe dans l'herbe (a l'ouest de la rue).
- Les 2 drapeaux communs `essai_rejeu_*` consomment 2 places dans la partie commune (limite connue : 48 communs ordinaires + evenements) : `make` accepte, `test_drapeaux*` passent.

## Ajoute sans demande
- Les 2 drapeaux communs `essai_rejeu_*`, `drapeaux` + `depart` dans `essai39.txt`, `derniere_place` dans l'episode d'essai (voir plus haut) : necessaires pour ne pas casser les tests du rejeu.
- Un choix de plus (« Je le secoue » / « Je file chez Lea ») quand on trouve Pompon ; Sophie est facultative.

## Reste inutilise (NON supprime)
- `src/scripts_doudou.asm` : tous les anciens scripts du gendarme (Script_Bourg04Lea, Script_Bourg04Sophie, Script_Bourg02Girard, Script_Bourg01Doudou, Doudou_Temoins) : plus aucun ecran ne les cite.
  `Script_Bourg06Nadia`, `Script_Int02Marchand`, `Script_Int02Collin` sont encore cites (BOURG-06, INT-02) : leurs branches « doudou » ne s'executent plus, ils disent leur texte ordinaire.
- `donnees/textes/doudou.txt` : tous les textes `doudou_*` du gendarme (+ `bureau_marchand`, `bureau_collin` qui servent encore).
- Drapeaux communs `doudou_*` (8) ; la mission d'essai `panneau_ecole` (24) et ses scripts : encore dans l'episode d'essai, inchangees.

## TOUS les textes (a relire par l'auteur) : `donnees/textes/lea_doudou.txt`

```
[lea_offre] Léa
Timothée ! J'ai
perdu Pompon, mon
doudou. Aide-moi ?
{choix}
> Oui, je t'aide
> Plus tard

[lea_offre_non] Léa
D'accord... Mais
reviens vite. Je
cherche Pompon.

[lea_debut] Léa
Merci ! Pompon est
un petit ours tout
rouge, bien usé.
---
Demande à Sophie
et au boulanger,
René. Je reste là.

[lea_rappel] Léa
Pompon est petit
et rouge. Va voir
Sophie, puis René.

[lea_cherche] Léa
Cherche bien dans
l'herbe à l'ouest,
près du sentier.

[lea_retrouve] Léa
Pompon ! Pompon !
Tu l'as trouvé !
Merci, Timothée !
---
Tiens, ma grosse
bille. Elle porte
bonheur !

[lea_ordinaire] Léa
Pompon, mon ours,
est perdu... Passe
me voir bientôt ?

[lea_fini] Léa
Pompon dort avec
moi. Merci,
Timothée !

[lea_sophie] Sophie Garnier
Léa et son ours ?
Vus ce matin, vers
la boulangerie.

[lea_sophie_deja] Sophie Garnier
Elle allait chez
René. Va le voir.

[lea_girard] René Girard
Léa ? Elle a pris
du pain, avec son
ours rouge.
---
Puis elle a couru
vers l'ouest. Va
voir dans l'herbe.

[lea_girard_deja] René Girard
Elle a couru vers
l'ouest. Regarde
dans l'herbe !

[lea_trouve]
Dans l'herbe, un
petit ours tout
rouge : Pompon !
---
Il est un peu sale
mais entier. Que
fais-tu ?
{choix}
> Je le secoue
> Je file chez Léa

[lea_trouve_a]
Hop, hop ! Plus de
poussière. Allons
voir Léa.

[lea_trouve_b]
Tu serres Pompon
et tu files. Léa
doit l'attendre !
```
