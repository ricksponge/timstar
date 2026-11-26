; ============================================================
;  Mission « Ma permanence » (paquet B du reservoir, B5, numero 36) : un cours est supprime ; on va en permanence, on s'installe, on peut demander.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/ma_permanence.txt (M_MA_PERMANENCE, 36) ; textes : donnees/textes/ma_permanence.txt ; drapeaux : perm_... ;
;  ecran : donnees/ecrans/mou-14.txt (la permanence, a l'ETAGE : on y entre par la porte « PERM » du CDI, MOU-13).
;
;  DEROULE (une etape = une personne et un endroit) :
;    1. Karim, permanence (MOU-14) : « Ton cours est supprime. Tu viens ? » (Oui / Plus tard). « Ce n'est pas une punition » (une seule fois).
;    2. Une table                  : on s'installe : travailler, lire ou vouloir demander. Les trois conviennent.
;    3. Karim, permanence          : « Tout va bien ? » Oui ou une question : les deux conviennent. Fin : l'etiquette de sac (T100).
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points en avancant (seuils 1 1). UNE SEULE MISSION A LA FOIS : Karim ne propose rien si une autre est en cours.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsMaPermanence", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_PermKarim:
    aiguiller DR_PERM_PRIS, DR_PERM_FINI, Script_PermMission           ; la mission est en cours
    autres_missions .ordinaire
    proposer_offre DR_PERM_PRIS, DR_PERM_FINI, DR_PERM_PLUS_TARD, Script_PermMission, TEXTE_PERM_OFFRE, TEXTE_PERM_OFFRE_NON
    sinon DR_PERM_FINI, .nouveau_tour
.ordinaire
    dire TEXTE_PERM_ORDINAIRE
    fin
.nouveau_tour
    oter DR_PERM_PLUS_TARD
    aller Script_PermKarim

Script_PermMission:
    si DR_PERM_PLACE, .fin
    si DR_PERM_PRIS, .rappel
    mission M_MA_PERMANENCE             ; la mission commence : etape 1, zero point
    dire TEXTE_PERM_DEBUT
    points 1                            ; le cours est supprime, la perm n'est pas une punition
    note 1
    poser DR_PERM_PRIS
    etape 2
    fin
.rappel
    dire TEXTE_PERM_RAPPEL
    fin
.fin                                    ; la place est choisie : une question, ou pas
    choix TEXTE_PERM_KARIM_FIN
    selon .oui, .question
.oui
    dire TEXTE_PERM_KARIM_OUI
    aller .fini
.question
    dire TEXTE_PERM_KARIM_QUESTION
.fini
    dire TEXTE_PERM_FIN
    dire TEXTE_PERM_RETENIR             ; TEXTES-H : « A retenir », dit par Timothee
    note 4
    points 1
    poser DR_PERM_FINI
    donner_objet OBJET_EL_ACC_ETIQUETTE ; l'etiquette de sac (T100) : avant fin_mission, qui sauve la partie
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin

; ------------------------------------------------------------
;  Les tables (declencheurs de MOU-14, avec A)
; ------------------------------------------------------------
Script_PermTable:
    sinon DR_PERM_PRIS, .simple         ; avant la mission : seulement une table
    si DR_PERM_FINI, .simple
    si DR_PERM_PLACE, .deja
    choix TEXTE_PERM_TABLE
    selon .travaille, .lis, .demande
.travaille
    dire TEXTE_PERM_TRAVAILLE
    aller .installe
.lis
    dire TEXTE_PERM_LIS
    aller .installe
.demande
    dire TEXTE_PERM_DEMANDE
.installe
    dire TEXTE_PERM_TABLE_FIN
    note 2
    note 3
    points 2
    poser DR_PERM_PLACE
    etape 3
    fin
.deja
    dire TEXTE_PERM_TABLE_DEJA
    fin
.simple
    dire TEXTE_PERM_TABLE_SIMPLE
    fin
