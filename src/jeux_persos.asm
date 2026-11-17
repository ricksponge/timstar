; ============================================================
;  Charger le jeu de tuiles de personnages d'un ecran (ticket T22)
;
;  Les personnages du jeu « base » (le gendarme, la voiture, l'habitant, le doudou) sont toujours en memoire
;  video. Les autres sont rangés en JEUX (« brigade », « place », « ecole » : voir la ligne « jeu » de chaque
;  fichier de donnees/persos/) qui se recouvrent tous a la tuile JEUX_TUILE : un ecran n'en charge qu'UN, celui
;  de ses personnages (tools/cartes.py refuse un ecran qui en melange deux).
;
;  ChargerJeuPersos regarde la liste des personnages de l'ecran courant (tous, presents ou non : un personnage
;  absent peut apparaitre sans qu'on recharge rien), trouve le premier qui n'est pas de la base, et copie son
;  jeu en memoire video ($8000 + 16 * JEUX_TUILE). ECRAN ETEINT SEULEMENT (ecritures directes), banque video 0.
;  Un ecran sans personnage de jeu laisse la memoire video comme elle est.
;  Appelee par AfficherEcranEteint. Modifie : tout. Rend la banque de ROM visible d'avant.
;  T50 : si la LISTE de l'ecran n'a aucun personnage de jeu, on prend le jeu de l'autre heros croise (wCroisementsJeu, ecrit
;  par CroisementsCorps pendant PoserPersonnages). (CroisementsPoser ne pose un heros que sur un ecran sans jeu a lui.)
;  Les tables TablePersoJeu (un octet par personnage : 0 = base, 1... = le jeu) et TableJeux (4 octets par jeu :
;  adresse des tuiles, taille) sont fabriquees par tools/dessins.py (persos.inc).
; ============================================================

SECTION "JeuxPersos", ROM0

EXPORT ChargerJeuPersos, JeuDeLEcran

; JeuDeLEcran : le jeu de tuiles de la LISTE de l'ecran courant (tous ses personnages, presents ou non).
;   Sortie : A = le jeu (1...), ou 0 = que des personnages de la base. La banque de ROM visible est rendue.
;   Modifie : AF, BC, DE, HL. (T50 : sortie de ChargerJeuPersos pour que croisements.asm la lise aussi.)
JeuDeLEcran:
    ldh a, [hBanque]
    push af                     ; la banque d'origine
    ld a, [wEcranBanque]
    call ChangerBanque          ; la liste des personnages est dans la banque de l'ecran
    ld a, [wEcranPersos]
    ld l, a
    ld a, [wEcranPersos + 1]
    ld h, a
.perso
    ld a, [hl]
    cp FIN
    jr z, .aucun
    ld e, a
    ld d, 0
    push hl
    ld hl, TablePersoJeu
    add hl, de
    ld a, [hl]                  ; son jeu : 0 = la base
    pop hl
    and a
    jr nz, .trouve
    ld de, PERSO_TAILLE
    add hl, de
    jr .perso
.aucun
    xor a
.trouve
    ld b, a                     ; b = le jeu (0 = aucun)
    pop af
    call ChangerBanque          ; la banque d'origine
    ld a, b
    ret

ChargerJeuPersos:
    call JeuDeLEcran
    and a
    jr nz, .trouve
    ld a, [wCroisementsJeu]     ; T50 : le jeu du heros croise (croisements.asm), 0 = personne
.trouve
    and a
    ret z                       ; aucun jeu : la memoire video reste comme elle est
    dec a
    add a
    add a                       ; 4 * (jeu - 1)
    ld e, a
    ld d, 0
    ld hl, TableJeux
    add hl, de
    ld a, [hli]
    ld e, a
    ld a, [hli]
    ld d, a                     ; de = les tuiles du jeu
    ld a, [hli]
    ld c, a
    ld a, [hl]
    ld b, a                     ; bc = leur taille en octets
    ld h, d
    ld l, e
    ld de, $8000 + 16 * JEUX_TUILE
    ld a, BANK(Tuiles_Persos)   ; T23 : tous les jeux sont dans la meme banque que la base (BANQUE_TUILES_FIXES)
    jp CopierLointain
