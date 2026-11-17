; ============================================================
;  GENDARME - jeu Game Boy Color, ecrit en assembleur
;  Etape 1 : un ecran, le gendarme marche et ne traverse pas les murs
; ============================================================

; --- adresses du materiel de la console ---
DEF rP1   EQU $FF00   ; manette
DEF rIF   EQU $FF0F   ; interruptions en attente
DEF rNR52 EQU $FF26   ; son (marche / arret)
DEF rLCDC EQU $FF40   ; reglages de l'ecran
DEF rSCY  EQU $FF42   ; defilement vertical
DEF rSCX  EQU $FF43   ; defilement horizontal
DEF rLY   EQU $FF44   ; ligne en cours de dessin
DEF rVBK  EQU $FF4F   ; banque de memoire video
DEF rBCPS EQU $FF68   ; palettes du decor : position
DEF rBCPD EQU $FF69   ; palettes du decor : donnee
DEF rOCPS EQU $FF6A   ; palettes des personnages : position
DEF rOCPD EQU $FF6B   ; palettes des personnages : donnee
DEF rIE   EQU $FFFF   ; interruptions autorisees

; --- la puce MBC5 de la cartouche : on lui parle en ecrivant dans la ROM ---
DEF rRAMG   EQU $0000   ; $0A ouvre la memoire de sauvegarde, $00 la ferme
DEF rROMB0  EQU $2000   ; numero de la banque de ROM visible en $4000-$7FFF
DEF rROMB1  EQU $3000   ; 9e bit du numero (toujours 0 : on reste sous 4 Mo)
DEF rRAMB   EQU $4000   ; banque de la memoire de sauvegarde (une seule : 8 Ko)

DEF TABLE_OAM EQU $FE00   ; table des personnages affiches

; --- limites de deplacement du gendarme (coin haut-gauche, en pixels) ---
DEF X_MAX EQU 160 - 16
DEF Y_MAX EQU 144 - 16

; --- touches, apres lecture ---
DEF TOUCHE_DROITE EQU 0
DEF TOUCHE_GAUCHE EQU 1
DEF TOUCHE_HAUT   EQU 2
DEF TOUCHE_BAS    EQU 3

; --- variables (memoire rapide) ---
SECTION "Variables", HRAM
hVBlank:  ds 1        ; passe a 1 a chaque nouvelle image
hJoueurX: ds 1        ; position du gendarme
hJoueurY: ds 1
hTouches: ds 1        ; touches enfoncees
hBanque:  ds 1        ; numero de la banque de ROM visible en $4000-$7FFF
hDemo:    ds 1        ; rempli par la routine de demonstration de la banque 1

; --- 60 fois par seconde, l'ecran previent qu'il a fini une image ---
SECTION "VBlank", ROM0[$0040]
    push af
    ld a, 1
    ldh [hVBlank], a
    pop af
    reti

; --- point d'entree de la cartouche ---
SECTION "Entete", ROM0[$0100]
    nop
    jp Demarrage
    ds $0150 - @, 0   ; logo et controles, remplis par rgbfix

SECTION "Programme", ROM0[$0150]
Demarrage:
    di
    ld sp, $FFFE

    ; la puce MBC5 : memoire de sauvegarde fermee, 9e bit a 0, banque 1 visible
    xor a
    ld [rRAMG], a
    ld [rROMB1], a
    ld a, 1
    call ChangerBanque

    ; essai d'un appel vers la banque 1 : la routine y ecrit $A5 dans hDemo
    ld hl, DemoBanque1
    ld a, BANK(DemoBanque1)
    call AppelLointain

    ; attendre la fin de l'image avant d'eteindre l'ecran
.attendre
    ldh a, [rLY]
    cp 144
    jr c, .attendre
    xor a
    ldh [rLCDC], a
    ldh [rNR52], a
    ldh [rVBK], a

    ; les dessins des tuiles
    ld hl, TileData
    ld de, $8000
    ld bc, TileDataEnd - TileData
    call Copier

    ; la carte de l'ecran, puis les palettes de chaque case
    ld hl, TileMap
    call CopierCarte
    ld a, 1
    ldh [rVBK], a
    ld hl, AttrMap
    call CopierCarte
    xor a
    ldh [rVBK], a

    ; les couleurs
    ld a, $80
    ldh [rBCPS], a
    ld hl, BGPalettes
    ld b, 64
.couleursDecor
    ld a, [hli]
    ldh [rBCPD], a
    dec b
    jr nz, .couleursDecor

    ld a, $80
    ldh [rOCPS], a
    ld hl, OBJPalettes
    ld b, 64
.couleursPersos
    ld a, [hli]
    ldh [rOCPD], a
    dec b
    jr nz, .couleursPersos

    ; vider la table des personnages, puis poser l'habitant et la voiture
    ld hl, TABLE_OAM
    ld b, 160
    xor a
.viderOAM
    ld [hli], a
    dec b
    jr nz, .viderOAM

    ld hl, StaticOAM
    ld de, TABLE_OAM + 4 * 4
    ld bc, StaticOAMEnd - StaticOAM
    call Copier

    ; position de depart du gendarme : sur le chemin, devant la brigade
    ld a, 72
    ldh [hJoueurX], a
    ld a, 78
    ldh [hJoueurY], a
    xor a
    ldh [hVBlank], a
    ldh [hTouches], a
    ldh [rSCX], a
    ldh [rSCY], a
    call DessinerJoueur

    ; rallumer l'ecran : decor + personnages
    ld a, %10010011
    ldh [rLCDC], a
    xor a
    ldh [rIF], a
    ld a, 1
    ldh [rIE], a
    ei

; --- la boucle du jeu : une fois par image ---
Boucle:
    halt
    nop
    ldh a, [hVBlank]
    and a
    jr z, Boucle
    xor a
    ldh [hVBlank], a

    call DessinerJoueur
    call LireTouches
    call DeplacerJoueur
    jr Boucle

; ------------------------------------------------------------
; Copier BC octets de HL vers DE
Copier:
    ld a, [hli]
    ld [de], a
    inc de
    dec bc
    ld a, b
    or c
    jr nz, Copier
    ret

; Copier 18 lignes de 20 cases (HL) dans la carte video, large de 32
CopierCarte:
    ld de, $9800
    ld b, 18
.ligne
    ld c, 20
.case
    ld a, [hli]
    ld [de], a
    inc de
    dec c
    jr nz, .case
    ld a, e
    add 12
    ld e, a
    jr nc, .suite
    inc d
.suite
    dec b
    jr nz, .ligne
    ret

; ------------------------------------------------------------
; Placer les 4 morceaux (8x8) du gendarme a l'ecran
DessinerJoueur:
    ldh a, [hJoueurY]
    add 16
    ld b, a
    ldh a, [hJoueurX]
    add 8
    ld c, a
    ld hl, TABLE_OAM

    ld a, b
    ld [hli], a
    ld a, c
    ld [hli], a
    ld a, GEND_T00
    ld [hli], a
    ld a, GEND_P00
    ld [hli], a

    ld a, b
    ld [hli], a
    ld a, c
    add 8
    ld [hli], a
    ld a, GEND_T01
    ld [hli], a
    ld a, GEND_P01
    ld [hli], a

    ld a, b
    add 8
    ld [hli], a
    ld a, c
    ld [hli], a
    ld a, GEND_T10
    ld [hli], a
    ld a, GEND_P10
    ld [hli], a

    ld a, b
    add 8
    ld [hli], a
    ld a, c
    add 8
    ld [hli], a
    ld a, GEND_T11
    ld [hli], a
    ld a, GEND_P11
    ld [hli], a
    ret

; ------------------------------------------------------------
; Lire la croix. Resultat dans hTouches : 1 = touche enfoncee
LireTouches:
    ld a, $20
    ldh [rP1], a
    ldh a, [rP1]
    ldh a, [rP1]
    ldh a, [rP1]
    ldh a, [rP1]
    cpl
    and $0F
    ldh [hTouches], a
    ld a, $30
    ldh [rP1], a
    ret

; ------------------------------------------------------------
; Avancer d'un pixel dans chaque direction demandee, si la place est libre
DeplacerJoueur:
    ldh a, [hTouches]
    bit TOUCHE_DROITE, a
    jr z, .pasDroite
    ldh a, [hJoueurX]
    cp X_MAX
    jr nc, .pasDroite
    inc a
    ld b, a
    ldh a, [hJoueurY]
    ld c, a
    call EstLibre
    jr nz, .pasDroite
    ld a, b
    ldh [hJoueurX], a
.pasDroite

    ldh a, [hTouches]
    bit TOUCHE_GAUCHE, a
    jr z, .pasGauche
    ldh a, [hJoueurX]
    and a
    jr z, .pasGauche
    dec a
    ld b, a
    ldh a, [hJoueurY]
    ld c, a
    call EstLibre
    jr nz, .pasGauche
    ld a, b
    ldh [hJoueurX], a
.pasGauche

    ldh a, [hTouches]
    bit TOUCHE_HAUT, a
    jr z, .pasHaut
    ldh a, [hJoueurY]
    and a
    jr z, .pasHaut
    dec a
    ld c, a
    ldh a, [hJoueurX]
    ld b, a
    call EstLibre
    jr nz, .pasHaut
    ld a, c
    ldh [hJoueurY], a
.pasHaut

    ldh a, [hTouches]
    bit TOUCHE_BAS, a
    jr z, .pasBas
    ldh a, [hJoueurY]
    cp Y_MAX
    jr nc, .pasBas
    inc a
    ld c, a
    ldh a, [hJoueurX]
    ld b, a
    call EstLibre
    jr nz, .pasBas
    ld a, c
    ldh [hJoueurY], a
.pasBas
    ret

; ------------------------------------------------------------
; Le gendarme peut-il se tenir en (B = X, C = Y) ?
; On teste les 4 coins de ses pieds (un carre de 8x8 en bas du dessin).
; Resultat : Z si la place est libre. B et C sont conserves.
EstLibre:
    ld a, b
    add 4
    ld d, a
    ld a, c
    add 8
    ld e, a
    call CaseSolide
    ret nz

    ld a, b
    add 11
    ld d, a
    ld a, c
    add 8
    ld e, a
    call CaseSolide
    ret nz

    ld a, b
    add 4
    ld d, a
    ld a, c
    add 15
    ld e, a
    call CaseSolide
    ret nz

    ld a, b
    add 11
    ld d, a
    ld a, c
    add 15
    ld e, a
    call CaseSolide
    ret

; Le pixel (D = X, E = Y) est-il dans une case infranchissable ?
; Resultat : NZ si oui. B et C sont conserves.
CaseSolide:
    ld a, e
    and $F8             ; ligne x 8
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl          ; ligne x 32
    ld a, d
    srl a
    srl a
    srl a               ; colonne
    add l
    ld l, a
    jr nc, .ok
    inc h
.ok
    ld de, CollisionMap
    add hl, de
    ld a, [hl]
    and a
    ret

INCLUDE "gfx.inc"

; ============================================================
;  Changement de banque de ROM (doc 07, section 2)
;  Ces routines vivent en banque 0, toujours visible.
; ============================================================

; ChangerBanque : rend visible la banque numero a en $4000-$7FFF
; et la retient dans hBanque. Ne change aucun registre.
ChangerBanque:
    ldh [hBanque], a
    ld [rROMB0], a
    ret

; AppelLointain : appelle la routine hl qui se trouve en banque a,
; puis remet la banque qui etait visible avant l'appel.
; Entree : a = banque, hl = adresse. Les registres rendus sont ceux de la routine.
AppelLointain:
    ld b, a
    ldh a, [hBanque]
    push af             ; la banque d'origine, pour la remettre au retour
    ld a, b
    call ChangerBanque
    call .appeler
    pop af
    jr ChangerBanque    ; remet la banque d'origine, puis revient a l'appelant
.appeler
    jp hl

; ============================================================
;  Banque 1 : demonstration (sera remplacee par du vrai code)
; ============================================================
SECTION "Banque1", ROMX, BANK[1]

; ecrit une valeur connue dans hDemo, pour prouver que l'appel est passe
DemoBanque1:
    ld a, $A5
    ldh [hDemo], a
    ret

; ============================================================
;  Derniere banque : un octet pour que la cartouche fasse 512 Ko
; ============================================================
SECTION "FinDeCartouche", ROMX[$7FFF], BANK[31]
    db $FF
