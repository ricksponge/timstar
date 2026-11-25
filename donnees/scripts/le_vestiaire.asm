; ============================================================
;  Mission « Le vestiaire » (paquet B du reservoir, B3, numero 38) : avant le sport, se changer dans un coin du vestiaire.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/le_vestiaire.txt (M_LE_VESTIAIRE, 38) ; textes : donnees/textes/le_vestiaire.txt ; drapeaux : vest_... (propres a l'eleve) ;
;  ecrans : la cour (MOU-07, la porte « EPS » au milieu du batiment) et le vestiaire (MOU-15, donnees/ecrans/mou-15.txt).
;
;  DEROULE (une etape = une personne ou un objet, et un endroit) :
;    1. Malo, dans la cour (MOU-07) : il propose (Oui / Plus tard, par son aiguillage : donnees/scripts/perso_malo.asm) et montre la porte « EPS ».
;    2. Malo, au vestiaire (MOU-15) : « Et toi, comment ? » Trois reponses, toutes bonnes : ici / dans un coin / deja en tenue.
;    3. Un banc du vestiaire        : A devant l'un des quatre (le sac de sport est a cote) : on pose son sac.
;    4. Malo, au vestiaire          : il dit que chacun fait comme il veut. L'autocollant « le gymnase » (T100), puis la fin de mission.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1, rien n'est retire) ; chaque reponse avance ; si on parle a Malo
;  ou si on regarde un banc trop tot, ils redisent la consigne. Le Malo du vestiaire n'existe qu'une fois la mission commencee (presence=vest_pris).
;  LIBRE, MAIS UNE SEULE MISSION A LA FOIS : Malo ne propose rien si une autre mission est en cours (aiguillage de Malo).
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsLeVestiaire", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  Malo, dans la cour : l'offre est posee par son aiguillage (perso_malo.asm) ; Oui arrive ici
; ------------------------------------------------------------
Script_VestCour:
    si DR_VEST_PRIS, .rappel
    mission M_LE_VESTIAIRE              ; la mission commence : etape 1, zero point
    poser DR_VEST_PRIS                  ; le Malo du vestiaire apparait
    dire TEXTE_VEST_DEBUT
    points 1
    etape 2
    fin
.rappel                                 ; Malo, dans la cour, en cours de mission
    dire TEXTE_VEST_RAPPEL_COUR
    fin

; ------------------------------------------------------------
;  Malo, au vestiaire (MOU-15) : son script dans le fichier d'ecran
; ------------------------------------------------------------
Script_VestMalo:
    si DR_VEST_FINI, .ordinaire
    si DR_VEST_SAC, .fin
    si DR_VEST_CHOISI, .rappel
    choix TEXTE_VEST_ACCUEIL
    selon .ici, .coin, .tenue
.ici
    dire TEXTE_VEST_CHOIX_A
    aller .ok
.coin
    dire TEXTE_VEST_CHOIX_B
    aller .ok
.tenue
    dire TEXTE_VEST_CHOIX_C
.ok
    points 1                            ; la reponse est donnee (toutes conviennent)
    note 1
    poser DR_VEST_CHOISI
    etape 3
    fin
.rappel
    dire TEXTE_VEST_MALO_SAC
    fin
.fin                                    ; le sac est pose : Malo conclut
    dire TEXTE_VEST_FIN
    note 3
    note 4
    points 1
    poser DR_VEST_FINI
    donner_objet OBJET_EL_GYMNASE       ; l'autocollant « le gymnase » (T100) : avant fin_mission, qui sauve la partie
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin
.ordinaire
    dire TEXTE_VEST_ORDINAIRE
    fin

; ------------------------------------------------------------
;  Les quatre bancs du vestiaire (declencheurs de MOU-15, avec A)
; ------------------------------------------------------------
Script_VestBanc:
    sinon DR_VEST_PRIS, .simple         ; avant la mission : seulement un banc
    si DR_VEST_FINI, .simple
    si DR_VEST_SAC, .deja
    sinon DR_VEST_CHOISI, .tot          ; Malo n'a pas encore parle
    dire TEXTE_VEST_BANC
    note 2
    points 1
    poser DR_VEST_SAC
    etape 4
    fin
.tot
    dire TEXTE_VEST_BANC_TOT
    fin
.deja
    dire TEXTE_VEST_BANC_DEJA
    fin
.simple
    dire TEXTE_VEST_BANC_SIMPLE
    fin
