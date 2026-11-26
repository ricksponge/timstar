; ============================================================
;  Le carnet (ticket T20) : Start l'ouvre, B ou Start le ferme
;
;  COMMENT L'ECRAN EST DESSINE
;  Le carnet occupe tout l'ecran. On utilise la couche « fenetre » (la meme que la boite de
;  dialogue, carte $9C00), agrandie a tout l'ecran : WY = 0, WX = 7. Le decor n'est jamais
;  touche ; fermer le carnet = eteindre la fenetre, donc l'image revient exactement comme avant.
;    1. La page est composee dans un tampon de 20 x 18 octets en memoire de travail (wCarnetImage) :
;       aucune ecriture video, aucun temps compte, les routines de page sont de simples copies.
;    2. CarnetEnvoyer depose les 360 cases dans la file d'ecritures video (32 par image : environ
;       12 images, 0,2 s), pendant que la fenetre est ENCORE ETEINTE : le joueur ne voit jamais
;       une page a moitie dessinee.
;    3. hCarnet passe a 1 : la fin d'image (interruptions.asm) allume la fenetre plein ecran.
;  Les personnages sont caches tant que hCarnet = 1 (CarnetCacher, appelee par la boucle). Le jeu
;  les redessine a chaque image : ils reviennent tout seuls a la fermeture.
;
;  UN CARNET A QUATRE PAGES (T102 ; avant : trois, CARNET3 ; ticket T39 : la charpente ; CARNET3 : de six pages a trois, decision de l'auteur du 26 novembre 2026)
;  Une page = une routine CarnetPageN dans son fichier src/carnet/, et une ligne de TablePagesCarnet. La routine compose
;  le tampon APRES CarnetFond et CarnetReperes : elle ecrit son titre en rangee 0 (colonne 1) puis son contenu, et
;  seulement dans wCarnetImage.
;  Gauche / droite tournent la page (EtatCarnet) : wCarnetPage change, puis CarnetComposer et CarnetEnvoyer redessinent.
;  Les deux sens bouclent (page 1 a gauche depuis la 3, et l'inverse).
;  Les quatre pages (T102) : Progression (decouvertes.asm), Carte (page3.asm), Le but du jeu (but.asm), Reglages (page6.asm).
;  Retirees par CARNET3 : En cours, A moi / Reperes, Collection, Episodes (et leur rejeu), la page « Personnages » devenue
;  « Reglages ». Ce que la charpente dessine pour toutes les pages : le cadre, « B Fermer » et « n/4 » en bas.
; ============================================================

DEF CARNET_COLS       EQU 20
DEF CARNET_ROWS       EQU 18
DEF CARNET_CASES      EQU CARNET_COLS * CARNET_ROWS
DEF CARNET_NB_PAGES   EQU 4     ; T102 : quatre pages (CARNET3 en avait trois), une routine et un fichier chacune
; Les quatre pages, dans l'ordre ou gauche et droite les font tourner.
DEF CARNET_PAGE_DECOUVERTES EQU 0   ; Progression : « n sur 51 », la barre, le repere des 70 % (decouvertes.asm ; le nom de constante date de CARNET3)
DEF CARNET_PAGE_CARTE       EQU 1   ; Carte : la ville, le lieu du personnage, le « ! » (T41)
DEF CARNET_PAGE_BUT         EQU 2   ; Le but du jeu : un texte (carnet/but.asm, T102)
DEF CARNET_PAGE_REGLAGES    EQU 3   ; Options : garder, options (son, eclairs), effacer, tresor (page6.asm, T40 ; le titre reste « Réglages »)
ASSERT CARNET_NB_PAGES <= 9         ; le numero de page est affiche sur UN chiffre (« n/4 »)
DEF CARNET_CASE_NUMERO EQU CARNET_COLS * (CARNET_ROWS - 1) + 14   ; la case du chiffre, dans le tampon
DEF CARNET_ESPACE     EQU CHARVAL(" ")   ; le code de l'espace dans la police (pour couper un texte)

SECTION "VariablesCarnetHram", HRAM
hCarnet: ds 1           ; 1 = carnet ouvert et dessine (la fin d'image allume la fenetre plein ecran)

SECTION "VariablesCarnet", WRAM0
wCarnetPage:     ds 1                                   ; page affichee (CARNET_PAGE_...)
wCarnetImage:    ds CARNET_CASES                        ; le tampon : tuile de chaque case de la fenetre

SECTION "Carnet", ROM0

EXPORT InitCarnet, EssayerCarnet, OuvrirCarnet, FermerCarnet, EtatCarnet, CarnetCacher
EXPORT CarnetComposer, CarnetEnvoyer
EXPORT CarnetFond, CarnetReperes, CarnetTexte, CarnetTourner, TablePagesCarnet, TablePagesTouches, CarnetTouchesPage, CarnetPasDeTouches
EXPORT hCarnet, wCarnetPage
EXPORT wCarnetImage

; Ecrit un texte (adresse \1) dans le tampon a la colonne \2, rangee \3.
MACRO CTEXTE
    ld hl, \1
    ld b, \2
    ld c, \3
    call CarnetTexte
ENDM

; ------------------------------------------------------------
; InitCarnet : au demarrage. Carnet ferme.
; Modifie AF.
; ------------------------------------------------------------
InitCarnet:
    xor a
    ldh [hCarnet], a
    ld [wCarnetPage], a
    ret

; ------------------------------------------------------------
; EssayerCarnet : appelee a chaque image par l'etat exploration (donc jamais pendant un dialogue,
; un script ou une transition). Start nouvellement enfonce : ouvre le carnet.
;   Sortie : retenue a 1 = le carnet vient de s'ouvrir (le gendarme ne bouge pas cette image).
; Modifie tout.
; ------------------------------------------------------------
EssayerCarnet:
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_START, a
    jr nz, .ouvrir
    and a                   ; retenue a 0
    ret
.ouvrir
    call OuvrirCarnet
    scf
    ret

; ------------------------------------------------------------
; OuvrirCarnet : compose la premiere page (Decouvertes), la depose dans la fenetre (eteinte), puis passe a
; ETAT_CARNET. Attend ~12 images (comme OuvrirBoite : la file passe 32 cases par image).
; Modifie tout.
; ------------------------------------------------------------
OuvrirCarnet:
    ld a, BRUIT_CARNET              ; T61 : froissement de page
    call DemanderBruitage
    xor a
    ld [wCarnetPage], a             ; on ouvre toujours sur la premiere page
    call CarnetComposer
    call CarnetEnvoyer              ; la file est vide quand elle rend la main
    ld a, ETAT_CARNET
    ldh [hEtat], a
    ld a, 1
    ldh [hCarnet], a                ; la fin d'image allume la fenetre plein ecran
    ret

; ------------------------------------------------------------
; FermerCarnet : eteint la fenetre (a la prochaine fin d'image) et rend la main a l'exploration.
; Le decor n'a pas ete touche ; les personnages sont redessines par la boucle. Modifie A.
; ------------------------------------------------------------
FermerCarnet:
    xor a
    ldh [hCarnet], a
    ASSERT ETAT_EXPLORATION == 0
    ldh [hEtat], a
    ret

; ------------------------------------------------------------
; EtatCarnet : l'etat du carnet, appele a chaque image. B ou Start le ferme ; gauche et droite
; tournent la page. Le gendarme ne bouge pas (cet etat ne lit ni haut ni bas). Modifie tout.
; Si gauche et droite sont enfoncees la meme image, droite gagne.
; ------------------------------------------------------------
EtatCarnet:
    call CarnetTouchesPage          ; T48 : la page affichee prend ses touches d'abord
    jr nc, .touchesCarnet
    call CarnetComposer             ; elle en a pris une : on recompose la page
    jp CarnetEnvoyer
.touchesCarnet
    ldh a, [hTouchesNouvelles]
    and (1 << TOUCHE_B) | (1 << TOUCHE_START)
    jr nz, FermerCarnet
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_DROITE, a
    jr nz, .droite
    bit TOUCHE_GAUCHE, a
    ret z
    ; --- gauche : la page d'avant, et de la premiere on passe a la derniere
    ld a, [wCarnetPage]
    and a
    jr nz, .moins
    ld a, CARNET_NB_PAGES
.moins
    dec a
    jr CarnetTourner
    ; --- droite : la page d'apres, et de la derniere on revient a la premiere
.droite
    ld a, [wCarnetPage]
    inc a
    cp CARNET_NB_PAGES
    jr c, CarnetTourner
    xor a
    ; tombe sur CarnetTourner

; ------------------------------------------------------------
; CarnetTourner : affiche la page A (0 a CARNET_NB_PAGES - 1). La fenetre reste ALLUMEE : les 360
; cases passent par la file (32 par image), donc la page se remplace de haut en bas en ~12 images
; (0,2 s). Le cadre ne change pas, seul l'interieur bouge. A appeler depuis la boucle du jeu
; (CarnetEnvoyer attend la file avec halt). Modifie tout.
; ------------------------------------------------------------
CarnetTourner:
    ld [wCarnetPage], a
    call CarnetComposer
    jp CarnetEnvoyer

; ------------------------------------------------------------
; CarnetTouchesPage (T48) : donne les touches a la page affichee (TablePagesTouches), avant B, Start, gauche et droite.
;   Sortie : retenue 1 = la page a pris la touche (EtatCarnet recompose et renvoie la page) ; 0 = elle est pour le carnet.
; Modifie tout.
; ------------------------------------------------------------
CarnetTouchesPage:
    ld a, [wCarnetPage]
    cp CARNET_NB_PAGES
    jr nc, .aucune                  ; numero impossible : rien
    add a
    ld e, a
    ld d, 0
    ld hl, TablePagesTouches
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    jp hl                           ; la routine rend la retenue avec ret
.aucune
    and a
    ret

; Une routine de touches par page : retenue 1 = touche prise. Une page qui n'a rien a faire des touches pointe vers
; CarnetPasDeTouches. T40 (page 6) remplit CarnetPage6Touches, les autres pages changent leur ligne ici.
TablePagesTouches:
    ASSERT @ - TablePagesTouches == CARNET_PAGE_DECOUVERTES * 2
    dw CarnetPasDeTouches           ; Progression (decouvertes.asm) : aucune touche (T102)
    ASSERT @ - TablePagesTouches == CARNET_PAGE_CARTE * 2
    dw CarnetPage3Touches           ; Carte (page3.asm, T41)
    ASSERT @ - TablePagesTouches == CARNET_PAGE_BUT * 2
    dw CarnetPasDeTouches           ; Le but du jeu (but.asm) : aucune touche (T102)
    ASSERT @ - TablePagesTouches == CARNET_PAGE_REGLAGES * 2
    dw CarnetPage6Touches           ; Reglages (page6.asm)
    ASSERT @ - TablePagesTouches == CARNET_NB_PAGES * 2

CarnetPasDeTouches:
    and a                           ; retenue 0
    ret

; ------------------------------------------------------------
; CarnetCacher : appelee a chaque image par la boucle, apres le calcul des personnages. Carnet
; ouvert : tous les objets sont envoyes hors de l'ecran (Y = 0). Sinon : retour immediat.
; Modifie AF, B, HL.
; ------------------------------------------------------------
CarnetCacher:
    ldh a, [hCarnet]
    and a
    ret z
    ld hl, wOAM
    ld b, 40
    xor a
.objet
    ld [hl], a              ; Y = 0 : hors de l'ecran
    ld a, l
    add 4
    ld l, a
    xor a
    dec b
    jr nz, .objet
    ret

; ------------------------------------------------------------
; CarnetComposer : prepare le tampon pour la page wCarnetPage (cadre, reperes, puis le contenu de
; la page). Ne touche pas a la memoire video. Modifie tout.
; Chaque page charge elle-meme ce qu'elle affiche : la charpente ne lit aucune donnee de jeu.
; ------------------------------------------------------------
CarnetComposer:
    call CarnetFond
    call CarnetReperes
    ld a, [wCarnetPage]
    cp CARNET_NB_PAGES
    jr c, .bonnePage
    xor a                   ; garde-fou : un numero de page impossible ramene a la premiere
    ld [wCarnetPage], a
.bonnePage
    add a                   ; 2 octets par adresse
    ld e, a
    ld d, 0
    ld hl, TablePagesCarnet
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    jp hl                   ; la routine de la page rend la main avec ret

; Une page = une routine, dans son fichier src/carnet/pageN.asm. L'ordre doit suivre les
; CARNET_PAGE_... : un ASSERT avant chaque ligne refuse un oubli ou une inversion.
TablePagesCarnet:
    ASSERT @ - TablePagesCarnet == CARNET_PAGE_DECOUVERTES * 2
    dw CarnetDecouvertes    ; Progression (decouvertes.asm)
    ASSERT @ - TablePagesCarnet == CARNET_PAGE_CARTE * 2
    dw CarnetPage3          ; Carte (page3.asm)
    ASSERT @ - TablePagesCarnet == CARNET_PAGE_BUT * 2
    dw CarnetBut            ; Le but du jeu (but.asm)
    ASSERT @ - TablePagesCarnet == CARNET_PAGE_REGLAGES * 2
    dw CarnetPage6          ; Reglages (page6.asm)
    ASSERT @ - TablePagesCarnet == CARNET_NB_PAGES * 2   ; la table a exactement CARNET_NB_PAGES pages

; ------------------------------------------------------------
; CarnetReperes : ce que la charpente ecrit sur toutes les pages, dans le bord du bas :
;   colonne  1 : « B Fermer »
;   colonne 12 : « n/4 » entre deux chevrons, le rappel que gauche et droite tournent la page
; Le titre de la page, lui, est ecrit par la routine de la page (rangee 0, colonne 1).
; Modifie tout.
; ------------------------------------------------------------
CarnetReperes:
    CTEXTE TxtFermer, 1, CARNET_ROWS - 1
    CTEXTE TxtNumero, 11, CARNET_ROWS - 1
    ld a, [wCarnetPage]
    add CHARVAL("1")                        ; la page 0 s'affiche « 1 »
    ld [wCarnetImage + CARNET_CASE_NUMERO], a
    ret

TxtFermer:      db " ", SYMBOLE_BOUTON_B, " Fermer ", 0
TxtNumero:      db " « 1/", CHARVAL("0") + CARNET_NB_PAGES, " »", 0   ; l'espace de tete efface le bord sous le texte

; ------------------------------------------------------------
; CarnetFond : remplit le tampon avec le cadre (bords, interieur blanc). Modifie AF, BC, DE, HL.
; ------------------------------------------------------------
CarnetFond:
    ld de, wCarnetImage
    ld c, 0                         ; rangee
.rangee
    ld hl, RangeesBoite + 3         ; modele du milieu (dialogue.asm)
    ld a, c
    and a
    jr nz, .pasHaut
    ld hl, RangeesBoite             ; rangee 0 : bord du haut
    jr .modele
.pasHaut
    cp CARNET_ROWS - 1
    jr nz, .modele
    ld hl, RangeesBoite + 6         ; derniere rangee : bord du bas
.modele
    ld a, [hli]                     ; bord gauche
    ld [de], a
    inc de
    ld a, [hli]                     ; corps
    ld b, CARNET_COLS - 2
.corps
    ld [de], a
    inc de
    dec b
    jr nz, .corps
    ld a, [hl]                      ; bord droit
    ld [de], a
    inc de
    inc c
    ld a, c
    cp CARNET_ROWS
    jr nz, .rangee
    ret

; ------------------------------------------------------------
; CarnetTexte : ecrit un texte (octets de la police, termine par 0) dans le tampon.
;   Entree : hl = texte (ROM de la banque 0 ou WRAM), b = colonne (0-19), c = rangee (0-17)
;   Sortie : BC et HL rendus intacts. Modifie AF, DE.
; Aucun controle de debordement : le texte doit tenir dans la rangee.
; ------------------------------------------------------------
CarnetTexte:
    push bc
    push hl
    ld hl, wCarnetImage
    ld e, b
    ld d, 0
    add hl, de                      ; + colonne
    ld de, CARNET_COLS
    ld a, c
    and a
.ligne
    jr z, .pret
    add hl, de                      ; + 20 par rangee
    dec a
    jr .ligne
.pret
    ld d, h
    ld e, l                         ; de = case du tampon
    pop hl
    push hl
.copie
    ld a, [hli]
    and a
    jr z, .fin
    ld [de], a
    inc de
    jr .copie
.fin
    pop hl
    pop bc
    ret

; ------------------------------------------------------------
; CarnetEnvoyer : depose les 360 cases du tampon dans la fenetre ($9C00) par la file d'ecritures
; video, puis attend que la file soit vide. Attend quelques images (halt) : a appeler depuis la
; boucle du jeu. Modifie tout.
; ------------------------------------------------------------
CarnetEnvoyer:
    ld hl, wCarnetImage
    ld c, 0                         ; rangee
.rangee
    ld b, 0                         ; colonne
.colonne
    ld a, [hli]
    ld d, a
    call EcrireCaseBoite            ; (dialogue.asm) ligne 32 + c : la carte $9C00 ; rend BC, DE, HL
    inc b
    ld a, b
    cp CARNET_COLS
    jr nz, .colonne
    inc c
    ld a, c
    cp CARNET_ROWS
    jr nz, .rangee
.vider
    ldh a, [hFileLec]
    ld b, a
    ldh a, [hFileEcr]
    cp b
    ret z
    halt
    nop
    jr .vider
