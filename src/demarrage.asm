; ============================================================
;  Point d'entree de la cartouche et mise en route du jeu
; ============================================================

SECTION "Entete", ROM0[$0100]
    nop
    jp Demarrage
    ds $0150 - @, 0   ; logo et controles, remplis par rgbfix

SECTION "Programme", ROM0[$0150]
Demarrage:
    di
    ld sp, $FFFE

    ; la routine de transfert rapide des personnages va en memoire rapide
    call InitCopieOAM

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

    ; les dessins des tuiles : celles de la zone (bourg), puis celles des
    ; personnages, qui commencent a la tuile PERSOS_PREMIERE_TUILE
    ld hl, Tuiles_Bourg
    ld de, $8000
    ld bc, Tuiles_BourgFin - Tuiles_Bourg
    call Copier
    ld hl, Tuiles_Persos
    ld de, $8000 + 16 * PERSOS_PREMIERE_TUILE
    ld bc, Tuiles_PersosFin - Tuiles_Persos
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

    ; la file d'ecritures video est vide ; aucune demande de palettes en attente
    xor a
    ldh [hFileLec], a
    ldh [hFileEcr], a
    ldh [hPalettes], a

    ; les couleurs : d'abord dans les copies de travail, puis envoyees par la
    ; meme routine que celle de la fin d'image (ici l'ecran est eteint : permis)
    ld hl, BGPalettes
    ld de, wPalDecor
    ld bc, 64
    call Copier
    ld hl, OBJPalettes
    ld de, wPalPersos
    ld bc, 64
    call Copier
    call EnvoyerPalettes

    ; vider la table fantome des personnages, puis y poser l'habitant et la voiture
    ld hl, wOAM
    ld b, OAM_TAILLE
    xor a
.viderOAM
    ld [hli], a
    dec b
    jr nz, .viderOAM

    ld hl, StaticOAM
    ld de, wOAM + 4 * 4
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
    ldh [hTouchesNouvelles], a
    ldh [hEtat], a              ; ETAT_EXPLORATION
    ldh [hDirection], a         ; DIR_BAS : le gendarme regarde vers nous
    ldh [hImage], a             ; pose immobile
    ldh [hAnim], a
    ldh [rSCX], a
    ldh [rSCY], a

    ; le gendarme entre dans la table fantome, puis on la copie une premiere
    ; fois (ecran eteint : c'est permis) pour que la 1re image soit juste
    call PreparerPersonnages
    call hCopieOAM

    ; rallumer l'ecran : decor + personnages
    ld a, %10010011
    ldh [rLCDC], a
    xor a
    ldh [rIF], a
    ld a, 1
    ldh [rIE], a
    ei
    ; ... et on entre dans la boucle (boucle.asm)
    jp Boucle
