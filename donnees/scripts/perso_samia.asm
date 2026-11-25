; ============================================================
;  AIGUILLAGE de Samia (A8) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Samia (MOU-06) n'a qu'UN script dans son fichier d'ecran : celui-ci.
;    1. « Quatre adultes » est EN COURS                                  -> Script_QuatreSamia (quatre_adultes.asm)
;    2. la visite n'est pas finie (elle la commence : Samia est la grille) -> Script_VisiteSamia (scripts_visite.asm)
;    3. « Quatre adultes » est a commencer (la visite est finie)         -> Script_QuatreSamia
;    4. sinon : Samia comme avant (la visite aiguille elle-meme vers la Samia ordinaire)
;  Le cas 2 passe AVANT le `proposer` : « Quatre adultes » ne commence jamais pendant la visite, et ne prend pas le depart de la visite.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoSamia", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_SamiaAiguillage:
    aiguiller DR_QUATRE_PRIS, DR_QUATRE_FINI, Script_QuatreSamia        ; « Quatre adultes » en cours
    sinon DR_VISITE_LIEUX_FINI, .visite                                 ; la visite n'est pas finie : elle garde Samia
    proposer DR_QUATRE_PRIS, DR_QUATRE_FINI, Script_QuatreSamia         ; « Quatre adultes » a commencer
.visite
    aller Script_VisiteSamia                                            ; la visite, ou la Samia ordinaire
