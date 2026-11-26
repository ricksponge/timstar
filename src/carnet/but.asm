; ============================================================
;  Carnet, page 3 sur 4 : LE BUT DU JEU (ticket T102, decision de l'auteur du 26 novembre 2026). Incluse par decouvertes.asm.
;
;  CONTRAT DE L'ECRAN
;    - Entree : CarnetBut (ROM0) par la charpente (CarnetComposer), apres CarnetFond et CarnetReperes. Corps en banque BANQUE_CARNET.
;    - Ce qu'on voit : rangee 0 le titre « Le but du jeu » ; puis le texte TEXTE_PAGE_BUT (donnees/textes), de la rangee 2 a la rangee 16.
;      Chaque boite du texte est un paragraphe : ses lignes se suivent (18 caracteres au plus, colonnes 1 a 18) et UNE rangee blanche
;      les separe de la boite d'apres. Quatre boites de trois lignes tiennent exactement (4 x 3 + 3 = 15 rangees). Ce qui ne tient pas
;      n'est pas ecrit (la routine s'arrete avant le bord du bas).
;    - Touches : aucune (CarnetPasDeTouches). Ce qu'elle laisse derriere elle : rien (que wCarnetImage).
;  Le nom du locuteur (une boite de texte en a un) est sauté : la page n'en a pas. Un code {pause} est saute.
;
;  PROVISOIRE T102 : TEXTE_PAGE_BUT est le texte d'essai donnees/textes/provisoire_t102.txt (les 12 premieres lignes de « Le but du jeu »,
;  docs/archive/maquettes/t101/hors-points.txt). L'agent contenu ajoute TEXTE_BUT_DU_JEU ; l'INTEGRATEUR de T102 remplace la ligne
;  `DEF TEXTE_PAGE_BUT` ci-dessous par TEXTE_BUT_DU_JEU et supprime provisoire_t102.txt (le test test_lecture_but.py le lit ici).
; ============================================================

DEF TEXTE_PAGE_BUT   EQU TEXTE_PROVISOIRE_T102_BUT      ; PROVISOIRE-T102 : TEXTE_BUT_DU_JEU quand l'agent contenu l'aura ecrit
DEF BUT_RANGEE_TEXTE EQU 2                              ; premiere rangee du texte
DEF BUT_FIN_DECALAGE EQU (CARNET_ROWS - 1) * CARNET_COLS   ; la rangee du bord du bas (dans le tampon) : on n'y ecrit jamais

SECTION "CarnetPageBut_banque0", ROM0

EXPORT CarnetBut, ButEcrireTexte

; CarnetBut : la page. Modifie tout ; n'ecrit que dans wCarnetImage.
CarnetBut:
    ld a, BANQUE_CARNET
    ld hl, ButComposer
    jp AppelLointain

; ButEcrireTexte : ecrit le texte numero BC (TEXTE_xxx, deja controle) dans le tampon, des la rangee BUT_RANGEE_TEXTE, colonne 1.
;   Elle est en banque 0 parce qu'elle rend visible la banque du texte (regle : une routine qui lit une donnee de la banque visible).
;   Sortie : ret ; modifie AF, BC, DE, HL ; la banque visible est la meme avant et apres.
ButEcrireTexte:
    call LireEntreeTexte            ; A = la banque du texte, HL = son adresse
    ld d, a
    ldh a, [hBanque]
    push af
    ld a, d
    call ChangerBanque
.nom
    ld a, [hli]                     ; on saute le nom du locuteur (fini par TXT_FIN)
    and a
    jr nz, .nom
    ld bc, wCarnetImage + BUT_RANGEE_TEXTE * CARNET_COLS + 1   ; BC = le debut de la rangee en cours (colonne 1)
    ld d, b
    ld e, c                         ; DE = la case ou va la prochaine lettre
.car
    ld a, [hli]
    and a                           ; TXT_FIN : la derniere boite est finie
    jr z, .fini
    cp TXT_LIGNE
    jr z, .ligne
    cp TXT_ATTENTE
    jr z, .boite
    cp TXT_PAUSE
    jr nz, .lettre
    inc hl                          ; {pause n} : on saute son parametre
    jr .car
.lettre
    ld [de], a
    inc de
    jr .car
.ligne
    call .rangee
    jr nc, .car
    jr .fini                        ; plus de place
.boite
    call .rangee                    ; une rangee blanche entre deux boites...
    jr c, .fini
    call .rangee                    ; ... puis la premiere ligne de la boite d'apres
    jr c, .fini
.nomSuivant
    ld a, [hli]                     ; chaque boite commence par son nom de locuteur (fini par TXT_FIN) : on le saute
    and a
    jr nz, .nomSuivant
    jr .car
.fini
    pop af
    jp ChangerBanque
; .rangee : BC = BC + une rangee. Retenue 1 = c'est le bord du bas (ou plus loin) : on s'arrete. Sinon DE = BC (la case de la prochaine lettre).
.rangee
    ld a, c
    add CARNET_COLS
    ld c, a
    jr nc, .garde
    inc b
.garde
    ld a, c
    sub LOW(wCarnetImage + BUT_FIN_DECALAGE)
    ld a, b
    sbc HIGH(wCarnetImage + BUT_FIN_DECALAGE)
    ccf                             ; retenue 1 = BC n'est pas avant le bord du bas
    ret c
    ld d, b
    ld e, c
    ret

SECTION "CarnetPageBut_corps", ROMX, BANK[BANQUE_CARNET]

ButTxtTitre: db " Le but du jeu ", 0

; ButComposer : le titre, puis le texte. Modifie tout.
ButComposer:
    CTEXTE ButTxtTitre, 1, 0
    ld bc, TEXTE_PAGE_BUT
    jp ButEcrireTexte               ; (banque 0 : elle rend la main avec ret, la banque 21 est remise)
