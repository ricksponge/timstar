; ============================================================
;  L'affichage des personnages
;  Le calcul ecrit dans la table fantome wOAM ; l'interruption de fin
;  d'image la recopie vers la vraie table ($FE00). Ici on n'ecrit
;  JAMAIS directement en $FE00.
; ============================================================

SECTION "Personnages", ROM0
; Remplit la table fantome pour cette image : le gendarme (places 0 a 3), puis les
; personnages de l'ecran dans l'ordre du fichier (a partir de la place 4), puis des places vides.
PreparerPersonnages:
    call DessinerJoueur
    call DessinerPersonnagesEcran
    call SignalImage            ; T89 : la fleche « touche ici », apres six secondes sans rien faire (signal.asm)
    jp VieDessiner              ; vie.asm : particules, bulle « ! », pop d'interaction (ROM0, sans changement de banque)

EXPORT DessinerPerso, DessinerMorceaux, DessinerJoueur, DessinerPersonnagesEcran

; Le heros joue : la routine commune, avec sa position, son regard et son image.
; T30 : ce n'est plus forcement le gendarme. HerosPerso (heros.asm) dit quel personnage dessiner
; (P_GENDARME, P_ELEVE, P_EDUCATRICE ou P_ROUXY) ; ses poses sont dans TablePoses comme les autres,
; et ses tuiles sont celles que ChargerTuilesHeros a copiees en memoire video.
; Place 0 a 3 de la table fantome. Modifie tout.
DessinerJoueur:
    ldh a, [hJoueurY]
    ld b, a
    ldh a, [hJoueurX]
    ld c, a
    ldh a, [hDirection]
    ld d, a
    ldh a, [hImage]
    ld e, a
    ld hl, wOAM
    call HerosPerso             ; T30 : A = le personnage du heros joue (il conserve BC, DE et HL)
    call DessinerPerso
    jp AccPaletteJoueur         ; T68 : sa palette a lui (accessoire.asm), au lieu de celle qu'il partage avec les habitants

; ------------------------------------------------------------
; DessinerPerso : dessine UN personnage de 16x16 (4 morceaux de 8x8) dans la table fantome.
;   Entree : A = numero de personnage (P_<NOM>)
;            B = Y, C = X : coin haut-gauche en pixels d'ecran (comme hJoueurY et hJoueurX)
;            D = regard (DIR_BAS, DIR_HAUT, DIR_GAUCHE, DIR_DROITE)
;            E = image (0 = immobile, 1 et suivantes = marche) ; hors limites : image 0
;            HL = place de la table fantome ou ecrire (4 morceaux = 16 octets)
;   Sortie : retenue 0 : les 4 morceaux sont ecrits, HL = place suivante (HL + 16).
;            retenue 1 : ce personnage n'a pas de poses (la voiture) ; rien n'est ecrit, HL, B, C
;            sont rendus tels quels (A est perdu : utiliser DessinerMorceaux).
;   Les morceaux, leurs palettes et le retournement viennent de la table de poses du personnage,
;   trouvee par TablePoses (fabriquee par tools/dessins.py) : n'importe quel nombre d'images.
;   Rangee de la pose : regard x <CODE>_NB_IMAGES + image. Modifie A, DE, HL et les petites
;   variables wDessin... ; ne touche jamais a la memoire video.
; ------------------------------------------------------------
DessinerPerso:
    add a
    add a                       ; x PERSO_POSES_TAILLE (4)
    push hl                     ; la place de la table fantome
    ld l, a
    ld h, 0
    push de
    ld de, TablePoses
    add hl, de
    pop de
    ld a, [hli]
    ld [wDessinPoses], a
    ld a, [hli]
    ld [wDessinPoses + 1], a
    ld a, [hl]                  ; nombre d'images par direction
    and a
    jr nz, .avecPoses
    pop hl                      ; sans poses
    scf
    ret
.avecPoses
    ld l, a                     ; l = nombre d'images
    ld a, e
    cp l
    jr c, .imageBonne
    xor a                       ; image hors limites : l'image immobile
.imageBonne
    ld e, a                     ; e = image
    ld a, d
    and 3
    ld d, a
.rangee                         ; e = regard x nombre d'images + image
    ld a, d
    and a
    jr z, .rangeeFaite
    ld a, e
    add l
    ld e, a
    dec d
    jr .rangee
.rangeeFaite
    ld l, e
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl                  ; x 8 octets par pose
    ld a, [wDessinPoses]
    ld e, a
    ld a, [wDessinPoses + 1]
    ld d, a
    add hl, de
    ld d, h
    ld e, l                     ; DE = la pose dans la table
    pop hl                      ; HL = la place de la table fantome
    ld a, b
    add 16
    ld b, a                     ; Y de l'objet (le bord haut de l'ecran est a 16)
    ld a, c
    add 8
    ld c, a                     ; X de l'objet (le bord gauche est a 8)

    ; morceau haut-gauche
    ld a, b
    ld [hli], a
    ld a, c
    ld [hli], a
    ld a, [de]
    inc de
    ld [hli], a
    ld a, [de]
    inc de
    ld [hli], a

    ; morceau haut-droite
    ld a, b
    ld [hli], a
    ld a, c
    add 8
    ld [hli], a
    ld a, [de]
    inc de
    ld [hli], a
    ld a, [de]
    inc de
    ld [hli], a

    ; morceau bas-gauche
    ld a, b
    add 8
    ld [hli], a
    ld a, c
    ld [hli], a
    ld a, [de]
    inc de
    ld [hli], a
    ld a, [de]
    inc de
    ld [hli], a

    ; morceau bas-droite
    ld a, b
    add 8
    ld [hli], a
    ld a, c
    add 8
    ld [hli], a
    ld a, [de]
    inc de
    ld [hli], a
    ld a, [de]
    ld [hli], a
    and a                       ; retenue a 0
    ret

; ------------------------------------------------------------
; DessinerMorceaux : dessine un personnage qui n'a pas de poses (la voiture) par sa liste
; fixe de morceaux (TableMorceaux, fabriquee par tools/cartes.py).
;   Entree : A = numero de personnage (P_<NOM>), B = Y, C = X (coin haut-gauche, pixels d'ecran),
;            HL = place de la table fantome ou ecrire (4 octets par morceau).
;   Sortie : HL = place suivante. Modifie A, DE, HL, wDessinNb. B et C sont conserves.
;   L'appelant a verifie qu'il reste assez de places.
; ------------------------------------------------------------
DessinerMorceaux:
    add a
    ld e, a
    ld d, 0
    push hl                     ; la table fantome
    ld hl, TableMorceaux
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ld d, h
    ld e, l                     ; DE = liste de morceaux de ce personnage
    pop hl                      ; HL = table fantome
    ld a, [de]                  ; nombre de morceaux
    inc de
    and a
    ret z
    ld [wDessinNb], a
.morceau
    ld a, [de]                  ; decalage Y
    inc de
    add b
    add 16
    ld [hli], a
    ld a, [de]                  ; decalage X
    inc de
    add c
    add 8
    ld [hli], a
    ld a, [de]                  ; tuile
    inc de
    ld [hli], a
    ld a, [de]                  ; palette
    inc de
    ld [hli], a
    ld a, [wDessinNb]
    dec a
    ld [wDessinNb], a
    jr nz, .morceau
    ret

; ------------------------------------------------------------
; DessinerPersonnagesEcran : dessine, a partir de la place 4 de la table fantome, les
; personnages presents de l'ecran, dans l'ordre du fichier d'ecran (liste wPresents, faite par
; PoserPersonnages) : chacun avec son regard, sa pose immobile (image 0) ou ses morceaux fixes
; (la voiture). Puis vide toutes les places restantes. Appelee a chaque image (PreparerPersonnages)
; et a la fin de PoserPersonnages. Ne lit pas la ROM d'un ecran (donc pas de changement de banque).
; Modifie tout.
; ------------------------------------------------------------
DessinerPersonnagesEcran:
    ld hl, wOAM + 16
    ld a, LOW(wPresents)
    ld [wDessinEntree], a
    ld a, HIGH(wPresents)
    ld [wDessinEntree + 1], a
    ld a, [wNbPresents]
    and a
    jp z, .vider
    ld [wDessinReste], a
.perso
    push hl                     ; la place dans la table fantome
    ld a, [wDessinEntree]
    ld l, a
    ld a, [wDessinEntree + 1]
    ld h, a                     ; HL = l'entree de wPresents : code, colonne, ligne, regard, script
    ld a, [hli]
    ld [wDessinCode], a
    ld a, [hli]
    add a
    add a
    add a
    ld c, a                     ; X en pixels
    ld a, [hli]
    add a
    add a
    add a
    ld b, a                     ; Y en pixels
    ld a, [hl]
    ld d, a                     ; regard
    ld a, [wDessinEntree]
    add PRESENT_TAILLE
    ld [wDessinEntree], a
    jr nc, .suiteEntree
    ld hl, wDessinEntree + 1
    inc [hl]
.suiteEntree
    pop hl
    push hl                     ; applique les decalages de promenade / rebond (vie.asm)
    ld a, [wNbPresents]
    ld e, a
    ld a, [wDessinReste]
    ld l, a
    ld a, e
    sub l                       ; A = index dans wPresents (0..wNbPresents-1)
    ld e, a
    ld d, 0
    push de
    ld hl, wVieOffX
    add hl, de
    ld a, [hl]
    add c
    ld c, a                     ; X += wVieOffX[idx]
    ld hl, wVieOffY
    add hl, de
    ld a, [hl]
    add b
    ld hl, wVieBob
    add hl, de
    sub [hl]                    ; Y += wVieOffY[idx] - wVieBob[idx] (petit rebond de marche)
    ld b, a
    ld e, [hl]                  ; image 0 ou 1 (les persos a 1 image gardent l'image 0 avec le rebond)
    pop hl                      ; vide la pile (ancien DE)
    pop hl                      ; restaure la place wOAM
    ; restaure D = regard depuis wPresents (sauve dans wDessinEntree - PRESENT_TAILLE + 3)
    push hl
    ld a, [wDessinEntree]
    sub PRESENT_TAILLE - 3
    ld l, a
    ld a, [wDessinEntree + 1]
    sbc 0
    ld h, a
    ld d, [hl]
    pop hl
    ld a, [wDessinCode]
    call DessinerPerso
    jr nc, .varierTenue
    ld a, [wDessinCode]         ; pas de poses : ses morceaux fixes
    call DessinerMorceaux
    jr .suivant
.varierTenue
    ; Varie automatiquement la tenue des passants/eleves (P_HABITANT) : 4 couleurs differentes !
    ld a, [wDessinCode]
    cp P_HABITANT
    jr nz, .suivant
    ld a, [wEcranNum]
    ld c, a
    ld a, [wDessinReste]
    add c
    and 3
    ld e, a
    ld d, 0
    push hl
    ld hl, .palettesPassants
    add hl, de
    ld b, [hl]                  ; B = nouvelle palette de tenue (4=rouge, 5=vert/jaune, 1=bleu, 6=blanc/gris)
    pop hl
    push hl
    ; Morceau bas-gauche (HL - 8 + 3) et bas-droit (HL - 4 + 3)
    ld de, -5
    add hl, de
    ld a, [hl]
    and %11111000
    or b
    ld [hl], a
    ld de, 4
    add hl, de
    ld a, [hl]
    and %11111000
    or b
    ld [hl], a
    pop hl
    jr .suivant
.palettesPassants
    db 4, 5, 1, 6
.suivant
    ld a, [wDessinReste]
    dec a
    ld [wDessinReste], a
    jp nz, .perso
.vider                          ; le reste de la table : objets caches (Y = 0)
    ld a, l
    cp LOW(wOAMFin)             ; wOAM est pose sur une page : la fin tient dans le meme octet bas
    ret nc
    xor a
    ld [hli], a
    jr .vider

SECTION "VariablesPerso", WRAM0
wDessinPoses:   ds 2   ; table de poses du personnage en cours de dessin
wDessinNb:      ds 1   ; morceaux restant a ecrire (DessinerMorceaux)
wDessinEntree:  ds 2   ; entree de wPresents en cours
wDessinReste:   ds 1   ; personnages restant a dessiner
wDessinCode:    ds 1   ; numero du personnage en cours
