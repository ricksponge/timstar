; ============================================================
;  Voyage rapide (ticket T54)
;  Chantier M (temps).
;
;  CONTRAT
;    - Entree : `VoyageOuvrir`, appelee depuis l'EXPLORATION (hEtat = ETAT_EXPLORATION, boite et carnet fermes).
;      Qui l'appelle ? La page Carte du carnet (T41) : A ferme le carnet, puis appelle `VoyageOuvrir`.
;      PROVISOIRE (ticket du « P », pas encore ecrit) : l'action A devant la voiture n'appelle pas encore la routine (une commande de
;      script a demander a T25, ou une ligne dans EssayerParler). Rien n'est gele de ce cote : la routine est prete.
;    - Sortie : retenue 1 = le voyage est parti (hEtat = ETAT_TRANSITION, phase PH_CHARGER : le fondu, l'arrivee et le
;      retour a l'exploration sont ceux de transition.asm, le heros arrive pieds sur la case voulue, regard vers le bas).
;      Retenue 0 = rien n'a bouge (B, ou aucun lieu connu) : l'ecran d'exploration est revenu tel qu'avant, hEtat inchange.
;      `wVoyResultat` garde la meme reponse (VOY_RIEN ou VOY_PARTI). Modifie tout.
;    - L'ecran : plein cadre, ecran eteint puis redessine (modele de fin_mission.asm), personnages eteints par rLCDC,
;      aucune fenetre. Touches : haut / bas = choisir, A = partir, B = annuler. Rien n'est laisse derriere soi.
;    - Les lieux : la liste n'offre que les points DECOUVERTS. La sauvegarde commune garde 128 bits, un par ecran
;      (SVC_LIEUX, sauvegarde.inc) : le bit n = l'ecran numero n, bit 0 de l'octet en premier. `VoyageLieuConnu` le
;      lit, `VoyageNoterLieu` le leve (A = le numero d'ecran, E_...). `ChargerEcran` (ecran.asm, T41) le note a CHAQUE
;      arrivee dans un ecran ; l'ouverture de la liste et celle de la page Carte notent aussi l'ecran ou l'on se tient.
;    - Les points : la table `TablePointsVoyage` ci-dessous, une ligne par point et par personnage. Pour en ajouter
;      un : une ligne VOYAGE_POINT, rien d'autre (ni numero, ni table de sauts).
; ============================================================

; une ligne de la table : octet 0 = qui y va (un bit par HEROS_...), 1 = l'ecran, 2 et 3 = la case ou le heros arrive
; (colonne, ligne : la case de ses pieds), 4 et 5 = l'adresse du nom
DEF VP_MASQUE EQU 0
DEF VP_ECRAN  EQU 1
DEF VP_COL    EQU 2
DEF VP_LIGNE  EQU 3
DEF VP_NOM    EQU 4
DEF VP_TAILLE EQU 6
DEF VP_FIN    EQU $FF

DEF VOY_MAX     EQU 6       ; points montres au plus
DEF VOY_LIEUX_NB EQU 128    ; 128 ecrans, 1 bit chacun (SVC_LIEUX)
DEF VOY_RIEN    EQU 0
DEF VOY_PARTI   EQU 1

; la place de chaque chose a l'ecran (rangees de la carte)
DEF VOY_RANGEE_ENTETE EQU 1
DEF VOY_RANGEE_LISTE  EQU 4     ; le premier point ; les suivants : + VOY_PAS
DEF VOY_PAS           EQU 2
DEF VOY_RANGEE_VIDE   EQU 8
DEF VOY_RANGEE_INVITE EQU 16
DEF VOY_COL_CURSEUR   EQU 2
DEF VOY_COL_NOM       EQU 4
DEF VOY_PAUSE         EQU 2     ; images entre deux pas d'un fondu
DEF VOY_PAL_TEXTE     EQU 7     ; l'interface : cadre, textes, curseur
DEF VOY_ATTR_TEXTE    EQU %00001000 | VOY_PAL_TEXTE    ; bit 3 : tuile de la banque video 1 (la police)

MACRO VOYAGE_POINT      ; \1 = qui (HEROS_...), \2 = l'ecran, \3 = colonne, \4 = ligne, \5 = nom (une etiquette)
    db 1 << (\1), \2, \3, \4
    dw \5
ENDM

SECTION "Voyage_variables", WRAM0
wVoyResultat: ds 1      ; VOY_RIEN ou VOY_PARTI
wVoyNb:       ds 1      ; points dans la liste
wVoyCurseur:  ds 1      ; le point choisi (0 a wVoyNb - 1)
wVoyListe:    ds VOY_MAX    ; pour chaque place de la liste : le numero de ligne dans TablePointsVoyage
wVoyMasque:   ds 1      ; le bit du heros joue
wVoyTmp:      ds 1
wVoyCol:      ds 1      ; travail de l'ecriture des textes
wVoyRangee:   ds 1

SECTION "Voyage_banque0", ROM0

EXPORT VoyageOuvrir, VoyageLieuConnu, VoyageNoterLieu
EXPORT wVoyResultat, wVoyNb, wVoyCurseur, wVoyListe

; (pas d'etat ni d'init propre : tout est remis a zero a chaque ouverture, rien ne vit entre deux voyages)

; VoyageOuvrir : voir le CONTRAT en tete de fichier. Le corps est en banque BANQUE_TEMPS.
VoyageOuvrir:
    ld a, BANQUE_TEMPS
    ld hl, VoyageCorps
    call AppelLointain      ; (la retenue ne revient pas de AppelLointain : la reponse est dans wVoyResultat)
    ld a, [wVoyResultat]
    rrca                    ; retenue = le bit 0 : 1 si VOY_PARTI
    ret

; VoyageLieuConnu : A = un numero d'ecran -> retenue 1 si cet ecran est decouvert. Rend BC, DE, HL intacts. Modifie AF.
VoyageLieuConnu:
    cp VOY_LIEUX_NB
    jr nc, .non
    push bc
    push hl
    ld b, a
    srl a
    srl a
    srl a                   ; l'octet : numero / 8
    ld hl, wSauveCommun + SVC_LIEUX
    add l
    ld l, a
    jr nc, .octet
    inc h
.octet
    ld a, b
    and 7
    ld c, a                 ; le numero du bit
    ld a, [hl]
    inc c
.decaler
    dec c
    jr z, .pret
    rrca
    jr .decaler
.pret
    rrca                    ; retenue = le bit 0
    pop hl
    pop bc
    ret
.non
    and a                   ; retenue 0
    ret

; VoyageNoterLieu : A = un numero d'ecran -> son bit est leve dans la sauvegarde commune. Rend BC, DE, HL intacts.
VoyageNoterLieu:
    cp VOY_LIEUX_NB
    ret nc
    push bc
    push hl
    ld b, a
    srl a
    srl a
    srl a
    ld hl, wSauveCommun + SVC_LIEUX
    add l
    ld l, a
    jr nc, .octet
    inc h
.octet
    ld a, b
    and 7
    ld c, a
    ld a, 1
    inc c
.decaler
    dec c
    jr z, .pose
    sla a
    jr .decaler
.pose
    or [hl]
    ld [hl], a
    pop hl
    pop bc
    ret

; ============================================================
;  Le corps, dans la banque du chantier
; ============================================================
SECTION "Voyage_corps", ROMX, BANK[BANQUE_TEMPS]

EXPORT VoyageCorps, TablePointsVoyage

; VoyageCorps : toute la scene, d'un seul tenant (un tour de boucle de jeu par image : VoyAttendre). Modifie tout.
VoyageCorps:
    xor a
    ld [wVoyResultat], a        ; VOY_RIEN
    ldh a, [hEtat]
    cp ETAT_EXPLORATION
    ret nz                      ; pas depuis un dialogue, un carnet, une transition...
    ldh a, [hBoite]
    ld b, a
    ldh a, [hCarnet]
    or b
    ret nz
    ld a, [wEcranNum]
    call VoyageNoterLieu        ; on est la, a pied : ce lieu est connu
    call VoyConstruire
    call VoyFondreVersBlanc     ; l'exploration s'efface
    call VoyDessiner            ; ecran eteint : la liste, tout blanc
    call VoyFondreDepuisBlanc   ; la liste apparait
    xor a
    ld [wVoyCurseur], a
.tour
    call VoyAttendre
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_B, a
    jr nz, .annuler
    bit TOUCHE_A, a
    jr nz, .valider
    bit TOUCHE_HAUT, a
    jr nz, .haut
    bit TOUCHE_BAS, a
    jr z, .tour
    ; bas
    ld a, [wVoyNb]
    and a
    jr z, .tour
    dec a
    ld b, a                     ; le dernier
    ld a, [wVoyCurseur]
    cp b
    jr nc, .tour
    inc a
    jr .deplacer
.haut
    ld a, [wVoyCurseur]
    and a
    jr z, .tour
    dec a
.deplacer
    ld b, a                     ; la nouvelle place
    ld a, [wVoyCurseur]
    ld c, a
    ld a, b
    ld [wVoyCurseur], a
    ld a, c                     ; l'ancienne : on l'efface
    ld d, TUILE_ESPACE
    call VoyCurseurCase
    ld a, b
    ld d, CHARVAL("<CHOIX>")
    call VoyCurseurCase
    jr .tour
.valider
    ld a, [wVoyNb]
    and a
    jr z, .tour                 ; liste vide : A ne fait rien
    call VoyFondreVersBlanc
    call VoyPartir
    ld a, VOY_PARTI
    ld [wVoyResultat], a
    ret
.annuler
    call VoyFondreVersBlanc
    call VoyRecharger           ; l'exploration revient, tout blanc
    call VoyFondreDepuisBlanc
    ret

; VoyCurseurCase : A = une place de la liste, D = la tuile -> depose la case du curseur dans la file. Rend B intact.
VoyCurseurCase:
    push bc
    add a                       ; x 2 (VOY_PAS)
    add VOY_RANGEE_LISTE
    ld c, a
    ld b, VOY_COL_CURSEUR
    ld e, VOY_ATTR_TEXTE
    call DemanderCase           ; (au plus 2 cases par appui : la file ne se remplit pas)
    pop bc
    ret

; VoyAttendre : attend la fin de l'image (comme Boucle), puis lit les touches.
VoyAttendre:
.attendre
    halt
    nop
    ldh a, [hVBlank]
    and a
    jr z, .attendre
    xor a
    ldh [hVBlank], a
    jp LireTouches

; VoyConstruire : wVoyListe = les points du heros joue, qui existent et sont decouverts (au plus VOY_MAX).
VoyConstruire:
    xor a
    ld [wVoyNb], a
    ld a, [wHerosJoue]
    ld c, a
    ld a, 1
    inc c
.decaler
    dec c
    jr z, .masque
    sla a
    jr .decaler
.masque
    ld [wVoyMasque], a
    ld hl, TablePointsVoyage
    ld b, 0                     ; le numero de ligne
.ligne
    ld a, [hl]
    cp VP_FIN
    ret z
    ld c, a
    ld a, [wVoyMasque]
    and c
    jr z, .suivant
    push hl
    push bc
    inc hl
    ld a, [hl]                  ; l'ecran
    ld [wVoyTmp], a
    call EcranExiste            ; retenue 1 = il existe (modifie AF, DE, HL)
    jr nc, .pas
    ld a, [wVoyTmp]
    call VoyageLieuConnu        ; retenue 1 = decouvert
    jr nc, .pas
    ld a, [wVoyNb]
    cp VOY_MAX
    jr nc, .pas
    ld e, a
    ld d, 0
    ld hl, wVoyListe
    add hl, de
    ld [hl], b
    ld hl, wVoyNb
    inc [hl]
.pas
    pop bc
    pop hl
.suivant
    ld de, VP_TAILLE
    add hl, de
    inc b
    jr .ligne

; VoyLigne : A = un numero de ligne de la table -> HL = son adresse. Modifie AF, DE.
VoyLigne:
    ld e, a
    ld d, 0
    ld h, d
    ld l, e
    add hl, hl                  ; x 2
    add hl, de                  ; x 3
    add hl, hl                  ; x 6 (VP_TAILLE)
    ld de, TablePointsVoyage
    add hl, de
    ret

; --- les fondus : comme transition.asm (wTrNiveau 0 = vraies couleurs, TR_NIVEAUX = blanc), mais d'un seul tenant ---

VoyFondreVersBlanc:
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier                 ; les couleurs d'origine
    xor a
    ld [wTrNiveau], a
.pas
    ld a, [wTrNiveau]
    inc a
    ld [wTrNiveau], a
    call FondrePalettes
    call DemanderPalettes
    call VoyPause
    ld a, [wTrNiveau]
    cp TR_NIVEAUX
    jr c, .pas
    ret

VoyFondreDepuisBlanc:
    ld a, TR_NIVEAUX
    ld [wTrNiveau], a
.pas
    ld a, [wTrNiveau]
    dec a
    ld [wTrNiveau], a
    call FondrePalettes
    call DemanderPalettes
    call VoyPause
    ld a, [wTrNiveau]
    and a
    jr nz, .pas
    ret

VoyPause:
    ld a, VOY_PAUSE
.image
    push af
    call VoyAttendre            ; (LireTouches change B : le compteur est dans la pile)
    pop af
    dec a
    jr nz, .image
    ret

; --- quitter ---

; VoyPartir : la liste est toute blanche. On pose ce qu'il faut a la phase PH_CHARGER de transition.asm, qui charge
; l'ecran d'arrivee, place le heros sur la case voulue (COTE_PORTE) et refait le fondu d'entree.
VoyPartir:
    ld a, [wVoyCurseur]
    ld e, a
    ld d, 0
    ld hl, wVoyListe
    add hl, de
    ld a, [hl]
    call VoyLigne
    inc hl                      ; VP_ECRAN
    ld a, [hli]
    ld [wTrDest], a
    call VoyageNoterLieu        ; (deja connu ; ne coute rien)
    ld a, [hli]
    ld [wTrArrCol], a
    ld a, [hl]
    ld [wTrArrLigne], a
    ld a, COTE_PORTE
    ld [wTrCote], a
    ld a, PH_CHARGER
    ld [wTrPhase], a
    xor a
    ld [wTrAttente], a
    ldh [hImage], a             ; le heros se tient immobile
    ldh [hAnim], a
    ld a, ETAT_TRANSITION
    ldh [hEtat], a
    ret

; VoyRecharger : B ou aucun lieu. Ecran eteint, l'ecran d'exploration revient (comme FmRecharger), tout blanc.
VoyRecharger:
    di
.attendre
    ldh a, [rLY]
    cp 144
    jr c, .attendre
    xor a
    ldh [rLCDC], a
    ldh [hFileLec], a
    ldh [hFileEcr], a
    ldh [hPalettes], a
    ld a, [wEcranNum]
    call ChargerEcran           ; le meme ecran
    call AfficherEcranEteint
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    ld a, TR_NIVEAUX
    ld [wTrNiveau], a
    call FondrePalettes
    call EnvoyerPalettes
    call PreparerPersonnages    ; le heros et les habitants reviennent
    call hCopieOAM
    xor a
    ldh [rIF], a
    ld a, %10010011
    ldh [rLCDC], a
    ei
    ret

; ============================================================
;  Dessiner la liste (ecran ETEINT : ecritures directes permises)
; ============================================================

VoyDessiner:
    di
.attendre
    ldh a, [rLY]
    cp 144
    jr c, .attendre             ; on n'eteint l'ecran que pendant la fin d'image
    xor a
    ldh [rLCDC], a
    ldh [hFileLec], a
    ldh [hFileEcr], a
    ldh [hPalettes], a
    ld hl, VoyPalettes
    ld de, wPalDecor
    ld bc, 64
    call Copier
    call VoyFond
    call VoyTextes
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    ld a, TR_NIVEAUX
    ld [wTrNiveau], a
    call FondrePalettes         ; on repart de tout blanc
    call EnvoyerPalettes
    xor a
    ldh [rIF], a
    ld a, %10010001             ; decor seul : les personnages ne s'affichent pas
    ldh [rLCDC], a
    ei
    ret

; VoyPoser : ecrit une case. B = colonne, C = rangee, D = tuile (banque video 1), E = attribut. Ecran eteint seulement.
; Rend BC, DE, HL intacts. Modifie AF.
VoyPoser:
    push hl
    ld l, c
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl                  ; 32 x rangee
    ld a, l
    add b
    ld l, a
    ld a, h
    add HIGH(CARTE_FOND)
    ld h, a
    xor a
    ldh [rVBK], a
    ld [hl], d
    inc a
    ldh [rVBK], a
    ld [hl], e
    xor a
    ldh [rVBK], a
    pop hl
    ret

; VoyFond : les 360 cases : le cadre tout autour, des espaces dedans.
VoyFond:
    ld c, 0
.rangee
    ld b, 0
.colonne
    ld hl, VoyRangees
    ld a, c
    and a
    jr z, .modele
    ld hl, VoyRangees + 3
    cp 17
    jr nz, .modele
    ld hl, VoyRangees + 6
.modele
    ld a, b
    and a
    jr z, .tuile
    inc hl
    cp 19
    jr nz, .tuile
    inc hl
.tuile
    ld d, [hl]
    ld e, VOY_ATTR_TEXTE
    call VoyPoser
    inc b
    ld a, b
    cp 20
    jr c, .colonne
    inc c
    ld a, c
    cp 18
    jr c, .rangee
    ret

VoyRangees:
    db TUILE_CADRE_HG, TUILE_CADRE_H, TUILE_CADRE_HD
    db TUILE_CADRE_G,  TUILE_ESPACE,  TUILE_CADRE_D
    db TUILE_CADRE_BG, TUILE_CADRE_B, TUILE_CADRE_BD

; VoyEcrire : HL = texte fini par 0, B = colonne, C = rangee. Rend HL derriere la fin. Modifie AF, B, D, E.
VoyEcrire:
    ld e, VOY_ATTR_TEXTE
.lettre
    ld a, [hli]
    and a
    ret z
    ld d, a
    call VoyPoser
    inc b
    jr .lettre

; VoyEcrireCentre : comme VoyEcrire, la colonne est calculee. Modifie AF, B, D, E.
VoyEcrireCentre:
    push hl
    ld b, 0
.compte
    ld a, [hli]
    and a
    jr z, .fini
    inc b
    jr .compte
.fini
    ld a, 20
    sub b
    srl a
    ld b, a
    pop hl
    jr VoyEcrire

; VoyTextes : tout ce qui s'ecrit sur le cadre. Ecran eteint.
VoyTextes:
    ld hl, VoyTexteEntete
    ld c, VOY_RANGEE_ENTETE
    call VoyEcrireCentre
    ld a, [wVoyNb]
    and a
    jr z, .vide
    xor a
    ld [wVoyTmp], a             ; la place de la liste en cours
.point
    ld a, [wVoyTmp]
    ld e, a
    ld d, 0
    ld hl, wVoyListe
    add hl, de
    ld a, [hl]
    call VoyLigne
    ld de, VP_NOM
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a                     ; le nom
    ld a, [wVoyTmp]
    add a
    add VOY_RANGEE_LISTE
    ld c, a
    ld b, VOY_COL_NOM
    call VoyEcrire
    ld a, [wVoyTmp]
    inc a
    ld [wVoyTmp], a
    ld hl, wVoyNb
    cp [hl]
    jr c, .point
    ; le curseur, sur le premier point
    ld b, VOY_COL_CURSEUR
    ld c, VOY_RANGEE_LISTE
    ld d, CHARVAL("<CHOIX>")
    ld e, VOY_ATTR_TEXTE
    call VoyPoser
    ld hl, VoyTexteInvite
    ld c, VOY_RANGEE_INVITE
    jp VoyEcrireCentre
.vide
    ld hl, VoyTexteVide1
    ld c, VOY_RANGEE_VIDE
    call VoyEcrireCentre
    ld hl, VoyTexteVide2
    ld c, VOY_RANGEE_VIDE + 2
    call VoyEcrireCentre
    ld hl, VoyTexteRetour
    ld c, VOY_RANGEE_INVITE
    jp VoyEcrireCentre

VoyTexteEntete: db "Voyage rapide", 0
VoyTexteInvite: db "<BOUTON_A> Partir <BOUTON_B> Retour", 0
VoyTexteRetour: db "<BOUTON_B> Retour", 0
VoyTexteVide1:  db "Aucun lieu connu.", 0
VoyTexteVide2:  db "Marche d'abord.", 0

; --- les palettes (4 couleurs de 2 octets) : sept blanches, puis celle de l'interface (la 7, comme fin_mission.asm) ---
MACRO VOY_RGB
    dw (\3 << 10) | (\2 << 5) | \1
ENDM

VoyPalettes:
    REPT 7
        VOY_RGB 31, 31, 31
        VOY_RGB 31, 31, 31
        VOY_RGB 31, 31, 31
        VOY_RGB 31, 31, 31
    ENDR
    VOY_RGB 31, 31, 31
    VOY_RGB 13, 22, 29
    VOY_RGB 4, 6, 13
    VOY_RGB 2, 2, 2
VoyPalettesFin:
ASSERT VoyPalettesFin - VoyPalettes == 64

; ============================================================
;  Les points de voyage : une ligne par point et par personnage
;  (qui, ecran, colonne et ligne de la case ou ses pieds se posent, nom)
;  Seuls les points dont l'ecran EXISTE et qui sont DECOUVERTS (VoyageLieuConnu) sont proposes.
;  T74 : l'eleve a le college et ses deux maisons (la case d'arrivee est celle ou le heros pose ses pieds quand il sort de la porte),
;  Rouxy a la maison de maman et le parc. Un point ne s'ouvre qu'une fois l'ecran visite a pied (ChargerEcran le note).
;  PROVISOIRE (ticket du service de l'educatrice, pas encore ecrit) : l'educatrice n'a aucune ligne, son service n'a pas d'ecran.
; ============================================================
TablePointsVoyage:
    VOYAGE_POINT HEROS_GENDARME, E_BOURG_01, 11, 11, VoyNomBrigade       ; la voiture est devant la brigade
    VOYAGE_POINT HEROS_GENDARME, E_BOURG_02, 6, 12, VoyNomRue
    VOYAGE_POINT HEROS_ELEVE, E_BOURG_01, 11, 11, VoyNomBrigade          ; 25 nov. 2026 : le village voisin, a pied (liaison BOURG-02 <-> BOURG-16)
    VOYAGE_POINT HEROS_ELEVE, E_BOURG_02, 6, 12, VoyNomRue
    VOYAGE_POINT HEROS_ELEVE, E_MOU_01, 4, 8, VoyNomPapa                  ; la rue devant chez papa (la porte est en 4-5, ligne 7)
    VOYAGE_POINT HEROS_ELEVE, E_MOU_02, 5, 9, VoyNomMaman                 ; le square devant chez maman (la porte est en 5-6, ligne 8)
    VOYAGE_POINT HEROS_ELEVE, E_MOU_05, 9, 10, VoyNomCollege              ; le parvis du college, au pied de l'allee
    VOYAGE_POINT HEROS_ELEVE, E_BOURG_13, 9, 8, VoyNomParc                ; le parc du Plessis
    VOYAGE_POINT HEROS_ROUXY, E_MOU_02, 5, 9, VoyNomMaman                 ; chez maman : le panier de Rouxy
    VOYAGE_POINT HEROS_ROUXY, E_BOURG_13, 9, 8, VoyNomParc                ; le parc
    db VP_FIN

VoyNomBrigade: db "La brigade", 0
VoyNomRue:     db "Le garage", 0
VoyNomPapa:    db "Chez papa", 0
VoyNomMaman:   db "Chez maman", 0
VoyNomCollege: db "Le collège", 0
VoyNomParc:    db "Le parc", 0
