; ============================================================
;  AIGUILLAGE d'Agathe (A12, A16) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Agathe (MOU-07) n'a qu'UN script dans son fichier d'ecran : celui-ci.
;    1. « La recreation » est EN COURS  -> Script_RecreAgathe (recreation.asm) : elle accueille, la mission finit
;    2. « Le jeu de roles » est EN COURS -> Script_RolesAgathe (le_jeu_de_roles.asm)
;    3. une AUTRE mission est en cours (`autres_missions`)  -> l'Agathe d'avant (une seule mission a la fois)
;    4. sinon elle PROPOSE « Le jeu de roles » (A16) : « On joue a un jeu ? » (Oui / Plus tard). « Plus tard » : elle est comme avant cette fois-ci,
;       puis elle redemande a la conversation suivante.
;    5. sinon : comme avant             -> Script_CollegeAgathe (scripts_college.asm)
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoAgathe", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_AgatheAiguillage:
    aiguiller DR_RECRE_PRIS, DR_RECRE_FINI, Script_RecreAgathe          ; « La recreation » en cours
    aiguiller DR_ROLES_PRIS, DR_ROLES_FINI, Script_RolesAgathe          ; « Le jeu de roles » en cours
    autres_missions .ordinaire                                          ; une autre mission est en cours : Agathe n'en propose pas
    proposer_offre DR_ROLES_PRIS, DR_ROLES_FINI, DR_ROLES_PLUS_TARD, Script_RolesAgathe, TEXTE_ROLES_OFFRE, TEXTE_ROLES_OFFRE_NON
    sinon DR_ROLES_FINI, .nouveau_tour                                  ; reportee : un tour comme avant, puis elle redemande
.ordinaire
    aller Script_CollegeAgathe                                          ; l'Agathe d'avant
.nouveau_tour
    oter DR_ROLES_PLUS_TARD
    aller Script_CollegeAgathe
