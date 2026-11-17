; ============================================================
;  Le gendarme : deplacement et collisions
; ============================================================

SECTION "Joueur", ROM0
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

