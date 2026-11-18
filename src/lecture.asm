; ============================================================
;  Lire un panneau : la touche A devant une zone « declencheur ... mode=a » (ticket T69)
;
;  CONTRAT
;   - Entree : EssayerLire, appelee par EssayerParler (script.asm, UNE ligne) quand A est tape en exploration et que personne
;     n'est devant le heros. Elle ne fait rien si A n'est pas tape cette image.
;   - Ce qu'elle fait : elle sonde la case 6 pixels devant les pieds du heros (le meme point que TrouverParleur), cherche
;     dans la liste des declencheurs de l'ecran (wEcranDeclencheurs, dans la banque wEcranBanque ; les LIRE_MAX premiers octets
;     de la liste sont copies en memoire vive, donc 4 declencheurs au plus par ecran sont lus) le premier qui
;     est en mode AVEC_A, couvre cette case et n'a PAS de drapeau, puis lance son script SANS parleur
;     (`tourner QUI_PARLEUR` ne fait rien). Le bit 15 de l'adresse du script dit la banque (SUITE_DRAPEAU), comme pour un habitant.
;   - Sortie : retenue 1 = un script a demarre (le heros ne bouge pas cette image) ; retenue 0 = rien. Modifie tout.
;     La banque visible est la meme avant et apres.
;   - Ce qu'elle laisse derriere elle : rien, sauf ETAT_SCRIPT quand un script demarre.
;   - Touches : A seulement.
;   - Pas encore lus : les declencheurs EN_MARCHANT (en marchant dessus) et ceux qui portent un drapeau (drapeau=nom) :
;     leur sens n'est pas decide. PROVISOIRE : le ticket qui les voudra les ecrit ici.
; ============================================================

DEF LIRE_MAX EQU 4 * DECLENCHEUR_TAILLE + 1    ; 4 declencheurs et l'octet FIN

SECTION "VariablesLecture", WRAM0
wLireListe: ds LIRE_MAX

; --- en banque 0 : seulement la copie de la liste (la banque 0 est comptee au plus juste) ---
SECTION "Lecture", ROM0

EXPORT EssayerLire, LireCopierListe

EssayerLire:
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_A, a
    jr nz, .essai
    and a                       ; retenue 0 : A n'est pas tape
    ret
.essai
    call LireCopierListe
    jp LireCorpsEntree          ; la suite vit en banque BANQUE_SCRIPTS_SUITE (retenue rendue telle quelle)

; LireCopierListe : copie les LIRE_MAX premiers octets de la liste des declencheurs de l'ecran dans wLireListe.
; (T89 : SignalImage, signal.asm, s'en sert aussi.) La banque visible est la meme avant et apres. Modifie A, BC, DE, HL.
LireCopierListe:
    ldh a, [hBanque]
    push af
    ld a, [wEcranBanque]
    call ChangerBanque
    ld hl, wEcranDeclencheurs
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ld de, wLireListe
    ld bc, LIRE_MAX
    call Copier
    pop af
    jp ChangerBanque

entree_lointaine LireCorpsEntree

; --- en banque BANQUE_SCRIPTS_SUITE : sonder la case, chercher le declencheur, lancer son script ---
SECTION "ScriptsLecture", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

LireCorpsEntree_corps:
    ; B = x, C = y du point sonde, en pixels (comme TrouverParleur, script.asm)
    ldh a, [hJoueurX]
    ld b, a
    ldh a, [hJoueurY]
    ld c, a
    ldh a, [hDirection]
    and a                       ; DIR_BAS
    jr nz, .pasBas
    ld a, b
    add 8
    ld b, a
    ld a, c
    add 15 + SCRIPT_PORTEE
    ld c, a
    jr .sonde
.pasBas
    cp DIR_HAUT
    jr nz, .pasHaut
    ld a, b
    add 8
    ld b, a
    ld a, c
    add 8 - SCRIPT_PORTEE
    ld c, a
    jr .sonde
.pasHaut
    cp DIR_GAUCHE
    jr nz, .droite
    ld a, b
    sub SCRIPT_PORTEE - 4
    ld b, a
    ld a, c
    add 12
    ld c, a
    jr .sonde
.droite
    ld a, b
    add 11 + SCRIPT_PORTEE
    ld b, a
    ld a, c
    add 12
    ld c, a
.sonde
    ld a, b
    srl a
    srl a
    srl a
    ld d, a                     ; D = colonne de la case sondee
    ld a, c
    srl a
    srl a
    srl a
    ld e, a                     ; E = ligne de la case sondee
    ld hl, wLireListe
.entree
    ld a, [hl]
    cp FIN
    jr z, .non
    push hl                     ; le debut de cette entree
    call .teste
    jr nc, .trouve
    pop hl
    ld bc, DECLENCHEUR_TAILLE
    add hl, bc
    jr .entree
.trouve                         ; HL = l'octet bas de l'adresse du script
    pop bc                      ; (le debut de l'entree : inutile)
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ld a, h
    or l
    jr z, .non                  ; pas de script : on ne fait rien
    bit 7, h
    ld a, BANQUE_SCRIPTS
    jr z, .banque
    res 7, h
    ld a, BANQUE_SCRIPTS_SUITE
.banque
    push af                     ; T89 : cette chose a servi (signal.asm) ; BC = le debut de l'entree
    ld a, c
    sub LOW(wLireListe)
    srl a
    srl a
    srl a                       ; 8 octets par declencheur
    add SIGNAL_DECL
    call SignalServi
    pop af
    call LancerScript
    scf
    ret
.non
    and a                       ; retenue 0
    ret

; .teste : HL = une entree (colonne, ligne, largeur, hauteur, mode, drapeau, script), D/E = la case sondee.
; Sortie : retenue 0 = c'est cette entree (HL = l'octet bas de son script) ; retenue 1 = non.
.teste
    ld a, d
    sub [hl]
    jr c, .pas
    ld b, a                     ; B = ecart en colonnes
    inc hl
    ld a, e
    sub [hl]
    jr c, .pas
    ld c, a                     ; C = ecart en lignes
    inc hl
    ld a, b
    cp [hl]                     ; ecart < largeur ?
    jr nc, .pas
    inc hl
    ld a, c
    cp [hl]                     ; ecart < hauteur ?
    jr nc, .pas
    inc hl
    ld a, [hli]
    cp AVEC_A
    jr nz, .pas
    ld a, [hli]
    cp DR_AUCUN
    jr nz, .pas
    and a                       ; retenue 0
    ret
.pas
    scf
    ret
