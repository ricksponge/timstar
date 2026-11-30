; ============================================================
;  Vie du monde : habitants vivants et mobiles, eau qui scintille,
;  papillons/feuilles au vent, poussiere de course, bulle « ! »
;  et micro-animations d'interaction (coeur / etoile).
;
;  - Toutes les variables vivent en WRAMX (0 octet pris en WRAM0).
;  - Toute la logique vit en ROMX (BANQUE_HEROS), appelee depuis
;    EtatExploration, EssayerParler_corps et DeplacerJoueur_corps.
;  - Seule la petite routine VieDessiner vit en ROM0 (appelee a la
;    fin de SignalImage, sans jamais changer de banque).
;  - Aucun effet ne modifie wPresents ni wCollision : les tests de
;    collision, de scripts et de chargement d'ecran restent intacts.
; ============================================================

DEF VIE_DELAI_ECRAN   EQU 15     ; 0,25 s apres chargement : la vie demarre tout de suite !
DEF VIE_PAS_MAX       EQU 12     ; rayon max de promenade d'un habitant (en pixels)
DEF VIE_TUILE_POUSS   EQU SYMBOLE_PICT_VOLUTE
DEF VIE_TUILE_COEUR   EQU SYMBOLE_COEUR
DEF VIE_TUILE_ETOILE  EQU SYMBOLE_PICT_ETOILE
DEF VIE_TUILE_BULLE   EQU $21    ; '!' dans la police (banque video 1)
DEF VIE_TUILE_AMB1    EQU SYMBOLE_PICT_CALME
DEF VIE_TUILE_AMB2    EQU SYMBOLE_PICT_ETOILE

; Attributs OAM : bit 3 = banque video 1 (police/symboles), bits 0-2 = palette perso
DEF VIE_ATTR_ROUGE    EQU %00001000 | 4   ; habit_rouge (coeur, !)
DEF VIE_ATTR_JAUNE    EQU %00001000 | 5   ; habit_vert_jaune (etoile, papillon 1)
DEF VIE_ATTR_BLANC    EQU %00001000 | 6   ; habit_blanc_gris (poussiere, papillon 2)

; Couleur 0 de l'accent eau / etang (4898E0 en RGB555 = $7269)
DEF VIE_EAU_LO        EQU $69
DEF VIE_EAU_HI        EQU $72

SECTION "VariablesVie", WRAMX
wVieEcran:        ds 1                ; dernier wEcranNum vu
wVieDelaiEcran:   ds 1                ; compte a rebours avant promenade/papillons
wVieTick:         ds 1                ; compteur global d'images en exploration

; Habitants vivants (un slot par entree de wPresents)
wVieOffX:         ds PRESENTS_MAX     ; decalage visuel X (-8..+8, signe)
wVieOffY:         ds PRESENTS_MAX     ; decalage visuel Y (-8..+8, signe)
wVieDir:          ds PRESENTS_MAX     ; direction de promenade (0..3) ou $FF = immobile
wViePas:          ds PRESENTS_MAX     ; pixels restant a marcher dans cette promenade
wVieTimer:        ds PRESENTS_MAX     ; images avant la prochaine petite action
wVieBob:          ds PRESENTS_MAX     ; 0 ou 1 : petit rebond de marche

; Eau qui scintille (palette 6, couleur 0) + Tele de Mamie Myriam (INT-14)
wVieEauActive:    ds 1                ; 1 = eau/piscine, 2 = tele Mamie Myriam
wVieEauPhase:     ds 1                ; 0 ou 1 : teinte normale ou reflet clair
wVieEauOrigLo:    ds 1                ; couleur d'origine (bas)
wVieEauOrigHi:    ds 1                ; couleur d'origine (haut)

; Poussiere sous les pieds quand on court avec B (ou etoiles dorees en recompense !)
wViePoussTimer:   ds 1                ; images restantes (0 = inactive)
wViePoussX:       ds 1                ; X OAM
wViePoussY:       ds 1                ; Y OAM
wViePoussEtoile:  ds 1                ; 1 = trainee d'etoiles dorees (recompense !)

; Micro-animation d'interaction (coeur ou etoile qui monte au-dessus d'un habitant)
wViePopTimer:     ds 1                ; images restantes (0 = inactive)
wViePopX:         ds 1                ; X OAM
wViePopY:         ds 1                ; Y OAM
wViePopTuile:     ds 1                ; tuile (coeur ou etoile)
wViePopAttr:      ds 1                ; attribut OAM

; Bulle « ! » de proximite au-dessus d'un habitant ou etincelle doree sur objet lisible
wVieBulleActif:   ds 1
wVieBulleX:       ds 1
wVieBulleY:       ds 1
wVieBulleTuile:   ds 1
wVieBulleAttr:    ds 1

; Deux particules d'ambiance (papillons / feuilles) sur les ecrans exterieurs
wVieAmb1X:        ds 1
wVieAmb1Y:        ds 1
wVieAmb2X:        ds 1
wVieAmb2Y:        ds 1

; Mode Skate / Velo (SELECT pour monter / descendre)
wVieSkate:        ds 1

; Ballon interactif qui roule et rebondit (cour du college MOU-07 & Parc BOURG-13)
wVieBalActif:     ds 1
wVieBalX:         ds 1
wVieBalY:         ds 1
wVieBalVX:        ds 1                ; vitesse X signee (-2..+2)
wVieBalVY:        ds 1                ; vitesse Y signee (-2..+2)
wVieBalFrein:     ds 1                ; compteur de ralentissement du ballon
wVieBalCombo:     ds 1                ; combo de tirs (5 tirs = etoile doree !)

; Travail interne de VieTour_corps
wVieIdx:          ds 1
wVieCol:          ds 1
wVieLigne:        ds 1
wVieCode:         ds 1
wVieDistX:        ds 1
wVieDistY:        ds 1

; ------------------------------------------------------------
;  En banque 0 : entrees lointaines et dessin OAM (zero changement de banque)
; ------------------------------------------------------------
SECTION "Vie", ROM0

EXPORT VieTour, VieDessiner, VieInit, ViePoussiere, VieInteractionPerso, VieDecouverte
EXPORT wVieOffX, wVieOffY, wVieBob, wVieSkate

entree_lointaine VieTour
entree_lointaine VieInit
entree_lointaine ViePoussiere
entree_lointaine VieDecouverte

; Helper ROM0 : trouve la premiere place libre dans wOAM (a partir de wOAM + 16).
; Sortie : retenue 0 = HL pointe sur la place libre ; retenue 1 = table pleine.
VieTrouverOAM:
    ld hl, wOAM + 16
.boucle
    ld a, [hl]
    and a
    ret z                       ; Y = 0 : libre (retenue 0)
    ld a, l
    add 4
    ld l, a
    cp LOW(wOAMFin)
    jr nz, .boucle
    scf                         ; plein
    ret

; VieDessiner : appelee a la fin de SignalImage (ROM0, sans changement de banque).
; Dessine dans les places libres de wOAM :
;   1. le pop d'interaction (coeur / etoile), visible aussi au debut d'un script ;
;   2. en exploration uniquement : poussiere de course, bulle « ! », papillons/feuilles.
VieDessiner:
    ldh a, [hEtat]
    cp ETAT_EXPLORATION
    jr z, .okEtat
    cp ETAT_SCRIPT
    ret nz
.okEtat
    ; --- 1. Pop d'interaction (coeur / etoile) ---
    ld a, [wViePopTimer]
    and a
    jr z, .apresPop
    dec a
    ld [wViePopTimer], a
    and 1
    jr nz, .popDessin
    ld a, [wViePopY]
    cp 17
    jr c, .popDessin
    dec a                       ; monte doucement de 1 pixel toutes les 2 images
    ld [wViePopY], a
.popDessin
    call VieTrouverOAM
    ret c
    ld a, [wViePopY]
    ld [hli], a
    ld a, [wViePopX]
    ld [hli], a
    ld a, [wViePopTuile]
    ld [hli], a
    ld a, [wViePopAttr]
    ld [hl], a
.apresPop
    ; Le reste ne se dessine qu'en exploration
    ldh a, [hEtat]
    and a                       ; ETAT_EXPLORATION == 0
    ret nz

    ; --- 2. Poussiere de course (ou trainee d'etoiles dorees en recompense !) ---
    ld a, [wViePoussTimer]
    and a
    jr z, .apresPouss
    dec a
    ld [wViePoussTimer], a
    call VieTrouverOAM
    ret c
    ld a, [wViePoussY]
    ld [hli], a
    ld a, [wViePoussX]
    ld [hli], a
    ld a, [wViePoussEtoile]
    and a
    jr nz, .poussEtoile
    ld a, VIE_TUILE_POUSS
    ld [hli], a
    ld a, VIE_ATTR_BLANC
    ld [hl], a
    jr .apresPouss
.poussEtoile
    ld a, VIE_TUILE_ETOILE
    ld [hli], a
    ld a, VIE_ATTR_JAUNE
    ld [hl], a
.apresPouss

    ; --- 2b. Planche de Skate sous les pieds de Timothee (SELECT) ---
    ld a, [wVieSkate]
    and a
    jr z, .apresSkate
    call VieTrouverOAM
    ret c
    ldh a, [hJoueurY]
    add 28                      ; juste sous les pieds (hJoueurY + 16 + 12)
    ld [hli], a
    ldh a, [hJoueurX]
    add 12                      ; centre sous Timothee
    ld [hli], a
    ld a, SYMBOLE_PICT_SEMELLE  ; petite planche/roues
    ld [hli], a
    ld a, VIE_ATTR_ROUGE
    ld [hl], a
.apresSkate

    ; --- 2c. Ballon interactif qui roule (cour du college & parc) ---
    ld a, [wVieBalActif]
    and a
    jr z, .apresBal
    call VieTrouverOAM
    ret c
    ld a, [wVieBalY]
    ld [hli], a
    ld a, [wVieBalX]
    ld [hli], a
    ld a, TUILE_DISQUE_PLEIN
    ld [hli], a
    ld a, VIE_ATTR_BLANC
    ld [hl], a
.apresBal

    ; --- 3. Bulle « ! » de proximite (si la fleche d'aide T89 n'est pas deja affichee) ---
    ld a, [wSignalActif]
    and a
    jr nz, .apresBulle
    ld a, [wVieBulleActif]
    and a
    jr z, .apresBulle
    call VieTrouverOAM
    ret c
    ld a, [wVieTick]
    srl a
    srl a
    srl a
    and 3
    cp 3
    jr nz, .bulleOff
    ld a, 1
.bulleOff
    ld c, a
    ld a, [wVieBulleY]
    sub c
    ld [hli], a
    ld a, [wVieBulleX]
    ld [hli], a
    ld a, [wVieBulleTuile]
    ld [hli], a
    ld a, [wVieBulleAttr]
    ld [hl], a
.apresBulle

    ; --- 4. Particules d'ambiance (exterieur, apres le delai initial) ---
    ld a, [wEcranZone]
    cp ZONE_BOURG
    ret nz
    ld a, [wVieDelaiEcran]
    and a
    ret nz
    call VieTrouverOAM
    ret c
    ld a, [wVieAmb1Y]
    ld [hli], a
    ld a, [wVieAmb1X]
    ld [hli], a
    ld a, VIE_TUILE_AMB1
    ld [hli], a
    ld a, VIE_ATTR_JAUNE
    ld [hl], a

    call VieTrouverOAM
    ret c
    ld a, [wVieAmb2Y]
    ld [hli], a
    ld a, [wVieAmb2X]
    ld [hli], a
    ld a, VIE_TUILE_AMB2
    ld [hli], a
    ld a, VIE_ATTR_BLANC
    ld [hl], a
    ret

; ------------------------------------------------------------
;  En banque BANQUE_HEROS : toute la logique de vie du monde
; ------------------------------------------------------------
SECTION "Vie_moteur", ROMX, BANK[BANQUE_HEROS]

; VieInit_corps : appelee une fois au demarrage (depuis SignalInit_corps).
VieInit_corps:
    ld a, $FF
    ld [wVieEcran], a
    xor a
    ld [wVieDelaiEcran], a
    ld [wVieTick], a
    ld [wVieEauActive], a
    ld [wVieEauPhase], a
    ld [wViePoussTimer], a
    ld [wViePopTimer], a
    ld [wVieBulleActif], a
    ld [wVieSkate], a
    ld [wVieBalActif], a
    ld [wTrPorteGarde], a
    call VieResetPersos
    ret

; Remet a zero les decalages et etats de tous les habitants.
VieResetPersos:
    xor a
    ld hl, wVieOffX
    ld b, PRESENTS_MAX
.rzX
    ld [hli], a
    dec b
    jr nz, .rzX
    ld hl, wVieOffY
    ld b, PRESENTS_MAX
.rzY
    ld [hli], a
    dec b
    jr nz, .rzY
    ld hl, wViePas
    ld b, PRESENTS_MAX
.rzPas
    ld [hli], a
    dec b
    jr nz, .rzPas
    ld hl, wVieBob
    ld b, PRESENTS_MAX
.rzBob
    ld [hli], a
    dec b
    jr nz, .rzBob
    ld a, $FF
    ld hl, wVieDir
    ld b, PRESENTS_MAX
.rzDir
    ld [hli], a
    dec b
    jr nz, .rzDir
    ; Timers decales courts pour que les habitants s'animent vite !
    ld hl, wVieTimer
    ld b, PRESENTS_MAX
    ld a, 12
.rzTim
    ld [hli], a
    add 19
    and $3F
    add 10
    dec b
    jr nz, .rzTim
    ret

; Appelee quand wEcranNum vient de changer.
VieResetEcran:
    ld a, [wEcranNum]
    ld [wVieEcran], a
    ld a, VIE_DELAI_ECRAN
    ld [wVieDelaiEcran], a
    xor a
    ld [wViePoussTimer], a
    ld [wVieBulleActif], a
    ld [wVieEauPhase], a
    ld [wVieBalCombo], a
    call LireCopierListe
    call VieResetPersos

    ; Detecte eau/piscine (BOURG-14, BOURG-15 ou accent eau) ou tele de Mamie Myriam (INT-14)
    xor a
    ld [wVieEauActive], a
    ld a, [wEcranNum]
    cp E_INT_14
    jr z, .modeTele
    cp E_BOURG_14
    jr z, .modeEau
    cp E_BOURG_15
    jr z, .modeEau
    ld a, [wPalDecor + 48]
    cp VIE_EAU_LO
    jr nz, .pasEau
    ld a, [wPalDecor + 49]
    cp VIE_EAU_HI
    jr nz, .pasEau
.modeEau
    ld a, [wPalDecor + 48]
    ld [wVieEauOrigLo], a
    ld a, [wPalDecor + 49]
    ld [wVieEauOrigHi], a
    ld a, 1
    ld [wVieEauActive], a
    jr .pasEau
.modeTele
    ; Couleur 2 de la palette 3 (murs/vitre = ecran tele, wPalDecor + 28..29)
    ld a, [wPalDecor + 28]
    ld [wVieEauOrigLo], a
    ld a, [wPalDecor + 29]
    ld [wVieEauOrigHi], a
    ld a, 2
    ld [wVieEauActive], a
.pasEau
    ; Positions initiales des deux particules d'ambiance (papillons / feuilles)
    ld a, 32
    ld [wVieAmb1X], a
    ld a, 46
    ld [wVieAmb1Y], a
    ld a, 128
    ld [wVieAmb2X], a
    ld a, 92
    ld [wVieAmb2Y], a

    ; Ballon interactif dans la cour du college (MOU-07) et au Parc (BOURG-13) !
    xor a
    ld [wVieBalActif], a
    ld [wVieBalVX], a
    ld [wVieBalVY], a
    ld [wVieBalFrein], a
    ld a, [wEcranNum]
    cp E_MOU_07
    jr z, .balCour
    cp E_BOURG_13
    jr nz, .pasBal
    ld a, 84
    ld [wVieBalX], a
    ld a, 92
    ld [wVieBalY], a
    ld a, 1
    ld [wVieBalActif], a
    ret
.balCour
    ld a, 76
    ld [wVieBalX], a
    ld a, 96
    ld [wVieBalY], a
    ld a, 1
    ld [wVieBalActif], a
.pasBal
    ret

; ------------------------------------------------------------
; VieTour_corps : appelee a chaque image de EtatExploration.
; Met a jour : detection d'ecran, eau qui scintille, habitants
; vivants/mobiles, bulle « ! » de proximite, papillons/feuilles.
; ------------------------------------------------------------
VieTour_corps:
    ld a, [wEcranNum]
    ld b, a
    ld a, [wVieEcran]
    cp b
    call nz, VieResetEcran

    ld hl, wVieTick
    inc [hl]

    ; --- 0. Touche SELECT : monter / descendre du Skate ! ---
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_SELECT, a
    jr z, .apresToggleSkate
    ld a, [wVieSkate]
    xor 1
    ld [wVieSkate], a
    ld a, BRUIT_MJBON
    call DemanderBruitage
    call ViePoussiere_corps
.apresToggleSkate

    ; --- 0b. Physique du ballon interactif (taper dedans + roule + rebondit !) ---
    call VieMajBallon

    ; --- 1. Eau/piscine qui scintille (toutes saisons) ou tele de Mamie Myriam ---
    ld a, [wVieEauActive]
    and a
    jr z, .apresEau
    cp 2
    jr z, .scintTele
    ld a, [wVieTick]
    and 31
    jr nz, .apresEau
    ld a, [wVieEauPhase]
    xor 1
    ld [wVieEauPhase], a
    jr z, .eauNormale
    ; Eclaircit legerement la couleur 0 de la palette 6 (reflet multi-saisons)
    ld a, $AB
    ld [wPalDecor + 48], a
    ld a, $76
    ld [wPalDecor + 49], a
    jr .eauEnvoyer
.eauNormale
    ld a, [wVieEauOrigLo]
    ld [wPalDecor + 48], a
    ld a, [wVieEauOrigHi]
    ld [wPalDecor + 49], a
    jr .eauEnvoyer
.scintTele
    ld a, [wVieTick]
    and 15
    jr nz, .apresEau
    ld a, [wVieEauPhase]
    xor 1
    ld [wVieEauPhase], a
    jr z, .teleNormale
    ld a, $FF                   ; petit flash lumineux d'ecran tele
    ld [wPalDecor + 28], a
    ld a, $7F
    ld [wPalDecor + 29], a
    jr .eauEnvoyer
.teleNormale
    ld a, [wVieEauOrigLo]
    ld [wPalDecor + 28], a
    ld a, [wVieEauOrigHi]
    ld [wPalDecor + 29], a
.eauEnvoyer
    call DemanderPalettes
.apresEau

    ; --- 2. Bulle « ! » de proximite (sur le premier habitant proche avec script non servi) ---
    call VieMajBulle

    ; --- 3. Delai initial apres changement d'ecran ---
    ld a, [wVieDelaiEcran]
    and a
    jr z, .vieActive
    dec a
    ld [wVieDelaiEcran], a
    ret

.vieActive
    ; --- 4. Particules d'ambiance en exterieur ---
    ld a, [wEcranZone]
    cp ZONE_BOURG
    jr nz, .apresAmb
    call VieMajAmbiance
.apresAmb

    ; --- 5. Habitants vivants (regards + petite promenade en exterieur) ---
    jp VieMajPersos

; Met a jour la bulle « ! » si Timothee est proche (< 32 px) d'un habitant avec script non servi.
VieMajBulle:
    xor a
    ld [wVieBulleActif], a
    ld a, [wNbPresents]
    and a
    jr z, .bulleObjets
    ld b, a                     ; B = nb restants
    xor a
    ld [wVieIdx], a
.boucle
    push bc
    ld a, [wVieIdx]
    ; Deja servi dans cet ecran ?
    ld e, a
    ld d, 0
    ld hl, wSignalFaitPerso
    add hl, de
    ld a, [hl]
    and a
    jr nz, .suivant
    ; Adresse dans wPresents
    ld a, [wVieIdx]
    call AdresseEntree          ; HL = [code, col, ligne, regard, scriptLo, scriptHi]
    push hl
    ld de, 4
    add hl, de
    ld a, [hli]
    or [hl]
    pop hl
    jr z, .suivant              ; pas de script
    ; Coordonnees du personnage en pixels (col*8, ligne*8)
    inc hl
    ld a, [hli]
    add a
    add a
    add a
    ld c, a                     ; C = persoX
    ld a, [hl]
    add a
    add a
    add a
    ld b, a                     ; B = persoY
    ; Distance X avec le joueur
    ldh a, [hJoueurX]
    sub c
    jr nc, .dxPos
    cpl
    inc a
.dxPos
    cp 30
    jr nc, .suivant
    ; Distance Y avec le joueur
    ldh a, [hJoueurY]
    sub b
    jr nc, .dyPos
    cpl
    inc a
.dyPos
    cp 30
    jr nc, .suivant
    ; Proche ! On place la bulle juste au-dessus de la tete
    ld a, c
    add 12                      ; centre X OAM (col*8 + 8 + 4)
    ld [wVieBulleX], a
    ld a, b
    add 8                       ; au-dessus de la tete (ligne*8 + 16 - 8)
    cp 19
    jr nc, .yOk
    ld a, 19
.yOk
    ld [wVieBulleY], a
    ld a, VIE_TUILE_BULLE
    ld [wVieBulleTuile], a
    ld a, VIE_ATTR_ROUGE
    ld [wVieBulleAttr], a
    ld a, 1
    ld [wVieBulleActif], a
    pop bc
    ret
.suivant
    pop bc
    ld hl, wVieIdx
    inc [hl]
    dec b
    jr nz, .boucle
.bulleObjets
    ; Aucun PNJ proche : on scanne les objets lisibles (mode=a) non encore lus !
    ld hl, wLireListe
    ld b, 4                         ; LIRE_MAX = 4
    xor a
    ld [wVieIdx], a
.boucleObj
    push bc
    ld a, [hl]                      ; col ($FF = fin de liste)
    cp $FF
    jp z, .finObj
    push hl
    ; Deja lu sur cet ecran ? (bit wVieIdx de wSignalDecl[wEcranNum])
    ld a, [wEcranNum]
    ld e, a
    ld d, 0
    ld hl, wSignalDecl
    add hl, de
    ld c, [hl]                      ; C = masque des declencheurs deja lus
    ld a, [wVieIdx]
    inc a
    ld b, a
    ld a, 1
.decMask
    dec b
    jr z, .maskOk
    add a
    jr .decMask
.maskOk
    and c
    pop hl
    jr nz, .suivObj
    ; Verifier mode == 1 (MODE_A)
    push hl
    ld de, 4
    add hl, de
    ld a, [hl]
    pop hl
    cp 1
    jr nz, .suivObj
    ; Coordonnees pixels : col*8, ligne*8
    ld a, [hl]
    add a
    add a
    add a
    ld c, a                         ; C = objX
    push hl
    inc hl
    ld a, [hl]
    pop hl
    add a
    add a
    add a
    ld b, a                         ; B = objY
    ; Distance max : 64 px dans INT-10 (didacticiel bureau visible au reveil !), 36 px ailleurs
    ld a, [wEcranNum]
    cp E_INT_10
    ld a, 36
    jr nz, .seuilOk
    ld a, 64
.seuilOk
    ld d, a
    ldh a, [hJoueurX]
    sub c
    jr nc, .odxPos
    cpl
    inc a
.odxPos
    cp d
    jr nc, .suivObj
    ldh a, [hJoueurY]
    sub b
    jr nc, .odyPos
    cpl
    inc a
.odyPos
    cp d
    jr nc, .suivObj
    ; Objet proche ! Etincelle doree juste au-dessus
    ld a, c
    add 12
    ld [wVieBulleX], a
    ld a, b
    add 12
    cp 19
    jr nc, .oyOk
    ld a, 19
.oyOk
    ld [wVieBulleY], a
    ld a, VIE_TUILE_ETOILE
    ld [wVieBulleTuile], a
    ld a, VIE_ATTR_JAUNE
    ld [wVieBulleAttr], a
    ld a, 1
    ld [wVieBulleActif], a
    pop bc
    ret
.suivObj
    ld de, 8
    add hl, de
    pop bc
    ld a, [wVieIdx]
    inc a
    ld [wVieIdx], a
    dec b
    jp nz, .boucleObj
    ret
.finObj
    pop bc
    ret

; Fait flotter 2 petites particules (papillons / feuilles) en douceur a travers l'ecran.
VieMajAmbiance:
    ld a, [wVieTick]
    and 3                       ; 1 deplacement toutes les 4 images (doux)
    ret nz
    ; Particule 1 : derive vers la droite avec onde verticale
    ld a, [wVieAmb1X]
    inc a
    cp 168
    jr c, .a1xOk
    ld a, 8
.a1xOk
    ld [wVieAmb1X], a
    ld a, [wVieTick]
    and 32
    ld a, [wVieAmb1Y]
    jr z, .a1monte
    inc a
    jr .a1yStore
.a1monte
    dec a
.a1yStore
    cp 24
    jr nc, .a1yMin
    ld a, 24
.a1yMin
    cp 136
    jr c, .a1yOk
    ld a, 136
.a1yOk
    ld [wVieAmb1Y], a

    ; Particule 2 : derive vers la gauche avec onde inverse
    ld a, [wVieAmb2X]
    dec a
    cp 8
    jr nc, .a2xOk
    ld a, 166
.a2xOk
    ld [wVieAmb2X], a
    ld a, [wVieTick]
    and 16
    ld a, [wVieAmb2Y]
    jr nz, .a2desc
    dec a
    jr .a2yStore
.a2desc
    inc a
.a2yStore
    cp 28
    jr nc, .a2yMin
    ld a, 28
.a2yMin
    cp 140
    jr c, .a2yOk
    ld a, 140
.a2yOk
    ld [wVieAmb2Y], a
    ret

; Anime les habitants : regards vivants + petite promenade tranquille en exterieur.
VieMajPersos:
    ld a, [wNbPresents]
    and a
    ret z
    ld b, a
    xor a
    ld [wVieIdx], a
.boucle
    push bc
    ld a, [wVieIdx]
    call AdresseEntree          ; HL = [code, col, ligne, regard, ...]
    ld a, [hli]
    ld [wVieCode], a
    ld a, [hli]
    ld [wVieCol], a
    ld a, [hl]
    ld [wVieLigne], a

    ; Verifie si ce personnage a des poses (ignore voiture, doudou, etoile)
    ld a, [wVieCode]
    cp P_STEPHANE
    jr nz, .pasStephane
    ; Tonton Stephane flotte doucement sur l'eau de sa piscine !
    ld a, [wVieTick]
    and 32
    ld c, 0
    jr z, .stephBob
    ld c, 1
.stephBob
    ld a, [wVieIdx]
    ld e, a
    ld d, 0
    ld hl, wVieBob
    add hl, de
    ld [hl], c
    jp .suivant
.pasStephane
    add a
    add a
    ld e, a
    ld d, 0
    ld hl, TablePoses + 2
    add hl, de
    ld a, [hl]                  ; nombre d'images
    and a
    jp z, .suivant

    ; Est-il en train de marcher (wViePas[idx] > 0) ?
    ld a, [wVieIdx]
    ld e, a
    ld d, 0
    ld hl, wViePas
    add hl, de
    ld a, [hl]
    and a
    jr z, .aLArret

    ; --- En marche : 1 pixel toutes les 2 images ---
    ld a, [wVieTick]
    and 1
    jp nz, .suivant
    dec [hl]                    ; un pixel de moins a faire
    ; Petit rebond de marche (alterne 0 / 1 tous les 4 pixels)
    ld a, [hl]
    and 4
    ld c, 0
    jr z, .bobZero
    ld c, 1
.bobZero
    ld hl, wVieBob
    add hl, de
    ld [hl], c
    ; Applique le pas selon wVieDir[idx]
    ld hl, wVieDir
    add hl, de
    ld a, [hl]
    cp DIR_DROITE
    jr z, .pasDroite
    cp DIR_GAUCHE
    jr z, .pasGauche
    cp DIR_BAS
    jr z, .pasBas
    ; DIR_HAUT
    ld hl, wVieOffY
    add hl, de
    dec [hl]
    jr .finPas
.pasBas
    ld hl, wVieOffY
    add hl, de
    inc [hl]
    jr .finPas
.pasDroite
    ld hl, wVieOffX
    add hl, de
    inc [hl]
    jr .finPas
.pasGauche
    ld hl, wVieOffX
    add hl, de
    dec [hl]
.finPas
    ; Si wViePas vient d'arriver a 0, stoppe le rebond
    ld hl, wViePas
    add hl, de
    ld a, [hl]
    and a
    jp nz, .suivant
    ld hl, wVieBob
    add hl, de
    ld [hl], 0
    jp .suivant

.aLArret
    ; Decremente le timer de cet habitant
    ld hl, wVieTimer
    add hl, de
    ld a, [hl]
    and a
    jr z, .agir
    dec [hl]
    jp .suivant

.agir
    ; Recharge le timer (entre 35 et 98 images, ~0,6 a 1,6 s : bien vivant !)
    ld a, [wVieTick]
    add e
    add e
    and $3F
    add 35
    ld [hl], a

    ; Si le joueur est tres proche (< 28 px), l'habitant se tourne vers lui !
    ld a, [wVieCol]
    add a
    add a
    add a
    ld c, a
    ldh a, [hJoueurX]
    sub c
    jr nc, .pDx
    cpl
    inc a
.pDx
    cp 28
    jr nc, .pasProche
    ld a, [wVieLigne]
    add a
    add a
    add a
    ld c, a
    ldh a, [hJoueurY]
    sub c
    jr nc, .pDy
    cpl
    inc a
.pDy
    cp 28
    jr nc, .pasProche
    ; Tourner vers le joueur
    ld a, [wVieIdx]
    call AdresseEntree
    call RegardVersJoueur_corps
    ld b, a
    ld a, [wVieIdx]
    call FixerRegard
    jp .suivant

.pasProche
    ; S'il est decale de sa position d'origine, il y revient !
    ld hl, wVieOffX
    add hl, de
    ld a, [hl]
    and a
    jr z, .verifOffY
    bit 7, a
    jr nz, .retourDroite
    ld b, DIR_GAUCHE
    jr .lancerPas
.retourDroite
    ld b, DIR_DROITE
    jr .lancerPas
.verifOffY
    ld hl, wVieOffY
    add hl, de
    ld a, [hl]
    and a
    jr z, .choisirNouveauPas
    bit 7, a
    jr nz, .retourBas
    ld b, DIR_HAUT
    jr .lancerPas
.retourBas
    ld b, DIR_BAS
    jr .lancerPas

.choisirNouveauPas
    ; Une fois sur deux, il fait un petit pas (8 px) si la case voisine est libre
    ld a, [wVieTick]
    xor e
    bit 0, a
    jr z, .justeRegard
    ; Choisit une direction pseudo-aleatoire (0..3)
    ld a, [wVieTick]
    srl a
    add e
    and 3
    ld b, a
    ; Verifie que la case voisine dans cette direction est libre dans wCollision
    call VieCaseVoisineLibre
    jr c, .justeRegard

.lancerPas
    ; B = direction choisie : on tourne l'habitant et on lance 8 pixels de marche
    ld a, [wVieIdx]
    ld e, a
    ld d, 0
    ld hl, wVieDir
    add hl, de
    ld [hl], b
    ld hl, wViePas
    add hl, de
    ld [hl], VIE_PAS_MAX
    ld a, [wVieIdx]
    call FixerRegard
    jr .suivant

.justeRegard
    ; Change doucement de regard (gauche / bas / droite)
    ld a, [wVieTick]
    add e
    and 3
    cp DIR_HAUT
    jr nz, .regOk
    ld a, DIR_BAS               ; prefere regarder vers le bas/cotes plutot que tourner le dos
.regOk
    ld b, a
    ld a, [wVieIdx]
    call FixerRegard

.suivant
    pop bc
    ld hl, wVieIdx
    inc [hl]
    dec b
    jp nz, .boucle
    ret

; Verifie si la case voisine de (wVieCol, wVieLigne) dans la direction B est libre (TYPE_LIBRE).
; Sortie : retenue 0 = libre et dans l'ecran ; retenue 1 = bloque.
VieCaseVoisineLibre:
    ld a, [wVieCol]
    ld c, a
    ld a, [wVieLigne]
    ld l, a
    ld a, b
    cp DIR_DROITE
    jr z, .vDroite
    cp DIR_GAUCHE
    jr z, .vGauche
    cp DIR_BAS
    jr z, .vBas
    ; DIR_HAUT
    ld a, l
    cp 2
    jr c, .bloque
    dec l
    jr .tester
.vBas
    ld a, l
    cp ECRAN_HAUTEUR - 3
    jr nc, .bloque
    inc l
    inc l                       ; les pieds sont sur ligne+1 -> on sonde ligne+2
    jr .tester
.vGauche
    ld a, c
    cp 2
    jr c, .bloque
    dec c
    jr .tester
.vDroite
    ld a, c
    cp ECRAN_LARGEUR - 3
    jr nc, .bloque
    inc c
    inc c                       ; largeur 2 cases -> on sonde col+2
.tester
    push bc
    ld b, c                     ; B = col
    ld c, l                     ; C = ligne
    call AdresseCollision       ; HL = case dans wCollision
    ld a, [hl]
    pop bc
    and a                       ; TYPE_LIBRE == 0 uniquement (jamais porte, eau ou solide)
    jr nz, .bloque
    and a                       ; retenue 0 : libre
    ret
.bloque
    scf
    ret

; ------------------------------------------------------------
; ViePoussiere_corps : appelee depuis DeplacerJoueur_corps quand
; Timothee court (B tenu) et avance. Pose un nuage derriere ses pieds
; (ou une etoile doree s'il a fini le jeu ou les 3 coups de main bonus !).
; ------------------------------------------------------------
ViePoussiere_corps:
    ld a, [wViePoussTimer]
    and a
    ret nz                      ; une poussiere deja en cours
    ldh a, [hJoueurX]
    add 12                      ; centre X OAM (hJoueurX + 8 + 4)
    ld [wViePoussX], a
    ldh a, [hJoueurY]
    add 24                      ; niveau des pieds OAM (hJoueurY + 16 + 8)
    ld [wViePoussY], a
    xor a
    ld [wViePoussEtoile], a
    ld a, DR_ELEVE_AVENTURE_FINIE
    call TesterOctet
    jr nz, .enEtoile
    ld a, DR_BONUS_QUETES_DETAIL0
    call TesterOctet
    jr z, .enPouss
    ld a, DR_BONUS_QUETES_DETAIL2
    call TesterOctet
    jr z, .enPouss
    ld a, DR_BONUS_CARTE_RENDUE
    call TesterOctet
    jr z, .enPouss
.enEtoile
    ld a, 1
    ld [wViePoussEtoile], a
.enPouss
    ld a, 12
    ld [wViePoussTimer], a
    ret

; ------------------------------------------------------------
; VieDecouverte_corps : appelee quand un point de decouverte (ou un bonus)
; est valide pour la 1re fois ! Pop d'etoile doree + tintement doux.
; ------------------------------------------------------------
VieDecouverte_corps:
    ld a, BRUIT_OBJET
    call DemanderBruitage
    ldh a, [hJoueurX]
    add 12
    ld [wViePopX], a
    ldh a, [hJoueurY]
    add 8
    cp 19
    jr nc, .dyOk
    ld a, 19
.dyOk
    ld [wViePopY], a
    ld a, VIE_TUILE_ETOILE
    ld [wViePopTuile], a
    ld a, VIE_ATTR_JAUNE
    ld [wViePopAttr], a
    ld a, 28
    ld [wViePopTimer], a
    ret

; ------------------------------------------------------------
; VieMajBallon : physique du ballon dans la cour du college (MOU-07) et au parc (BOURG-13).
; Si Timothee touche le ballon (< 14 px), il tape dedans dans sa direction !
; Le ballon roule, rebondit sur les bords et ralentit doucement.
; ------------------------------------------------------------
VieMajBallon:
    ld a, [wVieBalActif]
    and a
    ret z
    ; 1. Collision avec Timothee (pieds = hJoueurX+12, hJoueurY+24 en coords OAM)
    ldh a, [hJoueurX]
    add 12
    ld c, a
    ld a, [wVieBalX]
    sub c
    jr nc, .bdxPos
    cpl
    inc a
.bdxPos
    cp 12
    jr nc, .bougerBal
    ldh a, [hJoueurY]
    add 22
    ld c, a
    ld a, [wVieBalY]
    sub c
    jr nc, .bdyPos
    cpl
    inc a
.bdyPos
    cp 12
    jr nc, .bougerBal
    ; Contact ! Timothee tape dans le ballon selon hDirection !
    ld a, [wVieBalFrein]
    cp 20
    jr nc, .bougerBal           ; evite le double bruitage dans la meme demi-seconde
    ld a, BRUIT_MJBON
    call DemanderBruitage
    ; Combo de 5 tirs au ballon = pop d'etoile doree !
    ld hl, wVieBalCombo
    inc [hl]
    ld a, [hl]
    cp 5
    jr c, .pasComboBal
    xor a
    ld [hl], a
    call VieDecouverte_corps
.pasComboBal
    ld a, 28
    ld [wVieBalFrein], a
    xor a
    ld [wVieBalVX], a
    ld [wVieBalVY], a
    ldh a, [hDirection]
    cp DIR_DROITE
    jr z, .tirD
    cp DIR_GAUCHE
    jr z, .tirG
    cp DIR_HAUT
    jr z, .tirH
    ; DIR_BAS
    ld a, 2
    ld [wVieBalVY], a
    jr .bougerBal
.tirH
    ld a, -2
    ld [wVieBalVY], a
    jr .bougerBal
.tirD
    ld a, 2
    ld [wVieBalVX], a
    jr .bougerBal
.tirG
    ld a, -2
    ld [wVieBalVX], a
.bougerBal
    ld a, [wVieBalFrein]
    and a
    ret z
    dec a
    ld [wVieBalFrein], a
    jr nz, .avancerBal
    xor a
    ld [wVieBalVX], a
    ld [wVieBalVY], a
    ret
.avancerBal
    ; Deplacement X + rebond sur les bords (16..152)
    ld a, [wVieBalVX]
    ld b, a
    ld a, [wVieBalX]
    add b
    cp 18
    jr c, .rebX
    cp 152
    jr nc, .rebX
    ld [wVieBalX], a
    jr .avancerBalY
.rebX
    ld a, b
    cpl
    inc a
    ld [wVieBalVX], a
.avancerBalY
    ; Deplacement Y + rebond sur les bords (48..136)
    ld a, [wVieBalVY]
    ld b, a
    ld a, [wVieBalY]
    add b
    cp 52
    jr c, .rebY
    cp 136
    jr nc, .rebY
    ld [wVieBalY], a
    ret
.rebY
    ld a, b
    cpl
    inc a
    ld [wVieBalVY], a
    ret

; ------------------------------------------------------------
; VieInteractionPerso : appelee depuis EssayerParler_corps (meme banque
; BANQUE_HEROS) juste quand on parle a un habitant.
; Entree : A = place dans wPresents (wScriptIdx). Conserve A.
; ------------------------------------------------------------
VieInteractionPerso:
    push af
    call AdresseEntree          ; HL = [code, col, ligne, ...]
    ld a, [hli]
    ld c, a                     ; C = code P_...
    ld a, [hli]
    add a
    add a
    add a
    add 12                      ; centre X OAM
    ld [wViePopX], a
    ld a, [hl]
    add a
    add a
    add a
    add 8                       ; au-dessus de la tete OAM
    cp 19
    jr nc, .yBon
    ld a, 19
.yBon
    ld [wViePopY], a
    ; Coeur rouge pour toute la famille & Rouxy, etoile jaune pour les autres !
    ld a, c
    cp P_ROUXY
    jr z, .coeur
    cp P_CROISE_ROUXY
    jr z, .coeur
    cp P_EDUCATRICE
    jr z, .coeur
    cp P_CROISE_EDUCATRICE
    jr z, .coeur
    cp P_GENDARME
    jr z, .coeur
    cp P_CROISE_GENDARME
    jr z, .coeur
    cp P_JACQUES
    jr z, .coeur
    cp P_MATHIEU
    jr z, .coeur
    cp P_VIRGINIE
    jr z, .coeur
    cp P_STEPHANE
    jr z, .coeur
    cp P_MYRIAM
    jr z, .coeur
    cp P_PIERRE
    jr z, .coeur
    cp P_CLAUDINE
    jr z, .coeur
    cp P_LEA
    jr z, .coeur
    cp P_LOUANE
    jr z, .coeur
    cp P_AGATHE
    jr z, .coeur
    cp P_JEANCLAUDE
    jr z, .coeur
    cp P_CELINE
    jr z, .coeur
    ld a, VIE_TUILE_ETOILE
    ld [wViePopTuile], a
    ld a, VIE_ATTR_JAUNE
    ld [wViePopAttr], a
    jr .lancerPop
.coeur
    ld a, VIE_TUILE_COEUR
    ld [wViePopTuile], a
    ld a, VIE_ATTR_ROUGE
    ld [wViePopAttr], a
.lancerPop
    ld a, 24                    ; ~0,4 s
    ld [wViePopTimer], a
    pop af
    ret
