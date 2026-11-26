; ============================================================
;  Charger un ecran depuis les donnees (ticket T07)
;
;  Un ecran vit dans une banque de ROM (6 a 8). ChargerEcran le lit et
;  prepare tout ce qu'il faut EN MEMOIRE VIVE, sans toucher a la memoire
;  video : l'en-tete, la grille de blocs, la carte de collision, les
;  personnages poses (dans la table fantome wOAM) et les copies de travail
;  des palettes. Ensuite l'appelant choisit comment dessiner :
;    - ecran eteint (demarrage) : AfficherEcranEteint ;
;    - ecran allume (changement d'ecran, T09) : il lit LireBlocCase case par
;      case et depose chaque case avec DemanderCase, puis DemanderPalettes.
;
;  Les variables de cet ecran sont declarees ici (et pas dans variables.inc)
;  pour que ce fichier reste auto-suffisant.
; ============================================================

; types de collision stockes dans wCollision : TYPE_LIBRE, TYPE_SOLIDE, TYPE_PORTE,
; TYPE_EAU (constantes.inc). Une case est bloquee si son bit 0 vaut 1 : solide (1) et
; eau (3) bloquent ; libre (0) et porte (2) ne bloquent pas. T31 : `bas` (4) a un bit 0 a zero mais n'est pas
; libre : CaseSolide (joueur.asm) l'envoie a HerosTypeBloque, qui le laisse passer a Rouxy seul.
ASSERT TYPE_LIBRE & 1 == 0
ASSERT TYPE_PORTE & 1 == 0
ASSERT TYPE_SOLIDE & 1 == 1
ASSERT TYPE_EAU & 1 == 1

DEF ECRAN_CASES EQU ECRAN_LARGEUR * ECRAN_HAUTEUR   ; 360 cases

SECTION "VariablesEcran", WRAM0
; --- l'en-tete de l'ecran courant, recopie tel quel (12 octets, memes decalages que ECRAN_...) ---
wEcranZone:         ds 1   ; numero de zone (ZONE_...)
wEcranMusique:      ds 1
wVoisinNord:        ds 1   ; numero d'ecran voisin, ou E_AUCUN
wVoisinEst:         ds 1
wVoisinSud:         ds 1
wVoisinOuest:       ds 1
wEcranPortes:       ds 2   ; adresse de la liste des portes (dans la banque wEcranBanque)
wEcranPersos:       ds 2   ; adresse de la liste des personnages poses
wEcranDeclencheurs: ds 2   ; adresse de la liste des declencheurs
; --- la grille de blocs : juste derriere l'en-tete (comme dans la ROM), 20 x 18 octets ---
wGrille:            ds ECRAN_CASES   ; numero de bloc de chaque case
; --- la carte de collision : une case = un octet = TYPE_... du bloc ; les cases occupees par un
;     personnage ou le vehicule pose valent TYPE_SOLIDE. Meme disposition que wGrille. ---
wCollision:         ds ECRAN_CASES
; (exportees pour figurer dans le fichier .sym : les tests et les tickets suivants les lisent par leur nom)
EXPORT wEcranZone, wEcranMusique, wVoisinNord, wVoisinEst, wVoisinSud, wVoisinOuest
EXPORT wEcranPortes, wEcranPersos, wEcranDeclencheurs, wGrille, wCollision
EXPORT wEcranNum, wEcranBanque, wZoneBlocs, wZoneTuiles
ASSERT wGrille - wEcranZone == ECRAN_GRILLE
ASSERT wCollision - wGrille == ECRAN_CASES

wEcranNum:          ds 1   ; numero de l'ecran courant (E_...), E_AUCUN au debut
wEcranBanque:       ds 1   ; banque de ROM ou se trouve l'ecran courant
; --- les personnages PRESENTS de l'ecran (T12) : remplis par PoserPersonnages, dessines a chaque image ---
; Une entree = PRESENT_TAILLE octets : numero de personnage (P_...), colonne, ligne (en cases),
; regard (DIR_..., comme hDirection), adresse du script (dw, 0 = aucun). Dans l'ordre du fichier d'ecran.
DEF PRESENT_TAILLE EQU 6
DEF PRESENTS_MAX EQU 9          ; 36 places de table fantome / 4 morceaux : au plus 9 personnages de 16x16
wNbPresents:        ds 1
wPresents:          ds PRESENTS_MAX * PRESENT_TAILLE
EXPORT wNbPresents, wPresents
wZoneBlocs:         ds 2   ; adresse des blocs de l'ecran courant (3 octets par bloc) : toujours wBlocsCopie (T75)
wZoneTuiles:        ds 1   ; zone dont les tuiles sont en memoire video ($FF = aucune)
; --- travail interne ---
wPoseCol:           ds 1
wPoseLigne:         ds 1
wPoseNb:            ds 1
wPoseImages:        ds 1   ; images par direction du personnage en cours (0 = sans poses)
wPoseLibres:        ds 1   ; places libres restantes dans la table fantome (de la place 4 a la place 39)
wPasse:             ds 1

; T75 : la copie, en memoire vive, de la table des blocs de la zone de l'ecran courant (ChargerEcran la remplit).
SECTION "BlocsCopie", WRAMX
wBlocsCopie: ds ZONES_BLOCS_MAX

SECTION "Ecran", ROM0

EXPORT ChargerEcran, AfficherEcranEteint, RecalculerCollision, PoserPersonnages
EXPORT LireBlocCase, AdresseGrille, AdresseCollision, InitEcran

; ------------------------------------------------------------
; InitEcran : a appeler une fois au demarrage, avant ChargerEcran.
; ------------------------------------------------------------
InitEcran:
    ld a, $FF
    ld [wZoneTuiles], a
    ld [wEcranNum], a
    ret

; ------------------------------------------------------------
; ChargerEcran : prepare l'ecran numero a (E_...) en memoire vive.
;   Entree  : a = numero d'ecran
;   Sortie  : retenue (carry) a 1 = cet ecran n'existe pas (banque 0 dans TableEcrans, ou numero hors de la table) :
;             rien n'est change ; retenue a 0 = ecran charge.
;   Fait    : en-tete + grille -> wEcranZone... wGrille ; wCollision (types + personnages) ;
;             wOAM (personnages poses, a partir de la place 4) ; wPalDecor et wPalPersos.
;   Ne fait JAMAIS : aucune ecriture en memoire video ni dans les palettes de la console,
;             aucun envoi : l'appelant dessine (AfficherEcranEteint, ou DemanderCase).
;   La banque de ROM visible est la meme avant et apres. Modifie : tout.
; ------------------------------------------------------------
ChargerEcran:
    cp NB_ECRANS_TABLE      ; au-dela de la table : pas d'ecran
    jr c, .dansLaTable
    scf
    ret
.dansLaTable
    ld b, a
    ld l, a
    ld h, 0
    add hl, hl
    ld e, b
    ld d, 0
    add hl, de              ; hl = 3 * numero
    ld de, TableEcrans
    add hl, de
    ld a, [hli]             ; banque
    and a
    jr nz, .existe
    scf                     ; banque 0 : l'ecran n'existe pas
    ret
.existe
    ld c, a
    xor a
    ld [wRelance], a        ; RELANCE : un nouvel ecran (ou une partie qui commence) remet le compteur d'indices a zero
    ld a, [hli]
    ld e, a
    ld a, [hl]
    ld d, a                 ; de = adresse de l'ecran dans sa banque
    ld a, b
    ld [wEcranNum], a
    call VoyageNoterLieu    ; T41 : l'ecran ou l'on arrive devient un lieu decouvert (rend BC, DE, HL ; modifie AF)
    ld a, c
    ld [wEcranBanque], a

    ldh a, [hBanque]
    push af                 ; la banque d'origine
    ld a, c
    call ChangerBanque
    ld h, d
    ld l, e
    ld de, wEcranZone
    ld bc, ECRAN_GRILLE + ECRAN_CASES
    call Copier             ; en-tete (12) + grille (360), d'un seul tenant
    pop af
    call ChangerBanque      ; banque d'origine

    ; T58 : les 4 bits hauts de l'octet de zone = l'accent propre a l'ecran (0 = celui de la zone).
    ; On les garde sur la pile, et wEcranZone ne contient plus que le numero de zone.
    ld a, [wEcranZone]
    ld b, a
    and $0F
    ld [wEcranZone], a
    ld a, b
    swap a
    and $0F
    push af
    ; la zone : adresse des blocs, palettes du decor
    ld a, [wEcranZone]
    call AdresseZone        ; hl = entree de la zone : tuiles, taille, blocs, palettes
    inc hl
    inc hl
    inc hl
    inc hl
    ; T75 : la table des blocs est dans la banque des tuiles de la zone : on en recopie ZONES_BLOCS_MAX octets en memoire
    ; vive (wBlocsCopie), et c'est la que le moteur la lit (wZoneBlocs).
    ld a, [hli]
    ld e, a
    ld a, [hli]
    ld d, a                 ; de = Blocs_<Zone>
    ld a, [hli]
    ld c, a
    ld a, [hl]
    ld b, a                 ; bc = Palettes_<Zone>
    push bc
    ld a, LOW(wBlocsCopie)
    ld [wZoneBlocs], a
    ld a, HIGH(wBlocsCopie)
    ld [wZoneBlocs + 1], a
    ld hl, TableBanquesZones
    ld a, [wEcranZone]
    ld c, a
    ld b, 0
    add hl, bc
    ld a, [hl]              ; la banque de cette zone
    ld h, d
    ld l, e                 ; hl = Blocs_<Zone>
    ld de, wBlocsCopie
    ld bc, ZONES_BLOCS_MAX
    call CopierLointain     ; rend la banque visible d'avant
    pop hl                  ; hl = Palettes_<Zone>
    ld de, wPalDecor
    ld bc, 64
    call Copier
    pop af                  ; T58 : accent de l'ecran
    and a
    jr z, .accentDeLaZone
    dec a
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl              ; hl = 8 * (accent - 1)
    ld de, AccentsEcran
    add hl, de
    ld de, wPalDecor + 6 * 8    ; palette de decor 6 (l'accent) : 8 octets
    ld bc, 8
    call Copier
.accentDeLaZone
    ld hl, PalettesPersos
    ld de, wPalPersos
    ld bc, 64
    call Copier
    call AccessoirePoser    ; T49 : l'accessoire du heros joue, AVANT la saison et le moment (accessoire.asm)
    call AppliquerTemps     ; T52 : couleurs de la saison et du moment (saisons.asm)

    call RecalculerCollision
    and a                   ; retenue a 0 : charge
    ret

; ------------------------------------------------------------
; AdresseZone : a = numero de zone -> hl = TableZones + 8 * zone
; (dw tuiles, dw taille des tuiles, dw blocs, dw palettes). Modifie A, DE, HL.
; ------------------------------------------------------------
AdresseZone:
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    ld de, TableZones
    add hl, de
    ret

; ------------------------------------------------------------
; RecalculerCollision : refait wCollision d'apres wGrille (le type de chaque bloc),
; puis pose les personnages (PoserPersonnages) qui bloquent leurs cases.
; A rappeler quand la presence d'un personnage change (un drapeau leve ou baisse : T12) : refait aussi
; la liste wPresents et le dessin. Modifie : tout.
; ------------------------------------------------------------
RecalculerCollision:
    ld hl, wGrille
    ld de, wCollision
    ld bc, ECRAN_CASES
.case
    push bc
    push de
    ld a, [hli]             ; numero de bloc
    push hl
    ld l, a
    ld h, 0
    ld d, h
    ld e, a
    add hl, hl
    add hl, de              ; hl = 3 * bloc
    ld a, [wZoneBlocs]
    ld e, a
    ld a, [wZoneBlocs + 1]
    ld d, a
    add hl, de
    inc hl
    inc hl                  ; 3e octet du bloc : le type
    ld a, [hl]
    pop hl
    pop de
    ld [de], a
    inc de
    pop bc
    dec bc
    ld a, b
    or c
    jr nz, .case
    ; ... et on enchaine sur les personnages

; ------------------------------------------------------------
; PoserPersonnages (T12) : lit la liste des personnages de l'ecran et en tire
;   - wPresents : la liste des personnages PRESENTS, dans l'ordre du fichier, PRESENT_TAILLE octets
;     chacun : numero de personnage (P_...), colonne, ligne, regard (DIR_..., deja converti), adresse
;     du script (dw, 0 = aucun). wNbPresents = leur nombre. C'est cette liste qu'on dessine a chaque image.
;   - leurs cases passees a TYPE_SOLIDE dans wCollision (qui doit deja contenir les types : voir
;     RecalculerCollision). Un personnage de 16x16 (il a des poses) occupe 2 x 2 cases ; la voiture,
;     les cases de ses morceaux.
;   - un premier dessin (DessinerPersonnagesEcran) : wOAM, a partir de la place 4.
; Un personnage est present si son drapeau est DR_TOUJOURS, ou si ce drapeau est leve (TesterDrapeau).
; Un personnage absent n'est ni dans wPresents, ni bloquant. Place : les places 4 a 39 de la table
; fantome (36 morceaux) et PRESENTS_MAX entrees ; un personnage qui n'y tient plus est ignore (ni
; dessine ni bloquant), les suivants aussi essaient leur chance : on ne casse jamais l'affichage.
; Modifie : tout. La banque visible est rendue.
; ------------------------------------------------------------
; le regard du fichier d'ecran (REGARD_...) devient la direction des poses (DIR_...) : haut et bas sont echanges
ASSERT DIR_BAS == REGARD_HAUT
ASSERT DIR_HAUT == REGARD_BAS
ASSERT DIR_GAUCHE == REGARD_GAUCHE
ASSERT DIR_DROITE == REGARD_DROITE

PoserPersonnages:
    xor a
    ld [wNbPresents], a
    ld a, (OAM_TAILLE / 4) - 4
    ld [wPoseLibres], a         ; places libres dans la table fantome

    ldh a, [hBanque]
    push af
    ld a, [wEcranBanque]
    call ChangerBanque
    ld a, [wEcranPersos]
    ld l, a
    ld a, [wEcranPersos + 1]
    ld h, a
.perso
    ld a, [hl]
    cp FIN
    jr z, .fini
    push hl                 ; debut de l'entree
    call .traiter
    pop hl
    ld de, PERSO_TAILLE
    add hl, de
    jr .perso
.fini
    pop af
    call ChangerBanque      ; rend la banque d'origine
    call CroisementsPoser   ; T50 : l'autre heros croise ici, s'il y en a un (croisements.asm)
    jp DessinerPersonnagesEcran

; Traite l'entree HL du fichier : present ? place ? Si oui : la liste, les cases bloquees.
.traiter
    ld a, [hl]
    ld b, a                 ; b = numero de personnage
    push hl
    ld de, 5
    add hl, de
    ld a, [hl]              ; drapeau de presence
    pop hl
    cp DR_TOUJOURS
    jr z, .present
    push hl
    push bc
    call TesterOctet        ; NZ = leve (T29 : octet de drapeau, commun ou propre)
    pop bc
    pop hl
    ret z                   ; drapeau baisse : absent
.present
    ld a, [wNbPresents]
    cp PRESENTS_MAX
    ret nc                  ; la liste est pleine
    ; combien de morceaux de table fantome ? 4 pour un personnage a poses, sinon sa liste fixe
    push hl
    ld a, b
    add a
    add a
    ld e, a
    ld d, 0
    ld hl, TablePoses + 2
    add hl, de
    ld a, [hl]              ; images par direction : 0 = pas de poses
    ld [wPoseImages], a
    ld c, 4
    and a
    jr nz, .nbConnu
    ld a, b
    add a
    ld e, a
    ld d, 0
    ld hl, TableMorceaux
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ld c, [hl]              ; nombre de morceaux de la voiture
.nbConnu
    pop hl
    ld a, [wPoseLibres]
    cp c
    ret c                   ; plus assez de place : ce personnage est ignore
    sub c
    ld [wPoseLibres], a

    ; ajouter l'entree a wPresents : code, colonne, ligne, regard, script
    push hl
    push hl
    ld a, [wNbPresents]
    ld e, a
    add a
    add e
    add a                   ; x 6 (PRESENT_TAILLE)
    ld e, a
    ld d, 0
    ld hl, wPresents
    add hl, de
    ld d, h
    ld e, l                 ; DE = la place dans wPresents
    pop hl
    ld a, [hli]             ; code
    ld [de], a
    inc de
    ld a, [hli]             ; colonne
    ld [de], a
    inc de
    ld [wPoseCol], a
    ld a, [hli]             ; ligne
    ld [de], a
    inc de
    ld [wPoseLigne], a
    ld a, [hli]             ; regard
    and 3
    cp 2
    jr nc, .regardBon       ; gauche et droite : meme numero
    xor 1                   ; haut et bas sont echanges
.regardBon
    ld [de], a
    inc de
    inc hl                  ; attitude : pas encore utilisee
    inc hl                  ; drapeau
    ld a, [hli]             ; script
    ld [de], a
    inc de
    ld a, [hl]
    ld [de], a
    ld a, [wNbPresents]
    inc a
    ld [wNbPresents], a
    pop hl

    ; les cases bloquees. Avec poses : un carre de 2 x 2 ; sinon, les cases des morceaux.
    ld a, [wPoseImages]
    and a
    jr z, .caseParMorceau
    ld a, [wPoseCol]
    ld b, a
    ld a, [wPoseLigne]
    ld c, a
    call .bloquer
    inc b
    call .bloquer
    inc c
    call .bloquer
    dec b
.bloquer                    ; (on arrive ici en tombant : 4e case, puis retour)
    push bc
    call AdresseCollision
    ld [hl], TYPE_SOLIDE
    pop bc
    ret

.caseParMorceau
    ld a, b
    add a
    ld e, a
    ld d, 0
    ld hl, TableMorceaux
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a                 ; hl = liste de morceaux de ce personnage
    ld a, [hli]
    and a
    ret z
    ld [wPoseNb], a
.morceau
    ld a, [hl]              ; decalage Y en pixels
    srl a
    srl a
    srl a
    ld b, a
    ld a, [wPoseLigne]
    add b
    ld c, a                 ; c = ligne
    inc hl
    ld a, [hl]              ; decalage X
    srl a
    srl a
    srl a
    ld b, a
    ld a, [wPoseCol]
    add b
    ld b, a                 ; b = colonne
    push hl
    call AdresseCollision
    ld [hl], TYPE_SOLIDE
    pop hl
    inc hl
    inc hl
    inc hl                  ; morceau suivant (4 octets par morceau)
    ld a, [wPoseNb]
    dec a
    ld [wPoseNb], a
    jr nz, .morceau
    ret

; ------------------------------------------------------------
; AdresseGrille : b = colonne (0-19), c = ligne (0-17) -> hl = adresse de cette case dans wGrille.
; AdresseCollision : meme chose, dans wCollision.
; Modifient A, DE, HL. B et C sont conserves.
; ------------------------------------------------------------
AdresseCollision:
    call AdresseGrille
    ld de, ECRAN_CASES
    add hl, de
    ret

AdresseGrille:
    ld a, c
    add a
    add a
    add c                   ; ligne x 5
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl              ; ligne x 20
    ld a, b
    add l
    ld l, a
    jr nc, .ok
    inc h
.ok
    ld de, wGrille
    add hl, de
    ret

; ------------------------------------------------------------
; LireBlocCase : b = colonne, c = ligne -> d = numero de tuile, e = attribut (palette) de la case,
; tels que DemanderCase les attend (b, c, d, e). B et C sont conserves. Modifie A, HL.
; ------------------------------------------------------------
LireBlocCase:
    call AdresseGrille
    ld a, [hl]              ; numero de bloc
    ld l, a
    ld h, 0
    ld d, h
    ld e, a
    add hl, hl
    add hl, de              ; 3 * bloc
    ld a, [wZoneBlocs]
    ld e, a
    ld a, [wZoneBlocs + 1]
    ld d, a
    add hl, de
    ld a, [hli]
    ld d, a                 ; tuile
    ld a, [hl]
    ld e, a                 ; palette
    ret

; ------------------------------------------------------------
; AfficherEcranEteint : dessine l'ecran charge. ECRAN ETEINT SEULEMENT (ecritures directes).
;   - charge les tuiles de la zone si ce ne sont pas deja celles de la memoire video ;
;   - ecrit les 360 cases : tuile (banque video 0), palette (banque video 1) ;
;   - envoie les palettes (wPalDecor, wPalPersos) a la console.
; Les tuiles des personnages de la base (tuile 192 et suivantes) ne dependent pas de la zone : le demarrage
; les copie une fois. Le jeu de personnages de l'ecran est charge ici (jeux_persos.asm, T22).
; Modifie : tout. Rend la banque video 0.
; ------------------------------------------------------------
AfficherEcranEteint:
    xor a
    ldh [rVBK], a
    ld a, [wEcranZone]
    ld b, a
    ld a, [wZoneTuiles]
    cp b
    jr z, .tuilesDejaLa
    ld a, b
    ld [wZoneTuiles], a
    ld hl, TableBanquesZones
    ld e, a
    ld d, 0
    add hl, de
    ld a, [hl]
    push af                 ; T23 : la banque des tuiles de cette zone (BANQUE_ZONES_...)
    ld a, b
    call AdresseZone
    ld a, [hli]
    ld e, a
    ld a, [hli]
    ld d, a                 ; de = tuiles de la zone
    ld a, [hli]
    ld c, a
    ld a, [hl]
    ld b, a                 ; bc = taille en octets
    ld h, d
    ld l, e
    ld de, $8000
    pop af
    call CopierLointain
.tuilesDejaLa
    call ChargerJeuPersos   ; T22 : le jeu de tuiles des personnages de cet ecran (banque video 0)
    xor a
    call DessinerPasse      ; numeros de tuile, banque video 0
    ld a, 1
    ldh [rVBK], a
    ld a, 1
    call DessinerPasse      ; palettes, banque video 1
    xor a
    ldh [rVBK], a
    jp EnvoyerPalettes

; Ecrit l'octet numero a (0 = tuile, 1 = palette) de chaque bloc de la grille dans la carte de fond.
DessinerPasse:
    ld [wPasse], a
    ld hl, wGrille
    ld de, CARTE_FOND
    ld b, ECRAN_HAUTEUR
.ligne
    ld c, ECRAN_LARGEUR
.case
    push bc
    push hl
    ld a, [hl]
    ld l, a
    ld h, 0
    ld b, h
    ld c, a
    add hl, hl
    add hl, bc              ; 3 * bloc
    ld a, [wZoneBlocs]
    ld c, a
    ld a, [wZoneBlocs + 1]
    ld b, a
    add hl, bc
    ld a, [wPasse]
    ld c, a
    ld b, 0
    add hl, bc
    ld a, [hl]
    ld [de], a
    inc de
    pop hl
    inc hl
    pop bc
    dec c
    jr nz, .case
    ld a, e
    add 32 - ECRAN_LARGEUR  ; la carte de fond est large de 32 cases
    ld e, a
    jr nc, .suite
    inc d
.suite
    dec b
    jr nz, .ligne
    ret
