; ============================================================
;  Le mini-jeu d'essai (ticket T55) : il prouve le cadre, ce n'est pas un vrai mini-jeu d'aventure.
;  PROVISOIRE T55 : le ticket du treizieme vrai mini-jeu le remplace dans MiniJeuxTable (minijeux.asm, numero 12) et
;  retire ce fichier.
;
;  On compte : chaque appui sur A ajoute un. Aucun compte a rebours, aucun echec. Le score est le nombre compte (jusqu'a
;  MJ_RECORD_MAX) : c'est lui que le cadre garde en record. B quitte (c'est le cadre qui s'en occupe).
;  Variables : wMjLocal + 0 = le nombre compte, wMjLocal + 1 = celui qui est a l'ecran.
; ============================================================

DEF ESSAI_RANGEE_NOMBRE EQU 8
DEF ESSAI_COL_NOMBRE    EQU 14      ; (« Compte : » commence 9 colonnes avant)

SECTION "MiniJeux_essai", ROMX, BANK[BANQUE_MINIJEUX]

; EssaiArrivee : ecran eteint, on dessine le decor et on met le compteur a zero.
EssaiArrivee:
    xor a
    ld [wMjLocal], a
    ld [wMjLocal + 1], a
    ld hl, EssaiTexteIntro
    ld c, 4
    ld e, MJ_ATTR_TEXTE
    call MjEcrireCentre
    ld hl, EssaiTexteAide
    ld c, 6
    ld e, MJ_ATTR_TEXTE
    call MjEcrireCentre
    ld hl, EssaiTexteCompte
    ld b, ESSAI_COL_NOMBRE - 9
    ld c, ESSAI_RANGEE_NOMBRE
    ld e, MJ_ATTR_TEXTE
    call MjEcrire
    xor a
    ld b, ESSAI_COL_NOMBRE
    ld c, ESSAI_RANGEE_NOMBRE
    call MjNombrePoser
    ld hl, EssaiTexteLibre
    ld c, 11
    ld e, MJ_ATTR_TEXTE
    call MjEcrireCentre
    ld hl, EssaiTexteLibre2
    ld c, 12
    ld e, MJ_ATTR_TEXTE
    jp MjEcrireCentre

; EssaiTour : A ajoute un (jusqu'a MJ_RECORD_MAX). Rend A = le nombre compte.
EssaiTour:
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_A, a
    jr z, .montrer
    ld a, [wMjLocal]
    cp MJ_RECORD_MAX
    jr nc, .montrer
    inc a
    ld [wMjLocal], a
.montrer
    ld a, [wMjLocal + 1]
    ld b, a
    ld a, [wMjLocal]
    cp b
    jr z, .rendre               ; l'ecran est a jour
    ld b, ESSAI_COL_NOMBRE
    ld c, ESSAI_RANGEE_NOMBRE
    call MjNombreFile
    jr c, .rendre               ; la file a refuse : a l'image suivante
    ld a, [wMjLocal]
    ld [wMjLocal + 1], a
.rendre
    ld a, [wMjLocal]
    ret

EssaiTitre:        db "Mini-jeu d'essai", 0
EssaiTexteIntro:   db "Compte tranquille", 0
EssaiTexteAide:    db "<BOUTON_A> : un de plus", 0
EssaiTexteCompte:  db "Compte :", 0
EssaiTexteLibre:   db "Pas de chrono", 0
EssaiTexteLibre2:  db "Pas d'échec", 0
