; ============================================================
;  L'ecran de fin de mission (ticket T19)
;
;  `fin_mission` (missions.asm) calcule l'appreciation puis appelle LancerFinMission : l'etat passe a
;  ETAT_FIN_MISSION et EtatFinMission fait tout, image par image. Le joueur ne fait rien d'autre que
;  appuyer sur A. Quand l'ecran est ferme, le jeu revient a ETAT_SCRIPT : le script de la mission continue
;  derriere `fin_mission` (en general `fin`), a l'ecran ou il etait.
;
;  CONTRAT (ce dont T20, T21 et T22 ont besoin)
;    - Entree : la commande de script `fin_mission`. Rien d'autre ne lance cet ecran. Au moment du lancement,
;      wMissionNiveau (1 a 3) est la note de CETTE fois, wFmMission le numero de la mission qui vient de finir.
;    - Sortie : ETAT_SCRIPT, wScriptAttente = SCA_RIEN, plus de parleur : le script reprend a la commande suivante.
;      L'ecran d'exploration est recharge (ChargerEcran sur wEcranNum), le heros n'a pas bougé.
;    - Touche A : pendant l'apparition (etoiles, textes), A montre tout de suite ; puis A ferme l'ecran
;      (la garde FM_GARDE ignore le A tape trop tot). Aucune autre touche.
;    - Sauvegarde (T21) : l'annonce « Partie sauvegardee. » ira dans la zone reservee (rangee FM_RANGEE_RESERVE, palette
;      FM_PAL_RESERVE, revelee avec le bilan) ; le moment de sauvegarder est celui de FmFermer (le joueur a vu l'appreciation
;      et vient d'appuyer sur A). Le coffre surprise (jalon 2) prendra la meme zone (rangees 14 et 15).
;
;  L'ECRAN (20 x 18 cases, tout en tuiles de la police, banque video 1 ; ecran eteint pendant qu'on le dessine) :
;    rangee 0 et 17 : le cadre de la boite de dialogue, tout autour
;    rangee 1       : « Mission terminee »
;    rangee 3       : le titre de la mission
;    rangees 5 et 6 : trois etoiles de 16 x 16 pixels (tuiles TUILE_ETOILE_xx). Il y en a autant d'allumees (or) que de niveau ;
;                     les autres restent grises. Une etoile est « allumee » en changeant sa PALETTE : la palette k
;                     (k = 0, 1, 2) colore l'etoile k.
;    rangee 8       : le texte du niveau : « Excellent travail », « Bon travail » ou « Travail correct » (doc 02, 3.5)
;    rangees 10 a 13: Marchand et sa phrase de bilan (3 lignes au plus), propre a la mission et au niveau
;    T94 : pour l'ELEVE (Timothee), les rangees 5 a 10 (etoiles, niveau, nom) ne sont PAS dessinees : aucun score, aucune signature
;    d'adulte (docs/README.md). Il lit le bilan seul (ce qu'il a fait), rangees FM_RANGEE_BILAN_ELEVE a +2. Les autres heros : inchange.
;    rangees 14, 15 : RESERVEES (indice gagne, « Partie sauvegardee. », coffre surprise)
;    rangee 16      : l'invite « (A) Continuer », qui clignote
;  Tout ce qui apparait apres coup (texte du niveau, bilan, invite) est dessine des le debut avec une palette
;  TOUTE BLANCHE (invisible) ; on le montre en changeant sa palette : aucune ecriture en memoire video pendant l'animation,
;  seulement des envois de palettes (DemanderPalettes), comme le fondu.
;
;  Les phases (wFmPhase), dans cet ordre (inc passe de l'une a la suivante) :
;    FM_SORTIE   fondu vers le blanc de l'ecran d'exploration (4 pas)
;    FM_CHARGE   ecran eteint : on dessine l'ecran de fin, palettes de depart (etoiles grises, textes caches)
;    FM_ENTREE   fondu depuis le blanc
;    FM_ETOILES  les etoiles gagnees s'allument une a une
;    FM_TEXTE    le niveau, puis le bilan, puis l'invite apparaissent
;    FM_ATTENTE  on attend A (l'invite clignote)
;    FM_FERME    fondu vers le blanc
;    FM_RECHARGE ecran eteint : l'ecran d'exploration est recharge ; les personnages reviennent
;    FM_REENTREE fondu depuis le blanc, puis on rend la main au script
;  Le decor est seul a l'ecran (le bit des personnages du registre LCDC est eteint) pendant tout l'ecran de fin.
; ============================================================

DEF FM_SORTIE   EQU 0
DEF FM_CHARGE   EQU 1
DEF FM_ENTREE   EQU 2
DEF FM_ETOILES  EQU 3
DEF FM_TEXTE    EQU 4
DEF FM_ATTENTE  EQU 5
DEF FM_FERME    EQU 6
DEF FM_RECHARGE EQU 7
DEF FM_REENTREE EQU 8

; le rythme (en images : 60 par seconde)
DEF FM_DELAI_ETOILES EQU 20     ; avant la premiere etoile
DEF FM_DELAI_ETOILE  EQU 26     ; entre deux etoiles
DEF FM_DELAI_TEXTE   EQU 26     ; entre le niveau, le bilan et l'invite
DEF FM_GARDE         EQU 16     ; images pendant lesquelles A est ignore une fois tout apparu
DEF FM_CLIGNOTE      EQU 24     ; images entre deux changements de l'invite

; la place de chaque chose a l'ecran (rangees de la carte)
DEF FM_RANGEE_ENTETE  EQU 1
DEF FM_RANGEE_TITRE   EQU 3
DEF FM_RANGEE_ETOILES EQU 5     ; et 6
DEF FM_RANGEE_NIVEAU  EQU 8
DEF FM_RANGEE_NOM     EQU 10
DEF FM_RANGEE_BILAN   EQU 11    ; 11, 12, 13
DEF FM_RANGEE_BILAN_ELEVE EQU 8   ; T94 : l'eleve n'a ni etoiles ni niveau ni nom : son bilan monte (8, 9, 10)
DEF FM_RANGEE_RESERVE EQU 14    ; 14 et 15 : indice, sauvegarde, coffre (plus tard)
DEF FM_RANGEE_INVITE  EQU 16
DEF FM_COL_ETOILE0    EQU 3     ; colonne de la premiere etoile ; les suivantes : + 6

; les palettes du decor de cet ecran (le jeu les refait toutes en revenant a l'exploration)
DEF FM_PAL_NIVEAU  EQU 3        ; (0, 1 et 2 : les etoiles) le texte du niveau, en brun dore
DEF FM_PAL_BILAN   EQU 4        ; la phrase de bilan
DEF FM_PAL_NOM     EQU 5        ; le nom de Marchand, en brun dore
DEF FM_PAL_RESERVE EQU FM_PAL_BILAN    ; la zone reservee (rangees 14 et 15) apparait avec le bilan
DEF FM_PAL_INVITE  EQU 6
DEF FM_PAL_TEXTE   EQU 7        ; l'interface : cadre, en-tete, titre
DEF FM_ATTR_TEXTE  EQU %00001000 | FM_PAL_TEXTE    ; (bit 3 : tuile de la banque video 1)

; T65 : ce code vit en banque 1 ; les textes d'une mission peuvent etre en banque 1 OU dans la seconde banque des missions. On ne
; peut pas lire une autre banque que la sienne : les pointeurs, le titre et le bilan sont copies (CopierLointain, banque 0) dans
; ces tampons, et c'est la copie que l'on ecrit sur l'ecran. Un titre fait 18 caracteres et un 0 ; un bilan 3 lignes de 18,
; deux separateurs et un 0 : 57 octets ; le tampon en a 60.
DEF FM_TABLE_TAILLE  EQU MT_ETAPES                   ; titre (2 octets) + 3 bilans (6) : le debut de la table des textes
DEF FM_TAMPON_TAILLE EQU 60

SECTION "VariablesFinMission", WRAM0
wFmPhase:     ds 1       ; FM_...
wFmAttente:   ds 1       ; images a attendre avant la prochaine action
wFmMission:   ds 1       ; numero de la mission qui vient de finir
wFmEtoile:    ds 1       ; etoiles deja allumees
wFmRevele:    ds 1       ; etape de l'apparition des textes (0 : niveau, 1 : bilan, 2 : invite)
wFmGarde:     ds 1       ; images a attendre avant d'accepter A
wFmClignote:  ds 1       ; images avant le prochain changement de l'invite
wFmVisible:   ds 1       ; 1 = l'invite est visible
wFmTextes:    ds 2       ; adresse des textes de la mission (dans la banque wFmBanque)
wFmBanque:    ds 1       ; T65 : leur banque (MISSIONS_BANQUE ou BANQUE_MISSIONS_SUITE, MissionTextes)
wFmTable:     ds FM_TABLE_TAILLE   ; T65 : copie des pointeurs de titre et de bilans (le code est en banque 1, les textes peuvent etre en banque 32)
wFmTampon:    ds FM_TAMPON_TAILLE  ; T65 : copie du titre, puis du bilan, que FmEcrireCentre / FmEcrireChaine lisent

SECTION "FinMissionLancer", ROM0

EXPORT LancerFinMission, EtatFinMission, wFmPhase, wFmMission, wFmGarde

; ------------------------------------------------------------
; LancerFinMission : A = le numero de la mission qui vient de finir (wMissionNiveau est deja rempli).
; Lance l'ecran de fin : fondu de l'ecran d'exploration, puis tout le reste, dans EtatFinMission. Modifie tout.
; ------------------------------------------------------------
LancerFinMission:
    ld [wFmMission], a
    ld a, BRUIT_MISSION         ; BRUITAGES : le petit jingle de mission reussie (une fois : cette routine ne tourne qu'une fois par mission)
    call DemanderBruitage
    call FermerBoite
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier                 ; les palettes d'origine, pour le fondu
    xor a                       ; FM_SORTIE
    ld [wFmPhase], a
    ld [wTrNiveau], a
    ld [wFmAttente], a
    ldh [hImage], a             ; le gendarme se tient immobile
    ldh [hAnim], a
    ld a, ETAT_FIN_MISSION
    ldh [hEtat], a
    ret

; ------------------------------------------------------------
; EtatFinMission : l'etat « fin de mission » (un tour par image). Le code est dans la banque 1.
; ------------------------------------------------------------
EtatFinMission:
    ldh a, [hBanque]
    push af
    ld a, BANK(FinMissionTour)
    call ChangerBanque
    call FinMissionTour
    pop af
    jp ChangerBanque

; ============================================================
;  Banque 1 : le code et les textes de l'ecran
; ============================================================
SECTION "FinMission", ROMX, BANK[1]

FinMissionTour:
    ld a, [wFmPhase]
    cp FM_ATTENTE
    jp z, FmAttente
    cp FM_ETOILES
    jr c, .suite
    cp FM_TEXTE + 1
    jr nc, .suite
    ldh a, [hTouchesNouvelles]  ; pendant l'apparition : A montre tout de suite
    bit TOUCHE_A, a
    jp nz, FmToutMontrer
.suite
    ld a, [wFmAttente]
    and a
    jr z, .agir
    dec a
    ld [wFmAttente], a
    ret
.agir
    ld a, [wFmPhase]
    cp FM_SORTIE
    jp z, FmFondreSortie
    cp FM_CHARGE
    jp z, FmCharger
    cp FM_ENTREE
    jp z, FmFondreEntree
    cp FM_ETOILES
    jp z, FmEtoile
    cp FM_TEXTE
    jp z, FmTexte
    cp FM_FERME
    jp z, FmFondreSortie
    cp FM_RECHARGE
    jp z, FmRecharger
    jp FmFondreEntree           ; FM_REENTREE

; --- les fondus : comme transition.asm (wTrNiveau 0 = vraies couleurs, TR_NIVEAUX = blanc) ---

; Fondu vers le blanc, un niveau a chaque pas ; a la fin, phase suivante (SORTIE -> CHARGE, FERME -> RECHARGE).
FmFondreSortie:
    ld a, [wTrNiveau]
    cp TR_NIVEAUX
    jr z, .fini
    inc a
    ld [wTrNiveau], a
    call FondrePalettes
    call DemanderPalettes
    ld a, TR_PAUSE
    ld [wFmAttente], a
    ret
.fini
    ld a, [wFmPhase]
    inc a
    ld [wFmPhase], a
    ret

; Fondu depuis le blanc ; a la fin : ENTREE -> ETOILES ; REENTREE -> on rend la main au script.
FmFondreEntree:
    ld a, [wTrNiveau]
    and a
    jr z, .fini
    dec a
    ld [wTrNiveau], a
    call FondrePalettes
    call DemanderPalettes
    ld a, TR_PAUSE
    ld [wFmAttente], a
    ret
.fini
    ld a, [wFmPhase]
    cp FM_REENTREE
    jr z, FmTerminer
    inc a                       ; FM_ETOILES
    ld [wFmPhase], a
    ld a, FM_DELAI_ETOILES
    ld [wFmAttente], a
    xor a
    ld [wFmEtoile], a
    ld [wFmRevele], a
    ret

; Retour au script : il reprend a la commande qui suit `fin_mission`.
FmTerminer:
    ld a, ETAT_SCRIPT
    ldh [hEtat], a
    xor a                       ; SCA_RIEN
    ld [wScriptAttente], a
    ld a, SCRIPT_RIEN
    ld [wScriptParleur], a      ; la liste des presents a ete refaite : plus de parleur
    ret

; --- l'apparition ---

; FmPoserPalette : A = numero de palette (0 a 7), HL = ses 4 couleurs (8 octets) -> wPalDecor. Modifie tout.
FmPoserPalette:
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

; Une etoile gagnee s'allume (palette or) toutes les FM_DELAI_ETOILE images.
FmEtoile:
    call FmEstEleve
    jr z, .fini                 ; T94 : l'eleve n'a aucune etoile (ni score) : on passe directement au texte
    ld a, [wFmEtoile]
    ld b, a
    ld a, [wMissionNiveau]
    cp b
    jr z, .fini                 ; autant d'etoiles que de niveau
    jr c, .fini
    ld a, b
    ld hl, FmPaletteOr
    call FmPoserPalette
    call DemanderPalettes
    ld a, [wFmEtoile]
    inc a
    ld [wFmEtoile], a
    ld a, FM_DELAI_ETOILE
    ld [wFmAttente], a
    ret
.fini
    ld a, FM_TEXTE
    ld [wFmPhase], a
    xor a
    ld [wFmRevele], a
    ld a, FM_DELAI_TEXTE
    ld [wFmAttente], a
    ret

; Le niveau, puis le bilan (et la zone reservee), puis l'invite apparaissent.
FmTexte:
    ld a, [wFmRevele]
    and a
    jr z, .niveau
    dec a
    jr z, .bilan
    ld hl, FmPaletteInterface   ; l'invite
    ld a, FM_PAL_INVITE
    call FmPoserPalette
    call DemanderPalettes
    jr FmPret
.niveau
    ld hl, FmPaletteBrun
    ld a, FM_PAL_NIVEAU
    call FmPoserPalette
    jr .suite
.bilan
    ld hl, FmPaletteInterface
    ld a, FM_PAL_BILAN
    call FmPoserPalette
    ld hl, FmPaletteBrun
    ld a, FM_PAL_NOM
    call FmPoserPalette
.suite
    call DemanderPalettes
    ld a, [wFmRevele]
    inc a
    ld [wFmRevele], a
    ld a, FM_DELAI_TEXTE
    ld [wFmAttente], a
    ret

; A pendant l'apparition : tout est montre d'un coup.
FmToutMontrer:
    xor a
    ld [wFmEtoile], a
.etoile
    ld a, [wFmEtoile]
    ld b, a
    ld a, [wMissionNiveau]
    cp b
    jr z, .texte
    jr c, .texte
    ld a, b
    ld hl, FmPaletteOr
    call FmPoserPalette
    ld a, [wFmEtoile]
    inc a
    ld [wFmEtoile], a
    jr .etoile
.texte
    ld hl, FmPaletteBrun
    ld a, FM_PAL_NIVEAU
    call FmPoserPalette
    ld hl, FmPaletteBrun
    ld a, FM_PAL_NOM
    call FmPoserPalette
    ld hl, FmPaletteInterface
    ld a, FM_PAL_BILAN
    call FmPoserPalette
    ld hl, FmPaletteInterface
    ld a, FM_PAL_INVITE
    call FmPoserPalette
    call DemanderPalettes
    ; ... et on enchaine

; Tout est a l'ecran : on attend A. L'invite clignote.
FmPret:
    ld a, FM_ATTENTE
    ld [wFmPhase], a
    ld a, FM_GARDE
    ld [wFmGarde], a
    ld a, FM_CLIGNOTE
    ld [wFmClignote], a
    ld a, 1
    ld [wFmVisible], a
    xor a
    ld [wFmAttente], a
    ret

; FM_ATTENTE : A ferme l'ecran (apres la garde) ; sinon l'invite clignote.
FmAttente:
    ld a, [wFmGarde]
    and a
    jr z, .touche
    dec a
    ld [wFmGarde], a
    jr .clignote
.touche
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_A, a
    jr nz, FmFermer
.clignote
    ld a, [wFmClignote]
    dec a
    ld [wFmClignote], a
    ret nz
    ld a, FM_CLIGNOTE
    ld [wFmClignote], a
    ld a, [wFmVisible]
    xor 1
    ld [wFmVisible], a
    ld hl, FmPaletteCachee
    jr z, .poser
    ld hl, FmPaletteInterface
.poser
    ld a, FM_PAL_INVITE
    call FmPoserPalette
    jp DemanderPalettes

; Le joueur a vu son appreciation et appuie sur A : on ferme. (T21 : sauvegarder ici.)
; T25 : deux points d'accroche, dans cet ordre (routines en banque 0, vides pour l'instant) :
;   SauverFinMission (sauvegarde.asm, T28) : la partie est gardee ; CoffreFinMission (coffre.asm, T46) : retenue 1 =
;   le coffre prend la main : la scene ferme tout (fondu, exploration, retour au script), voir coffre.asm.
FmFermer:
    call SauverFinMission
    call CoffreFinMission
    ret c                       ; le coffre (T46) a pris la main : il recharge l'exploration et rend la main au script
    ld hl, FmPaletteInterface   ; l'invite redevient visible avant le fondu
    ld a, FM_PAL_INVITE
    call FmPoserPalette
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    xor a
    ld [wTrNiveau], a
    ld [wFmAttente], a
    ld a, FM_FERME
    ld [wFmPhase], a
    ret

; ============================================================
;  Dessiner l'ecran de fin (ecran ETEINT : ecritures directes permises)
; ============================================================

; FM_CHARGE : on eteint, on dessine, on rallume tout blanc.
FmCharger:
    di
.attendre
    ldh a, [rLY]
    cp 144
    jr c, .attendre             ; on n'eteint l'ecran que pendant la fin d'image
    xor a
    ldh [rLCDC], a
    ldh [hFileLec], a           ; plus rien ne passe par la file ni les demandes de palettes
    ldh [hFileEcr], a
    ldh [hPalettes], a
    ld hl, FmPalettesDepart
    ld de, wPalDecor
    ld bc, 64
    call Copier
    call FmFond
    call FmTextes
    ld hl, wPalDecor            ; les couleurs d'arrivee du fondu...
    ld de, wPalSauve
    ld bc, 128
    call Copier
    ld a, TR_NIVEAUX
    ld [wTrNiveau], a
    call FondrePalettes         ; ... et on repart de tout blanc
    call EnvoyerPalettes
    xor a
    ldh [rIF], a
    ld a, %10010001             ; decor seul : les personnages ne s'affichent pas
    ldh [rLCDC], a
    ei
    ld a, FM_ENTREE
    ld [wFmPhase], a
    ld a, TR_PAUSE
    ld [wFmAttente], a
    ret

; FM_RECHARGE : on eteint, on remet l'ecran d'exploration, on rallume tout blanc.
FmRecharger:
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
    call ChargerEcran           ; (le meme ecran : la liste des presents est refaite d'apres les drapeaux)
    call AfficherEcranEteint
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    ld a, TR_NIVEAUX
    ld [wTrNiveau], a
    call FondrePalettes
    call EnvoyerPalettes
    call PreparerPersonnages    ; le gendarme et les habitants reviennent
    call hCopieOAM              ; ecran eteint : copie directe permise
    xor a
    ldh [rIF], a
    ld a, %10010011
    ldh [rLCDC], a
    ei
    ld a, FM_REENTREE
    ld [wFmPhase], a
    ld a, TR_PAUSE
    ld [wFmAttente], a
    ret

; FmPoser : ecrit une case. B = colonne, C = rangee, D = tuile (banque video 1), E = attribut.
; Ecran eteint seulement. Rend BC, DE, HL intacts. Modifie AF.
FmPoser:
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

; FmFond : les 360 cases : le cadre tout autour, des espaces dedans (palette de l'interface).
FmFond:
    ld c, 0
.rangee
    ld b, 0
.colonne
    call FmTuileCadre
    ld e, FM_ATTR_TEXTE
    call FmPoser
    inc b
    ld a, b
    cp 20
    jr c, .colonne
    inc c
    ld a, c
    cp 18
    jr c, .rangee
    ret

; FmTuileCadre : B = colonne, C = rangee -> D = la tuile (coin, bord ou espace). Modifie AF, HL.
FmTuileCadre:
    ld hl, FmRangees
    ld a, c
    and a
    jr z, .modele               ; rangee 0 : le haut
    ld hl, FmRangees + 3
    cp 17
    jr nz, .modele
    ld hl, FmRangees + 6        ; rangee 17 : le bas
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

FmRangees:
    db TUILE_CADRE_HG, TUILE_CADRE_H, TUILE_CADRE_HD
    db TUILE_CADRE_G,  TUILE_ESPACE,  TUILE_CADRE_D
    db TUILE_CADRE_BG, TUILE_CADRE_B, TUILE_CADRE_BD

; FmEcrireChaine : HL = texte (octets de la police) fini par 0 ou TXT_LIGNE, B = colonne, C = rangee, E = attribut.
; Rend HL derriere la fin et A = ce qui l'a fini (0 = fin du texte, TXT_LIGNE = une autre ligne suit). Modifie AF, B, D, HL.
FmEcrireChaine:
.lettre
    ld a, [hli]
    and a
    ret z
    cp TXT_LIGNE
    ret z
    ld d, a
    call FmPoser
    inc b
    jr .lettre

; FmEcrireCentre : comme FmEcrireChaine, mais la ligne est centree (la colonne B est calculee). Modifie AF, B, D, HL.
FmEcrireCentre:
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
    jr FmEcrireChaine

; FmCopierTexte (T65) : HL = un pointeur (2 octets) de wFmTable. Copie le texte qu'il designe, pris dans la banque wFmBanque,
; dans wFmTampon (FM_TAMPON_TAILLE octets : un texte plus court est suivi de ce qui le suit en ROM, sans importance : on s'arrete au 0).
; Modifie tout.
FmCopierTexte:
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ld de, wFmTampon
    ld bc, FM_TAMPON_TAILLE
    ld a, [wFmBanque]
    jp CopierLointain

; FmEstEleve (T94) : Z si le heros joue est l'eleve (Timothee). Il n'a AUCUNE appreciation : pas d'etoile, pas de niveau, pas de
; signature d'adulte (docs/README.md) ; les autres heros gardent l'ecran du gendarme. Ne modifie que A.
FmEstEleve:
    ld a, [wHerosJoue]
    cp HEROS_ELEVE
    ret

; FmTextes : tout ce qui s'ecrit sur le cadre. Ecran eteint.
FmTextes:
    ; l'en-tete
    ld hl, FmTexteEntete
    ld c, FM_RANGEE_ENTETE
    ld e, FM_ATTR_TEXTE
    call FmEcrireCentre
    ; les textes de la mission : wFmTextes, dans la banque wFmBanque (T65). On copie la table (titre et bilans), puis le titre.
    ld a, [wFmMission]
    call MissionTextes          ; HL = les textes de la mission, A = leur banque
    ld [wFmBanque], a
    ld a, l
    ld [wFmTextes], a
    ld a, h
    ld [wFmTextes + 1], a
    ld a, [wFmBanque]
    ld de, wFmTable
    ld bc, FM_TABLE_TAILLE
    call CopierLointain         ; wFmTable = MT_TITRE, MT_BILAN (les pointeurs, dans la banque des textes)
    ld hl, wFmTable             ; MT_TITRE : adresse du titre
    call FmCopierTexte          ; wFmTampon = le titre
    ld hl, wFmTampon
    ld c, FM_RANGEE_TITRE
    ld e, FM_ATTR_TEXTE
    call FmEcrireCentre
    call FmEstEleve
    jr z, .bilan                ; T94 : l'eleve ne voit ni etoiles, ni « Excellent travail », ni « Cheffe Marchand » (aucun score)
    ; les etoiles : trois, de 2 x 2 tuiles
    ld d, 0
.etoile
    ld a, d
    add a
    ld b, a
    add a
    add b                       ; 6 x numero
    add FM_COL_ETOILE0
    ld b, a
    ld a, d
    or %00001000                ; banque video 1, palette = le numero de l'etoile
    ld e, a
    push de
    ld c, FM_RANGEE_ETOILES
    ld d, TUILE_ETOILE_HG
    call FmPoser
    inc b
    ld d, TUILE_ETOILE_HD
    call FmPoser
    dec b
    inc c
    ld d, TUILE_ETOILE_BG
    call FmPoser
    inc b
    ld d, TUILE_ETOILE_BD
    call FmPoser
    pop de
    inc d
    ld a, d
    cp 3
    jr c, .etoile
    ; le texte du niveau (palette cachee jusqu'a son tour)
    ld a, [wMissionNiveau]
    dec a
    add a
    ld e, a
    ld d, 0
    ld hl, FmNiveaux
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ld c, FM_RANGEE_NIVEAU
    ld e, %00001000 | FM_PAL_NIVEAU
    call FmEcrireCentre
    ; Marchand et sa phrase de bilan
    ld hl, FmTexteMarchand
    ld b, 1
    ld c, FM_RANGEE_NOM
    ld e, %00001000 | FM_PAL_NOM
    call FmEcrireChaine
.bilan
    ld a, [wMissionNiveau]
    dec a
    add a
    add MT_BILAN
    ld e, a
    ld d, 0
    ld hl, wFmTable
    add hl, de                  ; le pointeur du bilan du niveau, dans la copie de la table
    call FmCopierTexte          ; wFmTampon = le bilan du niveau
    ld hl, wFmTampon
    ld c, FM_RANGEE_BILAN
    call FmEstEleve
    jr nz, .ligneBilan
    ld c, FM_RANGEE_BILAN_ELEVE
.ligneBilan
    ld b, 1
    ld e, %00001000 | FM_PAL_BILAN
    call FmEcrireChaine
    and a
    jr z, .bilanFini            ; le texte est fini
    inc c
    jr .ligneBilan
.bilanFini
    ; l'invite
    ld hl, FmTexteInvite
    ld c, FM_RANGEE_INVITE
    ld e, %00001000 | FM_PAL_INVITE
    jp FmEcrireCentre

FmTexteEntete:   db "Chose apprise !", 0
FmTexteMarchand: db "En bref :", 0          ; PIVOT : avant, le nom de la cheffe qui signe le bilan ; maintenant un mot neutre
FmTexteInvite:   db "<BOUTON_A> Continuer", 0
FmNiveaux:       dw FmTexteNiveau1, FmTexteNiveau2, FmTexteNiveau3
FmTexteNiveau1:  db "Bien vu !", 0          ; PIVOT : plus de note, les trois niveaux disent la meme chose
FmTexteNiveau2:  db "Bien vu !", 0
FmTexteNiveau3:  db "Bien vu !", 0

; --- les palettes (4 couleurs de 2 octets : rouge + vert x 32 + bleu x 1024, chaque canal de 0 a 31) ---
MACRO FM_RGB
    dw (\3 << 10) | (\2 << 5) | \1
ENDM

; blanc, bleu clair, marine, noir : la palette 7 de l'interface (donnees/palettes.txt)
FmPaletteInterface:
    FM_RGB 31, 31, 31
    FM_RGB 13, 22, 29
    FM_RGB 4, 6, 13
    FM_RGB 2, 2, 2
; le texte du niveau et le nom de Marchand : comme l'interface, mais en brun dore (le meme brun que le contour des etoiles)
FmPaletteBrun:
    FM_RGB 31, 31, 31
    FM_RGB 13, 22, 29
    FM_RGB 17, 11, 2
    FM_RGB 2, 2, 2
; une etoile gagnee : fond blanc, reflet, or, contour brun
FmPaletteOr:
    FM_RGB 31, 31, 31
    FM_RGB 31, 30, 21
    FM_RGB 30, 24, 6
    FM_RGB 17, 11, 2
; une etoile pas gagnee : gris
FmPaletteGrise:
    FM_RGB 31, 31, 31
    FM_RGB 28, 28, 28
    FM_RGB 22, 22, 22
    FM_RGB 13, 13, 13
; invisible : tout est blanc
FmPaletteCachee:
    FM_RGB 31, 31, 31
    FM_RGB 31, 31, 31
    FM_RGB 31, 31, 31
    FM_RGB 31, 31, 31

; les 8 palettes de depart : 0 a 2 etoiles grises, 3 a 6 textes caches (3 niveau, 4 bilan, 5 nom, 6 invite), 7 l'interface
FmPalettesDepart:
    REPT 3
        FM_RGB 31, 31, 31
        FM_RGB 28, 28, 28
        FM_RGB 22, 22, 22
        FM_RGB 13, 13, 13
    ENDR
    REPT 4
        FM_RGB 31, 31, 31
        FM_RGB 31, 31, 31
        FM_RGB 31, 31, 31
        FM_RGB 31, 31, 31
    ENDR
    FM_RGB 31, 31, 31
    FM_RGB 13, 22, 29
    FM_RGB 4, 6, 13
    FM_RGB 2, 2, 2
FmPalettesDepartFin:
ASSERT FmPalettesDepartFin - FmPalettesDepart == 64
