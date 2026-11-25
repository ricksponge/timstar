# INTRO-MUSIQUE : la musique a trois moments, et l'intro de la partie neuve

Branche `claude/intro-musique` (depuis `claude/jalon-6`, 9faacbe). Pas de push, pas de fusion.
**Aucun etat, commande de script, banque, drapeau, objet ni octet de sauvegarde de plus.** Un seul numero local : `CH_INTRO` = 7 (une phase de `wChPhase`, `choix.asm`). Banque 0 : 4 758 -> 4 741 octets libres (seuil 2 048 inchange).

## Ce qui est fait
**A. Musique** : elle n'a lieu qu'a TROIS moments ; partout ailleurs, silence (bruitages seuls).
| Moment | Morceau | Qui lance / arrete |
|---|---|---|
| Le titre | `MUS_TITRE`, boucle, 128 pas = 17,1 s | `TiCommencer` lance ; `TiSortir` (fin du fondu) envoie `MUS_ARRET` |
| L'intro | `MUS_INTRO`, une fois, 112 pas = 14,9 s | `InCharger` lance ; `InPasser` (B, Start ou dernier A) envoie `MUS_ARRET` |
| L'ecran du tresor | `MUS_FIN`, une fois, 144 pas = 19,2 s | `P6TresorEntrer` lance ; `P6TresorSortir` (A final, B, Start) envoie `MUS_ARRET` |
Retour au titre, partie gardee : le titre rejoue son theme et l'arrete a la sortie ; une partie gardee n'a pas d'intro, donc le silence commence a la sortie du titre (mesure). Le moteur sait finir un morceau : fin de flux `$FE` (`MUS_FINI`), ligne `sans_boucle` dans le fichier (`tools/musiques.py`). `MUS_ESSAI` est garde (tests du moteur).
**B. Intro** (`src/intro.asm`) : 7 ecrans fixes, A = suite, B ou Start = passer tout, A sur le dernier = la partie ; une seule fois par partie neuve (`IntroDemarrer` lit la sauvegarde). Sans nouvel etat : `hEtat` reste `ETAT_CHOIX`, phase `CH_INTRO`.
Textes, mot pour mot (lignes de 18 caracteres au plus, centrees ; aide en bas) :
1. Il fait nuit. / Le ciel est plein / d'étoiles.
2. Oh ! Regarde !   (l'etoile filante traverse le ciel, 8 pas de 5 images, et reste)
3. Une étoile est / tombée du ciel.
4. Elle attend celui / qui la méritera.
5. Timothée, / c'est toi.
6. Fais des missions. / Trouve les / indices.
7. Réveille-toi !
Aide : « A suite  B passer » (1 a 6), « A pour commencer » (7).
Dessin : 6 tuiles neuves et originales (petite etoile, point, grande etoile 2 x 2), `donnees/interface/intro/dessins.txt`, 4 couleurs par tuile ; la police et le fond de l'ecran titre sont reutilises. Maquette et captures PyBoy de chaque ecran : `docs/archive/maquettes/2026-11-25-intro/` (planche-intro.png, LISEZMOI.md).

## Les morceaux (a ECOUTER : l'agent ne peut pas entendre)
Do majeur, aucune note diese (teste), melodie jamais plus haut que mi6 (1 319 Hz), voies 1 (melodie, timbre 50 %, enveloppe descendante) et 3 (basse), la voie 2 reste aux bruitages. 1 pas = 8 images = 0,133 s ; 1 mesure = 16 pas = 2,13 s.
- **Titre** (8 mesures, boucle) : do - sol - la mineur - fa - do - sol - fa - sol. Melodie en croches calmes (mi5 sol5 do6 si5 / re6 si5 sol5...). Percussions : une « bombe » discrete et un charley a chaque mesure (voie 4). A ecouter : la boucle (le sol final ramene au do) est-elle douce ou agacante au bout de 3 tours ?
- **Intro** (7 mesures, sans boucle) : la mineur - fa - do - sol - la mineur - fa - do. Quelques notes espacees qui brillent (mesures 1 a 3), puis **une gamme qui descend** (re6 do6 si5 la5 sol5 fa5 mi5 re5, mesure 4) = l'etoile qui tombe ; puis le retour au calme, une derniere note do6 tenue qui s'eteint. Pas de percussions. A ecouter : la gamme tombe-t-elle au moment ou l'etoile apparait (pas forcement : l'ecran 2 depend du joueur) ?
- **Fin** (9 mesures, sans boucle) : do - sol - la mineur - fa - do - sol - fa - sol - do. Melodie plus vive (arpeges sol5 do6 mi6...), basse plus ferme (volume 100 %), charley puis bombe legers jusqu'a la 8e mesure, la 9e est un do6 tenu qui se pose, la basse s'arrete avant la fin. A ecouter : le melange avec `BRUIT_FIN` (voie 2, 1,8 s, aussi en do majeur) au debut de l'ecran du tresor.

## Mesure (tests)
- 862 tests, 0 echec, en 4 tranches de modules (216 + 216 + 215 + 215) : 427 s et 347 s (deux a la fois, avec un autre chantier sur la machine), puis 227 s et 220 s. `make test-wram WRAM=FF` sur titre, intro, son, musique, fin, depart, choix, tresor : 132 tests, 0 echec, 141 s. `verifier.py` : NUMEROS COHERENTS. `timeout 300 make test` en une seule commande : coupe a 300 s apres 356 tests, 0 echec avant la coupure (la suite entiere depasse 300 s sur 2 coeurs, comme avant ce ticket).
- Nouveaux : `test_intro.py` (9 tests : dessins et textes = fichiers, un ecran apres l'autre, etoile filante case par case, A ignore pendant l'animation, B et Start passent, partie gardee sans intro), `test_musique_moments.py` (10 tests : trois morceaux en do majeur, durees, fins de flux `$FE`/`$FF`, titre qui boucle, intro qui se tait toute seule apres 15 s, B / dernier A / sortie du titre = silence, exploration silencieuse, ecran du tresor qui joue la fin et s'arrete en sortant, notes ecrites par le moteur = notes du fichier, un tour de plus = aucune ecriture). Le son est mesure avec `Jeu(son=True)` (rNR52) et par `hMusPhase` / `wMusMorceau`.
- Adaptes : `test_depart`, `test_fin_jeu` (donc `test_fin_a_pied`), `test_son_en_jeu` (l'ancien test « la musique continue en exploration » dit maintenant l'inverse), `test_musique` (`$FE`), `outils.py` (`intro_attend`, `jusqu_a_l_exploration` : sautent l'intro avec B), `tools/budget.py` (le module `Intro`). `test_fin_a_pied` mesure aussi : silence pendant les missions, `MUS_FIN` a l'ouverture de l'etoile, silence apres.

## Pas verifie
- **Le rendu sonore** : pas ecoute (ni PyBoy ni mGBA ni console). Notes, durees et volumes sont choisis sur le papier ; le moteur est mesure (notes ecrites, voies qui sonnent), pas le gout. Le volume de la basse (50 % au titre et a l'intro, 100 % a la fin) et le timbre sont a juger a l'oreille.
- Le scintillement des etoiles et le fondu sur une vraie console (PyBoy et mGBA non compares) ; la musique de l'intro avec un autre rythme de lecture que le mien.
- La partie « Effacer » du carnet : elle garde un bloc valable (EN_COURS), donc elle ne rejoue pas l'intro (supposé d'apres le code, non mesure).

## Ajoute sans demande
- Les etoiles du ciel scintillent (deux palettes), l'etoile filante laisse une traine de points, l'etoile tombee reste jusqu'au dernier ecran ; ligne d'aide « A suite  B passer » en bas.
- `MUS_FINI` (`$FE`) et la ligne `sans_boucle` : le moteur ne savait que reboucler ; il fallait cela pour « sans boucle agacante » (17 octets de banque 0).
- Le morceau du titre est nouveau (l'ancien theme d'essai ne joue plus nulle part en jeu) ; `P6TresorEntrer` lance aussi la fin quand on relit le tresor par le menu du carnet (la meme porte).
- Variables de l'intro en WRAMX (WRAM0 est pleine) ; `tools/budget.py` connait le module `Intro`.

## Ce que le ticket suivant doit savoir
- **La musique est une regle de l'auteur : trois moments seulement.** Ne pas relancer de musique ailleurs sans lui demander.
- Une partie neuve depuis le titre passe par l'intro : un test qui part du titre attend l'exploration avec `outils.jusqu_a_l_exploration(jeu)`.
- Numeros de morceaux (`MUS_FIN` 1, `MUS_INTRO` 2, `MUS_TITRE` 3) : ordre alphabetique des fichiers, un morceau de plus peut les decaler ; lire `musique_numeros.inc`.
- Le livre solution part du parvis : non touche. `docs/solution` inchange.
- Aucune ligne `PROVISOIRE` laissee.
