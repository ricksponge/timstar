; ============================================================
;  Mission « Avec Rouxy » (numero 5) : retrouver la balle de Rouxy sous un banc du parc, puis jouer un moment avec lui.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/avec_rouxy.txt (M_AVEC_ROUXY, 5) ; textes : donnees/textes/avec_rouxy.txt ; drapeaux : parc_... (propres a l'eleve) ;
;  ecran : donnees/ecrans/bourg-13.txt (le parc ; Rouxy y est le dessin `croise_rouxy`, un seul jeu de personnages sur l'ecran).
;
;  DEROULE (une etape = une personne ou un endroit) :
;    1. Rouxy, au parc : « Ouaf ! On joue ? » (Oui / Plus tard), puis il a perdu sa balle : elle est pres d'un banc.
;    2. Le banc du parc (en haut a gauche) : A depuis la case sous le banc : la balle est la. Les deux autres bancs sont seulement des bancs.
;    3. Rouxy : on lui rend la balle, un choix (doucement / plus loin / une caresse), toutes bonnes ; il se couche a cote de Timothee.
;       L'autocollant « Le parc » (objet existant co_parc), puis la fin de mission.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1) ; si le jeu s'arrete entre deux paroles, Rouxy
;  redit l'objectif. UNE SEULE MISSION A LA FOIS : Rouxy ne propose rien si une autre mission est en cours.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsAvecRouxy", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  Rouxy, au parc (BOURG-13) : son script est dans le fichier d'ecran
; ------------------------------------------------------------
Script_ParcRouxy:
    aiguiller DR_PARC_PRIS, DR_PARC_FINI, Script_ParcMission            ; la mission est en cours
    autres_missions .ordinaire                                          ; une autre mission est en cours : il n'en propose pas
    proposer_offre DR_PARC_PRIS, DR_PARC_FINI, DR_PARC_PLUS_TARD, Script_ParcMission, TEXTE_PARC_OFFRE, TEXTE_PARC_OFFRE_NON
    sinon DR_PARC_FINI, .nouveau_tour                                   ; reportee : on redemande a la conversation suivante
.ordinaire
    dire TEXTE_PARC_ORDINAIRE
    fin
.nouveau_tour
    oter DR_PARC_PLUS_TARD
    aller Script_ParcRouxy

Script_ParcMission:
    si DR_PARC_BALLE, .retour
    si DR_PARC_PRIS, .rappel
    mission M_AVEC_ROUXY                ; la mission commence : etape 1, zero point
    dire TEXTE_PARC_DEBUT
    points 1
    note 1
    poser DR_PARC_PRIS
    etape 2
    fin
.rappel
    dire TEXTE_PARC_RAPPEL
    fin
.retour                                 ; la balle est trouvee : on la rend, on joue un peu
    choix TEXTE_PARC_RETOUR
    selon .doucement, .loin, .caresse   ; trois facons, toutes bonnes
.doucement
    dire TEXTE_PARC_RETOUR_A
    aller .fin
.loin
    dire TEXTE_PARC_RETOUR_B
    aller .fin
.caresse
    dire TEXTE_PARC_RETOUR_C
.fin
    dire TEXTE_PARC_FIN
    note 3
    note 4
    points 2
    poser DR_PARC_FINI
    donner_objet OBJET_CO_PARC          ; l'autocollant « Le parc » (objet existant) : avant fin_mission, qui sauve la partie
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin

; ------------------------------------------------------------
;  Les bancs du parc (declencheurs de BOURG-13, avec A)
; ------------------------------------------------------------
Script_ParcBanc:                        ; le banc en haut a gauche : la balle de Rouxy
    sinon DR_PARC_PRIS, .simple         ; avant la mission : seulement un banc
    si DR_PARC_FINI, .simple
    si DR_PARC_BALLE, .deja
    dire TEXTE_PARC_BANC
    note 2
    points 1
    poser DR_PARC_BALLE
    etape 3
    fin
.deja
    dire TEXTE_PARC_BANC_DEJA
    fin
.simple
    dire TEXTE_PARC_BANC_SIMPLE
    fin

Script_ParcBancSimple:                  ; les autres bancs : rien a trouver
    dire TEXTE_PARC_BANC_SIMPLE
    fin
