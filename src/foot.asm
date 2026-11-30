; ============================================================
;  Mini-jeu « Foot : tir au but » (reservoir de missions, mission 34). Place MJ_FOOT dans MiniJeuxTable (minijeux.inc).
;  Cadre : minijeux.asm (voir « AJOUTER UN MINI-JEU »). Maquette validee : docs/archive/maquettes/minijeu-foot.png.
;
;  CE QUE VOIT L'ENFANT : un but (deux poteaux et une barre, en sombre) et, dedans, un gardien vert qui se promene lentement entre trois
;  coins (gauche, milieu, droite). Au-dessus du but, trois petits « v » : celui du coin choisi est sombre. Dessous, le ballon (sombre,
;  rond). On choisit un coin avec GAUCHE et DROITE, puis on tire avec A. Si le gardien n'est PAS dans ce coin : but (le ballon va au fond
;  du but). S'il y est : arrete (le ballon disparait). CINQ tirs, puis « Bravo, 5 tirs ! » avec un mot doux selon les buts.
;  AUCUN echec : un tir arrete ne retire rien ; aucun chrono (le gardien change de coin toutes les FO_PAS images, mais ne
;  presse personne : on peut viser aussi longtemps qu'on veut) ; B sort a tout moment (le cadre). Une barre de 15 cases (3 par tir) se
;  remplit en sombre a chaque tir. Le score rendu au cadre = les buts marques (0 a 5) : c'est le « record » montre en bas (jamais de classement).
;
;  LES ETAPES (FO_ETAT) : JEU (on vise ; A tire) -> PAUSE (FO_PAUSE images : le resultat est a l'ecran, A ne fait rien) -> JEU de nouveau ;
;  apres le cinquieme tir : FINI (le message de fin ; A ne fait plus rien).
;
;  LE DESSIN : rien n'est ecrit en direct. L'arrivee (ecran eteint) dessine tout ; ensuite tout passe par la file video (DemanderCase) :
;  le ballon et le gardien (un « figure » = des cases : on efface l'ancienne position, puis on dessine la nouvelle, une case a la fois, en
;  reprenant a l'image suivante si la file refuse), les trois « v », la barre, les deux nombres, le message (2 lignes de 18 cases,
;  FO_PAR_IMAGE cases par image). Le gardien ne change de coin, et le tir n'est pris, que si tout est dessine (FoAuRepos).
;  Tuiles : disque_plein et disque_coin (donnees/interface/police.txt, $01 et $02, creees par « Je respire ») et les lettres de la police :
;  AUCUNE tuile de plus en banque video 1. Couleurs : les palettes 1 a 3 de l'ecran (wPalDecor), la 7 reste l'interface.
;
;  VARIABLES : wMjLocal (16 octets, mis a zero a l'arrivee ; une vraie console ne met pas la memoire a zero).
; ============================================================

; wMjLocal + ...
DEF FO_ETAT     EQU 0           ; FE_xxx
DEF FO_ZONE     EQU 1           ; le coin du gardien (0 gauche, 1 milieu, 2 droite)
DEF FO_SENS     EQU 2           ; 0 = il va vers la droite, 1 = vers la gauche
DEF FO_DELAI    EQU 3           ; images avant le prochain pas du gardien (ou avant la fin de la pause)
DEF FO_VISE     EQU 4           ; le coin choisi (0 a 2)
DEF FO_TIRS     EQU 5           ; tirs faits (0 a FO_TIRS_MAX)
DEF FO_BUTS     EQU 6           ; buts marques (0 a FO_TIRS_MAX) : le score
DEF FO_MESSAGE  EQU 7           ; FM_xxx : les deux lignes des rangees FO_RANGEE_MSG et suivante
DEF FO_CURSEUR  EQU 8           ; la prochaine case du message a donner a la file (255 = le message est a jour)
DEF FO_AFF_G    EQU 9           ; le coin ou le gardien est dessine
DEF FO_AFF_B    EQU 10          ; ou le ballon est dessine (FB_xxx ou un coin 0 a 2 : au fond du but)
DEF FO_VEUT_B   EQU 11          ; ou le ballon doit etre
DEF FO_CUR      EQU 12          ; la case en cours d'une figure (0 = rien en cours)
DEF FO_TIRS_AFF EQU 13          ; le nombre de tirs ecrit a l'ecran (et la barre)
DEF FO_BUTS_AFF EQU 14          ; le nombre de buts ecrit a l'ecran
DEF FO_LOT      EQU 15          ; (brouillon) la figure en cours (0 gardien, 1 ballon), un compteur de cases

; les etapes
DEF FE_JEU      EQU 0
DEF FE_PAUSE    EQU 1
DEF FE_FINI     EQU 2

; les messages
DEF FM_VISE     EQU 0
DEF FM_BUT      EQU 1
DEF FM_ARRETE   EQU 2
DEF FM_FINI     EQU 3           ; 3, 4, 5 : selon les buts (0-1, 2-3, 4-5)

; ou est le ballon
DEF FB_MAISON   EQU 3           ; devant le but, au milieu ; 0 a 2 : au fond du but, dans ce coin
DEF FB_RIEN     EQU 255         ; nulle part (le gardien l'a arrete)

DEF FO_TIRS_MAX EQU 5           ; cinq tirs
DEF FO_PAS      EQU 60          ; images entre deux pas du gardien : une seconde (lent : un enfant a tout le temps de voir ou il est)
DEF FO_PAUSE    EQU 90          ; images de pause apres un tir (1,5 seconde : on voit le resultat)
DEF FO_PAR_IMAGE EQU 16         ; cases du message donnees a la file par image

DEF FO_PAL0       EQU 1         ; les palettes 1 a 3 (3 x 8 octets)
DEF FO_PAL_SOMBRE EQU 1         ; sombre : le but, le ballon, le « v » choisi, la barre pleine
DEF FO_PAL_GARDIEN EQU 2        ; vert : le gardien
DEF FO_PAL_PALE   EQU 3         ; bleu tres pale : les « v » pas choisis, la barre vide
DEF FO_ATTR_SOMBRE  EQU %00001000 | FO_PAL_SOMBRE       ; bit 3 : tuile de la banque video 1
DEF FO_ATTR_GARDIEN EQU %00001000 | FO_PAL_GARDIEN
DEF FO_ATTR_PALE    EQU %00001000 | FO_PAL_PALE

DEF FO_RANGEE_MARQUE EQU 3      ; les trois « v » : colonnes 5, 9, 13
DEF FO_RANGEE_BUT0   EQU 4      ; la barre du haut du but ; le gardien : rangees 5 a 8 (tete 5-6, corps 7-8) ; poteaux : colonnes 3 et 16
DEF FO_COL_POTEAU_G  EQU 3
DEF FO_COL_POTEAU_D  EQU 16
DEF FO_RANGEE_MSG    EQU 9      ; le message : rangees 9 et 10, colonnes 1 a 18
DEF FO_CASES_MSG     EQU 36
DEF FO_RANGEE_BALLE  EQU 11     ; le ballon a la maison : rangees 11-12, colonnes 9-10
DEF FO_RANGEE_BARRE  EQU 13     ; la barre : 15 cases, colonnes 2 a 16
DEF FO_COL_BARRE     EQU 2
DEF FO_RANGEE_NB     EQU 14     ; « Tirs  N/5   Buts  N »
DEF FO_COL_TIRS      EQU 6      ; le nombre de tirs (deux cases)
DEF FO_COL_BUTS      EQU 17     ; le nombre de buts (deux cases)

SECTION "MiniJeux_foot", ROMX, BANK[BANQUE_MINIJEUX]

; FootArrivee : ecran eteint. Variables a zero, palettes, puis tout le decor d'un coup.
FootArrivee:
    ld hl, wMjLocal
    ld b, 16
    xor a
.zero
    ld [hli], a
    dec b
    jr nz, .zero
    ld a, 1
    ld [wMjLocal + FO_VISE], a          ; on vise le milieu (FO_ZONE = 0 : le gardien commence a gauche ; FO_ETAT = FE_JEU ; FM_VISE : zero)
    ld a, FB_MAISON
    ld [wMjLocal + FO_AFF_B], a
    ld [wMjLocal + FO_VEUT_B], a
    ld a, 255
    ld [wMjLocal + FO_CURSEUR], a       ; (le message est dessine ci-dessous)
    ld a, FO_PAS
    ld [wMjLocal + FO_DELAI], a
    ; Charger les tuiles pixel-art 4 couleurs (banque video 0) et les 4 palettes du stade !
    ld hl, FootTuiles
    ld bc, Foot_TUILES_OCTETS
    call MjChargerTuiles
    ld hl, FootPalettes
    ld de, wPalDecor
    ld bc, 4 * 8
    call Copier
    ; --- Fond du stade : pelouse verte (rangees 4..8 et 11..12) + filet de but (cols 4..15, rang 5..8)
    ld c, FO_RANGEE_BUT0
.stadeRang
    ld b, 1
.stadeCol
    ld d, FT_HERBE
    ld e, 0
    call MjPoser
    inc b
    ld a, b
    cp 19
    jr c, .stadeCol
    inc c
    ld a, c
    cp FO_RANGEE_BUT0 + 5
    jr c, .stadeRang
    ; Filet blanc quadrille a l'interieur du but (cols 4..15, rang 5..8)
    ld c, FO_RANGEE_BUT0 + 1
.filetRang
    ld b, FO_COL_POTEAU_G + 1
.filetCol
    ld d, FT_FILET
    ld e, 0
    call MjPoser
    inc b
    ld a, b
    cp FO_COL_POTEAU_D
    jr c, .filetCol
    inc c
    ld a, c
    cp FO_RANGEE_BUT0 + 5
    jr c, .filetRang
    ; Pelouse de tir + ligne blanche de penalty (rangees 11 et 12)
    ld b, 1
.pelouseBas
    ld c, FO_RANGEE_BALLE
    ld d, FT_HERBE_LIGNE
    ld e, 0
    call MjPoser
    ld c, FO_RANGEE_BALLE + 1
    ld d, FT_HERBE
    call MjPoser
    inc b
    ld a, b
    cp 19
    jr c, .pelouseBas
    ; --- le but : barre transversale + coins + poteaux blancs ombres (palette 1)
    ld b, FO_COL_POTEAU_G
    ld c, FO_RANGEE_BUT0
    ld d, FT_COIN_G
    ld e, 1
    call MjPoser
    inc b
.haut
    ld c, FO_RANGEE_BUT0
    ld d, FT_BARRE
    ld e, 1
    call MjPoser
    inc b
    ld a, b
    cp FO_COL_POTEAU_D
    jr c, .haut
    ld d, FT_COIN_D
    call MjPoser
    ld c, FO_RANGEE_BUT0 + 1
.poteau
    ld b, FO_COL_POTEAU_G
    ld d, FT_POTEAU_G
    ld e, 1
    call MjPoser
    ld b, FO_COL_POTEAU_D
    ld d, FT_POTEAU_D
    call MjPoser
    inc c
    ld a, c
    cp FO_RANGEE_BUT0 + 5
    jr c, .poteau
    ; --- le gardien (coin 0) puis le ballon (a la maison)
    xor a
    ld [wMjLocal + FO_LOT], a
.gardien
    ld a, [wMjLocal + FO_CUR]
    ld b, 0
    call FoCase
    call MjPoser
    ld hl, wMjLocal + FO_CUR
    inc [hl]
    ld a, [hl]
    cp 8
    jr c, .gardien
    ld a, 1
    ld [wMjLocal + FO_LOT], a
    xor a
    ld [wMjLocal + FO_CUR], a
.balle
    ld a, [wMjLocal + FO_CUR]
    ld b, FB_MAISON
    call FoCase
    call MjPoser
    ld hl, wMjLocal + FO_CUR
    inc [hl]
    ld a, [hl]
    cp 4
    jr c, .balle
    xor a
    ld [wMjLocal + FO_CUR], a
    ; --- les trois « v »
.marque
    ld [wMjLocal + FO_LOT], a
    call FoMarque
    call MjPoser
    ld a, [wMjLocal + FO_LOT]
    inc a
    cp 3
    jr c, .marque
    ; --- la barre vide : 15 cases stylisees (palette 3, banque 0)
    ld b, FO_COL_BARRE
.barre
    ld c, FO_RANGEE_BARRE
    ld d, FT_JAUGE_VIDE
    ld e, 3
    call MjPoser
    inc b
    ld a, b
    cp FO_COL_BARRE + 3 * FO_TIRS_MAX
    jr c, .barre
    ; --- « Tirs  0/5   Buts  0 »
    ld hl, FootTexteTirs
    ld b, 1
    ld c, FO_RANGEE_NB
    ld e, MJ_ATTR_TEXTE
    call MjEcrire
    xor a
    ld b, FO_COL_TIRS
    ld c, FO_RANGEE_NB
    call MjNombrePoser
    ld hl, FootTexteSur
    ld b, FO_COL_TIRS + 2
    ld c, FO_RANGEE_NB
    ld e, MJ_ATTR_TEXTE
    call MjEcrire
    ld hl, FootTexteButs
    ld b, FO_COL_BUTS - 5
    ld c, FO_RANGEE_NB
    ld e, MJ_ATTR_TEXTE
    call MjEcrire
    xor a
    ld b, FO_COL_BUTS
    ld c, FO_RANGEE_NB
    call MjNombrePoser
    ; --- le message du depart
    xor a
.lettre
    ld [wMjLocal + FO_LOT], a
    call FoItemMsg
    call MjPoser
    ld a, [wMjLocal + FO_LOT]
    inc a
    cp FO_CASES_MSG
    jr c, .lettre
    xor a
    ld [wMjLocal + FO_LOT], a
    ret

; FootTour : une image. Rend A = les buts marques.
FootTour:
    call FoLogique
    call FoDessiner
    ld a, [wMjLocal + FO_BUTS]
    ret

; ------------------------------------------------------------
; FoLogique : le choix du coin, le tir, le gardien, la pause. A ne compte que pendant JEU.
; ------------------------------------------------------------
FoLogique:
    ld a, [wMjLocal + FO_ETAT]
    cp FE_FINI
    jr nz, .pasFini
    ; Sortie automatique apres ~1,8 s de celebration (ou appui sur A)
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_A, a
    jr nz, .sortirAuto
    ld hl, wMjLocal + FO_DELAI
    ld a, [hl]
    and a
    jr z, .sortirAuto
    dec [hl]
    ret
.sortirAuto
    ld a, 1
    ld [wMjSortir], a
    ret
.pasFini
    cp FE_PAUSE
    jp z, .pause
    ldh a, [hTouchesNouvelles]
    ld b, a
    ld a, [wMjLocal + FO_VISE]          ; --- le coin choisi : gauche / droite, sans sortir des trois coins
    ld c, a
    bit TOUCHE_GAUCHE, b
    jr z, .droite
    and a
    jr z, .droite
    dec a
.droite
    bit TOUCHE_DROITE, b
    jr z, .vise
    cp 2
    jr nc, .vise
    inc a
.vise
    ld [wMjLocal + FO_VISE], a
    cp c
    jr z, .pasTicVise
    push bc
    ld a, BRUIT_CURSEUR
    call DemanderBruitage
    pop bc
.pasTicVise
    bit TOUCHE_A, b
    jr nz, .tir
    ld a, [wMjLocal + FO_DELAI]         ; --- le gardien accelere au fil des tirs !
    and a
    jr z, .pas
    dec a
    ld [wMjLocal + FO_DELAI], a
    ret
.pas
    call FoAuRepos                      ; il ne bouge que si tout est dessine
    ret nz
    ld a, [wMjLocal + FO_TIRS]
    add a
    add a                               ; 4 * FO_TIRS
    ld b, a
    ld a, FO_PAS
    sub b                               ; 60 -> 56 -> 52 -> 48 -> 44 : gardien de plus en plus vif !
    ld [wMjLocal + FO_DELAI], a
    ld a, [wMjLocal + FO_SENS]
    and a
    ld a, [wMjLocal + FO_ZONE]
    jr nz, .gauche
    inc a
    ld [wMjLocal + FO_ZONE], a
    cp 2
    ret c
    ld a, 1                             ; au bout a droite : il revient
    ld [wMjLocal + FO_SENS], a
    ret
.gauche
    dec a
    ld [wMjLocal + FO_ZONE], a
    ret nz
    xor a                               ; au bout a gauche : il repart vers la droite
    ld [wMjLocal + FO_SENS], a
    ret
.tir
    call FoAuRepos                      ; (un A pendant un redessin est perdu : une image, pas plus)
    ret nz
    ld hl, wMjLocal + FO_TIRS
    inc [hl]
    ld a, [wMjLocal + FO_VISE]
    ld b, a
    ld a, [wMjLocal + FO_ZONE]
    cp b
    jr z, .arrete
    ld a, BRUIT_MJBON                  ; BRUITAGES : un but
    call DemanderBruitage
    ld hl, wMjLocal + FO_BUTS           ; but : le gardien est ailleurs, le ballon va au fond du but, dans le coin choisi
    inc [hl]
    ld a, b
    ld [wMjLocal + FO_VEUT_B], a
    ld b, FM_BUT
    jr .pausee
.arrete
    ld a, BRUIT_MJRATE                 ; BRUITAGES : un tir arrete (doux : deux notes qui montent)
    call DemanderBruitage
    ld a, FB_RIEN                       ; arrete : rien n'est retire, le ballon disparait
    ld [wMjLocal + FO_VEUT_B], a
    ld b, FM_ARRETE
.pausee
    ld a, FE_PAUSE
    ld [wMjLocal + FO_ETAT], a
    ld a, FO_PAUSE
    ld [wMjLocal + FO_DELAI], a
    ld a, b
    jr FoMessage
.pause
    ld hl, wMjLocal + FO_DELAI
    ld a, [hl]
    and a
    jr z, .fin_pause
    dec [hl]
    ret
.fin_pause
    call FoAuRepos                      ; le resultat est entierement dessine
    ret nz
    ld a, FB_MAISON                     ; le ballon revient devant le but
    ld [wMjLocal + FO_VEUT_B], a
    ld a, [wMjLocal + FO_TIRS]
    cp FO_TIRS_MAX
    jr nc, .fini
    xor a                               ; FE_JEU
    ld [wMjLocal + FO_ETAT], a
    ld a, FO_PAS
    ld [wMjLocal + FO_DELAI], a
    xor a                               ; FM_VISE
    jr FoMessage
.fini
    ld a, BRUIT_COFFRE
    call DemanderBruitage
    ld a, FE_FINI
    ld [wMjLocal + FO_ETAT], a
    ld a, 110                           ; ~1,8 s pour savourer le score puis sortie auto
    ld [wMjLocal + FO_DELAI], a
    ld a, [wMjLocal + FO_BUTS]
    ld b, FM_FINI                       ; 0-1 buts, 2-3, 4-5 : trois mots doux
    cp 2
    jr c, .mot
    inc b
    cp 4
    jr c, .mot
    inc b
.mot
    ld a, b

; FoMessage : A = le nouveau message. Le texte est a refaire.
FoMessage:
    ld [wMjLocal + FO_MESSAGE], a
    xor a
    ld [wMjLocal + FO_CURSEUR], a
    ret

; FoAuRepos : Z = rien n'est en cours de dessin (le gardien et le ballon sont ou ils doivent etre). Modifie AF, B.
FoAuRepos:
    ld a, [wMjLocal + FO_CUR]
    and a
    ret nz
    ld a, [wMjLocal + FO_AFF_G]
    ld b, a
    ld a, [wMjLocal + FO_ZONE]
    cp b
    ret nz
    ld a, [wMjLocal + FO_AFF_B]
    ld b, a
    ld a, [wMjLocal + FO_VEUT_B]
    cp b
    ret

; ------------------------------------------------------------
; FoDessiner : ce qui a change passe par la file video. Le ballon d'abord, puis le gardien : une figure a la fois (elles partagent FO_CUR).
; ------------------------------------------------------------
FoDessiner:
    ld a, 1
    call FoFigure
    ret c                               ; la file a refuse : a l'image suivante
    xor a
    call FoFigure
    ret c
    xor a                               ; --- les trois « v » (redessines a chaque image : trois cases)
.marque
    ld [wMjLocal + FO_LOT], a
    call FoMarque
    call DemanderCase
    ret c
    ld a, [wMjLocal + FO_LOT]
    inc a
    cp 3
    jr c, .marque
    ld a, [wMjLocal + FO_TIRS_AFF]      ; --- un tir de plus : trois cases de la barre, puis le nombre
    ld b, a
    ld a, [wMjLocal + FO_TIRS]
    cp b
    jr z, .buts
    ld a, b
    ld c, a
    add a
    add c                               ; 3 cases par tir
    add FO_COL_BARRE
    ld b, a
    ld c, FO_RANGEE_BARRE
    ld d, FT_JAUGE_PLEINE
    ld e, 3
    call DemanderCase
    ret c
    inc b
    call DemanderCase
    ret c
    inc b
    call DemanderCase
    ret c
    ld a, [wMjLocal + FO_TIRS]
    ld b, FO_COL_TIRS
    ld c, FO_RANGEE_NB
    call MjNombreFile
    ret c
    ld hl, wMjLocal + FO_TIRS_AFF
    inc [hl]
.buts
    ld a, [wMjLocal + FO_BUTS_AFF]      ; --- les buts
    ld b, a
    ld a, [wMjLocal + FO_BUTS]
    cp b
    jr z, .message
    ld b, FO_COL_BUTS
    ld c, FO_RANGEE_NB
    call MjNombreFile
    ret c
    ld a, [wMjLocal + FO_BUTS]
    ld [wMjLocal + FO_BUTS_AFF], a
.message
    ld a, FO_PAR_IMAGE                  ; --- le message
    ld [wMjLocal + FO_LOT], a
.case
    ld a, [wMjLocal + FO_CURSEUR]
    cp FO_CASES_MSG
    jr nc, .fini
    call FoItemMsg
    call DemanderCase
    ret c
    ld hl, wMjLocal + FO_CURSEUR
    inc [hl]
    ld hl, wMjLocal + FO_LOT
    dec [hl]
    jr nz, .case
    ret
.fini
    ld a, 255
    ld [wMjLocal + FO_CURSEUR], a
    ret

; ------------------------------------------------------------
; FoFigure : A = 0 (le gardien) ou 1 (le ballon). Met la figure ou elle doit etre : efface l'ancienne place case par case, puis dessine la
; nouvelle. Retenue 1 = la file a refuse (on reprend a l'image suivante, FO_CUR dit ou). Modifie tout.
; ------------------------------------------------------------
FoFigure:
    ld [wMjLocal + FO_LOT], a
.encore
    call FoVars
    cp [hl]
    jr nz, .travail
    and a                               ; (retenue 0) : la figure est ou il faut
    ret
.travail
    ld a, [hl]
    cp 255
    jr z, .dessine
.efface
    call FoNb
    ld b, a
    ld a, [wMjLocal + FO_CUR]
    cp b
    jr nc, .effacee
    call FoVars
    ld b, [hl]                          ; B = ou elle est dessinee
    ld a, [wMjLocal + FO_CUR]
    call FoCase
    ; Effacement propre : filet dans le but (rangee <= 8), ligne blanche en rangee 11, herbe en rangee 12
    ld e, 0
    ld a, c
    cp FO_RANGEE_BALLE
    jr c, .effFilet
    jr z, .effLigne
    ld d, FT_HERBE
    jr .effPose
.effLigne
    ld d, FT_HERBE_LIGNE
    jr .effPose
.effFilet
    ld d, FT_FILET
.effPose
    call DemanderCase
    ret c
    ld hl, wMjLocal + FO_CUR
    inc [hl]
    jr .efface
.effacee
    call FoVars
    ld [hl], 255                        ; (plus rien n'est dessine)
    xor a
    ld [wMjLocal + FO_CUR], a
    jr .encore
.dessine
    call FoNb
    ld b, a
    ld a, [wMjLocal + FO_CUR]
    cp b
    jr nc, .dessinee
    call FoVars
    ld b, a                             ; B = ou elle doit etre
    ld a, [wMjLocal + FO_CUR]
    call FoCase
    call DemanderCase
    ret c
    ld hl, wMjLocal + FO_CUR
    inc [hl]
    jr .dessine
.dessinee
    call FoVars
    ld [hl], a                          ; elle est dessinee la
    xor a
    ld [wMjLocal + FO_CUR], a
    jr .encore

; FoVars : (FO_LOT = la figure) rend HL = l'octet « ou elle est dessinee » et A = « ou elle doit etre ». Modifie AF, HL.
FoVars:
    ld a, [wMjLocal + FO_LOT]
    and a
    jr nz, .balle
    ld hl, wMjLocal + FO_AFF_G
    ld a, [wMjLocal + FO_ZONE]
    ret
.balle
    ld hl, wMjLocal + FO_AFF_B
    ld a, [wMjLocal + FO_VEUT_B]
    ret

; FoNb : (FO_LOT = la figure) A = son nombre de cases (le gardien 8 : tete 2 x 2 et corps 2 x 2 ; le ballon 4). Modifie AF.
FoNb:
    ld a, [wMjLocal + FO_LOT]
    and a
    ld a, 8
    ret z
    ld a, 4
    ret

; ------------------------------------------------------------
; FoCase : (FO_LOT = la figure) A = la case (0 a 7), B = ou la figure est (gardien : le coin 0 a 2 ; ballon : un coin 0 a 2 ou FB_MAISON).
; Rend B = colonne, C = rangee, D = tuile, E = attribut. Modifie AF, HL.
; Le gardien : colonnes 5 + 4 x coin et la suivante ; rangees 5 a 8 ; la tete (cases 0 a 3) en coins arrondis retournes comme il faut (bits 5
; et 6 de l'attribut), le corps (cases 4 a 7) plein. Le ballon : 2 x 2 coins arrondis, au fond du but (rangees 7-8, sur les colonnes du gardien)
; ou devant (colonnes 9-10, rangees 11-12).
; ------------------------------------------------------------
FoCase:
    ld e, a                             ; E = la case (0..7 gardien, 0..3 ballon)
    ld a, [wMjLocal + FO_LOT]
    and a
    jr nz, .balle
    ld a, b
    add a
    add a
    add 5
    ld b, a
    ld c, 5
    ld a, e                             ; colonne = base + (case & 1), rangee = base + (case / 2)
    and 1
    add b
    ld b, a
    ld a, e
    srl a
    add c
    ld c, a
    ld a, FT_GARD_0
    add e
    ld d, a
    ld e, 2                             ; palette 2 (gardien maillot or/orange), banque video 0
    ret
.balle
    ld a, b
    cp 3
    jr nc, .maison
    add a
    add a
    add 5
    ld b, a
    ld c, 7
    jr .ballon
.maison
    ld b, 9
    ld c, FO_RANGEE_BALLE
.ballon
    ld a, e
    and 1
    add b
    ld b, a
    ld a, e
    srl a
    add c
    ld c, a
    ld a, FT_BAL_0
    add e
    ld d, a
    ld e, 1                             ; palette 1 (vrai ballon noir/blanc sur pelouse), banque video 0
    ret

; ------------------------------------------------------------
; FoMarque : A = un coin (0 a 2). Rend B = colonne, C = rangee, D = fleche viseur or, E = palette 3.
; ------------------------------------------------------------
FoMarque:
    ld c, a
    ld a, [wMjLocal + FO_VISE]
    cp c
    ld d, FT_VISEUR_OFF
    jr nz, .pose
    ld d, FT_VISEUR_ON
.pose
    ld a, c
    add a
    add a
    add 5
    ld b, a
    ld c, FO_RANGEE_MARQUE
    ld e, 3
    ret

; ------------------------------------------------------------
; FoItemMsg : A = une case du message (0 a FO_CASES_MSG - 1 : deux lignes de 18 lettres). Rend B = colonne, C = rangee, D = la lettre,
; E = attribut. Modifie AF, HL.
; ------------------------------------------------------------
FoItemMsg:
    push af
    ld c, FO_RANGEE_MSG
.ligne
    cp 18
    jr c, .colonne
    sub 18
    inc c
    jr .ligne
.colonne
    inc a
    ld b, a                             ; colonne 1 + (la case modulo 18)
    pop af
    ld e, a
    ld d, 0
    ld a, [wMjLocal + FO_MESSAGE]
    add a
    ld hl, FoMessages
    add l
    ld l, a
    jr nc, .lire
    inc h
.lire
    ld a, [hli]
    ld h, [hl]
    ld l, a                             ; le texte de ce message (36 octets)
    add hl, de
    ld d, [hl]                          ; sa lettre
    ld e, MJ_ATTR_TEXTE
    ret

; ------------------------------------------------------------
; Les donnees
; ------------------------------------------------------------
MACRO FO_RGB
    dw (\3 << 10) | (\2 << 5) | \1
ENDM

; 4 palettes riches GBC : 0=pelouse/filet, 1=poteaux/ballon, 2=gardien or, 3=viseur/jauge
FootPalettes:
    FO_RGB 8, 22, 7                 ; 0 : pelouse verte + filet blanc
    FO_RGB 4, 15, 4
    FO_RGB 31, 31, 31
    FO_RGB 22, 27, 22
    FO_RGB 8, 22, 7                 ; 1 : poteaux blancs & ballon noir/blanc sur pelouse
    FO_RGB 31, 31, 31
    FO_RGB 21, 23, 25
    FO_RGB 2, 3, 6
    FO_RGB 8, 22, 7                 ; 2 : gardien (peau + maillot or/orange + gants/cheveux)
    FO_RGB 31, 24, 18
    FO_RGB 31, 18, 2
    FO_RGB 3, 4, 10
    FO_RGB 31, 31, 31               ; 3 : viseur cible or & jauge de tirs
    FO_RGB 22, 26, 30
    FO_RGB 31, 22, 2
    FO_RGB 4, 6, 13
ASSERT @ - FootPalettes == 4 * 8, "quatre palettes de 8 octets"

; Les messages : deux lignes de EXACTEMENT 18 caracteres (rangees 9 et 10, colonnes 1 a 18), centrees a la main.
MACRO message2                      ; message2 etiquette, "ligne 1", "ligne 2"
\1:
    db \2
    db \3
    ASSERT @ - \1 == 36, "un message de « Foot » : deux lignes de 18 caracteres"
ENDM

FoMessages:
    dw FoMsgVise, FoMsgBut, FoMsgArrete, FoMsgFini0, FoMsgFini1, FoMsgFini2
ASSERT (@ - FoMessages) / 2 == FM_FINI + 3, "un texte par message"

    message2 FoMsgVise,   " Gauche ou droite,", " puis appuie sur <BOUTON_A>"
    message2 FoMsgBut,    "      But !       ", "    Bien tiré !   "
    message2 FoMsgArrete, "     Arrêté !     ", "   Pas grave !    "
    message2 FoMsgFini0,  "5 tirs, bien joué!", " On s'entraîne !  "
    message2 FoMsgFini1,  "5 tirs, bien joué!", "   Beau match !   "
    message2 FoMsgFini2,  "5 tirs, bien joué!", "  Quel tireur !   "

FootTitre:      db "Foot : tir au but", 0
FootTexteTirs:  db "Tirs", 0
FootTexteSur:   db "/5", 0
FootTexteButs:  db "Buts", 0
