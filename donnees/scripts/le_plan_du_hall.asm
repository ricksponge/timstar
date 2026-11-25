; ============================================================
;  Mission « Le plan du hall » (paquet A du reservoir, A13, numero 6, episode 9) : Karim apprend a lire le plan ; on va voir trois endroits.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/le_plan_du_hall.txt (M_LE_PLAN_DU_HALL, 6) ; textes : donnees/textes/le_plan_du_hall.txt ; drapeaux : plan_... (propres a l'eleve) ;
;  ecrans : MOU-08 (Karim, AIGUILLAGE donnees/scripts/perso_karim.asm), MOU-10 (le tableau), MOU-11 (le comptoir du self), MOU-12 (le bureau de Lise).
;
;  LIMITE DU MOTEUR : `mode=marche` n'est pas lu (docs/v2/40). Chaque endroit est une zone que l'on REGARDE avec A, devant soi.
;
;  DEROULE (une etape = une personne ou un objet, et un endroit) :
;    1. Karim, au hall (MOU-08) : « Tu as un moment ? » (Oui / Plus tard). Il nomme trois endroits. La mission commence.          etape 2
;    2. Le tableau de la salle A12 (MOU-10), le comptoir du self (MOU-11), le bureau de Lise (MOU-12) : A devant chacun, DANS L'ORDRE QU'ON VEUT.
;       Un point et une note par endroit, la premiere fois. Quand les trois sont vus : etape 3.
;    3. Karim, au hall : il dit « Tu as tout vu ! », donne l'autocollant « le plan du hall » (objet existant, `donner_objet`), fin de mission.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1, rien n'est retire) ; regarder deux fois un endroit ne donne rien
;  de plus et ne coute rien ; Karim redit ce qui reste. Avant la mission, chaque zone dit un mot simple et ne commence rien.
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
    note 1
    poser DR_PLAN_PRIS
    etape 2
    fin
.suite
    sinon DR_PLAN_SALLE, .reste
    sinon DR_PLAN_SELF, .reste
    sinon DR_PLAN_BUREAU, .reste
    dire TEXTE_PLAN_FIN                 ; les trois endroits sont vus
    points 1
    poser DR_PLAN_FINI
    donner_objet OBJET_EL_PLAN_HALL     ; l'autocollant « le plan du hall » (objet existant) : avant fin_mission, qui sauve la partie
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin
.reste
    dire TEXTE_PLAN_RAPPEL
    fin

; ------------------------------------------------------------
;  Les trois endroits (declencheurs, A) : tableau de la salle A12 (MOU-10), comptoir du self (MOU-11), bureau de Lise (MOU-12)
; ------------------------------------------------------------
Script_PlanSalle:
    sinon DR_PLAN_PRIS, .simple         ; avant la mission : seulement un tableau
    si DR_PLAN_FINI, .simple
    si DR_PLAN_SALLE, .deja
    dire TEXTE_PLAN_SALLE
    note 2
    points 1
    poser DR_PLAN_SALLE
    aller Script_PlanVu
.deja
    dire TEXTE_PLAN_DEJA
    fin
.simple
    dire TEXTE_PLAN_SALLE_SIMPLE
    fin

Script_PlanSelf:
    sinon DR_PLAN_PRIS, .simple
    si DR_PLAN_FINI, .simple
    si DR_PLAN_SELF, .deja
    dire TEXTE_PLAN_SELF
    note 3
    points 1
    poser DR_PLAN_SELF
    aller Script_PlanVu
.deja
    dire TEXTE_PLAN_DEJA
    fin
.simple
    dire TEXTE_PLAN_SELF_SIMPLE
    fin

Script_PlanBureau:
    sinon DR_PLAN_PRIS, .simple
    si DR_PLAN_FINI, .simple
    si DR_PLAN_BUREAU, .deja
    dire TEXTE_PLAN_BUREAU
    note 4
    points 1
    poser DR_PLAN_BUREAU
    aller Script_PlanVu
.deja
    dire TEXTE_PLAN_DEJA
    fin
.simple
    dire TEXTE_PLAN_BUREAU_SIMPLE
    fin

; Apres chaque endroit : si les trois sont vus, l'etape passe a « Karim, le hall »
Script_PlanVu:
    sinon DR_PLAN_SALLE, .fin
    sinon DR_PLAN_SELF, .fin
    sinon DR_PLAN_BUREAU, .fin
    etape 3
.fin
    fin
