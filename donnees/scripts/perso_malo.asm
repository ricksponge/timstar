; ============================================================
;  AIGUILLAGE de Malo (A12, M2, Foot) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Malo (MOU-07) n'a qu'UN script dans son fichier d'ecran : celui-ci. Il porte la visite (les deux missions de l'episode 1).
;  ORDRE DES LIGNES, de haut en bas :
;    0. une mission de Malo est EN COURS : « La recreation » -> Script_RecreMalo (recreation.asm) ; « Tir au but » -> Script_FootMalo (foot.asm) ;
;       la visite (« Derriere la grille », « Cinq lieux ») -> Script_VisiteMalo (scripts_visite.asm)
;    1. une AUTRE mission est en cours (`autres_missions`, src/script.inc)  -> comme avant (une seule mission a la fois)
;    2. sinon il PROPOSE « Tir au but » : le script de la mission pose sa propre question (Oui / Plus tard) et leve foot_plus_tard en disant non
;    3. « Plus tard » : la fois suivante Malo est comme avant (il ouvre la visite, ou il est le Malo ordinaire) et baisse foot_plus_tard : la fois
;       d'apres, il repropose. Le tir au but n'est jamais cache derriere la visite (ordre libre) ni la visite derriere lui : un tour sur deux.
;  « La recreation » ne commence que apres la visite (Karim, dans la cour, ne la propose qu'alors) : jamais en meme temps.
;  Une mission de plus pour Malo : une ligne `aiguiller` en haut, une ligne de proposition. Une mission de plus pour le JEU : `autres_missions`.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoMalo", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_MaloAiguillage:
    aiguiller DR_RECRE_PRIS, DR_RECRE_FINI, Script_RecreMalo                    ; « La recreation » en cours
    aiguiller DR_FOOT_PRIS, DR_FOOT_FINI, Script_FootMalo                       ; « Tir au but » en cours
    aiguiller DR_VISITE_GRILLE_PRIS, DR_VISITE_GRILLE_FINI, Script_VisiteMalo   ; la visite, mission 1, en cours
    aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, Script_VisiteMalo     ; la visite, mission 2, en cours
    autres_missions .ordinaire                                                  ; une autre mission est en cours : Malo n'en propose pas
    proposer_reporte DR_FOOT_PRIS, DR_FOOT_FINI, DR_FOOT_PLUS_TARD, Script_FootMalo   ; « Tir au but » pose sa propre question
    sinon DR_FOOT_FINI, .nouveau_tour                                           ; reporte : un tour comme avant, puis il repropose
.ordinaire
    aller Script_VisiteMalo                                                     ; la visite, ou le Malo d'avant
.nouveau_tour
    oter DR_FOOT_PLUS_TARD
    aller Script_VisiteMalo
