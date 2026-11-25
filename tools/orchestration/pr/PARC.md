# PARC : trois missions courtes de l'eleve dans le bourg (jalon 6)
## Ce que ca apporte
Trois missions de plus pour Timothee, dans trois lieux du bourg qui existaient mais n'avaient aucune parole : « À l'étang » (3, papy Pierre, BOURG-14),
« Aux jardins » (4, papi Jacques, BOURG-16), « Avec Rouxy » (5, le parc, BOURG-13). Aucune tuile neuve, aucun dessin neuf, AUCUN objet cree
(cartes/graines/autocollant existants : `co_carte_canard`, `co_gr_capucine`, `co_parc`, jamais donnes avant : ils sont aussi dans la pioche des coffres). Episode 8 de l'eleve : `eleve_08_au_grand_air`.

## Fichiers
- Missions : `donnees/missions/a_l_etang.txt` (3), `aux_jardins.txt` (4), `avec_rouxy.txt` (5). Scripts (banque 33) : `donnees/scripts/a_l_etang.asm`, `aux_jardins.asm`, `avec_rouxy.asm`. Textes : `donnees/textes/` du meme nom.
- Ecrans : `bourg-14.txt` (script sur Pierre + 1 declencheur), `bourg-16.txt` (script sur Jacques + 2 declencheurs : **ligne `perso jacques` modifiee, signalee**), `bourg-13.txt` (Rouxy `croise_rouxy` + 3 declencheurs de bancs).
- `donnees/drapeaux.txt` : 12 drapeaux propres a l'eleve, ajoutes a la fin (zone BIS, apres le foot : AUCUNE jonction traversee, les `reserve_jonction*` ne bougent pas). `donnees/episodes/aventures.txt` : episode 8.
- `src/script_eleve.inc` : TROIS lignes `aiguiller` dans `autres_missions` (demande par la consigne : une seule mission a la fois).
- Test : `tools/tests/test_parc.py` (13 tests). Captures : `docs/archive/captures-missions-parc/`.

## Rouxy : dessin de chien utilisable ?
OUI : `croise_rouxy` (le dessin d'ecran du cocker, deja PNJ dans INT-10). BOURG-13 n'avait AUCUN personnage (ni chien ni adulte) : Rouxy est donc seul sur l'ecran, un seul jeu de personnages. Aucun dessin cree.

## Mesure (mesure)
- `make clean && make` : sans erreur. `verifier.py` : NUMEROS COHERENTS. Banque des scripts 33 (3 sections de plus), aucun octet de plus en banque 0 (3 `aiguiller` dans la banque du script).
- `test_parc.py` : 13 tests, 0 en echec (33 s). Trois PARCOURS A PIED depuis le parvis MOU-05 (arret du T10, Grande Rue, Grand'Place, parc, puis etang ou bois) : offre (Oui), rappel, lieu (choix), 2e visite du lieu sans point, retour, objet recu AVANT l'ecran de fin, mission finie niveau 3, coffre, compteur 1 sur le total, texte « ordinaire » apres.
  Plus : « Plus tard » puis « Oui », « une autre mission en cours » (les 10 autres missions + les 2 autres du parc), les 3 reponses de chaque choix (et la rangee du bas des pousses, et les 2 autres bancs), textes (18 car., aucun mot medical), plage de drapeaux, episode 8 = missions 3, 4, 5.
- Controle « on retire le changement, le test echoue » (mesure) : sans `donner_objet` des trois missions -> le parcours de chacune echoue (Rouxy : 2 tests) ; sans la ligne `DR_PARC_PRIS` de `autres_missions` -> `test_ordre_libre.test_la_garde_couvre_toutes_les_missions_de_l_eleve` et les 2 tests « une seule mission » de l'etang et des jardins echouent.
- Suite entiere EN TRANCHES (5 tranches, 2 coeurs, ~12 min) : 4 tests existants tombaient, adaptes (le contenu a grandi, rien d'autre) : `test_carnet` et `test_sauvegarde` prenaient la mission 3/4 comme « case vide » (maintenant 6) ; `test_episodes` (8 episodes pour l'eleve, 16 vrais episodes en tout). Apres adaptation, rejoues : 0 echec. Les tranches 1 et 3 ont passe d'un coup, 0 echec. Non rejoue d'un seul bloc `make test`.
- Textes : `lint_gbc_dialogue` OK sur les trois textes de fin et le texte a choix de Rouxy (essayes un par un : le serveur compte un texte a la fois). Captures REGARDEES : entree du parc (Rouxy), boite de Rouxy, boite des canards, pousses, banc, boite de papy Pierre, ecran de fin. Lisibles ; les canards sont quatre (+ un cormoran) : le texte du compte le dit.
- `gendarme.gbc` et `docs/captures/*` restaures (git checkout).

## Suppose / non verifie
- Les textes ne sont pas relus par l'auteur. `check_continuity` non utilise (il ne lit pas ce depot).
- Pas essaye sur une vraie console. Les tests d'ecran se font a l'emulateur PyBoy.
- Realisme (a verifier) : Rouxy seul au parc, sans adulte (le jeu ne dit rien sur qui l'a emmene : aucun texte sur les parents) ; papy Pierre qui peche depuis un ponton et qui laisse un enfant regarder les canards ; papi Jacques qui laisse arroser ses pousses ; une carte de canard et des graines de capucine comme cadeaux.
- Les objets `co_carte_canard`, `co_gr_capucine`, `co_parc` sont aussi tires au hasard dans les coffres : si un coffre les a deja donnes, `donner_objet` ne dit rien (c'est voulu, une seule fois) et la mission finit quand meme.
- Un autre agent qui toucherait `bourg-16.txt` (bord ouest) ou `bourg-13.txt` : mes lignes sont a la fin / sur la ligne `perso`. A l'integration, verifier les conflits.
- Le badge d'episode `el_ep08` s'appelle « Jour d'EPS » : il ne correspond pas au titre « Au grand air » (comme pour l'episode 7). Objets non touches.

## Ajoute sans demande
- 2 declencheurs de plus dans le parc (les deux autres bancs, « un banc tranquille ») et 1 de plus aux jardins (la rangee du bas) : pour que tous les bancs/pousses repondent.
- Modifie : la ligne `perso pierre` (bourg-14) et `perso jacques` (bourg-16) recoivent `script=...` (la consigne l'autorisait, signale) ; `src/script_eleve.inc` (3 lignes) ; 3 tests existants (voir plus haut) ; commentaire de `bourg-14.txt` sur les canards.

## TOUS les textes (a relire par l'auteur)

### Mission 3 « À l'étang » (papy Pierre)

```
[etang_offre] Papy
Salut, petit ! Tu
viens voir les
canards ?
{choix}
> Oui, papy
> Plus tard

[etang_offre_non] Papy
Pas de souci. Je
pêche ici. Passe
quand tu veux.

[etang_debut] Papy
Chut, tout doux.
Les canards fuient
quand on crie.
---
Regarde-les, là,
sur l'eau, à côté
du ponton.

[etang_rappel] Papy
Les canards sont
sur l'eau, près du
ponton. Tout doux.

[etang_canards]
Sur l'eau : des
canards et un
cormoran.
---
Que fais-tu ?
{choix}
> Je les regarde
> Je les compte
> J'écoute l'eau

[etang_canards_a]
Ils glissent sur
l'eau, tout lents.
Quel calme !

[etang_canards_b]
Un, deux, trois,
quatre canards, et
un cormoran !

[etang_canards_c]
Plouf... plouf...
L'eau fait un doux
bruit. Tu souris.

[etang_canards_fin]
Papy Pierre est au
bout du ponton.
Va le voir.

[etang_deja]
Tu as bien regardé
Retourne voir
papy Pierre.

[etang_simple]
L'eau est calme.
Il y a des canards

[etang_fin] Papy
Tu les as vus ?
Moi, je n'ai pris
aucun poisson.
---
Ça ne fait rien.
J'aime être ici,
au calme.
---
Tiens, voilà la
carte du canard.
À bientôt, petit !

[etang_ordinaire] Papy
Je pêche. Ici, on
parle tout bas.
À bientôt, petit !
```

Carnet : titre À l'étang / etape 1 Papy, l'étang / etape 2 Les canards / etape 3 Papy, le ponton / note 1 Chut, tout doux / note 2 Canards vus / note 3 Carte du canard / note 4 J'aime le calme / bilan 3 Tu sais te poser | au bord de l'eau. | C'est reposant.

### Mission 4 « Aux jardins » (papi Jacques)

```
[jardins_offre] Papi
Salut, mon grand !
Tu m'aides à
arroser ?
{choix}
> Oui, papi
> Plus tard

[jardins_offre_non] Papi
Pas de souci. Les
pousses attendent.
Reviens vite !

[jardins_debut] Papi
Voici mon jardin.
On le partage avec
d'autres.
---
Les pousses ont
soif. Va les voir,
près de moi.

[jardins_rappel] Papi
Les pousses sont
près de moi. Tu
les arroses ?

[jardins_pousses]
De petites pousses
vertes. Elles ont
soif.
---
Que fais-tu ?
{choix}
> J'arrose
> Je regarde
> Je touche

[jardins_pousses_a]
Un peu d'eau, tout
doucement. Les
pousses boivent.

[jardins_pousses_b]
Si petites ! Elles
grandiront, avec
du temps.

[jardins_pousses_c]
La terre est douce
sous tes doigts.
Ça sent bon.

[jardins_pousses_fin]
Papi Jacques est
sur sa parcelle.
Va le voir.

[jardins_deja]
Les pousses vont
bien. Va voir
papi Jacques.

[jardins_simple]
Un carré de terre
et de pousses.

[jardins_fin] Papi
Merci, mon grand !
Les pousses sont
contentes.
---
Un jardin, ça
grandit doucement.
Il faut attendre.
---
Tiens, des graines
de capucine. À
semer un jour.

[jardins_ordinaire] Papi
Salut, mon grand !
Le jardin pousse
doucement.
```

Carnet : titre Aux jardins / etape 1 Papi, le jardin / etape 2 Les pousses / etape 3 Papi, le jardin / note 1 Elles ont soif / note 2 Pousses arrosées / note 3 Graines reçues / note 4 Il faut attendre / bilan 3 Tu as aidé au | jardin, sans te | presser. Bravo !

### Mission 5 « Avec Rouxy » (Rouxy)

```
[parc_offre] Rouxy
Ouaf ! Ouaf !
Rouxy remue la
queue. On joue ?
{choix}
> Oui, on joue
> Plus tard

[parc_offre_non] Rouxy
Rouxy s'assoit et
attend. Reviens
vite !

[parc_debut] Rouxy
Ouaf ! Rouxy a
perdu sa balle. Il
la cherche.
---
Cherche avec lui.
Il renifle près
d'un banc.

[parc_rappel] Rouxy
Ouaf ! Il renifle
le banc. Cherche
la balle.

[parc_banc]
Sous le banc, une
balle. C'est celle
de Rouxy.
---
Tu la prends.
Rouxy va être
content !

[parc_banc_deja]
Tu as la balle.
Rouxy t'attend.

[parc_banc_simple]
Un banc tranquille
sous les arbres.

[parc_retour] Rouxy
Ouaf ! Ouaf ! Il
voit la balle et
remue la queue.
---
Que fais-tu ?
{choix}
> Doucement
> Plus loin
> Une caresse

[parc_retour_a]
Hop ! La balle
vole. Rouxy court
et la rapporte.

[parc_retour_b]
Wouf ! Rouxy file
comme le vent et
rapporte la balle.

[parc_retour_c]
Rouxy ferme les
yeux. Il aime ça.
Tu souris.

[parc_fin] Rouxy
Ouaf ! Rouxy est
content. Il se met
à côté de toi.
---
Un moment tout
calme, au parc. Ça
fait du bien.

[parc_ordinaire] Rouxy
Ouaf ! Rouxy remue
la queue. Il est
bien, au parc.
```

Carnet : titre Avec Rouxy / etape 1 Rouxy, le parc / etape 2 Le banc du parc / etape 3 Rouxy, le parc / note 1 La balle perdue / note 2 Balle trouvée / note 3 On a joué ensemble / note 4 Un moment calme / bilan 3 Tu sais passer | un bon moment | avec Rouxy.
