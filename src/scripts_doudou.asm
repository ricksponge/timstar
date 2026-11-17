; ============================================================
;  Mission « Le doudou perdu » (ticket T22) : la premiere mission complete du jeu
;
;  Donnees : donnees/missions/doudou.txt (M_DOUDOU_PERDU, numero 2) ; textes : donnees/textes/doudou.txt ;
;  drapeaux : doudou_... (donnees/drapeaux.txt). Tous les scripts sont dans la banque BANQUE_SCRIPTS.
;
;  DEROULE (les etapes sont celles du fichier de la mission) :
;    1. Lea (BOURG-04) pleure : on lui parle, la mission commence      etape 1, puis etape 2 « Trouver 3 temoins »
;       Un choix : rassurer Lea d'abord vaut un point.
;    2. Les trois temoins, DANS L'ORDRE QU'ON VEUT : chacun donne un morceau et une note du carnet
;         Sophie Garnier (BOURG-04) : l'heure (8 h, devant la boulangerie)        note 1
;         Rene Girard (BOURG-02) : le trajet (vers l'ecole, par la brigade)       note 2
;         Nadia Morel (BOURG-06) : Lea est arrivee a 8 h 25 sans son doudou       note 3
;    3. Le troisieme temoin entendu (Doudou_Temoins) : le gendarme relit ses notes et choisit ou chercher
;       (un point si c'est le bon lieu). Dans tous les cas le doudou apparait ensuite.   etape 3
;    4. Le doudou (BOURG-01, a cote du sentier) : on le ramasse avec A, un choix : le rendre a Lea (un point)
;       ou le porter ailleurs (pas de point, on explique).                note 4, etape 4
;    5. Lea : « Pompon ! » -> drapeau doudou_rendu                        etape 5
;    6. Marchand (INT-02) : le compte rendu, trois questions (un point chacune), puis l'ecran de fin et la
;       sauvegarde.
;  6 points d'attention. Seuils par defaut (doc 02) : 5 ou 6 = niveau 3, 3 ou 4 = niveau 2, sinon niveau 1.
;
;  ON NE PEUT PAS SE BLOQUER :
;    - les trois temoins se voient dans n'importe quel ordre et on peut leur reparler (ils redisent l'essentiel) ;
;    - un mauvais choix de lieu n'empeche rien : le texte explique, le doudou apparait quand meme ;
;    - un mauvais choix pour le doudou ne l'empeche pas d'aller le rendre a Lea ;
;    - une mauvaise reponse au compte rendu ne coute qu'un point ; Marchand le dit et on continue ;
;    - Lea redit qui interroger tant qu'il manque un temoin (indice manque = retrouve plus tard).
;  Les drapeaux servent a savoir ou en est la mission (il n'y a pas de commande qui lit l'etape).
; ============================================================

SECTION "ScriptsDoudou", ROMX, BANK[BANQUE_SCRIPTS]

; ------------------------------------------------------------
; BOURG-04 : Lea (script qui prend la mission, voir donnees/missions/doudou.txt)
; ------------------------------------------------------------
Script_Bourg04Lea:
    si DR_DOUDOU_FINI, .fini
    si DR_DOUDOU_RENDU, .merci
    si DR_DOUDOU_TROUVE, .rendre
    si DR_DOUDOU_PRIS, .enCours
    ; 1re conversation : la mission commence (points a zero, etape 1)
    mission M_DOUDOU_PERDU
    poser DR_DOUDOU_PRIS
    poser DR_BOURG04_LEA_VUE
    choix TEXTE_DOUDOU_LEA_A        ; « Tu peux m'aider ? » : 0 = decrire, 1 = rassurer (bon), 2 = ou
    selon .comment, .rassure, .ou
.comment
    dire TEXTE_DOUDOU_LEA_COMMENT
    aller .conseil
.rassure
    points 1
    dire TEXTE_DOUDOU_LEA_RASSUREE
    aller .conseil
.ou
    dire TEXTE_DOUDOU_LEA_OU
.conseil
    dire TEXTE_DOUDOU_LEA_CONSEIL
    etape 2
    fin
.enCours
    si DR_DOUDOU_AU_SOL, .cherche   ; les temoins sont entendus : elle encourage
    dire TEXTE_DOUDOU_LEA_RAPPEL    ; sinon elle redit qui interroger (un temoin oublie se retrouve ici)
    fin
.cherche
    dire TEXTE_DOUDOU_LEA_CHERCHE
    fin
.rendre                             ; le gendarme a le doudou
    dire TEXTE_DOUDOU_LEA_RETROUVE
    poser DR_DOUDOU_RENDU
    etape 5
    fin
.merci                              ; rendu, il reste le compte rendu
    dire TEXTE_DOUDOU_LEA_MERCI
    fin
.fini
    dire TEXTE_DOUDOU_LEA_FINI
    fin

; ------------------------------------------------------------
; Les trois temoins : hors mission (ou apres), ils disent leur texte d'avant
; ------------------------------------------------------------
Script_Bourg04Sophie:               ; BOURG-04 : l'heure
    sinon DR_DOUDOU_PRIS, .normal
    si DR_DOUDOU_FINI, .normal
    si DR_DOUDOU_SOPHIE, .deja
    dire TEXTE_DOUDOU_SOPHIE_A
    poser DR_DOUDOU_SOPHIE
    note 1
    aller Doudou_Temoins
.deja
    dire TEXTE_DOUDOU_SOPHIE_DEJA
    fin
.normal
    dire TEXTE_BOURG04_SOPHIE
    fin

Script_Bourg02Girard:               ; BOURG-02 : le trajet
    sinon DR_DOUDOU_PRIS, .normal
    si DR_DOUDOU_FINI, .normal
    si DR_DOUDOU_GIRARD, .deja
    dire TEXTE_DOUDOU_GIRARD_A
    poser DR_DOUDOU_GIRARD
    note 2
    aller Doudou_Temoins
.deja
    dire TEXTE_DOUDOU_GIRARD_DEJA
    fin
.normal
    dire TEXTE_BOURG02_GIRARD
    fin

Script_Bourg06Nadia:                ; BOURG-06 : l'arrivee a l'ecole
    sinon DR_DOUDOU_PRIS, .normal
    si DR_DOUDOU_FINI, .normal
    si DR_DOUDOU_NADIA, .deja
    dire TEXTE_DOUDOU_NADIA_A
    poser DR_DOUDOU_NADIA
    note 3
    aller Doudou_Temoins
.deja
    dire TEXTE_DOUDOU_NADIA_DEJA
    fin
.normal
    dire TEXTE_BOURG06_NADIA
    fin

; ------------------------------------------------------------
; Doudou_Temoins : apres chaque temoin. Quand les trois sont entendus, le gendarme relit ses notes et
; choisit le lieu de la recherche : 0 = le sentier (juste, un point), 1 = la boulangerie, 2 = la place.
; Quel que soit le choix, le doudou apparait (drapeau doudou_au_sol) et l'etape passe a 3.
; ------------------------------------------------------------
Doudou_Temoins:
    sinon DR_DOUDOU_SOPHIE, .encore
    sinon DR_DOUDOU_GIRARD, .encore
    sinon DR_DOUDOU_NADIA, .encore
    choix TEXTE_DOUDOU_REFLEXION
    selon .sentier, .boulangerie, .place
.sentier
    points 1
    dire TEXTE_DOUDOU_REF_BON
    aller .cherche
.boulangerie
    dire TEXTE_DOUDOU_REF_BOULANGERIE
    aller .cherche
.place
    dire TEXTE_DOUDOU_REF_PLACE
.cherche
    poser DR_DOUDOU_AU_SOL
    etape 3
.encore
    fin

; ------------------------------------------------------------
; BOURG-01 : le doudou, sur l'herbe pres du sentier (present tant que doudou_au_sol est leve)
; ------------------------------------------------------------
Script_Bourg01Doudou:
    oter DR_DOUDOU_AU_SOL           ; il disparait quand le script finit (fin refait la liste des personnages)
    poser DR_DOUDOU_TROUVE
    etape 4
    note 4
    dire TEXTE_DOUDOU_TROUVE
    choix TEXTE_DOUDOU_TROUVE_Q     ; 0 = mairie, 1 = brigade, 2 = Lea (bon, un point)
    selon .non, .non, .oui
.oui
    points 1
    dire TEXTE_DOUDOU_TROUVE_OUI
    fin
.non
    dire TEXTE_DOUDOU_TROUVE_NON
    fin

; ------------------------------------------------------------
; INT-02 : Marchand (le compte rendu) et Collin
; ------------------------------------------------------------
Script_Int02Marchand:
    si DR_DOUDOU_FINI, .fini
    si DR_DOUDOU_RENDU, .compteRendu
    si DR_DOUDOU_PRIS, .attend
    dire TEXTE_BUREAU_MARCHAND
    fin
.attend
    dire TEXTE_DOUDOU_MARCHAND_ATTEND
    fin
.fini
    dire TEXTE_DOUDOU_MARCHAND_FINI
    fin
.compteRendu
    choix TEXTE_DOUDOU_MARCHAND_A   ; question 1, l'heure : 0 = 10 h, 1 = 8 h (juste), 2 = midi
    selon .q1non, .q1oui, .q1non
.q1oui
    points 1
    dire TEXTE_DOUDOU_MARCHAND_OK
    aller .question2
.q1non
    dire TEXTE_DOUDOU_MARCHAND_NON
.question2
    choix TEXTE_DOUDOU_MARCHAND_Q2  ; question 2, le trajet : 0 = brigade (juste), 1 = mairie, 2 = lac
    selon .q2oui, .q2non, .q2non
.q2oui
    points 1
    dire TEXTE_DOUDOU_MARCHAND_OK
    aller .question3
.q2non
    dire TEXTE_DOUDOU_MARCHAND_NON
.question3
    choix TEXTE_DOUDOU_MARCHAND_Q3  ; question 3, le lieu : 0 = ecole, 1 = place, 2 = sentier (juste)
    selon .q3non, .q3non, .q3oui
.q3oui
    points 1
    dire TEXTE_DOUDOU_MARCHAND_OK
    aller .bilan
.q3non
    dire TEXTE_DOUDOU_MARCHAND_NON
.bilan
    dire TEXTE_DOUDOU_MARCHAND_FIN
    poser DR_DOUDOU_FINI
    fin_mission                     ; l'ecran de fin (appreciation et bilan de Marchand) ; le script reprend ensuite
    sauver                          ; « Partie gardee. »
    fin

Script_Int02Collin:
    si DR_DOUDOU_FINI, .fini
    dire TEXTE_BUREAU_COLLIN
    fin
.fini
    dire TEXTE_DOUDOU_COLLIN_FINI
    fin
