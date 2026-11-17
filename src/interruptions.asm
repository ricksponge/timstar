; ============================================================
;  Interruption de fin d'image
;  60 fois par seconde, l'ecran previent qu'il a fini une image.
; ============================================================

; L'emplacement $0040 ne fait que 8 octets : on saute vers la vraie routine.
SECTION "VBlank", ROM0[$0040]
    jp InterruptionVBlank

SECTION "InterruptionVBlank", ROM0
; Toujours dans le meme ordre (le temps de chaque etape est compte dans video.asm) :
;   1. copier les personnages de wOAM vers $FE00 (transfert rapide)
;   2. soit envoyer les palettes (si hPalettes = 1), soit vider la file
;      d'ecritures video (32 cases au plus) : jamais les deux dans la meme image
;   2b. regler la fenetre (boite de dialogue) d'apres hBoite
;   3. lever le drapeau « image finie »
; Registres : tous rendus tels quels. Banque de ROM : jamais touchee.
InterruptionVBlank:
    push af
    call hCopieOAM
    ldh a, [hPalettes]
    and a
    jr nz, .palettes
    call VideoVider         ; sauve et rend lui-meme ses registres
    jr .fini
.palettes
    push hl
    call EnvoyerPalettes
    xor a
    ldh [hPalettes], a      ; fait ; les cases en attente passeront a l'image suivante
    pop hl
.fini
    ; T20 : carnet ouvert = fenetre plein ecran (WY = 0), memes cartes que la boite
    ldh a, [hCarnet]
    and a
    jr z, .pasCarnet
    ld a, BOITE_WX
    ldh [rWX], a
    xor a
    ldh [rWY], a
    ldh a, [rLCDC]
    or %01100000
    jr .fenetreEcrire
.pasCarnet
    ; la fenetre (boite de dialogue) : allumee ou eteinte selon hBoite (dialogue.asm)
    ldh a, [hBoite]
    and a
    jr z, .fenetreEteinte
    ld a, BOITE_WX
    ldh [rWX], a
    ld a, BOITE_WY
    ldh [rWY], a
    ldh a, [rLCDC]
    or %01100000            ; bit 5 : fenetre allumee ; bit 6 : sa carte en $9C00
    jr .fenetreEcrire
.fenetreEteinte
    ldh a, [rLCDC]
    and %10011111
.fenetreEcrire
    ldh [rLCDC], a
    ld a, 1
    ldh [hVBlank], a
    pop af
    reti

; ------------------------------------------------------------
; Routine du transfert rapide. Pendant le transfert, le processeur ne peut
; lire que la memoire rapide : la routine doit donc VIVRE en HRAM.
; Ici elle est rangee en ROM (CopieOAMModele) ; InitCopieOAM la recopie en HRAM.
SECTION "CopieOAMModele", ROM0
CopieOAMModele:
LOAD "CopieOAMHram", HRAM
hCopieOAM:
    ld a, HIGH(wOAM)
    ldh [rDMA], a
    ld a, 40            ; 40 tours de 4 cycles = 160 cycles
.attendre
    dec a
    jr nz, .attendre
    ret
hCopieOAMFin:
ENDL
CopieOAMModeleFin:

; Recopier la routine de transfert en memoire rapide (une fois, au demarrage).
InitCopieOAM:
    ld hl, CopieOAMModele
    ld de, hCopieOAM
    ld b, CopieOAMModeleFin - CopieOAMModele
.copier
    ld a, [hli]
    ld [de], a
    inc de
    dec b
    jr nz, .copier
    ret
