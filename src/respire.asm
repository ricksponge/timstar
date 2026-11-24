; ============================================================
;  Mini-jeu « Je respire » (C2 du reservoir de missions, docs/v2/25-reservoir-missions.md section 5)
;  Place MJ_RESPIRE dans MiniJeuxTable (minijeux.inc). Cadre : minijeux.asm (voir « AJOUTER UN MINI-JEU »).
;
;  CE QUE VOIT L'ENFANT : un cercle bleu clair au milieu de l'ecran. Il grandit : on inspire. Quand il est grand, un mot dit
;  d'appuyer sur A. Il rapetisse : on souffle. Quatre respirations, puis « C'est fait ». B sort a tout moment (le cadre).
;  AUCUN echec et AUCUN chrono : si on n'appuie pas sur A, le cercle reste grand et attend ; A trop tot ne fait rien.
;  Le score rendu au cadre est le nombre de respirations faites (0 a 4) : c'est le « record » montre en bas.
;
;  LES ETAPES (RS_ETAPE) : PAUSE (petit, on se prepare) -> INSPIRE (le cercle grandit d'un cran a chaque RS_PAS) -> GRAND (on attend A)
;  -> SOUFFLE (il rapetisse) -> PAUSE ... ; apres la quatrieme respiration, SOUFFLE finit sur FINI (le cercle reste petit).
;
;  LE DESSIN : 64 tuiles (8 x 8, rangees 4 a 11, colonnes 6 a 13) + une ligne de message (rangee 3) + le nombre de respirations
;  (rangee 13). Rien n'est ecrit en direct : un curseur (RS_CURSEUR) avance de RS_PAR_IMAGE cases par image dans la file video
;  (DemanderCase) chaque fois que quelque chose change (RS_SALE). Le cercle est un masque de bits par taille (RespMasques) :
;  une case dedans dont deux voisines (haut ou bas, gauche ou droite) sont dehors prend la tuile « coin » retournee comme il faut.
;  Tuiles : disque_plein et disque_coin (donnees/interface/police.txt, numeros 01 et 02 : AUCUNE tuile de plus en banque video 1).
;
;  VARIABLES : wMjLocal (16 octets, mis a zero a l'arrivee ; une vraie console ne met pas la memoire a zero).
; ============================================================

; wMjLocal + ...
DEF RS_ETAPE   EQU 0            ; RE_xxx
DEF RS_TAILLE  EQU 1            ; 1 a 4 : le cercle fait 2 x taille cases de large
DEF RS_CURSEUR EQU 2            ; la prochaine case a dessiner (0 a RS_CASES)
DEF RS_SALE    EQU 3            ; 1 = l'ecran n'est pas a jour
DEF RS_DELAI   EQU 4            ; images avant la prochaine etape
DEF RS_FAITES  EQU 5            ; respirations faites (0 a RS_RESPIRATIONS)
DEF RS_MESSAGE EQU 6            ; RM_xxx : la ligne de la rangee 3
DEF RS_LOT     EQU 7            ; (brouillon) cases qu'il reste a donner a la file pendant cette image
DEF RS_RANG    EQU 8            ; (brouillons de RespCase)
DEF RS_COL     EQU 9
DEF RS_VOISINS EQU 10           ; bit 0 haut dehors, 1 bas dehors, 2 gauche dehors, 3 droite dehors

; les etapes
DEF RE_PAUSE   EQU 0
DEF RE_INSPIRE EQU 1
DEF RE_GRAND   EQU 2
DEF RE_SOUFFLE EQU 3
DEF RE_FINI    EQU 4

; les messages (rangee 3)
DEF RM_PAUSE   EQU 0
DEF RM_INSPIRE EQU 1
DEF RM_GRAND   EQU 2
DEF RM_SOUFFLE EQU 3
DEF RM_FINI    EQU 4

DEF RS_RESPIRATIONS EQU 4       ; quatre respirations
DEF RS_PAS          EQU 36      ; images entre deux crans du cercle (environ 0,6 s)
DEF RS_PAUSE        EQU 48      ; images de pause quand le cercle est petit
DEF RS_PAR_IMAGE    EQU 24      ; cases donnees a la file video par image (la file en tient 31 ; 83 cases = 4 images)

DEF RS_RANGEE0      EQU 4       ; la zone du cercle : rangees 4 a 11
DEF RS_COL0         EQU 6       ;                      colonnes 6 a 13
DEF RS_RANGEE_MSG   EQU 3
DEF RS_RANGEE_NB    EQU 13
DEF RS_COL_NB       EQU 17      ; le nombre de respirations (deux cases)
DEF RS_CASES_CERCLE EQU 64
DEF RS_CASES_MSG    EQU 18
DEF RS_ITEMS        EQU RS_CASES_CERCLE + RS_CASES_MSG + 1   ; 0 a 63 : le cercle ; 64 a 81 : le message ; 82 : le nombre

SECTION "MiniJeux_respire", ROMX, BANK[BANQUE_MINIJEUX]

; RespireArrivee : ecran eteint. Variables a zero, puis tout le decor d'un coup (cercle petit, premier message).
RespireArrivee:
    ld hl, wMjLocal
    ld b, 16
    xor a
.zero
    ld [hli], a
    dec b
    jr nz, .zero
    ld a, 1
    ld [wMjLocal + RS_TAILLE], a
    ld a, RS_PAUSE
    ld [wMjLocal + RS_DELAI], a         ; (RS_ETAPE = RE_PAUSE, RS_MESSAGE = RM_PAUSE : zero)
    ld hl, RespTexteNb
    ld b, RS_COL_NB - 15
    ld c, RS_RANGEE_NB
    ld e, MJ_ATTR_TEXTE
    call MjEcrire
    xor a
    ld b, RS_COL_NB
    ld c, RS_RANGEE_NB
    call MjNombrePoser
    xor a
.case
    ld [wMjLocal + RS_CURSEUR], a
    call RespItem                       ; B, C, D, E : la place et la tuile de la case
    call MjPoser
    ld a, [wMjLocal + RS_CURSEUR]
    inc a
    cp RS_CASES_CERCLE + RS_CASES_MSG
    jr c, .case
    xor a
    ld [wMjLocal + RS_CURSEUR], a
    ld [wMjLocal + RS_SALE], a          ; tout est dessine
    ret

; RespireTour : une image. Rend A = le nombre de respirations faites.
RespireTour:
    call RespLogique
    call RespDessiner
    ld a, [wMjLocal + RS_FAITES]
    ret

; ------------------------------------------------------------
; RespLogique : les etapes. A ne compte que pendant GRAND.
; ------------------------------------------------------------
RespLogique:
    ld a, [wMjLocal + RS_ETAPE]
    cp RE_FINI
    ret z
    cp RE_GRAND
    jr z, .grand
    ld hl, wMjLocal + RS_DELAI
    ld a, [hl]
    and a
    jr z, .etape
    dec [hl]
    ret
.grand
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_A, a
    ret z
    ld hl, wMjLocal + RS_FAITES        ; une respiration de plus
    inc [hl]
    ld a, RE_SOUFFLE
    ld b, RM_SOUFFLE
    call RespEtape
    ld a, RS_PAS
    ld [wMjLocal + RS_DELAI], a
    ret
.etape
    ld a, RS_PAS
    ld [wMjLocal + RS_DELAI], a
    ld a, [wMjLocal + RS_ETAPE]
    cp RE_INSPIRE
    jr z, .inspire
    cp RE_SOUFFLE
    jr z, .souffle
    ld a, RE_INSPIRE                   ; PAUSE finie : on inspire
    ld b, RM_INSPIRE
    jp RespEtape
.inspire
    ld a, [wMjLocal + RS_TAILLE]
    cp 4
    jr nc, .grandi
    inc a
    ld [wMjLocal + RS_TAILLE], a
    jr RespSale
.grandi
    ld a, RE_GRAND                     ; le cercle est grand : on attend A (sans limite de temps)
    ld b, RM_GRAND
    jp RespEtape
.souffle
    ld a, [wMjLocal + RS_TAILLE]
    cp 2
    jr c, .petit
    dec a
    ld [wMjLocal + RS_TAILLE], a
    jr RespSale
.petit
    ld a, [wMjLocal + RS_FAITES]
    cp RS_RESPIRATIONS
    jr nc, .fini
    ld a, RS_PAUSE
    ld [wMjLocal + RS_DELAI], a
    ld a, RE_PAUSE
    ld b, RM_PAUSE
    jp RespEtape
.fini
    ld a, RE_FINI
    ld b, RM_FINI
    jp RespEtape

; RespEtape : A = la nouvelle etape, B = son message. L'ecran est a refaire.
RespEtape:
    ld [wMjLocal + RS_ETAPE], a
    ld a, b
    ld [wMjLocal + RS_MESSAGE], a
RespSale:
    xor a
    ld [wMjLocal + RS_CURSEUR], a
    inc a
    ld [wMjLocal + RS_SALE], a
    ret

; ------------------------------------------------------------
; RespDessiner : donne a la file video au plus RS_PAR_IMAGE cases par image, tant que l'ecran n'est pas a jour.
; ------------------------------------------------------------
RespDessiner:
    ld a, [wMjLocal + RS_SALE]
    and a
    ret z
    ld a, RS_PAR_IMAGE
    ld [wMjLocal + RS_LOT], a
.case
    ld a, [wMjLocal + RS_CURSEUR]
    cp RS_ITEMS
    jr nc, .fini
    cp RS_ITEMS - 1
    jr c, .tuile
    ld a, [wMjLocal + RS_FAITES]        ; la derniere : le nombre de respirations
    ld b, RS_COL_NB
    ld c, RS_RANGEE_NB
    call MjNombreFile
    ret c                               ; la file a refuse : a l'image suivante
    jr .suivante
.tuile
    call RespItem
    call DemanderCase
    ret c
.suivante
    ld hl, wMjLocal + RS_CURSEUR
    inc [hl]
    ld hl, wMjLocal + RS_LOT
    dec [hl]
    jr nz, .case
    ret
.fini
    xor a
    ld [wMjLocal + RS_SALE], a
    ret

; ------------------------------------------------------------
; RespItem : A = le numero de la case (0 a 63 : le cercle ; 64 a 81 : une lettre du message).
;   Rend B = colonne, C = rangee, D = tuile, E = attribut. Modifie AF, HL.
; ------------------------------------------------------------
RespItem:
    cp RS_CASES_CERCLE
    jp nc, .lettre
    ld c, a
    and %111
    ld [wMjLocal + RS_COL], a
    ld a, c
    srl a
    srl a
    srl a
    ld [wMjLocal + RS_RANG], a
    ld b, a
    ld a, [wMjLocal + RS_COL]
    ld c, a
    call RespDedans                     ; retenue 1 = la case est dans le cercle
    jr c, .dedans
    ld d, TUILE_ESPACE
    ld e, MJ_ATTR_TEXTE
    jp .place
.dedans
    xor a
    ld [wMjLocal + RS_VOISINS], a
    ld a, [wMjLocal + RS_RANG]
    ld b, a
    ld a, [wMjLocal + RS_COL]
    ld c, a
    dec b                               ; la case au-dessus (255 en haut : dehors)
    call RespDedans
    jr c, .h
    ld hl, wMjLocal + RS_VOISINS
    set 0, [hl]
.h
    ld a, [wMjLocal + RS_RANG]
    inc a                               ; la case en dessous (8 en bas : dehors)
    ld b, a
    ld a, [wMjLocal + RS_COL]
    ld c, a
    call RespDedans
    jr c, .b
    ld hl, wMjLocal + RS_VOISINS
    set 1, [hl]
.b
    ld a, [wMjLocal + RS_RANG]
    ld b, a
    ld a, [wMjLocal + RS_COL]
    dec a                               ; a gauche
    ld c, a
    call RespDedans
    jr c, .g
    ld hl, wMjLocal + RS_VOISINS
    set 2, [hl]
.g
    ld a, [wMjLocal + RS_RANG]
    ld b, a
    ld a, [wMjLocal + RS_COL]
    inc a                               ; a droite
    ld c, a
    call RespDedans
    jr c, .d
    ld hl, wMjLocal + RS_VOISINS
    set 3, [hl]
.d
    ld a, [wMjLocal + RS_VOISINS]
    ld b, a
    ld d, TUILE_DISQUE_COIN
    and %0101                           ; haut et gauche dehors : le coin tel qu'il est dessine
    cp %0101
    jr nz, .pasHG
    ld e, MJ_ATTR_TEXTE
    jp .place
.pasHG
    ld a, b
    and %1001                           ; haut et droite : retourne de gauche a droite (bit 5)
    cp %1001
    jr nz, .pasHD
    ld e, MJ_ATTR_TEXTE | %00100000
    jp .place
.pasHD
    ld a, b
    and %0110                           ; bas et gauche : retourne de haut en bas (bit 6)
    cp %0110
    jr nz, .pasBG
    ld e, MJ_ATTR_TEXTE | %01000000
    jp .place
.pasBG
    ld a, b
    and %1010                           ; bas et droite : les deux
    cp %1010
    jr nz, .plein
    ld e, MJ_ATTR_TEXTE | %01100000
    jp .place
.plein
    ld d, TUILE_DISQUE_PLEIN
    ld e, MJ_ATTR_TEXTE
.place
    ld a, [wMjLocal + RS_COL]
    add RS_COL0
    ld b, a
    ld a, [wMjLocal + RS_RANG]
    add RS_RANGEE0
    ld c, a
    ret
.lettre
    sub RS_CASES_CERCLE
    ld c, a                             ; k : la lettre
    ld a, [wMjLocal + RS_MESSAGE]
    add a
    ld e, a
    ld d, 0
    ld hl, RespMessages
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a                             ; le texte de ce message (18 octets)
    ld e, c
    ld d, 0
    add hl, de
    ld d, [hl]                          ; sa lettre
    ld a, c
    inc a
    ld b, a                             ; colonne 1 + k
    ld c, RS_RANGEE_MSG
    ld e, MJ_ATTR_TEXTE
    ret

; RespDedans : B = rangee, C = colonne (0 a 7 ; 255 et 8 sont dehors) -> retenue 1 si la case est dans le cercle de la taille
; actuelle. Rend B et C. Modifie AF, DE, HL.
RespDedans:
    ld a, b
    cp 8
    jr nc, .dehors
    ld a, c
    cp 8
    jr nc, .dehors
    ld a, [wMjLocal + RS_TAILLE]
    dec a
    add a
    add a
    add a                               ; 8 octets par taille
    add b
    ld e, a
    ld d, 0
    ld hl, RespMasques
    add hl, de
    ld a, [hl]                          ; la rangee : le bit 7 est la colonne 0
    push bc
    inc c
.tourne
    rlca
    dec c
    jr nz, .tourne
    pop bc                              ; (rlca laisse dans la retenue le bit de la colonne C)
    ret
.dehors
    and a
    ret

; Les masques : pour chaque taille (1 a 4), huit rangees de huit bits (bit 7 = colonne 0). Cercle de 2, 4, 6 et 8 cases de large,
; centre dans les 8 x 8. Largeur des rangees : 2 2 / 4 4 4 4 / 4 6 6 6 6 4 / 4 6 8 8 8 8 6 4.
RespMasques:
    db %00000000, %00000000, %00000000, %00011000, %00011000, %00000000, %00000000, %00000000
    db %00000000, %00000000, %00111100, %00111100, %00111100, %00111100, %00000000, %00000000
    db %00000000, %00111100, %01111110, %01111110, %01111110, %01111110, %00111100, %00000000
    db %00111100, %01111110, %11111111, %11111111, %11111111, %11111111, %01111110, %00111100

; ------------------------------------------------------------
; Les textes : chaque ligne fait EXACTEMENT 18 caracteres (la rangee 3 entre les colonnes 1 et 18), centree a la main.
; ------------------------------------------------------------
MACRO ligne18                   ; ligne18 etiquette, "texte"
\1:
    db \2
    ASSERT @ - \1 == 18, "une ligne de « Je respire » fait 18 caracteres"
ENDM

RespMessages:
    dw RespMsgPause, RespMsgInspire, RespMsgGrand, RespMsgSouffle, RespMsgFini
ASSERT (@ - RespMessages) / 2 == RM_FINI + 1, "un texte par message"

    ligne18 RespMsgPause,   "  On se prépare.  "
    ligne18 RespMsgInspire, " Inspire doucement"
    ligne18 RespMsgGrand,   "   Appuie sur <BOUTON_A>   "
    ligne18 RespMsgSouffle, " Souffle doucement"
    ligne18 RespMsgFini,    " C'est fait. Merci"

RespireTitre:   db "Je respire", 0
RespTexteNb:    db "Respirations :", 0     ; (RS_COL_NB - 15 : le nombre commence 15 colonnes plus loin)
