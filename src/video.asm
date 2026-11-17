; ============================================================
;  La porte d'entree vers l'ecran : file d'ecritures et palettes
;
;  Regle : quand l'ecran est allume, le code de jeu n'ecrit JAMAIS dans la
;  memoire video ni dans les palettes. Il DEPOSE une demande (DemanderCase,
;  DemanderPalettes) ; l'interruption de fin d'image l'execute (InterruptionVBlank).
;  Si le jeu depose trop, l'image reste propre : ce qui depasse attend
;  l'image suivante. Rien n'est perdu tant que la file n'est pas pleine.
;
;  CALCUL DU TEMPS (fin d'image = 10 lignes x 114 cycles = 1 140 cycles ; on
;  compte en cycles machine, comme le document technique) :
;    Interruption + sauvegarde + transfert des personnages ... ~190
;    Vidage de 32 cases (2 passes de 9 cycles par case) ..... ~580
;       + preparation, retour des registres ................. ~150
;    -> image « cases » : ~930 cycles. Marge : ~200.
;    Envoi des 128 octets de palettes (5 cycles l'octet) ... ~640
;    -> image « palettes » : ~900 cycles. Marge : ~240.
;  32 cases + palettes dans la meme image feraient ~1 500 : trop. On ETALE :
;  une image qui envoie les palettes ne vide pas la file (les cases attendent
;  l'image suivante). Ces chiffres sont comptes a la main : PyBoy ne verifie
;  pas le temps, c'est a confirmer sur un second emulateur.
; ============================================================

; Saute dans le bloc `\1` en laissant exactement hFileNb cases a faire :
; adresse = \1 + (32 - n) * 4 = \1 + 128 - 4n.   Modifie A, DE, HL.
MACRO VIDER_SAUT
    ldh a, [hFileNb]
    add a
    add a                   ; 4n (au plus 128)
    cpl
    add 129                 ; 255 - 4n + 129 = 128 - 4n (modulo 256)
    ld e, a
    ld d, 0
    ld hl, \1
    add hl, de
    jp hl
ENDM

SECTION "Video", ROM0

; Pas encore appelees par le jeu : on les exporte pour qu'elles figurent dans
; le fichier de symboles (le test les appelle par leur nom).
EXPORT DemanderCase, DemanderPalettes

; ------------------------------------------------------------
; DemanderCase : depose dans la file « ecrire telle tuile et tel attribut
; dans telle case du fond ».
;   Entree  : b = colonne (0-31), c = ligne (0-31)
;             d = numero de tuile, e = attribut (palette, banque, miroir...)
;   Sortie  : retenue (carry) a 0 = demande deposee ;
;             retenue a 1 = file pleine, demande REFUSEE (rien n'est ecrit)
;   Modifie : AF, HL. BC, DE sont rendus intacts.
;   A appeler depuis la boucle du jeu (interruptions autorisees). Les
;   coordonnees ne sont pas controlees : le jeu doit rester dans 0-31.
; La place est ecrite en entier AVANT d'avancer hFileEcr : l'interruption de
; fin d'image ne peut donc jamais lire une place a moitie ecrite.
; ------------------------------------------------------------
DemanderCase:
    ldh a, [hFileEcr]
    add 4
    ld h, a                 ; h = place libre apres cet ajout
    ldh a, [hFileLec]
    cp h
    jr nz, .place
    scf                     ; file pleine : on refuse
    ret
.place
    push bc
    ; adresse de la case = $9800 + ligne * 32 + colonne
    ld a, c
    rrca
    rrca
    rrca                    ; haut = ligne mod 8, bas = ligne / 8
    ld c, a
    and %11100000
    or b                    ; (ligne mod 8) * 32 + colonne
    ld b, a                 ; b = adresse basse
    ld a, c
    and %00000111
    add HIGH(CARTE_FOND)
    ld c, a                 ; c = adresse haute
    ; ecrire la place dans l'anneau
    ldh a, [hFileEcr]
    ld l, a
    ld h, HIGH(wFile)
    ld a, b
    ld [hli], a
    ld a, c
    ld [hli], a
    ld a, d
    ld [hli], a
    ld a, e
    ld [hl], a              ; l = place + 3 (jamais de retenue : place multiple de 4)
    ; les 32 premieres places (0-127) ont aussi une copie dans le miroir
    ld a, l
    cp 128
    jr nc, .publier
    inc h                   ; page du miroir
    ld a, e
    ld [hld], a
    ld a, d
    ld [hld], a
    ld a, c
    ld [hld], a
    ld a, b
    ld [hl], a
.publier
    ldh a, [hFileEcr]
    add 4                   ; 252 + 4 = 0 : l'anneau reboucle tout seul
    ldh [hFileEcr], a       ; la demande existe pour de bon
    pop bc
    and a                   ; retenue a 0 : c'est bon
    ret

; ------------------------------------------------------------
; DemanderPalettes : demande l'envoi des deux copies de travail
; (wPalDecor, wPalPersos) vers la console, a la prochaine fin d'image.
;   Entree  : rien. Modifie : AF.
; Le jeu change d'abord les octets de wPalDecor / wPalPersos (format : 4
; couleurs de 2 octets par palette, 8 palettes), puis appelle cette routine.
; ------------------------------------------------------------
DemanderPalettes:
    ld a, 1
    ldh [hPalettes], a
    ret

; ------------------------------------------------------------
; EnvoyerPalettes : envoie les 128 octets vers la console. 5 cycles l'octet,
; donc sans boucle (une boucle ferait 9 cycles l'octet : trop long).
; Seulement a la fin d'image, OU ecran eteint (au demarrage).
;   Entree : rien. Modifie : AF, HL.
; ------------------------------------------------------------
EnvoyerPalettes:
    ld a, $80               ; premiere palette du decor, position qui avance seule
    ldh [rBCPS], a
    ld hl, wPalDecor
    REPT 64
        ld a, [hli]
        ldh [rBCPD], a
    ENDR
    ld a, $80
    ldh [rOCPS], a
    ld hl, wPalPersos
    REPT 64
        ld a, [hli]
        ldh [rOCPD], a
    ENDR
    ret

; ------------------------------------------------------------
; VideoVider : appelee par la fin d'image. Ecrit au plus FILE_PAR_IMAGE (32)
; cases de la file dans la carte de fond, puis remet rVBK a 0.
; En deux passes pour ne changer de banque video qu'une fois :
;   passe 1 (banque 0) : numeros de tuile ; passe 2 (banque 1) : attributs.
; Astuces de vitesse (9 cycles par case et par passe) :
;   - la pile du processeur sert de lecteur : « pop » lit 2 octets en 3 cycles ;
;     la pile est mise de cote puis rendue (hSauvePile). Sans danger : on est
;     dans l'interruption, aucune autre ne peut arriver.
;   - pas de boucle : 32 blocs de 4 octets sont alignes l'un derriere l'autre,
;     et on saute dans le bloc qui laisse exactement n cases a faire.
;   - le miroir (voir variables.inc) evite de tester la fin de l'anneau.
; Modifie : tout (les registres sont sauves ici). Rend la banque video a 0.
; ------------------------------------------------------------
VideoVider:
    push bc
    push de
    push hl
    ldh a, [hFileLec]
    ld c, a
    ldh a, [hFileEcr]
    sub c                   ; octets en attente (modulo 256)
    jr nz, .quelquechose
    pop hl                  ; file vide : rien a faire
    pop de
    pop bc
    ret
.quelquechose
    srl a
    srl a                   ; nombre de cases en attente
    cp FILE_PAR_IMAGE + 1
    jr c, .nombre
    ld a, FILE_PAR_IMAGE    ; le reste attend l'image suivante
.nombre
    ldh [hFileNb], a
    ld [hSauvePile], sp

    ; --- passe 1 : numeros de tuile, banque video 0 ---
    ld h, HIGH(wFile)
    ld l, c
    ld sp, hl               ; la « pile » = la file, a la place de lecture
    xor a
    ldh [rVBK], a
    VIDER_SAUT .passe0
.passe0
    REPT FILE_PAR_IMAGE
        pop de              ; de = adresse de la case
        pop bc              ; c = tuile, b = attribut
        ld a, c
        ld [de], a
    ENDR
    ASSERT @ - .passe0 == FILE_PAR_IMAGE * 4

    ; --- passe 2 : attributs, banque video 1 ---
    ld a, 1
    ldh [rVBK], a
    ldh a, [hFileLec]
    ld l, a
    ld h, HIGH(wFile)
    ld sp, hl               ; on relit les memes places depuis le debut
    VIDER_SAUT .passe1
.passe1
    REPT FILE_PAR_IMAGE
        pop de
        pop bc
        ld a, b
        ld [de], a
    ENDR
    ASSERT @ - .passe1 == FILE_PAR_IMAGE * 4

    ; --- fin : banque video 0, place de lecture avancee, pile rendue ---
    xor a
    ldh [rVBK], a
    ld hl, sp + 0           ; sp = fin des places lues (poids faible = nouvelle place)
    ld a, l
    ldh [hFileLec], a
    ldh a, [hSauvePile]
    ld l, a
    ldh a, [hSauvePile + 1]
    ld h, a
    ld sp, hl
    pop hl
    pop de
    pop bc
    ret
