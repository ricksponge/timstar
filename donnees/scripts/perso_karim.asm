; ============================================================
;  AIGUILLAGE de Karim (T98, A3, A9) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Karim (MOU-08) n'a qu'UN script dans son fichier d'ecran : celui-ci. Il regarde l'etat des missions et passe la main au script
;  de la bonne. Les scripts des missions ne se connaissent pas entre eux.
;    0. « Quatre adultes » est EN COURS (A8)                                               -> Script_QuatreKarim (quatre_adultes.asm)
;    1. « Cinq lieux » (la visite) est EN COURS : Karim est le lieu 1 de la visite       -> Script_VisiteKarim (scripts_visite.asm)
;    2. « Le mot de retard » est EN COURS : Karim donne le mot                            -> Script_RetardKarim (mot_de_retard.asm)
;    2b. « Karate » est EN COURS                                                         -> Script_KarateKarim (karate.asm)
;    3. « Oser demander » est EN COURS : on lui reparle                                    -> Script_OserKarim (oser_demander.asm)
;    4. « A qui parler ? » est EN COURS : on lui reparle                                   -> Script_ParlerKarim (a_qui_parler.asm)
;    5. une AUTRE mission (d'un autre personnage) est en cours : le Karim ordinaire (une seule mission a la fois, regle 2.4)
;    6. « Oser demander » n'est pas commencee : elle commence ici                          -> Script_OserKarim
;    7. « A qui parler ? » n'est pas commencee : elle commence ici                         -> Script_ParlerKarim
;    8. « Karate » n'est pas commencee : elle commence ici (la derniere des trois, apres « Oser demander » et « A qui parler ? »)  -> Script_KarateKarim
;    9. sinon (tout est fini, ou pas commence) : le Karim ordinaire                        -> Script_CollegeKarim (scripts_college.asm)
;  Une mission de plus pour Karim : DEUX lignes ici (un `aiguiller`, un `proposer`), rien dans les autres missions.
;  Les scripts cibles sont dans la banque BANQUE_SCRIPTS_SUITE, comme celui-ci (un `aller` ne change pas de banque).
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoKarim", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_KarimAiguillage:
    aiguiller DR_QUATRE_PRIS, DR_QUATRE_FINI, Script_QuatreKarim                ; « Quatre adultes » en cours (A8)
    aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, Script_VisiteKarim    ; « Cinq lieux » en cours
    aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, Script_RetardKarim                ; « Le mot de retard » en cours
    aiguiller DR_OSER_PRIS, DR_OSER_FINI, Script_OserKarim                      ; « Oser demander » en cours
    aiguiller DR_PARLER_PRIS, DR_PARLER_FINI, Script_ParlerKarim                ; « A qui parler ? » en cours
    aiguiller DR_KARATE_PRIS, DR_KARATE_FINI, Script_KarateKarim                ; « Karate » en cours
    aiguiller DR_VISITE_GRILLE_PRIS, DR_VISITE_GRILLE_FINI, .ordinaire         ; une autre mission est en cours : Karim n'en propose pas
    aiguiller DR_PORTES_PRIS, DR_PORTES_FINI, .ordinaire
    aiguiller DR_CAHIER_PRIS, DR_CAHIER_FINI, .ordinaire
    aiguiller DR_PLATEAU_PRIS, DR_PLATEAU_FINI, .ordinaire
    aiguiller DR_RESPIRE_PRIS, DR_RESPIRE_FINI, .ordinaire
    aiguiller DR_SAC_PRIS, DR_SAC_FINI, .ordinaire
    aiguiller DR_SPORT_PRIS, DR_SPORT_FINI, .ordinaire
    aiguiller DR_CHEMIN_PRIS, DR_CHEMIN_FINI, .ordinaire
    aiguiller DR_CARNET_PRIS, DR_CARNET_FINI, .ordinaire
    aiguiller DR_AFFICHE_PRIS, DR_AFFICHE_FINI, .ordinaire
    aiguiller DR_AIDER_PRIS, DR_AIDER_FINI, .ordinaire
    aiguiller DR_COIN_PRIS, DR_COIN_FINI, .ordinaire
    aiguiller DR_RECRE_PRIS, DR_RECRE_FINI, .ordinaire
    proposer DR_OSER_PRIS, DR_OSER_FINI, Script_OserKarim                       ; « Oser demander » a commencer
    proposer DR_PARLER_PRIS, DR_PARLER_FINI, Script_ParlerKarim                 ; « A qui parler ? » a commencer
    proposer DR_KARATE_PRIS, DR_KARATE_FINI, Script_KarateKarim                 ; « Karate » a commencer (apres les deux autres : voir ci-dessus)
.ordinaire
    aller Script_CollegeKarim                                                   ; le Karim ordinaire
