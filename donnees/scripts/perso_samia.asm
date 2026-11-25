; ============================================================
;  AIGUILLAGE de Samia (A3) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Samia (MOU-06, la grille) n'a qu'UN script dans son fichier d'ecran : celui-ci.
;    1. « Le mot de retard » est EN COURS                          -> Script_RetardSamia (mot_de_retard.asm)
;    2. « Cinq lieux » / « Derriere la grille » (la visite) pas finie -> Script_VisiteSamia (scripts_visite.asm, qui lance la visite)
;    3. une AUTRE mission est en cours                               -> la Samia ordinaire (une seule mission a la fois, regle 2.4)
;    4. rien n'est en cours : « Le mot de retard » commence ici     -> Script_RetardSamia
;    5. sinon (tout est fini)                                        -> Script_CollegeSamia (scripts_college.asm)
;  Le point 3 est le garde-fou de la regle « une seule mission a la fois » : Samia ne propose pas de retard a qui est deja en mission.
;  Mission de plus pour un autre adulte du meme genre : copier ces lignes de garde (une par mission qui existe).
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoSamia", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_SamiaAiguillage:
    aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, Script_RetardSamia                ; « Le mot de retard » en cours
    si DR_VISITE_LIEUX_FINI, .apresVisite
    aller Script_VisiteSamia                                                    ; la visite n'est pas finie : Samia est un lieu de la visite
.apresVisite
    aiguiller DR_PORTES_PRIS, DR_PORTES_FINI, .ordinaire                        ; « Les trois portes » en cours
    aiguiller DR_OSER_PRIS, DR_OSER_FINI, .ordinaire                            ; « Oser demander » en cours
    aiguiller DR_CAHIER_PRIS, DR_CAHIER_FINI, .ordinaire                        ; « Cahier oublie » en cours
    aiguiller DR_PLATEAU_PRIS, DR_PLATEAU_FINI, .ordinaire                      ; « Le premier plateau » en cours
    aiguiller DR_PARLER_PRIS, DR_PARLER_FINI, .ordinaire                        ; « A qui parler ? » en cours
    aiguiller DR_RESPIRE_PRIS, DR_RESPIRE_FINI, .ordinaire                      ; « Je respire » en cours
    aiguiller DR_SAC_PRIS, DR_SAC_FINI, .ordinaire                              ; « Mon sac, tout seul » en cours
    aiguiller DR_SPORT_PRIS, DR_SPORT_FINI, .ordinaire                              ; « Mon sac, tout seul » en cours
    aiguiller DR_CHEMIN_PRIS, DR_CHEMIN_FINI, .ordinaire                              ; « Mon sac, tout seul » en cours
    proposer DR_RETARD_PRIS, DR_RETARD_FINI, Script_RetardSamia                 ; « Le mot de retard » a commencer
.ordinaire
    aller Script_CollegeSamia                                                   ; la Samia ordinaire
