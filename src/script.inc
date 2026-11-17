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
;      choix TEXTE_xxx           SC_CHOIX    dw numero de texte ; comme `dire`, le texte finit par {choix} et ses
;                                            reponses (donnees/textes) ; la reponse choisie (0, 1 ou 2) va dans wDlgReponse
;      selon e0, e1 [, e2]       SC_SELON    db n, puis n dw : saute a l'etiquette de la reponse choisie
;                                            (dans la meme banque) ; sans etiquette pour cette reponse : on continue
;      points N                  SC_POINTS   db n : ajoute n (0 a 255) a wPointsMission (points d'attention)
;  PREVUES, pas encore ecrites (voir doc 07, 4.4) :
;      T17 : pose, ote, si, si_non, saut         (drapeaux et sauts)
;      (T18 est fait : choix, selon, points, voir plus bas)
;      T19 : etape, indice, fin_mission          (missions)
;      plus tard : attendre, marcher, montrer, cacher, aller, musique, son, sauver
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
DEF SC_CHOIX   EQU 3
DEF SC_SELON   EQU 4
DEF SC_POINTS  EQU 5
DEF SC_NB      EQU 6        ; nombre de commandes connues (une commande inconnue arrete le script)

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
