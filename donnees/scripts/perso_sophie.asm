; ============================================================
;  AIGUILLAGE de Sophie Garnier (« Le doudou perdu », « Un pain merci ») : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Sophie (BOURG-04) n'a qu'UN script dans son fichier d'ecran : celui-ci. SIMPL-D : LUI PARLER lance « Un pain merci » (plus de question Oui / Plus tard).
;    1. « Un pain merci » est EN COURS  -> Script_PainSophie (un_pain_merci.asm)
;    2. « Un pain merci » est FINIE     -> la Sophie d'avant (Script_DoudouSophie : son texte d'avant, ou un bavardage sur « Le doudou perdu »)
;    3. une AUTRE mission est en cours (`autres_missions` : « On change de mission ? ») -> la Sophie d'avant (une seule mission a la fois)
;    4. sinon : la mission commence (Script_PainSophie)
;  Les scripts cibles sont en banque BANQUE_SCRIPTS (9), comme celui-ci : un `aller` ne change pas de banque.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoSophie", ROMX, BANK[BANQUE_SCRIPTS]

Script_SophieAiguillage:
    aiguiller DR_PAIN_PRIS, DR_PAIN_FINI, Script_PainSophie             ; « Un pain merci » en cours
    si DR_PAIN_FINI, .ordinaire                                         ; finie : comme avant
    autres_missions .ordinaire                                          ; une autre mission est en cours : Sophie n'en propose pas (sauf si on dit Oui)
    aller Script_PainSophie                                             ; on lui parle : la mission commence
.ordinaire
    aller Script_DoudouSophie                                           ; la Sophie d'avant
