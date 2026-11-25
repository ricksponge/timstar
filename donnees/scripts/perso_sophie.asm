; ============================================================
;  AIGUILLAGE de Sophie Garnier (« Le doudou perdu », « Un pain merci ») : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Sophie (BOURG-04) n'a qu'UN script dans son fichier d'ecran : celui-ci.
;    1. « Un pain merci » est EN COURS  -> Script_PainSophie (un_pain_merci.asm)
;    2. une AUTRE mission est en cours (`autres_missions`)  -> la Sophie d'avant (une seule mission a la fois ; « Le doudou perdu » la garde comme temoin)
;    3. sinon elle PROPOSE « Un pain merci » : « Tu as un moment ? » (Oui / Plus tard). « Plus tard » : elle est comme avant cette fois-ci, puis redemande.
;    4. sinon : comme avant -> Script_DoudouSophie (doudou_perdu.asm : le texte d'avant, ou le temoin de « Le doudou perdu »)
;  Les scripts cibles sont en banque BANQUE_SCRIPTS (9), comme celui-ci : un `aller` ne change pas de banque.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoSophie", ROMX, BANK[BANQUE_SCRIPTS]

Script_SophieAiguillage:
    aiguiller DR_PAIN_PRIS, DR_PAIN_FINI, Script_PainSophie             ; « Un pain merci » en cours
    autres_missions .ordinaire                                          ; une autre mission est en cours : Sophie n'en propose pas
    proposer_offre DR_PAIN_PRIS, DR_PAIN_FINI, DR_PAIN_PLUS_TARD, Script_PainSophie, TEXTE_PAIN_OFFRE, TEXTE_PAIN_OFFRE_NON
    sinon DR_PAIN_FINI, .nouveau_tour                                   ; reportee : un tour comme avant, puis elle redemande
.ordinaire
    aller Script_DoudouSophie                                           ; la Sophie d'avant
.nouveau_tour
    oter DR_PAIN_PLUS_TARD
    aller Script_DoudouSophie
