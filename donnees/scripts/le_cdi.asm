; ============================================================
;  Mission « Le CDI » (paquet B du reservoir, B1, numero 35) : demander un livre a une adulte, le choisir sur l'etagere, l'emprunter.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/le_cdi.txt (M_LE_CDI, 35) ; textes : donnees/textes/le_cdi.txt ; drapeaux : cdi_... (propres a l'eleve) ;
;  ecran : donnees/ecrans/mou-13.txt (le CDI, a l'ETAGE : porte A11 de MOU-09).
;
;  DEROULE (une etape = une personne et un endroit) :
;    1. Lise, au CDI (MOU-13)   : PARLER lance la mission (SIMPL-C : plus de « Oui / Plus tard », plus de sujet) : « Va sur une etagere ».
;    2. Une etagere du CDI      : A devant l'une des quatre : trois livres, tous conviennent.
;    3. Lise, l'emprunt         : elle tamponne la fiche. L'autocollant « le CDI » (T100), puis la fin de mission.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1) ; chaque reponse avance ; si le jeu s'arrete entre deux
;  paroles, Lise redit l'objectif. RELANCE : au 3e retour chez Lise sans avoir pris de livre, un indice dit OU aller (les etageres). LIBRE, MAIS UNE SEULE MISSION A LA FOIS : Lise ne propose rien si une autre mission est en cours.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsLeCdi", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  Lise, au CDI (MOU-13) : son script dans le fichier d'ecran
; ------------------------------------------------------------
Script_CdiLise:
    si DR_CDI_FINI, .ordinaire                                          ; mission faite : elle redit que le CDI est ouvert
    aiguiller DR_CDI_PRIS, DR_CDI_FINI, Script_CdiMission               ; la mission est en cours
    autres_missions .ordinaire                                          ; une autre mission est en cours : on demande « On change de mission ? » (Non : Lise n'en propose pas)
    aller Script_CdiMission                                             ; parler lance la mission
.ordinaire
    dire TEXTE_CDI_ORDINAIRE
    fin

Script_CdiMission:
    si DR_CDI_LIVRE, .emprunt
    si DR_CDI_PRIS, .suite
    mission M_LE_CDI                    ; la mission commence : etape 1, zero point
    dire TEXTE_CDI_DEBUT
    points 1                            ; la mission est lancee
    note 1
    poser DR_CDI_PRIS
    etape 2
    fin
.suite
    relance .indice                     ; RELANCE : au 3e retour sans avoir pris de livre, un indice AVANT le rappel
.rappel
    dire TEXTE_CDI_RAPPEL
    fin
.indice                                 ; l'indice dit OU aller, puis le rappel (on ne bloque jamais)
    dire TEXTE_CDI_INDICE
    aller .rappel
.emprunt                                ; le livre est choisi : Lise tamponne
    dire TEXTE_CDI_EMPRUNT
    note 3
    note 4
    points 2
    poser DR_CDI_FINI
    donner_objet OBJET_EL_CDI           ; l'autocollant « le CDI » (T100) : avant fin_mission, qui sauve la partie
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin

; ------------------------------------------------------------
;  Les quatre etagères (declencheurs de MOU-13, avec A)
; ------------------------------------------------------------
Script_CdiEtagere:
    sinon DR_CDI_PRIS, .simple          ; avant la mission : seulement des livres
    si DR_CDI_FINI, .simple
    si DR_CDI_LIVRE, .deja
    choix TEXTE_CDI_ETAGERE
    selon .album, .roman, .grand        ; trois livres, tous conviennent (chacun dit son choix, puis la meme suite)
.album
    dire TEXTE_CDI_ETAGERE_A            ; Timothee redit son choix
    aller .ok
.roman
    dire TEXTE_CDI_ETAGERE_B
    aller .ok
.grand
    dire TEXTE_CDI_ETAGERE_C
.ok
    dire TEXTE_CDI_ETAGERE_OK
    note 2
    points 1
    poser DR_CDI_LIVRE
    etape 3
    fin
.deja
    dire TEXTE_CDI_ETAGERE_DEJA
    fin
.simple
    dire TEXTE_CDI_ETAGERE_SIMPLE
    fin
