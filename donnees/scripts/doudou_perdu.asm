; ============================================================
;  Mission « Le doudou perdu » (numero 2), version de TIMOTHEE : aider Lea, une petite fille du village, a retrouver son ours Pompon.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md). Avant, la mission etait celle du gendarme
;  (src/scripts_doudou.asm : enquete, compte rendu a Marchand) ; ces anciens scripts ne servent plus a rien (aucun ecran ne les cite).
;
;  Donnees : donnees/missions/doudou.txt (M_DOUDOU_PERDU, 2) ; textes : donnees/textes/lea_doudou.txt ; drapeaux : lea_... (propres a l'eleve) ;
;  ecrans : BOURG-04 (Lea, Sophie : jeu de personnages « place »), BOURG-02 (Rene Girard, « place »), BOURG-01 (le doudou, jeu « base »).
;
;  DEROULE (une etape = une personne ou un endroit) :
;    1. Lea, sur la place (BOURG-04) : « Tu m'aides ? » (Oui / Plus tard), puis qui aller voir.          etape 1, puis 2, un point
;    2. Sophie Garnier (BOURG-04) : elle a vu Lea aller chez le boulanger.                                note 2, un point
;    3. Rene Girard (BOURG-02) : Lea a couru vers l'ouest, Pompon doit etre dans l'herbe. Le doudou apparait.  etape 3, un point
;    4. Pompon (BOURG-01, dans l'herbe, a cote du sentier) : A le ramasse, un choix (le secouer / filer chez Lea), toutes bonnes.   etape 4, un point
;    5. Lea : « Pompon ! », la grosse bille (objet existant co_bille), puis la fin de mission.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1) ; Sophie est facultative (Rene suffit a faire
;  apparaitre le doudou) ; si le jeu s'arrete entre deux paroles, Lea redit l'objectif.
;  UNE SEULE MISSION A LA FOIS : Lea ne propose rien si une autre mission est en cours (`autres_missions`).
;  Les drapeaux servent a savoir ou en est la mission (il n'y a pas de commande qui lit l'etape).
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsDoudouPerdu", ROMX, BANK[BANQUE_SCRIPTS]

; ------------------------------------------------------------
;  Lea, sur la place (BOURG-04) : son script est dans le fichier d'ecran
; ------------------------------------------------------------
Script_DoudouLea:
    aiguiller DR_LEA_PRIS, DR_LEA_FINI, Script_DoudouMission            ; la mission est en cours
    si DR_LEA_FINI, .fini
    autres_missions .ordinaire                                          ; une autre mission est en cours : elle n'en propose pas
    proposer_offre DR_LEA_PRIS, DR_LEA_FINI, DR_LEA_PLUS_TARD, Script_DoudouMission, TEXTE_LEA_OFFRE, TEXTE_LEA_OFFRE_NON
    sinon DR_LEA_FINI, .nouveau_tour                                    ; reportee : on redemande a la conversation suivante
.ordinaire
    dire TEXTE_LEA_ORDINAIRE
    fin
.fini
    dire TEXTE_LEA_FINI
    fin
.nouveau_tour
    oter DR_LEA_PLUS_TARD
    aller Script_DoudouLea

Script_DoudouMission:
    si DR_LEA_TROUVE, .fin
    si DR_LEA_PRIS, .rappel
    mission M_DOUDOU_PERDU              ; la mission commence : etape 1, zero point
    dire TEXTE_LEA_DEBUT
    points 1
    note 1
    poser DR_LEA_PRIS
    etape 2
    fin
.rappel
    si DR_LEA_AU_SOL, .cherche          ; Rene a parle : elle encourage
    dire TEXTE_LEA_RAPPEL               ; sinon elle redit qui aller voir
    fin
.cherche
    dire TEXTE_LEA_CHERCHE
    fin
.fin                                    ; Pompon est retrouve : Lea donne la grosse bille
    dire TEXTE_LEA_RETROUVE
    poser DR_LEA_FINI
    donner_objet OBJET_CO_BILLE         ; la grosse bille (objet existant) : avant fin_mission, qui sauve la partie
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin

; ------------------------------------------------------------
;  Sophie Garnier, sur la place (BOURG-04) : hors mission (ou apres), elle dit son texte d'avant
; ------------------------------------------------------------
Script_DoudouSophie:
    sinon DR_LEA_PRIS, .normal
    si DR_LEA_FINI, .normal
    si DR_LEA_SOPHIE, .deja
    dire TEXTE_LEA_SOPHIE
    note 2
    points 1
    poser DR_LEA_SOPHIE
    fin
.deja
    dire TEXTE_LEA_SOPHIE_DEJA
    fin
.normal
    dire TEXTE_BOURG04_SOPHIE
    fin

; ------------------------------------------------------------
;  Rene Girard, devant sa boulangerie (BOURG-02) : il dit ou chercher, et Pompon apparait dans l'herbe de BOURG-01
; ------------------------------------------------------------
Script_DoudouGirard:
    sinon DR_LEA_PRIS, .normal
    si DR_LEA_FINI, .normal
    si DR_LEA_TROUVE, .normal           ; Pompon est deja retrouve
    si DR_LEA_AU_SOL, .deja
    dire TEXTE_LEA_GIRARD
    note 3
    points 1
    poser DR_LEA_GIRARD
    poser DR_LEA_AU_SOL                 ; le doudou est visible dans l'herbe de BOURG-01
    etape 3
    fin
.deja
    dire TEXTE_LEA_GIRARD_DEJA
    fin
.normal
    dire TEXTE_BOURG02_GIRARD
    fin

; ------------------------------------------------------------
;  Pompon, dans l'herbe a gauche du sentier (BOURG-01) : present tant que lea_au_sol est leve
; ------------------------------------------------------------
Script_DoudouPompon:
    oter DR_LEA_AU_SOL                  ; il disparait quand le script finit (fin refait la liste des personnages)
    poser DR_LEA_TROUVE
    etape 4
    note 4
    points 1
    choix TEXTE_LEA_TROUVE              ; 2 boites, puis le choix : toutes les reponses sont bonnes
    selon .secoue, .file
.secoue
    dire TEXTE_LEA_TROUVE_A
    fin
.file
    dire TEXTE_LEA_TROUVE_B
    fin
