; ============================================================
;  AIGUILLAGE de Samia (A3, A8) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Samia (MOU-06, la grille) n'a qu'UN script dans son fichier d'ecran : celui-ci. (Samia du hall, le temps de A9, est un autre
;  personnage d'un autre ecran : MOU-08, script ParlerSamia.)
;    1. « Quatre adultes » est EN COURS (A8)                          -> Script_QuatreSamia (quatre_adultes.asm)
;    2. « Le mot de retard » est EN COURS (A3)                        -> Script_RetardSamia (mot_de_retard.asm)
;    3. la visite n'est pas finie (elle la commence : Samia est la grille) -> Script_VisiteSamia (scripts_visite.asm)
;    4. une AUTRE mission est en cours                                -> la Samia ordinaire (une seule mission a la fois, regle 2.4)
;    5. rien n'est en cours : « Quatre adultes » commence ici (A8), puis « Le mot de retard » (A3) quand la premiere est finie
;    6. sinon (tout est fini)                                         -> Script_CollegeSamia (scripts_college.asm)
;  Le cas 3 passe AVANT les `proposer` : aucune mission ne commence pendant la visite, et ne prend le depart de la visite.
;  Le cas 4 est le garde-fou « une seule mission a la fois » : Samia ne propose rien a qui est deja en mission.
;  Mission de plus pour Samia : une ligne `aiguiller` en haut, une ligne de garde, une ligne `proposer`.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoSamia", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_SamiaAiguillage:
    aiguiller DR_QUATRE_PRIS, DR_QUATRE_FINI, Script_QuatreSamia                ; « Quatre adultes » en cours
    aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, Script_RetardSamia                ; « Le mot de retard » en cours
    sinon DR_VISITE_LIEUX_FINI, .visite                                         ; la visite n'est pas finie : Samia est un lieu de la visite
    aiguiller DR_PORTES_PRIS, DR_PORTES_FINI, .ordinaire                        ; « Les trois portes » en cours
    aiguiller DR_OSER_PRIS, DR_OSER_FINI, .ordinaire                            ; « Oser demander » en cours
    aiguiller DR_CAHIER_PRIS, DR_CAHIER_FINI, .ordinaire                        ; « Cahier oublie » en cours
    aiguiller DR_PARLER_PRIS, DR_PARLER_FINI, .ordinaire                        ; « A qui parler ? » en cours
    aiguiller DR_PLATEAU_PRIS, DR_PLATEAU_FINI, .ordinaire                      ; « Le premier plateau » en cours
    aiguiller DR_RESPIRE_PRIS, DR_RESPIRE_FINI, .ordinaire                      ; « Je respire » en cours
    aiguiller DR_SAC_PRIS, DR_SAC_FINI, .ordinaire                              ; « Mon sac, tout seul » en cours
    aiguiller DR_SPORT_PRIS, DR_SPORT_FINI, .ordinaire                          ; « Le sac de sport » en cours
    aiguiller DR_KARATE_PRIS, DR_KARATE_FINI, .ordinaire
    aiguiller DR_CHEMIN_PRIS, DR_CHEMIN_FINI, .ordinaire                        ; « Le bon chemin » en cours
    aiguiller DR_CARNET_PRIS, DR_CARNET_FINI, .ordinaire
    aiguiller DR_AFFICHE_PRIS, DR_AFFICHE_FINI, .ordinaire
    aiguiller DR_AIDER_PRIS, DR_AIDER_FINI, .ordinaire
    aiguiller DR_COIN_PRIS, DR_COIN_FINI, .ordinaire                            ; « Un coin calme » en cours
    aiguiller DR_RECRE_PRIS, DR_RECRE_FINI, .ordinaire                          ; « La recreation » en cours
    proposer DR_QUATRE_PRIS, DR_QUATRE_FINI, Script_QuatreSamia                 ; « Quatre adultes » a commencer
    proposer DR_RETARD_PRIS, DR_RETARD_FINI, Script_RetardSamia                 ; « Le mot de retard » a commencer
.ordinaire
    aller Script_CollegeSamia                                                   ; la Samia ordinaire
.visite
    aller Script_VisiteSamia                                                    ; la visite
