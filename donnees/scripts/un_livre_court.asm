; ============================================================
;  Mission « Un livre court » (paquet B du reservoir, B6, numero 37) : avant un expose, aller a la mediatheque ; mamie Myriam montre
;  ou trouver un livre COURT ; on choisit parmi trois, chacun convient. Un fichier de script par mission (T84).
;
;  Donnees : donnees/missions/un_livre_court.txt (M_UN_LIVRE_COURT, 37) ; textes : donnees/textes/un_livre_court.txt ; drapeaux : livre_... ;
;  ecrans : donnees/ecrans/int-14.txt (la mediatheque, jeu de personnages « ville »), bourg-10.txt (sa porte).
;
;  DEROULE (une etape = une personne et un endroit) :
;    1. Mamie Myriam (INT-14) : « Tu cherches un livre ? » (Oui / Plus tard) ; un expose ; « il te faut un livre court, au rayon du fond ».
;    2. Le rayon du fond      : A devant l'une des etageres : trois livres courts, tous conviennent.
;    3. Mamie Myriam          : elle fait la carte de la mediatheque (objet existant : co_carte_mediatheque), puis la fin de mission.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points en avancant (seuils 1 1). UNE SEULE MISSION A LA FOIS.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsUnLivreCourt", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_LivreMyriam:
    aiguiller DR_LIVRE_PRIS, DR_LIVRE_FINI, Script_LivreMission        ; la mission est en cours
    autres_missions .ordinaire
    proposer_offre DR_LIVRE_PRIS, DR_LIVRE_FINI, DR_LIVRE_PLUS_TARD, Script_LivreMission, TEXTE_LIVRE_OFFRE, TEXTE_LIVRE_OFFRE_NON
    sinon DR_LIVRE_FINI, .nouveau_tour
.ordinaire
    dire TEXTE_LIVRE_ORDINAIRE
    fin
.nouveau_tour
    oter DR_LIVRE_PLUS_TARD
    aller Script_LivreMyriam

Script_LivreMission:
    si DR_LIVRE_CHOISI, .fin
    si DR_LIVRE_PRIS, .rappel
    mission M_UN_LIVRE_COURT            ; la mission commence : etape 1, zero point
    dire TEXTE_LIVRE_DEBUT
    points 1                            ; l'expose, et le livre COURT
    note 1
    note 2
    poser DR_LIVRE_PRIS
    etape 2
    fin
.rappel
    dire TEXTE_LIVRE_RAPPEL
    fin
.fin                                    ; le livre est choisi : la carte, puis la fin
    dire TEXTE_LIVRE_FIN
    note 4
    points 2
    poser DR_LIVRE_FINI
    donner_objet OBJET_CO_CARTE_MEDIATHEQUE ; la carte de la mediatheque (objet existant) : avant fin_mission, qui sauve la partie
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin

; ------------------------------------------------------------
;  Les etageres de la mediatheque (declencheurs de INT-14, avec A)
; ------------------------------------------------------------
Script_LivreRayon:
    sinon DR_LIVRE_PRIS, .simple
    si DR_LIVRE_FINI, .simple
    si DR_LIVRE_CHOISI, .deja
    choix TEXTE_LIVRE_RAYON
    selon .ok, .ok, .ok                 ; trois livres courts, tous conviennent
.ok
    dire TEXTE_LIVRE_RAYON_OK
    note 3
    points 1
    poser DR_LIVRE_CHOISI
    etape 3
    fin
.deja
    dire TEXTE_LIVRE_RAYON_DEJA
    fin
.simple
    dire TEXTE_LIVRE_RAYON_SIMPLE
    fin
