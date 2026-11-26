; ============================================================
;  AIGUILLAGE de Samia (A3, A8, M2) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Samia (MOU-06, la grille) n'a qu'UN script dans son fichier d'ecran : celui-ci. (Samia du hall, le temps de A9, est un autre
;  personnage d'un autre ecran : MOU-08, script ParlerSamia.)
;  M2 (25 nov. 2026) : la visite est une mission comme les autres. Samia n'est plus « la visite » tant qu'elle n'est pas finie.
;    1. « Quatre adultes » ou « Le mot de retard » est EN COURS               -> Script_QuatreSamia / Script_RetardSamia
;    2. « Derriere la grille » ou « Cinq lieux » (la visite) est EN COURS      -> Script_VisiteSamia (scripts_visite.asm)
;    3. une AUTRE mission est en cours (`autres_missions`)                     -> la Samia ordinaire (une seule mission a la fois)
;    4. sinon elle LANCE la premiere mission pas finie, dans l'ordre : la visite, « Quatre adultes », « Le mot de retard ».
;       SIMPL-B (decision de l'auteur) : PARLER a Samia lance la mission, SANS question (plus de « Tu as une minute ? / Plus tard »). Le drapeau
;       `..._plus_tard` n'est plus pose ici : `proposer_reporte` le LIT encore (il passe son tour s'il est leve : les tests s'en servent).
;       Une mission finie, la suivante est lancee : aucune n'est cachee derriere une autre.
;    5. la liste est finie : s'il reste une mission pas finie, on baisse les « plus tard » et on recommence le tour ; sinon
;       -> Script_CollegeSamia (scripts_college.asm)
;  Mission de plus pour Samia : une ligne `aiguiller` en haut, une ligne de proposition, une ligne au tour.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoSamia", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_SamiaAiguillage:
    aiguiller DR_QUATRE_PRIS, DR_QUATRE_FINI, Script_QuatreSamia                ; « Quatre adultes » en cours
    aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, Script_RetardSamia                ; « Le mot de retard » en cours
    aiguiller DR_VISITE_GRILLE_PRIS, DR_VISITE_GRILLE_FINI, Script_VisiteSamia  ; la visite, mission 1, en cours
    aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, Script_VisiteSamia    ; la visite, mission 2, en cours
    autres_missions .ordinaire                                                  ; une autre mission est en cours : Samia n'en propose pas
    proposer DR_VISITE_GRILLE_PRIS, DR_VISITE_GRILLE_FINI, Script_VisiteSamia   ; SIMPL-A : la visite se LANCE en parlant a Samia (plus de question, pas de report)
    proposer_reporte DR_QUATRE_PRIS, DR_QUATRE_FINI, DR_QUATRE_PLUS_TARD, Script_QuatreSamia   ; SIMPL-B : plus de question « Tu as une minute ? » : parler lance la mission
    proposer_reporte DR_RETARD_PRIS, DR_RETARD_FINI, DR_RETARD_PLUS_TARD, Script_RetardSamia
    sinon DR_VISITE_GRILLE_FINI, .nouveau_tour                                  ; la liste est faite : une mission reportee reste a jouer
    sinon DR_QUATRE_FINI, .nouveau_tour
    sinon DR_RETARD_FINI, .nouveau_tour
.ordinaire
    aller Script_CollegeSamia                                                   ; la Samia ordinaire
.nouveau_tour
    oter DR_QUATRE_PLUS_TARD
    oter DR_RETARD_PLUS_TARD
    aller Script_SamiaAiguillage                                                ; on recommence : la premiere mission pas finie est reproposee
