; ============================================================
;  Mini-jeu « Karate » (reservoir de missions, mission 33). Place MJ_KARATE dans MiniJeuxTable (minijeux.inc).
;  Cadre : minijeux.asm (voir « AJOUTER UN MINI-JEU »).
;
;  CE QUE VOIT L'ENFANT : un heros (sombre) et son adversaire, le prof (vert), face a face. Dessous, une barre pale de 16 cases avec une zone
;  verte au milieu (4 cases). Un trait sombre va et vient sur la barre, lentement. On appuie sur A quand le trait est dans le vert :
;  c'est un coup reussi (le heros tend le bras, le compteur monte). Cinq coups reussis : « Ceinture jaune ! ».
;  AUCUN echec, AUCUN chrono serre : un coup rate ne retire rien (la barre repart du bord gauche, avec un petit mot gentil) ; le trait est lent
;  et la zone assez large ; rien ne presse. Apres le cinquieme coup le jeu s'arrete (A ne change plus rien). B sort a tout moment (le cadre).
;  Le score rendu au cadre est le nombre de coups reussis (0 a 5) : c'est le « record » montre en bas (jamais de classement).
;
;  LES ETAPES (KA_ETAT) : JEU (le trait avance d'une case tous les KA_PAS images ; A : reussi ou rate) -> PAUSE (KA_PAUSE images : le bras est
;  tendu, le message dit le resultat ; A ne fait rien) -> JEU (le trait repart de la case 0) ; au cinquieme coup reussi : FINI.
;
;  LE DESSIN : rien n'est ecrit en direct. L'arrivee (ecran eteint) dessine tout ; ensuite quatre choses passent par la file video
;  (DemanderCase), dans l'ordre : le trait (deux cases : l'ancienne, la nouvelle), le bras (une case par image), le nombre de coups
;  (MjNombreFile) et le message (3 lignes de 18 cases, KA_PAR_IMAGE cases par image, comme « Je respire »). Chaque demande refusee par la file
;  est refaite a l'image suivante (jamais d'etat a moitie change).
;  Tuiles : disque_plein et disque_coin (donnees/interface/police.txt, $01 et $02, creees par « Je respire ») : AUCUNE tuile de plus en banque
;  video 1. Les couleurs : les palettes 1 a 4 de l'ecran (wPalDecor), la 7 reste l'interface.
;
;  VARIABLES : wMjLocal (16 octets, mis a zero a l'arrivee ; une vraie console ne met pas la memoire a zero).
; ============================================================

; wMjLocal + ...
DEF KA_ETAT    EQU 0            ; KE_xxx
DEF KA_POS     EQU 1            ; la case du trait (0 a KA_CASES - 1)
DEF KA_SENS    EQU 2            ; 0 = vers la droite, 1 = vers la gauche
DEF KA_DELAI   EQU 3            ; images avant le prochain pas du trait (ou avant la fin de la pause)
DEF KA_COUPS   EQU 4            ; coups reussis (0 a KA_COUPS_MAX) : le score
DEF KA_DESSIN  EQU 5            ; la case ou le trait est dessine a l'ecran (255 = nulle part)
DEF KA_MESSAGE EQU 6            ; KM_xxx : les trois lignes des rangees KA_RANGEE_MSG et suivantes
DEF KA_SALE    EQU 7            ; 1 = le message n'est pas a jour
DEF KA_CURSEUR EQU 8            ; la prochaine case du message a donner a la file (0 a KA_CASES_MSG)
DEF KA_NB_AFF  EQU 9            ; le nombre de coups ecrit a l'ecran
DEF KA_BRAS    EQU 10           ; cases de bras dessinees (0 a 2)
DEF KA_VEUT    EQU 11           ; cases de bras voulues (0 ou 2)
DEF KA_LOT     EQU 12           ; (brouillon) cases qu'il reste a donner a la file pendant cette image

; les etapes
DEF KE_JEU     EQU 0
DEF KE_PAUSE   EQU 1
DEF KE_FINI    EQU 2

; les messages
DEF KM_VISE    EQU 0
DEF KM_BIEN    EQU 1
DEF KM_RATE    EQU 2
DEF KM_FINI    EQU 3

DEF KA_COUPS_MAX EQU 5          ; cinq coups pour la ceinture jaune
DEF KA_CASES     EQU 16         ; la barre : 16 cases
DEF KA_ZONE0     EQU 6          ; la zone verte : cases 6 a 9 (au milieu, 4 cases : un quart de la barre)
DEF KA_ZONE_N    EQU 4
DEF KA_PAS       EQU 10         ; images entre deux pas du trait : 6 cases par seconde, la zone dure 0,7 s (un joueur facile)
DEF KA_PAUSE     EQU 36         ; images de pause apres un coup (environ 0,6 s)
DEF KA_PAR_IMAGE EQU 16         ; cases du message donnees a la file par image (la file en tient 31 ; le reste : trait, bras, nombre)

DEF KA_PAL0       EQU 1         ; les palettes 1 a 4 (4 x 8 octets)
DEF KA_PAL_HEROS  EQU 1         ; sombre : le heros et le trait
DEF KA_PAL_ADV    EQU 2         ; vert gris : le prof
DEF KA_PAL_PISTE  EQU 3         ; bleu tres pale : la barre
DEF KA_PAL_ZONE   EQU 4         ; vert : la zone du coup
DEF KA_ATTR_HEROS EQU %00001000 | KA_PAL_HEROS      ; bit 3 : tuile de la banque video 1
DEF KA_ATTR_ADV   EQU %00001000 | KA_PAL_ADV
DEF KA_ATTR_PISTE EQU %00001000 | KA_PAL_PISTE
DEF KA_ATTR_ZONE  EQU %00001000 | KA_PAL_ZONE

DEF KA_RANGEE_MSG   EQU 3       ; le message : rangees 3 a 5, colonnes 1 a 18
DEF KA_RANGEE_BARRE EQU 12
DEF KA_COL_BARRE    EQU 2       ; la case 0 de la barre : colonne 2 (16 cases : colonnes 2 a 17)
DEF KA_RANGEE_NB    EQU 13      ; « Coups :  N/5 »
DEF KA_COL_NB       EQU 11      ; le nombre (deux cases)
DEF KA_RANGEE_BRAS  EQU 8       ; le bras du heros : deux cases a droite de son corps
DEF KA_COL_BRAS     EQU 6
DEF KA_CASES_MSG    EQU 54      ; 3 lignes de 18

SECTION "MiniJeux_karate", ROMX, BANK[BANQUE_MINIJEUX]

; KarateArrivee : ecran eteint. Variables a zero, palettes, puis tout le decor d'un coup.
KarateArrivee:
    ld hl, wMjLocal
    ld b, 16
    xor a
.zero
    ld [hli], a
    dec b
    jr nz, .zero
    ld a, 255
    ld [wMjLocal + KA_DESSIN], a        ; (le trait n'est pas encore dessine)
    ld a, KA_PAS
    ld [wMjLocal + KA_DELAI], a         ; (KA_ETAT = KE_JEU, KA_POS = 0, KA_MESSAGE = KM_VISE : zero)
    ld hl, KaPalettes
    ld de, wPalDecor + KA_PAL0 * 8
    ld bc, 4 * 8
    call Copier
    ld hl, KaTexteCoups                 ; « Coups : »  N  « /5 »
    ld b, 3
    ld c, KA_RANGEE_NB
    ld e, MJ_ATTR_TEXTE
    call MjEcrire
    xor a
    ld b, KA_COL_NB
    ld c, KA_RANGEE_NB
    call MjNombrePoser
    ld hl, KaTexteSur
    ld b, KA_COL_NB + 2
    ld c, KA_RANGEE_NB
    ld e, MJ_ATTR_TEXTE
    call MjEcrire
    ld hl, KaFigures                    ; le heros et le prof
.figure
    ld a, [hli]
    cp 255
    jr z, .barre
    ld b, a
    ld a, [hli]
    ld c, a
    ld a, [hli]
    ld d, a
    ld a, [hli]
    ld e, a
    call MjPoser                        ; (rend BC, DE, HL intacts)
    jr .figure
.barre
    xor a
.case
    ld [wMjLocal + KA_LOT], a           ; (brouillon : la case en cours)
    call KaBarreCase
    call MjPoser
    ld a, [wMjLocal + KA_LOT]
    inc a
    cp KA_CASES
    jr c, .case
    xor a
.lettre
    ld [wMjLocal + KA_LOT], a
    call KaItemMsg
    call MjPoser
    ld a, [wMjLocal + KA_LOT]
    inc a
    cp KA_CASES_MSG
    jr c, .lettre
    xor a
    ld [wMjLocal + KA_LOT], a
    ld [wMjLocal + KA_CURSEUR], a
    ld [wMjLocal + KA_SALE], a          ; tout est dessine
    ret

; KarateTour : une image. Rend A = le nombre de coups reussis.
KarateTour:
    call KaLogique
    call KaDessiner
    ld a, [wMjLocal + KA_COUPS]
    ret

; ------------------------------------------------------------
; KaLogique : le trait, A, la pause. A ne compte que pendant JEU.
; ------------------------------------------------------------
KaLogique:
    ld a, [wMjLocal + KA_ETAT]
    cp KE_FINI
    ret z
    cp KE_PAUSE
    jr z, .pause
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_A, a
    jr nz, .coup
    ld a, [wMjLocal + KA_DELAI]         ; le trait avance d'une case tous les KA_PAS images
    and a
    jr z, .pas
    dec a
    ld [wMjLocal + KA_DELAI], a
    ret
.pas
    ld a, KA_PAS
    ld [wMjLocal + KA_DELAI], a
    ld a, [wMjLocal + KA_SENS]
    and a
    ld a, [wMjLocal + KA_POS]
    jr nz, .gauche
    inc a
    ld [wMjLocal + KA_POS], a
    cp KA_CASES - 1
    ret c
    ld a, 1                             ; au bout a droite : il revient
    ld [wMjLocal + KA_SENS], a
    ret
.gauche
    dec a
    ld [wMjLocal + KA_POS], a
    ret nz
    xor a                               ; au bout a gauche : il repart vers la droite
    ld [wMjLocal + KA_SENS], a
    ret
.coup
    ld a, 2
    ld [wMjLocal + KA_VEUT], a          ; le bras part, qu'on touche ou non
    ld a, [wMjLocal + KA_POS]
    sub KA_ZONE0
    cp KA_ZONE_N
    jr nc, .rate                        ; hors du vert : rien n'est retire, le trait repart apres la pause
    ld a, BRUIT_MJBON                  ; BRUITAGES : un coup reussi
    call DemanderBruitage
    ld hl, wMjLocal + KA_COUPS
    inc [hl]
    ld a, [hl]
    cp KA_COUPS_MAX
    jr nc, .fini
    ld b, KM_BIEN
    jr .pausee
.rate
    ld a, BRUIT_MJRATE                 ; BRUITAGES : un coup rate (doux : deux notes qui montent)
    call DemanderBruitage
    ld b, KM_RATE
.pausee
    ld a, KE_PAUSE
    ld [wMjLocal + KA_ETAT], a
    ld a, KA_PAUSE
    ld [wMjLocal + KA_DELAI], a
    ld a, b
    jr KaMessage
.fini
    ld a, KE_FINI
    ld [wMjLocal + KA_ETAT], a
    ld a, KM_FINI
    jr KaMessage
.pause
    ld hl, wMjLocal + KA_DELAI
    dec [hl]
    ret nz
    xor a                               ; la pause est finie : le trait repart du bord gauche
    ld [wMjLocal + KA_ETAT], a
    ld [wMjLocal + KA_POS], a
    ld [wMjLocal + KA_SENS], a
    ld [wMjLocal + KA_VEUT], a          ; le bras rentre
    ld a, KA_PAS
    ld [wMjLocal + KA_DELAI], a
    xor a                               ; KM_VISE

; KaMessage : A = le nouveau message. Le texte est a refaire.
KaMessage:
    ld [wMjLocal + KA_MESSAGE], a
    xor a
    ld [wMjLocal + KA_CURSEUR], a
    inc a
    ld [wMjLocal + KA_SALE], a
    ret

; ------------------------------------------------------------
; KaDessiner : le trait, le bras, le nombre de coups, le message : ce qui a change passe par la file video.
; ------------------------------------------------------------
KaDessiner:
    ld a, [wMjLocal + KA_DESSIN]        ; --- le trait
    ld b, a
    ld a, [wMjLocal + KA_POS]
    cp b
    jr z, .bras
    ld a, b
    cp 255
    jr z, .pose
    call KaBarreCase                    ; l'ancienne case reprend son aspect (pale ou verte)
    call DemanderCase
    jr c, .bras                         ; la file a refuse : on recommence a l'image suivante
    ld a, 255
    ld [wMjLocal + KA_DESSIN], a
.pose
    ld a, [wMjLocal + KA_POS]
    call KaBarreCase
    ld e, KA_ATTR_HEROS                 ; la case du trait est sombre
    call DemanderCase
    jr c, .bras
    ld a, [wMjLocal + KA_POS]
    ld [wMjLocal + KA_DESSIN], a
.bras
    ld a, [wMjLocal + KA_BRAS]          ; --- le bras : une case par image
    ld b, a
    ld a, [wMjLocal + KA_VEUT]
    cp b
    jr z, .nombre
    jr c, .rentre
    ld a, b                             ; il sort : la case suivante devient pleine
    add KA_COL_BRAS
    ld b, a
    ld c, KA_RANGEE_BRAS
    ld d, TUILE_DISQUE_PLEIN
    ld e, KA_ATTR_HEROS
    call DemanderCase
    jr c, .nombre
    ld hl, wMjLocal + KA_BRAS
    inc [hl]
    jr .nombre
.rentre
    ld a, b                             ; il rentre : la derniere case redevient vide
    dec a
    add KA_COL_BRAS
    ld b, a
    ld c, KA_RANGEE_BRAS
    ld d, TUILE_ESPACE
    ld e, MJ_ATTR_TEXTE
    call DemanderCase
    jr c, .nombre
    ld hl, wMjLocal + KA_BRAS
    dec [hl]
.nombre
    ld a, [wMjLocal + KA_NB_AFF]        ; --- le nombre de coups
    ld b, a
    ld a, [wMjLocal + KA_COUPS]
    cp b
    jr z, .message
    ld b, KA_COL_NB
    ld c, KA_RANGEE_NB
    call MjNombreFile
    jr c, .message
    ld a, [wMjLocal + KA_COUPS]
    ld [wMjLocal + KA_NB_AFF], a
.message
    ld a, [wMjLocal + KA_SALE]          ; --- le message
    and a
    ret z
    ld a, KA_PAR_IMAGE
    ld [wMjLocal + KA_LOT], a
.case
    ld a, [wMjLocal + KA_CURSEUR]
    cp KA_CASES_MSG
    jr nc, .fini
    call KaItemMsg
    call DemanderCase
    ret c                               ; la file a refuse : a l'image suivante
    ld hl, wMjLocal + KA_CURSEUR
    inc [hl]
    ld hl, wMjLocal + KA_LOT
    dec [hl]
    jr nz, .case
    ret
.fini
    xor a
    ld [wMjLocal + KA_SALE], a
    ret

; ------------------------------------------------------------
; KaBarreCase : A = une case de la barre (0 a KA_CASES - 1). Rend B = colonne, C = rangee, D = tuile, E = attribut (pale, ou vert dans la zone).
; Modifie AF.
; ------------------------------------------------------------
KaBarreCase:
    ld c, a
    sub KA_ZONE0                        ; (en dessous de la zone, la soustraction « tourne » : le resultat depasse KA_ZONE_N)
    cp KA_ZONE_N
    ld e, KA_ATTR_PISTE
    jr nc, .place
    ld e, KA_ATTR_ZONE
.place
    ld a, c
    add KA_COL_BARRE
    ld b, a
    ld c, KA_RANGEE_BARRE
    ld d, TUILE_DISQUE_PLEIN
    ret

; ------------------------------------------------------------
; KaItemMsg : A = une case du message (0 a KA_CASES_MSG - 1 : trois lignes de 18 lettres). Rend B = colonne, C = rangee, D = la lettre,
; E = attribut. Modifie AF, HL.
; ------------------------------------------------------------
KaItemMsg:
    push af
    ld c, KA_RANGEE_MSG
.ligne
    cp 18
    jr c, .colonne
    sub 18
    inc c
    jr .ligne
.colonne
    inc a
    ld b, a                             ; colonne 1 + (la case modulo 18)
    pop af
    ld e, a
    ld d, 0
    ld a, [wMjLocal + KA_MESSAGE]
    add a
    ld hl, KaMessages
    add l
    ld l, a
    jr nc, .lire
    inc h
.lire
    ld a, [hli]
    ld h, [hl]
    ld l, a                             ; le texte de ce message (54 octets)
    add hl, de
    ld d, [hl]                          ; sa lettre
    ld e, MJ_ATTR_TEXTE
    ret

; ------------------------------------------------------------
; Les donnees
; ------------------------------------------------------------
MACRO KA_RGB
    dw (\3 << 10) | (\2 << 5) | \1
ENDM

; les palettes 1 a 4 : blanc, puis la couleur de la tuile (les deux dernieres couleurs ne servent pas)
KaPalettes:
    KA_RGB 31, 31, 31               ; 1 : le heros et le trait
    KA_RGB 3, 5, 10
    KA_RGB 3, 5, 10
    KA_RGB 3, 5, 10
    KA_RGB 31, 31, 31               ; 2 : le prof (vert gris)
    KA_RGB 8, 18, 13
    KA_RGB 8, 18, 13
    KA_RGB 8, 18, 13
    KA_RGB 31, 31, 31               ; 3 : la barre (bleu tres pale)
    KA_RGB 21, 26, 30
    KA_RGB 21, 26, 30
    KA_RGB 21, 26, 30
    KA_RGB 31, 31, 31               ; 4 : la zone (vert)
    KA_RGB 8, 24, 9
    KA_RGB 8, 24, 9
    KA_RGB 8, 24, 9
ASSERT @ - KaPalettes == 4 * 8, "quatre palettes de 8 octets"

; le heros (colonnes 4 et 5) et le prof (colonnes 13 et 14) : une tete de 2 x 2 cases arrondies (le coin retourne comme il faut, bits 5 et 6
; de l'attribut), un corps de 2 x 3 cases pleines. Colonne, rangee, tuile, attribut ; 255 a la fin.
MACRO KA_PERSO                      ; KA_PERSO colonne, attribut
    db \1,     6, TUILE_DISQUE_COIN, \2
    db \1 + 1, 6, TUILE_DISQUE_COIN, \2 | %00100000
    db \1,     7, TUILE_DISQUE_COIN, \2 | %01000000
    db \1 + 1, 7, TUILE_DISQUE_COIN, \2 | %01100000
    db \1,     8, TUILE_DISQUE_PLEIN, \2
    db \1 + 1, 8, TUILE_DISQUE_PLEIN, \2
    db \1,     9, TUILE_DISQUE_PLEIN, \2
    db \1 + 1, 9, TUILE_DISQUE_PLEIN, \2
    db \1,    10, TUILE_DISQUE_PLEIN, \2
    db \1 + 1,10, TUILE_DISQUE_PLEIN, \2
ENDM
KaFigures:
    KA_PERSO 4, KA_ATTR_HEROS
    KA_PERSO 13, KA_ATTR_ADV
    db 255

; Les messages : trois lignes de EXACTEMENT 18 caracteres (rangees 3 a 5, colonnes 1 a 18), centrees a la main.
MACRO message3                      ; message3 etiquette, "ligne 1", "ligne 2", "ligne 3"
\1:
    db \2
    db \3
    db \4
    ASSERT @ - \1 == 54, "un message de « Karate » : trois lignes de 18 caracteres"
ENDM

KaMessages:
    dw KaMsgVise, KaMsgBien, KaMsgRate, KaMsgFini
ASSERT (@ - KaMessages) / 2 == KM_FINI + 1, "un texte par message"

    message3 KaMsgVise, "   Appuie sur <BOUTON_A>   ", "  quand le trait  ", " est dans le vert."
    message3 KaMsgBien, "                  ", "    Bien joué !   ", "                  "
    message3 KaMsgRate, "    Pas grave !   ", " La barre repart. ", "                  "
    message3 KaMsgFini, "   Cinq coups !   ", " Ceinture jaune ! ", "      Bravo !     "

KarateTitre:    db "Karaté", 0
KaTexteCoups:   db "Coups :", 0
KaTexteSur:     db "/5", 0
