; ============================================================
;  Banques de ROM : changement de banque et appel lointain
; ============================================================

SECTION "Banques", ROM0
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
