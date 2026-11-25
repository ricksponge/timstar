; ============================================================
;  Mission « À l'etang » (numero 3) : regarder les canards depuis le ponton avec papy Pierre, qui peche.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/a_l_etang.txt (M_A_L_ETANG, 3) ; textes : donnees/textes/a_l_etang.txt ; drapeaux : etang_... (propres a l'eleve) ;
;  ecran : donnees/ecrans/bourg-14.txt (l'etang ; papy Pierre y est deja, jeu de personnages « ville »).
;
;  DEROULE (une etape = une personne ou un endroit) :
;    1. Papy Pierre, au bout du ponton : « Tu viens voir les canards ? » (Oui / Plus tard), puis la consigne : regarder sans bruit.
;    2. Les canards : A face a l'eau, a droite du ponton : un choix (regarder / compter / ecouter), toutes les reponses conviennent.
;    3. Papy Pierre : il donne la carte du canard (objet existant co_carte_canard), puis la fin de mission.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1) ; si le jeu s'arrete entre deux paroles, papy Pierre
;  redit l'objectif. UNE SEULE MISSION A LA FOIS : papy Pierre ne propose rien si une autre mission est en cours.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsAlEtang", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  Papy Pierre, au bout du ponton (BOURG-14) : son script est dans le fichier d'ecran
; ------------------------------------------------------------
Script_EtangPierre:
    aiguiller DR_ETANG_PRIS, DR_ETANG_FINI, Script_EtangMission         ; la mission est en cours
    autres_missions .ordinaire                                          ; une autre mission est en cours : il n'en propose pas
    proposer_offre DR_ETANG_PRIS, DR_ETANG_FINI, DR_ETANG_PLUS_TARD, Script_EtangMission, TEXTE_ETANG_OFFRE, TEXTE_ETANG_OFFRE_NON
    sinon DR_ETANG_FINI, .nouveau_tour                                  ; reportee : on redemande a la conversation suivante
.ordinaire
    dire TEXTE_ETANG_ORDINAIRE
    fin
.nouveau_tour
    oter DR_ETANG_PLUS_TARD
    aller Script_EtangPierre

Script_EtangMission:
    si DR_ETANG_CANARDS, .fin
    si DR_ETANG_PRIS, .rappel
    mission M_A_L_ETANG                 ; la mission commence : etape 1, zero point
    dire TEXTE_ETANG_DEBUT
    points 1
    note 1
    poser DR_ETANG_PRIS
    etape 2
    fin
.rappel
    dire TEXTE_ETANG_RAPPEL
    fin
.fin                                    ; les canards sont vus : papy Pierre donne la carte
    dire TEXTE_ETANG_FIN
    note 3
    note 4
    points 2
    poser DR_ETANG_FINI
    donner_objet OBJET_CO_CARTE_CANARD  ; la carte du canard (objet existant) : avant fin_mission, qui sauve la partie
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin

; ------------------------------------------------------------
;  Les canards (declencheur de BOURG-14, avec A, face a l'eau a droite du ponton)
; ------------------------------------------------------------
Script_EtangCanards:
    sinon DR_ETANG_PRIS, .simple        ; avant la mission : seulement l'eau
    si DR_ETANG_FINI, .simple
    si DR_ETANG_CANARDS, .deja
    choix TEXTE_ETANG_CANARDS
    selon .regarde, .compte, .ecoute    ; trois facons, toutes bonnes
.regarde
    dire TEXTE_ETANG_CANARDS_A
    aller .suite
.compte
    dire TEXTE_ETANG_CANARDS_B
    aller .suite
.ecoute
    dire TEXTE_ETANG_CANARDS_C
.suite
    dire TEXTE_ETANG_CANARDS_FIN
    note 2
    points 1
    poser DR_ETANG_CANARDS
    etape 3
    fin
.deja
    dire TEXTE_ETANG_DEJA
    fin
.simple
    dire TEXTE_ETANG_SIMPLE
    fin
