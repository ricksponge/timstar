; ============================================================
;  Une fleche montre ce qu'on peut toucher, apres six secondes sans rien faire (ticket T89, GitHub #203)
;
;  POURQUOI : le plan du hall est un declencheur sur une case de mur, et rien ne dit qu'on peut le toucher.
;  L'equilibre a tenir : la fleche n'apparait QU'APRES un moment sans rien faire, et s'eteint des que la chose a servi.
;  Celui qui cherche de lui-meme ne la voit jamais et garde le plaisir de trouver ; celui qui est perdu est repeche.
;  Une fleche permanente sur chaque objet jouable rendrait l'ecran penible et tuerait la decouverte.
;
;  CONTRAT
;   - Entree : SignalImage, appelee UNE fois par image par PreparerPersonnages (perso.asm, une ligne), APRES le dessin du heros
;     et des personnages. Elle ne change aucune banque, sauf UNE fois quand le delai est atteint (copie de la liste des
;     declencheurs, puis choix de la cible dans la banque BANQUE_HEROS).
;   - Ce qu'elle dessine : UN SEUL triangle (jamais deux), un objet de la table fantome, a la PREMIERE place libre, donc
;     apres tous les personnages. Si la ligne est pleine (10 objets), la console retire l'objet de plus grand numero :
;     c'est la fleche, jamais un personnage. S'il n'y a plus aucune place libre, on ne la dessine pas.
;     Le triangle est la tuile SYMBOLE_SUITE de la police (banque video 1, bit 3 de l'attribut) : 0 tuile de plus.
;     Sa couleur est la couleur 2 de la palette d'objet SIGNAL_PALETTE (le rouge de « habit_rouge » : donnees/palettes.txt) ;
;     il ne change aucune palette, il emprunte celle-la (un test verifie qu'elle est rouge sur tous les ecrans et pour les 4 heros).
;   - Quand : seulement en exploration, sans AUCUNE touche tenue, pendant DELAI_SIGNAL images de suite. Une touche, un
;     dialogue, un script, le carnet, une porte, tout cela remet le compte a DELAI_SIGNAL et eteint la fleche.
;     DELAI_SIGNAL est une proposition (6 secondes), jamais essayee avec un enfant : on la change ICI, nulle part ailleurs.
;   - Sur quoi : la chose jouable la plus proche du heros (distance « en ville » entre les centres) parmi
;       * les personnages de l'ecran qui ont un script (wPresents) ;
;       * les declencheurs mode=a sans drapeau (les 4 premiers de la liste, comme EssayerLire) ;
;     qui n'ont pas deja servi. Rouxy ne parle pas : pas de fleche quand on joue Rouxy.
;     Le choix se fait UNE fois, au moment ou le delai est atteint. Si rien n'est a montrer, rien ne s'affiche.
;   - « Deja servi » : EssayerParler (script.asm) et EssayerLire (lecture.asm) appellent SignalServi (A = qui) quand un script
;     demarre sur une chose, fleche ou pas. Un personnage servi n'a plus de fleche jusqu'a ce qu'on change d'ecran.
;     Un declencheur servi n'en a plus de la partie (un octet par ecran, wSignalDecl, remis a zero a l'extinction de la
;     console : rien n'est sauve, aucun octet de sauvegarde pris).
;   - Ce qu'elle laisse derriere elle : rien d'autre que ses variables et un objet de wOAM.
;   - Place : banque 0 = SignalImage et ses petits morceaux (mesure dans le compte rendu du ticket) ;
;     banque BANQUE_HEROS = le choix de la cible (SignalChoisir) et la marque « servi » (SignalServi).
; ============================================================

; Combien d'images sans rien faire avant la fleche (60 images = 1 seconde). Au moins 1.
DEF DELAI_SIGNAL    EQU 360
; La tuile : le triangle vers le bas de la police (banque video 1). Bit 3 de l'attribut = banque video 1.
DEF SIGNAL_TUILE    EQU SYMBOLE_SUITE
; La palette d'objet dont on emprunte la couleur 2 : le rouge de « habit_rouge » (donnees/palettes.txt, personnages 4).
DEF SIGNAL_PALETTE  EQU 4
DEF SIGNAL_ATTRIBUT EQU %00001000 | SIGNAL_PALETTE
; Le plus haut qu'on pose la fleche (Y d'objet), pour qu'elle ne sorte pas de l'ecran en haut meme quand elle rebondit.
DEF SIGNAL_Y_MIN    EQU 19
; Identifiants pour SignalServi : 0 a PRESENTS_MAX - 1 = une place de wPresents ; SIGNAL_DECL + n = le declencheur n de l'ecran.
DEF SIGNAL_DECL     EQU $10
DEF SIGNAL_DECL_MAX EQU 4       ; autant que LIRE_MAX (lecture.asm)

ASSERT DELAI_SIGNAL >= 1 && DELAI_SIGNAL <= $FFFF, "DELAI_SIGNAL : de 1 a 65535 images"
ASSERT ETAT_EXPLORATION == 0, "SignalImage : `and a` suppose ETAT_EXPLORATION = 0"
ASSERT LIRE_MAX == SIGNAL_DECL_MAX * DECLENCHEUR_TAILLE + 1, "SignalChoisir lit la meme liste que EssayerLire"
ASSERT DECLENCHEUR_TAILLE == 8, "SignalServi (lecture.asm) divise par 8"

SECTION "VariablesSignal", WRAM0
wSignalCompteur:  ds 2          ; images qui restent avant la fleche ; 0 = deja cherche (fleche allumee, ou rien a montrer)
wSignalActif:     ds 1          ; 1 = la fleche est a l'ecran
wSignalX:         ds 1          ; X d'objet de la fleche
wSignalY:         ds 1          ; Y d'objet de la fleche (au repos : le rebond la leve de 0 a 3 pixels)
wSignalMeilleur:  ds 1          ; travail du choix : la plus courte distance trouvee ($FF = aucune)
wSignalPlace:     ds 1          ; travail du choix : le numero de la chose en cours
wSignalReste:     ds 1          ; travail du choix : combien de personnages restent
wSignalFaitEcran: ds 1          ; l'ecran pour lequel wSignalFaitPerso est valable
wSignalFaitPerso: ds PRESENTS_MAX   ; un octet par place de wPresents : 1 = a servi dans cet ecran
wSignalDecl:      ds NB_ECRANS_TABLE ; un octet par ecran : le bit n = le declencheur n a servi

EXPORT wSignalCompteur, wSignalActif, wSignalX, wSignalY, wSignalFaitEcran, wSignalFaitPerso, wSignalDecl

; ------------------------------------------------------------
;  En banque 0 : ce qui tourne a chaque image. Aucun appel lointain par image.
; ------------------------------------------------------------
SECTION "Signal", ROM0

EXPORT SignalImage

; SignalImage : voir le CONTRAT. Entree : aucune. Sortie : ret. Modifie tout.
SignalImage:
    ldh a, [hEtat]
    and a                       ; ETAT_EXPLORATION = 0
    jr nz, SignalRepos
    ldh a, [hTouches]
    and a
    jr nz, SignalRepos          ; une touche tenue : on fait quelque chose
    ld a, [wSignalActif]
    and a
    jr nz, SignalDessiner
    ld hl, wSignalCompteur
    ld a, [hli]
    ld h, [hl]
    ld l, a                     ; HL = images qui restent
    or h
    ret z                       ; 0 : deja cherche, rien a montrer
    dec hl
    ld a, l
    ld [wSignalCompteur], a
    ld a, h
    ld [wSignalCompteur + 1], a
    or l
    ret nz
    ; le delai vient d'etre atteint : on cherche la chose la plus proche (une seule fois)
    call LireCopierListe        ; la liste des declencheurs de l'ecran (lecture.asm, banque de l'ecran puis retour)
    jp SignalChoisir            ; entree_lointaine plus bas : choisit, et allume wSignalActif s'il y a quelque chose

; Remet le compte a DELAI_SIGNAL et eteint la fleche. Appelee a chaque image hors exploration ou touche tenue.
SignalRepos:
    xor a
    ld [wSignalActif], a
    ld a, LOW(DELAI_SIGNAL)
    ld [wSignalCompteur], a
    ld a, HIGH(DELAI_SIGNAL)
    ld [wSignalCompteur + 1], a
    ret

; Ecrit la fleche a la premiere place libre de la table fantome (apres tous les personnages), avec son rebond :
; 0 a 3 pixels vers le haut, en triangle, sur 32 images (un peu plus d'une demi-seconde), lu sur wTempsImages (0 a 59).
SignalDessiner:
    ld hl, wOAM + 16
.cherche
    ld a, [hl]
    and a
    jr z, .libre                ; Y = 0 : place vide
    ld a, l
    add 4
    ld l, a
    cp LOW(wOAMFin)             ; wOAM est pose sur une page (variables.inc)
    jr nz, .cherche
    ret                         ; plus de place : pas de fleche (jamais un personnage de moins)
.libre
    ld a, [wTempsImages]
    srl a
    srl a
    and 7                       ; 0 a 7, une montee et une descente
    cp 4
    jr c, .rebond
    cpl
    and 3                       ; 4 a 7 -> 3 a 0
.rebond
    ld c, a
    ld a, [wSignalY]
    sub c
    ld [hli], a                 ; Y
    ld a, [wSignalX]
    ld [hli], a                 ; X
    ld a, SIGNAL_TUILE
    ld [hli], a
    ld a, SIGNAL_ATTRIBUT
    ld [hl], a
    ret

entree_lointaine SignalChoisir
entree_lointaine SignalServi
entree_lointaine SignalInit

; ------------------------------------------------------------
;  En banque BANQUE_HEROS : le choix de la cible, et la marque « a servi »
; ------------------------------------------------------------
SECTION "Signal_moteur", ROMX, BANK[BANQUE_HEROS]

; SignalInit_corps (T97) : une fois au demarrage (demarrage.asm). La memoire de travail n'est PAS videe : PyBoy la met a
; zero, une vraie console et mGBA non. wSignalDecl (« remis a zero a l'extinction de la console ») ne l'etait nulle part :
; des declencheurs paraissaient deja servis. Mesure : TIMSTAR_WRAM=FF, test_signal. Modifie tout.
SignalInit_corps:
    xor a
    ld [wSignalActif], a
    ld [wSignalCompteur], a
    ld [wSignalCompteur + 1], a ; (SignalRepos remet le delai des la premiere image hors exploration)
    ld [wSignalX], a
    ld [wSignalY], a
    ld [wSignalFaitEcran], a
    ld hl, wSignalFaitPerso
    ld b, PRESENTS_MAX
.perso
    ld [hli], a
    dec b
    jr nz, .perso
    ld hl, wSignalDecl
    ld b, NB_ECRANS_TABLE
.decl
    ld [hli], a
    dec b
    jr nz, .decl
    jp VieInit_corps

; SignalChoisir_corps : la chose jouable la plus proche du heros, qui n'a pas deja servi. Entree : wLireListe = la liste des
; declencheurs de l'ecran (LireCopierListe). Sortie : wSignalActif = 1, wSignalX et wSignalY posees, s'il y a une chose ;
; sinon rien ne change. Modifie tout.
SignalChoisir_corps:
    ld a, [wHerosJoue]
    cp HEROS_ROUXY
    ret z                       ; Rouxy ne parle pas
    call SignalSynchro
    ld a, $FF
    ld [wSignalMeilleur], a
    ; --- les personnages qui ont un script
    ld a, [wNbPresents]
    and a
    jr z, .declencheurs
    ld [wSignalReste], a
    xor a
    ld [wSignalPlace], a
    ld hl, wPresents
.perso
    push hl                     ; le debut de l'entree : code, colonne, ligne, regard, script (2 octets)
    inc hl
    ld a, [hli]
    ld b, a                     ; colonne
    ld a, [hli]
    ld c, a                     ; ligne
    inc hl                      ; le regard
    ld a, [hli]
    or [hl]
    jr z, .persoSuivant         ; pas de script : il ne repond pas
    ld a, [wSignalPlace]
    ld e, a
    ld d, 0
    ld hl, wSignalFaitPerso
    add hl, de
    ld a, [hl]
    and a
    jr nz, .persoSuivant        ; il a deja servi
    ld a, c
    add a
    add a
    add a
    add 8
    ld c, a                     ; centre Y = ligne x 8 + 8 (un personnage fait 16 pixels)
    ld e, a                     ; la fleche : Y d'objet = le haut de sa tete, un peu au-dessus
    ld a, b
    add a
    add a
    add a
    add 8
    ld b, a                     ; centre X
    add 4
    ld d, a                     ; X d'objet de la fleche : centre - 4 + 8
    call SignalEssai
.persoSuivant
    pop hl
    ld de, PRESENT_TAILLE
    add hl, de
    ld a, [wSignalPlace]
    inc a
    ld [wSignalPlace], a
    ld a, [wSignalReste]
    dec a
    ld [wSignalReste], a
    jr nz, .perso
.declencheurs
    xor a
    ld [wSignalPlace], a
    ld hl, wLireListe
.decl
    ld a, [wSignalPlace]
    cp SIGNAL_DECL_MAX
    jr nc, .fin                 ; la copie n'a que SIGNAL_DECL_MAX entrees (pas de FIN au-dela)
    ld a, [hl]
    cp FIN
    jr z, .fin
    push hl                     ; le debut de l'entree : colonne, ligne, largeur, hauteur, mode, drapeau, script (2 octets)
    ld de, 4
    add hl, de
    ld a, [hli]
    cp AVEC_A
    jr nz, .declSuivant
    ld a, [hli]
    cp DR_AUCUN
    jr nz, .declSuivant         ; un drapeau : EssayerLire ne le lit pas (PROVISOIRE), donc rien a montrer
    ld a, [hli]
    or [hl]
    jr z, .declSuivant          ; pas de script
    call SignalDeclServi
    jr nz, .declSuivant         ; il a deja servi
    pop hl
    push hl
    ld a, [hli]
    add a
    add a
    add a
    ld b, a                     ; colonne x 8
    ld a, [hli]
    add a
    add a
    add a
    ld c, a                     ; ligne x 8
    add 8
    ld e, a                     ; la fleche : Y d'objet = le haut de la zone, un peu au-dessus
    ld a, [hli]
    add a
    add a                       ; largeur x 4
    add b
    ld b, a                     ; centre X
    add 4
    ld d, a                     ; X d'objet de la fleche
    ld a, [hl]
    add a
    add a                       ; hauteur x 4
    add c
    ld c, a                     ; centre Y
    call SignalEssai
.declSuivant
    pop hl
    ld de, DECLENCHEUR_TAILLE
    add hl, de
    ld a, [wSignalPlace]
    inc a
    ld [wSignalPlace], a
    jr .decl
.fin
    ld a, [wSignalMeilleur]
    inc a
    ret z                       ; $FF : rien a montrer
    ld a, 1
    ld [wSignalActif], a
    ret

; SignalEssai : B, C = le centre de la chose (pixels), D, E = X et Y d'objet de la fleche. Si elle est plus proche du heros
; que la meilleure trouvee jusqu'ici, la garde. Distance = (|ecart X| + |ecart Y|) / 2 : au plus 152, tient dans un octet.
; A egalite, la premiere trouvee reste. Modifie A, E, HL.
SignalEssai:
    ldh a, [hJoueurX]
    add 8                       ; le centre du heros
    sub b
    jr nc, .dx
    cpl
    inc a
.dx
    srl a
    ld l, a
    ldh a, [hJoueurY]
    add 8
    sub c
    jr nc, .dy
    cpl
    inc a
.dy
    srl a
    add l
    ld hl, wSignalMeilleur
    cp [hl]
    ret nc
    ld [hl], a
    ld a, d
    ld [wSignalX], a
    ld a, e
    cp SIGNAL_Y_MIN
    jr nc, .garde
    ld a, SIGNAL_Y_MIN
.garde
    ld [wSignalY], a
    ret

; SignalSynchro : les marques des personnages ne valent que pour l'ecran ou elles ont ete posees. Les efface au premier
; appel dans un autre ecran. Modifie AF, B, HL.
SignalSynchro:
    ld a, [wEcranNum]
    ld hl, wSignalFaitEcran
    cp [hl]
    ret z
    ld [hl], a
    ld hl, wSignalFaitPerso
    ld b, PRESENTS_MAX
    xor a
.vide
    ld [hli], a
    dec b
    jr nz, .vide
    ret

; SignalDeclServi : le declencheur numero [wSignalPlace] de l'ecran courant a-t-il servi ?
; Sortie : Z = non, NZ = oui. Modifie AF, B, DE, HL.
SignalDeclServi:
    ld a, [wEcranNum]
    cp NB_ECRANS_TABLE
    jr nc, .non                 ; un ecran hors table : on ne sait pas le noter
    ld e, a
    ld d, 0
    ld hl, wSignalDecl
    add hl, de
    ld a, [wSignalPlace]
    ld b, a
    ld a, [hl]
    inc b
.decale
    dec b
    jr z, .teste
    srl a
    jr .decale
.teste
    and 1
    ret
.non
    xor a                       ; Z
    ret

; SignalServi_corps : A = qui vient de servir (0 a PRESENTS_MAX - 1 : une place de wPresents ; SIGNAL_DECL + n : le
; declencheur n). Appelee quand un script demarre sur une chose (script.asm, lecture.asm). Ne change AUCUN registre.
SignalServi_corps:
    push af
    push bc
    push de
    push hl
    ld c, a
    call SignalSynchro
    ld a, c
    cp SIGNAL_DECL
    jr nc, .decl
    cp PRESENTS_MAX
    jr nc, .sortie              ; un numero qui n'existe pas : on ne note rien
    ld e, a
    ld d, 0
    ld hl, wSignalFaitPerso
    add hl, de
    ld [hl], 1
    jr .sortie
.decl
    sub SIGNAL_DECL
    cp SIGNAL_DECL_MAX
    jr nc, .sortie
    ld b, a
    ld a, [wEcranNum]
    cp NB_ECRANS_TABLE
    jr nc, .sortie
    ld e, a
    ld d, 0
    ld hl, wSignalDecl
    add hl, de
    ld a, 1
    inc b
.monte
    dec b
    jr z, .pose
    add a
    jr .monte
.pose
    or [hl]
    ld [hl], a
.sortie
    pop hl
    pop de
    pop bc
    pop af
    ret

INCLUDE "vie.asm"
