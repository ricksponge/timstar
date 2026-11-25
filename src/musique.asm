; ============================================================
;  Musique : le moteur et ses morceaux (ticket T57). Chantier S (son).
;  Inclus par src/son.asm (main.asm est gele) : il voit donc son.inc et wSonVoies.
;
;  CE QUE FAIT LE MOTEUR
;    Un morceau, ce sont 4 FLUX de notes, un par voie de la puce : melodie (voie 1), accompagnement (voie 2),
;    basse (voie 3), percussions (voie 4). Un flux est une suite de paires `note, longueur` ; la longueur se
;    compte en PAS de MUS_TEMPO images (8 images = un pas = 0,13 seconde). Le flux finit par $FF (MUS_BOUCLE) : le morceau
;    reboucle ; ou par $FE (MUS_FINI, ticket INTRO-MUSIQUE, ligne « sans_boucle » du fichier) : la voie se tait pour de bon et
;    ne lit plus rien. Les 4 flux d'un morceau ont la meme duree (tools/musiques.py le verifie).
;    Les morceaux sont ecrits dans donnees/musiques/*.txt ; tools/musiques.py en fait build/donnees/musique_donnees.inc.
;
;  UN PAS, UNE VOIE A LA FOIS
;    MusiqueImage est appelee par SonImage a chaque fin d'image. Les 8 images d'un pas : les images 1 a 4 font
;    avancer la voie 1, 2, 3, 4 (une voie par image : le travail est etale), les images 5 a 8 ne font que compter.
;    Une voie est donc en retard de 0 a 3 images sur la voie 1 : on ne l'entend pas.
;
;  QUI A DROIT A QUELLE VOIE (doc 06 partie 5, et T56)
;    Voies 1 et 3 : a la musique seule. Voies 2 et 4 : aux bruitages d'abord. Quand un bruitage occupe la voie
;    (wSonVoies : pointeur de pas non nul), la musique n'ecrit RIEN dedans mais compte quand meme ses pas ; elle
;    note « voie cedee ». Au premier pas ou la voie est libre, la musique REPREND sa voie : elle rejoue la note
;    en cours (meme au milieu d'une note). Il faut donc au plus un pas (8 images) pour la reprendre.
;    Pareil pour wSonCoupe : option « son coupe » = la musique se tait, et revient quand on la remet.
;
;  LE TEMPS (mesure : voir la demande de fusion de T57)
;    Pas de musique : 4 cycles de plus que T56 (le jp). Musique qui joue, image d'attente : une trentaine de cycles.
;    Image qui fait avancer une voie : change la banque (46 cycles) puis ecrit au plus 5 registres.
;    Tout est ecrit dans des registres de son : cela peut deborder sur le debut de l'image suivante sans danger.
;
;  CHARGER UN MORCEAU : rien ne sonne. MusCharger fait taire les voies, puis ecrit l'onde de la voie 3 (qui exige
;    une voie 3 eteinte), puis remet les 4 flux au debut. Le premier son part a l'image suivante.
;
;  POUR LES AUTRES TICKETS
;    LancerMusique : a = numero de morceau (MUS_xxx de musique_donnees.inc), ou MUS_ARRET pour se taire.
;    Commande de script `musique N` : meme chose (CmdMusique, ci-dessous).
;    Le morceau continue d'un ecran a l'autre : rien dans le jeu ne l'arrete, sauf cette demande (ou sa propre fin, s'il est sans boucle).
;    QUI LA DEMANDE (INTRO-MUSIQUE, 25 novembre 2026 : la musique n'a lieu qu'a trois moments, partout ailleurs silence) :
;      titre.asm   TiCommencer : MUS_TITRE (boucle) ; TiSortir : MUS_ARRET quand le titre finit
;      intro.asm   InCharger : MUS_INTRO (une fois) ; InPasser : MUS_ARRET (B, Start, dernier A)
;      carnet/page6.asm   P6TresorEntrer : MUS_FIN (une fois) ; P6TresorSortir : MUS_ARRET (l'ecran du tresor se ferme)
;    Un ticket qui ajoute de la musique ailleurs change cette regle de l'auteur : il demande d'abord.
;    LCD eteint (chargement d'un ecran) : pas d'interruption, la musique attend (la note qui sonne continue).
;
;  Nommer ses sections ROM Son_xxx : tools/budget.py les reconnait ainsi.
; ============================================================

; Les numeros de morceaux (MUS_xxx, MUS_NB) : fabriques par tools/musiques.py, un seul endroit.
INCLUDE "musique_numeros.inc"

EXPORT LancerMusique, InitMusique, MusiqueImage, CmdMusique
EXPORT wMusDemande, wMusMorceau, wMusCanal, hMusPhase

DEF MUS_TEMPO     EQU 8      ; images par pas (60 images = 1 seconde)
DEF MUS_ARRET     EQU $FF    ; LancerMusique : se taire
DEF MUS_BOUCLE    EQU $FF    ; dans un flux : retour au debut
DEF MUS_FINI      EQU $FE    ; dans un flux : fin SANS boucle (INTRO-MUSIQUE) : la voie se tait pour de bon (tools/musiques.py : « sans_boucle »)

; hMusPhase : ou on en est dans le pas
DEF MUS_PHASE_ARRET   EQU 0      ; pas de musique
DEF MUS_PHASE_DEMANDE EQU $FF    ; un morceau (ou l'arret) est demande : MusCharger le prendra
;                                ; 1 a MUS_TEMPO : numero de l'image dans le pas

; l'etat d'un canal dans wMusCanal (MUSC_TAILLE octets par voie : voie 1, 2, 3, 4)
DEF MUSC_PTR    EQU 0    ; dw : prochain evenement du flux (0 = voie inutilisee par ce morceau)
DEF MUSC_PAS    EQU 2    ; db : pas qui restent a la note en cours
DEF MUSC_NOTE   EQU 3    ; db : la note en cours (0 = silence ; pour la voie 4 : le numero de percussion)
DEF MUSC_CEDEE  EQU 4    ; db : 1 = la voie n'etait pas a nous au dernier pas (bruitage ou son coupe)
DEF MUSC_TAILLE EQU 8    ; (3 octets de reserve : les adresses se calculent par decalage)
DEF MUS_NB_VOIES EQU 4

; l'en-tete d'un morceau (src/musique.asm lit, tools/musiques.py ecrit) : 4 voies de 4 octets, puis l'onde
;   db r1      voies 1 et 2 : timbre (rNR11/rNR21) ; voie 3 : volume (rNR32) ; voie 4 : inutilise
;   db r2      voies 1 et 2 : enveloppe (rNR12/rNR22) ; voies 3 et 4 : inutilise
;   dw flux    adresse du flux, 0 si la voie ne joue pas
;   puis 16 octets : l'onde de la voie 3
DEF MUSH_VOIE   EQU 4
DEF MUSH_ONDE   EQU 16
DEF MUSH_FLUX   EQU 2    ; place du pointeur de flux dans l'en-tete d'une voie

SECTION "Son_musique_banque0", ROM0

; InitMusique : la musique est a l'arret. Appelee par InitSon, une fois, au demarrage.
;   Sortie : ret ; modifie AF.
InitMusique:
    xor a
    ldh [hMusPhase], a
    ld [wMusMorceau], a
    ld [wMusMorceau + 1], a
    ld a, MUS_ARRET
    ld [wMusDemande], a
    ret

; LancerMusique : demande le morceau numero A (ou MUS_ARRET pour se taire).
;   Le morceau est pris a la prochaine fin d'image : on ne touche pas la puce ici.
;   Entree : a = MUS_xxx.  Sortie : ret ; ne modifie aucun registre. Appelable de partout (banque 0).
LancerMusique:
    ld [wMusDemande], a             ; le numero d'abord...
    push af
    ld a, MUS_PHASE_DEMANDE
    ldh [hMusPhase], a              ; ...le drapeau ensuite
    pop af
    ret

; CmdMusique : commande de script `musique N` (db parametre). Lance le morceau N (255 = silence).
;   Entree : la banque du script est visible ; le curseur du script est juste apres l'octet de commande.
;   Sortie : retenue 0 = commande suivante.
CmdMusique:
    call ScriptOctet                ; a = le numero de morceau
    call LancerMusique
    and a                           ; retenue 0
    ret

; MusiqueImage
;   Fait avancer la musique d'une image. Appelee EN FIN de SonImage (par jp : son ret est le ret de SonImage).
;   Entree : aucune.  Sortie : ret ; TOUS les registres rendus tels quels, banque de ROM rendue telle quelle.
MusiqueImage:
    push af
    ldh a, [hMusPhase]
    and a
    jr z, .rien                     ; pas de musique : on sort
    cp MUS_PHASE_DEMANDE
    jr z, .demande
    cp MUS_NB_VOIES + 1
    jr nc, .compter                 ; images 5 a 8 du pas : rien a ecrire
    ; image 1 a 4 : la voie (a - 1) avance d'un pas
    push bc
    push de
    push hl
    ld b, a                         ; b = numero d'image (1 a 4)
    ldh a, [hBanque]
    push af                         ; la banque visible avant, a remettre (si MusVoie en a eu besoin)
    ld a, b
    dec a
    call MusVoie                    ; elle ouvre BANQUE_MUSIQUE elle-meme, seulement si elle lit des donnees
    pop bc
    ldh a, [hBanque]
    cp b
    ld a, b
    call nz, ChangerBanque          ; une autre banque est visible : on remet celle d'avant
    pop hl
    pop de
    pop bc
.compter
    ldh a, [hMusPhase]
    inc a
    cp MUS_TEMPO + 1
    jr c, .noter
    ld a, 1                         ; le pas est fini : on recommence a l'image 1
.noter
    ldh [hMusPhase], a
.rien
    pop af
    ret
.demande
    push bc
    push de
    push hl
    ldh a, [hBanque]
    push af
    ld a, BANQUE_MUSIQUE
    call ChangerBanque
    call MusCharger
    pop af
    call ChangerBanque
    pop hl
    pop de
    pop bc
    pop af
    ret

; MusOuvrir : rend visible BANQUE_MUSIQUE si elle ne l'est pas deja. Ne change aucun autre registre que AF.
MusOuvrir:
    ldh a, [hBanque]
    cp BANQUE_MUSIQUE
    ret z
    ld a, BANQUE_MUSIQUE
    jp ChangerBanque

; MusVoie : fait avancer d'un pas la voie A (0 a 3). Modifie tout. Elle ouvre BANQUE_MUSIQUE (MusOuvrir) quand elle lit
;   un flux ou ecrit une note ; un pas qui continue ne touche aucune banque (le cas de 7 pas sur 8).
MusVoie:
    ld c, a                         ; c = la voie (0 a 3)
    add a, a
    add a, a
    add a, a                        ; x MUSC_TAILLE (8)
    ld e, a
    ld d, 0
    ld hl, wMusCanal
    add hl, de                      ; hl = l'etat de la voie
    ld a, [hli]
    ld e, a
    ld a, [hli]
    ld d, a                         ; de = prochain evenement du flux ; hl pointe MUSC_PAS
    or e
    ret z                           ; pointeur a 0 : ce morceau n'utilise pas cette voie
    ld b, 0                         ; b = 1 si une nouvelle note commence a ce pas
    dec [hl]
    jr nz, .memeNote
    ; --- la note est finie : evenement suivant (les donnees sont en banque BANQUE_MUSIQUE) ---
    call MusOuvrir
    ld a, [de]
    cp MUS_FINI
    jr z, .fini
    cp MUS_BOUCLE
    jr nz, .lire
    push hl                         ; fin du flux : retour au debut, dont l'adresse est dans l'en-tete du morceau
    ld a, [wMusMorceau]
    ld l, a
    ld a, [wMusMorceau + 1]
    ld h, a
    ld a, c
    add a, a
    add a, a                        ; 4 octets par voie
    add a, MUSH_FLUX
    ld e, a
    ld d, 0
    add hl, de
    ld a, [hli]
    ld e, a
    ld a, [hl]
    ld d, a                         ; de = debut du flux
    pop hl
.lire
    ld a, [de]
    inc de
    inc hl
    ld [hl], a                      ; MUSC_NOTE : la nouvelle note
    dec hl
    ld a, [de]
    inc de
    ld [hld], a                     ; MUSC_PAS : sa longueur
    ld [hl], d                      ; MUSC_PTR, octet haut
    dec hl
    ld [hl], e                      ; MUSC_PTR, octet bas
    inc hl
    inc hl                          ; hl pointe MUSC_PAS de nouveau
    ld b, 1
    jr .memeNote
.fini                               ; INTRO-MUSIQUE : fin sans boucle. La voie ne lira plus rien (pointeur a 0) et passe au silence.
    dec hl
    xor a
    ld [hld], a                     ; MUSC_PTR, octet haut = 0
    ld [hl], a                      ; MUSC_PTR, octet bas = 0 : MusVoie sortira tout de suite aux pas suivants
    inc hl
    inc hl
    inc hl
    ld [hl], a                      ; MUSC_NOTE = 0 : silence
    dec hl                          ; hl pointe MUSC_PAS de nouveau
    ld b, 1                         ; « nouvelle note » : le silence s'ecrit dans la voie
.memeNote
    inc hl                          ; hl pointe MUSC_NOTE
    ld a, [hli]
    ld e, a                         ; e = la note en cours ; hl pointe MUSC_CEDEE
    ; --- la voie est-elle a nous ? d <> 0 : un bruitage la tient ---
    ld d, 0
    ld a, c
    dec a
    jr z, .voie2
    cp 2
    jr nz, .coupe                   ; voies 1 et 3 : jamais prises par un bruitage
    ld a, [wSonVoies + SONV_TAILLE + SONV_PAS]      ; voie 4 : le second emplacement de bruitage
    ld d, a
    ld a, [wSonVoies + SONV_TAILLE + SONV_PAS + 1]
    or d
    ld d, a
    jr .coupe
.voie2
    ld a, [wSonVoies + SONV_PAS]                    ; voie 2 : le premier emplacement
    ld d, a
    ld a, [wSonVoies + SONV_PAS + 1]
    or d
    ld d, a
.coupe
    ld a, d
    and a
    jr nz, .cedee                   ; un bruitage tient la voie : on n'y touche pas
    ld a, [wSonCoupe]
    and a
    jr z, .libre
    ld [hl], 1                      ; son coupe : voie cedee, et on la fait taire
    ld e, 0
    call MusOuvrir
    jr MusEcrire
.libre
    ld a, b
    or [hl]                         ; nouvelle note, ou voie a reprendre ?
    ret z                           ; non : cas le plus courant, aucune banque touchee
    ld [hl], 0                      ; la voie est a nous
    call MusOuvrir
    jr MusEcrire
.cedee
    ld [hl], 1
    ret

; MusEcrire : ecrit la note E (0 = silence) sur la voie C (0 a 3), avec les reglages de l'en-tete du morceau.
;   Banque BANQUE_MUSIQUE visible. Modifie tout.
MusEcrire:
    ld a, [wMusMorceau]
    ld l, a
    ld a, [wMusMorceau + 1]
    ld h, a
    ld a, c
    add a, a
    add a, a                        ; 4 octets par voie
    ld d, 0
    ld b, a
    ld a, l
    add a, b
    ld l, a
    jr nc, .entete
    inc h
.entete
    ld a, [hli]
    ld b, a                         ; b = r1 (timbre, ou volume de la voie 3)
    ld a, [hl]
    ld d, a                         ; d = r2 (enveloppe)
    ld a, c
    cp 3
    jr z, .percussion
    ld a, e
    and a
    jr z, .silence
    ld l, e                         ; hauteur : 2 octets par note dans TableHauteurs
    ld h, 0
    add hl, hl
    ld de, TableHauteurs
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a                         ; hl = la hauteur (11 bits)
    ld a, c
    and a
    jr z, .voie1
    dec a
    jr z, .voie2
    ; voie 3 : onde
    ld a, $80
    ldh [rNR30], a                  ; allumee
    xor a
    ldh [rNR31], a
    ld a, b
    ldh [rNR32], a                  ; volume
    ld a, l
    ldh [rNR33], a
    ld a, h
    or $80
    ldh [rNR34], a                  ; declenche la note
    ret
.voie1
    ld a, b
    ldh [rNR11], a
    ld a, d
    ldh [rNR12], a
    ld a, l
    ldh [rNR13], a
    ld a, h
    or $80
    ldh [rNR14], a
    ret
.voie2
    ld a, b
    ldh [rNR21], a
    ld a, d
    ldh [rNR22], a
    ld a, l
    ldh [rNR23], a
    ld a, h
    or $80
    ldh [rNR24], a
    ret
.silence
    xor a
    ld b, a
    ld a, c
    and a
    jr z, .tairev1
    dec a
    jr z, .tairev2
    ld a, b
    ldh [rNR30], a                  ; voie 3 : DAC eteint
    ret
.tairev1
    ldh [rNR12], a
    ret
.tairev2
    ldh [rNR22], a
    ret
.percussion
    ld a, e
    and a
    jr z, .tairev4
    ld l, e                         ; 2 octets par percussion dans TablePercMusique : enveloppe, bruit
    ld h, 0
    add hl, hl
    ld de, TablePercMusique
    add hl, de
    xor a
    ldh [rNR41], a
    ld a, [hli]
    ldh [rNR42], a
    ld a, [hl]
    ldh [rNR43], a
    ld a, $80
    ldh [rNR44], a
    ret
.tairev4
    xor a
    ldh [rNR42], a
    ret

; MusCharger : prend la demande (wMusDemande) : fait taire la musique, puis met le morceau en place.
;   Rien ne sonne pendant le chargement : toutes les voies de la musique sont eteintes AVANT qu'on touche a l'onde.
;   Un numero inconnu, ou MUS_ARRET : on se tait et la musique s'arrete.
;   Banque BANQUE_MUSIQUE visible. Modifie tout.
MusCharger:
    xor a
    ldh [rNR12], a                  ; voie 1 : enveloppe a zero = elle se tait
    ldh [rNR10], a                  ; voie 1 : pas de glissement
    ldh [rNR30], a                  ; voie 3 : eteinte (necessaire pour ecrire l'onde)
    ld a, [wSonVoies + SONV_PAS]    ; voies 2 et 4 : on ne coupe pas un bruitage en cours
    ld hl, wSonVoies + SONV_PAS + 1
    or [hl]
    jr nz, .voie4
    xor a
    ldh [rNR22], a
.voie4
    ld a, [wSonVoies + SONV_TAILLE + SONV_PAS]
    ld hl, wSonVoies + SONV_TAILLE + SONV_PAS + 1
    or [hl]
    jr nz, .numero
    xor a
    ldh [rNR42], a
.numero
    ld a, [wMusDemande]
    cp MUS_NB
    jr nc, .arret                   ; MUS_ARRET, ou un numero qu'on ne connait pas
    ld e, a
    ld d, 0
    ld hl, TableMusiques
    add hl, de
    add hl, de                      ; 2 octets par morceau
    ld a, [hli]
    ld h, [hl]
    ld l, a                         ; hl = l'en-tete du morceau
    ld a, l
    ld [wMusMorceau], a
    ld a, h
    ld [wMusMorceau + 1], a
    push hl
    ld de, MUS_NB_VOIES * MUSH_VOIE ; l'onde suit les 4 voies
    add hl, de
    ld de, $FF30                    ; la memoire d'onde de la puce (16 octets)
    ld b, MUSH_ONDE
.onde
    ld a, [hli]
    ld [de], a
    inc de
    dec b
    jr nz, .onde
    pop hl
    ld de, wMusCanal
    ld b, MUS_NB_VOIES
.voie
    inc hl
    inc hl                          ; on saute r1 et r2
    ld a, [hli]
    ld [de], a                      ; MUSC_PTR bas
    inc de
    ld a, [hli]
    ld [de], a                      ; MUSC_PTR haut
    inc de
    ld a, 1
    ld [de], a                      ; MUSC_PAS = 1 : le premier pas lira tout de suite le premier evenement
    inc de
    xor a
    ld [de], a                      ; MUSC_NOTE
    inc de
    ld [de], a                      ; MUSC_CEDEE
    inc de
    inc de
    inc de
    inc de                          ; les 3 octets de reserve
    dec b
    jr nz, .voie
    ld a, 1
    ldh [hMusPhase], a              ; la musique commence a l'image suivante
    ret
.arret
    xor a
    ldh [hMusPhase], a
    ret

; ============================================================
;  Les variables du chantier S, partie musique
; ============================================================

SECTION "VariablesMusiqueHram", HRAM

hMusPhase:  db                          ; voir MUS_PHASE_xxx. 0 = pas de musique : MusiqueImage sort tout de suite

SECTION "VariablesMusique", WRAM0

wMusDemande: db                         ; le morceau demande (lu quand hMusPhase = MUS_PHASE_DEMANDE)
wMusMorceau: dw                         ; l'adresse de l'en-tete du morceau qui joue (banque BANQUE_MUSIQUE)
wMusCanal:   ds MUS_NB_VOIES * MUSC_TAILLE   ; l'etat de chaque voie : voir MUSC_xxx

; ============================================================
;  Les donnees : les morceaux, les hauteurs, les percussions (fabriques par tools/musiques.py)
; ============================================================

SECTION "Son_musique_donnees", ROMX, BANK[BANQUE_MUSIQUE]

EXPORT TableMusiques, TableHauteurs, TablePercMusique

INCLUDE "musique_donnees.inc"
