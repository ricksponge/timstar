# OBJETS2 : brancher `donner_objet` dans les missions de l'eleve dont l'objet etait promis

Branche claude/objets-promis (partie de claude/jalon-6). Pas de commit. Aucun objet neuf : la collection reste a 255/256.

## Mission -> objet (tout `donner_objet` est AVANT `fin_mission`)
| Mission (script) | Objet donne | Cas |
|---|---|---|
| `lire_le_panneau` | `OBJET_EL_AFFICHE` (« L'affiche couloir ») | (1) existait, aucun script ne le donnait |
| `mon_sac` | `OBJET_EL_ACC_PORTE_CLES` (« Porte-clés ») | (1) idem ; donne seulement quand un sac COMPLET est ferme |
| `sac_de_sport` | `OBJET_EL_ACC_GOURDE` (« Gourde de couleur ») | (1) idem ; chez papa ou chez maman |
| `foot` | `OBJET_CO_BALLON_FOOT` (« Ballon de foot », commun) | (1) idem ; meme avec zero but |
| `quatre_adultes` | `OBJET_EL_CARTE_SAMIA`, `OBJET_EL_CARTE_KARIM`, `OBJET_EL_CARTE_CHARTIER` | (1) cartes existantes ; donnees CHACUNE a la premiere rencontre de l'adulte (une boite par adulte, pas quatre d'un coup) ; Mme Chartier est le dernier : sa carte est avant `fin_mission` |
| `quatre_adultes` (Lise) | `OBJET_ED_CARTE_CHEVALIER`, nom change en « Lise » | (2) reutilisation EN PLACE |
| `recreation` | `OBJET_ED_CARTE_LEFEVRE`, nom change en « Agathe » | (2) reutilisation EN PLACE ; donnee quelle que soit la place choisie |
| `aider_louane` | `OBJET_ED_CARTE_MASSON`, nom change en « Louane » | (2) reutilisation EN PLACE ; quelle que soit la reponse |
| `je_respire` | aucun | (4) decision de l'auteur (« pas d'objet : C2 ») : PROVISOIRE remplace par « SANS OBJET » |
| `carnet_de_liaison` | aucun | (3) « sans objet » : voir Suppose. PROVISOIRE d'objet retire, il reste celui de « maman n'a que le trait Maman » |

Reutilisations en place (`donnees/collection/objets.txt`, seules les 3 lignes `ed_carte_*` changent, plus 2 lignes de commentaire) : meme rang, meme bit de sauvegarde, meme famille (carte), meme personnage (educatrice), meme rarete. Seul le NOM affiche change. Donneurs : `ed_carte_lefevre` (Isabelle Lefevre -> Agathe), `ed_carte_masson` (Julie Masson -> Louane), `ed_carte_chevalier` (Denis Chevalier -> Lise). Choisis parce que le fichier les marque « a nommer » (collegues de l'educatrice, noms provisoires) et qu'aucun script, texte ni test ne les cite (grep). L'id garde l'ancien nom (comme `el_carte_maya` = « Ryan », T150).

## Mesure
- `make clean && make` : sans erreur. `verifier.py` : `NUMEROS COHERENTS` (0 erreur, 0 a faire).
- Doublons : `grep donner_objet donnees/scripts` : chaque objet n'est donne que par UN script (les 8 objets deja donnes avant : portail, coin calme, ceinture, cdi, etiquette, carte canard, capucine, carte mediatheque, parc, carte mediatheque : aucun n'est repris). Les 4 cartes et les 4 autres objets de ce ticket n'etaient donnes par aucun script avant.
- Tests existants adaptes (la boite « Tu as recu un objet ! » s'ajoute a la fin) : `test_b3` (lire le panneau, aider Louane), `test_quatre_coin_recre` (quatre adultes, recreation), `test_sac_chemin` (sac de sport), `test_mon_sac`, `test_foot`. Chaque test verifie en plus : l'objet est ABSENT avant, PRESENT apres, la boite `objet_recu` est a la bonne place, et se reparler / rejouer ne redonne rien (les lignes « apres la mission » exigent zero boite).
- « On retire la ligne, le test echoue » : mesure pour 4 missions (ligne `donner_objet` retiree, `make`, module relance, ligne remise) : `mon_sac` (2 verifications + la boite attendue en echec), `sac_de_sport` (test_sac_chemin : 1 test en echec), `lire_le_panneau` (test_b3 : 1 test en echec), `foot` (test_foot : 2 tests en echec).
- Suite entiere en 3 tranches (sans WRAM) : 264 + 233 + 281 = 778 tests, 0 echec. Durees 8 min 29, 9 min 03, 7 min 55 : MESURE avec deux tranches en parallele sur les 2 coeurs (donc gonflees ; la suite seule fait environ 4 a 5 min par moitie).
- `make test-wram WRAM=FF` sur les modules touches (b3, quatre_coin_recre, sac_chemin, mon_sac, foot, donner_objet, respire, collection) : 87 tests, 0 echec, 5 min 32 (en parallele avec la tranche 3).
- Module touches seuls (premier passage, machine presque seule) : 65 tests, 0 echec, 2 min 08.

## Suppose / non verifie
- Suppose : `carnet_de_liaison` est SANS objet. Raison : docs/v2/20 (partie 1) dit que le carnet de correspondance « ne quitte jamais le heros » ; l'ancien « porte-cles » de A5 est donne par `mon_sac` (C1). A CONFIRMER par l'auteur : si on veut un objet, il faut en reutiliser un en place (la collection est pleine).
- Suppose : `je_respire` reste sans objet (decision de l'auteur rapportee par l'orchestrateur) ; docs/v2/25 (C2) parle encore d'une « carte pause (accessoire) » : le doc n'est pas a jour, je ne l'ai pas touche.
- Les objets donnes sont « tires » (pas `fixe`), comme ceux de T100 : un coffre peut les tirer AU HASARD avant que le script ne les donne. Le tirage ne choisit que des objets pas encore obtenus (`CollTirage`) : pas de doublon, mais alors la boite « Tu as recu un objet ! » ne vient pas (l'objet est deja la). Mesure faite sur le code, pas par un test de hasard. Les 3 cartes renommees restent dans la pioche de l'EDUCATRICE (pas celle de l'eleve) : elles ne sortent donc pas d'un coffre de Timothee ; mais un coffre de l'educatrice pourrait un jour tirer « Agathe ». Pour l'empecher : passer ces 3 lignes en `fixe` ou en `eleve` (decision de l'auteur, non faite : ce n'est pas seulement un nom).
- Non verifie : l'affichage du nom « Agathe », « Louane », « Lise » dans la page Collection du carnet (aucune capture regardee, les noms tiennent dans 18 caracteres et dans la police : l'outil `collection.py` les accepte).

## Ajoute sans demande
- `tdo.objet(nom)` dans `tools/tests/test_donner_objet.py` (lit un numero d'objet dans `collection.inc`).
- Deux lignes de commentaire dans `objets.txt` pour expliquer les trois renommages.
- Le `foot` : il etait dans la liste de T100 (« le foot (aucun ballon) ») mais pas dans la liste de la mission ; je l'ai branche car `co_ballon_foot` existe et aucun script ne le donnait.

## PROVISOIRE restants dans les fichiers touches
- `donnees/scripts/carnet_de_liaison.asm` : « maman n'a que le trait Maman (son nom de jeu est Emilie) » : ce n'est pas un objet ; pas de ticket nomme.
- `donnees/scripts/lire_le_panneau.asm` : « le hall n'a pas de tuile d'affiche (aucun dessin) » : pas un objet ; ticket de dessin du hall.
- Non touches : `src/scripts_visite.asm` (plan « plie »), `src/*` (aucun PROVISOIRE d'objet dans src hors le plan plie). `.claude/skills/chantier-parallele/ressources-partagees.md` ligne 310 (« PROVISOIRE restants (objet) ») est maintenant perimee : a mettre a jour a la fusion.
