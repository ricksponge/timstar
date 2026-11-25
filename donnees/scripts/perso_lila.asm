; ============================================================
;  AIGUILLAGE de Lila (T98) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Lila (MOU-11) n'a qu'UN script dans son fichier d'ecran : celui-ci.
;    1. « Cinq lieux » (la visite) est EN COURS : Lila est le lieu 5 de la visite           -> Script_VisiteLila (scripts_visite.asm)
;    2. « Le premier plateau » est EN COURS ou a commencer                                   -> Script_PlateauLila (premier_plateau.asm)
;    3. sinon : la Lila ordinaire                                                            -> Script_CollegeLila (scripts_college.asm)
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoLila", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_LilaAiguillage:
    aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, Script_VisiteLila     ; « Cinq lieux » en cours
    aiguiller DR_PLATEAU_PRIS, DR_PLATEAU_FINI, Script_PlateauLila              ; « Le premier plateau » en cours
    autres_missions Script_CollegeLila                                          ; une autre mission est en cours : Lila n'en propose pas
    proposer DR_PLATEAU_PRIS, DR_PLATEAU_FINI, Script_PlateauLila               ; « Le premier plateau » a commencer
    aller Script_CollegeLila                                                    ; la Lila ordinaire
