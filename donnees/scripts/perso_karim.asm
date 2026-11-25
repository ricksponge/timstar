; ============================================================
;  AIGUILLAGE de Karim (T98) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Karim (MOU-08) n'a qu'UN script dans son fichier d'ecran : celui-ci. Il regarde l'etat des missions et passe la main au script
;  de la bonne. Les scripts des missions ne se connaissent pas entre eux.
;    0. « Quatre adultes » est EN COURS (A8)                                               -> Script_QuatreKarim (quatre_adultes.asm)
;    1. « Cinq lieux » (la visite) est EN COURS : Karim est le lieu 1 de la visite       -> Script_VisiteKarim (scripts_visite.asm)
;    2. « Oser demander » est EN COURS : on lui reparle                                    -> Script_OserKarim (oser_demander.asm)
;    3. « Oser demander » n'est pas commencee : elle commence ici                          -> Script_OserKarim
;    4. sinon (tout est fini, ou pas commence) : le Karim ordinaire                        -> Script_CollegeKarim (scripts_college.asm)
;  Une mission de plus pour Karim (A3, A9...) : DEUX lignes ici (un `aiguiller`, un `proposer`), rien dans les autres missions.
;  Les trois scripts cibles sont dans la banque BANQUE_SCRIPTS_SUITE, comme celui-ci (un `aller` ne change pas de banque).
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoKarim", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_KarimAiguillage:
    aiguiller DR_QUATRE_PRIS, DR_QUATRE_FINI, Script_QuatreKarim                ; « Quatre adultes » en cours (A8)
    aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, Script_VisiteKarim    ; « Cinq lieux » en cours
    aiguiller DR_OSER_PRIS, DR_OSER_FINI, Script_OserKarim                      ; « Oser demander » en cours
    proposer DR_OSER_PRIS, DR_OSER_FINI, Script_OserKarim                                 ; « Oser demander » a commencer
    aller Script_CollegeKarim                                                   ; le Karim ordinaire
