; ============================================================
;  La barre des decouvertes (ticket T90, reprise par CARNET3). Chantier K (carnet). Incluse par decouvertes.asm (main.asm est gele).
;
;  CONTRAT
;    - Entree : BarreVersTresor, appelee par la page Decouvertes (decouvertes.asm) APRES le fond et les reperes. Meme banque que la
;      page (BANQUE_CARNET) : un simple `call`. Rien n'est ecrit en banque 0 (sauf BarreLire, plus bas : elle change de banque).
;    - Sortie : ret ; modifie tout ; n'ecrit que dans wCarnetImage : rangee 1 « n sur N », rangee 2 « choses apprises », rangee 3 la barre
;      (un bord, 15 cases de 8 pixels, l'etoile au bout), rangee 4 le repere « l'etoile » avec un petit triangle sous la case ou la barre
;      passe FIN_POURCENT (70 %, lu dans episode.asm : le seuil de la fin du jeu). Aucune touche prise.
;    - Elle laisse derriere elle : wBarreFaites, wBarreTotal, wBarrePixels (lisibles par les tests) et wBarreListe : les numeros des
;      missions FAITES, dans l'ordre des episodes (wBarreListe[0] a wBarreListe[wBarreFaites - 1]). C'est la liste de la page
;      Decouvertes. Elle ecrase wBarreEntree et wBarreTitre (BarreLire les relit toujours avant de s'en servir).
;
;  CE QUI A CHANGE (CARNET3, decision de l'auteur du 26 novembre 2026 : « n sur 31 choses apprises »)
;    Le texte dit maintenant « n sur N » : un total, donc ce qui reste a trouver se devine. C'est voulu par l'auteur (maquette validee).
;    Le titre « VERS LE TRESOR » et « C'est parti ! » n'existent plus. Les mots restent positifs : « choses apprises », jamais de
;    reussite ni d'echec.
;
;  CE QUI RESTE VRAI (regle de conception de l'auteur, ticket #204)
;    LA BARRE NE DESCEND JAMAIS. Une mission est comptee des qu'elle a une appreciation (wMissionNiveaux, gardee meme quand on la
;    rejoue) ou qu'elle est marquee finie (wMissionEtapes). Une mission REJOUEE repasse a l'etape 1 mais garde son appreciation :
;    elle reste comptee. Tant qu'une mission n'est pas finie une premiere fois, elle ne compte pas.
;
;  CE QUI EST CALCULE (jamais ecrit en dur)
;    faites = les missions des episodes du HEROS JOUE (TableEpisodes, comme EpisodeSuivant : un episode avec un titre et au
;             moins une mission) qui sont finies. total = toutes les missions de ces episodes.
;    pixels = faites * 120 / total, a l'entier inferieur, mais au moins 1 des qu'une chose est faite, et 120 seulement quand tout
;             est fait : la barre est pleine a la toute fin, jamais avant, et ne deborde jamais.
;    le repere : BARRE_SEUIL_PIXELS = 120 x FIN_POURCENT / 100 (84 aujourd'hui), la case = 84 / 8 = la 11e (colonne BARRE_COL_SEUIL).
;    Le jour ou une mission s'ajoute a un episode, total monte tout seul : la barre RECULE en pourcentage alors que le nombre de
;    choses apprises ne bouge pas. C'est voulu : le chiffre en toutes lettres est ce que l'enfant lit, la barre n'est que l'image.
;
;  LES TUILES : barre_0 a barre_8 (0 a 8 pixels de bleu) et barre_debut, dans donnees/interface/police.txt (T90) ; le triangle
;  pict_haut (CARNET3).
; ============================================================

DEF BARRE_COL_TITRE   EQU 2
DEF BARRE_RANGEE_NOMBRE EQU 1      ; « n sur N »
DEF BARRE_RANGEE_LIBELLE EQU 2     ; « choses apprises »
DEF BARRE_RANGEE      EQU 3        ; la barre : le bord en colonne 1, les cases en colonnes 2 a 16, l'etoile en colonne 17
DEF BARRE_RANGEE_MARQUE EQU 4      ; le repere : « l'etoile » et le triangle
DEF BARRE_CELLULES    EQU 15
DEF BARRE_LARGEUR     EQU 120                      ; pixels : 15 cases de 8
ASSERT BARRE_LARGEUR == BARRE_CELLULES * 8
DEF BARRE_SEUIL_PIXELS EQU BARRE_LARGEUR * FIN_POURCENT / 100   ; FIN_POURCENT : episode.asm (le seuil de la fin du jeu)
DEF BARRE_COL_SEUIL   EQU 2 + BARRE_SEUIL_PIXELS / 8           ; la colonne de la case ou la barre passe ce seuil
ASSERT BARRE_COL_SEUIL >= 2 && BARRE_COL_SEUIL < 2 + BARRE_CELLULES, "le repere doit tomber sur une case de la barre"
DEF BARRE_EPISODES    EQU 32                       ; EPISODE_RANGS_MAX : les episodes d'une aventure
DEF BARRE_TITRE_MAX   EQU 15                       ; caracteres du titre d'episode gardes par BarreLire
DEF BARRE_LISTE_MAX   EQU MISSIONS_MAX             ; au plus une ligne par numero de mission
ASSERT TUILE_BARRE_8 == TUILE_BARRE_0 + 8, "les neuf tuiles de la barre se suivent"

SECTION "CarnetBarre_vars", WRAM0
wBarreFaites: ds 1          ; les missions finies de l'aventure
wBarreTotal:  ds 1          ; les missions de l'aventure
wBarrePixels: ds 1          ; 0 a BARRE_LARGEUR
wBarreBase:   ds 1          ; travail : le premier episode de l'aventure du heros
wBarreRang:   ds 1          ; travail : l'episode lu
wBarreTexte:  ds 20         ; le texte de la rangee 1
wBarreListe:  ds BARRE_LISTE_MAX   ; les numeros des missions faites, dans l'ordre des episodes
wBarreEntree: ds 5          ; BarreLire : l'episode lu : nombre de missions, puis leurs numeros
wBarreTitre:  ds BARRE_TITRE_MAX + 1   ; BarreLire : son titre (premiere ligne), fini par 0 ; vide = pas d'episode

SECTION "CarnetPage1_barre", ROM0

EXPORT BarreLire, wBarreEntree, wBarreTitre, wBarreListe

; BarreLire (ex P5Lire, page Episodes) : C = numero d'episode -> wBarreEntree (nombre de missions, puis leurs 4 numeros) et wBarreTitre
;   (le titre, sa premiere ligne, BARRE_TITRE_MAX caracteres au plus, fini par 0). Premier octet de wBarreTitre a 0 = il n'y a pas
;   d'episode a ce numero. TableEpisodes est dans BANQUE_EPISODES : cette routine, en banque 0, la rend visible le temps de lire.
;   Modifie tout.
BarreLire:
    xor a
    ld [wBarreTitre], a
    ld a, c
    cp NB_EPISODES
    ret nc
    ldh a, [hBanque]
    push af
    ld a, BANQUE_EPISODES
    call ChangerBanque
    call EpisodeAdresse         ; HL = l'entree de C
    ld de, wBarreEntree
    ld b, EPI_TITRE             ; nombre de missions + leurs 4 numeros
.entree
    ld a, [hli]
    ld [de], a
    inc de
    dec b
    jr nz, .entree
    ld a, [hli]                 ; EPI_TITRE : l'adresse du titre
    ld h, [hl]
    ld l, a
    or h
    jr z, .fin                  ; 0 = pas d'episode
    ld de, wBarreTitre
    ld b, BARRE_TITRE_MAX
.titre
    ld a, [hli]
    and a
    jr z, .fini
    cp TXT_LIGNE
    jr z, .fini                 ; la premiere ligne seulement
    ld [de], a
    inc de
    dec b
    jr nz, .titre
.fini
    xor a
    ld [de], a
.fin
    pop af
    jp ChangerBanque

SECTION "CarnetBarre_moteur", ROMX, BANK[BANQUE_CARNET]

EXPORT BarreVersTresor, BarreAfficher, BarreCompter, BarrePixelsCalculer, wBarreFaites, wBarreTotal, wBarrePixels

; BarreVersTresor : BarreCompter puis BarreAfficher (voir le CONTRAT). Modifie tout.
BarreVersTresor:
    call BarreCompter
    ; (tombe sur BarreAfficher)

; BarreAfficher : dessine le compteur, la barre et le repere d'apres wBarreFaites, wBarreTotal et wBarreListe, que BarreCompter vient de
; remplir. Modifie tout.
BarreAfficher:
    call BarrePixelsCalculer
    CTEXTE BarreTxtLibelle, BARRE_COL_TITRE, BARRE_RANGEE_LIBELLE
    CTEXTE BarreTxtEtoile, BARRE_COL_SEUIL - 1 - 8, BARRE_RANGEE_MARQUE   ; « l'etoile » (8 caracteres), une espace, puis le triangle
    ld a, SYMBOLE_PICT_HAUT
    ld [wCarnetImage + BARRE_RANGEE_MARQUE * CARNET_COLS + BARRE_COL_SEUIL], a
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
    call BarreLire                  ; (banque 0) wBarreEntree : le nombre de missions puis leurs numeros ; wBarreTitre : vide = pas d'episode
    ld a, [wBarreTitre]
    and a
    jr z, .suivant                  ; entree vide
    ld a, [wBarreEntree]
    and a
    jr z, .suivant                  ; sans mission : il ne compte pas
    ld b, a
    ld hl, wBarreEntree + 1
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
    ld a, [wBarreFaites]        ; CARNET3 : on garde son numero (E) dans la liste des missions faites
    cp BARRE_LISTE_MAX
    jr nc, .compte              ; (garde-fou : jamais plus de lignes que de numeros de mission)
    ld c, a
    ld b, 0
    ld hl, wBarreListe
    add hl, bc
    ld [hl], e
.compte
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

; BarreEcrireTexte : rangee 1, « n sur N » (n = choses apprises, N = le total). Modifie tout.
BarreEcrireTexte:
    ld hl, wBarreTexte
    ld a, [wBarreFaites]
    call BarreNombre
    ld de, BarreTxtSur
    call BarreCopier            ; recopie aussi le 0 de fin : HL pointe apres lui
    dec hl                      ; on revient sur ce 0 pour continuer le texte
    ld a, [wBarreTotal]
    call BarreNombre
    xor a
    ld [hl], a
    CTEXTE wBarreTexte, BARRE_COL_TITRE, BARRE_RANGEE_NOMBRE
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

BarreTxtLibelle:   db "choses apprises", 0
BarreTxtSur:       db " sur ", 0
BarreTxtEtoile:    db "l'étoile", 0
