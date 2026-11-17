; ============================================================
;  Scripts : constantes et macros (ticket T16)
;
;  Un script est une suite de commandes : un octet de commande, puis ses parametres.
;  On l'ecrit avec les macros ci-dessous, dans un fichier de la banque BANQUE_SCRIPTS
;  (voir src/scripts_bourg.asm). L'interpreteur est dans src/script.asm.
;
;      Script_Exemple:
;          dire TEXTE_BOURG01_HABITANT      ; parle, attend la fin du texte
;          tourner QUI_PARLEUR, DIR_BAS     ; (facultatif) change un regard
;          fin                              ; toujours la derniere commande
;
;  LES COMMANDES (numeros : on en AJOUTE a la suite, jamais d'espace) :
;      fin                       SC_FIN      termine le script, retour a l'exploration
;      dire TEXTE_xxx            SC_DIRE     dw numero de texte ; rend la main jusqu'a la fin du texte
;      tourner QUI, DIRECTION    SC_TOURNER  db qui, db direction
;      poser DR_X                SC_POSER    db numero de drapeau : le leve
;      oter DR_X                 SC_OTER     db numero de drapeau : le baisse
;      si DR_X, .etiquette       SC_SI       db drapeau, dw adresse : saute si le drapeau est LEVE
;      sinon DR_X, .etiquette    SC_SINON    db drapeau, dw adresse : saute si le drapeau est BAISSE
;      aller .etiquette          SC_ALLER    dw adresse : saute toujours
;  Les drapeaux DR_<NOM> sont declares dans donnees/drapeaux.txt (tools/drapeaux.py les fabrique). Une
;  etiquette de saut est une adresse de la MEME banque que le script : l'assembleur le verifie (ASSERT).
;  Quand un script a pose ou ote un drapeau, la liste des personnages presents est refaite A LA FIN du
;  script (un personnage dont c'est le drapeau apparait ou disparait) : `fin` appelle RecalculerCollision.
;      choix TEXTE_xxx           SC_CHOIX    dw numero de texte ; comme `dire`, le texte finit par {choix} et ses
;                                            reponses (donnees/textes) ; la reponse choisie (0, 1 ou 2) va dans wDlgReponse
;      selon e0, e1 [, e2]       SC_SELON    db n, puis n dw : saute a l'etiquette de la reponse choisie
;                                            (dans la meme banque) ; sans etiquette pour cette reponse : on continue
;      points N                  SC_POINTS   db n : ajoute n (0 a 255) a wPointsMission (points d'attention)
;  PREVUES, pas encore ecrites (voir doc 07, 4.4) :
;      T19 : etape, indice, fin_mission          (missions)
;      sauver                    SC_SAUVER   (T21) sauve la partie, puis « Partie gardee. » ; a mettre a la fin d'une mission
;      plus tard : attendre, marcher, montrer, cacher, musique, son
;  Pour en ajouter une : un SC_xxx de plus (avant SC_NB), une macro ici, une entree de TableCommandes
;  et sa routine dans script.asm. Une routine rend : retenue 0 = enchainer avec la commande suivante,
;  retenue 1 = rendre la main jusqu'a l'image suivante.
; ============================================================

; Tous les scripts appeles depuis un fichier d'ecran (script=Nom) vivent dans cette banque.
DEF BANQUE_SCRIPTS EQU 9

; --- les commandes ---
DEF SC_FIN     EQU 0
DEF SC_DIRE    EQU 1
DEF SC_TOURNER EQU 2
DEF SC_CHOIX   EQU 3        ; T18 : pose une question et ses reponses
DEF SC_SELON   EQU 4        ; T18 : saute selon la reponse choisie
DEF SC_POINTS  EQU 5        ; T18 : ajoute des points d'attention
DEF SC_POSER   EQU 6        ; T17 : leve un drapeau
DEF SC_OTER    EQU 7        ; T17 : baisse un drapeau
DEF SC_SI      EQU 8        ; T17 : saute si le drapeau est leve
DEF SC_SINON   EQU 9        ; T17 : saute si le drapeau est baisse
DEF SC_ALLER   EQU 10       ; T17 : saut simple
DEF SC_SAUVER  EQU 11       ; T21 : sauve la partie et dit « Partie gardee. »
DEF SC_NB      EQU 12       ; nombre de commandes connues (une commande inconnue arrete le script)

; --- parametres de `tourner QUI, DIRECTION` ---
; QUI : QUI_PARLEUR = celui dont on execute le script ; 0 a 8 = la place dans la liste des presents
;       de l'ecran (l'ordre du fichier d'ecran, sans les absents)
DEF QUI_PARLEUR  EQU $FF
; DIRECTION : DIR_BAS, DIR_HAUT, DIR_GAUCHE, DIR_DROITE (materiel.inc), ou VERS_JOUEUR
DEF VERS_JOUEUR  EQU $FE

; --- les macros ---
MACRO fin
    db SC_FIN
ENDM

MACRO dire              ; dire TEXTE_xxx
    db SC_DIRE
    dw \1
ENDM

MACRO tourner           ; tourner QUI, DIRECTION
    db SC_TOURNER, \1, \2
ENDM

MACRO choix             ; choix TEXTE_xxx
    db SC_CHOIX
    dw \1
ENDM

MACRO selon             ; selon etiquette0, etiquette1 [, etiquette2] : une etiquette par reponse
    IF _NARG < 2 || _NARG > 3
        FAIL "selon : 2 ou 3 etiquettes (une par reponse)"
    ENDC
    db SC_SELON, _NARG
    REPT _NARG
        dw \1
        SHIFT
    ENDR
ENDM

MACRO points            ; points N : ajoute N aux points de la mission en cours (N peut etre 0)
    db SC_POINTS, \1
ENDM

; --- T17 : drapeaux et sauts ---
; Un drapeau doit etre un numero de drapeau (0 a 254), pas DR_TOUJOURS / DR_AUCUN ($FF).
; Une etiquette de saut doit etre dans la meme banque que la commande : le saut ne change pas de banque.
MACRO poser             ; poser DR_X
    ASSERT (\1) >= 0 && (\1) < $FF, "poser : ce n'est pas un drapeau (DR_xxx de donnees/drapeaux.txt)"
    db SC_POSER, \1
ENDM

MACRO oter              ; oter DR_X
    ASSERT (\1) >= 0 && (\1) < $FF, "oter : ce n'est pas un drapeau (DR_xxx de donnees/drapeaux.txt)"
    db SC_OTER, \1
ENDM

MACRO si                ; si DR_X, .etiquette : saute si le drapeau est leve
    ASSERT (\1) >= 0 && (\1) < $FF, "si : ce n'est pas un drapeau (DR_xxx de donnees/drapeaux.txt)"
    ASSERT BANK(\2) == BANK(@), "si : l'etiquette doit etre dans la meme banque que le script"
    db SC_SI, \1
    dw \2
ENDM

MACRO sinon             ; sinon DR_X, .etiquette : saute si le drapeau est baisse
    ASSERT (\1) >= 0 && (\1) < $FF, "sinon : ce n'est pas un drapeau (DR_xxx de donnees/drapeaux.txt)"
    ASSERT BANK(\2) == BANK(@), "sinon : l'etiquette doit etre dans la meme banque que le script"
    db SC_SINON, \1
    dw \2
ENDM

MACRO sauver            ; sauver : sauve la partie (src/sauvegarde.asm) puis affiche « Partie gardee. » (T21)
    db SC_SAUVER
ENDM

MACRO aller             ; aller .etiquette : saute toujours
    ASSERT BANK(\1) == BANK(@), "aller : l'etiquette doit etre dans la meme banque que le script"
    db SC_ALLER
    dw \1
ENDM
