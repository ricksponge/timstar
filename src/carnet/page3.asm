; ============================================================
;  Carnet, page 3 Carte (la ville, le lieu du personnage, le « ! ») (ticket T41)
;  Chantier K (carnet). Charpente posee par T39 : la page est branchee dans TablePagesCarnet et TablePagesTouches
;  (carnet.asm). Ses etiquettes sont dans l'EXPORT ci-dessous ; ses variables dans une SECTION a elle ; ses sections
;  ROM s'appellent CarnetPage3_xxx (tools/budget.py les reconnait ainsi).
;
;  CONTRAT DE LA PAGE
;    - Entree : CarnetPage3 par la charpente (apres CarnetFond et CarnetReperes). Elle ecrit seulement dans
;      wCarnetImage : son titre (rangee 0), la carte, la legende (rangees 15 et 16).
;    - Ce qu'elle montre (les donnees sont dans page3_donnees.inc ; pour un lieu de plus : une ligne la-bas) :
;        * un LIEU (une case + son nom) seulement s'il est DECOUVERT (SVC_LIEUX, voyage.asm) et que le heros joue le
;          voit (masque par heros) ; un TRAIT (une route) seulement si ses deux lieux le sont ;
;        * le lieu OU SE TIENT le heros CLIGNOTE (le dessin « ici » plein, puis le dessin « lieu » creux, toutes les
;          CARTE_CLIGNOTE images). Dans un interieur, c'est le lieu de la porte qui clignote (CarteTableDedans) ;
;        * le « ! » a gauche du lieu ou l'on lance l'EPISODE SUIVANT (le premier rang pas encore termine, d'apres
;          wEpisodesTermines), si aucun episode n'est en cours et que ce lieu est decouvert ;
;        * aucun lieu connu : un petit texte. Sinon, la legende : « ici », « ! Episode », « A Voyager ».
;    - Elle note l'ecran ou l'on se tient comme decouvert (VoyageNoterLieu) a chaque composition : le point clignotant
;      existe donc toujours, meme sur un jeu qui vient de commencer. L'arrivee dans un ecran est notee par ChargerEcran.
;    - Touches : CarnetPage3Touches, appelee a chaque image par le carnet (TablePagesTouches). A = ferme le carnet puis
;      ouvre le voyage rapide (VoyageOuvrir, voyage.asm) : retour a l'exploration, soit en voyage, soit tel qu'avant
;      si on annule. Les autres touches sont a la charpente (retenue 0). Le clignotement passe par le meme appel :
;      il ne change qu'UNE case de la fenetre (EcrireCaseBoite), il ne recompose pas la page.
;    - Ce qu'elle laisse derriere elle : des bits dans SVC_LIEUX (l'ecran courant) ; le carnet ferme si A.
;
;  Le corps de la page vit en banque BANQUE_CARNET ; la banque 0 n'a que les deux entrees.
; ============================================================

DEF CARTE_CLIGNOTE  EQU 20      ; images entre deux changements du point « ici »
DEF CARTE_COL_LEGENDE EQU 1
DEF CARTE_RANGEE_LEGENDE EQU CARNET_ROWS - 3     ; 15
DEF CARTE_RANGEE_VOYAGE  EQU CARNET_ROWS - 2     ; 16

SECTION "CarnetPage3_vars", WRAM0
wCarteMasque:    ds 1       ; le bit du heros joue (1 << HEROS_...)
wCarteEcranIci:  ds 1       ; l'ecran ou se tient le heros, ou son lieu dehors s'il est dans un interieur
wCarteIci:       ds 1       ; 1 = un lieu clignote (le heros est sur la carte)
wCarteCol:       ds 1       ; la case du lieu qui clignote
wCarteRangee:    ds 1
wCarteEtat:      ds 1       ; 1 = le dessin « ici » est affiche, 0 = le dessin « lieu »
wCarteTick:      ds 1       ; images depuis le dernier changement
wCarteNb:        ds 1       ; lieux dessines
wCarteBang:      ds 1       ; 1 = le « ! » est dessine

SECTION "CarnetPage3_banque0", ROM0

EXPORT CarnetPage3, CarnetPage3Touches, CarteComposer, CarteClignoter
EXPORT CarteTableLieux, CarteTableTraits, CarteTableDedans, CarteTableLancements
EXPORT wCarteMasque, wCarteEcranIci, wCarteIci, wCarteCol, wCarteRangee, wCarteEtat, wCarteTick, wCarteNb, wCarteBang

; CarnetPage3 : la page « Carte ».
;   Entree : le tampon wCarnetImage vient d'etre rempli par CarnetFond et CarnetReperes ; wCarnetPage = CARNET_PAGE_CARTE.
;   Sortie : retour avec ret ; modifie tout ; ecrit seulement dans wCarnetImage (jamais en memoire video).
CarnetPage3:
    ld a, BANQUE_CARNET
    ld hl, CarteComposer
    jp AppelLointain

; CarnetPage3Touches : appelee a chaque image par le carnet quand la page 3 est affichee (CarnetTouchesPage).
;   Sortie : retenue 0 toujours (aucune touche n'oblige a recomposer : le carnet garde B, Start, gauche et droite).
;   A : ferme le carnet et ouvre le voyage rapide. Modifie tout.
CarnetPage3Touches:
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_A, a
    jr nz, .voyager
    ld a, BANQUE_CARNET
    ld hl, CarteClignoter
    call AppelLointain
    and a                       ; retenue 0
    ret
.voyager
    call FermerCarnet           ; hCarnet = 0 et ETAT_EXPLORATION : VoyageOuvrir l'exige
    call VoyageOuvrir           ; (elle tient la main jusqu'au depart ou a B ; la fenetre s'eteint pendant son fondu)
    xor a
    ldh [hTouchesNouvelles], a  ; le carnet, juste apres, ne doit revoir ni le A ni le B du voyage
    ret                         ; (retenue 0 : xor a)

TxtTitrePage3:  db " Carte ", 0

; ============================================================
;  Le corps, dans la banque du chantier
; ============================================================
SECTION "CarnetPage3_corps", ROMX, BANK[BANQUE_CARNET]

INCLUDE "carnet/page3_donnees.inc"

; CarteClignoter : un tour d'image. Compte ; tous les CARTE_CLIGNOTE tours, change le dessin du lieu ou se tient le heros.
; Modifie AF, BC, DE, HL.
CarteClignoter:
    ld a, [wCarteIci]
    and a
    ret z                       ; le heros n'est pas sur la carte
    ld hl, wCarteTick
    inc [hl]
    ld a, [hl]
    cp CARTE_CLIGNOTE
    ret c
    xor a
    ld [hl], a
    ld a, [wCarteEtat]
    xor 1
    ld [wCarteEtat], a
    ld d, TUILE_CARTE_LIEU
    jr z, .ecrire
    ld d, SYMBOLE_CARTE_ICI
.ecrire
    ld a, [wCarteCol]
    ld b, a
    ld a, [wCarteRangee]
    ld c, a
    jp EcrireCaseBoite          ; la case de la fenetre (la file passe 32 cases par image : on ne la remplit pas)

; CarteCase : B = colonne, C = rangee -> HL = la case de wCarnetImage. Rend BC et DE. Modifie AF.
CarteCase:
    push de
    ld hl, wCarnetImage
    ld e, b
    ld d, 0
    add hl, de
    ld de, CARNET_COLS
    ld a, c
.rangee
    and a
    jr z, .fin
    add hl, de
    dec a
    jr .rangee
.fin
    pop de
    ret

; ------------------------------------------------------------
; CarteComposer : toute la page. Modifie tout.
; ------------------------------------------------------------
CarteComposer:
    ld a, [wEcranNum]
    call VoyageNoterLieu            ; l'ecran ou l'on se tient est connu (rien ne le note avant la premiere arrivee)
    CTEXTE TxtTitrePage3, 1, 0
    xor a
    ld [wCarteIci], a
    ld [wCarteNb], a
    ld [wCarteBang], a
    ld [wCarteTick], a
    inc a
    ld [wCarteEtat], a              ; on commence par le dessin « ici » (plein)
    ; le bit du heros joue
    ld a, [wHerosJoue]
    ld c, a
    ld a, 1
    inc c
.masque
    dec c
    jr z, .masquePret
    sla a
    jr .masque
.masquePret
    ld [wCarteMasque], a
    ; ou se tient le heros : l'ecran, ou le lieu dehors si c'est un interieur
    ld a, [wEcranNum]
    ld b, a
    ld hl, CarteTableDedans
.dedans
    ld a, [hli]
    cp CARTE_FIN
    jr z, .ici
    cp b
    ld a, [hli]
    jr nz, .dedans
    ld b, a
.ici
    ld a, b
    ld [wCarteEcranIci], a
    ; les routes d'abord, puis les lieux (ils les recouvrent au besoin), puis le « ! »
    ld hl, CarteTableTraits
.trait
    ld a, [hl]
    cp CARTE_FIN
    jr z, .lieux
    push hl
    call CarteDessinerTrait
    pop hl
    ld de, CT_TAILLE
    add hl, de
    jr .trait
.lieux
    ld hl, CarteTableLieux
.lieu
    ld a, [hl]
    cp CARTE_FIN
    jr z, .bang
    push hl
    call CarteDessinerLieu
    pop hl
    ld de, CL_TAILLE
    add hl, de
    jr .lieu
.bang
    call CarteDessinerBang
    ; le texte de la page
    ld a, [wCarteNb]
    and a
    jr nz, .legende
    CTEXTE TxtCarteVide1, 1, 7
    CTEXTE TxtCarteVide2, 1, 9
    ret
.legende
    ld a, SYMBOLE_CARTE_ICI
    ld [wCarnetImage + CARNET_COLS * CARTE_RANGEE_LEGENDE + CARTE_COL_LEGENDE], a
    CTEXTE TxtCarteIci, CARTE_COL_LEGENDE + 2, CARTE_RANGEE_LEGENDE
    ld a, [wCarteBang]
    and a
    jr z, .voyage
    CTEXTE TxtCarteBang, 9, CARTE_RANGEE_LEGENDE
.voyage
    CTEXTE TxtCarteVoyage, CARTE_COL_LEGENDE, CARTE_RANGEE_VOYAGE
    ret

; CarteVu : HL = une ligne d'une table dont l'octet 0 est un masque -> retenue 1 si le heros joue la voit.
; Rend HL. Modifie AF.
CarteVu:
    ld a, [wCarteMasque]
    and [hl]
    ret z                           ; retenue 0
    scf
    ret

; CarteDessinerTrait : HL = une ligne de CarteTableTraits. Dessine la route si le heros la voit et que ses deux lieux
; sont decouverts. Modifie tout.
CarteDessinerTrait:
    call CarteVu
    ret nc
    inc hl
    ld a, [hli]
    call VoyageLieuConnu
    ret nc
    ld a, [hli]
    call VoyageLieuConnu
    ret nc
    ld a, [hli]
    ld b, a                         ; colonne
    ld a, [hli]
    ld c, a                         ; rangee
    ld a, [hli]
    ld d, a                         ; le sens
    ld a, [hl]
    ld e, a                         ; la longueur
    call CarteCase                  ; (rend BC et DE)
    ld a, d
    and a
    ld a, TUILE_CARTE_TRAIT_H
    ld bc, 1
    jr z, .case
    ld a, TUILE_CARTE_TRAIT_V
    ld bc, CARNET_COLS
.case
    ld [hl], a
    add hl, bc
    dec e
    jr nz, .case
    ret

; CarteDessinerLieu : HL = une ligne de CarteTableLieux. Dessine la case et le nom si le heros la voit et qu'elle est
; decouverte ; si c'est le lieu du heros, la retient pour la faire clignoter. Modifie tout.
CarteDessinerLieu:
    call CarteVu
    ret nc
    inc hl
    ld a, [hl]
    call VoyageLieuConnu
    ret nc
    ld a, [wCarteNb]
    inc a
    ld [wCarteNb], a
    ld a, [hli]
    ld d, a                         ; l'ecran
    ld a, [hli]
    ld b, a
    ld a, [hli]
    ld c, a                         ; la case du lieu
    push hl                         ; (la suite de la ligne : colonne et rangee du nom, adresse du nom)
    ld a, [wCarteEcranIci]
    cp d
    ld a, TUILE_CARTE_LIEU
    jr nz, .tuile
    ld a, b
    ld [wCarteCol], a
    ld a, c
    ld [wCarteRangee], a
    ld a, 1
    ld [wCarteIci], a
    ld a, SYMBOLE_CARTE_ICI
.tuile
    push af
    call CarteCase
    pop af
    ld [hl], a
    pop hl
    ld a, [hli]
    ld b, a
    ld a, [hli]
    ld c, a
    ld a, [hli]
    ld e, a
    ld a, [hl]
    ld h, a
    ld l, e
    jp CarnetTexte                  ; b = colonne, c = rangee, hl = le nom

; CarteDessinerBang : le « ! » de l'episode suivant, a gauche de son lieu. Modifie tout.
CarteDessinerBang:
    ld a, [wEpisodeEnCours]
    cp EPISODE_AUCUN
    ret nz                          ; un episode est en cours : le suivant n'est pas encore a lancer
    ; le premier rang pas encore termine (bit 0 de l'octet 0 = rang 1)
    ld hl, wEpisodesTermines
    ld d, 1                         ; le rang cherche
    ld c, EPISODES_OCTETS
.octet
    ld a, [hli]
    ld e, 8
.bit
    rrca
    jr nc, .rang
    inc d
    dec e
    jr nz, .bit
    dec c
    jr nz, .octet
    ret                             ; tous les episodes sont finis
.rang
    ld a, [wHerosJoue]
    ld b, a
    ld hl, CarteTableLancements
.lancement
    ld a, [hli]
    cp CARTE_FIN
    ret z                           ; cet episode n'a pas de lieu de lancement connu
    cp b
    jr nz, .autre
    ld a, [hli]
    cp d
    jr nz, .autre2
    ld a, [hl]                      ; l'ecran de lancement
    jr .cherche
.autre
    inc hl
.autre2
    inc hl
    jr .lancement
.cherche
    ld d, a
    ld hl, CarteTableLieux
.lieu
    ld a, [hl]
    cp CARTE_FIN
    ret z                           ; ce lieu n'est pas sur la carte de ce heros
    call CarteVu
    jr nc, .suivant
    inc hl
    ld a, [hld]                     ; l'ecran de cette ligne (HL revient a la ligne)
    cp d
    jr nz, .suivant
    ld a, d
    call VoyageLieuConnu
    ret nc                          ; pas decouvert : le « ! » ne le trahit pas
    inc hl
    inc hl
    ld a, [hli]
    dec a                           ; une case a gauche du lieu
    ld b, a
    ld c, [hl]
    call CarteCase
    ld [hl], CHARVAL("!")
    ld a, 1
    ld [wCarteBang], a
    ret
.suivant
    ld bc, CL_TAILLE
    add hl, bc
    jr .lieu

TxtCarteVide1:  db "Aucun lieu connu.", 0
TxtCarteVide2:  db "Va te promener !", 0
TxtCarteIci:    db "Ici", 0
TxtCarteBang:   db "! Épisode", 0
TxtCarteVoyage: db SYMBOLE_BOUTON_A, " Voyager", 0
