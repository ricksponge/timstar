; ============================================================
;  Mission « A qui parler ? » (paquet A du reservoir, A9, numero 16) : trois situations dans le hall, trois adultes.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md). Meme forme que « Les trois portes » (trois_portes.asm).
;
;  Donnees : donnees/missions/a_qui_parler.txt (M_A_QUI_PARLER, 16) ; textes : donnees/textes/a_qui_parler.txt ;
;  drapeaux : parler_... (propres a l'eleve) ; ecran : donnees/ecrans/mou-08.txt (Karim, et Lise et Samia par presence=parler_la).
;
;  DEROULE (une etape = une personne et un endroit ; ici l'endroit est le hall) :
;    1. Karim (MOU-08) explique ; Lise et Samia arrivent dans le hall (presence=parler_la).
;    2. Situation 1 « je suis perdu »          : on va voir QUI ON VEUT (Karim, Lise ou Samia). Chacun aide ou oriente.
;    3. Situation 2 « j'ai oublie mon carnet » : de meme.
;    4. Situation 3 « un endroit calme »       : de meme. Fin de la mission ; Lise et Samia repartent.
;  Les trois adultes ont chacun un texte par situation (9 en tout), tous bons ; la situation en cours est lue dans les drapeaux
;  parler_s1 / parler_s2. La fin de chaque situation est commune (Script_ParlerSuite1 a 3), pour ne l'ecrire qu'une fois.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1) ; Karim seul suffit a finir la mission ;
;  chaque adulte repond a la situation en cours, sans jamais dire « non ».
;
;  PARTAGE DE KARIM (T98) : ce fichier ne connait ni la visite ni les autres missions de Karim : son aiguillage (perso_karim.asm) appelle
;  Script_ParlerKarim quand la mission est en cours ou a commencer. Lise et Samia n'existent dans le hall que pendant la mission :
;  leurs scripts n'ont donc pas d'aiguillage.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsAQuiParler", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  Karim (MOU-08)
; ------------------------------------------------------------
Script_ParlerKarim:
    si DR_PARLER_PRIS, .suite
    mission M_A_QUI_PARLER          ; la mission commence : etape 1, zero point
    dire TEXTE_PARLER_KARIM_DEBUT
    poser DR_PARLER_LA              ; Lise et Samia apparaissent dans le hall (le moteur refait les personnages tout de suite)
    points 1                        ; on sait qu'on peut parler a plusieurs adultes
    note 1
    poser DR_PARLER_PRIS
    etape 2
    dire TEXTE_PARLER_SIT1
    fin
.suite
    si DR_PARLER_S2, .s3
    si DR_PARLER_S1, .s2
    dire TEXTE_PARLER_KARIM_S1
    aller Script_ParlerSuite1
.s2
    dire TEXTE_PARLER_KARIM_S2
    aller Script_ParlerSuite2
.s3
    dire TEXTE_PARLER_KARIM_S3
    aller Script_ParlerSuite3

; ------------------------------------------------------------
;  Lise (MOU-08, le temps de la mission)
; ------------------------------------------------------------
Script_ParlerLise:
    si DR_PARLER_S2, .s3
    si DR_PARLER_S1, .s2
    dire TEXTE_PARLER_LISE_S1
    aller Script_ParlerSuite1
.s2
    dire TEXTE_PARLER_LISE_S2
    aller Script_ParlerSuite2
.s3
    dire TEXTE_PARLER_LISE_S3
    aller Script_ParlerSuite3

; ------------------------------------------------------------
;  Samia (MOU-08, le temps de la mission)
; ------------------------------------------------------------
Script_ParlerSamia:
    si DR_PARLER_S2, .s3
    si DR_PARLER_S1, .s2
    dire TEXTE_PARLER_SAMIA_S1
    aller Script_ParlerSuite1
.s2
    dire TEXTE_PARLER_SAMIA_S2
    aller Script_ParlerSuite2
.s3
    dire TEXTE_PARLER_SAMIA_S3
    aller Script_ParlerSuite3

; ------------------------------------------------------------
;  La fin de chaque situation, commune aux trois adultes
; ------------------------------------------------------------
Script_ParlerSuite1:                ; « je suis perdu » est confie : on passe au carnet
    poser DR_PARLER_S1
    points 1
    note 2
    etape 3
    dire TEXTE_PARLER_SIT2
    fin
Script_ParlerSuite2:                ; « j'ai oublie mon carnet » est confie : on passe au coin calme
    poser DR_PARLER_S2
    points 1
    note 3
    etape 4
    dire TEXTE_PARLER_SIT3
    fin
Script_ParlerSuite3:                ; « un endroit calme » est confie : la mission est finie, les deux adultes repartent
    dire TEXTE_PARLER_FIN               ; TEXTES-H : Timothee dit ce qu'il retient (« Salles : Karim... »)
    points 1
    note 4
    poser DR_PARLER_FINI
    fin_mission                     ; l'ecran de fin ; le script reprend ensuite
    oter DR_PARLER_LA
    fin
