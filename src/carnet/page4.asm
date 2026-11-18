; ============================================================
;  Carnet, page 4 Collection : la grille, le detail d'un objet, les recompenses (ticket T48)
;  Chantier K (carnet). Charpente posee par T39 ; le crochet des touches est de T48 (voir plus bas).
;
;  CONTRAT
;    - Entree : CarnetComposer (carnet.asm) appelle CarnetPage4 quand wCarnetPage = CARNET_PAGE_COLLECTION. Le tampon
;      wCarnetImage vient d'etre rempli par CarnetFond et CarnetReperes. La page n'ecrit que dans ce tampon.
;    - Touches : le carnet appelle CarnetPage4Touches a chaque image (TablePagesTouches, carnet.asm) AVANT B, Start,
;      gauche et droite. Retenue 1 = la touche est pour la page (le carnet recompose) ; retenue 0 = elle est pour le carnet.
;        Select    la case suivante (ou l'objet suivant, dans le detail) ; apres la derniere, on revient a la premiere
;        A         ouvre le detail de la case choisie ; dans le detail, le referme, SAUF pour un accessoire obtenu
;                  (T49) : il le porte (« A Porter ») ou l'enleve (« A Enlever ») et le detail reste ouvert
;        B         ferme le detail ; sans detail, B ferme le carnet (retenue 0)
;        Haut/Bas  la liste d'avant / d'apres (Badges, Autocollants, Habitants, Accessoires, Trophees), en boucle
;        Gauche/Droite, Start : le carnet (changer de page, fermer). Jamais pris par la page.
;    - Sortie : rien de laisse derriere elle, sauf les tuiles de la page (voir plus bas) et ses drapeaux de recompense.
;
;  CE QU'ON VOIT
;    Seulement les objets du HEROS JOUE (champ personnage de objets.txt = wHerosJoue) et les objets COMMUN : les badges
;    des autres personnages ne se montrent pas (decision de l'auteur). Les nombres (« 5/23 ») se calculent : rien n'est ecrit en dur.
;    Grille de 4 x 3 cases de 16 x 16 : un objet obtenu montre l'icone de sa famille, un objet pas obtenu une silhouette.
;    Detail : la famille, l'icone, le nom, les 3 lignes de texte, la rarete. Un objet pas obtenu reste cache (« ??? »).
;
;  LES RECOMPENSES. Une famille est COMPLETE pour un heros quand il a tous les objets de cette famille qui sont a lui ou
;  communs. A la composition, la page leve le drapeau DR_COLL_<famille>_<heros> (donnees/drapeaux.txt) s'il ne l'est pas
;  encore, et dit « Bravo » : une seule fois, parce que le drapeau est garde. Le CONTENU de la recompense n'est pas ici
;  (T49, T55, tickets de contenu) : celui qui la donne LIT le drapeau. Une famille sans drapeau (table C4TabDrap : $FF)
;  ne recompense pas. Rien ne suppose qu'une famille se complete.
;
;  LES TUILES. Les dessins (donnees/interface/carnet/tuiles.txt, outil tools/carnet_tuiles.py) sont copies UNE FOIS, au
;  demarrage, dans la banque video 1 a partir de la tuile CC_TUILE0, juste apres celles du titre. InitCollection appelle
;  InitCarnetPage4. Ni la police ni les tuiles des zones ne sont touchees.
;
;  Le corps de la page vit en banque BANQUE_COLLECTION : il lit TableObjets, TablePages et les textes sans changer de banque.
; ============================================================

INCLUDE "collection.inc"
INCLUDE "carnet/page4_tuiles.inc"       ; CC_IMG_xxx, CC_NB_IMAGES et les octets des tuiles (section propre)

DEF CC_TUILE0       EQU 196             ; premiere tuile du carnet en banque video 1 (apres la police 0-159 et le titre 160-195)
DEF C4_MAX          EQU 128             ; objets au plus dans une liste (la page la plus pleine, avant filtre)
DEF C4_LIGNE        EQU 18              ; caracteres d'une ligne du detail
ASSERT CC_TUILE0 >= TI_TUILE0 + TI_NB_TUILES, "les tuiles du carnet chevauchent celles du titre"
ASSERT CC_TUILE0 + CC_NB_IMAGES * 4 <= 256, "les tuiles du carnet debordent de la banque video 1"
ASSERT Tuiles_CarnetP4Fin - Tuiles_CarnetP4 == CC_NB_IMAGES * 64
ASSERT COLL_PAGE_NB == 5, "la page Collection suppose cinq listes"
ASSERT COLL_PAGE_BADGES_NB <= C4_MAX && COLL_PAGE_AUTOCOLLANTS_NB <= C4_MAX && COLL_PAGE_HABITANTS_NB <= C4_MAX
ASSERT COLL_PAGE_ACCESSOIRES_NB <= C4_MAX && COLL_PAGE_TROPHEES_NB <= C4_MAX, "une liste de collection depasse C4_MAX"

SECTION "CarnetPage4_banque0", ROM0

EXPORT CarnetPage4, CarnetPage4Touches, InitCarnetPage4
EXPORT wC4Sous, wC4Curseur, wC4Detail, wC4Msg, wC4N, wC4Liste

; InitCarnetPage4 : au demarrage (appelee par InitCollection), ECRAN ETEINT. Remet la page a zero et copie ses tuiles
; en memoire video, banque 1. Modifie tout. Rend la banque video 0.
InitCarnetPage4:
    ld hl, wC4Debut
    ld b, wC4Fin - wC4Debut
    xor a
.vider
    ld [hli], a
    dec b
    jr nz, .vider
    ld a, 1
    ldh [rVBK], a
    ld hl, Tuiles_CarnetP4
    ld de, $8000 + 16 * CC_TUILE0
    ld bc, Tuiles_CarnetP4Fin - Tuiles_CarnetP4
    ld a, BANQUE_CARNET
    call CopierLointain
    xor a
    ldh [rVBK], a
    ret

; CarnetPage4 : la page « Collection ».
;   Entree : wCarnetImage rempli par CarnetFond et CarnetReperes. Sortie : ret ; modifie tout.
CarnetPage4:
    CTEXTE TxtTitrePage4, 1, 0
    ld a, BANQUE_COLLECTION
    ld hl, C4Corps
    jp AppelLointain

; CarnetPage4Touches : voir le CONTRAT. Sortie : retenue 1 = touche prise par la page. Modifie tout.
CarnetPage4Touches:
    ld a, BANQUE_COLLECTION
    ld hl, C4Touches
    call AppelLointain
    ld a, [wC4Rendu]
    rra                         ; le bit 0 devient la retenue
    ret

TxtTitrePage4:  db " Collection ", 0

; ============================================================
;  Le corps, en banque BANQUE_COLLECTION
; ============================================================
SECTION "CarnetPage4_collection", ROMX, BANK[BANQUE_COLLECTION]

; ---- Les touches ------------------------------------------------------------------------------------------
; Rend wC4Rendu = 1 si la touche est prise (alors wC4Interne = 1 : la recomposition qui suit garde le detail).
C4Touches:
    xor a
    ld [wC4Rendu], a
    ldh a, [hTouchesNouvelles]
    ld b, a
    bit TOUCHE_SELECT, b
    jr z, .pasSelect
    ld a, [wC4N]
    ld c, a
    ld a, [wC4Curseur]
    inc a
    cp c
    jr c, .selectOk
    xor a                       ; apres la derniere case : la premiere
.selectOk
    ld [wC4Curseur], a
    jr .prise
.pasSelect
    bit TOUCHE_BAS, b
    jr z, .pasBas
    ld a, [wC4Sous]
    inc a
    cp COLL_PAGE_NB
    jr c, .liste
    xor a
    jr .liste
.pasBas
    bit TOUCHE_HAUT, b
    jr z, .pasHaut
    ld a, [wC4Sous]
    and a
    jr nz, .moins
    ld a, COLL_PAGE_NB
.moins
    dec a
.liste
    ld [wC4Sous], a
    xor a
    ld [wC4Curseur], a
    ld [wC4Detail], a
    jr .prise
.pasHaut
    bit TOUCHE_A, b
    jr z, .pasA
    ld a, [wC4Detail]
    and a
    jr nz, .dansDetail          ; deja ouvert : A porte l'accessoire, ou referme le detail
    ld a, [wC4N]
    and a
    ret z                       ; liste vide : rien a voir
    ld a, 1
    ld [wC4Detail], a
    jr .prise
.pasA
    bit TOUCHE_B, b
    ret z
    ld a, [wC4Detail]
    and a
    ret z                       ; pas de detail : B est pour le carnet (il se ferme)
    jr .ferme                   ; B ferme le detail
.dansDetail
    call C4ObjetChoisi
    ld a, [wC4Obj]
    call AccBasculer            ; T49 : retenue 0 = porte ou enleve (le detail reste ouvert), 1 = ne se porte pas
    jr nc, .prise
.ferme
    xor a
    ld [wC4Detail], a
.prise
    ld a, 1
    ld [wC4Rendu], a
    ld [wC4Interne], a
    ret

; ---- La composition ---------------------------------------------------------------------------------------
C4Corps:
    ld a, [wC4Interne]
    and a
    jr nz, .interne
    xor a                       ; on arrive en tournant les pages ou en ouvrant le carnet : on repart de la grille
    ld [wC4Detail], a
    ld [wC4Msg], a
.interne
    xor a
    ld [wC4Interne], a
    call C4Liste
    call C4Recompenses
    ld a, [wC4Detail]
    and a
    jp nz, C4Detail
    jp C4Grille

; C4Rec : A = numero d'objet -> HL = son enregistrement dans TableObjets. Modifie AF, HL.
C4Rec:
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl                  ; x 8 (COLL_REC_TAILLE)
    push de
    ld de, TableObjets
    add hl, de
    pop de
    ret
ASSERT COLL_REC_TAILLE == 8

; C4Adresse : B = colonne, C = rangee -> HL = la case du tampon. Modifie AF, HL (DE rendu).
C4Adresse:
    push de
    ld hl, wCarnetImage
    ld e, b
    ld d, 0
    add hl, de
    ld de, CARNET_COLS
    ld a, c
.rangee
    and a
    jr z, .fait
    add hl, de
    dec a
    jr .rangee
.fait
    pop de
    ret

; C4Liste : range dans wC4Liste les objets de la liste wC4Sous qui sont au heros joue ou communs ; wC4N = leur nombre.
; Le curseur est ramene dans la liste. Modifie tout.
C4Liste:
    ld a, [wC4Sous]
    ld e, a
    add a
    add e                       ; x 3 : une entree de TablePages = nombre + adresse
    ld e, a
    ld d, 0
    ld hl, TablePages
    add hl, de
    ld a, [hli]
    ld b, a                     ; objets a regarder
    ld a, [hli]
    ld h, [hl]
    ld l, a                     ; hl = leur liste
    ld de, wC4Liste
    ld c, 0                     ; objets gardes
.boucle
    ld a, b
    and a
    jr z, .fin
    dec b
    ld a, [hli]
    push hl
    push af
    call C4Rec
    inc hl
    inc hl                      ; COLL_REC_PERSO
    ld a, [wHerosJoue]
    cp [hl]
    jr z, .garde
    ld a, [hl]
    cp COLL_PERSO_COMMUN
    jr nz, .jette
.garde
    pop af
    ld [de], a
    inc de
    inc c
    jr .suite
.jette
    pop af
.suite
    pop hl
    jr .boucle
.fin
    ld a, c
    ld [wC4N], a
    ld a, [wC4Curseur]
    cp c
    ret c                       ; le curseur est dans la liste
    ld a, c
    and a
    jr z, .zero
    dec a
.zero
    ld [wC4Curseur], a
    ret
ASSERT COLL_PERSO_COMMUN == HEROS_NB

; ---- Les recompenses --------------------------------------------------------------------------------------
; Compte, pour chaque famille, les objets du heros (ou communs) et ceux qu'il a ; une famille pleine leve son drapeau.
C4Recompenses:
    ld hl, wC4Tot
    ld b, COLL_FAM_NB * 2       ; wC4Tot puis wC4Ok, de suite
    xor a
.vide
    ld [hli], a
    dec b
    jr nz, .vide
    ld [wC4Num], a
.obj
    ld a, [wC4Num]
    call C4Rec
    ld a, [hl]
    ld e, a                     ; la famille
    inc hl
    inc hl
    ld a, [hl]
    ld b, a                     ; le personnage
    ld a, [wHerosJoue]
    cp b
    jr z, .compte
    ld a, b
    cp COLL_PERSO_COMMUN
    jr nz, .suivant
.compte
    ld d, 0
    ld hl, wC4Tot
    add hl, de
    inc [hl]
    push de
    ld a, [wC4Num]
    call CollObtenu
    pop de
    jr z, .suivant
    ld hl, wC4Ok
    add hl, de
    inc [hl]
.suivant
    ld a, [wC4Num]
    inc a
    ld [wC4Num], a
    cp COLL_NB
    jr nz, .obj
    ld e, 0                     ; famille
.fam
    ld d, 0
    ld hl, wC4Tot
    add hl, de
    ld a, [hl]
    and a
    jr z, .famSuite             ; aucun objet : rien a completer
    ld b, a
    ld hl, wC4Ok
    add hl, de
    ld a, [hl]
    cp b
    jr nz, .famSuite            ; il en manque
    ld a, e
    add a
    add a                       ; x 4 heros
    ld hl, C4TabDrap
    ld c, a
    ld a, [wHerosJoue]
    add c
    ld c, a
    ld b, 0
    add hl, bc
    ld a, [hl]
    cp $FF
    jr z, .famSuite             ; cette famille ne recompense pas ce heros
    ld c, a
    push de
    push bc
    call TesterDrapeau
    pop bc
    pop de
    jr nz, .famSuite            ; deja recompense : on ne le dit pas deux fois
    push de
    ld a, c
    call PoserDrapeau
    pop de
    ld a, e
    inc a
    ld [wC4Msg], a              ; famille + 1 : le « Bravo » de cette page
.famSuite
    inc e
    ld a, e
    cp COLL_FAM_NB
    jr nz, .fam
    ret

; Le drapeau de chaque (famille, heros) : 4 octets par famille, dans l'ordre gendarme, eleve, educatrice, Rouxy ; $FF = aucun.
MACRO FAMDR
    db \1, \2, \3, \4
ENDM
DEF AUCUN_DR EQU $FF
ASSERT HEROS_GENDARME == 0 && HEROS_ELEVE == 1 && HEROS_EDUCATRICE == 2 && HEROS_ROUXY == 3
C4TabDrap:
    ASSERT @ - C4TabDrap == COLL_FAM_BADGE * 4
    FAMDR DR_COLL_BADGE_GENDARME, DR_COLL_BADGE_ELEVE, DR_COLL_BADGE_EDUCATRICE, DR_COLL_BADGE_ROUXY
    ASSERT @ - C4TabDrap == COLL_FAM_AUTOCOLLANT * 4
    FAMDR DR_COLL_AUTOCOLLANT_GENDARME, DR_COLL_AUTOCOLLANT_ELEVE, DR_COLL_AUTOCOLLANT_COMMUN, DR_COLL_AUTOCOLLANT_COMMUN
    ASSERT @ - C4TabDrap == COLL_FAM_BADGE_CLUB * 4
    FAMDR AUCUN_DR, DR_COLL_BADGE_CLUB_ELEVE, AUCUN_DR, AUCUN_DR
    ASSERT @ - C4TabDrap == COLL_FAM_BADGE_SORTIE * 4
    FAMDR AUCUN_DR, AUCUN_DR, DR_COLL_BADGE_SORTIE_EDUCATRICE, AUCUN_DR
    ASSERT @ - C4TabDrap == COLL_FAM_METIER * 4
    FAMDR DR_COLL_METIER_GENDARME, AUCUN_DR, AUCUN_DR, AUCUN_DR
    ASSERT @ - C4TabDrap == COLL_FAM_CARTE * 4
    FAMDR DR_COLL_CARTE_GENDARME, DR_COLL_CARTE_ELEVE, DR_COLL_CARTE_EDUCATRICE, DR_COLL_CARTE_COMMUN
    ASSERT @ - C4TabDrap == COLL_FAM_CARTE_AMI * 4
    FAMDR AUCUN_DR, AUCUN_DR, AUCUN_DR, DR_COLL_CARTE_AMI_ROUXY
    ASSERT @ - C4TabDrap == COLL_FAM_ACCESSOIRE * 4
    FAMDR DR_COLL_ACCESSOIRE_GENDARME, DR_COLL_ACCESSOIRE_ELEVE, DR_COLL_ACCESSOIRE_EDUCATRICE, AUCUN_DR
    ASSERT @ - C4TabDrap == COLL_FAM_COLLIER * 4
    FAMDR AUCUN_DR, AUCUN_DR, AUCUN_DR, DR_COLL_COLLIER_ROUXY
    ASSERT @ - C4TabDrap == COLL_FAM_FOULARD * 4
    FAMDR AUCUN_DR, AUCUN_DR, AUCUN_DR, DR_COLL_FOULARD_ROUXY
    ASSERT @ - C4TabDrap == COLL_FAM_TROPHEE * 4
    FAMDR DR_COLL_TROPHEE_GENDARME, DR_COLL_TROPHEE_ELEVE, AUCUN_DR, AUCUN_DR
    ; familles qui n'ont que des objets communs : le meme drapeau pour les quatre heros
    ASSERT @ - C4TabDrap == COLL_FAM_PHOTO * 4
    FAMDR DR_COLL_PHOTO_COMMUN, DR_COLL_PHOTO_COMMUN, DR_COLL_PHOTO_COMMUN, DR_COLL_PHOTO_COMMUN
    ASSERT @ - C4TabDrap == COLL_FAM_DESSIN_OFFERT * 4
    FAMDR AUCUN_DR, AUCUN_DR, AUCUN_DR, AUCUN_DR        ; personne n'en a encore
    ASSERT @ - C4TabDrap == COLL_FAM_RECETTE * 4
    FAMDR DR_COLL_RECETTE_COMMUN, DR_COLL_RECETTE_COMMUN, DR_COLL_RECETTE_COMMUN, DR_COLL_RECETTE_COMMUN
    ASSERT @ - C4TabDrap == COLL_FAM_GRAINE * 4
    FAMDR DR_COLL_GRAINE_COMMUN, DR_COLL_GRAINE_COMMUN, DR_COLL_GRAINE_COMMUN, DR_COLL_GRAINE_COMMUN
    ASSERT @ - C4TabDrap == COLL_FAM_OS * 4
    FAMDR AUCUN_DR, AUCUN_DR, AUCUN_DR, AUCUN_DR        ; personne n'en a encore
    ASSERT @ - C4TabDrap == COLL_FAM_JOUET * 4
    FAMDR DR_COLL_JOUET_COMMUN, DR_COLL_JOUET_COMMUN, DR_COLL_JOUET_COMMUN, DR_COLL_JOUET_COMMUN
    ASSERT @ - C4TabDrap == COLL_FAM_NB * 4

; L'icone de chaque famille (le numero d'image de tuiles.txt). Les familles pas encore dessinees prennent une icone neutre.
C4TabImage:
    ASSERT @ - C4TabImage == COLL_FAM_BADGE
    db CC_IMG_BADGE
    db CC_IMG_AUTOCOLLANT               ; autocollant
    db CC_IMG_BADGE_CLUB
    db CC_IMG_BADGE_SORTIE
    db CC_IMG_METIER
    db CC_IMG_CARTE
    db CC_IMG_CARTE                    ; carte_ami : la meme icone que la carte (plus de place en tuiles)
    db CC_IMG_ACCESSOIRE
    db CC_IMG_COLLIER
    db CC_IMG_FOULARD
    db CC_IMG_TROPHEE
    db CC_IMG_PHOTO, CC_IMG_AUTOCOLLANT, CC_IMG_RECETTE, CC_IMG_GRAINE, CC_IMG_COLLIER, CC_IMG_JOUET
    ASSERT @ - C4TabImage == COLL_FAM_NB
    ASSERT COLL_FAM_TROPHEE == 10 && COLL_FAM_JOUET == 16

; ---- Dessin ---------------------------------------------------------------------------------------------
; C4Image : A = numero d'image, B = colonne, C = rangee : pose les 4 tuiles d'une case de 2 x 2. Modifie AF, DE, HL.
C4Image:
    add a
    add a
    add CC_TUILE0
    push af
    call C4Adresse
    pop af
    ld [hli], a
    inc a
    ld [hl], a
    inc a
    ld de, CARNET_COLS - 1
    add hl, de
    ld [hli], a
    inc a
    ld [hl], a
    ret

; C4Chiffre : A = 0 a 9 -> ecrit le chiffre en (B, C), B + 1. Modifie AF, HL.
C4Chiffre:
    add CHARVAL("0")
    push af
    call C4Adresse
    pop af
    ld [hl], a
    inc b
    ld a, 1
    ld [wC4Zero], a
    ret

; C4Nombre : A = 0 a 255 -> l'ecrit en (B, C) sans zero de tete ; B = la colonne qui suit. Modifie AF, DE, HL.
C4Nombre:
    ld d, a
    xor a
    ld [wC4Zero], a
    ld e, 0
.cent
    ld a, d
    cp 100
    jr c, .centOk
    sub 100
    ld d, a
    inc e
    jr .cent
.centOk
    ld a, e
    and a
    jr z, .dix0
    call C4Chiffre
.dix0
    ld e, 0
.dix
    ld a, d
    cp 10
    jr c, .dixOk
    sub 10
    ld d, a
    inc e
    jr .dix
.dixOk
    ld a, [wC4Zero]
    or e
    jr z, .unites
    ld a, e
    call C4Chiffre
.unites
    ld a, d
    jp C4Chiffre

; C4Ligne : HL = texte, B = colonne, C = rangee. Ecrit jusqu'a TXT_FIN ou TXT_LIGNE (18 caracteres au plus).
;   Sortie : HL = apres le terminateur, A = le terminateur (TXT_FIN ou TXT_LIGNE). Modifie tout sauf BC.
C4Ligne:
    push bc
    ld de, wC4Tampon
    ld b, C4_LIGNE
.copie
    ld a, [hli]
    cp TXT_LIGNE
    jr z, .fin
    and a
    jr z, .fin
    ld [de], a
    inc de
    dec b
    jr nz, .copie
    ld a, [hli]                 ; 18 caracteres : l'octet suivant est le terminateur
.fin
    push af
    xor a
    ld [de], a
    pop af
    pop bc
    push hl
    push af
    ld hl, wC4Tampon
    call CarnetTexte
    pop af
    pop hl
    ret

; C4NomFamille : A = famille -> HL = son nom (TableFamilles). Modifie AF, DE, HL.
C4NomFamille:
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    push hl                     ; x 4
    add hl, hl
    add hl, hl                  ; x 16
    pop de
    add hl, de                  ; x 20 (COLL_FAMTAILLE)
    ld de, TableFamilles + 1    ; +0 : la page ; le nom suit
    add hl, de
    ret
ASSERT COLL_FAMTAILLE == 20

; C4Obtenus : A = le nombre d'objets de la liste que le joueur a. Modifie tout.
C4Obtenus:
    xor a
    ld [wC4Obt], a
    ld a, [wC4N]
    ld [wC4Reste], a
.boucle
    ld a, [wC4Reste]
    and a
    jr z, .fin
    dec a
    ld [wC4Reste], a
    ld e, a
    ld d, 0
    ld hl, wC4Liste
    add hl, de
    ld a, [hl]
    call CollObtenu
    jr z, .boucle
    ld hl, wC4Obt
    inc [hl]
    jr .boucle
.fin
    ld a, [wC4Obt]
    ret

; ---- La grille ----------------------------------------------------------------------------------------
C4Grille:
    call C4Entete
    ld a, [wC4N]
    and a
    jr nz, .cases
    CTEXTE TxtVide1, 3, 5
    CTEXTE TxtVide2, 3, 6
    jr .bas
.cases
    ld a, [wC4Curseur]          ; la fenetre de 12 cases qui contient le curseur
    ld b, 0
.fenetre
    cp 12
    jr c, .fenetreOk
    sub 12
    ld c, a
    ld a, b
    add 12
    ld b, a
    ld a, c
    jr .fenetre
.fenetreOk
    ld a, b
    ld [wC4Fen], a
    xor a
    ld [wC4K], a
.case
    ld a, [wC4Fen]
    ld b, a
    ld a, [wC4K]
    add b                       ; le rang dans la liste
    ld [wC4Rang], a
    ld b, a
    ld a, [wC4N]
    cp b
    jr z, .fini
    jr c, .fini                 ; plus d'objets
    ld e, b
    ld d, 0
    ld hl, wC4Liste
    add hl, de
    ld a, [hl]
    ld [wC4Obj], a
    call C4Case
    ld a, [wC4K]
    inc a
    ld [wC4K], a
    cp 12
    jr nz, .case
.fini
.bas
    ld a, [wC4Msg]
    and a
    jr nz, .bravo
    ld a, [wC4N]
    and a
    jr z, .aide
    call C4ObjetChoisi          ; son nom et sa famille, sous la grille
    ld b, 1
    ld c, 13
    ld hl, wC4Tampon
    call C4NomObjet
    ld a, [wC4Obj]
    call C4Rec
    ld a, [hl]
    call C4NomFamille
    ld b, 1
    ld c, 14
    call CarnetTexte
    jr .aide
.bravo
    CTEXTE TxtBravo1, 1, 12
    CTEXTE TxtBravo2, 1, 13
    ld a, [wC4Msg]
    dec a
    call C4NomFamille
    ld b, 1
    ld c, 14
    call CarnetTexte
.aide
    CTEXTE TxtAideGrille, 1, 16
    ret

; C4ObjetChoisi : wC4Obj = l'objet sous le curseur. Modifie tout.
C4ObjetChoisi:
    ld a, [wC4Curseur]
    ld e, a
    ld d, 0
    ld hl, wC4Liste
    add hl, de
    ld a, [hl]
    ld [wC4Obj], a
    ret

; C4NomObjet : ecrit le nom de wC4Obj en (B, C) s'il est obtenu, « ??? » sinon. Modifie tout sauf BC.
; (HL est ignore : il garde la place de l'appel pour que le nom passe toujours par C4Ligne.)
C4NomObjet:
    ld a, [wC4Obj]
    push bc
    call CollObtenu             ; abime BC
    pop bc
    jr nz, .vrai
    ld hl, TxtInconnu
    jp CarnetTexte
.vrai
    ld a, [wC4Obj]
    call C4Rec
    ld de, COLL_REC_TEXTE
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    jp C4Ligne

; C4Case : dessine la case K de la grille : l'icone ou la silhouette, et le curseur. Utilise wC4K, wC4Rang, wC4Obj.
C4Case:
    ld a, [wC4K]
    and 3
    add a
    add a
    add 2
    ld b, a                     ; colonne : 2, 6, 10, 14
    ld a, [wC4K]
    srl a
    srl a                       ; rangee de la grille : 0 a 2
    ld c, a
    add a
    add c
    add 3
    ld c, a                     ; rangee : 3, 6, 9
    ld a, b
    ld [wC4Col], a
    ld a, c
    ld [wC4Row], a
    ld a, [wC4Obj]
    call CollObtenu
    ld a, CC_IMG_SILHOUETTE
    jr z, .dessine
    ld a, [wC4Obj]
    call C4Rec
    ld a, [hl]                  ; la famille
    ld e, a
    ld d, 0
    ld hl, C4TabImage
    add hl, de
    ld a, [hl]
.dessine
    push af
    ld a, [wC4Col]
    ld b, a
    ld a, [wC4Row]
    ld c, a
    pop af
    call C4Image
    ld a, [wC4Rang]
    ld b, a
    ld a, [wC4Curseur]
    cp b
    ret nz
    ld a, [wC4Col]
    dec a
    ld b, a
    ld a, [wC4Row]
    ld c, a
    call C4Adresse
    ld a, SYMBOLE_CHOIX
    ld [hl], a
    ret

; C4Entete : rangee 1 : le nom de la liste et « obtenus/total ». Modifie tout.
C4Entete:
    ld a, [wC4Sous]
    add a
    ld e, a
    ld d, 0
    ld hl, C4NomsListes
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ld b, 1
    ld c, 1
    call CarnetTexte
    call C4Obtenus
    ld b, 14                    ; colonne 14 : « 55/55 » tient (une liste de 100 objets ou plus ne tiendrait plus)
    ld c, 1
    call C4Nombre
    ld hl, TxtBarre
    call CarnetTexte
    inc b
    ld a, [wC4N]
    jp C4Nombre

; ---- Le detail ----------------------------------------------------------------------------------------
C4Detail:
    call C4ObjetChoisi
    ld a, [wC4Obj]
    call C4Rec
    ld a, [hl]
    call C4NomFamille
    ld b, 1
    ld c, 1
    call CarnetTexte            ; rangee 1 : la famille
    ld a, [wC4Obj]
    call CollObtenu
    ld a, CC_IMG_SILHOUETTE
    jr z, .icone
    ld a, [wC4Obj]
    call C4Rec
    ld a, [hl]
    ld e, a
    ld d, 0
    ld hl, C4TabImage
    add hl, de
    ld a, [hl]
.icone
    ld b, 9
    ld c, 3
    call C4Image                ; l'icone, au milieu, rangees 3 et 4
    ld b, 1
    ld c, 6
    call C4NomObjet             ; le nom (ou « ??? »), rangee 6
    ld a, [wC4Obj]
    call CollObtenu
    jr nz, .texte
    CTEXTE TxtPasTrouve1, 1, 8
    CTEXTE TxtPasTrouve2, 1, 9
    CTEXTE TxtPasTrouve3, 1, 10
    jr .rarete
.texte
    ld a, [wC4Obj]
    call C4Rec
    ld de, COLL_REC_TEXTE
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ld b, 1
    ld c, 6
    call C4Ligne                ; saute le nom (deja ecrit) : le texte suit son terminateur
    ld b, 1
    ld c, 8
    call C4Ligne                ; ligne 1
    cp TXT_LIGNE
    jr nz, .rarete
    inc c
    call C4Ligne                ; ligne 2
    cp TXT_LIGNE
    jr nz, .rarete
    inc c
    call C4Ligne                ; ligne 3
.rarete
    ld a, [wC4Obj]
    call C4Rec
    inc hl
    ld a, [hl]                  ; COLL_REC_RARETE : 0 courant, 1 rare, 2 tresor
    add a
    add a
    add a                       ; x 8 : une place de 8 octets par texte
    ld e, a
    ld d, 0
    ld hl, TxtRaretes
    add hl, de
    ld b, 1
    ld c, 12
    call CarnetTexte
    ld a, [wC4Obj]
    call AccEtat                ; T49 : 0 = ne se porte pas, 1 = « A Porter », 2 = « A Enlever »
    and a
    jr z, .sansAccessoire
    ld hl, TxtPorter
    cp 2
    jr nz, .ecritPorter
    ld hl, TxtEnlever
.ecritPorter
    ld b, 9
    ld c, 12
    call CarnetTexte
.sansAccessoire
    ld a, [wC4Curseur]
    inc a
    ld b, 1
    ld c, 14
    call C4Nombre
    ld hl, TxtBarre
    call CarnetTexte
    inc b
    ld a, [wC4N]
    call C4Nombre
    CTEXTE TxtAideDetail, 1, 16
    CTEXTE TxtRetour, 1, CARNET_ROWS - 1   ; « B Retour » prend la place de « B Fermer »
    ret

; ---- Les textes ---------------------------------------------------------------------------------------
C4NomsListes:
    ASSERT @ - C4NomsListes == COLL_PAGE_BADGES * 2
    dw TxtListeBadges
    ASSERT @ - C4NomsListes == COLL_PAGE_AUTOCOLLANTS * 2
    dw TxtListeAutocollants
    ASSERT @ - C4NomsListes == COLL_PAGE_HABITANTS * 2
    dw TxtListeHabitants
    ASSERT @ - C4NomsListes == COLL_PAGE_ACCESSOIRES * 2
    dw TxtListeAccessoires
    ASSERT @ - C4NomsListes == COLL_PAGE_TROPHEES * 2
    dw TxtListeTrophees
    ASSERT @ - C4NomsListes == COLL_PAGE_NB * 2

TxtListeBadges:       db "Badges", 0
TxtListeAutocollants: db "Autocollants", 0
TxtListeHabitants:    db "Habitants", 0
TxtListeAccessoires:  db "Accessoires", 0
TxtListeTrophees:     db "Trophées", 0
TxtBarre:             db "/", 0
TxtInconnu:           db "???", 0
TxtVide1:             db "Rien ici pour", 0
TxtVide2:             db "ce personnage.", 0
TxtBravo1:            db "Bravo ! Tu as tout", 0
TxtBravo2:            db "dans la famille", 0
TxtAideGrille:        db SYMBOLE_BOUTON_A, " Voir  Sel. Suite", 0
TxtAideDetail:        db "Sel. : suivant", 0
TxtRetour:            db " ", SYMBOLE_BOUTON_B, " Retour ", 0
TxtPorter:            db SYMBOLE_BOUTON_A, " Porter", 0           ; T49 : le detail d'un accessoire obtenu
TxtEnlever:           db SYMBOLE_BOUTON_A, " Enlever", 0
TxtPasTrouve1:        db "Pas encore trouvé.", 0
TxtPasTrouve2:        db "Continue ton", 0
TxtPasTrouve3:        db "aventure !", 0
; la rarete, 8 octets chacune (COLL_RARE_COURANT, _RARE, _TRESOR)
TxtRaretes:
    db "Courant", 0
    db "Rare", 0, 0, 0, 0
    db "Trésor", 0, 0
    ASSERT @ - TxtRaretes == COLL_RARE_NB * 8

; ============================================================
;  Les variables de la page (jamais dans variables.inc). InitCarnetPage4 vide wC4Debut a wC4Fin.
; ============================================================
SECTION "VariablesCarnetPage4", WRAM0

wC4Debut:
wC4Sous:        ds 1                ; la liste montree (COLL_PAGE_...)
wC4Curseur:     ds 1                ; la case choisie, dans la liste filtree
wC4Detail:      ds 1                ; 1 = le detail est ouvert
wC4Interne:     ds 1                ; 1 = la recomposition vient d'une touche de la page
wC4Msg:         ds 1                ; famille + 1 qui vient d'etre completee (0 = aucune)
wC4N:           ds 1                ; nombre d'objets de la liste filtree
wC4Rendu:       ds 1                ; retour de C4Touches (bit 0 = touche prise)
wC4Fin:
; ce qui suit n'est que du brouillon de composition
wC4Fen:         ds 1                ; le rang de la premiere case de la fenetre
wC4Obj:         ds 1
wC4Rang:        ds 1
wC4K:           ds 1
wC4Col:         ds 1
wC4Row:         ds 1
wC4Zero:        ds 1
wC4Obt:         ds 1
wC4Reste:       ds 1
wC4Num:         ds 1
wC4Tot:         ds COLL_FAM_NB      ; par famille : objets du heros
wC4Ok:          ds COLL_FAM_NB      ; par famille : objets obtenus
wC4Tampon:      ds C4_LIGNE + 1
wC4Liste:       ds C4_MAX
