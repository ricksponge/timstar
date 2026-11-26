; ============================================================
;  Ecran titre TIMSTAR (ticket T32) et mise en route de l'accueil
;  Chantier C (accueil), banque BANQUE_ACCUEIL.
;
;  Le jeu commence ici : Demarrage charge l'ecran de jeu, puis EtatDeDepart rend ETAT_TITRE.
;  L'ecran titre montre le lettrage TIMSTAR, la mention de fiction et « Appuie sur Start ».
;  Start ou A font un fondu vers le blanc et passent a ETAT_CHOIX (ecran « Qui veux-tu etre ? », T33).
;  T80 : l'ecran de choix n'est plus montre (un seul personnage jouable) : ETAT_CHOIX lance tout de suite la partie de
;  Timothee (voir choix.asm, wChMontrer). Le contrat ci-dessous dit ce que l'etat suivant recoit : il n'a pas change.
;
;  CONTRAT (ce dont T33 a besoin)
;    - Entree : hEtat = ETAT_TITRE, au demarrage seulement. Aucune boite, aucun carnet ouvert.
;    - Sortie : hEtat = ETAT_CHOIX, ecran ALLUME et TOUT BLANC (fondu fini), decor seul
;      (rLCDC = %10010001 : pas de personnages, pas de fenetre). Les palettes de decor et de
;      personnages sont blanches ; wPalSauve garde les couleurs du titre (elles ne servent plus).
;    - L'ecran titre DETRUIT la carte de fond et les tuiles de decor de l'ecran d'exploration :
;      l'ecran qui suit redessine tout (modele fin_mission.asm, phase FM_CHARGE).
;      Il ne touche PAS aux tuiles de la police (banque video 1, tuiles 0 a POLICE_NB_TUILES - 1) :
;      ses propres tuiles sont rangees JUSTE APRES, a partir de TI_TUILE0.
;    - Touches : Start et A, rien d'autre. B ne fait rien.
;
;  L'ECRAN (20 x 18 cases ; ecran eteint pendant qu'on le dessine) :
;    rangee 0 et 17, colonnes 0 et 19 : le cadre de la boite de dialogue, tout autour
;    rangees 2 a 4   : le lettrage TIMSTAR, 7 lettres de 2 cases de large et 3 de haut (16 x 24 pixels)
;                      dessinees a la main dans ce fichier (Tuiles_Titre) : ce n'est PAS la police des dialogues.
;                      La source lisible est donnees/interface/titre/lettrage.txt (tools/tests/test_titre.py compare les deux).
;    rangee 8        : « Appuie sur Start », qui clignote
;    rangees 12 a 15 : la mention de fiction (donnees/interface/titre/textes.txt)
;  Les textes sont ecrits avec les tuiles de la police (banque video 1), comme l'ecran de fin de mission.
;
;  Les phases (wTitrePhase), dans cet ordre :
;    TI_DEBUT    quelques images avant d'allumer (le demarrage finit de se poser)
;    TI_CHARGE   ecran eteint : on charge les tuiles du lettrage, on dessine, on rallume
;    TI_ATTENTE  on attend Start ou A (l'invite clignote)
;    TI_SORTIE   fondu vers le blanc, puis ETAT_CHOIX
; ============================================================

DEF TI_DEBUT   EQU 0
DEF TI_CHARGE  EQU 1
DEF TI_ATTENTE EQU 2
DEF TI_SORTIE  EQU 3

; le rythme (en images : 60 par seconde)
DEF TI_DELAI_DEBUT EQU 8        ; images avant que l'ecran titre n'apparaisse
DEF TI_CLIGNOTE    EQU 28       ; images entre deux changements de l'invite

; la place de chaque chose a l'ecran (rangees et colonnes de la carte)
DEF TI_RANGEE_LOGO    EQU 2     ; 2, 3 et 4
DEF TI_COL_LOGO       EQU 3     ; 7 lettres de 2 cases = 14 cases, centrees sur 20
DEF TI_RANGEE_INVITE  EQU 8
DEF TI_RANGEE_MENTION EQU 12    ; 12, 13, 14 et 15

; les palettes de decor de cet ecran (l'ecran qui suit refait les siennes)
DEF TI_PAL_LOGO    EQU 0
DEF TI_PAL_INVITE  EQU 1
DEF TI_PAL_MENTION EQU 2
DEF TI_PAL_CADRE   EQU 3        ; le cadre et le fond vide
DEF TI_ATTR_LOGO    EQU %00001000 | TI_PAL_LOGO      ; (bit 3 : tuile de la banque video 1)
DEF TI_ATTR_INVITE  EQU %00001000 | TI_PAL_INVITE
DEF TI_ATTR_MENTION EQU %00001000 | TI_PAL_MENTION
DEF TI_ATTR_CADRE   EQU %00001000 | TI_PAL_CADRE

; Les tuiles du lettrage sont rangees JUSTE APRES la police, dans la banque video 1 : la police ne bouge pas.
DEF TI_TUILE0     EQU POLICE_NB_TUILES
DEF TI_NB_LETTRES EQU 6         ; T, I, M, S, A, R (le T sert deux fois)
DEF TI_NB_TUILES  EQU TI_NB_LETTRES * 6
ASSERT TI_TUILE0 + TI_NB_TUILES <= 256, "le lettrage du titre deborde de la banque video 1"

SECTION "VariablesTitre", WRAM0
wTitrePhase:    ds 1    ; TI_...
wTitreAttente:  ds 1    ; images a attendre avant la suite
wTitreClignote: ds 1    ; images avant le prochain changement de l'invite
wTitreVisible:  ds 1    ; 1 = l'invite est visible

SECTION "Titre_banque0", ROM0

EXPORT EtatTitre, InitAccueil, EtatDeDepart, wTitrePhase

; ------------------------------------------------------------
; EtatTitre : l'etat « ecran titre » (un tour par image). Le code est en banque BANQUE_ACCUEIL.
; ------------------------------------------------------------
EtatTitre:
    ldh a, [hBanque]
    push af
    ld a, BANK(TitreTour)
    call ChangerBanque
    call TitreTour
    pop af
    jp ChangerBanque

; ------------------------------------------------------------
; InitAccueil : au demarrage (ecran eteint, interruptions coupees). Met a zero les variables du chantier.
; Modifie AF.
; ------------------------------------------------------------
InitAccueil:
    xor a                       ; TI_DEBUT
    ASSERT TI_DEBUT == 0
    ld [wTitrePhase], a
    ld [wTitreClignote], a
    ld [wTitreVisible], a
    ld a, TI_DELAI_DEBUT
    ld [wTitreAttente], a
    jp InitChoix                ; T33 : l'ecran de choix (choix.asm) repart lui aussi de son debut

; ------------------------------------------------------------
; EtatDeDepart : l'etat ou le jeu commence. Depuis T32 : l'ecran titre.
; Entree : aucune (une fois, a la fin de Demarrage). Sortie : A = l'etat. Modifie AF.
; ------------------------------------------------------------
EtatDeDepart:
    ld a, ETAT_TITRE
    ret

; ============================================================
;  Banque BANQUE_ACCUEIL : le code, le lettrage et les textes de l'ecran titre
; ============================================================
SECTION "Titre_accueil", ROMX, BANK[BANQUE_ACCUEIL]

; ------------------------------------------------------------
; TitreVoile (FIX-BOOT) : a la fin de Demarrage, ECRAN ETEINT. Si l'etat est le titre, met les 8 palettes de decor
; et les 8 de personnages de la CONSOLE au blanc (les copies de travail wPalDecor / wPalPersos ne changent pas).
; Le titre pose ses couleurs quand il se dessine (TiCharger). Un test qui saute le titre (outils.py, laisser_demarrer)
; demande l'envoi des copies de travail (hPalettes). Modifie AF, BC.
; ------------------------------------------------------------
TitreVoile:
    ldh a, [hEtat]
    cp ETAT_TITRE
    ret nz
    ld a, $80
    ldh [rBCPS], a
    ldh [rOCPS], a
    ld b, 64
    ld a, $FF
.blanc
    ldh [rBCPD], a
    ldh [rOCPD], a
    dec b
    jr nz, .blanc
    ret

; ------------------------------------------------------------
; TitreTour : un tour d'ecran titre. Modifie tout.
; ------------------------------------------------------------
TitreTour:
    ld a, [wTitreAttente]
    and a
    jr z, .agir
    dec a
    ld [wTitreAttente], a
    ret
.agir
    ld a, [wTitrePhase]
    cp TI_DEBUT
    jr z, TiCommencer
    cp TI_CHARGE
    jp z, TiCharger
    cp TI_ATTENTE
    jp z, TiAttendre
    jp TiSortir

; TI_DEBUT fini : on passe au dessin.
TiCommencer:
    ld a, MUS_TITRE             ; INTRO-MUSIQUE : le theme du titre (il boucle) ; il s'arrete a la sortie du titre (TiSortir)
    call LancerMusique
    ld a, TI_CHARGE
    ld [wTitrePhase], a
    ret

; ------------------------------------------------------------
; TI_ATTENTE : Start ou A s'en vont ; sinon l'invite clignote.
; ------------------------------------------------------------
TiAttendre:
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_START, a
    jr nz, TiPartir
    bit TOUCHE_A, a
    jr nz, TiPartir
    ld a, [wTitreClignote]
    dec a
    ld [wTitreClignote], a
    ret nz
    ld a, TI_CLIGNOTE
    ld [wTitreClignote], a
    ld a, [wTitreVisible]
    xor 1
    ld [wTitreVisible], a
    ld hl, TiPaletteCachee
    jr z, .poser
    ld hl, TiPaletteInvite
.poser
    ld a, TI_PAL_INVITE
    call TiPoserPalette
    jp DemanderPalettes

; Start ou A : l'invite redevient visible, puis le fondu vers le blanc commence.
TiPartir:
    ld hl, TiPaletteInvite
    ld a, TI_PAL_INVITE
    call TiPoserPalette
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier                 ; les couleurs d'arrivee du fondu
    xor a
    ld [wTrNiveau], a
    ld [wTitreAttente], a
    ld a, TI_SORTIE
    ld [wTitrePhase], a
    ret

; ------------------------------------------------------------
; TI_SORTIE : fondu vers le blanc (comme transition.asm) ; a la fin, l'ecran de choix prend la main.
; ------------------------------------------------------------
TiSortir:
    ld a, [wTrNiveau]
    cp TR_NIVEAUX
    jr z, .fini
    inc a
    ld [wTrNiveau], a
    call FondrePalettes
    call DemanderPalettes
    ld a, TR_PAUSE
    ld [wTitreAttente], a
    ret
.fini
    ld a, MUS_ARRET             ; INTRO-MUSIQUE : plus de musique apres le titre (l'intro lance la sienne, la fin aussi)
    call LancerMusique
    ld a, ETAT_CHOIX
    ldh [hEtat], a
    ret

; ------------------------------------------------------------
; TI_CHARGE : on eteint l'ecran, on charge le lettrage, on dessine, on rallume (decor seul).
; ------------------------------------------------------------
TiCharger:
    call FermerBoite            ; par surete : la fenetre reste eteinte pendant tout l'ecran titre
    di
.attendre
    ldh a, [rLY]
    cp 144
    jr c, .attendre             ; on n'eteint l'ecran que pendant la fin d'image
    xor a
    ldh [rLCDC], a
    ldh [hFileLec], a           ; plus rien ne passe par la file ni par les demandes de palettes
    ldh [hFileEcr], a
    ldh [hPalettes], a
    ; le lettrage, juste apres la police, en banque video 1 (meme banque de ROM : copie simple)
    ld a, 1
    ldh [rVBK], a
    ld hl, Tuiles_Titre
    ld de, $8000 + 16 * TI_TUILE0
    ld bc, Tuiles_TitreFin - Tuiles_Titre
    call Copier
    xor a
    ldh [rVBK], a
    ; les palettes de l'ecran titre
    ld hl, TiPalettes
    ld de, wPalDecor
    ld bc, 64
    call Copier
    call TiFond
    call TiLogo
    call TiTextes
    call EnvoyerPalettes
    xor a
    ldh [rIF], a
    ld a, %10010001             ; decor seul : ni personnages ni fenetre
    ldh [rLCDC], a
    ei
    ld a, TI_ATTENTE
    ld [wTitrePhase], a
    ld a, TI_CLIGNOTE
    ld [wTitreClignote], a
    ld a, 1
    ld [wTitreVisible], a
    xor a
    ld [wTitreAttente], a
    ret

; ------------------------------------------------------------
;  Dessiner (ECRAN ETEINT seulement : ecritures directes permises)
; ------------------------------------------------------------

; TiPoser : ecrit une case. B = colonne, C = rangee, D = tuile, E = attribut.
; Rend BC, DE, HL intacts. Modifie AF.
TiPoser:
    push hl
    ld l, c
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl                  ; 32 x rangee
    ld a, l
    add b                       ; (les 5 bits bas de l sont a zero : pas de retenue)
    ld l, a
    ld a, h
    add HIGH(CARTE_FOND)
    ld h, a
    xor a
    ldh [rVBK], a
    ld [hl], d                  ; la tuile (banque 0 de la carte)
    inc a
    ldh [rVBK], a
    ld [hl], e                  ; l'attribut (banque 1 de la carte)
    xor a
    ldh [rVBK], a
    pop hl
    ret

; TiPoserPalette : A = numero de palette (0 a 7), HL = ses 4 couleurs (8 octets) -> wPalDecor. Modifie tout.
TiPoserPalette:
    add a
    add a
    add a
    ld e, a
    ld d, 0
    push hl
    ld hl, wPalDecor
    add hl, de
    ld d, h
    ld e, l
    pop hl
    ld bc, 8
    jp Copier

; TiFond : les 360 cases : le cadre tout autour, des espaces dedans.
TiFond:
    ld c, 0
.rangee
    ld b, 0
.colonne
    call TiTuileCadre
    ld e, TI_ATTR_CADRE
    call TiPoser
    inc b
    ld a, b
    cp 20
    jr c, .colonne
    inc c
    ld a, c
    cp 18
    jr c, .rangee
    ret

; TiTuileCadre : B = colonne, C = rangee -> D = la tuile (coin, bord ou espace). Modifie AF, HL.
TiTuileCadre:
    ld hl, TiRangees
    ld a, c
    and a
    jr z, .modele               ; rangee 0 : le haut
    ld hl, TiRangees + 3
    cp 17
    jr nz, .modele
    ld hl, TiRangees + 6        ; rangee 17 : le bas
.modele
    ld a, b
    and a
    jr z, .tuile                ; colonne 0 : le bord gauche
    inc hl
    cp 19
    jr nz, .tuile
    inc hl                      ; colonne 19 : le bord droit
.tuile
    ld d, [hl]
    ret

TiRangees:
    db TUILE_CADRE_HG, TUILE_CADRE_H, TUILE_CADRE_HD
    db TUILE_CADRE_G,  TUILE_ESPACE,  TUILE_CADRE_D
    db TUILE_CADRE_BG, TUILE_CADRE_B, TUILE_CADRE_BD

; TiLogo : les 7 lettres de TIMSTAR, 2 cases de large et 3 de haut chacune.
; La lettre numero n de TiMot occupe les tuiles TI_TUILE0 + n * 6 + rangee * 2 + case.
TiLogo:
    ld c, 0                     ; c = place de la lettre dans le mot (0 a 6)
.lettre
    ld hl, TiMot
    ld b, 0
    add hl, bc
    ld a, [hl]                  ; le numero de dessin de la lettre
    add a
    add a
    add a
    sub [hl]
    sub [hl]                    ; 6 x numero de dessin
    add TI_TUILE0
    ld d, a                     ; d = premiere tuile de la lettre
    ld a, c
    add a
    add TI_COL_LOGO
    ld e, a                     ; e = colonne de la lettre
    push bc
    ld b, 0                     ; b = rangee du logo (0 a 2)
.rangee
    ld c, TI_RANGEE_LOGO
    push de
    push bc
    ld a, b
    add c                       ; la rangee a l'ecran
    ld c, a
    ld a, d                     ; la tuile de gauche
    add b
    add b                       ; + 2 x rangee
    ld d, a
    ld b, e                     ; la colonne
    ld e, TI_ATTR_LOGO
    call TiPoser
    inc b
    inc d                       ; la tuile de droite
    call TiPoser
    pop bc
    pop de
    inc b
    ld a, b
    cp 3
    jr c, .rangee
    pop bc
    inc c
    ld a, c
    cp 7
    jr c, .lettre
    ret

; TiEcrireChaine : HL = texte (octets de la police) fini par 0 ou TXT_LIGNE, B = colonne, C = rangee, E = attribut.
; Rend HL derriere la fin et A = ce qui l'a fini. Modifie AF, B, D, HL.
TiEcrireChaine:
    ld a, [hli]
    and a
    ret z
    cp TXT_LIGNE
    ret z
    ld d, a
    call TiPoser
    inc b
    jr TiEcrireChaine

; TiEcrireCentre : comme TiEcrireChaine, mais la ligne est centree. Modifie AF, B, D, HL.
TiEcrireCentre:
    push hl
    ld b, 0
.compte
    ld a, [hli]
    and a
    jr z, .fini
    cp TXT_LIGNE
    jr z, .fini
    inc b
    jr .compte
.fini
    ld a, 20
    sub b
    srl a
    ld b, a
    pop hl
    jr TiEcrireChaine

; TiTextes : l'invite et la mention de fiction. Ecran eteint.
TiTextes:
    ld hl, TiTexteInvite
    ld c, TI_RANGEE_INVITE
    ld e, TI_ATTR_INVITE
    call TiEcrireCentre
    ld hl, TiTexteMention
    ld c, TI_RANGEE_MENTION
.ligne
    ld e, TI_ATTR_MENTION
    call TiEcrireCentre
    and a
    ret z                       ; le texte est fini
    inc c
    jr .ligne

; --- les textes (donnees/interface/titre/textes.txt) ---
EXPORT TiTexteInvite, TiTexteMention
TiTexteInvite:
    db "Appuie sur Start", 0
TiTexteMention:
    db "Jeu de fiction :", TXT_LIGNE
    db "personnages et", TXT_LIGNE
    db "situations sont", TXT_LIGNE
    db "inventés.", 0

; --- les palettes (4 couleurs de 2 octets : rouge + vert x 32 + bleu x 1024, chaque canal de 0 a 31) ---
MACRO TI_RGB
    dw (\3 << 10) | (\2 << 5) | \1
ENDM

; La couleur 0 est la MEME nuit bleue dans toutes les palettes : le fond de l'ecran est d'un seul tenant.
DEF TI_NUIT_R EQU 3
DEF TI_NUIT_V EQU 6
DEF TI_NUIT_B EQU 14

; Le lettrage : nuit, creme (arete), or (corps), brun (contour).
TiPaletteLogo:
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 31, 30, 22
    TI_RGB 29, 20, 4
    TI_RGB 8, 4, 2
; L'invite : la police ecrit avec la couleur 2.
TiPaletteInvite:
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 31, 30, 22
    TI_RGB 31, 28, 12
    TI_RGB 2, 2, 2
; L'invite eteinte : la couleur 2 devient la nuit, donc le texte disparait sans rien reecrire.
TiPaletteCachee:
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 31, 30, 22
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 2, 2, 2
; La mention de fiction : un bleu pale, plus discret que l'invite.
TiPaletteMention:
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 31, 31, 31
    TI_RGB 18, 21, 28
    TI_RGB 2, 2, 2
; Le cadre : trait bleu pale, double trait bleu moyen.
TiPaletteCadre:
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 9, 13, 24
    TI_RGB 20, 24, 31
    TI_RGB 2, 2, 2

; les 8 palettes de decor de l'ecran titre (4 servent, les autres sont de la nuit unie)
TiPalettes:
    ASSERT TI_PAL_LOGO == 0 && TI_PAL_INVITE == 1 && TI_PAL_MENTION == 2 && TI_PAL_CADRE == 3
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 31, 30, 22
    TI_RGB 29, 20, 4
    TI_RGB 8, 4, 2
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 31, 30, 22
    TI_RGB 31, 28, 12
    TI_RGB 2, 2, 2
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 31, 31, 31
    TI_RGB 18, 21, 28
    TI_RGB 2, 2, 2
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 9, 13, 24
    TI_RGB 20, 24, 31
    TI_RGB 2, 2, 2
    REPT 4
        REPT 4
            TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
        ENDR
    ENDR
TiPalettesFin:
ASSERT TiPalettesFin - TiPalettes == 64

; L'ordre des lettres de TIMSTAR : le numero de leur dessin dans Tuiles_Titre (T, I, M, S, A, R).
DEF TI_T EQU 0
DEF TI_I EQU 1
DEF TI_M EQU 2
DEF TI_S EQU 3
DEF TI_A EQU 4
DEF TI_R EQU 5
TiMot:
    db TI_T, TI_I, TI_M, TI_S, TI_T, TI_A, TI_R
TiMotFin:
ASSERT TiMotFin - TiMot == 7

; ============================================================
;  Le lettrage TIMSTAR, dessine a la main (ce n'est pas la police des dialogues).
;  Chaque chiffre est un pixel : 0 le fond, 1 l'arete eclairee, 2 le corps, 3 le contour.
;  Une lettre fait 16 x 24 pixels = 6 tuiles, rangees de gauche a droite puis de haut en bas.
;  La meme image, lisible d'un coup d'oeil, est dans donnees/interface/titre/lettrage.txt
;  (tools/tests/test_titre.py refuse que les deux se contredisent).
; ============================================================
EXPORT Tuiles_Titre, Tuiles_TitreFin
Tuiles_Titre:
; --- T : 2 cases de large, 3 de haut (16 x 24 pixels) ---
    ; T rangee 0, case 0
    dw `33333333
    dw `31111111
    dw `31222222
    dw `31222222
    dw `31222222
    dw `33333122
    dw `00003122
    dw `00003122
    ; T rangee 0, case 1
    dw `33333300
    dw `11111300
    dw `22222300
    dw `22222300
    dw `22222300
    dw `23333300
    dw `23000000
    dw `23000000
    ; T rangee 1, case 0
    dw `00003122
    dw `00003122
    dw `00003122
    dw `00003122
    dw `00003122
    dw `00003122
    dw `00003122
    dw `00003122
    ; T rangee 1, case 1
    dw `23000000
    dw `23000000
    dw `23000000
    dw `23000000
    dw `23000000
    dw `23000000
    dw `23000000
    dw `23000000
    ; T rangee 2, case 0
    dw `00003122
    dw `00003122
    dw `00003122
    dw `00003122
    dw `00003122
    dw `00003333
    dw `00000000
    dw `00000000
    ; T rangee 2, case 1
    dw `23000000
    dw `23000000
    dw `23000000
    dw `23000000
    dw `23000000
    dw `33000000
    dw `00000000
    dw `00000000
; --- I : 2 cases de large, 3 de haut (16 x 24 pixels) ---
    ; I rangee 0, case 0
    dw `03333333
    dw `03111111
    dw `03122222
    dw `03122222
    dw `03122222
    dw `03333122
    dw `00003122
    dw `00003122
    ; I rangee 0, case 1
    dw `33333000
    dw `11113000
    dw `22223000
    dw `22223000
    dw `22223000
    dw `23333000
    dw `23000000
    dw `23000000
    ; I rangee 1, case 0
    dw `00003122
    dw `00003122
    dw `00003122
    dw `00003122
    dw `00003122
    dw `00003122
    dw `00003122
    dw `00003122
    ; I rangee 1, case 1
    dw `23000000
    dw `23000000
    dw `23000000
    dw `23000000
    dw `23000000
    dw `23000000
    dw `23000000
    dw `23000000
    ; I rangee 2, case 0
    dw `03333122
    dw `03111222
    dw `03122222
    dw `03122222
    dw `03122222
    dw `03333333
    dw `00000000
    dw `00000000
    ; I rangee 2, case 1
    dw `23333000
    dw `21113000
    dw `22223000
    dw `22223000
    dw `22223000
    dw `33333000
    dw `00000000
    dw `00000000
; --- M : 2 cases de large, 3 de haut (16 x 24 pixels) ---
    ; M rangee 0, case 0
    dw `33333000
    dw `31113000
    dw `31223300
    dw `31221300
    dw `31222333
    dw `31222133
    dw `31222233
    dw `31222211
    ; M rangee 0, case 1
    dw `03333300
    dw `03111300
    dw `33122300
    dw `31222300
    dw `31222300
    dw `12222300
    dw `12222300
    dw `22222300
    ; M rangee 1, case 0
    dw `31223333
    dw `31223000
    dw `31223000
    dw `31223000
    dw `31223000
    dw `31223000
    dw `31223000
    dw `31223000
    ; M rangee 1, case 1
    dw `33122300
    dw `03122300
    dw `03122300
    dw `03122300
    dw `03122300
    dw `03122300
    dw `03122300
    dw `03122300
    ; M rangee 2, case 0
    dw `31223000
    dw `31223000
    dw `31223000
    dw `31223000
    dw `31223000
    dw `33333000
    dw `00000000
    dw `00000000
    ; M rangee 2, case 1
    dw `03122300
    dw `03122300
    dw `03122300
    dw `03122300
    dw `03122300
    dw `03333300
    dw `00000000
    dw `00000000
; --- S : 2 cases de large, 3 de haut (16 x 24 pixels) ---
    ; S rangee 0, case 0
    dw `03333333
    dw `33111111
    dw `31222222
    dw `31222222
    dw `31222333
    dw `31222300
    dw `31222300
    dw `31222333
    ; S rangee 0, case 1
    dw `33333000
    dw `11113300
    dw `22221300
    dw `22222300
    dw `33333300
    dw `00000000
    dw `00000000
    dw `33333300
    ; S rangee 1, case 0
    dw `31222111
    dw `31222222
    dw `31222222
    dw `31222222
    dw `33333333
    dw `00000000
    dw `00000000
    dw `00000000
    ; S rangee 1, case 1
    dw `11111300
    dw `22222300
    dw `22222300
    dw `22222300
    dw `31222300
    dw `31222300
    dw `31222300
    dw `31222300
    ; S rangee 2, case 0
    dw `33333333
    dw `31111111
    dw `31222222
    dw `31222222
    dw `33122222
    dw `03333333
    dw `00000000
    dw `00000000
    ; S rangee 2, case 1
    dw `31222300
    dw `12222300
    dw `22222300
    dw `22222300
    dw `22223300
    dw `33333000
    dw `00000000
    dw `00000000
; --- A : 2 cases de large, 3 de haut (16 x 24 pixels) ---
    ; A rangee 0, case 0
    dw `00003333
    dw `00003111
    dw `00033122
    dw `00031222
    dw `00331222
    dw `00312233
    dw `03312233
    dw `03122233
    ; A rangee 0, case 1
    dw `33000000
    dw `13000000
    dw `23300000
    dw `21300000
    dw `22330000
    dw `12130000
    dw `12233000
    dw `12213000
    ; A rangee 1, case 0
    dw `33122233
    dw `31222333
    dw `31222111
    dw `31222222
    dw `31222222
    dw `31222333
    dw `31222300
    dw `31222300
    ; A rangee 1, case 1
    dw `12223300
    dw `31221300
    dw `12222300
    dw `22222300
    dw `22222300
    dw `31222300
    dw `31222300
    dw `31222300
    ; A rangee 2, case 0
    dw `31222300
    dw `31222300
    dw `31222300
    dw `31222300
    dw `31222300
    dw `33333300
    dw `00000000
    dw `00000000
    ; A rangee 2, case 1
    dw `31222300
    dw `31222300
    dw `31222300
    dw `31222300
    dw `31222300
    dw `33333300
    dw `00000000
    dw `00000000
; --- R : 2 cases de large, 3 de haut (16 x 24 pixels) ---
    ; R rangee 0, case 0
    dw `33333333
    dw `31111111
    dw `31222222
    dw `31222333
    dw `31222300
    dw `31222300
    dw `31222333
    dw `31222111
    ; R rangee 0, case 1
    dw `33333000
    dw `11113300
    dw `22221300
    dw `31222300
    dw `31222300
    dw `31222300
    dw `31222300
    dw `12222300
    ; R rangee 1, case 0
    dw `31222222
    dw `31222312
    dw `31222312
    dw `31222331
    dw `31222331
    dw `31222333
    dw `31222303
    dw `31222303
    ; R rangee 1, case 1
    dw `22223300
    dw `22333000
    dw `22330000
    dw `22130000
    dw `22233000
    dw `12213000
    dw `12223300
    dw `31221300
    ; R rangee 2, case 0
    dw `31222300
    dw `31222300
    dw `31222300
    dw `31222300
    dw `31222300
    dw `33333300
    dw `00000000
    dw `00000000
    ; R rangee 2, case 1
    dw `31222300
    dw `31222300
    dw `31222300
    dw `31222300
    dw `31222300
    dw `33333300
    dw `00000000
    dw `00000000
Tuiles_TitreFin:
ASSERT Tuiles_TitreFin - Tuiles_Titre == TI_NB_TUILES * 16
