; ============================================================
;  Son : puce sonore, lecteur de bruitages (ticket T56) ; musique (ticket T57)
;  Chantier S (son).
;
;  CE QUE FAIT T56
;    1. InitSon allume la puce sonore (demarrage.asm l'avait coupee) et regle le volume et les cotes.
;    2. Un lecteur de bruitages tourne a chaque fin d'image (SonImage) : il ecrit les 4 registres d'une voie,
;       pas apres pas, puis RE N D la voie quand le bruitage est fini.
;    3. La commande de script `son N` (SC_SON, numero 21, reserve par T25) demande un bruitage.
;
;  LES VOIES (doc 06 partie 5 ; la puce en a 4, une voie = un seul son a la fois)
;    voie 1 (melodie) et voie 3 (basse) : RESERVEES A LA MUSIQUE (T57). T56 n'ecrit JAMAIS leurs registres.
;    voie 2 : les bruitages a note.   voie 4 : les bruitages de bruit.
;    Entre deux bruitages, les voies 2 et 4 sont libres : la musique de T57 s'en sert (accompagnement,
;    percussions). Quand un bruitage finit, T56 met l'enveloppe de la voie a zero (la voie se tait et son bit
;    tombe dans rNR52) : c'est a T57 de reprendre sa voie a l'image suivante.
;
;  LE TEMPS DE LA FIN D'IMAGE (video.asm : 1 140 cycles en tout, environ 930 deja pris, donc ~210 libres)
;    MESURE dans l'emulateur (compteur de cycles de PyBoy, le 17 novembre 2026), en cycles machine :
;      image sans aucun son (presque toutes) ...........  17   <- le drapeau hSonTravail sort tout de suite
;      image ou le pas en cours continue ............... 184
;      image qui rend la voie (fin du bruitage) ........ 210
;      image d'un changement de pas .................... 254
;      image du lancement d'un bruitage ................ 306
;    Les trois derniers cas depassent les ~210 cycles libres, de 44 a 96 cycles, sur 4 images par bruitage.
;    C'est sans danger ICI : la fin d'image deborde alors sur le debut de la ligne 0, et SonImage n'ecrit que
;    des registres de son, qui s'ecrivent a tout moment (la memoire video, elle, serait abimee). Les deux
;    economies possibles sont notees dans la demande de fusion de T56 : a voir avec T57, qui ajoutera le
;    moteur de musique dans la meme fin d'image.
;
;  Ses constantes : src/son.inc (inclus ici et nulle part ailleurs). Ses donnees : src/bruitages.asm.
;  Ses variables : les SECTION a la fin de ce fichier. Sa banque : BANQUE_SON (materiel.inc).
;  Nommer ses sections ROM Son_xxx : tools/budget.py les reconnait ainsi.
; ============================================================

INCLUDE "son.inc"

SECTION "Son_banque0", ROM0

EXPORT InitSon, SonImage, CmdSon, DemanderBruitage
EXPORT wSonDemande, wSonCoupe, wSonVoies, hSonTravail

; --- la place d'une voie dans wSonVoies (un emplacement de SONV_TAILLE octets par voie de bruitage) ---
DEF SONV_PAS    EQU 0   ; dw : adresse du prochain pas dans le bruitage (0 = la voie est libre)
DEF SONV_DUREE  EQU 2   ; db : images qui restent au pas en cours
DEF SONV_BASE   EQU 3   ; db : octet bas du 1er registre de la voie (les 4 registres se suivent)
DEF SONV_TAILLE EQU 4
DEF SONV_NB     EQU 2   ; deux emplacements : la voie 2 (a note) et la voie 4 (de bruit)

; InitSon
;   Allume la puce sonore et met le chantier a zero. Une fois, au demarrage (ecran eteint, interruptions
;   coupees, avant le premier ChargerEcran) : demarrage.asm l'appelle en dernier, apres avoir coupe rNR52.
;   Entree : aucune.  Sortie : ret ; modifie AF, B, HL.
InitSon:
    ; 1. allumer la puce AVANT tout le reste : puce eteinte, les autres registres sont ignores
    ld a, SON_ALLUME
    ldh [rNR52], a
    ld a, SON_VOLUME
    ldh [rNR50], a
    ld a, SON_COTES
    ldh [rNR51], a
    ; 2. les deux voies des bruitages se taisent (enveloppe a zero = la voie ne sort rien)
    xor a
    ldh [rNR22], a
    ldh [rNR42], a
    ; 3. les variables du chantier
    ld [wSonCoupe], a               ; on entend le son
    ldh [hSonTravail], a            ; rien a faire a la fin d'image
    ld hl, wSonVoies
    ld b, SONV_NB * SONV_TAILLE
.vider
    ld [hli], a
    dec b
    jr nz, .vider
    ld a, BRUIT_AUCUN
    ld [wSonDemande], a
    ; l'octet de base de chaque emplacement : il ne change plus
    ld a, LOW(rNR21)
    ld [wSonVoies + SONV_BASE], a
    ld a, LOW(rNR41)
    ld [wSonVoies + SONV_TAILLE + SONV_BASE], a
    jp InitMusique                  ; T57 : la musique est a l'arret (musique.asm) ; rend la main a l'appelant

; DemanderBruitage : demande que le bruitage numero A soit joue.
;   Le bruitage part a la prochaine fin d'image : on ne touche pas la puce ici, pour ne jamais ecrire dans
;   un registre au moment ou la fin d'image l'ecrit aussi. La routine est en banque 0 : appelable de partout.
;   Entree : a = BRUIT_xxx (un numero inconnu ne joue rien).
;   Sortie : ret ; ne modifie aucun registre.
;   UNE SEULE demande par image : la derniere gagne. Les priorites entre bruitages sont pour plus tard
;   (doc 06 partie 7, marche 6).
DemanderBruitage:
    ld [wSonDemande], a             ; la demande d'abord...
    push af
    ld a, 1
    ldh [hSonTravail], a            ; ...le drapeau ensuite (si l'image tombe entre les deux : une image de retard)
    pop af
    ret

; SonImage
;   Fait avancer le son d'une image. Appelee par InterruptionVBlank (interruptions.asm) UNE fois par image,
;   apres l'envoi des palettes ou de la file et le reglage de la fenetre, avant de lever hVBlank.
;   Entree : aucune.  Sortie : ret ; TOUS les registres rendus tels quels, banque de ROM rendue telle quelle.
SonImage:
    push af
    ldh a, [hSonTravail]
    and a
    jr nz, .travail
    ldh a, [hMusPhase]              ; T57 : la musique joue-t-elle (ou est-elle demandee) ?
    and a
    jr nz, .musique
    pop af                          ; ni son ni musique : 23 cycles comptes et on sort
    ret
.musique
    pop af
    jp MusiqueImage                 ; T57 : la musique rend tous les registres et fait le ret
.travail
    push bc
    push de
    push hl
    ldh a, [hBanque]
    push af                         ; la banque visible avant l'interruption, a remettre a la fin
    ld a, BANQUE_SON                ; les bruitages y vivent (src/bruitages.asm)
    call ChangerBanque
    call SonTravail
    pop af
    call ChangerBanque              ; on ne laisse jamais une autre banque visible
    pop hl
    pop de
    pop bc
    pop af
    jp MusiqueImage                 ; T57 : la musique joue APRES les bruitages (un bruitage prend sa voie d'abord)

; SonTravail : le travail d'une image, banque BANQUE_SON visible. Modifie tout.
SonTravail:
    ld a, [wSonCoupe]
    and a
    jr nz, SonTaire                 ; option « son coupe » : tout se tait, la demande est oubliee
    ; une demande en attente ?
    ld a, [wSonDemande]
    cp BRUIT_AUCUN
    jr z, .avancer
    ld hl, wSonDemande
    ld [hl], BRUIT_AUCUN            ; prise en compte
    call SonLancer
.avancer
    ld hl, wSonVoies
    call SonAvancer
    ld hl, wSonVoies + SONV_TAILLE
    call SonAvancer
    ; reste-t-il quelque chose a faire a la prochaine image ? (une voie occupee = un pas en cours)
    ld a, [wSonVoies + SONV_PAS]
    ld hl, wSonVoies + SONV_PAS + 1
    or [hl]
    ld hl, wSonVoies + SONV_TAILLE + SONV_PAS
    or [hl]
    inc hl
    or [hl]
    ldh [hSonTravail], a            ; 0 = la prochaine SonImage sortira en 17 cycles
    ret

; SonTaire : les deux voies des bruitages se taisent tout de suite, les emplacements redeviennent libres
; et plus rien n'est a faire. (La musique de T57 aura son propre reglage : voir le compte rendu de T56.)
SonTaire:
    xor a
    ldh [rNR22], a                  ; voie 2 : enveloppe a zero
    ldh [rNR42], a                  ; voie 4 : enveloppe a zero
    ldh [hSonTravail], a
    ld hl, wSonVoies
    ld b, SONV_NB
.voie
    ld [hl], a                      ; pointeur du pas a 0 : la voie est libre
    inc hl
    ld [hl], a
    inc hl
    ld [hl], a                      ; duree a 0
    inc hl
    inc hl                          ; on saute l'octet de base, qui ne change jamais
    dec b
    jr nz, .voie
    ld a, BRUIT_AUCUN
    ld [wSonDemande], a
    ret

; SonLancer : met le bruitage numero A dans l'emplacement de sa voie. Banque BANQUE_SON visible.
;   Un numero inconnu ne joue rien. Le premier pas part a cette image meme (duree a 0).
;   Modifie tout.
SonLancer:
    cp BRUIT_NB
    ret nc
    ld e, a
    ld d, 0
    ld hl, TableBruitages
    add hl, de
    add hl, de                      ; + 2 x le numero : une adresse par bruitage
    ld a, [hli]
    ld e, a
    ld a, [hl]
    ld d, a                         ; de = le bruitage
    ld a, [de]                      ; son premier octet : la voie
    inc de
    ld hl, wSonVoies                ; voie 2 -> le premier emplacement
    cp VOIE_NOTE
    jr z, .ranger
    ld hl, wSonVoies + SONV_TAILLE  ; toute autre voie (VOIE_BRUIT) -> le second
.ranger
    ld a, e
    ld [hli], a
    ld a, d
    ld [hli], a                     ; l'adresse du premier pas
    ld [hl], 0                      ; duree 0 : SonAvancer charge ce pas tout de suite
    ret

; SonAvancer : fait avancer d'une image l'emplacement dont l'adresse est dans HL. Banque BANQUE_SON visible.
;   Rien si la voie est libre. Sinon : un pas de moins ; quand le pas est fini, on ecrit le suivant
;   (les 4 registres de la voie d'un coup) ; quand le bruitage est fini, on REND la voie.
;   Modifie tout (HL compris).
SonAvancer:
    ld a, [hli]
    ld e, a
    ld a, [hli]
    ld d, a                         ; de = adresse du prochain pas
    or e
    ret z                           ; les deux octets a zero : la voie est libre
    ; hl pointe la duree
    ld a, [hl]
    and a
    jr z, .charger                  ; 0 : il faut charger un pas (debut du bruitage, ou pas fini)
    dec a
    ld [hl], a
    ret nz                          ; le pas en cours continue
.charger
    inc hl
    ld a, [hl]
    ld c, a                         ; c = octet bas du 1er registre de la voie ($FF00 + c)
    dec hl                          ; hl pointe de nouveau la duree
    ld a, [de]                      ; la duree du pas (0 = fin du bruitage)
    inc de
    and a
    jr z, .rendre
    ld [hl], a                      ; la nouvelle duree
    ld b, 4                         ; les 4 registres de la voie, dans l'ordre
.ecrire
    ld a, [de]
    inc de
    ldh [c], a
    inc c
    dec b
    jr nz, .ecrire
    ; ranger le pointeur sur le pas suivant
    dec hl
    ld [hl], d
    dec hl
    ld [hl], e
    ret
.rendre
    ; le bruitage est fini : enveloppe a zero (la voie se tait, son bit tombe dans rNR52) et voie libre
    inc c                           ; +1 = le registre d'enveloppe (rNR22 ou rNR42)
    xor a
    ldh [c], a
    ld [hld], a                     ; duree a 0
    ld [hld], a                     ; pointeur, octet haut
    ld [hl], a                      ; pointeur, octet bas -> la voie est libre
    ret

; CmdSon : commande de script `son N` (db parametre). Demande le bruitage N.
;   Entree : la banque du script est visible ; le curseur du script est juste apres l'octet de commande.
;   Sortie : retenue 0 = commande suivante (le script ne s'arrete pas pour attendre le son).
CmdSon:
    call ScriptOctet                ; a = le numero de bruitage
    call DemanderBruitage
    and a                           ; retenue 0
    ret

; ============================================================
;  Les variables du chantier S
; ============================================================

SECTION "VariablesSonHram", HRAM

; 0 = aucun bruitage en cours et aucune demande : SonImage sort tout de suite. En memoire rapide
; parce que c'est l'octet que la fin d'image lit a CHAQUE image.
hSonTravail: db

SECTION "VariablesSon", WRAM0

wSonDemande: db                         ; BRUIT_AUCUN, ou le numero demande (lu a la prochaine fin d'image)
wSonCoupe:   db                         ; option du joueur : 0 = on entend les bruitages, 1 = silence
wSonVoies:   ds SONV_NB * SONV_TAILLE   ; un emplacement par voie de bruitage : voie 2 puis voie 4

; T57 : le moteur de musique et ses morceaux (voies 1 et 3 a lui, voies 2 et 4 prêtées entre deux bruitages).
; Inclus ICI parce que main.asm est gele : un seul point d'accroche pour tout le chantier S.
INCLUDE "musique.asm"
