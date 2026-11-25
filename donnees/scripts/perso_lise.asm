; ============================================================
;  AIGUILLAGE de Lise (A8, A11) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Lise (MOU-12) n'a qu'UN script dans son fichier d'ecran : celui-ci. Aucune de ces missions ne commence chez Lise : elles
;  commencent ailleurs (Samia, Octave) ; il n'y a donc que des `aiguiller`.
;    1. « Quatre adultes » est EN COURS    -> Script_QuatreLise (quatre_adultes.asm)
;    2. « Un coin calme » est EN COURS     -> Script_CoinLise (un_coin_calme.asm)
;    3. sinon : Lise comme avant           -> Script_RespireLise (je_respire.asm : ses visites, puis « Je respire »)
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoLise", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_LiseAiguillage:
    aiguiller DR_QUATRE_PRIS, DR_QUATRE_FINI, Script_QuatreLise         ; « Quatre adultes » en cours
    aiguiller DR_COIN_PRIS, DR_COIN_FINI, Script_CoinLise               ; « Un coin calme » en cours
    aller Script_RespireLise                                            ; la Lise d'avant
