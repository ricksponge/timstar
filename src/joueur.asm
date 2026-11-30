; ============================================================
;  Le gendarme : deplacement et collisions
; ============================================================

; T62 : le corps de ce fichier vit en banque BANQUE_HEROS (entree_lointaine, materiel.inc : memes noms, memes registres, le
; corps s'appelle Nom_corps). La banque 0 n'a garde que les entrees.
SECTION "Joueur", ROM0
entree_lointaine DeplacerJoueur
entree_lointaine EstLibre
entree_lointaine CaseSolide

SECTION "Joueur_moteur", ROMX, BANK[BANQUE_HEROS]
; Le tour du gendarme : se tourner, avancer (1 pixel par image, 2 avec B), animer.
; Avancer de 2 pixels = deux fois un pixel : si le 2e ne passe pas (mur a 1 pixel),
; le gendarme s'arrete juste contre le mur, sans le traverser ni rester a distance.
DeplacerJoueur_corps:
    call ChoisirDirection
    ldh a, [hJoueurX]
    ld h, a
    ldh a, [hJoueurY]
    ld l, a
    push hl                     ; la position d'avant, pour savoir si on a bouge
    call DeplacerUnPixel
    ld a, [wVieSkate]
    and a
    jr z, .pasSkateVitesse
    call DeplacerUnPixel        ; en Skate (SELECT) : +1 pixel/image gratuit !
.pasSkateVitesse
    ldh a, [hTouches]
    bit TOUCHE_B, a
    jr z, .vitesse1
    call DeplacerUnPixel        ; B tenu : un 2e pixel (essai separe, donc collisions justes)
    ld c, 2                     ; le pas avance de 2 par image
    jr .anime
.vitesse1
    ld a, [wVieSkate]
    and a
    ld c, 1
    jr z, .anime
    ld c, 2                     ; en Skate : declenche aussi la poussiere / trainee d'etoiles !
.anime
    pop hl
    ldh a, [hJoueurX]
    cp h
    jr nz, .aBouge
    ldh a, [hJoueurY]
    cp l
    jr nz, .aBouge
    ; arret (ou bloque contre un mur) : pose immobile, le pas repart de zero
    ; BRUITAGES : un « toc » seulement quand une touche de la croix VIENT d'etre enfoncee et qu'on ne bouge pas : tenir la touche contre
    ; le mur ne le rejoue pas (une fois par appui, jamais une fois par image).
    ldh a, [hTouchesNouvelles]
    and (1 << TOUCHE_DROITE) | (1 << TOUCHE_GAUCHE) | (1 << TOUCHE_HAUT) | (1 << TOUCHE_BAS)
    jr z, .muet
    ld a, BRUIT_MUR
    call DemanderBruitage
.muet
    xor a
    ldh [hImage], a
    ldh [hAnim], a
    ret
.aBouge
    ld a, c
    cp 2
    jr nz, .pasCourse
    push bc
    call ViePoussiere_corps     ; vie.asm : petite poussiere sous les pieds quand on court (B tenu)
    pop bc
.pasCourse
    ldh a, [hAnim]
    add c                       ; 8 pixels parcourus = on change de jambe
    and 15
    ldh [hAnim], a
    cp c
    jr nc, .pasDePas            ; BRUITAGES : hAnim vient de repasser par 0 = 16 pixels de marche = un pas qui sonne
    ld a, BRUIT_PAS
    call DemanderBruitage       ; (ne change aucun registre)
    ldh a, [hAnim]
.pasDePas
    swap a                      ; bit 3 -> bit 7
    rlca                        ; -> bit 0 (0 ou 1)
    and 1
    inc a                       ; image 1 ou 2
    ldh [hImage], a
    ret

; Vers ou regarde le gendarme : la derniere touche de la croix enfoncee. Si on la
; relache alors qu'une autre est encore tenue, il se tourne vers celle-ci.
; Il se tourne meme s'il est bloque par un mur.
ChoisirDirection:
    ldh a, [hTouchesNouvelles]
    and (1 << TOUCHE_DROITE) | (1 << TOUCHE_GAUCHE) | (1 << TOUCHE_HAUT) | (1 << TOUCHE_BAS)
    jr nz, .choisir             ; une touche vient d'etre enfoncee : elle gagne
    ldh a, [hTouches]
    and (1 << TOUCHE_DROITE) | (1 << TOUCHE_GAUCHE) | (1 << TOUCHE_HAUT) | (1 << TOUCHE_BAS)
    ret z                       ; aucune touche : on garde le regard
    ld b, a
    ldh a, [hDirection]
    call .bitDeDirection
    and b
    ret nz                      ; il regarde encore vers une touche tenue : rien a changer
    ld a, b
.choisir
    bit TOUCHE_BAS, a
    jr z, .pasBas
    ld a, DIR_BAS
    jr .fixer
.pasBas
    bit TOUCHE_HAUT, a
    jr z, .pasHaut
    ld a, DIR_HAUT
    jr .fixer
.pasHaut
    bit TOUCHE_GAUCHE, a
    jr z, .pasGauche
    ld a, DIR_GAUCHE
    jr .fixer
.pasGauche
    ld a, DIR_DROITE
.fixer
    ldh [hDirection], a
    ret

; A = une direction (DIR_...) -> A = le masque de la touche de la croix qui y mene
.bitDeDirection
    and a                       ; DIR_BAS ?
    ld a, 1 << TOUCHE_BAS
    ret z
    ldh a, [hDirection]
    cp DIR_HAUT
    ld a, 1 << TOUCHE_HAUT
    ret z
    ldh a, [hDirection]
    cp DIR_GAUCHE
    ld a, 1 << TOUCHE_GAUCHE
    ret z
    ld a, 1 << TOUCHE_DROITE
    ret

; Avancer d'un pixel dans chaque direction demandee, si la place est libre
DeplacerUnPixel:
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
    call EstLibre_corps
    jr nz, .nudgeDroite
    ld a, b
    ldh [hJoueurX], a
    jr .pasDroite
.nudgeDroite
    ; Corner nudging Zelda quand on court (B tenu) : glisse de 1 px autour d'un coin !
    ldh a, [hTouches]
    bit TOUCHE_B, a
    jr z, .pasDroite
    and (1 << TOUCHE_HAUT) | (1 << TOUCHE_BAS)
    jr nz, .pasDroite
    ld a, c
    cp 4
    jr c, .ndBas
    sub 4
    ld c, a
    call EstLibre_corps
    jr nz, .ndBasRest
    ldh a, [hJoueurY]
    dec a
    ldh [hJoueurY], a
    jr .pasDroite
.ndBasRest
    ldh a, [hJoueurY]
    ld c, a
.ndBas
    ld a, c
    cp Y_MAX - 3
    jr nc, .pasDroite
    add 4
    ld c, a
    call EstLibre_corps
    jr nz, .pasDroite
    ldh a, [hJoueurY]
    inc a
    ldh [hJoueurY], a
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
    call EstLibre_corps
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
    call EstLibre_corps
    jr nz, .nudgeHaut
    ld a, c
    ldh [hJoueurY], a
    jr .pasHaut
.nudgeHaut
    ; Corner nudging Zelda vers le haut quand on court (B tenu) : glisse de 1 px autour d'une porte !
    ldh a, [hTouches]
    bit TOUCHE_B, a
    jr z, .pasHaut
    and (1 << TOUCHE_GAUCHE) | (1 << TOUCHE_DROITE)
    jr nz, .pasHaut
    ld a, b
    cp 4
    jr c, .nhDroite
    sub 4
    ld b, a
    call EstLibre_corps
    jr nz, .nhDroiteRest
    ldh a, [hJoueurX]
    dec a
    ldh [hJoueurX], a
    jr .pasHaut
.nhDroiteRest
    ldh a, [hJoueurX]
    ld b, a
.nhDroite
    ld a, b
    cp X_MAX - 3
    jr nc, .pasHaut
    add 4
    ld b, a
    call EstLibre_corps
    jr nz, .pasHaut
    ldh a, [hJoueurX]
    inc a
    ldh [hJoueurX], a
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
    call EstLibre_corps
    jr nz, .pasBas
    ld a, c
    ldh [hJoueurY], a
.pasBas
    ret

; ------------------------------------------------------------
; Le gendarme peut-il se tenir en (B = X, C = Y) ?
; On teste les 4 coins de ses pieds (un carre de 8x8 en bas du dessin).
; Resultat : Z si la place est libre. B et C sont conserves.
EstLibre_corps:
    ld a, b
    add 4
    ld d, a
    ld a, c
    add 8
    ld e, a
    call CaseSolide_corps
    ret nz

    ld a, b
    add 11
    ld d, a
    ld a, c
    add 8
    ld e, a
    call CaseSolide_corps
    ret nz

    ld a, b
    add 4
    ld d, a
    ld a, c
    add 15
    ld e, a
    call CaseSolide_corps
    ret nz

    ld a, b
    add 11
    ld d, a
    ld a, c
    add 15
    ld e, a
    call CaseSolide_corps
    ret

; Le pixel (D = X, E = Y) est-il dans une case infranchissable ?
; On lit la carte de collision de l'ecran (wCollision, 20 x 18 octets : le type du bloc, avec les
; cases des personnages et du vehicule passees a TYPE_SOLIDE). Le bit 0 du type dit « bloque » :
; solide et eau bloquent, libre et porte non (voir ecran.asm). T31 : la case `bas` bloque tout le monde sauf Rouxy
; (HerosTypeBloque, heros.asm, fait ce test et rend le meme resultat).
; Resultat : NZ si oui. B et C sont conserves.
CaseSolide_corps:
    ld a, e
    srl a
    srl a
    srl a               ; ligne (0-17)
    ld e, a
    add a
    add a
    add e               ; ligne x 5
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl          ; ligne x 20
    ld a, d
    srl a
    srl a
    srl a               ; colonne (0-19)
    add l
    ld l, a
    jr nc, .ok
    inc h
.ok
    ld de, wCollision
    add hl, de
    ld a, [hl]
    jp HerosTypeBloque          ; T31 : le type, vu par le heros joue (heros.asm)
