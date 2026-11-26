; ============================================================
;  Mission « Le vestiaire » (paquet B du reservoir, B3, numero 38) : avant le sport, se changer dans un coin du vestiaire.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/le_vestiaire.txt (M_LE_VESTIAIRE, 38) ; textes : donnees/textes/le_vestiaire.txt ; drapeaux : vest_... (propres a l'eleve) ;
;  ecrans : la cour (MOU-07, la porte « EPS » au milieu du batiment) et le vestiaire (MOU-15, donnees/ecrans/mou-15.txt).
;
;  DEROULE, SIMPL-A (TROIS etapes, plus de question « Oui / Plus tard » : parler a Malo LANCE la mission) :
;    1. Malo, dans la cour (MOU-07) : il lance la mission et montre la porte « EPS » (aiguillage de Malo : donnees/scripts/perso_malo.asm).
;    2. Malo, au vestiaire (MOU-15) : « Ton sport ? » Trois reponses, toutes bonnes ; il dit de poser son sac sur un banc.
;    3. Un banc du vestiaire        : A devant l'un des quatre : on pose son sac, Malo dit merci. L'autocollant « le gymnase » (T100), puis la
;                                     fin de mission, SUR PLACE (plus de retour chez Malo).
;
;  RELANCE : Malo (cour) au 3e retour sans etre entre dans le vestiaire : « la porte EPS est au milieu du mur » ; Malo (vestiaire) au 3e retour sans
;  avoir lu un banc : « quatre bancs, lis-en un avec A ». Chaque indice finit par la phrase normale (on ne bloque jamais).
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (cour 1, reponse 1, banc 2 ; seuils 1 1, rien n'est retire) ; chaque reponse avance ;
;  si on regarde un banc avant d'avoir parle a Malo, il redit la consigne. Le Malo du vestiaire n'existe qu'une fois la mission commencee (presence=vest_pris).
;  Le drapeau DR_VEST_SAC et DR_VEST_FINI sont leves ensemble au banc ; DR_VEST_PLUS_TARD n'est plus utilise (libre).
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
    relance .indice                     ; 3e retour de suite sans avancer : un indice qui dit OU aller
.redit
    dire TEXTE_VEST_RAPPEL_COUR
    fin
.indice
    dire TEXTE_VEST_INDICE_COUR
    aller .redit

; ------------------------------------------------------------
;  Malo, au vestiaire (MOU-15) : son script dans le fichier d'ecran
; ------------------------------------------------------------
Script_VestMalo:
    si DR_VEST_FINI, .ordinaire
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
    dire TEXTE_VEST_MALO_SAC            ; « Pose ton sac sur un banc »
    points 1                            ; la reponse est donnee (toutes conviennent)
    note 1
    poser DR_VEST_CHOISI
    etape 3
    fin
.rappel
    relance .indice                     ; 3e retour de suite sans avoir lu un banc : un indice qui dit OU aller
.redit
    dire TEXTE_VEST_MALO_SAC
    fin
.indice
    dire TEXTE_VEST_INDICE_BANC
    aller .redit
.ordinaire
    dire TEXTE_VEST_ORDINAIRE
    fin

; ------------------------------------------------------------
;  Les quatre bancs du vestiaire (declencheurs de MOU-15, avec A) : le dernier pas de la mission
; ------------------------------------------------------------
Script_VestBanc:
    sinon DR_VEST_PRIS, .simple         ; avant la mission : seulement un banc
    si DR_VEST_FINI, .simple
    sinon DR_VEST_CHOISI, .tot          ; Malo n'a pas encore parle
    dire TEXTE_VEST_BANC
    dire TEXTE_VEST_FIN                 ; Malo dit merci : la conclusion
    note 2
    note 3
    note 4
    points 2
    poser DR_VEST_SAC
    poser DR_VEST_FINI
    donner_objet OBJET_EL_GYMNASE       ; l'autocollant « le gymnase » (T100) : avant fin_mission, qui sauve la partie
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin
.tot
    dire TEXTE_VEST_BANC_TOT
    fin
.simple
    dire TEXTE_VEST_BANC_SIMPLE
    fin
