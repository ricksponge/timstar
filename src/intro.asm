; ============================================================
;  L'intro : sept ecrans fixes entre « Commencer » et la chambre (ticket INTRO-MUSIQUE)
;  Chantier C (accueil), banque BANQUE_ACCUEIL. Inclus a la fin de src/choix.asm (main.asm est gele : un seul point d'accroche).
;
;  CONTRAT
;    - Quand : une seule fois par PARTIE NEUVE. Le titre mene a ETAT_CHOIX ; ChCharger (choix.asm, chemin T80 : un seul personnage
;      jouable) appelle IntroDemarrer, qui regarde la sauvegarde : si Timothee n'a jamais joue (SVP_JAMAIS), wChPhase = CH_INTRO ;
;      sinon (partie gardee, reprise) wChPhase = CH_LANCE : l'intro n'existe pas. Aucun etat de plus : hEtat reste ETAT_CHOIX
;      tout le temps de l'intro, et c'est la phase wChPhase = CH_INTRO qui dit « l'intro est a l'ecran ».
;    - Entree : le titre a fini son fondu : ecran allume et TOUT BLANC, decor seul (voir le contrat de titre.asm).
;    - Ce qu'on voit : une nuit etoilee, trois lignes de texte centrees (rangees 13 a 15), une ligne d'aide tout en bas.
;        1 « Il fait nuit. »   2 une etoile filante traverse le ciel (animation de 8 pas), « Oh ! Regarde ! »
;        3 « Une etoile est tombee du ciel. »   4 « Elle attend celui qui la meritera. »   5 « Timothee, c'est toi. »
;        6 « Fais des missions. Trouve les indices. »   7 « Reveille-toi ! »
;      Les textes sont dans donnees/interface/intro/textes.txt, les dessins dans dessins.txt (test_intro.py les compare a la cartouche).
;      Les etoiles du ciel scintillent (seules deux palettes changent). L'etoile tombee reste a l'ecran jusqu'au bout.
;    - Touches : A = l'ecran suivant (pendant le texte qui s'ecrit et pendant l'animation, A est ignore) ; B ou Start = passer
;      toute l'intro, des qu'elle est a l'ecran ; A sur le dernier ecran = la partie commence.
;    - Musique : MUS_INTRO part au debut (une fois, sans boucle : elle dure 15 secondes) ; elle est arretee (MUS_ARRET) quand on
;      quitte l'intro, par B/Start comme par le dernier A.
;    - Sortie : fondu vers le blanc, puis wChPhase = CH_LANCE (ecran allume et tout blanc : c'est ce que ChLancer attend, comme apres
;      le titre). La partie neuve est gardee par ChLancer (SauverPartie) : a la prochaine fois, l'intro ne revient pas.
;    - Ce qu'il laisse derriere lui : rien que des variables (wIn...). Il DETRUIT la carte de fond et les tuiles de la banque video 1
;      apres la police (comme le titre) : ChLancer redessine tout. Aucune boite, aucun carnet, aucune sauvegarde touchee.
;
;  LES PHASES (wInPhase), dans cet ordre
;    IN_CHARGE   ecran eteint : on charge les dessins, on dessine l'ecran 1, on allume tout blanc, la musique part
;    IN_ENTREE   fondu depuis le blanc
;    IN_ATTENTE  on attend A (suite), B ou Start (passer)
;    IN_TEXTE    le texte de l'ecran suivant s'ecrit, une rangee par image (par la file d'ecritures video, ecran allume)
;    IN_ANIM     l'etoile filante : 8 pas, un pas toutes les 5 images (ecran 2 seulement)
;    IN_SORTIE   fondu vers le blanc ; puis CH_LANCE
; ============================================================

DEF IN_CHARGE  EQU 0
DEF IN_ENTREE  EQU 1
DEF IN_ATTENTE EQU 2
DEF IN_TEXTE   EQU 3
DEF IN_ANIM    EQU 4
DEF IN_SORTIE  EQU 5

DEF IN_NB_ECRANS     EQU 7      ; nombre d'ecrans (de 5 a 7 : decision de l'auteur)
DEF IN_ECRAN_FILANTE EQU 1      ; l'ecran (0 = le premier) ou l'etoile filante passe
DEF IN_RANGEE_TEXTE  EQU 13     ; les trois lignes de texte : rangees 13, 14 et 15
DEF IN_RANGEE_AIDE   EQU 17
DEF IN_NB_RANGEES    EQU 4      ; les trois lignes et l'aide : ce qui s'ecrit a chaque ecran
DEF IN_PAS_ANIM      EQU 8      ; pas de l'etoile filante : de la case (15, 0) a la case (8, 7), une case a gauche et une en bas par pas
DEF IN_DUREE_PAS     EQU 4      ; images d'attente entre deux pas (un pas dure donc 5 images)
DEF IN_SCINTILLE     EQU 24     ; images entre deux changements des etoiles du ciel
DEF IN_GARDE         EQU 20     ; images pendant lesquelles les touches sont ignorees apres un ecran ou le fondu

; les palettes de decor (4 couleurs chacune) : la couleur 0 est la nuit de l'ecran titre
DEF IN_PAL_CIEL    EQU 0
DEF IN_PAL_TEXTE   EQU 1
DEF IN_PAL_ETOILEA EQU 2        ; les deux groupes d'etoiles scintillent a tour de role
DEF IN_PAL_ETOILEB EQU 3
DEF IN_PAL_GRANDE  EQU 4        ; la grande etoile et la traine
DEF IN_PAL_AIDE    EQU 5
DEF IN_ATTR_CIEL   EQU %00001000 | IN_PAL_CIEL      ; (bit 3 : tuile de la banque video 1)
DEF IN_ATTR_TEXTE  EQU %00001000 | IN_PAL_TEXTE
DEF IN_ATTR_GRANDE EQU %00001000 | IN_PAL_GRANDE
DEF IN_ATTR_AIDE   EQU %00001000 | IN_PAL_AIDE

; les tuiles : juste apres la police (banque video 1), comme celles du titre
DEF IN_TUILE0   EQU POLICE_NB_TUILES
DEF IN_T_ETOILE EQU IN_TUILE0          ; la petite etoile
DEF IN_T_POINT  EQU IN_TUILE0 + 1      ; un point lumineux
DEF IN_T_GRANDE EQU IN_TUILE0 + 2      ; la grande etoile : haut gauche, haut droite, bas gauche, bas droite
DEF IN_NB_TUILES EQU 6
ASSERT IN_TUILE0 + IN_NB_TUILES <= 256, "les dessins de l'intro debordent de la banque video 1"

SECTION "VariablesIntro", WRAMX      ; WRAM0 est plein (26 octets libres le 25 nov.) : la banque WRAMX n est jamais changee (aucun acces a rSVBK)

EXPORT wInPhase, wInEcran
wInPhase:   ds 1        ; IN_...
wInEcran:   ds 1        ; l'ecran montre (0 a IN_NB_ECRANS - 1)
wInAttente: ds 1        ; images a attendre avant la suite
wInGarde:   ds 1        ; images pendant lesquelles les touches sont ignorees
wInRangee:  ds 1        ; IN_TEXTE : la rangee qu'on ecrit (0 a IN_NB_RANGEES - 1)
wInPas:     ds 1        ; IN_ANIM : le pas de l'etoile (0 a IN_PAS_ANIM - 1)
wInScint:   ds 1        ; images avant le prochain scintillement
wInEtat:    ds 1        ; quel groupe d'etoiles est eclatant (0 : A, 1 : B)
wInRang:    ds 1        ; (travail) la rangee de la carte que InComposerRangee prepare
wInAttr:    ds 1        ; (travail) son attribut
wInLigne:   ds 20       ; (travail) les 20 tuiles de cette rangee

SECTION "Intro_accueil", ROMX, BANK[BANQUE_ACCUEIL]

; ------------------------------------------------------------
; IntroDemarrer : appelee par ChCharger, une fois la sauvegarde lue (wChHeros et wChEtat sont a jour).
; Sortie : wChPhase = CH_INTRO (partie neuve) ou CH_LANCE (partie gardee). Modifie AF, DE, HL.
; ------------------------------------------------------------
IntroDemarrer:
    ld a, [wChHeros]
    ld e, a
    ld d, 0
    ld hl, wChEtat
    add hl, de
    ld a, [hl]
    and a                       ; SVP_JAMAIS = 0 : jamais joue
    ASSERT SVP_JAMAIS == 0
    jr nz, .reprise
    xor a
    ld [wInPhase], a            ; IN_CHARGE (la memoire de travail n'est pas a zero au demarrage)
    ld a, CH_INTRO
    ld [wChPhase], a
    ret
.reprise
    ld a, CH_LANCE
    ld [wChPhase], a
    ret

; ------------------------------------------------------------
; IntroTour : un tour d'intro (un par image, appele par ChoixTour quand wChPhase = CH_INTRO). Modifie tout.
; ------------------------------------------------------------
IntroTour:
    ld a, [wInAttente]
    and a
    jr z, .agir
    dec a
    ld [wInAttente], a
    ret
.agir
    ld a, [wInPhase]
    cp IN_CHARGE
    jp z, InCharger
    cp IN_ENTREE
    jp z, InEntrer
    cp IN_SORTIE
    jp z, InSortir
    call InScintiller           ; (pas pendant les fondus : ils refont les palettes eux-memes)
    ld a, [wInPhase]
    cp IN_TEXTE
    jp z, InTexte
    cp IN_ANIM
    jp z, InAnim
    ; IN_ATTENTE : A = la suite, B ou Start = passer
    ld a, [wInGarde]
    and a
    jr z, .touches
    dec a
    ld [wInGarde], a
    ret
.touches
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_START, a
    jr nz, InPasser             ; seul Start passe toute l'intro
    and (1 << TOUCHE_A) | (1 << TOUCHE_B)
    ret z                       ; A ou B : carte suivante (jamais de coupure par accident !)
    ld a, [wInEcran]
    inc a
    cp IN_NB_ECRANS
    jr nc, InPasser             ; le dernier ecran a ete lu : la partie commence
    ld [wInEcran], a
    xor a
    ld [wInRangee], a
    ld a, IN_TEXTE
    ld [wInPhase], a
    ret

; InPasser : on quitte l'intro (B, Start, ou A sur le dernier ecran) : la musique s'arrete, le fondu vers le blanc commence.
InPasser:
    ld a, MUS_ARRET
    call LancerMusique
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier                 ; les couleurs de depart du fondu (scintillement compris)
    xor a
    ld [wTrNiveau], a
    ld [wInAttente], a
    ld a, IN_SORTIE
    ld [wInPhase], a
    ret

; ------------------------------------------------------------
; IN_CHARGE : on eteint l'ecran, on charge les dessins, on dessine le premier ecran, on rallume tout blanc.
; ------------------------------------------------------------
InCharger:
    call FermerBoite            ; par surete : la fenetre reste eteinte pendant toute l'intro
    xor a
    ld [wInEcran], a
    ld [wInEtat], a
    ld [wInRangee], a
    ld [wInPas], a
    ld [wInGarde], a
    ld a, IN_SCINTILLE
    ld [wInScint], a
    ld a, MUS_INTRO             ; la musique de l'intro : une fois, 15 secondes
    call LancerMusique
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
    ld a, 1                     ; les dessins, juste apres la police (meme banque de ROM : copie simple)
    ldh [rVBK], a
    ld hl, Tuiles_Intro
    ld de, $8000 + 16 * IN_TUILE0
    ld bc, Tuiles_IntroFin - Tuiles_Intro
    call Copier
    xor a
    ldh [rVBK], a
    ld hl, InPalettes
    ld de, wPalDecor
    ld bc, 64
    call Copier
    call InFond
    call InEtoiles
    xor a
.rangee
    ld [wInRangee], a
    call InComposerRangee
    call InPoserBrut
    ld a, [wInRangee]
    inc a
    cp IN_NB_RANGEES
    jr c, .rangee
    xor a
    ld [wInRangee], a
    ; allume tout blanc : le fondu depuis le blanc commence au tour suivant
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    ld a, TR_NIVEAUX
    ld [wTrNiveau], a
    call FondrePalettes
    call EnvoyerPalettes
    xor a
    ldh [rIF], a
    ld a, %10010001             ; decor seul : ni personnages ni fenetre
    ldh [rLCDC], a
    ei
    ld a, IN_ENTREE
    ld [wInPhase], a
    ld a, TR_PAUSE
    ld [wInAttente], a
    ret

; IN_ENTREE : fondu depuis le blanc.
InEntrer:
    ld a, [wTrNiveau]
    and a
    jr z, .fini
    dec a
    ld [wTrNiveau], a
    call FondrePalettes
    call DemanderPalettes
    ld a, TR_PAUSE
    ld [wInAttente], a
    ret
.fini
    ld a, IN_ATTENTE
    ld [wInPhase], a
    ld a, IN_GARDE
    ld [wInGarde], a            ; une touche tapee pendant le fondu ne compte pas
    ret

; IN_SORTIE : fondu vers le blanc ; a la fin, ChLancer charge la partie (wChPhase = CH_LANCE, ecran allume et tout blanc).
InSortir:
    ld a, [wTrNiveau]
    cp TR_NIVEAUX
    jr z, .fini
    inc a
    ld [wTrNiveau], a
    call FondrePalettes
    call DemanderPalettes
    ld a, TR_PAUSE
    ld [wInAttente], a
    ret
.fini
    xor a
    ld [wInPhase], a            ; (IN_CHARGE : la prochaine intro repart de son debut)
    ld a, CH_LANCE
    ld [wChPhase], a
    ret

; IN_TEXTE : une rangee de l'ecran wInEcran par image, par la file d'ecritures video.
InTexte:
    ld a, [wInRangee]
    call InComposerRangee
    call InPoserFile
    ld a, [wInRangee]
    inc a
    ld [wInRangee], a
    cp IN_NB_RANGEES
    ret c                       ; il reste des rangees
    ld a, [wInEcran]
    cp IN_ECRAN_FILANTE
    jr z, .filante
    ld a, IN_ATTENTE
    ld [wInPhase], a
    ld a, IN_GARDE
    ld [wInGarde], a
    ret
.filante
    xor a
    ld [wInPas], a
    ld a, IN_ANIM
    ld [wInPhase], a
    ret

; IN_ANIM : un pas de l'etoile filante, puis on attend IN_DUREE_PAS images.
InAnim:
    call InAnimer
    ld a, [wInPas]
    inc a
    ld [wInPas], a
    cp IN_PAS_ANIM
    jr z, .fini
    ld a, IN_DUREE_PAS
    ld [wInAttente], a
    ret
.fini
    ld a, IN_ATTENTE
    ld [wInPhase], a
    ld a, IN_GARDE
    ld [wInGarde], a
    ret

; InAnimer : le pas wInPas (0 a 7). La grande etoile (2 x 2 cases) est en (15 - pas, pas). Derriere elle, la case de son
; coin haut gauche et celle de son coin bas droit redeviennent du ciel, et celle de son coin haut droit devient un point
; (la traine). Sept ecritures au plus par image : la file en prend 32.
InAnimer:
    ld a, [wInPas]
    and a
    jr z, .dessiner
    ld d, a
    ld a, 16
    sub d
    ld b, a                     ; b = colonne de l'ancienne etoile (15 - (pas - 1))
    ld a, d
    dec a
    ld c, a                     ; c = sa rangee
    ld d, TUILE_ESPACE
    ld e, IN_ATTR_CIEL
    call DemanderCase           ; son coin haut gauche : du ciel
    inc b
    ld d, IN_T_POINT
    ld e, IN_ATTR_GRANDE
    call DemanderCase           ; son coin haut droit : un point de la traine
    inc c
    ld d, TUILE_ESPACE
    ld e, IN_ATTR_CIEL
    call DemanderCase           ; son coin bas droit : du ciel (son coin bas gauche est recouvert par la nouvelle etoile)
.dessiner
    ld a, [wInPas]
    ld c, a                     ; c = rangee
    ld a, 15
    sub c
    ld b, a                     ; b = colonne
    ld d, IN_T_GRANDE
    ld e, IN_ATTR_GRANDE
    call DemanderCase           ; haut gauche
    inc b
    inc d
    call DemanderCase           ; haut droite
    dec b
    inc c
    inc d
    call DemanderCase           ; bas gauche
    inc b
    inc d
    jp DemanderCase             ; bas droite

; InScintiller : toutes les IN_SCINTILLE images, les deux groupes d'etoiles echangent leur eclat (deux palettes). Modifie tout.
InScintiller:
    ld a, [wInScint]
    dec a
    ld [wInScint], a
    ret nz
    ld a, IN_SCINTILLE
    ld [wInScint], a
    ld a, [wInEtat]
    xor 1
    ld [wInEtat], a
    ld hl, InPalBrillant
    ld de, InPalTerne
    jr z, .poser                ; etat 0 : le groupe A brille, le B est terne
    ld hl, InPalTerne
    ld de, InPalBrillant
.poser
    push de
    ld a, IN_PAL_ETOILEA
    call TiPoserPalette
    pop hl
    ld a, IN_PAL_ETOILEB
    call TiPoserPalette
    jp DemanderPalettes

; ------------------------------------------------------------
;  Dessiner
; ------------------------------------------------------------

; InFond : les 360 cases en ciel (ECRAN ETEINT). Modifie tout.
InFond:
    ld c, 0
.rangee
    ld b, 0
.colonne
    ld d, TUILE_ESPACE
    ld e, IN_ATTR_CIEL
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

; InEtoiles : les etoiles du ciel (ECRAN ETEINT). Chaque ligne de la table : colonne, rangee, tuile, palette. Modifie tout.
InEtoiles:
    ld hl, InTableEtoiles
.etoile
    ld a, [hli]
    cp $FF
    ret z
    ld b, a
    ld a, [hli]
    ld c, a
    ld a, [hli]
    ld d, a
    ld a, [hli]
    or %00001000                ; banque video 1
    ld e, a
    call TiPoser
    jr .etoile

; InComposerRangee : prepare la rangee A (0 a 2 : les lignes de texte de l'ecran wInEcran ; 3 : l'aide) : wInLigne (20 tuiles,
; le texte centre), wInRang (la rangee de la carte), wInAttr. Modifie tout.
InComposerRangee:
    ld c, a                     ; c = la rangee demandee
    cp 3
    jr z, .aide
    add IN_RANGEE_TEXTE
    ld [wInRang], a
    ld a, IN_ATTR_TEXTE
    ld [wInAttr], a
    ld a, [wInEcran]
    add a
    ld e, a
    ld d, 0
    ld hl, InEcrans
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a                     ; hl = le texte de l'ecran
    ld a, c
    call InCherche              ; hl = sa ligne numero c
    jr InCentrer
.aide
    ld a, IN_RANGEE_AIDE
    ld [wInRang], a
    ld a, IN_ATTR_AIDE
    ld [wInAttr], a
    ld hl, InTexteAide
    ld a, [wInEcran]
    cp IN_NB_ECRANS - 1
    jr nz, InCentrer
    ld hl, InTexteAideFin
    ; (on continue dans InCentrer)

; InCentrer : HL = une ligne (finie par 0 ou TXT_LIGNE) -> wInLigne : 20 tuiles, la ligne au milieu, le reste du ciel. Modifie tout.
InCentrer:
    push hl
    ld b, 0                     ; b = longueur de la ligne
.mesure
    ld a, [hli]
    and a
    jr z, .vider
    cp TXT_LIGNE
    jr z, .vider
    inc b
    jr .mesure
.vider
    ld hl, wInLigne
    ld c, 20
    ld a, TUILE_ESPACE
.espace
    ld [hli], a
    dec c
    jr nz, .espace
    ld a, 20
    sub b
    srl a                       ; (20 - longueur) / 2 cases vides a gauche
    ld e, a
    ld d, 0
    ld hl, wInLigne
    add hl, de
    ld d, h
    ld e, l                     ; de = ou ecrire
    pop hl
.copier
    ld a, [hli]
    and a
    ret z
    cp TXT_LIGNE
    ret z
    ld [de], a
    inc de
    jr .copier

; InCherche : HL = un texte de plusieurs lignes, A = un numero -> HL = cette ligne (une ligne vide s'il n'y en a pas autant). Modifie AF, B, HL.
InCherche:
    and a
    ret z
    ld b, a
.boucle
    ld a, [hli]
    and a
    jr z, .vide
    cp TXT_LIGNE
    jr nz, .boucle
    dec b
    jr nz, .boucle
    ret
.vide
    ld hl, InTexteVide
    ret

; InPoserBrut : wInLigne -> la carte, rangee wInRang (ECRAN ETEINT : ecritures directes). Modifie AF, BC, DE, HL.
InPoserBrut:
    ld hl, wInLigne
    ld a, [wInRang]
    ld c, a
    ld a, [wInAttr]
    ld e, a
    ld b, 0
.case
    ld d, [hl]
    inc hl
    call TiPoser
    inc b
    ld a, b
    cp 20
    jr c, .case
    ret

; InPoserFile : wInLigne -> la carte par la file d'ecritures video (ecran allume). 20 cases : la file en prend 32 par image.
InPoserFile:
    ld b, 0
.case
    ld hl, wInLigne
    ld e, b
    ld d, 0
    add hl, de
    ld d, [hl]
    ld a, [wInAttr]
    ld e, a
    ld a, [wInRang]
    ld c, a
    call DemanderCase           ; (file pleine : la case n'est pas ecrite ; avec 20 par image cela n'arrive pas)
    inc b
    ld a, b
    cp 20
    jr c, .case
    ret

; ------------------------------------------------------------
;  Les textes (donnees/interface/intro/textes.txt ; tools/tests/test_intro.py verifie que la cartouche dit la meme chose)
; ------------------------------------------------------------
EXPORT InEcrans
InEcrans:
    dw InTexteEcran1, InTexteEcran2, InTexteEcran3, InTexteEcran4, InTexteEcran5, InTexteEcran6, InTexteEcran7
InEcransFin:
ASSERT (InEcransFin - InEcrans) / 2 == IN_NB_ECRANS, "InEcrans : un texte par ecran"

EXPORT InTexteEcran1, InTexteEcran2, InTexteEcran3, InTexteEcran4, InTexteEcran5, InTexteEcran6, InTexteEcran7
EXPORT InTexteAide, InTexteAideFin
InTexteEcran1:
    db "Il fait nuit.", TXT_LIGNE
    db "Le ciel est plein", TXT_LIGNE
    db "d'étoiles.", 0
InTexteEcran2:
    db "Oh ! Regarde !", 0
InTexteEcran3:
    db "Une étoile est", TXT_LIGNE
    db "tombée du ciel.", 0
InTexteEcran4:
    db "Elle attend un", TXT_LIGNE
    db "vrai explorateur", TXT_LIGNE
    db "pour la trouver.", 0
InTexteEcran5:
    db "Timothée,", TXT_LIGNE
    db "c'est toi.", TXT_LIGNE
    db "Tu vas au collège.", 0
InTexteEcran6:
    db "Parle à ta famille,", TXT_LIGNE
    db "explore le collège", TXT_LIGNE
    db "et trouve l'étoile !", 0
InTexteEcran7:
    db "Réveille-toi !", 0
InTexteAide:
    db "A suite  Start fin", 0
InTexteAideFin:
    db "A pour commencer", 0
InTexteVide:
    db 0

; ------------------------------------------------------------
;  Le ciel : les etoiles (colonne, rangee, tuile, palette ; $FF finit la liste)
;  Rien ne se pose sur le chemin de l'etoile filante (les cases dont colonne + rangee va de 15 a 17, rangees 0 a 8).
; ------------------------------------------------------------
InTableEtoiles:
    db  2,  1, IN_T_ETOILE, IN_PAL_ETOILEA
    db  5,  0, IN_T_POINT,  IN_PAL_ETOILEB
    db  1,  4, IN_T_POINT,  IN_PAL_ETOILEA
    db  4,  3, IN_T_ETOILE, IN_PAL_ETOILEB
    db  7,  5, IN_T_POINT,  IN_PAL_ETOILEA
    db  2,  7, IN_T_ETOILE, IN_PAL_ETOILEA
    db  5,  8, IN_T_POINT,  IN_PAL_ETOILEB
    db  1, 10, IN_T_ETOILE, IN_PAL_ETOILEB
    db  6, 10, IN_T_POINT,  IN_PAL_ETOILEA
    db  9,  1, IN_T_POINT,  IN_PAL_ETOILEA
    db 11,  0, IN_T_ETOILE, IN_PAL_ETOILEB
    db 12,  2, IN_T_POINT,  IN_PAL_ETOILEB
    db 10,  3, IN_T_ETOILE, IN_PAL_ETOILEA
    db  9,  5, IN_T_POINT,  IN_PAL_ETOILEB
    db 18,  1, IN_T_ETOILE, IN_PAL_ETOILEA
    db 17,  4, IN_T_POINT,  IN_PAL_ETOILEB
    db 19,  6, IN_T_ETOILE, IN_PAL_ETOILEB
    db 16,  8, IN_T_POINT,  IN_PAL_ETOILEA
    db 18, 10, IN_T_ETOILE, IN_PAL_ETOILEA
    db 13,  9, IN_T_POINT,  IN_PAL_ETOILEB
    db 11,  7, IN_T_POINT,  IN_PAL_ETOILEA
    db $FF

; ------------------------------------------------------------
;  Les palettes (couleur 0 = la nuit de l'ecran titre, pour que le fond soit d'un seul tenant)
; ------------------------------------------------------------
InPalettes:
    ASSERT IN_PAL_CIEL == 0 && IN_PAL_TEXTE == 1 && IN_PAL_ETOILEA == 2 && IN_PAL_ETOILEB == 3 && IN_PAL_GRANDE == 4 && IN_PAL_AIDE == 5
    ; 0 : le ciel (la tuile vide)
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 3, 6, 14
    TI_RGB 3, 6, 14
    TI_RGB 3, 6, 14
    ; 1 : le texte (la police ecrit avec la couleur 2) : creme
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 31, 31, 31
    TI_RGB 31, 30, 24
    TI_RGB 2, 2, 2
    ; 2 et 3 : les etoiles du ciel (eclatantes au depart pour A, ternes pour B)
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 31, 31, 31
    TI_RGB 22, 24, 31
    TI_RGB 2, 2, 2
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 14, 17, 28
    TI_RGB 8, 11, 22
    TI_RGB 2, 2, 2
    ; 4 : la grande etoile et la traine : creme, or, orange
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 31, 31, 26
    TI_RGB 31, 24, 6
    TI_RGB 24, 11, 2
    ; 5 : la ligne d'aide : bleu pale, discret
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 12, 15, 24
    TI_RGB 14, 18, 27
    TI_RGB 2, 2, 2
    ; 6 et 7 : de la nuit unie
    REPT 8
        TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    ENDR
InPalettesFin:
ASSERT InPalettesFin - InPalettes == 64

InPalBrillant:
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 31, 31, 31
    TI_RGB 22, 24, 31
    TI_RGB 2, 2, 2
InPalTerne:
    TI_RGB TI_NUIT_R, TI_NUIT_V, TI_NUIT_B
    TI_RGB 14, 17, 28
    TI_RGB 8, 11, 22
    TI_RGB 2, 2, 2

; ------------------------------------------------------------
;  Les dessins (donnees/interface/intro/dessins.txt) : un chiffre par pixel, 0 le fond, 1 a 3 les couleurs de la palette
; ------------------------------------------------------------
EXPORT Tuiles_Intro, Tuiles_IntroFin
Tuiles_Intro:
    ; la petite etoile
    dw `00000000
    dw `00020000
    dw `00020000
    dw `02212200
    dw `00020000
    dw `00020000
    dw `00000000
    dw `00000000
    ; le point (traine)
    dw `00000000
    dw `00000000
    dw `00000000
    dw `00011000
    dw `00011000
    dw `00000000
    dw `00000000
    dw `00000000
    ; la grande etoile, haut gauche
    dw `00000003
    dw `00000003
    dw `00000032
    dw `00000032
    dw `00000321
    dw `00033321
    dw `03322221
    dw `32222211
    ; la grande etoile, haut droite
    dw `30000000
    dw `30000000
    dw `23000000
    dw `23000000
    dw `12300000
    dw `12333000
    dw `12222330
    dw `11222223
    ; la grande etoile, bas gauche
    dw `32222211
    dw `03322221
    dw `00033321
    dw `00000321
    dw `00000032
    dw `00000032
    dw `00000003
    dw `00000003
    ; la grande etoile, bas droite
    dw `11222223
    dw `12222330
    dw `12333000
    dw `12300000
    dw `23000000
    dw `23000000
    dw `30000000
    dw `30000000
Tuiles_IntroFin:
ASSERT (Tuiles_IntroFin - Tuiles_Intro) / 16 == IN_NB_TUILES, "Tuiles_Intro : IN_NB_TUILES tuiles"
