; ============================================================
;  Mission « Le sac de sport » (paquet A du reservoir, A6, numero 26) : « EPS demain », ou est le sac ?
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md). Meme forme que « Cahier oublie » (cahier_oublie.asm).
;
;  Donnees : donnees/missions/sac_de_sport.txt (M_LE_SAC_DE_SPORT, 26) ; textes : donnees/textes/sac_de_sport.txt ;
;  drapeaux : sport_... (propres a l'eleve) ; ecran : donnees/ecrans/int-11.txt (le bureau, papa en civil, le sac par terre).
;
;  DEROULE (une etape = une personne ou un objet, et un endroit) :
;    1. Le bureau (INT-11), A : l'agenda dit « EPS demain ». La mission commence ; papa (en civil) entre dans la chambre.
;    2. Papa (INT-11)        : « Il est ou, ton sac de sport ? » Trois reponses, toutes bonnes : par terre, sur l'armoire, chez maman.
;                              « Chez maman » : « Ca arrive. Demain, on le rapporte. » Rien n'est perdu.
;    3. Le sac, par terre    : on le regarde (A) : « Pret ! » (ou « Pas de sac ici, demain on le rapporte »). Fin de mission.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1, rien n'est retire) ; chaque reponse finit la mission ;
;  si on regarde le sac trop tot, il renvoie vers papa. Avant la mission, le sac dit son texte d'avant (Script_OubliSacSport) : test_college inchange.
;
;  UNE SEULE MISSION A LA FOIS (docs/v2/42, section 2) : le bureau ne commence rien si une autre mission de Timothee est en cours.
;
;  PROVISOIRE (ticket d'accessoires) : la gourde (`el_acc_gourde`) n'est pas donnee par le script ; aucune commande ne donne un objet.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsSacDeSport", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  Le bureau (INT-11, declencheur A)
; ------------------------------------------------------------
Script_SportBureau:
    si DR_SPORT_FINI, .fini
    si DR_SPORT_PRIS, .rappel
    aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, Script_SportOccupe
    aiguiller DR_PORTES_PRIS, DR_PORTES_FINI, Script_SportOccupe
    aiguiller DR_CAHIER_PRIS, DR_CAHIER_FINI, Script_SportOccupe
    aiguiller DR_OSER_PRIS, DR_OSER_FINI, Script_SportOccupe
    aiguiller DR_PLATEAU_PRIS, DR_PLATEAU_FINI, Script_SportOccupe
    aiguiller DR_RESPIRE_PRIS, DR_RESPIRE_FINI, Script_SportOccupe
    aiguiller DR_SAC_PRIS, DR_SAC_FINI, Script_SportOccupe
    aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, Script_SportOccupe
    aiguiller DR_PARLER_PRIS, DR_PARLER_FINI, Script_SportOccupe
    aiguiller DR_CHEMIN_PRIS, DR_CHEMIN_FINI, Script_SportOccupe
    aiguiller DR_CARNET_PRIS, DR_CARNET_FINI, Script_SportOccupe
    aiguiller DR_AFFICHE_PRIS, DR_AFFICHE_FINI, Script_SportOccupe
    aiguiller DR_AIDER_PRIS, DR_AIDER_FINI, Script_SportOccupe
    aiguiller DR_VISITE_GRILLE_PRIS, DR_VISITE_GRILLE_FINI, Script_SportOccupe
    aiguiller DR_QUATRE_PRIS, DR_QUATRE_FINI, Script_SportOccupe
    aiguiller DR_COIN_PRIS, DR_COIN_FINI, Script_SportOccupe
    aiguiller DR_RECRE_PRIS, DR_RECRE_FINI, Script_SportOccupe
    aiguiller DR_KARATE_PRIS, DR_KARATE_FINI, Script_SportOccupe
    mission M_LE_SAC_DE_SPORT       ; la mission commence : etape 1, zero point
    dire TEXTE_SPORT_BUREAU_AGENDA
    points 1                        ; on a lu l'agenda
    note 1
    poser DR_SPORT_PRIS             ; papa entre dans la chambre (presence=sport_pris)
    etape 2
    fin
.rappel
    dire TEXTE_SPORT_BUREAU_RAPPEL
    fin
.fini
    dire TEXTE_SPORT_BUREAU_FINI
    fin

Script_SportOccupe:                 ; une autre mission est en cours : on ne commence rien
    dire TEXTE_SPORT_OCCUPE
    fin

; ------------------------------------------------------------
;  Papa, en civil (INT-11)
; ------------------------------------------------------------
Script_SportPapa:
    si DR_SPORT_FINI, .nuit
    si DR_SPORT_DIT, .rappel
    choix TEXTE_SPORT_PAPA_QUESTION
    selon .terre, .armoire, .maman
.terre
    dire TEXTE_SPORT_PAPA_TERRE
    aller .dit
.armoire
    dire TEXTE_SPORT_PAPA_ARMOIRE
    aller .dit
.maman                              ; le sac est chez maman : ca s'arrange, rien n'est perdu
    dire TEXTE_SPORT_PAPA_MAMAN
    poser DR_SPORT_MAMAN
    note 3
.dit
    note 2
    points 2                        ; il l'a dit : l'etape 2 est faite, quelle que soit la reponse
    poser DR_SPORT_DIT
    etape 3
    fin
.rappel
    dire TEXTE_SPORT_PAPA_RAPPEL
    fin
.nuit
    dire TEXTE_SPORT_PAPA_NUIT
    fin

; ------------------------------------------------------------
;  Le sac, par terre pres du lit (INT-11, declencheur A) : remplace l'ancien declencheur OubliSacSport
; ------------------------------------------------------------
Script_SportSac:
    si DR_SPORT_FINI, .deja
    sinon DR_SPORT_PRIS, .ordinaire
    sinon DR_SPORT_DIT, .tot
    si DR_SPORT_MAMAN, .maman
    dire TEXTE_SPORT_SAC_PRET
    aller .conclure
.maman
    dire TEXTE_SPORT_SAC_MAMAN
.conclure                           ; le dernier point, et la fin
    note 4
    points 1
    poser DR_SPORT_FINI
    fin_mission                     ; l'ecran de fin ; le script reprend ensuite
    fin
.tot                                ; on n'a pas encore parle a papa : il sait, lui
    dire TEXTE_SPORT_SAC_TOT
    fin
.deja
    si DR_SPORT_MAMAN, .deja_maman
    dire TEXTE_SPORT_SAC_PRET
    fin
.deja_maman
    dire TEXTE_SPORT_SAC_MAMAN
    fin
.ordinaire
    aller Script_OubliSacSport      ; le sac d'avant (scripts_college.asm) : « Ton sac de sport est reste ici »
