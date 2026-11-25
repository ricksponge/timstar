; ============================================================
;  Rejouer une mission ou un episode fini (ticket T37). Chantier G (episodes). Inclus par episode.asm (main.asm est gele).
;
;  CONTRAT (ce dont T42, la page « Episodes » du carnet, a besoin)
;
;    RejouerMission   A = le numero de la mission (M_xxx).
;    RejouerEpisode   A = le numero de l'episode (EP_xxx).
;      Entree : hors mission (wMissionEnCours = MISSION_AUCUNE), l'exploration visible, la boite et le carnet FERMES (comme
;               VoyageOuvrir, voyage.asm : le carnet se ferme avant, ces routines lancent un fondu de transition).
;      Sortie : retenue 0 = c'est parti : les drapeaux de la mission (de TOUTES les missions de l'episode) sont baisses, et
;               le heros part vers le depart de la mission : hEtat = ETAT_TRANSITION (fondu, nouvel ecran, retour a
;               l'exploration, par transition.asm). Une mission sans depart declare : on reste ou l'on est, rien ne bouge
;               a l'ecran que les personnages que les drapeaux font apparaitre ou disparaitre.
;               retenue 1 = REFUSE, rien n'a bouge : une mission est en cours ; le numero n'existe pas ; la mission n'a
;               pas de plage de drapeaux (donnees/missions : ligne « drapeaux ») ; la mission n'est pas finie (sa case de
;               wMissionEtapes n'est pas MISSION_FINIE) ; l'episode n'est pas fini (son bit de wEpisodesTermines), n'est pas
;               de l'aventure du personnage joue (wHerosJoue), n'a aucune mission ou en a une qui ne se rejoue pas.
;      Modifie tout. Le travail est en banque BANQUE_EPISODES (entree_lointaine : A, B, HL et la retenue passent intacts).
;
;    Ce que le rejeu fait, dans l'ordre :
;      1. Il retient d'ou l'on part : l'ecran, X, Y et le regard (wRejouerRetour). Pas de nouvel octet de sauvegarde : si la
;         console est eteinte pendant un rejeu, le retour est perdu et le coffre de la fin est un vrai coffre (une fois).
;      2. Il baisse les drapeaux de la plage de la mission, et seulement ceux-la (TableRejouer, fabriquee par tools/episodes.py
;         depuis les lignes « drapeaux premier dernier » de donnees/missions). Communs ou propres au personnage, comme la
;         mission les declare : les missions du jalon 1 (communes, PLAGE_JALON1) comme celles des aventures (propres).
;         Rien d'autre ne bouge : ni les autres drapeaux, ni les etapes des autres missions, ni les appreciations, ni les
;         episodes finis (wEpisodesTermines), ni l'episode en cours (wEpisodeEnCours).
;      3. Le joueur rejoue la mission avec ses scripts, tels quels (`mission`, `fin_mission`). L'appreciation gardee est la
;         MEILLEURE (CmdFinMission ne la baisse jamais).
;      4. A la fin (le joueur a vu le bilan et appuie sur A) : CoffreFinMission appelle RejouerFinMission, qui donne UN
;         JETON (CollJeton) au lieu d'un objet tire (decision de l'auteur, docs/v2/08 question 7 : on ne vide pas la pioche
;         en refaisant dix fois la mission la plus facile), montre le petit coffre de bois avec ce jeton, et, quand c'est la
;         derniere mission du rejeu, replace le heros ou il etait parti : le coffre recharge l'ecran (wEcranNum) et la place
;         du heros (hJoueurX/Y) qu'on lui a remis. Pas de fondu en plus, pas de deuxieme transition.
;      Un episode entier : les missions de sa liste, DANS L'ORDRE. Apres chacune, un jeton, et le heros est replace au
;      depart de la suivante (meme mecanisme) ; apres la derniere, a l'endroit d'ou l'on etait parti. Les scripts du carton
;      et de la scene de fin (contenu) ne sont PAS rejoues : seules les missions le sont.
;
;    RejouerFinMission : appelee par CoffreFinMission (une ligne), jamais par le carnet.
;      Entree : wFmMission = la mission qui vient de finir. Sortie : retenue 1 = c'etait un rejeu, le coffre-jeton a pris
;      la main (hEtat = ETAT_COFFRE) ; retenue 0 = non, le coffre normal continue. Modifie tout.
;
;  Les variables : wRejouerMission (la mission qu'on rejoue, MISSION_AUCUNE s'il n'y a pas de rejeu), wRejouerEpisode (l'episode
;  qu'on rejoue en entier, EPISODE_AUCUN sinon), wRejouerRetour (ecran, X, Y, regard).
;  Piege : un rejeu qu'on laisse en route (on ne reprend jamais la mission) garde son retour ; un nouvel appel le remplace
;  sans perdre le premier retour. Changer de personnage pendant un rejeu n'est pas prevu (T38) : le retour serait celui de l'autre.
; ============================================================

DEF RJ_NB      EQU 0     ; TableRejouer : nombre de drapeaux de la mission (0 = elle ne se rejoue pas)
DEF RJ_MOITIE  EQU 1     ; 0 = drapeaux communs, 1 = propres au personnage
DEF RJ_DEBUT   EQU 2     ; le decalage du premier drapeau dans sa moitie (0 a 255)
DEF RJ_ECRAN   EQU 3     ; l'ecran du depart (E_AUCUN : on reste ou l'on est)
DEF RJ_COL     EQU 4     ; la colonne de la case des pieds du heros
DEF RJ_LIGNE   EQU 5     ; sa ligne
DEF RJ_TAILLE  EQU 6
ASSERT RJ_LIGNE + 1 == RJ_TAILLE
ASSERT RJ_TAILLE == 6, "RejouerEntree multiplie par 6 a la main"

SECTION "Episode_rejouer_variables", WRAM0
wRejouerMission:  ds 1      ; la mission qu'on rejoue (MISSION_AUCUNE : aucun rejeu)
wRejouerEpisode:  ds 1      ; l'episode qu'on rejoue en entier (EPISODE_AUCUN : une mission seule)
wRejouerRetour:   ds 4      ; d'ou l'on est parti : ecran, X, Y, regard

SECTION "Episode_rejouer_banque0", ROM0

EXPORT RejouerInit, wRejouerMission, wRejouerEpisode, wRejouerRetour

; les trois entrees (6 octets chacune) : le corps est en banque BANQUE_EPISODES
entree_lointaine RejouerMission
entree_lointaine RejouerEpisode
entree_lointaine RejouerFinMission
entree_lointaine AbandonnerMission      ; CINQ-LIEUX : une mission laissee pour une autre (CmdMission, missions.asm)

; RejouerInit : au demarrage (InitEpisode). Aucun rejeu. Modifie AF.
RejouerInit:
    ld a, MISSION_AUCUNE
    ld [wRejouerMission], a
    ld a, EPISODE_AUCUN
    ld [wRejouerEpisode], a
    ret

SECTION "Episode_rejouer_corps", ROMX, BANK[BANQUE_EPISODES]

; RejouerEmpaqueter : ecrit le rejeu en cours dans wSauvePerso (SVP_REJEU_MISSION, SVP_REJEU_EPISODE : l'octet + 1, donc
; MISSION_AUCUNE et EPISODE_AUCUN, qui valent $FF, deviennent 0). S'il y a un rejeu, le retour prend la place de la position
; (SVP_ECRAN, SVP_X, SVP_Y, SVP_REGARD). Appelee par ChgEmpaqueter, apres la position. Modifie AF, HL.
RejouerEmpaqueter:
    ASSERT MISSION_AUCUNE == $FF && EPISODE_AUCUN == $FF
    ld a, [wRejouerMission]
    ld b, a
    inc a
    ld [wSauvePerso + SVP_REJEU_MISSION], a
    ld a, [wRejouerEpisode]
    inc a
    ld [wSauvePerso + SVP_REJEU_EPISODE], a
    ld a, b
    cp MISSION_AUCUNE
    ret z                       ; pas de rejeu : la position reste celle de l'endroit ou l'on est
    ld hl, wRejouerRetour
    ld a, [hli]
    ld [wSauvePerso + SVP_ECRAN], a
    ld a, [hli]
    ld [wSauvePerso + SVP_X], a
    ld a, [hli]
    ld [wSauvePerso + SVP_Y], a
    ld a, [hl]
    ld [wSauvePerso + SVP_REGARD], a
    ret

; RejouerDepaqueter : l'inverse. Entree : wSauvePerso lu, wRejouerMission et wRejouerEpisode deja remis a « aucun » (RejouerInit).
; Un rejeu dont la mission n'existe pas ou ne se rejoue pas, ou dont l'episode n'existe pas, est ignore (rien n'est pose).
; Le retour est la position du bloc. Modifie tout.
RejouerDepaqueter:
    ld a, [wSauvePerso + SVP_REJEU_MISSION]
    and a
    ret z                       ; pas de rejeu en cours
    dec a
    ld c, a
    call RejouerPossible        ; retenue 1 = le numero n'existe pas ou ne se rejoue pas (C est garde)
    ret c
    ld a, [wSauvePerso + SVP_REJEU_EPISODE]
    dec a                       ; 0 (une mission seule) devient EPISODE_AUCUN
    ld b, a
    cp EPISODE_AUCUN
    jr z, .poser
    cp NB_EPISODES
    ret nc                      ; un episode qui n'existe pas
.poser
    ld a, c
    ld [wRejouerMission], a
    ld a, b
    ld [wRejouerEpisode], a
    ld hl, wRejouerRetour
    ld a, [wSauvePerso + SVP_ECRAN]
    ld [hli], a
    ld a, [wSauvePerso + SVP_X]
    ld [hli], a
    ld a, [wSauvePerso + SVP_Y]
    ld [hli], a
    ld a, [wSauvePerso + SVP_REGARD]
    ld [hl], a
    ret

; RejouerEntree : C = numero de mission (plus petit que NB_MISSIONS) -> HL = son entree de TableRejouer. Modifie A, DE, HL.
RejouerEntree:
    ld l, c
    ld h, 0
    add hl, hl                  ; 2 x
    ld d, h
    ld e, l
    add hl, hl                  ; 4 x
    add hl, de                  ; 6 x (RJ_TAILLE)
    ld de, TableRejouer
    add hl, de
    ret

; AbandonnerMission (CINQ-LIEUX, 25 nov. 2026) : A = la mission qu'on LAISSE parce que le joueur en commence une autre (CmdMission).
; Elle redevient « jamais commencee » : ses drapeaux sont baisses (sa plage, TableRejouer : « pris » compris, donc son donneur la
; repropose), sa case de wMissionEtapes revient a 0. Son appreciation (wMissionNiveaux) ne bouge pas. Rien d'autre ne bouge.
; Plus aucune mission en cours ne peut donc BLOQUER les autres. Garde BC. Modifie AF, DE, HL.
AbandonnerMission_corps:
    push bc
    ld c, a
    cp MISSIONS_MAX
    jr nc, .fin
    call RejouerPossible        ; retenue 1 = pas de plage de drapeaux : seules les etapes sont remises a zero
    jr c, .etapes
    call RejouerEffacer
    ld a, 1
    ld [wScriptRecalcul], a     ; les personnages que ses drapeaux faisaient apparaitre sont a refaire (comme apres un `oter`)
.etapes
    ld hl, wMissionEtapes
    ld e, c
    ld d, 0
    add hl, de
    xor a
    ld [hl], a
.fin
    pop bc
    ret

; RejouerPossible : C = numero de mission. Retenue 0 = elle existe et se rejoue (HL = son entree) ; retenue 1 = non.
RejouerPossible:
    ld a, c
    cp NB_MISSIONS
    jr nc, .non
    call RejouerEntree
    ld a, [hl]                  ; RJ_NB
    and a
    jr z, .non
    and a                       ; retenue 0
    ret
.non
    scf
    ret

; RejouerEffacer : C = numero de mission qui se rejoue. Baisse chacun de ses drapeaux (et eux seuls). Garde C. Modifie tout sauf C.
RejouerEffacer:
    call RejouerEntree
    ld a, [hli]                 ; RJ_NB
    ld b, a
    ld a, [hli]                 ; RJ_MOITIE
    ld d, a
    ld e, [hl]                  ; RJ_DEBUT : le numero du premier
.boucle
    push bc
    push de
    ld a, e
    bit 0, d
    jr nz, .propre
    call OterDrapeau            ; A = numero commun ; modifie AF, BC, HL
    jr .suite
.propre
    call OterPropre             ; A = decalage propre
.suite
    pop de
    pop bc
    inc e
    dec b
    jr nz, .boucle
    ret

; RejouerDemarrer : C = la mission qu'on va rejouer, ses drapeaux sont deja baisses. Retient d'ou l'on part (sauf si un rejeu
; est deja en route : il garde son retour), note la mission, puis envoie le heros au depart. Modifie tout.
RejouerDemarrer:
    ld a, [wRejouerMission]
    cp MISSION_AUCUNE
    jr nz, .dejaEnRoute
    ld a, [wEcranNum]
    ld [wRejouerRetour], a
    ldh a, [hJoueurX]
    ld [wRejouerRetour + 1], a
    ldh a, [hJoueurY]
    ld [wRejouerRetour + 2], a
    ldh a, [hDirection]
    ld [wRejouerRetour + 3], a
.dejaEnRoute
    ld a, c
    ld [wRejouerMission], a
    call RejouerEntree
    ld de, RJ_ECRAN
    add hl, de
    ld a, [hli]                 ; l'ecran du depart
    ld b, a
    ld a, [hli]
    ld [wTrArrCol], a
    ld a, [hl]
    ld [wTrArrLigne], a
    ld a, b
    cp E_AUCUN
    jr z, .surPlace
    ld c, COTE_PORTE            ; comme une porte : les pieds du heros se posent sur la case, regard vers le bas
    jp LancerTransition         ; le fondu, le nouvel ecran, puis l'exploration (hEtat = ETAT_TRANSITION)
.surPlace
    jp RecalculerCollision      ; les drapeaux ont change : les personnages presents sont a refaire

; RejouerMission : voir le CONTRAT en tete de fichier. A = la mission. Retenue 1 = refuse.
RejouerMission_corps:
    ld c, a
    ld a, [wMissionEnCours]
    cp MISSION_AUCUNE
    jr nz, .refus               ; pas pendant une mission
    call RejouerPossible
    jr c, .refus
    ld hl, wMissionEtapes
    ld e, c
    ld d, 0
    add hl, de
    ld a, [hl]
    cp MISSION_FINIE
    jr nz, .refus               ; seulement une mission finie
    ld a, EPISODE_AUCUN
    ld [wRejouerEpisode], a
    call RejouerEffacer
    call RejouerDemarrer
    and a                       ; retenue 0 : c'est parti
    ret
.refus
    scf
    ret

; RejouerListe : D'apres wRejouerEpisode : HL = la liste des missions de l'episode (dans l'ordre), B = leur nombre. Modifie A, C, DE.
RejouerListe:
    ld a, [wRejouerEpisode]
    ld c, a
    call EpisodeAdresse
    ld a, [hli]                 ; EPI_NB_MISSIONS
    ld b, a
    ret                         ; HL = EPI_MISSIONS

; RejouerEpisode : voir le CONTRAT. A = le numero d'episode. Retenue 1 = refuse.
RejouerEpisode_corps:
    ld c, a
    cp NB_EPISODES
    jr nc, .refus               ; pas d'episode a ce numero
    ld a, [wMissionEnCours]
    cp MISSION_AUCUNE
    jr nz, .refus
    ld a, c
    rlca
    rlca
    rlca
    and %00000111               ; numero / 32 = le heros (comme EpisodeEntrer)
    ld b, a
    ld a, [wHerosJoue]
    cp b
    jr nz, .refus               ; l'episode d'une autre aventure
    ; son bit de wEpisodesTermines : il doit etre leve
    ld a, c
    and EPISODE_RANGS_MAX - 1
    ld b, a                     ; B = le bit (0 a 31)
    srl a
    srl a
    srl a
    ld e, a
    ld d, 0
    ld hl, wEpisodesTermines
    add hl, de
    ld d, [hl]                  ; l'octet
    ld a, b
    and 7
    jr z, .teste
.decaler
    srl d
    dec a
    jr nz, .decaler
.teste
    bit 0, d
    jr z, .refus                ; l'episode n'est pas fini
    ; la liste : au moins une mission, et chacune se rejoue
    ld a, c
    ld [wRejouerEpisode], a
    call RejouerListe
    ld a, b
    and a
    jr z, .refusEpisode
.verifier
    ld a, [hli]
    push hl
    push bc
    ld c, a
    call RejouerPossible
    pop bc
    pop hl
    jr c, .refusEpisode
    dec b
    jr nz, .verifier
    ; tout va bien : on baisse les drapeaux de chaque mission de la liste
    call RejouerListe
.effacer
    ld a, [hli]
    push hl
    push bc
    ld c, a
    call RejouerEffacer
    pop bc
    pop hl
    dec b
    jr nz, .effacer
    call RejouerListe
    ld c, [hl]                  ; la premiere mission
    call RejouerDemarrer
    and a                       ; retenue 0 : c'est parti
    ret
.refusEpisode
    ld a, EPISODE_AUCUN         ; on ne laisse pas un episode a moitie annonce
    ld [wRejouerEpisode], a
.refus
    scf
    ret

; RejouerPlacer : C = une mission qui se rejoue. Le coffre qui va recharger l'ecran le fera au depart de cette mission
; (wEcranNum, hJoueurX, hJoueurY, regard vers le bas : comme PlacerHeros pour une porte). Sans depart : rien ne change.
RejouerPlacer:
    call RejouerEntree
    ld de, RJ_ECRAN
    add hl, de
    ld a, [hli]
    cp E_AUCUN
    ret z
    ld [wEcranNum], a
    ld a, [hli]                 ; la colonne
    add a
    add a
    add a                       ; 8 x colonne
    sub 4
    jr nc, .xPositif
    xor a
.xPositif
    cp X_MAX + 1
    jr c, .xBorne
    ld a, X_MAX
.xBorne
    ldh [hJoueurX], a
    ld a, [hl]                  ; la ligne
    add a
    add a
    add a
    sub 8
    jr nc, .yPositif
    xor a
.yPositif
    cp Y_MAX + 1
    jr c, .yBorne
    ld a, Y_MAX
.yBorne
    ldh [hJoueurY], a
    ld a, DIR_BAS
    ldh [hDirection], a
    ret

; RejouerSuivante : la mission qui suit wFmMission dans l'episode qu'on rejoue. Retenue 0 = C = son numero ; retenue 1 = il n'y en a pas.
RejouerSuivante:
    call RejouerListe
    ld a, [wFmMission]
    ld d, a
.cherche
    ld a, [hli]
    dec b
    cp d
    jr z, .trouvee
    ld a, b
    and a
    jr nz, .cherche
    scf
    ret
.trouvee
    ld a, b
    and a
    jr z, .derniere             ; elle etait la derniere de la liste
    ld c, [hl]
    and a                       ; retenue 0
    ret
.derniere
    scf
    ret

; RejouerFinMission : voir le CONTRAT. Retenue 1 = un jeton, le coffre a pris la main.
RejouerFinMission_corps:
    ld a, [wRejouerMission]
    cp MISSION_AUCUNE
    jr z, .pasUnRejeu
    ld b, a
    ld a, [wFmMission]
    cp b
    jr nz, .pasUnRejeu          ; une autre mission que celle qu'on rejoue : un vrai coffre
    call CollJeton              ; un jeton, jamais un objet : la pioche reste pleine
    ld a, [wRejouerEpisode]
    cp EPISODE_AUCUN
    jr z, .retour
    call RejouerSuivante
    jr c, .retour               ; la derniere mission de l'episode
    ld a, c
    ld [wRejouerMission], a     ; la suivante est la mission qu'on rejoue maintenant
    call RejouerPlacer          ; ... et le coffre rechargera l'ecran de son depart
    jr .coffre
.retour
    ld hl, wRejouerRetour       ; on revient ou l'on etait : le coffre rechargera cet ecran, a cette place
    ld a, [hli]
    ld [wEcranNum], a
    ld a, [hli]
    ldh [hJoueurX], a
    ld a, [hli]
    ldh [hJoueurY], a
    ld a, [hl]
    ldh [hDirection], a
    ld a, MISSION_AUCUNE
    ld [wRejouerMission], a
    ld a, EPISODE_AUCUN
    ld [wRejouerEpisode], a
.coffre
    ld a, COFFRE_BOIS
    ld [wCoffreSorte], a        ; le petit coffre de bois (LancerCoffre ne change pas la couleur)
    ld a, COFFRE_JETON
    call LancerCoffre           ; hEtat = ETAT_COFFRE, wCoffreRetour = ETAT_EXPLORATION
    ld a, ETAT_SCRIPT
    ld [wCoffreRetour], a       ; comme CoffreFinMission : le script reprend la main
    scf
    ret
.pasUnRejeu
    and a
    ret
