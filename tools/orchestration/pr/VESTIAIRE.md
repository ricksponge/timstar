# VESTIAIRE : mission 38 « Le vestiaire » (B3 du reservoir), un lieu nouveau sans tuile neuve

## Fait
- Mission 38 (numero reserve), Malo, ecran neuf **MOU-15** (le vestiaire), porte posee sur la facade de la cour MOU-07. Episode `eleve_07_les_lieux_calmes` : 4 missions (35 a 38).
- Fichiers : `donnees/ecrans/mou-15.txt` (neuf), `donnees/ecrans/mou-07.txt` (la porte), `donnees/missions/le_vestiaire.txt`, `donnees/scripts/le_vestiaire.asm` (banque 33),
  `donnees/textes/le_vestiaire.txt`, `donnees/scripts/perso_malo.asm` (aiguillage), `donnees/drapeaux.txt` (5 drapeaux de l'eleve A LA FIN), `donnees/episodes/aventures.txt`,
  `src/script_eleve.inc` (1 ligne `aiguiller` dans `autres_missions`), `tools/tests/test_vestiaire.py` (8 tests).
- **L'acces** : une porte au MILIEU de la facade de la cour (colonnes 10-11, lignes 3-4), entre la porte du hall et celle du self, a la place d'une fenetre, avec une **plaque « EPS »**
  (lettres p_e, p_p, p_s existantes) comme la plaque SELF. Pas de bord est : la cour n'a pas de voisin a l'est et une porte flottante sur le dallage se verrait moins. « VEST » (4 lettres)
  aurait touche la plaque SELF (lecture « VESTSELF ») ; « EPS » laisse une case de mur entre les deux. Malo le dit aussi : « La porte EPS, au milieu du mur. »
- Objet : `el_gymnase` (autocollant). Mesure : aucun script ne le donnait avant (grep). `donner_objet OBJET_EL_GYMNASE` AVANT `fin_mission`.
- Deroule (8 boites + « objet recu ») : Malo cour (offre Oui/Plus tard, debut) -> Malo vestiaire (accueil a 3 reponses : ici / dans un coin / deja en tenue, sa reponse) -> un des 4 bancs (poser le sac)
  -> Malo (fin, 2 boites) -> objet -> ecran de fin -> coffre. 4 points donnes en avancant (seuils 1 1), niveau 3. Rien ne peut se perdre.
- **Ordre des offres de Malo** (`perso_malo.asm`) : en cours (recreation, foot, vestiaire, visite) -> une autre mission en cours : Malo ordinaire -> **foot**, puis **vestiaire** (`proposer_offre`) -> si les
  offres restantes sont reportees : Malo comme avant (la visite) et les deux « plus tard » baisses. Rien de fini : foot, (plus tard) vestiaire, (plus tard) visite, foot... Foot fini : vestiaire, visite, vestiaire...
- Le Malo du VESTIAIRE n'existe qu'une fois la mission commencee (`presence=vest_pris`) et reste ensuite (« Je me change ici »). Il y a donc deux Malos (cour et vestiaire), comme les deux Karim (hall, permanence).

## Mesure
- `make clean && make` : sans erreur ; `verifier.py` : NUMEROS COHERENTS ; banque 0 : 4 788 octets libres (avant 4 788 : 0 octet de plus) ; zone interieur : 174 tuiles sur 192 (**0 tuile neuve**, 185 blocs).
- `test_vestiaire.py` : 8 tests, 0 echec. Le parcours part du PARVIS (MOU-05) et MARCHE : grille, cour, porte, vestiaire (aucune teleportation entre ecrans), aux vraies touches. Il verifie : l'offre, la mission (etape, points),
  les trois reponses, le banc (avant / apres), l'objet recu (avant l'ecran de fin), le niveau 3, le coffre, le compteur (3 finies : 2 de la visite posees + celle-ci, sur 26), le texte d'apres ; la plaque et la porte
  lues dans la donnee ; la sortie ; l'ordre des offres de Malo (foot, vestiaire, visite, foot, vestiaire) ; Malo ne propose rien pendant une autre mission (16 cas).
- Controle « on retire le changement, le test echoue » (mesure) : sans `donner_objet OBJET_EL_GYMNASE` -> le parcours echoue ; sans la ligne `proposer_offre` de Malo -> 3 tests echouent ; sans les deux lignes `porte` de MOU-07 -> `make` refuse (« portes qui ne vont pas ») et 4 tests echouent.
- Suite entiere EN TRANCHES (4 tranches de ~190 tests, 2 coeurs) : 0 echec sauf les 11 adaptations ci-dessous, rejouees apres correction : college, fin_jeu, foot, lieux1, missions_libres, visite, ordre_libre, episodes, vestiaire = 0 echec.
- Captures regardees : la cour avec la porte et les deux plaques (lisibles : « EPS » puis un mur puis « SELF »), le vestiaire (casiers bleus, 4 bancs avec leur sac, tapis), la boite de Malo (3 lignes, choix), l'ecran de fin : `docs/archive/captures-vestiaire/`.
- `lint_gbc_dialogue` : OK sur les boites de fin et d'accueil (le serveur lit un seul texte a la fois : les autres sont les memes formes ; `tools/textes.py` impose 18 caracteres et 2-3 reponses).

## Tests existants adaptes (le contenu a grandi, rien d'autre)
- Partout ou le test pose `foot_fini` pour que Malo ne propose rien : `vest_fini` en plus (`test_college` 1 liste, `test_visite` 3 endroits + 1 liste, `test_fin_jeu` 1 ligne, `test_foot` `a_la_cour()` + 1 test).
- `test_lieux1.test_l_episode_7...` : 4 missions (35 a 38) au lieu de 3.
- `test_missions_libres.Partie` : le script de test pose 10 octets par mission dans la fin de la banque 9 (0x7E00) : la 26e mission passait 255 octets. La place utilisee passe de 0x100 a 0x200 (jusqu'a 0x7FFF, verifiee libre).

## Suppose / pas verifie
- Realisme (a verifier) : un vestiaire d'EPS accessible depuis la cour, sans gymnase dessine ; les bancs et les casiers ; « chacun se change comme il veut, y compris arriver en tenue ». Rien n'a ete relu par l'auteur.
- Lisibilite de la plaque « EPS » sur une vraie console (3 lettres blanches sur marine, une case de mur avant « SELF ») : vue seulement dans PyBoy. Pas d'autre emulateur.
- Les armoires du vestiaire sont un decor (le moteur lit 4 declencheurs par ecran : `LIRE_MAX`, `src/lecture.asm` ; les 4 bancs les prennent). Un enfant qui les lit n'a pas de reponse.
- `check_continuity` non lance. Le texte « Le vestiaire, ici. » est un peu sec : a relire par l'auteur.

## Ajoute sans etre demande
- Les deux Malos (cour, vestiaire) et le fait que le Malo du vestiaire reste apres la mission (texte `vest_ordinaire`).
- La fenetre de la facade entre les portes est remplacee par la porte EPS (le decor de MOU-07 change : une fenetre en moins).
- Texte `vest_banc_simple` / `vest_banc_tot` / `vest_banc_deja` : le banc repond avant, pendant et apres la mission.
- 4 bancs avec sac (decor identique), 6 casiers, 2 plantes, un tapis : tout en tuiles existantes.

## Pour la suite
- `ressources-partagees.md` (jalon 6 : mission 38 prise, drapeaux `vest_*`, ecran MOU-15) et `docs/reprise.md` : a mettre a jour par l'integrateur (non touches).
- Un 3e personnage a proposer chez Malo : une ligne `proposer_*` de plus et un `sinon ..., .nouveau_tour` de plus dans `perso_malo.asm`.

## Tous les textes (`donnees/textes/le_vestiaire.txt`)
[vest_offre] Malo
On a sport demain.
Tu veux voir le
vestiaire ?
{choix}
> Oui, merci
> Plus tard

[vest_offre_non] Malo
Pas de souci. La
porte EPS est
ouverte. Reviens !

[vest_debut] Malo
La porte EPS, au
milieu du mur.
Je suis dedans.

[vest_rappel_cour] Malo
Je t'attends là.
Porte EPS, au
milieu du mur.

[vest_accueil] Malo
Le vestiaire, ici.
On s'y change. Et
toi, comment ?
{choix}
> Je me change ici
> Dans un coin
> Déjà en tenue

[vest_choix_a] Malo
Très bien ! Il y a
des bancs pour ça.
Pas de souci.

[vest_choix_b] Malo
Un coin, parfait.
Il y a de la place
pour tous.

[vest_choix_c] Malo
Bonne idée ! Tu as
juste ton sac à
poser.

[vest_malo_sac] Malo
Pose ton sac sur
un banc, à côté
d'un autre sac.

[vest_banc_tot]
Un banc, avec un
sac posé dessus.
Parle à Malo.

[vest_banc]
Tu poses ton sac
sur le banc.
Il t'attend là.

[vest_banc_deja]
Ton sac est posé.
Va voir Malo.

[vest_banc_simple]
Un banc, et un sac
de sport posé là.

[vest_fin] Malo
Voilà, ton sac est
bien posé. Tu sais
où te changer.
---
Ici, chacun fait
comme il veut.
Bon sport !

[vest_ordinaire] Malo
Je me change ici,
à côté de mon sac.
Bon sport !

Mission (`le_vestiaire.txt`) : titre « Le vestiaire » ; etapes : Malo, la cour / Malo, vestiaire / Un banc, vestiaire / Malo, vestiaire ; notes : Où me changer, Sac sur un banc, Le vestiaire, Chacun son choix ;
bilan : « Tu sais où te / changer : chacun / fait à sa façon. ».
