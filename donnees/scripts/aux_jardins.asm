; ============================================================
;  Mission « Aux jardins » (numero 4) : arroser les pousses avec papi Jacques, aux jardins partages.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/aux_jardins.txt (M_AUX_JARDINS, 4) ; textes : donnees/textes/aux_jardins.txt ; drapeaux : jardins_... (propres a l'eleve) ;
;  ecran : donnees/ecrans/bourg-16.txt (la lisiere du bois ; papi Jacques y est deja, jeu de personnages « ville »).
;
;  DEROULE (une etape = une personne ou un endroit) :
;    1. Papi Jacques, sur sa parcelle : « Tu m'aides a arroser ? » (Oui / Plus tard), puis la consigne : aller voir les pousses.
;    2. Les pousses : A face a une rangee de pousses (en haut ou en bas de la parcelle) : un choix (arroser / regarder / toucher), toutes bonnes.
;    3. Papi Jacques : il donne des graines de capucine (objet existant co_gr_capucine), puis la fin de mission.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1) ; si le jeu s'arrete entre deux paroles, papi Jacques
;  redit l'objectif. UNE SEULE MISSION A LA FOIS : papi Jacques ne propose rien si une autre mission est en cours.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsAuxJardins", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  Papi Jacques, sur sa parcelle (BOURG-16) : son script est dans le fichier d'ecran
; ------------------------------------------------------------
Script_JardinsJacques:
    aiguiller DR_JARDINS_PRIS, DR_JARDINS_FINI, Script_JardinsMission   ; la mission est en cours
    autres_missions .ordinaire                                          ; une autre mission est en cours : il n'en propose pas
    proposer_offre DR_JARDINS_PRIS, DR_JARDINS_FINI, DR_JARDINS_PLUS_TARD, Script_JardinsMission, TEXTE_JARDINS_OFFRE, TEXTE_JARDINS_OFFRE_NON
    sinon DR_JARDINS_FINI, .nouveau_tour                                ; reportee : on redemande a la conversation suivante
.ordinaire
    dire TEXTE_JARDINS_ORDINAIRE
    fin
.nouveau_tour
    oter DR_JARDINS_PLUS_TARD
    aller Script_JardinsJacques

Script_JardinsMission:
    si DR_JARDINS_POUSSES, .fin
    si DR_JARDINS_PRIS, .rappel
    mission M_AUX_JARDINS               ; la mission commence : etape 1, zero point
    dire TEXTE_JARDINS_DEBUT
    points 1
    note 1
    poser DR_JARDINS_PRIS
    etape 2
    fin
.rappel
    dire TEXTE_JARDINS_RAPPEL
    fin
.fin                                    ; les pousses sont soignees : papi Jacques donne les graines
    dire TEXTE_JARDINS_FIN
    note 3
    note 4
    points 2
    poser DR_JARDINS_FINI
    donner_objet OBJET_CO_GR_CAPUCINE   ; les graines de capucine (objet existant) : avant fin_mission, qui sauve la partie
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin

; ------------------------------------------------------------
;  Les pousses (declencheurs de BOURG-16, avec A : la rangee du haut et celle du bas de la parcelle)
; ------------------------------------------------------------
Script_JardinsPousses:
    sinon DR_JARDINS_PRIS, .simple      ; avant la mission : seulement de la terre
    si DR_JARDINS_FINI, .simple
    si DR_JARDINS_POUSSES, .deja
    choix TEXTE_JARDINS_POUSSES
    selon .arrose, .regarde, .touche    ; trois facons, toutes bonnes
.arrose
    dire TEXTE_JARDINS_POUSSES_A
    aller .suite
.regarde
    dire TEXTE_JARDINS_POUSSES_B
    aller .suite
.touche
    dire TEXTE_JARDINS_POUSSES_C
.suite
    dire TEXTE_JARDINS_POUSSES_FIN
    note 2
    points 1
    poser DR_JARDINS_POUSSES
    etape 3
    fin
.deja
    dire TEXTE_JARDINS_DEJA
    fin
.simple
    dire TEXTE_JARDINS_SIMPLE
    fin
