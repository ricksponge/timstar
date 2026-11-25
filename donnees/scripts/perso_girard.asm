; ============================================================
;  AIGUILLAGE de Rene Girard (« Le doudou perdu », « Un pain merci ») : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Rene (BOURG-02) n'a qu'UN script dans son fichier d'ecran : celui-ci. Il ne propose rien : « Un pain merci » commence chez Sophie.
;    1. « Un pain merci » est EN COURS  -> Script_PainGirard (un_pain_merci.asm)
;    2. sinon : comme avant              -> Script_DoudouGirard (doudou_perdu.asm : le texte d'avant, ou le temoin de « Le doudou perdu »)
;  Les scripts cibles sont en banque BANQUE_SCRIPTS (9), comme celui-ci : un `aller` ne change pas de banque.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoGirard", ROMX, BANK[BANQUE_SCRIPTS]

Script_GirardAiguillage:
    aiguiller DR_PAIN_PRIS, DR_PAIN_FINI, Script_PainGirard             ; « Un pain merci » en cours
    aller Script_DoudouGirard                                           ; le Girard d'avant
