; ============================================================
;  Drapeaux d'avancement de l'histoire (tickets T12 puis T17)
;
;  Ce fichier garde la MEMOIRE des drapeaux : un tableau de bits en memoire vive. La LISTE DES NOMS, elle,
;  vient de donnees/drapeaux.txt : tools/drapeaux.py en fait les constantes DR_<NOM> (drapeaux.inc) et
;  verifie que tout drapeau cite par un ecran ou un fichier de src/ existe.
;  Un drapeau = un numero de 0 a 254 ($FF veut dire « toujours » ou « aucun » : ce n'est pas un drapeau).
;  InitDrapeaux les baisse tous (au demarrage). Les scripts les changent avec `poser` et `oter` et les
;  lisent avec `si` et `sinon` (script.inc) ; la fin du script refait la liste des presents.
;  Hors script, apres avoir change un drapeau qui concerne l'ecran courant, appeler RecalculerCollision
;  (elle refait la liste des presents, la collision et le dessin).
; ============================================================

SECTION "VariablesDrapeaux", WRAM0
wDrapeaux:      ds 32   ; 256 bits : le drapeau n est le bit (n mod 8) de l'octet (n / 8)

SECTION "Drapeaux", ROM0
EXPORT wDrapeaux, InitDrapeaux, TesterDrapeau, PoserDrapeau, OterDrapeau

; InitDrapeaux : baisse tous les drapeaux. A appeler au demarrage, avant ChargerEcran. Modifie AF, B, HL.
InitDrapeaux:
    ld hl, wDrapeaux
    ld b, 32
    xor a
.vider
    ld [hli], a
    dec b
    jr nz, .vider
    ret

; TesterDrapeau : A = numero du drapeau -> NZ s'il est leve, Z s'il est baisse. Modifie AF, BC, HL.
TesterDrapeau:
    call AdresseDrapeau
    ld a, [hl]
    and b
    ret

; PoserDrapeau : A = numero du drapeau -> le leve. Modifie AF, BC, HL.
PoserDrapeau:
    call AdresseDrapeau
    ld a, [hl]
    or b
    ld [hl], a
    ret

; OterDrapeau : A = numero du drapeau -> le baisse. Modifie AF, BC, HL.
OterDrapeau:
    call AdresseDrapeau
    ld a, b
    cpl
    and [hl]
    ld [hl], a
    ret

; A = numero -> HL = l'octet qui contient ce drapeau, B = le masque de son bit. Modifie AF, C.
AdresseDrapeau:
    ld c, a
    srl a
    srl a
    srl a                   ; numero / 8
    ld hl, wDrapeaux
    add l
    ld l, a
    jr nc, .ok
    inc h
.ok
    ld a, c
    and 7
    ld b, 1
.decaler
    ret z
    sla b
    dec a
    jr .decaler
