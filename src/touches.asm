; ============================================================
;  La manette
; ============================================================

SECTION "Touches", ROM0
; Lire les 8 touches, une fois par image.
;   hTouches           : touches tenues (1 = enfoncee), bits TOUCHE_...
;   hTouchesNouvelles  : touches enfoncees a cette image et pas a la precedente
LireTouches:
    ; la croix (droite, gauche, haut, bas) -> bits 0 a 3
    ld a, $20
    ldh [rP1], a
    ldh a, [rP1]
    ldh a, [rP1]
    ldh a, [rP1]
    ldh a, [rP1]
    cpl                 ; la console donne 0 = enfoncee : on inverse
    and $0F
    ld b, a

    ; les boutons (A, B, Select, Start) -> bits 4 a 7
    ld a, $10
    ldh [rP1], a
    ldh a, [rP1]
    ldh a, [rP1]
    ldh a, [rP1]
    ldh a, [rP1]
    cpl
    and $0F
    swap a
    or b
    ld b, a             ; b = toutes les touches tenues

    ld a, $30           ; plus rien de selectionne
    ldh [rP1], a

    ldh a, [hTouches]   ; celles d'avant
    cpl
    and b               ; tenues maintenant ET pas tenues avant
    ldh [hTouchesNouvelles], a
    ld a, b
    ldh [hTouches], a
    ret
