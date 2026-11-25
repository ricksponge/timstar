; ============================================================
;  AIGUILLAGE de Louane (B3, A15) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Louane (MOU-05) n'a qu'UN script dans son fichier d'ecran : celui-ci. Elle ouvre la visite (episode 1) si on ne l'a jamais commencee.
;    1. « Aider Louane » est EN COURS                                             -> Script_AiderLouane (aider_louane.asm)
;    2. « Derriere la grille » ou « Cinq lieux » (la visite) est EN COURS         -> Script_VisiteLouane (scripts_visite.asm)
;    3. une AUTRE mission est en cours : la Louane ordinaire (une seule mission a la fois, regle 2.4)
;    4. la visite n'a jamais ete commencee                                        -> Script_VisiteLouane : elle ouvre la visite
;    5. « Aider Louane » n'est pas commencee : elle commence ici                  -> Script_AiderLouane
;    6. sinon (« Aider Louane » finie) : la Louane ordinaire                      -> Script_CollegeLouane (scripts_college.asm)
;  La ligne 4 est la seule dependance : Louane est aussi celle qui ouvre la visite (Samia et Malo l'ouvrent aussi). Aucune autre mission
;  n'est requise, et la visite n'a pas besoin d'etre finie : il suffit qu'elle ait ete ouverte (ou que l'on soit « libre » d'abord).
;  Une mission de plus pour Louane : DEUX lignes ici (un `aiguiller`, un `proposer`), rien dans les autres missions.
;  Les scripts cibles sont dans la banque BANQUE_SCRIPTS_SUITE, comme celui-ci (un `aller` ne change pas de banque).
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoLouane", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_LouaneAiguillage:
    aiguiller DR_AIDER_PRIS, DR_AIDER_FINI, Script_AiderLouane                  ; « Aider Louane » en cours
    aiguiller DR_VISITE_GRILLE_PRIS, DR_VISITE_GRILLE_FINI, Script_VisiteLouane ; la visite, mission 1, en cours
    aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, Script_VisiteLouane   ; la visite, mission 2, en cours
    aiguiller DR_PORTES_PRIS, DR_PORTES_FINI, .ordinaire
    aiguiller DR_CAHIER_PRIS, DR_CAHIER_FINI, .ordinaire
    aiguiller DR_OSER_PRIS, DR_OSER_FINI, .ordinaire
    aiguiller DR_PLATEAU_PRIS, DR_PLATEAU_FINI, .ordinaire
    aiguiller DR_RESPIRE_PRIS, DR_RESPIRE_FINI, .ordinaire
    aiguiller DR_SAC_PRIS, DR_SAC_FINI, .ordinaire
    aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, .ordinaire
    aiguiller DR_PARLER_PRIS, DR_PARLER_FINI, .ordinaire
    aiguiller DR_QUATRE_PRIS, DR_QUATRE_FINI, .ordinaire
    aiguiller DR_COIN_PRIS, DR_COIN_FINI, .ordinaire
    aiguiller DR_RECRE_PRIS, DR_RECRE_FINI, .ordinaire
    aiguiller DR_SPORT_PRIS, DR_SPORT_FINI, .ordinaire
    aiguiller DR_CHEMIN_PRIS, DR_CHEMIN_FINI, .ordinaire
    aiguiller DR_CARNET_PRIS, DR_CARNET_FINI, .ordinaire
    aiguiller DR_AFFICHE_PRIS, DR_AFFICHE_FINI, .ordinaire
    sinon DR_VISITE_GRILLE_PRIS, .visite                                        ; la visite n'a jamais commence : Louane l'ouvre
    proposer DR_AIDER_PRIS, DR_AIDER_FINI, Script_AiderLouane                   ; « Aider Louane » a commencer
.ordinaire
    aller Script_CollegeLouane                                                  ; la Louane ordinaire
.visite
    aller Script_VisiteLouane                                                   ; la visite
