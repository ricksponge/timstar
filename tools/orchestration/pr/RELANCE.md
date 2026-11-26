# RELANCE : un indice quand le joueur tourne en rond

Branche `claude/relance` (partie de `claude/jalon-6` = 72bd943). Pas de commit, pas de fusion.

## Ce qui est fait
- Commande `SC_RELANCE` = **29** (`SC_NB` = 30), macro `relance .etiquette`, routine `CmdRelance` dans `src/relance.asm` (banque 0 : elle lit son parametre, comme `CmdAller`). Ligne + `ASSERT` dans `TableCommandes`. 29 etait bien le suivant libre (`SC_NB` valait 29 dans `src/script.inc`).
- Un octet de WRAM, `wRelance` (0 a 3), **non sauvegarde**. Aucun drapeau, aucun octet de sauvegarde, aucun etat de plus.
- Regle : passage 1 et 2 = on compte et on continue ; passage 3 et suivants = saut a l'indice ; le compteur ne depasse jamais 3.
- Remise a zero : `mission` et `etape` (dans `MissionPoserEtape`, donc aussi au chargement d'une partie), `fin_mission` (`CmdFinMission_corps`), et `ChargerEcran` (nouvel ecran, demarrage, nouvelle partie). Un script qui n'appelle pas `relance` ne remet rien a zero.
- Exemple reel : « Cahier oublie » (`donnees/scripts/cahier_oublie.asm`), Mme Chartier a l'etape 2 : au 3e retour sans etre alle voir Octave, elle donne un conseil (`cahier_indice`, `donnees/textes/cahier_oublie.txt`) AVANT la question, puis la question est posee comme d'habitude. Aucune autre mission touchee.
- Doc : `src/script.inc` (liste + macro), `ressources-partagees.md` (numero et WRAM pris).

## Verifie (mesure)
- `make clean && make` ; `verifier.py` : NUMEROS COHERENTS.
- Banque 0 : 4 720 octets libres avant, 4 683 apres (37 octets). Seuil 2 048 : intact.
- `tools/tests/test_relance.py` (4 tests, 7 s) : table, 1er/2e retour sans indice, 3e avec, 4e et 5e avec (compteur reste a 3), la mission se finit apres l'indice, `etape` remet a zero, `mission` remet a zero, changer d'ecran remet a zero. Controle : sans la ligne `relance` du script, les tests echouent.
- Trois tests avaient un chiffre en dur qui change avec le contenu, mis a jour d une ligne chacun : `test_socle.py` et `test_aiguillage.py` (SC_NB 29 -> 30), `test_paquet_a.py` (7 -> 8 textes `cahier_`). Suite complete en 4 tranches : 0 echec apres ces corrections (tranches 165 s, 159 s, 253 s, 104 s ; les trois tests corriges rejoues : 0 echec).

## Pas verifie (suppose)
- `fin_mission` remet a zero : vu a zero apres la mission finie, mais l'ecran de fin recharge peut-etre aussi un ecran (ChargerEcran) : les deux causes ne sont pas separees par le test.
- Aucun test sur une vraie console ; remplissage de WRAM au hasard (`TIMSTAR_WRAM`) : couvert parce que `ChargerEcran` met le compteur a zero avant tout script, non rejoue a part.

## Ajoute sans qu'on le demande
- Rien de visible. Limite assumee : le compteur est UN seul pour tout l'ecran. Deux personnages qui appellent `relance` sur le meme ecran se partagent le compte (changer de personnage sur un autre ecran remet a zero). Un compteur par personnage coute un octet de plus : a decider.

## Mode d'emploi pour les auteurs de missions
Mettre `relance` avant la question du personnage ; l'indice finit par `aller` vers la question (on ne bloque jamais) :

    .suite
        relance .indice            ; 3e retour sans avancer : saute a .indice
    .question
        choix TEXTE_X_QUESTION     ; ...la suite habituelle
        ...
    .indice
        dire TEXTE_X_INDICE
        aller .question
