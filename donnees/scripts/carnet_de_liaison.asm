; ============================================================
;  Mission « Carnet a signer » (paquet A du reservoir, A5 « Le carnet de liaison », numero 25) : le soir, on montre le carnet a maman.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md). Meme forme que « Le sac de sport » (sac_de_sport.asm).
;
;  Donnees : donnees/missions/carnet_de_liaison.txt (M_CARNET_DE_LIAISON, 25) ; textes : donnees/textes/carnet_de_liaison.txt ;
;  drapeaux : carnet_... (propres a l'eleve) ; ecrans : donnees/ecrans/int-10.txt (l'etagere, Rouxy), int-09.txt (maman) : presence=carnet_pris.
;
;  DEROULE (une etape = une personne ou un objet, et un endroit) :
;    1. L'etagere, chambre chez maman (INT-10), A : le carnet est dans le sac, on le montre a maman. La mission commence ;
;       maman (Emilie) apparait dans la piece de vie (INT-09) ; Rouxy apparait dans la chambre (INT-10, des qu'on y revient).
;    2. Maman (INT-09) : « Y a-t-il un mot dans le carnet ? » Trois reponses, toutes bonnes : « Oui, un mot », « Non, rien », « Regarde avec moi ».
;       Elle lit, elle signe : fin de mission. Rouxy (dans la chambre) dit bonjour (il n'est la que pendant et apres la mission).
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1, rien n'est retire) ; chaque reponse finit la mission ;
;  l'etagere redit son rappel tant que maman n'a pas signe, et son mot apres.
;
;  LIBRE, MAIS UNE SEULE MISSION A LA FOIS (docs/v2/42, section 2) : l'etagere ne commence rien si une autre mission de Timothee est en cours.
;  Aucune autre mission n'est requise, et la fin de la visite non plus.
;
;  PROVISOIRE : le carnet n'est pas « donne » (aucune commande de script ne donne un objet) ; maman n'a que le trait « Maman » (son nom de jeu est Emilie).
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsCarnetDeLiaison", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  L'etagere, dans la chambre chez maman (INT-10, declencheur A)
; ------------------------------------------------------------
Script_CarnetEtagere:
    si DR_CARNET_FINI, .fini
    si DR_CARNET_PRIS, .rappel
    aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, Script_CarnetOccupe
    aiguiller DR_VISITE_GRILLE_PRIS, DR_VISITE_GRILLE_FINI, Script_CarnetOccupe
    aiguiller DR_PORTES_PRIS, DR_PORTES_FINI, Script_CarnetOccupe
    aiguiller DR_CAHIER_PRIS, DR_CAHIER_FINI, Script_CarnetOccupe
    aiguiller DR_OSER_PRIS, DR_OSER_FINI, Script_CarnetOccupe
    aiguiller DR_PLATEAU_PRIS, DR_PLATEAU_FINI, Script_CarnetOccupe
    aiguiller DR_RESPIRE_PRIS, DR_RESPIRE_FINI, Script_CarnetOccupe
    aiguiller DR_SAC_PRIS, DR_SAC_FINI, Script_CarnetOccupe
    aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, Script_CarnetOccupe
    aiguiller DR_PARLER_PRIS, DR_PARLER_FINI, Script_CarnetOccupe
    aiguiller DR_QUATRE_PRIS, DR_QUATRE_FINI, Script_CarnetOccupe
    aiguiller DR_COIN_PRIS, DR_COIN_FINI, Script_CarnetOccupe
    aiguiller DR_RECRE_PRIS, DR_RECRE_FINI, Script_CarnetOccupe
    aiguiller DR_SPORT_PRIS, DR_SPORT_FINI, Script_CarnetOccupe
    aiguiller DR_CHEMIN_PRIS, DR_CHEMIN_FINI, Script_CarnetOccupe
    aiguiller DR_AFFICHE_PRIS, DR_AFFICHE_FINI, Script_CarnetOccupe
    aiguiller DR_AIDER_PRIS, DR_AIDER_FINI, Script_CarnetOccupe
    mission M_CARNET_DE_LIAISON     ; la mission commence : etape 1, zero point
    dire TEXTE_CARNET_ETAGERE
    points 1                        ; on pense au carnet
    note 1
    poser DR_CARNET_PRIS            ; maman arrive dans la piece de vie, Rouxy dans la chambre (presence=carnet_pris)
    etape 2
    fin
.rappel
    dire TEXTE_CARNET_ETAGERE_RAPPEL
    fin
.fini
    dire TEXTE_CARNET_ETAGERE_FINI
    fin

Script_CarnetOccupe:                ; une autre mission est en cours : on ne commence rien
    dire TEXTE_CARNET_OCCUPE
    fin

; ------------------------------------------------------------
;  Maman (INT-09, presente des que la mission est commencee)
; ------------------------------------------------------------
Script_CarnetMaman:
    si DR_CARNET_FINI, .nuit
    choix TEXTE_CARNET_MAMAN_QUESTION
    selon .mot, .rien, .ensemble
.mot
    dire TEXTE_CARNET_MAMAN_MOT
    note 2
    aller .signe
.rien
    dire TEXTE_CARNET_MAMAN_RIEN
    note 2
    aller .signe
.ensemble
    dire TEXTE_CARNET_MAMAN_ENSEMBLE
    note 3
.signe
    dire TEXTE_CARNET_MAMAN_FIN
    note 4
    points 3                        ; montre, lu, signe : les trois points d'un coup
    poser DR_CARNET_FINI
    fin_mission                     ; l'ecran de fin ; le script reprend ensuite
    fin
.nuit
    dire TEXTE_CARNET_MAMAN_FINI
    fin

; ------------------------------------------------------------
;  Rouxy (INT-10, dans la chambre : il y est quand on revient)
; ------------------------------------------------------------
Script_CarnetRouxy:
    dire TEXTE_CARNET_ROUXY
    fin
