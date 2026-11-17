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
;  UN CARNET A PLUSIEURS PAGES (le jalon 2 en ajoutera : indices, carte, collection...)
;  Une page = une routine qui compose le tampon (apres CarnetFond). Elles sont rangees dans
;  TablePagesCarnet. Pour ajouter une page : une routine, une ligne dans la table, et
;  CARNET_NB_PAGES + 1. Gauche/droite pour tourner : voir EtatCarnet (point d'accroche).
;
;  LES DONNEES DE LA PAGE MISSIONS
;  Elles sont rangees en memoire de travail par CarnetChargerDonnees :
;    wCarnetMission  0 = aucune mission, 1 = une mission en cours
;    wCarnetTitre    titre (16 caracteres au plus, termine par 0)
;    wCarnetEtape    etape en cours, une ligne (16 caracteres au plus)
;    wCarnetNbNotes  nombre de notes (0 a 4)
;    wCarnetNotes    chaque note = 2 lignes de 16 caracteres, chacune sur CARNET_LIGNE octets
;  >>> CarnetChargerDonnees EST PROVISOIRE : il affiche une mission d'ESSAI ecrite en dur.
;  >>> T19 doit la remplacer par la lecture de la vraie mission (voir le bloc « A REMPLACER »).
; ============================================================

DEF CARNET_COLS       EQU 20
DEF CARNET_ROWS       EQU 18
DEF CARNET_CASES      EQU CARNET_COLS * CARNET_ROWS
DEF CARNET_NB_PAGES   EQU 1     ; pour l'instant : Missions seulement
DEF CARNET_LIGNE      EQU 17    ; octets d'une ligne de texte rangee en WRAM : 16 caracteres + 0
DEF CARNET_MAX_NOTES  EQU 4
DEF CARNET_PAGE_MISSIONS EQU 0

SECTION "VariablesCarnetHram", HRAM
hCarnet: ds 1           ; 1 = carnet ouvert et dessine (la fin d'image allume la fenetre plein ecran)

SECTION "VariablesCarnet", WRAM0
wCarnetPage:     ds 1                                   ; page affichee (CARNET_PAGE_...)
wCarnetMission:  ds 1                                   ; 0 = aucune mission, 1 = une mission en cours
wCarnetTitre:    ds CARNET_LIGNE
wCarnetEtape:    ds CARNET_LIGNE
wCarnetNbNotes:  ds 1
wCarnetNotes:    ds CARNET_LIGNE * 2 * CARNET_MAX_NOTES
wCarnetTmp:      ds 1                                   ; petit compteur de travail
wEssaiMission:   ds 1                                   ; ESSAI (T19 le supprime) : 0 aucune, 1 ou 2 = mission d'essai
wCarnetImage:    ds CARNET_CASES                        ; le tampon : tuile de chaque case de la fenetre

SECTION "Carnet", ROM0

EXPORT InitCarnet, EssayerCarnet, OuvrirCarnet, FermerCarnet, EtatCarnet, CarnetCacher
EXPORT CarnetChargerDonnees, CarnetComposer, CarnetEnvoyer
EXPORT hCarnet, wCarnetPage, wCarnetMission, wCarnetTitre, wCarnetEtape, wCarnetNbNotes, wCarnetNotes
EXPORT wEssaiMission, wCarnetImage

; Ecrit un texte (adresse \1) dans le tampon a la colonne \2, rangee \3.
MACRO CTEXTE
    ld hl, \1
    ld b, \2
    ld c, \3
    call CarnetTexte
ENDM

; ------------------------------------------------------------
; InitCarnet : au demarrage. Carnet ferme ; la mission d'essai est la numero 1 (provisoire).
; Modifie AF.
; ------------------------------------------------------------
InitCarnet:
    xor a
    ldh [hCarnet], a
    ld [wCarnetPage], a
    ld a, 1
    ld [wEssaiMission], a           ; ESSAI : a supprimer avec T19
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
; EtatCarnet : l'etat du carnet, appele a chaque image. B ou Start le ferme. Le gendarme ne bouge
; pas (cet etat ne lit pas la croix). Modifie tout.
; ------------------------------------------------------------
EtatCarnet:
    ldh a, [hTouchesNouvelles]
    and (1 << TOUCHE_B) | (1 << TOUCHE_START)
    jr nz, FermerCarnet
    ; Point d'accroche (jalon 2) : TOUCHE_GAUCHE / TOUCHE_DROITE changeront wCarnetPage
    ; (modulo CARNET_NB_PAGES), puis CarnetComposer + CarnetEnvoyer redessinent la page.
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
; CarnetComposer : prepare le tampon pour la page wCarnetPage (cadre + contenu). Ne touche pas
; a la memoire video. Modifie tout.
; ------------------------------------------------------------
CarnetComposer:
    call CarnetChargerDonnees
    call CarnetFond
    ld a, [wCarnetPage]
    add a
    ld e, a
    ld d, 0
    ld hl, TablePagesCarnet
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    jp hl                   ; la routine de la page rend la main avec ret

; Une page = une routine. L'ordre suit CARNET_PAGE_... Ajouter ici les pages du jalon 2.
TablePagesCarnet:
    dw CarnetPageMissions   ; CARNET_PAGE_MISSIONS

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
; La page MISSIONS
;
;   rangee  0 : onglet « Missions » dans le bord du haut
;   rangee  2 : « Mission en cours »        (titre de la rubrique, colonne 2)
;   rangee  3 : le titre de la mission      (contenu, colonne 3)
;   rangee  5 : « Étape »
;   rangee  6 : l'etape en cours
;   rangee  8 : « Notes »
;   rangees 9 a 16 : 4 notes au plus, 2 lignes chacune, une puce « - » devant la premiere
;   rangee 17 : rappel « B Fermer » dans le bord du bas
; Sans mission : un message simple. Modifie tout.
; ------------------------------------------------------------
CarnetPageMissions:
    CTEXTE TxtOnglet, 1, 0
    CTEXTE TxtFermer, 1, CARNET_ROWS - 1
    ld a, [wCarnetMission]
    and a
    jr nz, .avecMission
    ; --- aucune mission ---
    CTEXTE TxtAucune1, 3, 4
    CTEXTE TxtAucune2, 3, 5
    CTEXTE TxtAucune3, 3, 8
    CTEXTE TxtAucune4, 3, 9
    ret
.avecMission
    CTEXTE TxtMission, 2, 2
    CTEXTE wCarnetTitre, 3, 3
    CTEXTE TxtEtape, 2, 5
    CTEXTE wCarnetEtape, 3, 6
    CTEXTE TxtNotes, 2, 8
    ld a, [wCarnetNbNotes]
    and a
    jr nz, .notes
    CTEXTE TxtAucuneNote, 3, 9
    ret
.notes
    cp CARNET_MAX_NOTES + 1
    jr c, .nbBon
    ld a, CARNET_MAX_NOTES          ; jamais plus de 4 notes a l'ecran
.nbBon
    ld [wCarnetTmp], a              ; notes restantes
    ld hl, wCarnetNotes
    ld c, 9                         ; rangee de la prochaine ligne
.note
    push hl
    ld hl, TxtPuce
    ld b, 2
    call CarnetTexte                ; la puce (BC rendu)
    pop hl
    ld b, 3
    call CarnetTexte                ; 1re ligne de la note (HL rendu)
    ld de, CARNET_LIGNE
    add hl, de
    inc c
    call CarnetTexte                ; 2e ligne
    ld de, CARNET_LIGNE
    add hl, de
    inc c
    ld a, [wCarnetTmp]
    dec a
    ld [wCarnetTmp], a
    jr nz, .note
    ret

TxtOnglet:      db " Missions ", 0
TxtFermer:      db " ", SYMBOLE_BOUTON_B, " Fermer ", 0
TxtMission:     db "Mission en cours", 0
TxtEtape:       db "Étape", 0
TxtNotes:       db "Notes", 0
TxtPuce:        db "-", 0
TxtAucuneNote:  db "Rien pour l'instant.", 0
TxtAucune1:     db "Aucune mission", 0
TxtAucune2:     db "en cours.", 0
TxtAucune3:     db "Parle aux", 0
TxtAucune4:     db "habitants.", 0

; ------------------------------------------------------------
; CarnetCopierChaine : copie un texte (termine par 0) vers une ligne de WRAM de CARNET_LIGNE octets :
; 16 caracteres au plus (le reste est ignore), puis 0, le reste de la ligne rempli de 0.
;   Entree : hl = texte source, de = ligne de destination
;   Sortie : hl = octet juste derriere le 0 de la source, de = ligne suivante (de + CARNET_LIGNE)
;   Modifie AF, BC. Utilisable par T19 pour copier titre, etape et notes.
; ------------------------------------------------------------
CarnetCopierChaine:
    ld b, CARNET_LIGNE - 1          ; places restantes
.copie
    ld a, [hli]
    and a
    jr z, .fini
    ld c, a
    ld a, b
    and a
    jr z, .copie                    ; ligne pleine : on lit la suite sans l'ecrire
    ld a, c
    ld [de], a
    inc de
    dec b
    jr .copie
.fini
    xor a
    inc b                           ; b + 1 zeros : le 0 final et le bourrage
.bourre
    ld [de], a
    inc de
    dec b
    jr nz, .bourre
    ret

; ============================================================
;  A REMPLACER PAR T19 : mission d'ESSAI ecrite en dur
;  Quand T19 sera fusionne : CarnetChargerDonnees lit la vraie mission (titre, etape, notes) et
;  remplit les memes variables ; supprimer wEssaiMission, InitCarnet (la ligne qui le pose),
;  TableMissionsEssai et les deux missions ci-dessous. Le test (tools/tests/test_carnet.py) choisit
;  la mission d'essai par wEssaiMission : il faudra le brancher sur la vraie mission.
; ============================================================

; CarnetChargerDonnees : remplit wCarnetMission, wCarnetTitre, wCarnetEtape, wCarnetNbNotes,
; wCarnetNotes. wEssaiMission : 0 = aucune mission, 1 = essai A (2 notes), 2 = essai B (4 notes).
CarnetChargerDonnees:
    ld a, [wEssaiMission]
    and a
    ld [wCarnetMission], a          ; (le test d'avant ne touche pas a la retenue ni a la valeur de A)
    jr z, .aucune
    ld a, 1
    ld [wCarnetMission], a
    ld a, [wEssaiMission]
    dec a
    add a
    ld e, a
    ld d, 0
    ld hl, TableMissionsEssai
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a                         ; hl = la mission d'essai
    ld de, wCarnetTitre
    call CarnetCopierChaine
    ld de, wCarnetEtape
    call CarnetCopierChaine
    ld a, [hli]                     ; nombre de notes
    ld [wCarnetNbNotes], a
    add a                           ; 2 lignes par note
    ret z
    ld de, wCarnetNotes
.ligne
    push af
    call CarnetCopierChaine
    pop af
    dec a
    jr nz, .ligne
    ret
.aucune
    ld [wCarnetNbNotes], a          ; a = 0
    ret

TableMissionsEssai:
    dw MissionEssaiA
    dw MissionEssaiB

; titre, etape, nombre de notes, puis 2 lignes par note
MissionEssaiA:
    db "Le tour du bourg", 0
    db "Aller à la place", 0
    db 2
    db "Le boulanger a", 0, "vu un livreur.", 0
    db "Rendez-vous", 0, "devant l'école.", 0

MissionEssaiB:
    db "La porte forcée", 0
    db "Examine la porte", 0
    db 4
    db "Vers 18 h, un", 0, "bruit de verre.", 0
    db "Le voisin n'a", 0, "rien entendu.", 0
    db "Une trace de", 0, "boue au sol.", 0
    db "Le livreur est", 0, "passé hier.", 0
