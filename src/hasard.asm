; ============================================================
;  Le hasard : graine, tirage sans division (ticket T44)
;  Chantier I (coffres).
;
;  UNE SEULE GRAINE pour tout le jeu : `wGraine`, deux octets, jamais 0. Elle avance a chaque tirage
;  (HasardProchain) : un registre a decalage, sans division ni multiplication, que la Game Boy ne sait pas faire.
;  La graine est rangee dans la sauvegarde (SVC_GRAINE, src/sauvegarde.inc) : PROVISOIRE T27 et T28 la liront et
;  l'ecriront quand le nouveau format sera en service. Aujourd'hui elle repart de GRAINE_DEPART a chaque allumage.
;
;  D'OU VIENT L'IMPREVU. Un registre a decalage, tout seul, donne toujours la meme suite. Le vrai imprevu vient du
;  JOUEUR : HasardMelanger melange la ligne d'ecran en cours (rLY, qui change toutes les 109 microsecondes) dans la
;  graine. Le ticket qui ouvre le coffre (T45) l'appelle au moment ou le joueur appuie sur A : deux parties ne
;  donnent alors pas les memes objets. Le tirage lui-meme (collection.asm) n'appelle JAMAIS HasardMelanger : ainsi
;  un test donne toujours le meme resultat, et la panne se retrouve.
;  Le doc 02 (partie 6.4) parlait d'un compteur qui tourne a chaque image : cela demanderait une ligne dans
;  boucle.asm ou interruptions.asm, geles pour tout le jalon 2. rLY au moment de l'appui joue le meme role.
;
;  CONTRAT POUR LES AUTRES TICKETS
;      HasardSemer      remet la graine de depart. Appelee par InitCollection (collection.asm).
;      HasardMelanger   melange rLY dans la graine, puis avance : A = un octet au hasard. A appeler quand le
;                       joueur appuie sur une touche (T45, l'ouverture du coffre).
;      HasardProchain   A = un octet au hasard (0 a 255). Modifie AF, BC.
;      HasardSousBorne  A = la borne (1 a 255) -> A = un nombre de 0 a borne - 1. Modifie AF, BC, D et HL.
; ============================================================

SECTION "Hasard_banque0", ROM0

EXPORT wGraine, HasardSemer, HasardMelanger, HasardProchain, HasardSousBorne

DEF GRAINE_DEPART   EQU $A17B   ; la graine d'une partie neuve (n'importe quelle valeur, sauf 0)
DEF HASARD_POLYNOME EQU $B4     ; les quatre bits qui reviennent dans la graine (polynome $B400 : periode 65535)
DEF HASARD_ESSAIS   EQU 24      ; essais avant le filet de securite de HasardSousBorne

; HasardSemer : pose la graine de depart. Modifie AF.
HasardSemer:
    ld a, LOW(GRAINE_DEPART)
    ld [wGraine], a
    ld a, HIGH(GRAINE_DEPART)
    ld [wGraine + 1], a
    ret

; HasardMelanger : melange la ligne d'ecran en cours dans la graine, puis avance.
;   Sortie : A = un octet au hasard. Modifie AF, BC.
;   A appeler au moment ou le joueur appuie : c'est lui qui rend le tirage imprevisible.
HasardMelanger:
    ldh a, [rLY]
    ld b, a
    ld a, [wGraine]
    xor b
    ld [wGraine], a
    jr HasardProchain

; HasardProchain : A = un octet au hasard (0 a 255).
;   Modifie AF, BC. Aucune division, aucune multiplication : la graine descend d'un bit, et le bit qui sort
;   remet quatre bits en haut (registre a decalage dit « de Galois »).
HasardProchain:
    ld a, [wGraine]
    ld b, a
    ld a, [wGraine + 1]
    ld c, a
    or b
    jr nz, .tourner
    call HasardSemer            ; graine a 0 (elle tournerait a vide) : on resemence
    ld a, [wGraine]
    ld b, a
    ld a, [wGraine + 1]
    ld c, a
.tourner
    srl c
    rr b                        ; bc descend d'un bit ; la retenue = le bit qui sort
    jr nc, .ranger
    ld a, c
    xor HASARD_POLYNOME
    ld c, a
.ranger
    ld a, b
    ld [wGraine], a
    ld a, c
    ld [wGraine + 1], a
    xor b                       ; les deux octets melanges : la sortie
    ret

; HasardSousBorne : un nombre au hasard plus petit que la borne, sans jamais diviser.
;   Entree : A = la borne, de 1 a 255 (le nombre rendu va de 0 a borne - 1 ; borne 0 rend 0).
;   Sortie : A = le nombre. Modifie AF, BC, D et HL.
;   On prend le plus petit masque de bits qui couvre la borne (1, 3, 7, 15, 31...), on tire un octet, on ne garde
;   que ces bits, et si le resultat atteint encore la borne on retire : chaque nombre a exactement la meme chance.
;   Au bout de HASARD_ESSAIS essais (jamais vu : moins d'une chance sur un milliard), un filet de securite
;   retranche la borne tant qu'il peut. Moins regulier, mais toujours fini, et sans division.
HasardSousBorne:
    and a
    ret z                       ; borne 0 : rien a tirer
    ld h, a                     ; h = la borne
    ; Le masque, en trois etapes et sans boucle : on prend le plus grand nombre voulu (borne - 1) et on « etale »
    ; ses bits vers le bas (1 devient 1, 1000 devient 1111). Une boucle qui doublerait le masque tournerait sans
    ; fin au-dela de 128 : le masque passerait par 255, et 255 + 1 fait 0.
    dec a                       ; a = le plus grand nombre voulu
    ld l, a
    srl a
    or l
    ld l, a
    srl a
    srl a
    or l
    ld l, a
    srl a
    srl a
    srl a
    srl a
    or l
    ld l, a                     ; l = le masque
.essais
    ld a, HASARD_ESSAIS
    ld d, a                     ; d = les essais qui restent (HasardProchain ne touche pas d ni hl)
.essayer
    call HasardProchain
    and l                       ; on ne garde que les bits du masque
    cp h
    ret c                       ; plus petit que la borne : c'est le nombre
    dec d
    jr nz, .essayer
.retrancher
    cp h
    ret c
    sub h
    jr .retrancher

SECTION "VariablesHasard", WRAM0
wGraine:    ds 2                ; la graine (jamais 0) ; rangee dans la sauvegarde par T27 et T28 (SVC_GRAINE)
