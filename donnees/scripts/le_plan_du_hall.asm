; ============================================================
;  Mission « Le plan du hall » (paquet A du reservoir, A13, numero 6, episode 9) : Karim apprend a lire le plan ; on va voir trois endroits.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/le_plan_du_hall.txt (M_LE_PLAN_DU_HALL, 6) ; textes : donnees/textes/le_plan_du_hall.txt ; drapeaux : plan_... (propres a l'eleve) ;
;  ecrans : MOU-08 (Karim, AIGUILLAGE donnees/scripts/perso_karim.asm), MOU-10 (le tableau), MOU-11 (le comptoir du self), MOU-12 (le bureau de Lise).
;
;  LIMITE DU MOTEUR : `mode=marche` n'est pas lu (docs/v2/40). L'endroit est une zone que l'on REGARDE avec A, devant soi.
;
;  DEROULE (SIMPL-B : 3 etapes, vues du joueur : « va voir et reviens ») :
;    1. Karim, au hall (MOU-08) : PARLER a Karim lance la mission (aucune question : plus de « Tu as un moment ? »). Il dit : chez Lise, son bureau.   etape 2
;    2. Le bureau de Lise (MOU-12) : A devant le bureau. UN SEUL endroit a lire (avant : trois). Le tableau de A12 (MOU-10) et le comptoir du self (MOU-11)
;       gardent leur declencheur mais ne comptent plus : ils disent seulement ce qu'ils sont.                                                          etape 3
;    3. Karim, au hall : il dit « Tu as vu Lise ! », donne l'autocollant « le plan du hall » (`donner_objet`), fin de mission.
;
;  RELANCE : on revient 3 fois de suite voir Karim sans etre alle chez Lise : l'indice dit OU aller (la porte en haut du hall, a droite).
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1, rien n'est retire) : 1 (Karim), 2 (le bureau), 1 (le retour).
;  Regarder deux fois le bureau ne donne rien de plus et ne coute rien ; Karim redit ce qui reste. Avant la mission, chaque zone dit un mot simple.
;  UNE SEULE MISSION A LA FOIS (docs/v2/42, section 2) : l'aiguillage de Karim ne la propose pas si une autre mission est en cours.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsLePlanDuHall", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  Karim (MOU-08) : appele par son aiguillage, la mission est en cours ou vient d'etre acceptee (Oui)
; ------------------------------------------------------------
Script_PlanKarim:
    si DR_PLAN_PRIS, .suite
    mission M_LE_PLAN_DU_HALL           ; la mission commence : etape 1, zero point
    dire TEXTE_PLAN_DEBUT
    points 1                            ; il a montre le plan
    note 1
    poser DR_PLAN_PRIS
    etape 2
    fin
.suite
    sinon DR_PLAN_BUREAU, .reste
    dire TEXTE_PLAN_FIN                 ; le bureau de Lise est vu
    dire TEXTE_PLAN_RETENIR             ; TEXTES-H : « A retenir », dit par Timothee
    note 4
    points 1
    poser DR_PLAN_FINI
    donner_objet OBJET_EL_PLAN_HALL     ; l'autocollant « le plan du hall » (objet existant) : avant fin_mission, qui sauve la partie
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin
.reste
    relance .indice                     ; RELANCE : 3e retour de suite sans etre alle chez Lise : l'indice dit OU aller
.consigne
    dire TEXTE_PLAN_RAPPEL
    fin
.indice
    dire TEXTE_PLAN_INDICE
    aller .consigne

; ------------------------------------------------------------
;  L'endroit : le bureau de Lise (MOU-12, A). Les deux autres (tableau de A12, comptoir du self) ne comptent plus.
; ------------------------------------------------------------
Script_PlanBureau:
    sinon DR_PLAN_PRIS, .simple         ; avant la mission : seulement un bureau
    si DR_PLAN_FINI, .simple
    si DR_PLAN_BUREAU, .deja
    dire TEXTE_PLAN_BUREAU
    note 2
    note 3
    points 2                            ; l'endroit lu + le chemin trouve
    poser DR_PLAN_BUREAU
    etape 3                             ; retour chez Karim
    fin
.deja
    dire TEXTE_PLAN_DEJA
    fin
.simple
    dire TEXTE_PLAN_BUREAU_SIMPLE
    fin

Script_PlanSalle:                       ; plus une etape : il dit seulement ce qu'il est
    dire TEXTE_PLAN_SALLE_SIMPLE
    fin

Script_PlanSelf:
    dire TEXTE_PLAN_SELF_SIMPLE
    fin
