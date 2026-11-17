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
;   2b. regler la fenetre d'apres hCarnet (carnet, plein ecran) puis hBoite (boite de dialogue)
;   2c. T25 : appeler SonImage (son.asm), rien d'autre : ce fichier est GELE pour le jalon 2
;   3. lever le drapeau « image finie »
; Registres : tous rendus tels quels. Banque de ROM : jamais touchee.
;
; QUI TOUCHE A LCDC (a lire avant d'ecrire dans rLCDC)
;   Cette routine ne fait qu'une LECTURE-MODIFICATION des bits 5 (fenetre) et 6 (carte de la fenetre) : tous les
;   autres bits (7 ecran allume, 4 et 3 tuiles et carte du decor, 1 personnages, 0 decor) sont rendus tels quels.
;   Elle ne peut donc PAS defaire ce qu'un ecran plein cadre ecrit pour eteindre l'ecran ou cacher les personnages.
;   Les trois ecrans qui prennent tout le cadre ne se genent pas, parce que chacun a SA place :
;     - boite de dialogue (T14)      : hBoite = 1  -> fenetre en bas (WY = BOITE_WY)
;     - carnet (T20)                 : hCarnet = 1 -> fenetre plein ecran (WY = 0) ; l'etat est ETAT_CARNET
;     - fin de mission (T19)         : n'utilise PAS la fenetre : elle dessine le decor, ecran eteint (fin_mission.asm).
;                                      hBoite et hCarnet y valent 0 (LancerFinMission ferme la boite ; le carnet ne
;                                      s'ouvre que depuis l'exploration), donc les bits 5 et 6 restent a 0.
;   REGLE : un ticket qui ecrit rLCDC en dehors d'ici (ecran eteint, avec `di`) y met la fenetre eteinte (bits 5 et 6 a 0)
;   ET laisse hBoite et hCarnet a 0 ; s'il veut une fenetre allumee, il passe par hBoite ou hCarnet, jamais par rLCDC.
;   Le test tools/tests/test_missions.py (test_les_trois_ecrans_s_enchainent) controle tout cela image par image.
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
    call SonImage           ; T25 : point d'accroche du son (son.asm) : un appel par image, rend tous les registres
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
