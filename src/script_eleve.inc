; =====================================================;  `autres_missions` : LA liste des missions de Timothee (M2, 25 novembre 2026). UN SEUL ENDROIT pour tout le jeu.
;  Inclus a la fin de script.inc.
;
; AVENTURE: eleve
; =====================================================
;
; `autres_missions Script_Cible` : « une autre mission de Timothee est en cours : on ne commence rien, on va a Script_Cible ».
;    LA LISTE DE TOUTES LES MISSIONS DE L'ELEVE est ici, et nulle part ailleurs : une mission de plus = UNE ligne de plus ici (le test
;    test_missions_libres.test_la_garde_couvre_toutes_les_missions_de_l_eleve le verifie : il lit donnees/missions/*.txt).
;    A mettre juste AVANT `mission M_xxx` (ou avant les `proposer` d'un aiguillage), apres le test « ma mission est en cours / finie ».
;    Cout : 11 octets par mission, dans la banque du script (jamais en banque 0).
MACRO autres_missions
    aiguiller DR_VISITE_GRILLE_PRIS, DR_VISITE_GRILLE_FINI, \1
    aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, \1
    aiguiller DR_PORTES_PRIS, DR_PORTES_FINI, \1
    aiguiller DR_OSER_PRIS, DR_OSER_FINI, \1
    aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, \1
    aiguiller DR_CAHIER_PRIS, DR_CAHIER_FINI, \1
    aiguiller DR_PARLER_PRIS, DR_PARLER_FINI, \1
    aiguiller DR_RESPIRE_PRIS, DR_RESPIRE_FINI, \1
    aiguiller DR_SAC_PRIS, DR_SAC_FINI, \1
    aiguiller DR_CARNET_PRIS, DR_CARNET_FINI, \1
    aiguiller DR_SPORT_PRIS, DR_SPORT_FINI, \1
    aiguiller DR_CHEMIN_PRIS, DR_CHEMIN_FINI, \1
    aiguiller DR_QUATRE_PRIS, DR_QUATRE_FINI, \1
    aiguiller DR_COIN_PRIS, DR_COIN_FINI, \1
    aiguiller DR_RECRE_PRIS, DR_RECRE_FINI, \1
    aiguiller DR_AFFICHE_PRIS, DR_AFFICHE_FINI, \1
    aiguiller DR_AIDER_PRIS, DR_AIDER_FINI, \1
    aiguiller DR_KARATE_PRIS, DR_KARATE_FINI, \1
    aiguiller DR_FOOT_PRIS, DR_FOOT_FINI, \1
    aiguiller DR_PLATEAU_PRIS, DR_PLATEAU_FINI, \1
    aiguiller DR_CDI_PRIS, DR_CDI_FINI, \1
    aiguiller DR_PERM_PRIS, DR_PERM_FINI, \1
    aiguiller DR_LIVRE_PRIS, DR_LIVRE_FINI, \1
    aiguiller DR_ETANG_PRIS, DR_ETANG_FINI, \1
    aiguiller DR_JARDINS_PRIS, DR_JARDINS_FINI, \1
    aiguiller DR_PARC_PRIS, DR_PARC_FINI, \1
    aiguiller DR_VEST_PRIS, DR_VEST_FINI, \1
    aiguiller DR_LEA_PRIS, DR_LEA_FINI, \1
    aiguiller DR_PLAN_PRIS, DR_PLAN_FINI, \1
    aiguiller DR_RYTHME_PRIS, DR_RYTHME_FINI, \1
    aiguiller DR_ROLES_PRIS, DR_ROLES_FINI, \1
    aiguiller DR_PAIN_PRIS, DR_PAIN_FINI, \1
ENDM

