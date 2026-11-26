; ============================================================
;  Mission « Le mot de retard » (paquet A du reservoir, A3, numero 14) : la chaine d'un retard, sans chrono.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md). Meme forme que « Les trois portes » (trois_portes.asm).
;
;  Donnees : donnees/missions/mot_de_retard.txt (M_MOT_DE_RETARD, 14) ; textes : donnees/textes/mot_de_retard.txt ;
;  drapeaux : retard_... (propres a l'eleve) ; ecrans : donnees/ecrans/mou-06.txt (Samia), mou-08.txt (Karim), mou-10.txt (Mme Chartier).
;
;  DEROULE (SIMPL-B : 3 etapes, vues du joueur : « va voir X et reviens » en chaine) :
;    1. Samia, la grille (MOU-06)   : PARLER a Samia lance la mission (aucune question) : « Tu arrives un peu tard ? Ce n'est pas grave. » Elle envoie a la vie scolaire.
;    2. Karim, guichet (MOU-08)     : il donne le mot de retard et dit la salle (A12).
;    3. Mme Chartier, A12 (MOU-10)  : elle voit le mot, remercie, dit « Assieds-toi » : fin. (SIMPL-B : la question « Tu as un mot ? » est retiree : ses trois
;                                     reponses etaient toutes bonnes et rapportaient la meme chose.)
;
;  RELANCE : on revient 3 fois de suite voir Samia sans avoir le mot, ou Karim sans etre alle en A12 : l'indice dit OU aller.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1) ; chaque adulte redit l'objectif quand on lui reparle
;  (Samia et Karim) ou dit ou aller (Mme Chartier, si on n'a pas encore le mot).
;
;  PARTAGE DES PERSONNAGES (T98) : ce fichier ne connait ni la visite, ni A4, ni A2. Les trois adultes ont chacun un AIGUILLAGE
;  (perso_samia.asm, perso_karim.asm, perso_chartier.asm) qui appelle Script_RetardSamia / Karim / Chartier quand la mission est en cours.
;  Seul Script_RetardSamia COMMENCE la mission (le `proposer` de l'aiguillage de Samia).
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsMotDeRetard", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  Samia (MOU-06) : commence la mission, puis redit l'objectif
; ------------------------------------------------------------
Script_RetardSamia:
    si DR_RETARD_PRIS, .suite
    mission M_MOT_DE_RETARD         ; la mission commence : etape 1, zero point
    dire TEXTE_RETARD_SAMIA_DEBUT
    points 1                        ; on sait qu'un retard se dit, sans honte
    note 1
    poser DR_RETARD_PRIS
    etape 2
    fin
.suite
    si DR_RETARD_MOT, .mot
    relance .indice                 ; RELANCE : 3e retour de suite sans avoir le mot : l'indice dit OU aller
    dire TEXTE_RETARD_SAMIA_RAPPEL
    fin
.indice
    dire TEXTE_RETARD_SAMIA_INDICE
    dire TEXTE_RETARD_SAMIA_RAPPEL
    fin
.mot
    dire TEXTE_RETARD_SAMIA_MOT
    fin

; ------------------------------------------------------------
;  Karim (MOU-08) : le mot de retard
; ------------------------------------------------------------
Script_RetardKarim:
    si DR_RETARD_MOT, .rappel
    dire TEXTE_RETARD_KARIM_MOT
    points 1                        ; la vie scolaire d'abord
    note 2
    poser DR_RETARD_MOT
    etape 3
    fin
.rappel
    relance .indice                 ; RELANCE : 3e retour de suite sans etre alle en A12 : l'indice dit OU aller
    dire TEXTE_RETARD_KARIM_RAPPEL
    fin
.indice
    dire TEXTE_RETARD_KARIM_INDICE
    dire TEXTE_RETARD_KARIM_RAPPEL
    fin

; ------------------------------------------------------------
;  Mme Chartier (MOU-10) : on montre le mot, on s'assoit
; ------------------------------------------------------------
Script_RetardChartier:
    sinon DR_RETARD_MOT, .pasDeMot
    dire TEXTE_RETARD_CHARTIER_MOT  ; elle voit le mot : merci (plus de question : toutes les reponses etaient bonnes)
    dire TEXTE_RETARD_CHARTIER_ASSIS
    dire TEXTE_RETARD_RETENIR       ; TEXTES-H : « A retenir », dit par Timothee
    note 3
    note 4
    points 2
    poser DR_RETARD_FINI
    fin_mission                     ; l'ecran de fin ; le script reprend ensuite
    fin
.pasDeMot                           ; pas encore le mot : elle dit ou aller, sans rien retirer
    dire TEXTE_RETARD_CHARTIER_PAS_MOT
    fin
