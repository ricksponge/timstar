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
    ; Charger les tuiles pixel-art du dojo (banque video 0) et les 5 palettes riches !
    ld hl, KarateTuiles
    ld bc, Karate_TUILES_OCTETS
    call MjChargerTuiles
    ld hl, KaPalettes
    ld de, wPalDecor
    ld bc, 5 * 8
    call Copier
    ; Fond du dojo : panneaux shoji (rangees 6..8) + tatami dore (rangees 9..10)
    ld c, 6
.dojoRang
    ld b, 1
    ld a, c
    cp 9
    ld d, KT_SHOJI
    jr c, .dojoCol
    ld d, KT_TATAMI
.dojoCol
    ld e, 0
    call MjPoser
    inc b
    ld a, b
    cp 19
    jr c, .dojoCol
    inc c
    ld a, c
    cp 11
    jr c, .dojoRang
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
    jr nz, .pasFini
    ; Sortie automatique apres ~1,8 s de celebration (ou appui sur A)
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_A, a
    jr nz, .sortirAuto
    ld hl, wMjLocal + KA_DELAI
    ld a, [hl]
    and a
    jr z, .sortirAuto
    dec [hl]
    ret
.sortirAuto
    ld a, 1
    ld [wMjSortir], a
    ret
.pasFini
    cp KE_PAUSE
    jp z, .pause
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_A, a
    jr nz, .coup
    ld a, [wMjLocal + KA_DELAI]         ; le trait accelere a chaque coup reussi !
    and a
    jr z, .pas
    dec a
    ld [wMjLocal + KA_DELAI], a
    ret
.pas
    ld a, [wMjLocal + KA_COUPS]
    ld b, a
    ld a, KA_PAS
    sub b                               ; 10 -> 9 -> 8 -> 7 -> 6 : de plus en plus vif !
    cp 5
    jr nc, .pasOk
    ld a, 5
.pasOk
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
    ld a, BRUIT_COFFRE
    call DemanderBruitage
    ld a, KE_FINI
    ld [wMjLocal + KA_ETAT], a
    ld a, 110                           ; ~1,8 s pour lire "Ceinture jaune !" puis sortie auto
    ld [wMjLocal + KA_DELAI], a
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
    ld d, KT_TRAIT
    ld e, 3                             ; curseur vif (rouge/or, palette 3, banque 0)
    call DemanderCase
    jr c, .bras
    ld a, [wMjLocal + KA_POS]
    ld [wMjLocal + KA_DESSIN], a
.bras
    ld a, [wMjLocal + KA_BRAS]          ; --- le bras : une case par image (KT_BRAS puis KT_POING impact !)
    ld b, a
    ld a, [wMjLocal + KA_VEUT]
    cp b
    jr z, .nombre
    jr c, .rentre
    ld a, b
    and a
    ld d, KT_BRAS
    jr z, .brasTuile
    ld d, KT_POING
.brasTuile
    ld a, b
    add KA_COL_BRAS
    ld b, a
    ld c, KA_RANGEE_BRAS
    ld e, 1                             ; palette 1 (Timothee), banque 0
    call DemanderCase
    jr c, .nombre
    ld hl, wMjLocal + KA_BRAS
    inc [hl]
    jr .nombre
.rentre
    ld a, b                             ; il rentre : on redessine le panneau shoji du dojo
    dec a
    add KA_COL_BRAS
    ld b, a
    ld c, KA_RANGEE_BRAS
    ld d, KT_SHOJI
    ld e, 0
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
    ld d, KT_PISTE
    ld e, 3
    jr nc, .place
    ld d, KT_ZONE
    ld e, 4
.place
    ld a, c
    add KA_COL_BARRE
    ld b, a
    ld c, KA_RANGEE_BARRE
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

; 5 palettes riches GBC : 0=dojo/tatami, 1=Timothee kimono+or, 2=Sensei bleu+rouge, 3=barre+curseur, 4=zone verte
KaPalettes:
    KA_RGB 29, 26, 16               ; 0 : tatami paille / shoji bois
    KA_RGB 23, 19, 10
    KA_RGB 17, 10, 4
    KA_RGB 6, 3, 2
    KA_RGB 29, 26, 16               ; 1 : Timothee (kimono blanc, peau/ceinture or, cheveux noirs)
    KA_RGB 31, 31, 31
    KA_RGB 31, 22, 6
    KA_RGB 3, 3, 5
    KA_RGB 29, 26, 16               ; 2 : Sensei Karim (kimono bleu clair, peau naturelle, ceinture noire)
    KA_RGB 22, 28, 31
    KA_RGB 31, 23, 17
    KA_RGB 3, 3, 5
    KA_RGB 31, 31, 31               ; 3 : piste timing & curseur rouge/or
    KA_RGB 26, 24, 20
    KA_RGB 30, 8, 4
    KA_RGB 5, 3, 2
    KA_RGB 31, 31, 31               ; 4 : zone cible vert emeraude lumineux
    KA_RGB 16, 30, 14
    KA_RGB 5, 22, 7
    KA_RGB 2, 9, 3
ASSERT @ - KaPalettes == 5 * 8, "cinq palettes de 8 octets"

; Les deux karatekas pixel-art 16x24 (rangees 7..9, cols 4-5 et 13-14, banque video 0)
KaFigures:
    db 4, 7, KT_H0, 1
    db 5, 7, KT_H1, 1
    db 4, 8, KT_H2, 1
    db 5, 8, KT_H3, 1
    db 4, 9, KT_H4, 1
    db 5, 9, KT_H5, 1
    db 13, 7, KT_S0, 2
    db 14, 7, KT_S1, 2
    db 13, 8, KT_S2, 2
    db 14, 8, KT_S3, 2
    db 13, 9, KT_S4, 2
    db 14, 9, KT_S5, 2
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
    message3 KaMsgFini, "   Cinq coups !   ", " Ceinture jaune ! ", "    Bien joué !   "

KarateTitre:    db "Karaté", 0
KaTexteCoups:   db "Coups :", 0
KaTexteSur:     db "/5", 0
