; ============================================================
;  Mission « Les trois portes » (paquet A du reservoir, A1, numero 12) : « Ou est ma salle ? », la premiere peur de la 6e.
;  MODELE des autres missions du paquet A (meme forme, meme budget). Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/trois_portes.txt (M_LES_TROIS_PORTES, numero 12) ; textes : donnees/textes/trois_portes.txt ;
;  drapeaux : portes_... (donnees/drapeaux.txt, propres a l'eleve) ; ecran : donnees/ecrans/mou-09.txt (Hugo et les trois plaques).
;
;  DEROULE (une etape = une personne et un endroit) :
;    1. Hugo, au couloir (MOU-09)   : il cherche sa salle, A12. Il explique le code (A = batiment, 1 = etage, 2 = la 2e porte).
;    2. Hugo, porte A12             : on lit les plaques des trois portes avec A (une plaque, un point ; ordre libre).
;    3. Hugo, au couloir            : on lui dit que A12 est la porte du milieu ; une question (A13, quelle porte ?) ; fin de mission.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER
;    - aucun point n'est retire : 4 points, tous donnes en avancant (seuils 1 1) ;
;    - une mauvaise plaque ne dit que « Ce n'est pas A12. Cherche encore. » ;
;    - on parle a Hugo une deuxieme fois sans avoir trouve : il cherche la porte AVEC nous (il dit la plaque, la mission avance) ;
;    - les plaques disent toujours leur numero, mission ou pas ; Hugo redit tout apres la mission.
;
;  Le premier mot de Hugo est le texte d'avant la mission (college_hugo_couloir) : la scene d'accueil reste ce qu'elle etait.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsTroisPortes", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; Une plaque lue pendant la mission : un point et deux notes, une seule fois, quelle que soit la plaque.
MACRO PortesPlaqueLue
    si DR_PORTES_PLAQUE, .dejaLue\@
    poser DR_PORTES_PLAQUE
    points 1
    note 2
    note 3
.dejaLue\@
ENDM

; ------------------------------------------------------------
;  Hugo (MOU-09)
; ------------------------------------------------------------
Script_PortesHugo:
    si DR_PORTES_FINI, .fini
    si DR_PORTES_TROUVE, .rendre
    si DR_PORTES_PRIS, .rappel
    autres_missions Script_CollegeHugo ; une autre mission est en cours : le Hugo d'avant (une seule mission a la fois)
    mission M_LES_TROIS_PORTES      ; la mission commence : etape 1, zero point
    dire TEXTE_COLLEGE_HUGO_COULOIR ; son accueil d'avant
    dire TEXTE_PORTES_HUGO_DEBUT
    points 1                        ; il a explique le code
    note 1
    poser DR_PORTES_PRIS
    etape 2
    fin
.rappel                             ; 1re fois : le sens du 2 et l'objectif ; 2e fois : il cherche avec nous
    si DR_PORTES_AIDE, .aide
    poser DR_PORTES_AIDE
    dire TEXTE_PORTES_HUGO_RAPPEL
    fin
.aide
    dire TEXTE_PORTES_HUGO_AIDE
    si DR_PORTES_PLAQUE, .dejaPlaque
    poser DR_PORTES_PLAQUE
    points 1
    note 2
    note 3
.dejaPlaque
    poser DR_PORTES_TROUVE
    points 1
    note 4
    etape 3
.rendre                             ; A12 est trouvee : merci, une question, fin de la mission
    choix TEXTE_PORTES_HUGO_MERCI   ; « Merci ! » puis la question (les trois reponses sont accueillies)
    selon .faux, .faux, .juste
.faux
    dire TEXTE_PORTES_HUGO_Q_FAUX
    aller .fin
.juste
    dire TEXTE_PORTES_HUGO_Q_TROIS
.fin
    points 1
    dire TEXTE_PORTES_HUGO_ADIEU
    poser DR_PORTES_FINI
    fin_mission                     ; l'ecran de fin ; le script reprend ensuite
    fin
.fini
    dire TEXTE_PORTES_HUGO_FINI
    fin

; ------------------------------------------------------------
;  Les trois plaques (declencheurs de MOU-09, avec A) : sans la mission, elles disent leur numero.
; ------------------------------------------------------------
Script_PortesA11:
    sinon DR_PORTES_PRIS, .simple
    si DR_PORTES_TROUVE, .simple
    dire TEXTE_PORTES_A11_MISSION
    PortesPlaqueLue
    fin
.simple
    dire TEXTE_PORTES_A11
    fin

Script_PortesA13:
    sinon DR_PORTES_PRIS, .simple
    si DR_PORTES_TROUVE, .simple
    dire TEXTE_PORTES_A13_MISSION
    PortesPlaqueLue
    fin
.simple
    dire TEXTE_PORTES_A13
    fin

Script_PortesA12:
    sinon DR_PORTES_PRIS, .simple
    si DR_PORTES_TROUVE, .simple
    dire TEXTE_PORTES_A12_MISSION
    PortesPlaqueLue
.trouve                             ; la bonne porte : il reste a le dire a Hugo
    poser DR_PORTES_TROUVE
    points 1
    note 4
    etape 3
    fin
.simple
    dire TEXTE_PORTES_A12
    fin
