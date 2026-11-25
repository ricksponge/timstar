; ============================================================
;  AIGUILLAGE de Malo (A12) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Malo (MOU-07) n'a qu'UN script dans son fichier d'ecran : celui-ci. Il porte la visite (les deux missions de l'episode 1).
;    1. « La recreation » est EN COURS  -> Script_RecreMalo (recreation.asm) : il montre les reperes, la mission finit
;    2. sinon : comme avant             -> Script_VisiteMalo (scripts_visite.asm : la visite, puis le Malo ordinaire)
;  « La recreation » ne commence que apres la visite (Karim, dans la cour, ne la propose qu'alors) : jamais en meme temps.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoMalo", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_MaloAiguillage:
    aiguiller DR_RECRE_PRIS, DR_RECRE_FINI, Script_RecreMalo            ; « La recreation » en cours
    aller Script_VisiteMalo                                             ; la visite, ou le Malo d'avant
