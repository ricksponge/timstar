; ============================================================
;  AIGUILLAGE de Louane (B3, A15, M2) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Louane (MOU-05) n'a qu'UN script dans son fichier d'ecran : celui-ci. Elle peut ouvrir la visite (episode 1), comme Samia et Malo.
;  M2 (25 nov. 2026) : la visite est une mission comme les autres, aucune n'est obligatoire ni cachee derriere une autre.
;    1. « Aider Louane » est EN COURS                                             -> Script_AiderLouane (aider_louane.asm)
;    2. « Derriere la grille » ou « Cinq lieux » (la visite) est EN COURS         -> Script_VisiteLouane (scripts_visite.asm)
;      (et « A son rythme » en cours                                              -> Script_RythmeLouane, a_son_rythme.asm)
;    3. une AUTRE mission est en cours (`autres_missions`)                         -> la Louane ordinaire (une seule mission a la fois)
;    4. sinon elle LANCE la visite si elle n'est pas commencee (SIMPL-A : sans question), puis elle PROPOSE « Aider Louane », puis « A son rythme » (A17). Elle demande d'abord
;       « Tu as un moment ? » ; « Plus tard » passe a la suivante.
;    5. la liste est finie : s'il reste une mission pas finie, on baisse les « plus tard » et on recommence le tour ; sinon
;       -> Script_CollegeLouane (scripts_college.asm)
;  Une mission de plus pour Louane : une ligne `aiguiller` en haut, une ligne de proposition, une ligne au tour.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoLouane", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_LouaneAiguillage:
    aiguiller DR_AIDER_PRIS, DR_AIDER_FINI, Script_AiderLouane                  ; « Aider Louane » en cours
    aiguiller DR_RYTHME_PRIS, DR_RYTHME_FINI, Script_RythmeLouane               ; « A son rythme » en cours (A17)
    aiguiller DR_VISITE_GRILLE_PRIS, DR_VISITE_GRILLE_FINI, Script_VisiteLouane ; la visite, mission 1, en cours
    aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, Script_VisiteLouane   ; la visite, mission 2, en cours
    autres_missions .ordinaire                                                  ; une autre mission est en cours : Louane n'en propose pas
    proposer DR_VISITE_GRILLE_PRIS, DR_VISITE_GRILLE_FINI, Script_VisiteLouane  ; SIMPL-A : la visite se LANCE en parlant a Louane (plus de question)
    proposer_offre_echo DR_AIDER_PRIS, DR_AIDER_FINI, DR_AIDER_PLUS_TARD, Script_AiderLouane, TEXTE_OFFRE_LOUANE, TEXTE_OFFRE_LOUANE_NON, TEXTE_OFFRE_LOUANE_OUI
    proposer_offre DR_RYTHME_PRIS, DR_RYTHME_FINI, DR_RYTHME_PLUS_TARD, Script_RythmeLouane, TEXTE_RYTHME_OFFRE, TEXTE_RYTHME_OFFRE_NON   ; « A son rythme » (A17) : en dernier
    sinon DR_VISITE_GRILLE_FINI, .nouveau_tour                                  ; la liste est faite : une mission reportee reste a jouer
    sinon DR_AIDER_FINI, .nouveau_tour
    sinon DR_RYTHME_FINI, .nouveau_tour
.ordinaire
    aller Script_CollegeLouane                                                  ; la Louane ordinaire
.nouveau_tour
    oter DR_AIDER_PLUS_TARD
    oter DR_RYTHME_PLUS_TARD
    aller Script_LouaneAiguillage                                               ; on recommence : la premiere mission pas finie est reproposee
