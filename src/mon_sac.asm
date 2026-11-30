; ============================================================
;  Mini-jeu « Mon sac » (C1 du reservoir de missions, docs/v2/25-reservoir-missions.md section 5 ; docs/v2/20, partie 3.4)
;  Place MJ_SAC dans MiniJeuxTable (minijeux.inc). Cadre : minijeux.asm (voir « AJOUTER UN MINI-JEU »).
;
;  CE QUE VOIT L'ENFANT : « Pour : lundi », les matieres du jour, puis une planche de dix affaires sur deux colonnes (Trousse, Agenda,
;  Maths, Francais...). La croix deplace la case claire (a l'envers), A met l'affaire dans le sac (une coche) ou l'enleve, SELECT ferme
;  le sac. Fermer le sac montre ce qui manque : les affaires qu'il fallait, et qui ne sont pas dans le sac, passent a l'envers avec
;  un « ! ». A refait le sac. Sac complet (rien ne manque) : le jour suivant, et le score monte de un. Sac incomplet : meme jour,
;  on peut recommencer a l'infini. AUCUN chrono, AUCUN echec : mettre des affaires en trop n'est pas une faute. B quitte (le cadre).
;  Le score rendu au cadre est le nombre de sacs complets (0 a 15) : c'est le « record », sans classement ni nom.
;
;  LA LISTE EST CALCULEE : donnees/emploi-du-temps.txt -> tools/sac.py -> build/donnees/sac.inc (SacNoms, SacJours). Aucune affaire n'est
;  ecrite ici : change une ligne du fichier, le sac du jour change tout seul. « Demain » = le jour de la semaine du jeu (JourCourant) + 1 ;
;  samedi et dimanche mettent le lundi.
;
;  QUAND UN SAC EST COMPLET, le mini-jeu leve DR_SAC_FAIT (le script de la mission le lit : il ne peut pas lire le score).
;
;  LE DESSIN : rien n'est ecrit en direct (ecran allume) : une file d'affaires « sales » (un bit chacune, SA_SALE) et un curseur de texte
;  (SA_TCURS : l'en-tete, 3 lignes, puis deux lignes de message) avancent dans la file video (DemanderCase), au plus 2 affaires et
;  12 cases de texte par image. Palette 5 de l'ecran : l'interface a l'envers (la case claire). AUCUNE tuile de plus en banque video 1.
;
;  VARIABLES : wMjLocal (16 octets, mis a zero a l'arrivee ; une vraie console ne met pas la memoire a zero) + 7 octets de brouillon
;  (wSacI... : toujours ecrits avant d'etre lus).
;
; AVENTURE: eleve
; ============================================================

; wMjLocal + ...
DEF SA_ETAT    EQU 0            ; SE_CHOISIR ou SE_FERME
DEF SA_CURSEUR EQU 1            ; l'affaire sous la case claire (0 a SAC_NB - 1)
DEF SA_COCHES  EQU 2            ; 2 octets : les affaires dans le sac (un bit chacune, bit 0 = la premiere)
DEF SA_SALE    EQU 4            ; 2 octets : les affaires a redessiner
DEF SA_JOUR    EQU 6            ; 0 a SAC_JOURS - 1 : lundi a vendredi
DEF SA_REQUIS  EQU 7            ; 2 octets : les affaires qu'il faut ce jour-la
DEF SA_TOURS   EQU 9            ; sacs complets (le score)
DEF SA_TSALE   EQU 10           ; 1 = le texte (en-tete et messages) est a redessiner
DEF SA_TCURS   EQU 11           ; la prochaine case de texte (0 a SA_TEXTE_NB)
DEF SA_MSG1    EQU 12           ; SM_xxx : la ligne de la rangee SA_RANGEE_MSG1
DEF SA_MSG2    EQU 13           ; SM_xxx : la ligne de la rangee SA_RANGEE_MSG2
DEF SA_FIN_TIM EQU 14           ; > 0 : sortie auto apres sac complet (~1,8 s)

DEF SE_CHOISIR EQU 0
DEF SE_FERME   EQU 1

DEF SM_CHOISIR1 EQU 0
DEF SM_CHOISIR2 EQU 1
DEF SM_PRET     EQU 2
DEF SM_MANQUE   EQU 3
DEF SM_REFAIRE  EQU 4
DEF SM_SUIVANT  EQU 5

DEF SA_RANGEE_JOUR   EQU 3      ; l'en-tete : rangees 3 a 5
DEF SA_RANGEE_ITEMS  EQU 7      ; la planche : rangees 7 a 11 (deux colonnes de 9 cases : une marque, huit lettres)
DEF SA_RANGEE_MSG1   EQU 12
DEF SA_RANGEE_MSG2   EQU 13
DEF SA_PAL_CURSEUR   EQU 5
DEF SA_ATTR_CURSEUR  EQU %00001000 | SA_PAL_CURSEUR
DEF SA_ENTETE_NB     EQU 54     ; 3 lignes de 18
DEF SA_TEXTE_NB      EQU 90     ; l'en-tete, puis deux lignes de message de 18
DEF SA_TEXTES_PAR_IMAGE EQU 12
DEF SA_AFFAIRES_PAR_IMAGE EQU 2

SECTION "MiniJeux_sac_variables", WRAM0

wSacI:     ds 1     ; l'affaire (ou la case de texte) dont on calcule la case
wSacK:     ds 1     ; la case de l'affaire (0 = la marque, 1 a 8 = les lettres)
wSacN:     ds 1     ; un compteur de boucle
wSacT:     ds 1     ; la tuile calculee
wSacA:     ds 1     ; l'attribut calcule
wSacLot:   ds 1     ; cases qu'il reste a donner a la file pendant cette image

SECTION "MiniJeux_sac", ROMX, BANK[BANQUE_MINIJEUX]

INCLUDE "sac.inc"               ; SAC_NB, SAC_JOURS, SAC_JOUR_TAILLE, SacNoms, SacJours (fabrique par tools/sac.py)
DEF SAC_MASQUE EQU (1 << SAC_NB) - 1       ; un bit par affaire
ASSERT SAC_NB <= 16, "Mon sac : 16 affaires au plus (un mot de bits)"

; SacArrivee : ecran eteint. Variables a zero, le jour de demain, puis tout le decor d'un coup.
SacArrivee:
    ld hl, wMjLocal
    ld b, 16
    xor a
.zero
    ld [hli], a
    dec b
    jr nz, .zero
    ; Charger les tuiles pixel-art du cartable et de la regle en bois (banque video 0)
    ld hl, SacTuiles
    ld bc, Sac_TUILES_OCTETS
    call MjChargerTuiles
    ld hl, SacPalDecor
    ld de, wPalDecor
    ld bc, 2 * 8
    call Copier
    ld hl, SacPalCurseur                ; palette 5 : bleu vif / or pour la selection
    ld de, wPalDecor + SA_PAL_CURSEUR * 8
    ld bc, 8
    call Copier
    call JourCourant                    ; A = le jour du jeu (0 = lundi) ; demain = le suivant, et le weekend met le lundi
    inc a
    cp SAC_JOURS
    jr c, .jour
    xor a
.jour
    ld [wMjLocal + SA_JOUR], a
    call SacCharger
    ld a, SM_CHOISIR1
    ld [wMjLocal + SA_MSG1], a
    ld a, SM_CHOISIR2
    ld [wMjLocal + SA_MSG2], a
    xor a
    ld [wSacI], a
.affaire
    xor a
    ld [wSacN], a
.case
    ld a, [wSacN]
    call SacCelluleItem
    call MjPoser
    ld hl, wSacN
    inc [hl]
    ld a, [hl]
    cp 9
    jr c, .case
    ld hl, wSacI
    inc [hl]
    ld a, [hl]
    cp SAC_NB
    jr c, .affaire
    xor a
    ld [wSacN], a
.texte
    ld a, [wSacN]
    call SacCelluleTexte
    call MjPoser
    ld hl, wSacN
    inc [hl]
    ld a, [hl]
    cp SA_TEXTE_NB
    jr c, .texte
    ; Dessiner la regle en bois graduee (rangee 6, cols 1..18) et le cartable 16x16 (cols 17-18, rang 3-4)
    ld b, 1
.regle
    ld c, 6
    ld d, SC_REGLE
    ld e, 0
    call MjPoser
    inc b
    ld a, b
    cp 19
    jr c, .regle
    ld b, 17
    ld c, 3
    ld d, SC_SAC_0
    ld e, 1
    call MjPoser
    ld b, 18
    ld d, SC_SAC_1
    call MjPoser
    ld b, 17
    ld c, 4
    ld d, SC_SAC_2
    call MjPoser
    ld b, 18
    ld d, SC_SAC_3
    call MjPoser
    ret

; SacTour : une image. Rend A = le nombre de sacs complets.
SacTour:
    call SacLogique
    call SacDessiner
    ld a, [wMjLocal + SA_TOURS]
    ret

; ------------------------------------------------------------
; Les outils
; ------------------------------------------------------------

; SacMasque : A = une affaire (0 a 15) -> DE = 1 << A. Modifie AF, B.
SacMasque:
    ld de, 1
    and a
    ret z
    ld b, a
.decale
    sla e
    rl d
    dec b
    jr nz, .decale
    ret

; SacAdresseJour : HL = l'enregistrement du jour SA_JOUR dans SacJours (56 octets chacun : 8 x jour - jour = 7 x 8 x jour). Modifie AF, BC, HL.
SacAdresseJour:
    ld a, [wMjLocal + SA_JOUR]
    ld c, a
    ld b, 0
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl                          ; 8 x jour
    ld a, l
    sub c
    ld l, a
    ld a, h
    sbc b
    ld h, a                             ; 7 x jour
    add hl, hl
    add hl, hl
    add hl, hl                          ; 56 x jour
    ld bc, SacJours
    add hl, bc
    ret

; SacCharger : lit les affaires qu'il faut ce jour-la dans SA_REQUIS. Modifie AF, BC, HL.
SacCharger:
    call SacAdresseJour
    ld a, [hli]
    ld [wMjLocal + SA_REQUIS], a
    ld a, [hl]
    ld [wMjLocal + SA_REQUIS + 1], a
    ret

; SacManqueAuMoins : retenue 1 s'il manque au moins une affaire (qu'il faut et qui n'est pas dans le sac). Modifie AF, BC.
SacManqueAuMoins:
    ld a, [wMjLocal + SA_COCHES]
    cpl
    ld b, a
    ld a, [wMjLocal + SA_REQUIS]
    and b
    ld c, a
    ld a, [wMjLocal + SA_COCHES + 1]
    cpl
    ld b, a
    ld a, [wMjLocal + SA_REQUIS + 1]
    and b
    or c
    ret z                               ; (or remet la retenue a 0)
    scf
    ret

; SacEstManque : wSacI -> retenue 1 si CETTE affaire est requise et pas dans le sac. Modifie AF, BC, DE.
SacEstManque:
    ld a, [wSacI]
    call SacMasque
    ld a, [wMjLocal + SA_COCHES]
    cpl
    ld b, a
    ld a, [wMjLocal + SA_REQUIS]
    and b
    and e
    ld c, a
    ld a, [wMjLocal + SA_COCHES + 1]
    cpl
    ld b, a
    ld a, [wMjLocal + SA_REQUIS + 1]
    and b
    and d
    or c
    ret z
    scf
    ret

; SacSaleItem : A = une affaire : elle sera redessinee. Modifie AF, B, DE, HL.
SacSaleItem:
    call SacMasque
    ld hl, wMjLocal + SA_SALE
    ld a, [hl]
    or e
    ld [hli], a
    ld a, [hl]
    or d
    ld [hl], a
    ret

; SacToutSale : toutes les affaires et tout le texte sont a redessiner. Modifie AF.
SacToutSale:
    ld a, LOW(SAC_MASQUE)
    ld [wMjLocal + SA_SALE], a
    ld a, HIGH(SAC_MASQUE)
    ld [wMjLocal + SA_SALE + 1], a
    xor a
    ld [wMjLocal + SA_TCURS], a
    inc a
    ld [wMjLocal + SA_TSALE], a
    ret

; ------------------------------------------------------------
; SacLogique : les touches
; ------------------------------------------------------------
SacLogique:
    ldh a, [hTouchesNouvelles]
    ld b, a
    ld a, [wMjLocal + SA_ETAT]
    and a
    jr nz, .ferme
    bit TOUCHE_SELECT, b
    jp nz, SacFermer
    bit TOUCHE_START, b
    jp nz, SacFermer
    bit TOUCHE_A, b
    jr nz, .coche
    ld a, [wMjLocal + SA_CURSEUR]
    ld c, a
    bit TOUCHE_HAUT, b
    jr z, .pasHaut
    ld a, c
    sub 2
    ret c                               ; pas de rangee au-dessus
    jr .va
.pasHaut
    bit TOUCHE_BAS, b
    jr z, .pasBas
    ld a, c
    add 2
    cp SAC_NB
    ret nc
    jr .va
.pasBas
    bit TOUCHE_GAUCHE, b
    jr z, .pasGauche
    ld a, c
    and 1
    ret z                               ; deja a gauche
    ld a, c
    dec a
    jr .va
.pasGauche
    bit TOUCHE_DROITE, b
    ret z
    ld a, c
    and 1
    ret nz                              ; deja a droite
    ld a, c
    inc a
    cp SAC_NB
    ret nc
.va
    push af                             ; la nouvelle case claire
    ld a, c
    call SacSaleItem                    ; l'ancienne est a redessiner
    pop af
    ld [wMjLocal + SA_CURSEUR], a
    jp SacSaleItem
.coche
    ld a, BRUIT_VALIDER
    call DemanderBruitage
    ld a, [wMjLocal + SA_CURSEUR]
    call SacMasque
    ld hl, wMjLocal + SA_COCHES
    ld a, [hl]
    xor e
    ld [hli], a
    ld a, [hl]
    xor d
    ld [hl], a
    ld a, [wMjLocal + SA_CURSEUR]
    jp SacSaleItem
.ferme
    ; Si le sac est complet (SA_FIN_TIM > 0) : sortie auto apres ~1,8 s (ou appui sur A) !
    ld a, [wMjLocal + SA_FIN_TIM]
    and a
    jr z, .fermeManque
    bit TOUCHE_A, b
    jr nz, .sacSortirAuto
    dec a
    ld [wMjLocal + SA_FIN_TIM], a
    ret nz
.sacSortirAuto
    ld a, 1
    ld [wMjSortir], a
    ret
.fermeManque
    ld a, b
    and (1 << TOUCHE_A) | (1 << TOUCHE_SELECT) | (1 << TOUCHE_START)
    ret z
    call SacManqueAuMoins               ; un sac complet : le jour suivant ; sinon le meme jour, a refaire
    jr c, .meme
    ld a, [wMjLocal + SA_JOUR]
    inc a
    cp SAC_JOURS
    jr c, .suivant
    xor a
.suivant
    ld [wMjLocal + SA_JOUR], a
    call SacCharger
.meme
    xor a
    ld [wMjLocal + SA_ETAT], a
    ld [wMjLocal + SA_CURSEUR], a
    ld [wMjLocal + SA_COCHES], a
    ld [wMjLocal + SA_COCHES + 1], a
    ld a, SM_CHOISIR1
    ld [wMjLocal + SA_MSG1], a
    ld a, SM_CHOISIR2
    ld [wMjLocal + SA_MSG2], a
    jp SacToutSale

; SacFermer : SELECT : on ferme le sac et on regarde ce qui manque.
SacFermer:
    ld a, SE_FERME
    ld [wMjLocal + SA_ETAT], a
    call SacManqueAuMoins
    jr c, .manque
    ld a, [wMjLocal + SA_TOURS]         ; rien ne manque : un sac de plus (jamais plus que le record possible)
    cp MJ_RECORD_MAX
    jr nc, .plein
    inc a
    ld [wMjLocal + SA_TOURS], a
.plein
    ld a, BRUIT_COFFRE                  ; BRUITAGES : fanfare de victoire sac complet !
    call DemanderBruitage
    ld a, 110                           ; ~1,8 s pour lire "Ton sac est pret !" puis sortie auto
    ld [wMjLocal + SA_FIN_TIM], a
    ld a, DR_SAC_FAIT                   ; la mission le lit (PoserOctet : ROM0, drapeaux.asm)
    call PoserOctet
    ld a, SM_PRET
    ld [wMjLocal + SA_MSG1], a
    ld a, SM_SUIVANT
    ld [wMjLocal + SA_MSG2], a
    jp SacToutSale
.manque
    ld a, SM_MANQUE
    ld [wMjLocal + SA_MSG1], a
    ld a, SM_REFAIRE
    ld [wMjLocal + SA_MSG2], a
    jp SacToutSale

; ------------------------------------------------------------
; SacDessiner : donne a la file video, par image, au plus SA_AFFAIRES_PAR_IMAGE affaires puis SA_TEXTES_PAR_IMAGE cases de texte.
; ------------------------------------------------------------
SacDessiner:
    ld a, SA_AFFAIRES_PAR_IMAGE
    ld [wSacLot], a
.affaire
    ld a, [wMjLocal + SA_SALE]
    ld b, a
    ld a, [wMjLocal + SA_SALE + 1]
    or b
    jr z, .texte                        ; plus d'affaire sale
    xor a
.cherche                                ; la premiere affaire sale
    ld [wSacI], a
    call SacMasque
    ld a, [wMjLocal + SA_SALE]
    and e
    ld b, a
    ld a, [wMjLocal + SA_SALE + 1]
    and d
    or b
    jr nz, .trouvee
    ld a, [wSacI]
    inc a
    jr .cherche
.trouvee
    xor a
.case
    push af
    call SacCelluleItem
    call DemanderCase
    jr c, .refus
    pop af
    inc a
    cp 9
    jr c, .case
    ld a, [wSacI]                       ; les 9 cases sont dans la file : l'affaire n'est plus sale
    call SacMasque
    ld a, e
    cpl
    ld b, a
    ld a, [wMjLocal + SA_SALE]
    and b
    ld [wMjLocal + SA_SALE], a
    ld a, d
    cpl
    ld b, a
    ld a, [wMjLocal + SA_SALE + 1]
    and b
    ld [wMjLocal + SA_SALE + 1], a
    ld hl, wSacLot
    dec [hl]
    jr nz, .affaire
    ret
.refus
    pop af                              ; la file est pleine : on recommence toute l'affaire a l'image suivante
    ret
.texte
    ld a, [wMjLocal + SA_TSALE]
    and a
    ret z
    ld a, SA_TEXTES_PAR_IMAGE
    ld [wSacLot], a
.lettre
    ld a, [wMjLocal + SA_TCURS]
    cp SA_TEXTE_NB
    jr nc, .fini
    call SacCelluleTexte
    call DemanderCase
    ret c
    ld hl, wMjLocal + SA_TCURS
    inc [hl]
    ld hl, wSacLot
    dec [hl]
    jr nz, .lettre
    ret
.fini
    xor a
    ld [wMjLocal + SA_TSALE], a
    ret

; ------------------------------------------------------------
; Les cases
; ------------------------------------------------------------

; SacInverse : wSacI -> retenue 1 si la case de l'affaire s'affiche a l'envers (la case claire, ou une affaire qui manque
; quand le sac est ferme). Modifie AF, BC, DE.
SacInverse:
    ld a, [wMjLocal + SA_ETAT]
    and a
    jp nz, SacEstManque                 ; sac ferme : ce qui manque
    ld a, [wMjLocal + SA_CURSEUR]
    ld b, a
    ld a, [wSacI]
    cp b
    jr z, .oui
    and a                               ; retenue 0
    ret
.oui
    scf
    ret

; SacMarque : wSacI -> A = la tuile de la marque (rien, coche, ou « ! » pour ce qui manque). Modifie AF, BC, DE, HL.
SacMarque:
    ld a, [wMjLocal + SA_ETAT]
    and a
    jr z, .coche
    call SacEstManque
    ld a, 2
    jr c, .tuile
.coche
    ld a, [wSacI]
    call SacMasque
    ld a, [wMjLocal + SA_COCHES]
    and e
    ld b, a
    ld a, [wMjLocal + SA_COCHES + 1]
    and d
    or b
    ld a, 0                             ; (ld ne touche pas les drapeaux)
    jr z, .tuile
    inc a
.tuile
    ld e, a
    ld d, 0
    ld hl, SacMarques
    add hl, de
    ld a, [hl]
    ret

; SacCelluleItem : wSacI = l'affaire, A = la case de l'affaire (0 = la marque, 1 a 8 = les lettres du nom)
;   -> B = colonne, C = rangee, D = tuile, E = attribut. Modifie AF, HL.
SacCelluleItem:
    ld [wSacK], a
    call SacInverse
    ld a, MJ_ATTR_TEXTE
    jr nc, .attr
    ld a, SA_ATTR_CURSEUR
.attr
    ld [wSacA], a
    ld a, [wSacK]
    and a
    jr nz, .nom
    call SacMarque
    jr .tuile
.nom
    ld a, [wSacI]
    add a
    add a
    add a                               ; 8 lettres par affaire
    ld l, a
    ld a, [wSacK]
    dec a
    add l
    ld l, a
    ld h, 0
    ld de, SacNoms
    add hl, de
    ld a, [hl]
.tuile
    ld [wSacT], a
    ld a, [wSacI]                       ; la colonne : 1 + 9 si l'affaire est a droite, + la case
    and 1
    ld b, 1
    jr z, .gauche
    ld b, 10
.gauche
    ld a, [wSacK]
    add b
    ld b, a
    ld a, [wSacI]
    srl a
    add SA_RANGEE_ITEMS
    ld c, a
    ld a, [wSacT]
    ld d, a
    ld a, [wSacA]
    ld e, a
    ret

; SacCelluleTexte : A = une case du texte (0 a 53 : l'en-tete du jour ; 54 a 71 : la ligne de message 1 ; 72 a 89 : la ligne 2)
;   -> B = colonne, C = rangee, D = tuile, E = attribut. Modifie AF, HL.
SacCelluleTexte:
    ld [wSacI], a
    cp SA_ENTETE_NB
    jr nc, .message
    call SacAdresseJour
    ld a, [wSacI]
    add 2                               ; (les deux octets des affaires qu'il faut)
    ld e, a
    ld d, 0
    add hl, de
    ld a, [hl]
    ld [wSacT], a
    ld a, [wSacI]
    ld c, SA_RANGEE_JOUR
.rangee
    cp 18
    jr c, .place
    sub 18
    inc c
    jr .rangee
.message
    sub SA_ENTETE_NB
    ld b, a
    ld c, SA_RANGEE_MSG1
    ld a, [wMjLocal + SA_MSG1]
    ld d, a
    ld a, b
    cp 18
    jr c, .lire
    sub 18
    ld b, a
    ld c, SA_RANGEE_MSG2
    ld a, [wMjLocal + SA_MSG2]
    ld d, a
.lire
    ld hl, SacMessages
    ld e, d
    ld d, 0
    add hl, de
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a                             ; le texte du message (18 octets)
    ld e, b
    ld d, 0
    add hl, de
    ld a, [hl]
    ld [wSacT], a
    ld a, b
.place                                  ; A = la colonne dans la ligne (0 a 17), C = la rangee
    inc a                               ; (le cadre prend la colonne 0)
    ld b, a
    ld a, [wSacT]
    ld d, a
    ld e, MJ_ATTR_TEXTE
    ret

; ------------------------------------------------------------
; Les donnees
; ------------------------------------------------------------
SacMarques:     db " ", "<COCHE>", "!"

; Palettes 0 (regle bois) et 1 (cartable bleu & or)
SacPalDecor:
    MJ_RGB 31, 31, 31               ; 0 : regle en bois graduee
    MJ_RGB 28, 22, 12
    MJ_RGB 21, 14, 6
    MJ_RGB 9, 5, 2
    MJ_RGB 31, 31, 31               ; 1 : cartable bleu & boucles or
    MJ_RGB 6, 14, 27
    MJ_RGB 31, 23, 3
    MJ_RGB 3, 5, 11

; la palette 5 : bleu royal lumineux & blanc/or pour la case selectionnee
SacPalCurseur:
    MJ_RGB 5, 11, 24
    MJ_RGB 14, 23, 31
    MJ_RGB 31, 31, 31
    MJ_RGB 31, 25, 6

MACRO ligne18sac                   ; ligne18sac etiquette, "texte" : EXACTEMENT 18 caracteres (la rangee entre les colonnes 1 et 18)
\1:
    db \2
    ASSERT @ - \1 == 18, "une ligne de « Mon sac » fait 18 caracteres"
ENDM

SacMessages:
    dw SacMsgChoisir1, SacMsgChoisir2, SacMsgPret, SacMsgManque, SacMsgRefaire, SacMsgSuivant
ASSERT (@ - SacMessages) / 2 == SM_SUIVANT + 1, "un texte par message"

    ligne18sac SacMsgChoisir1, "<BOUTON_A> : mettre ou ôter"
    ligne18sac SacMsgChoisir2, "Start/Sel : OK !  "
    ligne18sac SacMsgPret,     "Ton sac est prêt !"
    ligne18sac SacMsgManque,   "Il manque ceci : !"
    ligne18sac SacMsgRefaire,  "<BOUTON_A> : refaire       "
    ligne18sac SacMsgSuivant,  "<BOUTON_A> : sac suivant   "

SacTitre:       db "Mon sac", 0
