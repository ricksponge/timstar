; ============================================================
;  Porter un accessoire, en couleurs (ticket T49)
;  Chantier L (accessoires). Inclus par src/collection.asm (a la fin), jamais par main.asm.
;
;  CONTRAT
;   - Un accessoire ne coute aucun dessin : il change UNE COULEUR de la palette de personnage du heros JOUE
;     (sa tete ou son corps). Les objets qui se portent sont ceux qui ont l'option `teinte=` dans
;     donnees/collection/objets.txt (outil : tools/collection.py, tables TableAccessoires et TableTenues).
;   - OU C'EST GARDE (aucun octet de sauvegarde ajoute) : wSauvePerso + SVP_ACCESSOIRES, 2 octets PAR PERSONNAGE :
;     l'accessoire porte sur la tete, puis sur le corps. Chaque octet vaut le numero de l'objet + 1 ; 0 = rien.
;     Chaque heros a donc son accessoire : changer de personnage (ChangerHeros) recharge le bloc, et le chargement
;     de l'ecran suivant applique le sien. Un objet pas obtenu n'est jamais applique, ni porte.
;   - ENTREE 1, au chargement d'un ecran : `AccessoirePoser`, appelee par ChargerEcran (ecran.asm, UNE ligne) juste
;     APRES qu'il a copie les palettes de personnages et AVANT `AppliquerTemps` (saisons.asm). Cet ordre est voulu :
;     la copie de jour que garde AppliquerTemps (wTempsBase) contient deja l'accessoire, donc le soir et la nuit
;     l'assombrissent comme le reste, et `moment N`, `saison N` le gardent. Entree : wPalPersos vient d'etre copiee.
;     Sortie : wPalPersos porte les couleurs des accessoires du heros joue. Ne demande pas l'envoi.
;   - ENTREE 2, le choix : `AccBasculer` (page Collection du carnet, src/carnet/page4.asm : A dans le detail d'un
;     accessoire). Entree : A = le numero de l'objet. Sortie : retenue 1 = cet objet ne se porte pas (pas obtenu, ou pas
;     d'option teinte=) : rien n'est change ; retenue 0 = porte, ou enleve s'il l'etait deja. Un seul accessoire par
;     zone : en porter un second a la place du premier. Elle refait les palettes a l'ecran tout de suite (la copie de
;     jour de saisons.asm, puis TempsRecalculer) et GARDE la partie (SauverPartie).
;     `AccEtat` (A = numero d'objet) dit ce que A ferait : 0 = rien (ne se porte pas, pas obtenu), 1 = porter, 2 = enlever.
;   - SEUL LE JOUEUR : on ne change que la palette de sa tete et de son corps (TableTenues), jamais un dessin.
;     LIMITE CONNUE : une palette est partagee par tous ceux qui l'utilisent. Celles du gendarme (tete_kepi, uniforme)
;     ne sont qu'a lui ; celles de l'eleve, de l'educatrice et de Rouxy (tete_brune, habit_rouge, vehicule) sont aussi
;     celles des habitants et des autres heros croises : leur accessoire les teinte aussi a l'ecran. Le vrai remede
;     (une palette privee du joueur) demande une ligne dans perso.asm (DessinerJoueur), qui n'est pas a T49.
;
;  Ses variables : une SECTION a la fin. Son corps est en banque BANQUE_COLLECTION ; en banque 0, une seule entree.
; ============================================================

SECTION "Collection_accessoire_banque0", ROM0

EXPORT AccessoirePoser

; AccessoirePoser : voir le CONTRAT. Entree : aucune. Sortie : ret ; modifie tout.
AccessoirePoser:
    ld a, BANQUE_COLLECTION
    ld hl, AccCharger
    jp AppelLointain

; ------------------------------------------------------------
;  Le corps, en banque BANQUE_COLLECTION (la meme que TableAccessoires et TableTenues)
; ------------------------------------------------------------
SECTION "Collection_accessoire_corps", ROMX, BANK[BANQUE_COLLECTION]

EXPORT AccBasculer, AccEtat, AccCharger

; AccCharger : les accessoires du heros joue dans wPalPersos. Modifie tout.
AccCharger:
    ld de, wPalPersos
    ; ... et on enchaine sur AccAppliquer

; AccAppliquer : DE = une palette de personnages (64 octets) -> y met les couleurs des accessoires portes par le
; heros joue. Modifie tout.
AccAppliquer:
    ld a, e
    ld [wAccBase], a
    ld a, d
    ld [wAccBase + 1], a
    xor a
    ld [wAccZone], a
.zone
    ld e, a
    ld d, 0
    ld hl, wSauvePerso + SVP_ACCESSOIRES
    add hl, de
    ld a, [hl]
    and a
    jr z, .suite                ; rien de porte dans cette zone
    dec a
    ld [wAccObjet], a
    call CollObtenu             ; un objet pas obtenu ne s'applique jamais
    jr z, .suite
    ld a, [wAccObjet]
    call AccChercher
    jr c, .suite                ; ne se porte pas (donnees changees depuis la sauvegarde)
    ld a, [wAccBase]
    ld e, a
    ld a, [wAccBase + 1]
    ld d, a
    call AccEcrire
.suite
    ld a, [wAccZone]
    inc a
    ld [wAccZone], a
    cp ACC_ZONES
    jr nz, .zone
    ret

; AccChercher : A = un numero d'objet -> HL = son enregistrement de TableAccessoires, retenue 0 ; retenue 1 = il ne
; se porte pas. Garde C. Modifie AF, B, DE, HL.
AccChercher:
    ld c, a
    ld hl, TableAccessoires
    ld b, ACC_NB
.boucle
    ld a, b
    and a
    jr z, .non
    ld a, [hl]                  ; ACC_REC_OBJET
    cp c
    jr z, .trouve
    ld de, ACC_REC_TAILLE
    add hl, de
    dec b
    jr .boucle
.trouve
    and a                       ; retenue 0
    ret
.non
    scf
    ret
ASSERT ACC_REC_OBJET == 0

; AccEcrire : HL = un enregistrement de TableAccessoires, DE = le debut d'une palette de personnages (64 octets)
; -> la couleur de l'accessoire est ecrite dans la palette de la zone du heros joue. Modifie tout.
AccEcrire:
    ld a, [wHerosJoue]
    add a                       ; 2 octets par heros dans TableTenues : tete, corps
    ld b, a
    inc hl                      ; ACC_REC_ZONE
    ld a, [hli]
    add b
    ld c, a
    ld b, 0
    push hl                     ; -> ACC_REC_INDICE
    ld hl, TableTenues
    add hl, bc
    ld a, [hl]                  ; le numero de la palette de cette zone
    pop hl
    add a
    add a
    add a                       ; 8 octets par palette
    ld c, a
    ld a, [hli]                 ; la couleur changee (1 a 3)
    add a                       ; 2 octets par couleur
    add c
    add e
    ld e, a
    jr nc, .ecrire
    inc d
.ecrire
    ld a, [hli]                 ; la nouvelle couleur, octet bas puis haut
    ld [de], a
    inc de
    ld a, [hl]
    ld [de], a
    ret
ASSERT ACC_REC_ZONE == 1 && ACC_REC_INDICE == 2 && ACC_REC_COULEUR == 3

; AccZoneOctet : HL = un enregistrement de TableAccessoires -> HL = l'octet de sauvegarde de sa zone. Modifie AF, DE, HL.
AccZoneOctet:
    inc hl                      ; ACC_REC_ZONE
    ld a, [hl]
    ld e, a
    ld d, 0
    ld hl, wSauvePerso + SVP_ACCESSOIRES
    add hl, de
    ret

; AccEtat : A = un numero d'objet -> A = 0 (ne se porte pas, ou pas obtenu), 1 (porter) ou 2 (enlever). Modifie tout.
AccEtat:
    ld [wAccObjet], a
    call CollObtenu
    jr z, .rien
    ld a, [wAccObjet]
    call AccChercher
    jr c, .rien
    call AccZoneOctet
    ld a, [wAccObjet]
    inc a
    cp [hl]
    ld a, 2                     ; (ld ne change pas les drapeaux)
    ret z                       ; c'est celui qu'on porte : « Enlever »
    dec a                       ; 1 : « Porter »
    ret
.rien
    xor a
    ret

; AccBasculer : voir le CONTRAT. Entree : A = le numero de l'objet. Sortie : retenue 0 = fait, 1 = ne se porte pas.
AccBasculer:
    ld [wAccObjet], a
    call AccEtat
    and a
    jr z, .non
    ld a, [wAccObjet]
    call AccChercher
    call AccZoneOctet
    ld a, [wAccObjet]
    inc a                       ; numero + 1 (0 = rien)
    cp [hl]
    jr nz, .porter
    xor a                       ; deja porte : on l'enleve
.porter
    ld [hl], a
    call AccRafraichir
    and a                       ; retenue 0
    ret
.non
    scf
    ret

; AccRafraichir : les palettes de personnages a l'ecran suivent le nouveau choix, avec la saison et le moment, puis la
; partie est gardee. Modifie tout.
AccRafraichir:
    ld hl, PalettesPersos       ; (banque 0 : les couleurs d'origine des personnages)
    ld de, wTempsBase + 64      ; la copie de jour de saisons.asm : decor (64 octets), puis personnages
    ld bc, 64
    call Copier
    ld de, wTempsBase + 64
    call AccAppliquer
    ld a, BANQUE_TEMPS
    ld hl, TempsRecalculer      ; recalcule wPalDecor et wPalPersos depuis la copie de jour, puis les envoie
    call AppelLointain
    jp SauverPartie

; ------------------------------------------------------------
;  Les variables du chantier (jamais dans variables.inc). Du brouillon : rien ne se garde ici.
; ------------------------------------------------------------
SECTION "VariablesAccessoire", WRAM0
wAccBase:       ds 2                ; la palette de personnages ou l'on ecrit
wAccZone:       ds 1                ; la zone en cours (ACC_ZONE_TETE, ACC_ZONE_CORPS)
wAccObjet:      ds 1                ; l'objet en cours
