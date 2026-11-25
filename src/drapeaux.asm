; ============================================================
;  Drapeaux d'avancement de l'histoire (tickets T12 puis T17)
;
;  Ce fichier garde la MEMOIRE des drapeaux : un tableau de bits en memoire vive. La LISTE DES NOMS, elle,
;  vient de donnees/drapeaux.txt : tools/drapeaux.py en fait les constantes DR_<NOM> (drapeaux.inc) et
;  verifie que tout drapeau cite par un ecran ou un fichier de src/ existe.
;  Un drapeau = un numero de 0 a 254 ($FF veut dire « toujours » ou « aucun » : ce n'est pas un drapeau).
;  InitDrapeaux les baisse tous (au demarrage). Les scripts les changent avec `poser` et `oter` et les
;  lisent avec `si` et `sinon` (script.inc) ; la fin du script refait la liste des presents.
;
;  T29 : DEUX MOITIES. 512 numeros : 0 a 255 COMMUNS (wDrapeaux, gardes dans SVC_DRAPEAUX), 256 a 511 PROPRES au personnage
;  joue. Les propres n'ont pas de tableau a eux : ils SONT SVP_DRAPEAUX du bloc du personnage en memoire vive
;  (wSauvePerso + SVP_DRAPEAUX). Changer de personnage relit wSauvePerso : les drapeaux propres changent avec lui, sans
;  copie. Deux jeux de routines :
;    - TesterDrapeau / PoserDrapeau / OterDrapeau : A = un numero COMMUN 0 a 255 (comme avant T29).
;    - TesterPropre / PoserPropre / OterPropre   : A = un numero PROPRE 0 a 255 (decalage : le drapeau 256 + A).
;    - TesterOctet / PoserOctet / OterOctet      : A = l'OCTET DE DRAPEAU d'une commande de script ou d'un ecran
;      (DR_<NOM>) : 0 a 63 = commun, 64 a 127 = propre de la zone haute (decalage octet + 63), 128 a 254 (bit 7 leve) = propre, decalage = octet - 128. Le format des scripts ne
;      change pas : c'est tools/drapeaux.py qui choisit l'octet (voir son en-tete).
;  Hors script, apres avoir change un drapeau qui concerne l'ecran courant, appeler RecalculerCollision
;  (elle refait la liste des presents, la collision et le dessin).
; ============================================================

SECTION "VariablesDrapeaux", WRAM0
wDrapeaux:      ds 32   ; 256 bits : le drapeau n est le bit (n mod 8) de l'octet (n / 8)

SECTION "Drapeaux", ROM0
EXPORT wDrapeaux, InitDrapeaux, TesterDrapeau, PoserDrapeau, OterDrapeau
EXPORT TesterPropre, PoserPropre, OterPropre, TesterOctet, PoserOctet, OterOctet

; InitDrapeaux : baisse tous les drapeaux COMMUNS (les propres sont dans wSauvePerso, que ViderTampons met a zero).
; A appeler au demarrage, avant ChargerEcran. Modifie AF, B, HL.
InitDrapeaux:
    ld hl, wDrapeaux
    ld b, 32
    xor a
.vider
    ld [hli], a
    dec b
    jr nz, .vider
    ret

; TesterDrapeau : A = numero du drapeau commun -> NZ s'il est leve, Z s'il est baisse. Modifie AF, BC, HL.
TesterDrapeau:
    call AdresseDrapeau
Tester:
    ld a, [hl]
    and b
    ret

; PoserDrapeau : A = numero du drapeau commun -> le leve. Modifie AF, BC, HL.
PoserDrapeau:
    call AdresseDrapeau
Poser:
    ld a, [hl]
    or b
    ld [hl], a
    ret

; OterDrapeau : A = numero du drapeau commun -> le baisse. Modifie AF, BC, HL.
OterDrapeau:
    call AdresseDrapeau
Oter:
    ld a, b
    cpl
    and [hl]
    ld [hl], a
    ret

; TesterPropre, PoserPropre, OterPropre : comme les trois du dessus, pour le drapeau PROPRE de decalage A (0 a 255) du
; personnage joue. Modifient AF, BC, HL.
TesterPropre:
    call AdressePropre
    jr Tester
PoserPropre:
    call AdressePropre
    jr Poser
OterPropre:
    call AdressePropre
    jr Oter

; TesterOctet, PoserOctet, OterOctet : A = l'octet de drapeau d'une commande de script (0 a 63 commun, 64 a 127 propre de la zone haute, 128 a 254 propre).
; Modifient AF, BC, HL.
TesterOctet:
    call AdresseOctet
    jr Tester
PoserOctet:
    call AdresseOctet
    jr Poser
OterOctet:
    call AdresseOctet
    jr Oter

; AdresseOctet : A = octet de drapeau -> HL, B comme AdresseDrapeau. Le bit 7 dit « propre » ; les octets 64 a 127 sont les propres de la zone haute (meme choix que tools/drapeaux.py).
AdresseOctet:
    bit 7, a
    jr nz, .propre
    cp ZONE_HAUTE_OCTET
    jr c, AdresseDrapeau        ; 0 a ZONE_HAUTE_OCTET - 1 : un commun
    add ZONE_HAUTE_DECALAGE - ZONE_HAUTE_OCTET   ; zone haute : le propre de decalage 127 a 190 (voir materiel.inc)
    jr AdressePropre
.propre
    and $7F
AdressePropre:                  ; A = decalage propre -> HL, B
    ld hl, wSauvePerso + SVP_DRAPEAUX
    jr AdresseSur

; A = numero commun -> HL = l'octet qui contient ce drapeau, B = le masque de son bit. Modifie AF, C.
AdresseDrapeau:
    ld hl, wDrapeaux
AdresseSur:                     ; HL = le debut du tableau de 32 octets, A = le numero
    ld c, a
    srl a
    srl a
    srl a                   ; numero / 8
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
