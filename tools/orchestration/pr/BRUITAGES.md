# BRUITAGES : onze bruitages doux, branchés (sans toucher à la musique)

Branche `claude/bruitages` (depuis `claude/jalon-6`, ffac100). Pas de push, pas de fusion.
**Aucun état, drapeau, objet, banque ni octet de sauvegarde de plus.** La musique, le lecteur (`SonImage`, `son.asm`) et `donnees/` ne sont pas touchés.

## Ce qui est fait
14 bruitages au total (3 de T56/T61 + 11 nouveaux). Numéros : `src/son.inc` (un seul endroit, `BRUIT_NB` = 14). Partitions : `src/bruitages.asm`, banque `BANQUE_SON`.
Un appel = `ld a, BRUIT_xxx` + `call DemanderBruitage` (5 octets, banque 0).

| Bruitage | Quand | Voie | Notes (fréquence) et durée | À écouter |
|---|---|---|---|---|
| `BRUIT_PAS` | tous les 16 pixels de marche (environ 4 fois par seconde en marchant, un peu plus avec B) | 4 (bruit) | un tap : 3 images, volume 4/15, bruit à 7 bits d'environ 1 000 Hz | très discret, sourd. **Le plus susceptible d'agacer** |
| `BRUIT_MUR` | un appui sur la croix contre un mur (une fois par appui) | 4 | 3 images, volume 5, bruit à 7 bits d'environ 350 Hz | un « toc » plus grave que le pas |
| `BRUIT_PORTE` | changement d'écran (bord ou porte) | 4 | 4 + 6 = 10 images, volume 6 puis 4, bruit d'environ 4 100 puis 2 000 Hz | un petit souffle |
| `BRUIT_OBJET` | un objet est donné | 2 (note) | DO7 (environ 2 080 Hz) 6 images volume 9, puis DO7 12 images volume 5 : « ding... ding » | tintement fin |
| `BRUIT_CURSEUR` | haut/bas dans un choix de réponses | 2 | MI6 (environ 1 320 Hz), 2 images, volume 6 | un tout petit tic |
| `BRUIT_MISSION` | l'écran de fin de mission apparaît | 2 | SOL5, DO6, MI6, SOL6 (6 images chacune, volume 8), puis DO7 26 images qui s'éteint : 50 images = 0,83 s | 5 notes qui montent ; le coffre, lui, en a 3 |
| `BRUIT_MJBON` | coup réussi, but, sac complet | 2 | SOL6 (4 images) puis DO7 (8) : 12 images | deux notes claires |
| `BRUIT_MJRATE` | coup raté, tir arrêté | 2 | SOL5 (5 images) puis LA5 (9), volume 5 : 14 images | deux notes douces qui montent un peu, comme une question. **Jamais grave ni descendante** |
| `BRUIT_PAROLE` | on parle à un habitant (A) | 2 | DO6 (environ 1 050 Hz), 5 images, volume 6 | un « pop » |
| `BRUIT_SAUVE` | la commande `sauver` (« Partie gardée. ») | 2 | MI6 (5 images) puis DO6 (12), volume 7 : 17 images | deux notes qui se posent |
| `BRUIT_FIN` | l'écran du trésor | 2 | DO6 MI6 SOL6 DO7 (7 images chacune), SOL6 DO7 (6 chacune), puis DO7 tenu 70 images qui s'éteint lentement, volume 10 : 110 images = 1,8 s | arpège lumineux, le plus long |

Notes : valeurs de `src/son.inc` (fréquence = 131072 / (2048 - valeur) ; bruit = 262144 / (diviseur x 2^décalage)). Tous les bruitages durent 1 s au plus, sauf `BRUIT_FIN` (1,8 s). Volume de départ : 10/15 au plus (le coffre et le « valider » sont à 8). Enveloppes toujours descendantes.

## Mesuré (hook sur `DemanderBruitage`, test_bruitages.py)
- Pas : 42 pixels = 2 pas, 56 = 3, 20 = 1 ; B tenu pareil. Jamais un par image.
- Mur : 120 images contre un mur, touche tenue = 1 toc ; deux appuis courts = 2 ; croix lâchée = 0.
- Une action = un appel : changement d'écran (1), conversation (1 pop), objet donné deux fois (1 tintement), fin de mission (1), écran du trésor (1), sac complet (1), coup réussi / raté (1 chacun), but / tir arrêté (1 chacun), trois appuis haut/bas (3 tic), `sauver` (1), sauvegarde automatique (0).
- Un bruitage lancé pendant un autre (4 couples, voie 2 sur voie 2 et voie 4 sur voie 2) : le jeu tourne, les deux voies se rendent, rien en attente.
- Données : 14 numéros de 0 à 13 sans trou, durées, voies, volumes, aucune partition copiée d'une autre (`test_bruitages.py`) ; les 4 tests génériques de `test_son.py` couvrent maintenant les 14 (voie prise puis rendue, son coupé, voies 1 et 3 intactes).
- Banque 0 : 4 780 -> 4 758 octets libres (22 octets, `tools/budget.py`). Banque 27 : +174 octets.
- Suite : 843 tests, 0 échec, en quatre tranches de modules (208 + 213 + 220 + 202) ; deux tranches à la fois : 325 s et 149 s pour les deux dernières (les deux premières n'ont pas été chronométrées). `make test-wram WRAM=FF` sur 207 tests (son, dialogue, coffre, joueur, transition, carnet, choix, foot, karaté, sac, trésor, objet, bruitages) : 0 échec, 112 s. `verifier.py` : NUMEROS COHERENTS.

## Pas vérifié
- **Le rendu sonore.** Je ne peux pas entendre : les notes, durées et volumes ci-dessus sont choisis sur le papier (fréquences calculées, aucun jugement à l'oreille). Aucun essai sur mGBA ni sur une vraie console.
- Que les pas ne fatiguent pas au bout d'une demi-heure de jeu : c'est le choix à faire à l'oreille. Pour le couper : retirer les trois lignes `BRUIT_PAS` de `src/joueur.asm` (un seul appel dans le jeu).
- Le mélange avec la musique (la musique n'existe pas encore) : seule la règle « voies 2 et 4 prêtées entre deux bruitages » est testée.
- `make test` en une seule commande de 300 s : la suite (843 tests) dépasse 300 s sur 2 coeurs, comme avant ce ticket ; j'ai lancé les quatre tranches.

## Ajouté sans demande
- `test_bruitages.py` (17 tests) et `NOMS` de `test_son.py` rendu automatique (lit tous les `BRUIT_` de son.inc).
- `BRUIT_MUR` (demandé « seulement si facile » : c'est facile) ; `BRUIT_PAROLE` branché dans `EssayerParler`, pas dans chaque boîte.
- Le bruit de sauvegarde ne sonne que pour la commande `sauver`, pas pour l'automatique (qui se produit à la fin de beaucoup de scripts : trop fréquent).

## Non branché
- « Je respire » : ni coup juste ni raté. Menus du carnet et de l'écran titre : pas de bruit de curseur (seul le choix de réponses en a un ; à ajouter si l'auteur le veut).
- Les boîtes de dialogue ordinaires gardent `BRUIT_VALIDER` (T61) : à l'ouverture d'une conversation, seul le pop sonne (mesuré : pop, puis valider à chaque A suivant).

## Ce que le ticket suivant doit savoir
- Prochain numéro libre : 14. Un nom `BRUIT_xxx` n'a que des lettres (`lire_constantes`).
- Une demande par image, la dernière gagne : deux bruitages de la même voie dans la même image, le premier est perdu.
- La musique (T57, `musique.asm`) joue après les bruitages dans `SonImage` : un bruitage prend sa voie 2 ou 4 le temps qu'il dure. Un pas toutes les 16 pixels prend la voie 4 (percussions de la musique) 3 images : à écouter quand la musique existera.
