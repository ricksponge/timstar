; AVENTURE: eleve
; ============================================================
;  T103 : l'etoile du jardin de papi Jacques (BOURG-16). Elle n'est la qu'apres la fin du jeu (drapeau « aventure finie »).
;  A dessus : toute la fin se rejoue, comme la 1re fois : la fin douce, la lettre des parents, l'ecran du tresor. Les textes sont ceux de
;  Script_FinDuJeu (src/scripts_lettre.asm) : ils ne changent pas.
;
;  On ne repose PAS le drapeau « aventure finie » (il l'est deja) et on ne teste rien : FinJeuControler (episode.asm) ne relance pas la fin
;  tant que ce drapeau est leve. La lettre se rejoue : `lettre` remet wLettrePart a 0 a la fin de sa seconde moitie, et l'objet « La lettre »
;  n'est donne qu'une fois. `tresor` ferme le script puis ouvre l'ecran du tresor ; quand il se ferme, le jeu ramene Timothee devant
;  l'etoile (carnet/page6.asm, P6TresorPartir).
; ============================================================

SECTION "ScriptsEtoile", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_EtoileRejouer:
    dire TEXTE_FIN_DOUCE
    lettre
    tresor
.fin                            ; T104 : fin du script (FinGardeDebut, src/scripts_lettre.asm, reconnait les pages de la fin par l'adresse du script)
