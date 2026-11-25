; ============================================================
;  AIGUILLAGE d'Agathe (A12) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Agathe (MOU-07) n'a qu'UN script dans son fichier d'ecran : celui-ci.
;    1. « La recreation » est EN COURS  -> Script_RecreAgathe (recreation.asm) : elle accueille, la mission finit
;    2. sinon : comme avant             -> Script_CollegeAgathe (scripts_college.asm)
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoAgathe", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_AgatheAiguillage:
    aiguiller DR_RECRE_PRIS, DR_RECRE_FINI, Script_RecreAgathe          ; « La recreation » en cours
    aller Script_CollegeAgathe                                          ; l'Agathe d'avant
