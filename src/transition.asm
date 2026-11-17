; ============================================================
;  Changer d'ecran par les bords, avec fondu (ticket T09)
;
;  Quand le heros est au bord de l'ecran et continue dans cette direction :
;    - il y a un voisin (et son ecran existe) : on passe a l'etat TRANSITION ;
;    - sinon le bord le bloque (DeplacerUnPixel ne le laisse pas sortir).
;
;  L'etat TRANSITION (EtatTransition) enchaine trois phases, une action par
;  « pas » de TR_PAUSE + 1 images :
;    PH_SORTIE  : fondu vers le BLANC par les palettes, en 4 pas (niveau 1 a 4).
;                 Les palettes d'origine sont gardees dans wPalSauve ; wPalDecor et
;                 wPalPersos recoivent la version eclaircie, puis DemanderPalettes.
;    PH_CHARGER : en UNE seule fois, ecran ETEINT (blanc sur Game Boy Color, comme la fin du
;                 fondu : pas de flash) : ChargerEcran, heros replace (PlacerHeros),
;                 AfficherEcranEteint, palettes tout en blanc, personnages de l'ancien
;                 ecran remplaces par ceux du nouveau, ecran rallume.
;    PH_ENTREE  : fondu inverse en 4 pas (niveau 3 a 0 : le niveau 0 rend les vraies couleurs).
;  Puis on rend la main a l'exploration. Duree : 8 + 8 images + le chargement (~0,3 s).
;  La file d'ecritures video n'est pas utilisee pendant le chargement (ecran eteint : ecritures
;  directes) ; on la vide avant d'eteindre.
;
;  T10 (portes, interieurs) reprend ce mecanisme : il lui suffit de remplir wTrDest (numero d'ecran
;  d'arrivee), puis d'appeler LancerTransition (ou de regler le mode de placement, voir PlacerHeros).
; ============================================================

DEF PH_SORTIE   EQU 0
DEF PH_CHARGER  EQU 1
DEF PH_ENTREE   EQU 2
DEF TR_NIVEAUX  EQU 4       ; nombre de pas d'un fondu (niveau 0 = couleurs vraies, 4 = tout blanc)
DEF TR_PAUSE    EQU 1       ; images d'attente entre deux pas (un pas dure donc 2 images)
DEF TR_PROFONDEUR EQU 8     ; recherche de place : nombre de pas vers l'interieur de l'ecran
DEF TR_PAS_PROF   EQU 4     ; ... de 4 pixels chacun

SECTION "VariablesTransition", WRAM0
wTrPhase:    ds 1   ; PH_SORTIE, PH_CHARGER ou PH_ENTREE
wTrNiveau:   ds 1   ; niveau de fondu actuel (0 = normal, TR_NIVEAUX = blanc)
wTrAttente:  ds 1   ; images a attendre avant la prochaine action
wTrDest:     ds 1   ; numero de l'ecran d'arrivee (E_...)
wTrCote:     ds 1   ; cote par lequel le heros est sorti (DIR_HAUT, DIR_DROITE, DIR_BAS, DIR_GAUCHE)
wTrMul:      ds 1   ; travail du fondu : TR_NIVEAUX - niveau
wTrLo:       ds 1
wTrHi:       ds 1
wTrR:        ds 1
wTrG:        ds 1
wTrB:        ds 1
wTrFixe:     ds 1   ; placement : octet bas de l'adresse HRAM de la coordonnee fixee au bord
wTrVarie:    ds 1   ; ... et de celle qu'on fait varier le long du bord
wTrDepart:   ds 1   ; ... valeur de la coordonnee fixe au bord (0 ou maximum)
wTrSens:     ds 1   ; ... pas vers l'interieur (+4 ou -4)
wTrMax:      ds 1   ; ... maximum de la coordonnee qui varie
wTrV0:       ds 1   ; ... sa valeur d'origine (la meme position le long du bord)
wTrD:        ds 1   ; ... ecart essaye
wTrProf:     ds 1   ; ... pas vers l'interieur restants
wPalSauve:   ds 128 ; palettes d'origine de l'ecran (decor puis personnages) pendant un fondu
ASSERT wPalPersos == wPalDecor + 64    ; les deux copies de travail se suivent : 128 octets d'un tenant
EXPORT wTrPhase, wTrNiveau, wTrDest, wTrCote, wPalSauve

SECTION "Transition", ROM0
EXPORT DetecterBord, EtatTransition, LancerTransition, PlacerHeros, FondrePalettes, EcranExiste

; ------------------------------------------------------------
; DetecterBord : appelee a chaque image par l'etat EXPLORATION.
; Si le heros est au bord et pousse la croix vers ce bord, et que le voisin de ce cote existe,
; lance la transition. Pas de transition tant que la boite de dialogue est ouverte.
;   Sortie : retenue a 1 = transition lancee (le heros ne doit pas avancer cette image).
; ------------------------------------------------------------
DetecterBord:
    ldh a, [hBoite]
    and a
    jr nz, .non
    ldh a, [hTouches]
    ld b, a
    bit TOUCHE_DROITE, b
    jr z, .pasDroite
    ldh a, [hJoueurX]
    cp X_MAX
    jr c, .pasDroite
    ld a, [wVoisinEst]
    ld c, DIR_DROITE
    call .essayer
    ret c
.pasDroite
    bit TOUCHE_GAUCHE, b
    jr z, .pasGauche
    ldh a, [hJoueurX]
    and a
    jr nz, .pasGauche
    ld a, [wVoisinOuest]
    ld c, DIR_GAUCHE
    call .essayer
    ret c
.pasGauche
    bit TOUCHE_HAUT, b
    jr z, .pasHaut
    ldh a, [hJoueurY]
    and a
    jr nz, .pasHaut
    ld a, [wVoisinNord]
    ld c, DIR_HAUT
    call .essayer
    ret c
.pasHaut
    bit TOUCHE_BAS, b
    jr z, .non
    ldh a, [hJoueurY]
    cp Y_MAX
    jr c, .non
    ld a, [wVoisinSud]
    ld c, DIR_BAS
    jr .essayer
.non
    and a                   ; retenue a 0
    ret
; a = numero du voisin, c = cote. Lance la transition s'il y a un voisin dont l'ecran existe.
.essayer
    cp E_AUCUN
    jr z, .non
    push af
    call EcranExiste
    jr c, .existe
    pop af
    jr .non
.existe
    pop af
    jr LancerTransition

; ------------------------------------------------------------
; EcranExiste : a = numero d'ecran -> retenue a 1 si TableEcrans a une banque pour lui.
; Modifie AF, DE, HL.
; ------------------------------------------------------------
EcranExiste:
    cp NB_ECRANS_TABLE
    jr nc, .non
    ld l, a
    ld h, 0
    ld e, a
    ld d, 0
    add hl, hl
    add hl, de              ; 3 * numero
    ld de, TableEcrans
    add hl, de
    ld a, [hl]              ; banque : 0 = pas d'ecran
    and a
    jr z, .non
    scf
    ret
.non
    and a
    ret

; ------------------------------------------------------------
; LancerTransition : a = ecran d'arrivee (E_...), c = cote de sortie (DIR_...).
; Garde les palettes d'origine, passe a l'etat TRANSITION. Retourne avec la retenue a 1
; (pour que DetecterBord dise « lancee »). Modifie tout.
; ------------------------------------------------------------
LancerTransition:
    ld [wTrDest], a
    ld a, c
    ld [wTrCote], a
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    xor a
    ld [wTrPhase], a        ; PH_SORTIE
    ld [wTrNiveau], a
    ld [wTrAttente], a
    ld a, ETAT_TRANSITION
    ldh [hEtat], a
    scf
    ret

; ------------------------------------------------------------
; EtatTransition : la routine de l'etat TRANSITION (un tour par image).
; ------------------------------------------------------------
EtatTransition:
    ld a, [wTrAttente]
    and a
    jr z, .agir
    dec a
    ld [wTrAttente], a
    ret
.agir
    ld a, [wTrPhase]
    and a
    jr z, .sortie
    dec a
    jp z, ChargerNouvelEcran    ; PH_CHARGER
    ; PH_ENTREE : on rend les couleurs, un niveau apres l'autre
    ld a, [wTrNiveau]
    and a
    jr z, .fini
    dec a
    ld [wTrNiveau], a
    jr .fondre
.fini
    xor a
    ldh [hEtat], a          ; ETAT_EXPLORATION : le heros repart
    ret
.sortie
    ld a, [wTrNiveau]
    cp TR_NIVEAUX
    jr z, .finSortie
    inc a
    ld [wTrNiveau], a
.fondre
    call FondrePalettes
    call DemanderPalettes
    ld a, TR_PAUSE
    ld [wTrAttente], a
    ret
.finSortie
    ld a, PH_CHARGER
    ld [wTrPhase], a        ; les palettes blanches sont parties : au tour suivant, on charge
    ret

; ------------------------------------------------------------
; ChargerNouvelEcran : la phase PH_CHARGER, d'un seul tenant, ecran eteint.
; ------------------------------------------------------------
ChargerNouvelEcran:
    di
.fin_d_image
    ldh a, [rLY]
    cp 144
    jr c, .fin_d_image      ; on n'eteint l'ecran que pendant la fin d'image
    xor a
    ldh [rLCDC], a          ; ecran eteint (blanc)
    ldh [hFileLec], a       ; plus rien ne passe par la file ni les demandes de palettes
    ldh [hFileEcr], a
    ldh [hPalettes], a
    ld a, [wTrDest]
    call ChargerEcran       ; en memoire vive seulement (l'ecran existe : DetecterBord l'a verifie)
    call PlacerHeros
    call AfficherEcranEteint    ; tuiles (si la zone change), cases, palettes vraies
    ld hl, wPalDecor        ; les vraies palettes du nouvel ecran, gardees pour le fondu d'entree...
    ld de, wPalSauve
    ld bc, 128
    call Copier
    ld a, TR_NIVEAUX
    ld [wTrNiveau], a
    call FondrePalettes     ; ... et on repart de tout blanc
    call EnvoyerPalettes
    call PreparerPersonnages    ; le heros a sa nouvelle place dans la table fantome
    call hCopieOAM          ; ecran eteint : copie directe permise
    xor a
    ldh [rIF], a
    ld a, %10010011
    ldh [rLCDC], a          ; ecran rallume : decor + personnages du nouvel ecran
    ld a, PH_ENTREE
    ld [wTrPhase], a
    ld a, TR_PAUSE
    ld [wTrAttente], a
    ei
    ret

; ------------------------------------------------------------
; PlacerHeros : replace le heros du cote OPPOSE a celui par lequel il est sorti (wTrCote),
; a la meme position le long du bord, pour que le mouvement continue sans a-coup.
; Si la place n'est pas libre dans le nouvel ecran (wCollision deja chargee), prend la place libre
; la plus proche le long du bord ; s'il n'y en a aucune, recule vers l'interieur par pas de 4 pixels
; (au plus TR_PROFONDEUR fois) et recommence.
; Si rien n'est libre (ne doit pas arriver avec des ecrans valides), le heros reste a la derniere place essayee.
; Modifie tout.
; ------------------------------------------------------------
PlacerHeros:
    ld a, [wTrCote]
    cp DIR_DROITE
    jr z, .sortiEst
    cp DIR_GAUCHE
    jr z, .sortiOuest
    cp DIR_HAUT
    jr z, .sortiNord
    ; sorti par le sud : arrive en haut (Y = 0), X varie
    ld a, LOW(hJoueurY)
    ld [wTrFixe], a
    ld a, LOW(hJoueurX)
    ld [wTrVarie], a
    xor a
    ld [wTrDepart], a
    ld a, TR_PAS_PROF
    ld [wTrSens], a
    ld a, X_MAX
    jr .regle
.sortiNord                  ; arrive en bas
    ld a, LOW(hJoueurY)
    ld [wTrFixe], a
    ld a, LOW(hJoueurX)
    ld [wTrVarie], a
    ld a, Y_MAX
    ld [wTrDepart], a
    ld a, -TR_PAS_PROF
    ld [wTrSens], a
    ld a, X_MAX
    jr .regle
.sortiEst                   ; arrive a gauche (X = 0), Y varie
    ld a, LOW(hJoueurX)
    ld [wTrFixe], a
    ld a, LOW(hJoueurY)
    ld [wTrVarie], a
    xor a
    ld [wTrDepart], a
    ld a, TR_PAS_PROF
    ld [wTrSens], a
    ld a, Y_MAX
    jr .regle
.sortiOuest                 ; arrive a droite
    ld a, LOW(hJoueurX)
    ld [wTrFixe], a
    ld a, LOW(hJoueurY)
    ld [wTrVarie], a
    ld a, X_MAX
    ld [wTrDepart], a
    ld a, -TR_PAS_PROF
    ld [wTrSens], a
    ld a, Y_MAX
.regle
    ld [wTrMax], a
    ld a, [wTrVarie]
    ld c, a
    ldh a, [c]
    ld [wTrV0], a           ; la position le long du bord : on la garde
    ld a, TR_PROFONDEUR
    ld [wTrProf], a
.profondeur
    ld a, [wTrFixe]
    ld c, a
    ld a, [wTrDepart]       ; (modifiee a chaque tour : on avance vers l'interieur)
    ldh [c], a
    call ChercherLeLongDuBord
    ret c
    ld a, [wTrDepart]
    ld hl, wTrSens
    add [hl]
    ld [wTrDepart], a
    ld hl, wTrProf
    dec [hl]
    jr nz, .profondeur
    ret                     ; rien de libre (ne doit pas arriver) : le heros reste ou il est

; ------------------------------------------------------------
; ChercherLeLongDuBord : la coordonnee fixe est reglee ; essaie la coordonnee qui varie a
; wTrV0, puis V0+1, V0-1, V0+2, V0-2... jusqu'a trouver une place libre (EstLibre).
;   Sortie : retenue a 1 = place trouvee (le heros y est) ; retenue a 0 = rien, coordonnee remise a V0.
; ------------------------------------------------------------
ChercherLeLongDuBord:
    xor a
    ld [wTrD], a
.pas
    ld a, [wTrD]
    ld b, a
    ld a, [wTrV0]
    add b
    jr c, .pasPlus          ; depasse 255
    ld b, a
    ld a, [wTrMax]
    cp b
    jr c, .pasPlus          ; au-dela du maximum
    ld a, b
    call .essayer
    ret c
.pasPlus
    ld a, [wTrD]
    ld b, a
    ld a, [wTrV0]
    sub b
    jr c, .pasMoins         ; sous zero
    call .essayer
    ret c
.pasMoins
    ld a, [wTrD]
    inc a
    ld [wTrD], a
    ld b, a
    ld a, [wTrMax]
    cp b
    jr nc, .pas             ; on s'arrete quand l'ecart depasse le maximum
    ; rien : on remet la coordonnee d'origine
    ld a, [wTrVarie]
    ld c, a
    ld a, [wTrV0]
    ldh [c], a
    and a                   ; retenue a 0
    ret
; a = valeur a essayer pour la coordonnee qui varie. Retenue a 1 si le heros peut s'y tenir.
.essayer
    ld b, a
    ld a, [wTrVarie]
    ld c, a
    ld a, b
    ldh [c], a
    ldh a, [hJoueurX]
    ld b, a
    ldh a, [hJoueurY]
    ld c, a
    call EstLibre
    jr nz, .occupe
    scf
    ret
.occupe
    and a
    ret

; ------------------------------------------------------------
; FondrePalettes : refait wPalDecor et wPalPersos (128 octets) a partir de wPalSauve, eclaircies
; vers le blanc selon wTrNiveau : 0 = identiques, TR_NIVEAUX = tout blanc.
; Chaque canal (rouge, vert, bleu : 5 bits) devient 31 - (31 - canal) * (4 - niveau) / 4.
; Un travail de la boucle (pas de la fin d'image). Modifie tout.
; ------------------------------------------------------------
FondrePalettes:
    ld a, [wTrNiveau]
    ld b, a
    ld a, TR_NIVEAUX
    sub b
    ld [wTrMul], a
    ld hl, wPalSauve
    ld de, wPalDecor
    ld b, 64                ; 64 couleurs
.couleur
    ld a, [hli]
    ld [wTrLo], a
    ld a, [hli]
    ld [wTrHi], a
    push hl
    push de
    push bc
    ld a, [wTrLo]
    and %00011111           ; rouge
    call FondreCanal
    ld [wTrR], a
    ld a, [wTrLo]
    swap a
    and $0F
    srl a                   ; bits 5 a 7 du octet bas = vert (bits 0 a 2)
    ld c, a
    ld a, [wTrHi]
    and 3
    add a
    add a
    add a                   ; bits 0 et 1 de l'octet haut = vert (bits 3 et 4)
    or c
    call FondreCanal
    ld [wTrG], a
    ld a, [wTrHi]
    srl a
    srl a
    and %00011111           ; bleu
    call FondreCanal
    ld [wTrB], a
    pop bc
    pop de
    ; on recompose : octet bas = rouge + (vert bas) x 32 ; octet haut = vert haut + bleu x 4
    ld a, [wTrG]
    and 7
    swap a
    add a
    ld hl, wTrR
    or [hl]
    ld [de], a
    inc de
    ld a, [wTrG]
    srl a
    srl a
    srl a
    ld c, a
    ld a, [wTrB]
    add a
    add a
    or c
    ld [de], a
    inc de
    pop hl
    dec b
    jr nz, .couleur
    ret

; A = un canal (0-31) -> A = ce canal eclairci selon wTrMul. Modifie C, E.
FondreCanal:
    cpl
    and %00011111           ; 31 - canal
    ld e, a
    ld a, [wTrMul]
    ld c, a
    xor a
    inc c
.mul
    dec c
    jr z, .fin
    add e                   ; (31 - canal) x wTrMul
    jr .mul
.fin
    srl a
    srl a                   ; / 4
    cpl
    and %00011111           ; 31 - le resultat
    ret
