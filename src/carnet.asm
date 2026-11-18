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
;  UN CARNET A SIX PAGES (ticket T39 : la charpente)
;  Une page = une routine CarnetPageN dans son fichier src/carnet/pageN.asm, et une ligne de
;  TablePagesCarnet. La routine compose le tampon APRES CarnetFond et CarnetReperes : elle ecrit son
;  titre en rangee 0 (colonne 1) puis son contenu, et seulement dans wCarnetImage.
;  Gauche / droite tournent la page (EtatCarnet) : wCarnetPage change, puis CarnetComposer et
;  CarnetEnvoyer redessinent. Les deux sens bouclent (page 1 a gauche depuis la 6, et l'inverse).
;  La page 6 n'est pas la derniere par hasard : l'ordre est celui de docs/v2/02, partie 8.
;  Ce que la charpente dessine pour toutes les pages : le cadre, « B Fermer » et « n/6 » en bas.
;  Ce que chaque page dessine : son titre, et son contenu quand son ticket sera ecrit.
;
;  LES DONNEES DE LA PAGE MISSIONS
;  Elles sont rangees en memoire de travail par CarnetChargerDonnees :
;    wCarnetMission  0 = aucune mission, 1 = une mission en cours
;    wCarnetTitre    titre : 2 lignes de CARNET_LIGNE octets (16 caracteres au plus chacune, finies par 0)
;    wCarnetEtape    etape en cours : 2 lignes, comme le titre
;    wCarnetNbNotes  nombre de notes (0 a 4)
;    wCarnetNotes    chaque note = 2 lignes de 16 caracteres, chacune sur CARNET_LIGNE octets
;  CarnetChargerDonnees lit la VRAIE mission en cours (missions.asm, T19) : titre, texte de l'etape, notes
;  recues. Titre, etape et chaque note tiennent sur DEUX lignes de 16 caracteres (texte coupe a un espace).
; ============================================================

DEF CARNET_COLS       EQU 20
DEF CARNET_ROWS       EQU 18
DEF CARNET_CASES      EQU CARNET_COLS * CARNET_ROWS
DEF CARNET_NB_PAGES   EQU 6     ; T39 : six pages, une routine et un fichier chacune
DEF CARNET_LIGNE      EQU 17    ; octets d'une ligne de texte rangee en WRAM : 16 caracteres + 0
DEF CARNET_MAX_NOTES  EQU 4
; Les six pages, dans l'ordre ou gauche et droite les font tourner (docs/v2/02, partie 8).
; Entre parentheses : le ticket qui ecrira le contenu de la page.
DEF CARNET_PAGE_ENCOURS     EQU 0   ; En cours : mission, etape, notes (T43 ; T20 l'a deja ecrite pour le gendarme)
DEF CARNET_PAGE_AMOI        EQU 1   ; A moi : indices, reperes, fiches, odeurs (T43)
DEF CARNET_PAGE_CARTE       EQU 2   ; Carte : la ville, le lieu du personnage, le « ! » (T41)
DEF CARNET_PAGE_COLLECTION  EQU 3   ; Collection : la grille et le detail (T48)
DEF CARNET_PAGE_EPISODES    EQU 4   ; Episodes : avancement et rejouer (T42)
DEF CARNET_PAGE_PERSONNAGES EQU 5   ; Personnages : changer, garder, options, effacer (T40)
ASSERT CARNET_NB_PAGES <= 9         ; le numero de page est affiche sur UN chiffre (« n/6 »)
DEF CARNET_CASE_NUMERO EQU CARNET_COLS * (CARNET_ROWS - 1) + 14   ; la case du chiffre, dans le tampon
DEF CARNET_ESPACE     EQU CHARVAL(" ")   ; le code de l'espace dans la police (pour couper un texte)

SECTION "VariablesCarnetHram", HRAM
hCarnet: ds 1           ; 1 = carnet ouvert et dessine (la fin d'image allume la fenetre plein ecran)

SECTION "VariablesCarnet", WRAM0
wCarnetPage:     ds 1                                   ; page affichee (CARNET_PAGE_...)
wCarnetMission:  ds 1                                   ; 0 = aucune mission, 1 = une mission en cours
wCarnetTitre:    ds CARNET_LIGNE * 2
wCarnetEtape:    ds CARNET_LIGNE * 2
wCarnetNbNotes:  ds 1
wCarnetNotes:    ds CARNET_LIGNE * 2 * CARNET_MAX_NOTES
wCarnetTmp:      ds 1                                   ; petit compteur de travail
wCarnetTextes:   ds 2                                   ; adresse des textes de la mission lue (dans la banque wCarnetBanque)
wCarnetBanque:   ds 1                                   ; T65 : la banque de ces textes (MISSIONS_BANQUE ou BANQUE_MISSIONS_SUITE)
wCarnetImage:    ds CARNET_CASES                        ; le tampon : tuile de chaque case de la fenetre

SECTION "Carnet", ROM0

EXPORT InitCarnet, EssayerCarnet, OuvrirCarnet, FermerCarnet, EtatCarnet, CarnetCacher
EXPORT CarnetChargerDonnees, CarnetComposer, CarnetEnvoyer
EXPORT CarnetFond, CarnetReperes, CarnetTexte, CarnetTourner, TablePagesCarnet, TablePagesTouches, CarnetTouchesPage, CarnetPasDeTouches
EXPORT hCarnet, wCarnetPage, wCarnetMission, wCarnetTitre, wCarnetEtape, wCarnetNbNotes, wCarnetNotes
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
; OuvrirCarnet : compose la page Missions, la depose dans la fenetre (eteinte), puis passe a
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
    ASSERT @ - TablePagesTouches == CARNET_PAGE_ENCOURS * 2
    dw CarnetPasDeTouches           ; En cours
    ASSERT @ - TablePagesTouches == CARNET_PAGE_AMOI * 2
    dw CarnetPasDeTouches           ; A moi
    ASSERT @ - TablePagesTouches == CARNET_PAGE_CARTE * 2
    dw CarnetPage3Touches           ; Carte (page3.asm, T41)
    ASSERT @ - TablePagesTouches == CARNET_PAGE_COLLECTION * 2
    dw CarnetPage4Touches           ; Collection (page4.asm, T48)
    ASSERT @ - TablePagesTouches == CARNET_PAGE_EPISODES * 2
    dw CarnetPage5Touches          ; Episodes (page5.asm, T42)
    ASSERT @ - TablePagesTouches == CARNET_PAGE_PERSONNAGES * 2
    dw CarnetPage6Touches           ; Personnages (page6.asm)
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
    ASSERT @ - TablePagesCarnet == CARNET_PAGE_ENCOURS * 2
    dw CarnetPage1          ; En cours (page1.asm)
    ASSERT @ - TablePagesCarnet == CARNET_PAGE_AMOI * 2
    dw CarnetPage2          ; A moi (page2.asm)
    ASSERT @ - TablePagesCarnet == CARNET_PAGE_CARTE * 2
    dw CarnetPage3          ; Carte (page3.asm)
    ASSERT @ - TablePagesCarnet == CARNET_PAGE_COLLECTION * 2
    dw CarnetPage4          ; Collection (page4.asm)
    ASSERT @ - TablePagesCarnet == CARNET_PAGE_EPISODES * 2
    dw CarnetPage5          ; Episodes (page5.asm)
    ASSERT @ - TablePagesCarnet == CARNET_PAGE_PERSONNAGES * 2
    dw CarnetPage6          ; Personnages (page6.asm)
    ASSERT @ - TablePagesCarnet == CARNET_NB_PAGES * 2   ; la table a exactement CARNET_NB_PAGES pages

; ------------------------------------------------------------
; CarnetReperes : ce que la charpente ecrit sur toutes les pages, dans le bord du bas :
;   colonne  1 : « B Fermer »
;   colonne 12 : « n/6 » entre deux chevrons, le rappel que gauche et droite tournent la page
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


; ------------------------------------------------------------
; CarnetCopierCoupe : copie un texte de la mission (termine par 0, 18 caracteres au plus : la limite de
; tools/missions.py) vers DEUX lignes de WRAM de CARNET_LIGNE octets chacune (16 caracteres + 0).
;   - texte de 16 caracteres ou moins : tout sur la 1re ligne, la 2e est vide ;
;   - sinon : coupe au DERNIER espace qui laisse 16 caracteres au plus sur la 1re ligne (l'espace n'est pas
;     copie), le reste va sur la 2e ligne ; sans espace, coupe a 16 caracteres.
; Les deux lignes sont d'abord remplies de 0 (rien ne reste d'un texte precedent).
;   Entree : hl = texte source (la bonne banque de ROM doit etre visible), de = 1re ligne de destination
;   Sortie : rien de rendu. Modifie AF, BC, DE, HL.
; ------------------------------------------------------------
CarnetCopierCoupe:
    push de
    push hl
    ld b, CARNET_LIGNE * 2
    xor a
.vide
    ld [de], a
    inc de
    dec b
    jr nz, .vide
    ; on cherche la coupure : B = longueur du texte, C = indice du dernier espace d'indice 16 au plus
    pop hl
    push hl
    ld b, 0
    ld c, $FF
.cherche
    ld a, [hli]
    and a
    jr z, .mesure
    cp CARNET_ESPACE
    jr nz, .pasEspace
    ld a, b
    cp CARNET_LIGNE                 ; indice 17 ou plus : trop loin pour finir la 1re ligne
    jr nc, .pasEspace
    ld c, b
.pasEspace
    inc b
    ld a, b
    cp 64                           ; garde-fou : un texte sans fin ne bloque pas le jeu
    jr nz, .cherche
.mesure
    ld a, b
    cp CARNET_LIGNE                 ; moins de 17 caracteres : une seule ligne
    jr c, .uneLigne
    ld a, c
    cp $FF
    jr nz, .coupeBon
    ld c, CARNET_LIGNE - 1          ; pas d'espace : coupe a 16 caracteres
    jr .coupeBon
.uneLigne
    ld c, $FF                       ; (indice jamais atteint)
.coupeBon
    pop hl                          ; le debut du texte
    pop de                          ; la 1re ligne
    ld b, 0                         ; indice du caractere lu
.copie
    ld a, [hli]
    and a
    ret z
    push af
    ld a, b
    cp c
    jr nz, .normal
    ; la coupure : DE passe au debut de la 2e ligne (DE = ligne + B, la 2e ligne est a ligne + CARNET_LIGNE)
    ld a, CARNET_LIGNE
    sub b
    add e
    ld e, a
    jr nc, .sansRetenue
    inc d
.sansRetenue
    pop af
    cp CARNET_ESPACE
    jr z, .suivant                  ; l'espace de coupure n'est pas copie
    jr .ecrire
.normal
    pop af
.ecrire
    ld [de], a
    inc de
.suivant
    inc b
    jr .copie

; ------------------------------------------------------------
; CarnetChargerDonnees : remplit wCarnetMission, wCarnetTitre, wCarnetEtape, wCarnetNbNotes et
; wCarnetNotes d'apres la VRAIE mission en cours (missions.asm) :
;   - aucune mission en cours (wMissionEnCours = MISSION_AUCUNE) : wCarnetMission = 0, le carnet dit « Aucune mission » ;
;   - sinon : le titre, le texte de l'etape wMissionEtape et les notes dont le bit est leve dans wMissionNotes
;     (dans l'ordre des numeros, 4 au plus) sont lus dans les textes de la mission (banque wCarnetBanque : MISSIONS_BANQUE ou BANQUE_MISSIONS_SUITE),
;     chacun coupe sur deux lignes (CarnetCopierCoupe).
; Un numero de mission sans donnees (case vide de TableMissions) compte comme « aucune mission ». Modifie tout.
; ------------------------------------------------------------
CarnetChargerDonnees:
    ; tout est d'abord vide : titre, etape, nombre de notes, notes (rien ne reste de la fois d'avant)
    ld hl, wCarnetTitre
    ld bc, wCarnetTmp - wCarnetTitre
    xor a
.vide
    ld [hli], a
    dec bc
    ld d, a
    ld a, b
    or c
    ld a, d
    jr nz, .vide
    ld [wCarnetMission], a
    ld a, [wMissionEnCours]
    cp NB_MISSIONS
    ret nc                          ; MISSION_AUCUNE ($FF), ou un numero absurde
    call MissionEntree              ; (missions.asm) hl = son entree dans TableMissions
    ld a, [hl]                      ; MI_POINTS
    and a
    ret z                           ; case vide : pas de mission
    ld a, [wMissionEnCours]
    call MissionTextes              ; T65 : hl = les textes de la mission, a = leur banque (MISSIONS_BANQUE ou la suite)
    ld [wCarnetBanque], a
    ld b, a
    ld a, 1
    ld [wCarnetMission], a
    ldh a, [hBanque]
    push af
    ld a, b
    call ChangerBanque
    call CarnetLireTextes
    pop af
    jp ChangerBanque

; CarnetLireTextes : hl = les textes de la mission, leur banque (wCarnetBanque) visible. Modifie tout.
CarnetLireTextes:
    ld a, l
    ld [wCarnetTextes], a
    ld a, h
    ld [wCarnetTextes + 1], a
    ; le titre
    call CarnetPointeur             ; hl = texte pointe par la case MT_TITRE (+ 0 : la table commence par le titre)
    ld de, wCarnetTitre
    call CarnetCopierCoupe
    ; l'etape en cours (1 a 8 : la case MT_ETAPES + 2 x (etape - 1)) ; 0 ou case vide : rien
    ld a, [wMissionEtape]
    dec a
    cp MISSION_ETAPES_MAX
    jr nc, .pasEtape
    add a
    add MT_ETAPES
    call CarnetPointeurA
    ld a, h
    or l
    jr z, .pasEtape
    ld de, wCarnetEtape
    call CarnetCopierCoupe
.pasEtape
    ; les notes : numero 0 a 3, bit k de wMissionNotes ; elles se suivent dans wCarnetNotes
    ld de, wCarnetNotes
    xor a
    ld [wCarnetTmp], a              ; numero de la note regardee
.note
    ld a, [wCarnetTmp]
    ld b, a
    ld a, [wMissionNotes]
    inc b
.decale
    dec b
    jr z, .teste
    srl a
    jr .decale
.teste
    bit 0, a
    jr z, .suivante
    ld a, [wCarnetTmp]
    add a
    add MT_NOTES
    push de
    call CarnetPointeurA
    pop de
    ld a, h
    or l
    jr z, .suivante                 ; note que la mission n'a pas
    ld a, [wCarnetNbNotes]
    cp CARNET_MAX_NOTES
    jr nc, .suivante
    inc a
    ld [wCarnetNbNotes], a
    push de
    call CarnetCopierCoupe
    pop de
    ld hl, CARNET_LIGNE * 2         ; la note suivante : 2 lignes plus loin
    add hl, de
    ld d, h
    ld e, l
.suivante
    ld a, [wCarnetTmp]
    inc a
    ld [wCarnetTmp], a
    cp MISSION_NOTES_MAX
    jr nz, .note
    ret

; CarnetPointeur : hl = le texte dont l'adresse est au debut des textes de la mission. CarnetPointeurA : A = decalage de la
; case dans la table (en octets). Rend hl = l'adresse du texte (0 = pas de texte). Modifie AF, DE, HL.
CarnetPointeur:
    xor a
CarnetPointeurA:
    ld hl, wCarnetTextes
    ld e, [hl]
    inc hl
    ld d, [hl]
    ld l, a
    ld h, 0
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ret
