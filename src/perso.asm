; ============================================================
;  L'affichage des personnages
;  Le calcul ecrit dans la table fantome wOAM ; l'interruption de fin
;  d'image la recopie vers la vraie table ($FE00). Ici on n'ecrit
;  JAMAIS directement en $FE00.
; ============================================================

SECTION "Personnages", ROM0
; Remplit la table fantome pour cette image.
; Le gendarme change a chaque image. L'habitant et la voiture (poses une
; fois au demarrage dans wOAM, a partir du personnage no 4) y restent.
PreparerPersonnages:
    jp DessinerJoueur

; Placer les 4 morceaux (8x8) du gendarme dans la table fantome.
; Les morceaux et leurs attributs (palette, retournement du profil gauche) viennent de
; la table GEND_POSES fabriquee par tools/dessins.py : 8 octets par pose, rangee a
; la place direction x GEND_NB_IMAGES + image.
DessinerJoueur:
    ASSERT GEND_NB_IMAGES == 3          ; le calcul ci-dessous multiplie par 3
    ldh a, [hDirection]
    ld b, a
    add a
    add b                       ; direction x 3
    ld b, a
    ldh a, [hImage]
    add b                       ; + image = numero de la pose
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl                  ; x 8 octets
    ld de, GEND_POSES
    add hl, de
    ld d, h
    ld e, l                     ; DE = la pose dans la table

    ldh a, [hJoueurY]
    add 16
    ld b, a
    ldh a, [hJoueurX]
    add 8
    ld c, a
    ld hl, wOAM

    ; morceau haut-gauche
    ld a, b
    ld [hli], a
    ld a, c
    ld [hli], a
    ld a, [de]
    inc de
    ld [hli], a
    ld a, [de]
    inc de
    ld [hli], a

    ; morceau haut-droite
    ld a, b
    ld [hli], a
    ld a, c
    add 8
    ld [hli], a
    ld a, [de]
    inc de
    ld [hli], a
    ld a, [de]
    inc de
    ld [hli], a

    ; morceau bas-gauche
    ld a, b
    add 8
    ld [hli], a
    ld a, c
    ld [hli], a
    ld a, [de]
    inc de
    ld [hli], a
    ld a, [de]
    inc de
    ld [hli], a

    ; morceau bas-droite
    ld a, b
    add 8
    ld [hli], a
    ld a, c
    add 8
    ld [hli], a
    ld a, [de]
    inc de
    ld [hli], a
    ld a, [de]
    ld [hli], a
    ret
