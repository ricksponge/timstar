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

; CopierLointain (T23) : comme Copier, mais les octets sont en banque a ($4000-$7FFF). Rend la banque qui
; etait visible avant. Sert aux dessins (police, personnages, tuiles de zone), rangés en banques 3 a 5 :
; la banque 0 n'a plus de place pour eux. Modifie : tout. Une seule banque a la fois (pas rentrant).
CopierLointain:
    ld [wBanqueCopie], a        ; la banque voulue
    ldh a, [hBanque]
    push af                     ; la banque d'avant
    ld a, [wBanqueCopie]
    call ChangerBanque
    call Copier
    pop af
    jp ChangerBanque            ; remet la banque d'avant, puis revient a l'appelant

SECTION "VariablesCopies", WRAM0
wBanqueCopie: ds 1

SECTION "CopiesCarte", ROM0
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

