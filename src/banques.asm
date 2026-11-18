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

; ------------------------------------------------------------
; SautLointain (T62) : l'appel lointain qui ne change AUCUN registre ni drapeau, a l'aller comme au retour.
; AppelLointain perd A, B, HL et la retenue ; celui-ci rend tout tel quel. Il sert aux routines d'entree ecrites par la
; macro `entree_lointaine` (materiel.inc) : `call SautLointain` suivi de `db banque` et `dw adresse`. Le `call` empile
; l'adresse de ces trois octets ; on les lit, on jette cette adresse, et le corps rend la main DIRECTEMENT a l'appelant
; de la routine d'entree (apres SautRetour, qui remet la banque d'avant).
; Seules les instructions qui ne touchent pas aux drapeaux sont employees apres `pop af` (ld, ldh, push, pop).
; Les cases hSaut... ne servent que le temps d'un aller ou d'un retour : un appel dans un appel ne les melange pas.
; Pas d'appel depuis une interruption.
; ------------------------------------------------------------
SautLointain:
    push af                     ; A et drapeaux, gardes sur la pile
    ld a, l
    ldh [hSautHL], a
    ld a, h
    ldh [hSautHL + 1], a
    ld hl, sp + 2               ; HL = l'adresse des trois octets (empilee par le `call`)
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ld a, [hli]
    ldh [hSautB], a             ; la banque
    ld a, [hli]
    ldh [hSautCible], a
    ld a, [hl]
    ldh [hSautCible + 1], a     ; l'adresse
    pop af                      ; A et drapeaux rendus : desormais plus rien ne les touche
    pop hl                      ; jette l'adresse des trois octets
    ldh [hSautA], a
    ldh a, [hBanque]
    ld h, a
    push hl                     ; la banque d'avant (octet haut), sous l'adresse de retour
    ld hl, SautRetour
    push hl                     ; le corps rendra la main ici
    ldh a, [hSautCible + 1]
    ld h, a
    ldh a, [hSautCible]
    ld l, a
    push hl                     ; le corps : on y va par `ret`
    ldh a, [hSautB]
    ldh [hBanque], a
    ld [rROMB0], a              ; la banque du corps est visible
    ldh a, [hSautHL]
    ld l, a
    ldh a, [hSautHL + 1]
    ld h, a
    ldh a, [hSautA]
    ret                         ; saute au corps, tous les registres comme a l'appel

SautRetour:
    ldh [hSautA], a
    ld a, l
    ldh [hSautHL], a
    ld a, h
    ldh [hSautHL + 1], a
    pop hl                      ; H = la banque d'avant
    ld a, h
    ldh [hBanque], a
    ld [rROMB0], a
    ldh a, [hSautHL]
    ld l, a
    ldh a, [hSautHL + 1]
    ld h, a
    ldh a, [hSautA]
    ret                         ; a l'appelant de la routine d'entree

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
