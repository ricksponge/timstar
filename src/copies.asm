; ============================================================
;  Outils de copie
; ============================================================

SECTION "Copies", ROM0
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

