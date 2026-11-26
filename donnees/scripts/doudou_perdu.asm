; ============================================================
;  Mission « Le doudou perdu » (numero 2), version de TIMOTHEE : aider Lea, une petite fille du village, a retrouver son ours Pompon.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/doudou.txt (M_DOUDOU_PERDU, 2) ; textes : donnees/textes/lea_doudou.txt ; drapeaux : lea_... (propres a l'eleve) ;
;  ecrans : BOURG-04 (Lea, Sophie : jeu de personnages « place »), BOURG-02 (Rene Girard, « place »), BOURG-01 (le doudou, jeu « base »).
;
;  SIMPL-D (decision de l'auteur : un cadeau pour un enfant de 10 ans) : TROIS ETAPES, vues du joueur.
;    1. Lea, sur la place (BOURG-04) : PARLER lance la mission (plus de question « Oui / Plus tard »). Pompon apparait dans l'herbe.  etape 1, puis 2, un point
;    2. Pompon (BOURG-01, dans l'herbe, a cote du sentier) : A le ramasse, un choix (le secouer / filer chez Lea), toutes bonnes.        etape 3, un point
;    3. Lea : « Pompon ! », la grosse bille (objet existant co_bille), puis la fin de mission.                                         deux points
;  Sophie et Rene Girard ne sont plus des etapes : ils bavardent librement (un indice sur le doudou, aucun point, aucun drapeau).
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1). RELANCE : si on parle 3 fois de suite a Lea sans avancer,
;  elle donne un indice court qui dit OU aller (lea_indice), puis redit son rappel.
;  UNE SEULE MISSION A LA FOIS : Lea garde « On change de mission ? » (`autres_missions`) si une autre mission est en cours.
;  Les drapeaux servent a savoir ou en est la mission (il n'y a pas de commande qui lit l'etape). lea_plus_tard, lea_sophie et lea_girard ne
;  sont plus poses par personne (les drapeaux ne se retirent pas).
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsDoudouPerdu", ROMX, BANK[BANQUE_SCRIPTS]

; ------------------------------------------------------------
;  Lea, sur la place (BOURG-04) : son script est dans le fichier d'ecran. Lui parler lance la mission.
; ------------------------------------------------------------
Script_DoudouLea:
    aiguiller DR_LEA_PRIS, DR_LEA_FINI, Script_DoudouMission            ; la mission est en cours
    si DR_LEA_FINI, .fini
    autres_missions .ordinaire                                          ; une autre mission est en cours : elle n'en propose pas (sauf si on dit Oui)
    aller Script_DoudouMission                                          ; on lui parle : la mission commence
.ordinaire
    dire TEXTE_LEA_ORDINAIRE
    fin
.fini
    dire TEXTE_LEA_FINI
    fin

Script_DoudouMission:
    si DR_LEA_TROUVE, .fin
    si DR_LEA_PRIS, .rappel
    mission M_DOUDOU_PERDU              ; la mission commence : etape 1, zero point
    dire TEXTE_LEA_DEBUT
    points 1
    note 1
    note 2
    poser DR_LEA_PRIS
    poser DR_LEA_AU_SOL                 ; Pompon est visible dans l'herbe de BOURG-01
    etape 2
    fin
.rappel
    poser DR_LEA_AU_SOL                 ; (sans effet normalement) Pompon est toujours dans l'herbe : on ne se bloque jamais
    relance .indice                     ; RELANCE : au 3e passage sans avancer, un indice AVANT le rappel
.question
    dire TEXTE_LEA_RAPPEL
    fin
.indice                                 ; l'indice dit OU aller, puis le rappel comme d'habitude
    dire TEXTE_LEA_INDICE
    aller .question
.fin                                    ; Pompon est retrouve : Lea donne la grosse bille
    dire TEXTE_LEA_RETROUVE
    note 4
    points 2
    poser DR_LEA_FINI
    donner_objet OBJET_CO_BILLE         ; la grosse bille (objet existant) : avant fin_mission, qui sauve la partie
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin

; ------------------------------------------------------------
;  Sophie Garnier, sur la place (BOURG-04) : pendant la mission elle bavarde (un indice, rien d'obligatoire) ; sinon son texte d'avant
; ------------------------------------------------------------
Script_DoudouSophie:
    sinon DR_LEA_PRIS, .normal
    si DR_LEA_FINI, .normal
    dire TEXTE_LEA_SOPHIE
    fin
.normal
    dire TEXTE_BOURG04_SOPHIE
    fin

; ------------------------------------------------------------
;  Rene Girard, devant sa boulangerie (BOURG-02) : pendant la mission il bavarde (un indice, rien d'obligatoire) ; sinon son texte d'avant
; ------------------------------------------------------------
Script_DoudouGirard:
    sinon DR_LEA_PRIS, .normal
    si DR_LEA_FINI, .normal
    si DR_LEA_TROUVE, .normal           ; Pompon est deja retrouve
    dire TEXTE_LEA_GIRARD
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
    etape 3
    note 3
    points 1
    choix TEXTE_LEA_TROUVE              ; 2 boites, puis le choix : toutes les reponses sont bonnes
    selon .secoue, .file
.secoue
    dire TEXTE_LEA_TROUVE_A
    fin
.file
    dire TEXTE_LEA_TROUVE_B
    fin
