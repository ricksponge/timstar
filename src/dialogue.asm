; ============================================================
;  La boite de dialogue (ticket T14)
;
;  La boite est dans la couche « fenetre » : 20 x 5 cases, carte $9C00,
;  posee en bas de l'ecran (WY = 104). Le decor n'est jamais touche.
;    rangee 0 : bord du haut (le nom de celui qui parle ira ici, T15)
;    rangees 1 a 3 : les 3 lignes de texte, colonnes 1 a 18 (18 caracteres)
;    rangee 4 : bord du bas (fleche « suite » en colonne 18, T15)
;    colonnes 0 et 19 : bords gauche et droit
;
;  Police : tuiles en memoire video BANQUE 1, des $8000. Le numero de la
;  tuile d'un caractere EST l'octet qui le represente dans les textes
;  (table : donnees/interface/police.txt). Octets $A0-$FF de la banque 1 libres.
;  Les cases de la boite ont l'attribut ATTR_BOITE : palette de decor 7
;  (interface), tuile prise en banque video 1.
;
;  Regle de l'ecran : rien n'ecrit dans la memoire video hors du demarrage
;  (ecran eteint). Tout passe par DemanderCase (file d'ecritures). La
;  fenetre est allumee/eteinte par la fin d'image (interruptions.asm) d'apres hBoite.
;
;  Ces routines peuvent ATTENDRE quelques images (halt) quand la file est
;  pleine ou pour finir de dessiner la boite : elles sont faites pour la
;  boucle du jeu, jamais pour l'interruption.
; ============================================================

DEF BOITE_LIGNE0  EQU 32    ; DemanderCase : ligne 32 + n = rangee n de la carte $9C00
DEF BOITE_COL_MAX EQU 19    ; derniere colonne (bord droit)
DEF ATTR_BOITE    EQU %00001111   ; palette 7 + tuiles de la banque video 1
DEF TUILE_ESPACE  EQU $20

; Y des objets (table fantome) : au-dessus de cette valeur, l'objet touche la boite
; (haut de l'objet = Y - 16, bas = Y - 9 ; la boite commence a l'ecran en 104)
DEF OBJ_Y_SOUS_BOITE EQU BOITE_WY + 9      ; 113
DEF OBJ_Y_CACHE      EQU 96                ; decalage qui envoie l'objet sous le bas de l'ecran

SECTION "VariablesDialogue", HRAM
hBoite: ds 1    ; 1 = boite ouverte (fenetre allumee), 0 = fermee

SECTION "Dialogue", ROM0

; Exportees : T15 s'en sert, et le test les appelle par leur nom (fichier de symboles).
EXPORT InitDialogue, EcrireCaseBoite, OuvrirBoite, FermerBoite, CacherSousBoite
EXPORT AfficherLigne, DemoDialogue, Tuiles_Police, Tuiles_PoliceFin

; ------------------------------------------------------------
; InitDialogue : au demarrage, ECRAN ETEINT. Charge la police et le cadre
; en banque video 1 ; boite fermee.   Modifie AF, BC, DE, HL.
; ------------------------------------------------------------
InitDialogue:
    xor a
    ldh [hBoite], a
    ld a, 1
    ldh [rVBK], a
    ld hl, Tuiles_Police
    ld de, $8000
    ld bc, Tuiles_PoliceFin - Tuiles_Police
    call Copier
    xor a
    ldh [rVBK], a
    ret

; ------------------------------------------------------------
; EcrireCaseBoite : met une tuile dans une case de la boite (via la file).
;   Entree : b = colonne (0-19), c = rangee (0-4), d = tuile (= octet du texte)
;   Sortie : BC, DE, HL rendus intacts. Modifie AF.
;   Si la file est pleine, attend la fin d'image et recommence.
; ------------------------------------------------------------
EcrireCaseBoite:
    push bc
    push de
    push hl                 ; DemanderCase abime HL
    ld a, c
    add BOITE_LIGNE0
    ld c, a
    ld e, ATTR_BOITE
.essai
    call DemanderCase
    jr nc, .fait
    halt                    ; file pleine : la fin d'image en vide 32
    nop
    jr .essai
.fait
    pop hl
    pop de
    pop bc
    ret

; ------------------------------------------------------------
; OuvrirBoite : dessine le cadre et un interieur blanc dans la fenetre, puis
; l'allume. Les personnages sous la boite sont caches. Ne fait rien si elle
; est deja ouverte. Dure 4 a 5 images (100 cases a dessiner, 32 par image) :
; le jeu attend pendant ce temps.   Modifie AF, BC, DE, HL.
; ------------------------------------------------------------
OuvrirBoite:
    ldh a, [hBoite]
    and a
    ret nz
    ld hl, RangeesBoite     ; 3 modeles : haut, milieu, bas (gauche, corps, droite)
    ld c, 0                 ; rangee
.rangee
    ld a, c                 ; modele = 0 pour la rangee 0, 1 pour 1-3, 2 pour la 4
    and a
    jr z, .modele
    ld hl, RangeesBoite + 3
    cp 4
    jr nz, .modele
    ld hl, RangeesBoite + 6
    jr .modele
.modele
    ld b, 0                 ; colonne
    ld d, [hl]              ; bord gauche
    call EcrireCaseBoite
    inc b
    inc hl
    ld d, [hl]              ; corps : 18 fois
.corps
    call EcrireCaseBoite
    inc b
    ld a, b
    cp BOITE_COL_MAX
    jr c, .corps
    inc hl
    ld d, [hl]              ; bord droit (b = 19)
    call EcrireCaseBoite
    inc c
    ld a, c
    cp 5
    jr nz, .rangee
    ; attendre que toute la file soit passee a l'ecran avant d'allumer
.vider
    ldh a, [hFileLec]
    ld b, a
    ldh a, [hFileEcr]
    cp b
    jr z, .pret
    halt
    nop
    jr .vider
.pret
    ld a, 1
    ldh [hBoite], a         ; la fin d'image allume la fenetre
    jr CacherSousBoite

; gauche, corps, droite de chaque modele de rangee
RangeesBoite:
    db TUILE_CADRE_HG, TUILE_CADRE_H, TUILE_CADRE_HD
    db TUILE_CADRE_G,  TUILE_ESPACE,  TUILE_CADRE_D
    db TUILE_CADRE_BG, TUILE_CADRE_B, TUILE_CADRE_BD

; ------------------------------------------------------------
; FermerBoite : eteint la fenetre (a la prochaine fin d'image) et rend les
; personnages caches. Ne fait rien si elle est deja fermee. Modifie AF, BC, HL.
; ------------------------------------------------------------
FermerBoite:
    ldh a, [hBoite]
    and a
    ret z
    xor a
    ldh [hBoite], a
    ld hl, wOAM
    ld b, 40
.objet
    ld a, [hl]
    cp OBJ_Y_SOUS_BOITE + OBJ_Y_CACHE   ; Y >= 209 : objet cache par nous
    jr c, .suivant
    sub OBJ_Y_CACHE
    ld [hl], a
.suivant
    ld a, l
    add 4
    ld l, a
    dec b
    jr nz, .objet
    ret

; ------------------------------------------------------------
; CacherSousBoite : appelee a CHAQUE image par la boucle, apres le calcul des
; personnages. Si la boite est ouverte, tout objet dont le bas touche la boite
; (Y de 113 a 159) est envoye sous l'ecran (Y + 96) ; FermerBoite le remet.
; Sans effet (retour immediat) quand la boite est fermee.  Modifie AF, B, HL.
; ------------------------------------------------------------
CacherSousBoite:
    ldh a, [hBoite]
    and a
    ret z
    ld hl, wOAM
    ld b, 40
.objet
    ld a, [hl]
    cp OBJ_Y_SOUS_BOITE
    jr c, .suivant
    cp 160
    jr nc, .suivant         ; deja hors de l'ecran
    add OBJ_Y_CACHE
    ld [hl], a
.suivant
    ld a, l
    add 4
    ld l, a
    dec b
    jr nz, .objet
    ret

; ------------------------------------------------------------
; AfficherLigne : ecrit une ligne de texte DEJA ENCODE dans la boite.
;   Entree : hl = texte (octets de la police, termine par TXT_FIN = $00),
;            b = ligne 0 a 2
;   Au plus 18 octets sont affiches (le reste est ignore) ; si le texte est
;   plus court, la fin de la ligne est effacee (espaces). Les octets sont
;   affiches tels quels : les codes de controle sont l'affaire de T15.
;   Sortie : hl derriere les octets lus. Modifie AF, BC, DE, HL.
;   La boite doit etre ouverte (sinon on dessine, sans la voir).
; ------------------------------------------------------------
AfficherLigne:
    ld a, b
    inc a
    ld c, a                 ; rangee de la boite = ligne + 1
    ld b, 1                 ; colonne de depart
.lettre
    ld a, [hl]
    and a
    jr z, .bourrage
    inc hl
    ld d, a
    call EcrireCaseBoite
    inc b
    ld a, b
    cp BOITE_COL_MAX
    jr c, .lettre
    ret                     ; 18 caracteres ecrits
.bourrage
    ld d, TUILE_ESPACE
.vide
    ld a, b
    cp BOITE_COL_MAX
    ret nc
    call EcrireCaseBoite
    inc b
    jr .vide

; ------------------------------------------------------------
; DemoDialogue : MISE AU POINT. Ouvre la boite et y ecrit une phrase d'essai
; de 3 lignes de 18 caracteres avec accents. Jamais appelee par le jeu : seul
; le test l'appelle. T15 la remplacera. Modifie tout.
; ------------------------------------------------------------
DemoDialogue:
    call OuvrirBoite
    ld hl, DemoLigne0
    ld b, 0
    call AfficherLigne
    ld hl, DemoLigne1
    ld b, 1
    call AfficherLigne
    ld hl, DemoLigne2
    ld b, 2
    jp AfficherLigne

DemoLigne0: db "Où êtes-vous allé?", TXT_FIN
DemoLigne1: db "Le garçon est là !", TXT_FIN
DemoLigne2: db "C'était près d'ici", TXT_FIN
