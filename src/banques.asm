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
;  Derniere banque de la cartouche de 1 Mo (T26) : un octet pour que le fichier fasse 1 Mo
; ============================================================
; Le fichier s'arrete a la derniere banque qui contient quelque chose : sans cet octet, il ferait 192 Ko et rgbfix
; ecrirait un autre code de taille. Banque 63 = la derniere d'une cartouche de 1 Mo (64 banques de 16 Ko).
; La banque 31, qui servait de bourrage a 512 Ko, est libre : elle est a demander comme les banques 32 a 62.
SECTION "FinDeCartouche", ROMX[$7FFF], BANK[63]
    db $FF
