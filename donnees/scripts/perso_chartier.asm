; ============================================================
;  AIGUILLAGE de Mme Chartier (A8) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Mme Chartier (MOU-10) n'a qu'UN script dans son fichier d'ecran : celui-ci.
;    1. « Quatre adultes » est EN COURS    -> Script_QuatreChartier (quatre_adultes.asm)
;    2. sinon : comme avant                -> Script_CahierChartier (cahier_oublie.asm : « Cahier oublie », puis son texte de la rentree)
;  Pendant « Quatre adultes », « Cahier oublie » ne commence pas : une seule mission a la fois.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoChartier", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_ChartierAiguillage:
    aiguiller DR_QUATRE_PRIS, DR_QUATRE_FINI, Script_QuatreChartier     ; « Quatre adultes » en cours
    aller Script_CahierChartier                                         ; comme avant
