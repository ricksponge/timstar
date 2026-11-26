; ============================================================
;  La barre de progression (ticket T90, CARNET3, puis T102). Chantier K (carnet). Incluse par decouvertes.asm (main.asm est gele).
;
;  CONTRAT
;    - Entree : BarreVersTresor, appelee par la page Progression (decouvertes.asm) APRES le fond et les reperes. Meme banque que la
;      page (BANQUE_CARNET) : un simple `call`. Rien n'est ecrit en banque 0.
;    - Sortie : ret ; modifie tout ; n'ecrit que dans wCarnetImage : rangee 1 « n sur N », rangee 2 « choses apprises », rangee 3 la barre
;      (un bord, 15 cases de 8 pixels, l'etoile au bout), rangee 4 le repere « l'etoile » avec un petit triangle sous la case ou la barre
;      passe FIN_POURCENT (70 %, lu dans episode.asm : le seuil de la fin du jeu). Aucune touche prise.
;    - Elle laisse derriere elle : wBarreFaites, wBarreTotal, wBarrePixels (lisibles par les tests).
;
;  T102 : CE QUI EST COMPTE. Plus de missions : les LECTURES. n = les drapeaux DR_LU_xxx leves (51 au total, LU_NB, episode.asm). Chaque
;  point lu leve son drapeau a la premiere lecture ; relire ne le compte pas deux fois. Le meme compte sert a la fin du jeu
;  (FinJeuControler, episode.asm), donc la barre et la fin ne peuvent pas se contredire. LA BARRE NE DESCEND JAMAIS (un drapeau lu reste leve).
;
;  CE QUI EST CALCULE (jamais ecrit en dur)
;    pixels = faites * 120 / total, a l'entier inferieur, mais au moins 1 des qu'une chose est faite, et 120 seulement quand tout
;             est fait : la barre est pleine a la toute fin, jamais avant, et ne deborde jamais.
;    le repere : BARRE_SEUIL_PIXELS = 120 x FIN_POURCENT / 100 (84 aujourd'hui), la case = 84 / 8 = la 11e (colonne BARRE_COL_SEUIL).
;    Le chiffre en toutes lettres est ce que l'enfant lit, la barre n'est que l'image. Les mots restent positifs : « choses apprises ».
;
;  LES TUILES : barre_0 a barre_8 (0 a 8 pixels de bleu) et barre_debut, dans donnees/interface/police.txt (T90) ; le triangle
;  pict_haut (CARNET3).
; ============================================================

; AVENTURE: eleve
; T102 : LE NOUVEAU JEU COMPTE DES LECTURES, PLUS DES MISSIONS. UN SEUL ENDROIT : ici. Les 51 drapeaux DR_LU_A01 a DR_LU_D13 (donnees/drapeaux.txt)
; forment DEUX SUITES de numeros : les 48 premiers (propres a l'eleve, A01 a C12) et les 3 derniers (communs, C13 a C15). Le compteur
; (BarreCompter, plus bas) les parcourt ; le total est LU_NB ; la fin se gagne a faites x 100 >= FIN_POURCENT x LU_NB, soit LU_SEUIL
; lectures (70 % de 51 arrondi au-dessus = 36). Un drapeau de lecture de plus = declarer le drapeau (a la suite d'une des deux suites) ; si une
; suite change de taille, ces lignes la suivent toutes seules (tools/tests/test_lecture_compteur.py verifie que les 51 sont bien dans les deux suites).
DEF LU_PROPRES_PREMIER   EQU DR_LU_A01
DEF LU_PROPRES_NB        EQU DR_LU_C12 - DR_LU_A01 + 1
DEF LU_COMMUNS_PREMIER   EQU DR_LU_C13
DEF LU_COMMUNS_NB        EQU DR_LU_C15 - DR_LU_C13 + 1
DEF LU_NB                EQU LU_PROPRES_NB + LU_COMMUNS_NB
DEF LU_SEUIL             EQU (LU_NB * FIN_POURCENT + 99) / 100
ASSERT LU_PROPRES_NB > 0 && LU_COMMUNS_NB > 0 && LU_NB < 256, "T102 : les deux suites de drapeaux de lecture sont mal bornees"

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
ASSERT TUILE_BARRE_8 == TUILE_BARRE_0 + 8, "les neuf tuiles de la barre se suivent"

SECTION "CarnetBarre_vars", WRAM0
wBarreFaites: ds 1          ; les missions finies de l'aventure
wBarreTotal:  ds 1          ; les missions de l'aventure
wBarrePixels: ds 1          ; 0 a BARRE_LARGEUR
wBarreTexte:  ds 20         ; le texte de la rangee 1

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

; BarreCompter (T102) : wBarreFaites = le nombre de drapeaux de lecture DR_LU_xxx leves (LU_NB au plus), wBarreTotal = LU_NB.
;   Les deux suites de numeros viennent de episode.asm (LU_PROPRES_*, LU_COMMUNS_*) : un drapeau lu compte UNE fois, relire ne change rien.
;   Avant T102 elle comptait les missions finies des episodes ; wBarreListe n'est plus rempli. Modifie tout.
BarreCompter:
    xor a
    ld [wBarreFaites], a
    ld a, LU_NB
    ld [wBarreTotal], a
    ld d, 0                         ; D = les drapeaux leves
    ld c, LU_PROPRES_PREMIER
    ld e, LU_PROPRES_NB
    call .suite
    ld c, LU_COMMUNS_PREMIER
    ld e, LU_COMMUNS_NB
    call .suite
    ld a, d
    ld [wBarreFaites], a
    ret
; .suite : C = le premier octet de drapeau, E = combien (des octets qui se suivent) ; D monte de 1 par drapeau leve. Modifie AF, BC, E, HL.
.suite
    ld a, c
    push bc
    call TesterOctet                ; NZ = leve
    pop bc
    jr z, .baisse
    inc d
.baisse
    inc c
    dec e
    jr nz, .suite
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
