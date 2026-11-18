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
;     T68 : UNE PALETTE A SOI. Une palette de personnage est partagee par tous ceux qui l'utilisent a l'ecran ; pour que
;     l'accessoire ne teinte QUE le heros joue, celui-ci n'utilise plus ses emplacements « naturels » (ceux de
;     palettes.txt) quand quelqu'un d'autre les prend : au chargement de l'ecran, `AccChoisir` lui donne un emplacement
;     de palette de personnage (parmi les 8) pour sa tete et un pour son corps (un seul si les deux palettes sont la
;     meme, comme Rouxy), qu'aucun personnage de l'ecran n'utilise. On y copie les couleurs de sa palette d'origine
;     (l'image est la meme sans accessoire) et c'est LA que l'accessoire change une couleur. Les emplacements pris :
;       - tous les personnages de la LISTE du fichier d'ecran, presents ou non (un absent peut apparaitre sans qu'on
;         recharge) : TableSlotsPerso (fabriquee par tools/cartes.py) donne les emplacements de chacun ;
;       - les trois AUTRES heros, comme s'ils etaient croises ici (P_CROISE_xxx, croisements.asm) : on ne sait pas, a ce
;         moment, si la table de presence en pose un. Si cela ne laisse pas assez de place (plus de 8 emplacements en
;         tout), on ne reserve plus que la liste du fichier ; et s'il n'y a toujours pas de place, le heros garde ses
;         emplacements d'origine (comme avant T68).
;       Un heros dont les emplacements d'origine sont libres les garde : rien ne change pour lui.
;     Le dessin du heros (DessinerJoueur, perso.asm) remplace ensuite les 3 bits de palette de ses 4 morceaux par ces
;     emplacements : `AccPaletteJoueur`, tous les images. `wAccSlotTete` et `wAccSlotCorps` les disent.
;     `wAccHeros` = le heros (HEROS_... + 1) pour qui ces emplacements ont ete choisis, 0 = personne. Si le heros joue n'est
;     plus celui-la (HerosPoser sans ecran charge : les palettes de l'ecran sont encore celles de l'autre), le heros se
;     dessine avec ses emplacements d'origine, jusqu'a ce qu'un ecran soit charge (ou qu'un accessoire soit porte),
;     qui refait le choix.
;
;  Ses variables : une SECTION a la fin. Son corps est en banque BANQUE_COLLECTION ; en banque 0, une seule entree.
; ============================================================

SECTION "Collection_accessoire_banque0", ROM0

EXPORT AccessoirePoser, AccPaletteJoueur, wAccHeros, wAccSlotTete, wAccSlotCorps

; Combien d'octets de la liste des personnages de l'ecran on garde (10 entrees : PRESENTS_MAX + 1 de marge). La liste
; se termine par FIN : on s'arrete la ; ce qui est lu apres reste sans effet.
DEF ACC_PERSOS_LU EQU 10 * PERSO_TAILLE

; AccessoirePoser : voir le CONTRAT. Entree : aucune. Sortie : ret ; modifie tout.
; T68 : recopie d'abord la liste des personnages de l'ecran (elle est dans la banque de l'ecran) pour AccChoisir.
AccessoirePoser:
    ld a, [wEcranPersos]
    ld l, a
    ld a, [wEcranPersos + 1]
    ld h, a
    ld de, wAccPersos
    ld bc, ACC_PERSOS_LU
    ld a, [wEcranBanque]
    call CopierLointain
    ld a, BANQUE_COLLECTION
    ld hl, AccCharger
    jp AppelLointain

; AccPaletteJoueur (T68) : appelee par DessinerJoueur (perso.asm) apres le dessin du heros, a chaque image. Les 4 morceaux
; sont a wOAM + 0, 4, 8, 12 : les deux du haut (la tete) prennent wAccSlotTete, les deux du bas (le corps)
; wAccSlotCorps. Ne touche qu'aux 3 bits de palette de chaque octet d'attribut. Sans effet si les emplacements n'ont pas
; ete choisis pour le heros joue (wAccHeros). Modifie AF, B, C, HL.
AccPaletteJoueur:
    ld a, [wHerosJoue]
    inc a
    ld b, a
    ld a, [wAccHeros]
    cp b
    ret nz
    ld hl, wOAM + 3
    ld a, [wAccSlotTete]
    call .deux
    ld a, [wAccSlotCorps]
.deux
    ld c, a
    ld b, 2
.un
    ld a, [hl]
    and $F8                     ; garde le retournement, la priorite, la banque ; vide la palette
    or c
    ld [hl], a
    ld a, l
    add 4
    ld l, a
    dec b
    jr nz, .un
    ret

; ------------------------------------------------------------
;  Le corps, en banque BANQUE_COLLECTION (la meme que TableAccessoires et TableTenues)
; ------------------------------------------------------------
SECTION "Collection_accessoire_corps", ROMX, BANK[BANQUE_COLLECTION]

EXPORT AccBasculer, AccEtat, AccCharger

; AccCharger : la palette du heros joue (et ses accessoires) dans wPalPersos. Modifie tout.
AccCharger:
    call AccChoisir
    ld de, wPalPersos
    ; ... et on enchaine sur AccAppliquer

; AccAppliquer : DE = une palette de personnages (64 octets, avec les palettes d'origine) -> y met les couleurs d'origine
; du heros joue dans ses emplacements a lui (wAccSlotTete, wAccSlotCorps), puis les couleurs des accessoires qu'il porte.
; Modifie tout.
AccAppliquer:
    ld a, e
    ld [wAccBase], a
    ld a, d
    ld [wAccBase + 1], a
    call AccPalettesPrivees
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
    inc hl                      ; ACC_REC_ZONE
    ld a, [hli]
    ld c, a
    ld b, 0
    push hl                     ; -> ACC_REC_INDICE
    ld hl, wAccSlotTete         ; T68 : l'emplacement a LUI, de la tete ou du corps (wAccSlotCorps le suit)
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
    call AccChoisir             ; T68 : ses emplacements, comme au chargement de l'ecran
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
;  T68 : la palette a soi du heros joue
; ------------------------------------------------------------

; AccNaturel : A = la zone (ACC_ZONE_TETE, ACC_ZONE_CORPS) -> A = l'emplacement d'origine de la palette du heros joue
; pour cette zone (TableTenues). Modifie AF, BC, HL.
AccNaturel:
    ld c, a
    ld a, [wHerosJoue]
    add a                       ; 2 octets par heros dans TableTenues : tete, corps
    add c
    ld c, a
    ld b, 0
    ld hl, TableTenues
    add hl, bc
    ld a, [hl]
    ret

; AccMasque : A = un personnage (P_...) -> A = les emplacements de palette qu'il utilise (un bit par emplacement).
; Garde BC et HL. Modifie AF, DE.
AccMasque:
    push hl
    ld e, a
    ld d, 0
    ld hl, TableSlotsPerso
    add hl, de
    ld a, [hl]
    pop hl
    ret

; AccTester : A = un emplacement (0 a 7), E = un masque -> retenue 1 si le bit de cet emplacement est dans le masque.
; Garde BC, DE, HL. Modifie AF.
AccTester:
    push bc
    ld c, a
    inc c
    ld a, e
.decaler
    srl a                       ; le bit sorti est la retenue ; dec et jr ne la touchent pas
    dec c
    jr nz, .decaler
    pop bc                      ; (pop bc ne change pas les drapeaux)
    ret

; AccBit : A = un emplacement -> A = son bit (1 << A). Garde B, DE, HL. Modifie AF, C.
AccBit:
    ld c, a
    inc c
    xor a
    scf
.rouler
    rla                         ; 1 apres le premier tour, puis decale a gauche (la retenue est tombee a 0)
    dec c
    jr nz, .rouler
    ret

; AccLibre : B = l'emplacement d'origine, E = les emplacements a eviter (masque) -> retenue 0 et A = l'emplacement
; choisi (l'origine s'il est libre, sinon le plus petit qui l'est) ; retenue 1 = il n'y en a pas. Garde B, D, E.
; Modifie AF, C, HL.
AccLibre:
    ld a, b
    call AccTester
    ld a, b
    ret nc                      ; l'emplacement d'origine est libre
    ld c, 0
.suivant
    ld a, c
    call AccTester
    jr nc, .trouve
    inc c
    ld a, c
    cp 8
    jr nz, .suivant
    scf
    ret
.trouve
    ld a, c
    and a                       ; retenue 0
    ret

; AccTrouver : B = l'emplacement d'origine, D = les emplacements deja donnes au heros (masque) -> A = l'emplacement
; a lui. D'abord en evitant les personnages de l'ecran ET les autres heros possibles ; sinon seulement ceux de l'ecran ;
; sinon l'emplacement d'origine. Garde B, D. Modifie AF, C, E, HL.
AccTrouver:
    ld a, [wAccPris]
    ld hl, wAccCroise
    or [hl]
    or d
    ld e, a
    call AccLibre
    ret nc
    ld a, [wAccPris]
    or d
    ld e, a
    call AccLibre
    ret nc
    ld a, b
    ret

; AccChoisir : donne au heros joue ses emplacements de palette (wAccSlotTete, wAccSlotCorps), d'apres la liste des
; personnages de l'ecran (wAccPersos, recopiee par AccessoirePoser) et les trois autres heros. Voir le CONTRAT.
; Modifie tout.
AccChoisir:
    ; ---- les emplacements pris par la liste du fichier d'ecran ----
    xor a
    ld [wAccPris], a
    ld hl, wAccPersos
    ld b, ACC_PERSOS_LU / PERSO_TAILLE
.perso
    ld a, [hl]
    cp FIN
    jr z, .listeFaite
    call AccMasque
    ld c, a
    ld a, [wAccPris]
    or c
    ld [wAccPris], a
    ld de, PERSO_TAILLE
    add hl, de
    dec b
    jr nz, .perso
.listeFaite
    ; ---- ceux des trois autres heros, s'ils etaient croises ici ----
    xor a
    ld [wAccCroise], a
    ld c, 0                     ; c = un heros (HEROS_...)
.autre
    ld a, [wHerosJoue]
    cp c
    jr z, .suivantHeros         ; le heros joue n'est pas croise : il est lui-meme
    ld hl, AccCroises
    ld b, 0
    add hl, bc
    ld a, [hl]
    call AccMasque              ; garde BC
    ld b, a
    ld a, [wAccCroise]
    or b
    ld [wAccCroise], a
.suivantHeros
    inc c
    ld a, c
    cp HEROS_NB
    jr nz, .autre
    ; ---- la tete ----
    ld a, ACC_ZONE_TETE
    call AccNaturel
    ld b, a
    ld d, 0
    call AccTrouver
    ld [wAccSlotTete], a
    ld c, a                     ; (c = l'emplacement donne a la tete)
    ; ---- le corps : le meme si les deux palettes d'origine sont la meme (Rouxy) ----
    ld a, ACC_ZONE_CORPS
    call AccNaturel
    ld b, a
    ld a, ACC_ZONE_TETE
    push bc
    call AccNaturel
    pop bc
    cp b
    ld a, [wAccSlotTete]
    jr z, .corpsFait            ; meme palette que la tete : meme emplacement
    call AccBit                 ; (garde B)
    ld d, a                     ; l'emplacement de la tete n'est plus libre
    call AccTrouver
.corpsFait
    ld [wAccSlotCorps], a
    ld a, [wHerosJoue]
    inc a
    ld [wAccHeros], a
    ret

; AccPalettesPrivees : AccAppliquer l'appelle. wAccBase = les palettes de personnages (64 octets) -> les couleurs
; d'origine de la tete et du corps du heros joue sont copiees dans ses emplacements, quand ce ne sont pas ceux d'origine.
; Les couleurs viennent de PalettesPersos (ROM) : l'ordre des copies n'importe pas. Modifie tout.
AccPalettesPrivees:
    xor a
.zone
    ld [wAccZone], a
    call AccNaturel
    ld c, a                     ; c = l'emplacement d'origine
    ld a, [wAccZone]
    ld e, a
    ld d, 0
    ld hl, wAccSlotTete
    add hl, de
    ld a, [hl]                  ; a = son emplacement a lui
    cp c
    jr z, .suite                ; le meme : rien a copier
    push af
    ld a, c
    add a
    add a
    add a                       ; 8 octets par palette
    ld e, a
    ld d, 0
    ld hl, PalettesPersos
    add hl, de                  ; hl = les couleurs d'origine
    pop af
    add a
    add a
    add a
    ld c, a
    ld a, [wAccBase]
    add c
    ld e, a
    ld a, [wAccBase + 1]
    adc 0
    ld d, a                     ; de = son emplacement dans la palette de travail
    ld bc, 8
    call Copier
.suite
    ld a, [wAccZone]
    inc a
    cp ACC_ZONES
    jr nz, .zone
    ret

; Pour chaque heros (ordre HEROS_) : son dessin de decor quand on le croise (les memes que TableCroisePerso, croisements.asm,
; qui est dans une autre banque).
AccCroises:
    db P_CROISE_GENDARME, P_CROISE_ELEVE, P_CROISE_EDUCATRICE, P_CROISE_ROUXY
ASSERT @ - AccCroises == HEROS_NB
ASSERT HEROS_GENDARME == 0 && HEROS_ELEVE == 1 && HEROS_EDUCATRICE == 2 && HEROS_ROUXY == 3

; ------------------------------------------------------------
;  Les variables du chantier (jamais dans variables.inc). Du brouillon : rien ne se garde ici.
; ------------------------------------------------------------
SECTION "VariablesAccessoire", WRAM0
wAccBase:       ds 2                ; la palette de personnages ou l'on ecrit
wAccZone:       ds 1                ; la zone en cours (ACC_ZONE_TETE, ACC_ZONE_CORPS)
wAccObjet:      ds 1                ; l'objet en cours
; T68 : la palette a soi du heros joue (voir le CONTRAT)
wAccSlotTete:   ds 1                ; l'emplacement de palette de personnage de sa tete
wAccSlotCorps:  ds 1                ; ... de son corps (juste apres wAccSlotTete : AccEcrire les indexe par la zone)
wAccHeros:      ds 1                ; le heros (HEROS_... + 1) pour qui les deux emplacements ci-dessus ont ete choisis ; 0 = personne
wAccPris:       ds 1                ; les emplacements pris par les personnages de la liste de l'ecran (un bit chacun)
wAccCroise:     ds 1                ; ... par les trois autres heros, s'ils etaient croises ici
wAccPersos:     ds ACC_PERSOS_LU    ; la liste des personnages de l'ecran, recopiee de sa banque (jusqu'a FIN)
