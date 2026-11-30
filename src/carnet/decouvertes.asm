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

DecTxtTitre:   db " Progression ", 0
DecTxtBonus:   db "Coups de main :", 0
DecTxtCle:     db "Cle de 12", 0
DecTxtNougat:  db "Nougats", 0
DecTxtTarot:   db "Tarot de Papi", 0
DecTxtFait:    db SYMBOLE_PICT_ETOILE, 0
DecTxtAFaire:  db SYMBOLE_PICT_CASE, 0

; DecComposer : toute la page dans wCarnetImage. Modifie tout.
DecComposer:
    call BarreVersTresor            ; le compte des points lus, la barre, le repere (rangees 1 a 4)
    CTEXTE DecTxtTitre, 1, 0
    ; Tampons des 3 quetes bonus facultatives (rangees 7 a 11)
    CTEXTE DecTxtBonus, 2, 7
    ld a, DR_BONUS_QUETES_DETAIL0
    ld c, 9
    call DecAfficherTampon
    CTEXTE DecTxtCle, 4, 9
    ld a, DR_BONUS_QUETES_DETAIL2
    ld c, 10
    call DecAfficherTampon
    CTEXTE DecTxtNougat, 4, 10
    ld a, DR_BONUS_CARTE_RENDUE
    ld c, 11
    call DecAfficherTampon
    CTEXTE DecTxtTarot, 4, 11
    ret

; A = drapeau bonus, C = rangee -> dessine etoile (fait) ou case vide en colonne 2.
DecAfficherTampon:
    push bc
    call TesterOctet
    pop bc
    ld hl, DecTxtAFaire
    jr z, .ecrire
    ld hl, DecTxtFait
.ecrire
    ld b, 2
    jp CarnetTexte

INCLUDE "carnet/barre.asm"          ; la barre et le compteur (meme banque que la page)
INCLUDE "carnet/but.asm"            ; la page « Le but du jeu »
