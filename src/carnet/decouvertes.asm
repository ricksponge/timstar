; AVENTURE: eleve
; ============================================================
;  Carnet, page 1 sur 4 : PROGRESSION (ticket T102, decision de l'auteur du 26 novembre 2026).
;  Le fichier garde son nom (decouvertes.asm : main.asm est gele) ; c'est l'ancienne page Decouvertes (CARNET3) SANS la liste de phrases :
;  il ne reste que ce que la maquette validee montrait en haut de page (docs/archive/maquettes/2026-11-26-carnet-3-pages-decouvertes.md).
;
;  CONTRAT DE L'ECRAN
;    - Entree : CarnetDecouvertes (ROM0) par la charpente (CarnetComposer), apres CarnetFond et CarnetReperes. Le corps est en
;      banque BANQUE_CARNET (DecComposer). Aucune touche : la page pointe sur CarnetPasDeTouches (carnet.asm).
;    - Ce qu'on voit : rangee 0 le titre « Progression » ; rangee 1 « n sur 51 » (n = les points lus, 51 = LU_NB) ; rangee 2 « choses
;      apprises » ; rangee 3 la barre ; rangee 4 le repere « l'etoile » avec le triangle sous la case des 70 % (carnet/barre.asm).
;      Le reste de la page est blanc. Le mot « mission » n'est jamais ecrit ; aucun mot de reussite ni d'echec.
;    - Touches : aucune (B, Start, gauche, droite sont a la charpente ; haut, bas et A ne font rien).
;    - Ce qu'elle laisse derriere elle : wBarreFaites, wBarreTotal, wBarrePixels (barre.asm). Rien de sauvegarde, aucune variable a elle.
;
;  CE QUI EST COMPTE : voir barre.asm (BarreCompter) et episode.asm (LU_NB, LU_SEUIL, FIN_POURCENT). Le meme compte decide de la fin du jeu.
;  Le corps vit en banque BANQUE_CARNET ; la banque 0 n'a que l'entree. La page « Le but du jeu » (but.asm) est incluse en bas de ce fichier.
; ============================================================

SECTION "CarnetPage1_banque0", ROM0

EXPORT CarnetDecouvertes

; CarnetDecouvertes : la page. Entree : le tampon vient d'etre rempli par CarnetFond et CarnetReperes. Modifie tout ; n'ecrit que
; dans wCarnetImage.
CarnetDecouvertes:
    ld a, BANQUE_CARNET
    ld hl, DecComposer
    jp AppelLointain

; ============================================================
;  Le corps, en banque BANQUE_CARNET (21)
; ============================================================
SECTION "CarnetPage1_corps", ROMX, BANK[BANQUE_CARNET]

DecTxtTitre:    db " Progression ", 0
DecTxtMaisons:  db "Maisons", 0
DecTxtCollege:  db "Collège", 0
DecTxtVillage:  db "Village", 0
DecTxtBonus:    db "Coups de main :", 0
DecTxtCle:      db "Clé12  Garage", 0
DecTxtNougat:   db "Nougat Myriam", 0
DecTxtTarot:    db "Tarot  Papi", 0
DecTxtBrigade:  db "Affiche Brig.", 0
DecTxtFait:     db SYMBOLE_PICT_ETOILE, 0
DecTxtEnCours:  db SYMBOLE_CHOIX, 0
DecTxtAFaire:   db SYMBOLE_PICT_CASE, 0

; DecComposer : toute la page dans wCarnetImage. Modifie tout.
DecComposer:
    call BarreVersTresor            ; le compte des points lus, la barre, le repere (rangees 1 a 4)
    CTEXTE DecTxtTitre, 1, 0

    ; --- Radar par quartier (rangees 6 a 8) : pour aiguiller Timothee vers les indices restants ---
    ; Maisons : A01..A10 (10)
    CTEXTE DecTxtMaisons, 2, 6
    ld d, 0
    ld c, DR_LU_A01
    ld e, 10
    call DecCompterPlage
    ld a, d
    ld e, 10
    ld c, 6
    call DecEcrireRatio

    ; College : B01..B13 (13) + D01..D13 (13) = 26
    CTEXTE DecTxtCollege, 2, 7
    ld d, 0
    ld c, DR_LU_B01
    ld e, 13
    call DecCompterPlage
    ld c, DR_LU_D01
    ld e, 13
    call DecCompterPlage
    ld a, d
    ld e, 26
    ld c, 7
    call DecEcrireRatio

    ; Village & famille : C01..C12 (12) + C13..C15 (3) = 15
    CTEXTE DecTxtVillage, 2, 8
    ld d, 0
    ld c, DR_LU_C01
    ld e, 12
    call DecCompterPlage
    ld c, DR_LU_C13
    ld e, 3
    call DecCompterPlage
    ld a, d
    ld e, 15
    ld c, 8
    call DecEcrireRatio

    ; --- 4 Coups de main bonus (rangees 10 a 14) : case = a faire, fleche = en cours, etoile = fait ! ---
    CTEXTE DecTxtBonus, 2, 10

    ld a, DR_BONUS_QUETES_DETAIL0
    ld b, DR_BONUS_QUETES_VU_ELEVE
    ld c, 11
    call DecAfficherQuete
    CTEXTE DecTxtCle, 4, 11

    ld a, DR_BONUS_QUETES_DETAIL2
    ld b, DR_BONUS_QUETES_DETAIL1
    ld c, 12
    call DecAfficherQuete
    CTEXTE DecTxtNougat, 4, 12

    ld a, DR_BONUS_CARTE_RENDUE
    ld b, DR_BONUS_QUETES_DETAIL3
    ld c, 13
    call DecAfficherQuete
    CTEXTE DecTxtTarot, 4, 13

    ld a, DR_PANNEAU_RENDU
    ld b, DR_PANNEAU_PRIS
    ld c, 14
    call DecAfficherQuete
    CTEXTE DecTxtBrigade, 4, 14
    ret

; DecCompterPlage : C = 1er drapeau, E = nombre -> ajoute dans D les drapeaux leves.
DecCompterPlage:
    ld a, c
    push bc
    call TesterOctet
    pop bc
    jr z, .non
    inc d
.non
    inc c
    dec e
    jr nz, DecCompterPlage
    ret

; DecEcrireRatio : A = fait, E = total, C = rangee -> ecrit "nn/tt" en colonne 12.
DecEcrireRatio:
    push de
    push bc
    ld hl, wBarreTexte
    call BarreNombre                ; ecrit A dans (HL++)
    ld a, CHARVAL("/")
    ld [hli], a
    pop bc
    pop de
    push bc
    ld a, e
    call BarreNombre                ; ecrit E dans (HL++)
    xor a
    ld [hl], a
    pop bc
    ld hl, wBarreTexte
    ld b, 12
    jp CarnetTexte

; DecAfficherQuete : A = drapeau fait, B = drapeau en cours, C = rangee -> ecrit icone en col 2.
DecAfficherQuete:
    push bc
    call TesterOctet
    pop bc
    jr nz, .estFait
    push bc
    ld a, b
    call TesterOctet
    pop bc
    ld hl, DecTxtAFaire
    jr z, .ecrire
    ld hl, DecTxtEnCours
    jr .ecrire
.estFait
    ld hl, DecTxtFait
.ecrire
    ld b, 2
    jp CarnetTexte

INCLUDE "carnet/barre.asm"          ; la barre et le compteur (meme banque que la page)
INCLUDE "carnet/but.asm"            ; la page « Le but du jeu »
