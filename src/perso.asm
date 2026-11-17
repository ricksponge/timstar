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

; Placer les 4 morceaux (8x8) du gendarme dans la table fantome
DessinerJoueur:
    ldh a, [hJoueurY]
    add 16
    ld b, a
    ldh a, [hJoueurX]
    add 8
    ld c, a
    ld hl, wOAM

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
