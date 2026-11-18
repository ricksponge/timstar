; ============================================================
;  La barre « VERS LE TRESOR » (ticket T90). Chantier K (carnet). Incluse par page2.asm (main.asm est gele).
;
;  CONTRAT
;    - Entree : BarreVersTresor, appelee par P2Eleve (page 2 du carnet, l'eleve) APRES le fond et les reperes.
;      Meme banque que la page (BANQUE_CARNET) : un simple `call`. Rien n'est ecrit en banque 0.
;    - Sortie : ret ; modifie tout ; n'ecrit que dans wCarnetImage : rangee 13 le titre, rangee 14 la barre (un bord, 15 cases
;      de 8 pixels, l'etoile au bout), rangee 15 le nombre de choses faites. Aucune touche prise.
;    - Elle laisse derriere elle : wBarreFaites, wBarreTotal, wBarrePixels (lisibles par les tests), et ecrase wP5Entree et
;      wP5Titre (la page Episodes les relit toujours avant de s'en servir).
;
;  DEUX REGLES DE CONCEPTION (decision de l'auteur, ticket #204)
;    1. LA BARRE NE DESCEND JAMAIS. Elle montre ce qui est GAGNE. Le texte dit « 7 choses faites », jamais « il en reste 9 ».
;       Une mission est comptee des qu'elle a une appreciation (wMissionNiveaux, gardee meme quand on la rejoue) ou qu'elle
;       est marquee finie (wMissionEtapes). Une mission REJOUEE repasse a l'etape 1, mais garde son appreciation : elle reste comptee.
;       Tant qu'une mission n'est pas finie une premiere fois, elle ne compte pas.
;    2. ELLE VIT DANS LE CARNET, pas en permanence a l'ecran.
;
;  CE QUI EST CALCULE (jamais ecrit en dur)
;    faites = les missions des episodes du HEROS JOUE (TableEpisodes, comme EpisodeSuivant : un episode avec un titre et au
;             moins une mission) qui sont finies. total = toutes les missions de ces episodes.
;    pixels = faites * 120 / total, a l'entier inferieur, mais au moins 1 des qu'une chose est faite, et 120 seulement quand tout
;             est fait : la barre est pleine a la toute fin, jamais avant, et ne deborde jamais.
;    Le jour ou une mission s'ajoute a un episode, total monte tout seul : la barre RECULE en pourcentage alors que le nombre de
;    choses faites ne bouge pas. C'est voulu : le chiffre en toutes lettres est ce que l'enfant lit, la barre n'est que l'image.
;
;  LES TUILES : barre_0 a barre_8 (0 a 8 pixels de bleu) et barre_debut, dans donnees/interface/police.txt (T90).
; ============================================================

DEF BARRE_COL_TITRE   EQU 2
DEF BARRE_RANGEE_TITRE EQU 13
DEF BARRE_RANGEE      EQU 14       ; la barre : le bord en colonne 1, les cases en colonnes 2 a 16, l'etoile en colonne 17
DEF BARRE_RANGEE_TEXTE EQU 15
DEF BARRE_CELLULES    EQU 15
DEF BARRE_LARGEUR     EQU 120                      ; pixels : 15 cases de 8
ASSERT BARRE_LARGEUR == BARRE_CELLULES * 8
DEF BARRE_EPISODES    EQU 32                       ; EPISODE_RANGS_MAX : les episodes d'une aventure
ASSERT TUILE_BARRE_8 == TUILE_BARRE_0 + 8, "les neuf tuiles de la barre se suivent"

SECTION "CarnetBarre_vars", WRAM0
wBarreFaites: ds 1          ; les missions finies de l'aventure
wBarreTotal:  ds 1          ; les missions de l'aventure
wBarrePixels: ds 1          ; 0 a BARRE_LARGEUR
wBarreBase:   ds 1          ; travail : le premier episode de l'aventure du heros
wBarreRang:   ds 1          ; travail : l'episode lu
wBarreTexte:  ds 20         ; le texte de la rangee 15

SECTION "CarnetBarre_moteur", ROMX, BANK[BANQUE_CARNET]

EXPORT BarreVersTresor, BarreCompter, BarrePixelsCalculer, wBarreFaites, wBarreTotal, wBarrePixels

; BarreVersTresor : voir le CONTRAT. Modifie tout.
BarreVersTresor:
    call BarreCompter
    call BarrePixelsCalculer
    CTEXTE BarreTxtTitre, BARRE_COL_TITRE, BARRE_RANGEE_TITRE
    call BarreDessiner
    jp BarreEcrireTexte

; BarreCompter : range dans wBarreFaites et wBarreTotal le compte des missions de l'aventure du heros joue. Modifie tout.
BarreCompter:
    xor a
    ld [wBarreFaites], a
    ld [wBarreTotal], a
    ld [wBarreRang], a
    ld a, [wHerosJoue]
    rrca
    rrca
    rrca
    and %11100000                   ; heros x 32 : le premier numero de son aventure (comme EpisodeSuivant)
    ld [wBarreBase], a
.episode
    ld a, [wBarreBase]
    ld hl, wBarreRang
    add [hl]
    ld c, a
    call P5Lire                     ; (banque 0) wP5Entree : le nombre de missions puis leurs numeros ; wP5Titre : vide = pas d'episode
    ld a, [wP5Titre]
    and a
    jr z, .suivant                  ; entree vide
    ld a, [wP5Entree]
    and a
    jr z, .suivant                  ; sans mission : il ne compte pas
    ld b, a
    ld hl, wP5Entree + 1
.mission
    ld a, [hli]
    push hl
    push bc
    cp MISSIONS_MAX
    jr nc, .pasUne                  ; MISSION_AUCUNE : une place vide
    ld e, a
    ld d, 0
    ld hl, wBarreTotal
    inc [hl]
    ld hl, wMissionNiveaux
    add hl, de
    ld a, [hl]
    and a
    jr nz, .faite                   ; une appreciation : finie au moins une fois (et rejouee ou non, elle compte)
    ld hl, wMissionEtapes
    add hl, de
    ld a, [hl]
    cp MISSION_FINIE
    jr nz, .pasUne
.faite
    ld hl, wBarreFaites
    inc [hl]
.pasUne
    pop bc
    pop hl
    dec b
    jr nz, .mission
.suivant
    ld hl, wBarreRang
    inc [hl]
    ld a, [hl]
    cp BARRE_EPISODES
    jr c, .episode
    ret

; BarrePixelsCalculer : wBarrePixels = wBarreFaites * 120 / wBarreTotal (voir le CONTRAT). Modifie tout.
BarrePixelsCalculer:
    xor a
    ld [wBarrePixels], a
    ld a, [wBarreTotal]
    and a
    ret z                           ; aucune mission : une barre vide
    ld c, a                         ; C = total
    ld a, [wBarreFaites]
    cp c
    jr c, .borne
    ld a, c                         ; jamais plus de choses faites que de choses a faire
.borne
    ld b, a                         ; B = faites (compteur)
    and a
    ret z                           ; rien de fait : zero pixel
    ld d, 0                         ; D = pixels
    ld e, 0                         ; E = le reste de la division
.pas
    ld a, e
    add BARRE_LARGEUR               ; reste < total, donc reste + 120 < 128 + 120 : tient sur un octet
    ld e, a
.divise
    ld a, e
    cp c
    jr c, .suite
    sub c
    ld e, a
    inc d
    jr .divise
.suite
    dec b
    jr nz, .pas
    ld a, d
    and a
    jr nz, .pose
    inc a                           ; une chose faite se voit toujours : au moins un pixel
.pose
    ld [wBarrePixels], a
    ret

; BarreDessiner : le bord, 15 cases (0 a 8 pixels chacune), l'etoile. Rangee BARRE_RANGEE. Modifie tout.
BarreDessiner:
    ld hl, wCarnetImage + BARRE_RANGEE * CARNET_COLS + 1
    ld a, TUILE_BARRE_DEBUT
    ld [hli], a
    ld a, [wBarrePixels]
    ld c, a                         ; C = les pixels qui restent a poser
    ld b, BARRE_CELLULES
.cellule
    ld a, c
    cp 8
    jr nc, .pleine
    ld c, 0                         ; case partielle (ou vide) : tout le reste y tient
    jr .pose
.pleine
    sub 8
    ld c, a
    ld a, 8
.pose
    add TUILE_BARRE_0
    ld [hli], a
    dec b
    jr nz, .cellule
    ld [hl], SYMBOLE_PICT_ETOILE    ; l'etoile au bout
    ret

; BarreEcrireTexte : rangee 15, « n choses faites » (jamais ce qui manque). Rien de fait : une phrase pour se lancer. Modifie tout.
BarreEcrireTexte:
    ld hl, wBarreTexte
    ld a, [wBarreFaites]
    and a
    jr nz, .nombre
    ld de, BarreTxtZero
    call BarreCopier
    jr .poser
.nombre
    call BarreNombre
    ld a, [wBarreFaites]
    cp 1
    ld de, BarreTxtUne
    jr z, .copie
    ld de, BarreTxtPlusieurs
.copie
    call BarreCopier
.poser
    CTEXTE wBarreTexte, BARRE_COL_TITRE, BARRE_RANGEE_TEXTE
    ret

; BarreNombre : A = n (0 a 255), HL = ou l'ecrire. Ecrit les chiffres sans zero devant ; rend HL apres le dernier. Modifie AF, BC, D.
BarreNombre:
    ld c, 0                         ; C = 1 des qu'un chiffre est ecrit (les zeros d'apres s'ecrivent)
    ld d, 100
    call .chiffre
    ld d, 10
    call .chiffre
    add CHARVAL("0")                ; les unites : toujours ecrites
    ld [hli], a
    ret
; .chiffre : A = le reste, D = le poids. Ecrit le chiffre (sauf un zero de tete) ; rend le nouveau reste.
.chiffre
    ld b, 0
.sous
    cp d
    jr c, .ecrire
    sub d
    inc b
    jr .sous
.ecrire
    push af
    ld a, b
    or c
    jr z, .rien
    ld c, 1
    ld a, b
    add CHARVAL("0")
    ld [hli], a
.rien
    pop af
    ret

; BarreCopier : copie le texte DE (fini par 0) en HL, zero compris. Rend HL apres le zero. Modifie AF, DE.
BarreCopier:
    ld a, [de]
    inc de
    ld [hli], a
    and a
    jr nz, BarreCopier
    ret

BarreTxtTitre:     db "VERS LE TRÉSOR", 0
BarreTxtZero:      db "C'est parti !", 0
BarreTxtUne:       db " chose faite", 0
BarreTxtPlusieurs: db " choses faites", 0
