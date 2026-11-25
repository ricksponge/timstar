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
    aiguiller DR_VISITE_GRILLE_PRIS, DR_VISITE_GRILLE_FINI, .enc\@
    aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, .enc\@
    aiguiller DR_PORTES_PRIS, DR_PORTES_FINI, .enc\@
    aiguiller DR_OSER_PRIS, DR_OSER_FINI, .enc\@
    aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, .enc\@
    aiguiller DR_CAHIER_PRIS, DR_CAHIER_FINI, .enc\@
    aiguiller DR_PARLER_PRIS, DR_PARLER_FINI, .enc\@
    aiguiller DR_RESPIRE_PRIS, DR_RESPIRE_FINI, .enc\@
    aiguiller DR_SAC_PRIS, DR_SAC_FINI, .enc\@
    aiguiller DR_CARNET_PRIS, DR_CARNET_FINI, .enc\@
    aiguiller DR_SPORT_PRIS, DR_SPORT_FINI, .enc\@
    aiguiller DR_CHEMIN_PRIS, DR_CHEMIN_FINI, .enc\@
    aiguiller DR_QUATRE_PRIS, DR_QUATRE_FINI, .enc\@
    aiguiller DR_COIN_PRIS, DR_COIN_FINI, .enc\@
    aiguiller DR_RECRE_PRIS, DR_RECRE_FINI, .enc\@
    aiguiller DR_AFFICHE_PRIS, DR_AFFICHE_FINI, .enc\@
    aiguiller DR_AIDER_PRIS, DR_AIDER_FINI, .enc\@
    aiguiller DR_KARATE_PRIS, DR_KARATE_FINI, .enc\@
    aiguiller DR_FOOT_PRIS, DR_FOOT_FINI, .enc\@
    aiguiller DR_PLATEAU_PRIS, DR_PLATEAU_FINI, .enc\@
    aiguiller DR_CDI_PRIS, DR_CDI_FINI, .enc\@
    aiguiller DR_PERM_PRIS, DR_PERM_FINI, .enc\@
    aiguiller DR_LIVRE_PRIS, DR_LIVRE_FINI, .enc\@
    aiguiller DR_ETANG_PRIS, DR_ETANG_FINI, .enc\@
    aiguiller DR_JARDINS_PRIS, DR_JARDINS_FINI, .enc\@
    aiguiller DR_PARC_PRIS, DR_PARC_FINI, .enc\@
    aiguiller DR_VEST_PRIS, DR_VEST_FINI, .enc\@
    aiguiller DR_LEA_PRIS, DR_LEA_FINI, .enc\@
    aiguiller DR_PLAN_PRIS, DR_PLAN_FINI, .enc\@
    aiguiller DR_RYTHME_PRIS, DR_RYTHME_FINI, .enc\@
    aiguiller DR_ROLES_PRIS, DR_ROLES_FINI, .enc\@
    aiguiller DR_PAIN_PRIS, DR_PAIN_FINI, .enc\@
    aller .libre\@
.enc\@                          ; CINQ-LIEUX : une autre mission est en cours. On DEMANDE (jamais de blocage) : Non = comme avant ; Oui = on continue,
    choix TEXTE_CHANGER_MISSION ; et c'est `mission N` (missions.asm) qui laisse l'ancienne, si le personnage en commence bien une autre.
    selon .oui\@, .non\@
.non\@
    aller \1
.oui\@
.libre\@
ENDM

