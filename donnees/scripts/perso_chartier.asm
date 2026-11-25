; ============================================================
;  AIGUILLAGE de Mme Chartier (A3) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Mme Chartier (MOU-10, salle A12) n'a qu'UN script dans son fichier d'ecran : celui-ci.
;    1. « Le mot de retard » est EN COURS                -> Script_RetardChartier (mot_de_retard.asm)
;    2. sinon : « Cahier oublie » et la Mme Chartier ordinaire -> Script_CahierChartier (cahier_oublie.asm), qui sait deja
;       toute seule « pas commencee / en cours / finie » (et passe la main a Script_CollegeChartier une fois finie).
;  Le `proposer` de « Cahier oublie » n'est donc PAS reecrit ici : son script commence la mission lui-meme (inchange, test_paquet_a).
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoChartier", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_ChartierAiguillage:
    aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, Script_RetardChartier             ; « Le mot de retard » en cours
    aller Script_CahierChartier                                                 ; « Cahier oublie », puis la Mme Chartier ordinaire
