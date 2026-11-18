; ============================================================
;  Saisons et moments de la journee (ticket T52 ; T53 y ajoutera le jour de la semaine)
;  Chantier M (temps).
;
;  CONTRAT
;   - Ce fichier ne dessine rien et n'ecrit JAMAIS en memoire video. Il change des COULEURS : les deux copies de
;     travail wPalDecor et wPalPersos (variables.inc), puis demande leur envoi par la porte d'entree des palettes
;     (DemanderPalettes, video.asm : l'interruption de fin d'image les envoie). Les tuiles, les blocs et la
;     collision d'un ecran ne dependent ni de la saison ni du moment.
;   - Entree 1, au chargement d'un ecran : `AppliquerTemps`, appelee par ChargerEcran (ecran.asm, UNE ligne) juste
;     apres qu'il a copie les palettes de l'ecran. Elle garde cette copie de jour et d'automne (wTempsBase), puis
;     met dans wPalDecor / wPalPersos les couleurs de la saison et du moment courants. Elle ne demande pas l'envoi :
;     l'appelant du chargement s'en charge, comme avant.
;   - Entree 2, les commandes de script : `moment N` (CmdMoment) et `saison N` (CmdSaison). Elles posent la valeur,
;     la gardent dans la sauvegarde (voir plus bas), recalculent les palettes depuis wTempsBase et les envoient.
;     Elles ne rechargent PAS l'ecran : les personnages croises (croisements.asm) ne changent qu'au rechargement.
;   - Sortie : l'ecran, ses palettes et sa collision. Rien n'est laisse derriere soi : pas d'etat, pas de fenetre.
;   - Touches : aucune.
;
;  OU SONT LES VALEURS (aucun octet de sauvegarde ajoute)
;   - la saison : wSauvePerso + SVP_SAISON (sauvegarde.inc) : c'est la variable elle-meme, une saison par personnage ;
;   - le moment : wCroisementsMoment (croisements.asm : le nom date de T50, dont les tests l'ecrivent), recopie dans
;     wSauvePerso + SVP_SAISON + 1 par la commande `moment`. Au premier chargement d'un ecran avec un personnage
;     (et a chaque changement de personnage), AppliquerTemps relit cet octet de la sauvegarde.
;   - les numeros : saisons.inc. Les couleurs : donnees/saisons/ (fabrique par tools/saisons.py).
;
;  COMMENT ON CALCULE (pour une couleur de 5+5+5 bits)
;   1. la saison, sur les palettes de decor 0, 2 et 6 seulement : si la couleur est dans la liste de la saison, elle
;      est remplacee ;
;   2. le moment (soir, nuit), sur les palettes de decor 0 a 6 (jamais la 7, l'interface) et sur toutes celles des
;      personnages : une couleur citee en exception est remplacee ou gardee, sinon chaque composante passe par une
;      table de 32 octets. Une nuit d'hiver : la saison d'abord, la formule ensuite.
;
;  LE REPOS ET LE JOUR DE LA SEMAINE (T53)
;   - SeReposer : l'ENTREE du repos. Entree : aucune. Sortie : retenue 0 = fait, retenue 1 = REFUSE (un episode ou une
;     mission est en cours : rien n'est touche). Fait : le moment avance d'un cran (matin, jour, soir, nuit) ; apres la
;     nuit on passe au MATIN du jour suivant (le compteur de jour, SVC_JOUR, avance d'un cran et boucle sur JOUR_NB = 7).
;     Le moment est gardé aux deux endroits (wCroisementsMoment et wSauvePerso + SVP_SAISON + 1), l'ecran est
;     RECHARGE sur place par un fondu (les personnages croises changent avec le moment, les couleurs aussi), puis la
;     partie est gardee (SauverPartie : le jour et le moment se retrouvent apres extinction). Dure environ 25 images, sans
;     rendre la main. Hors episode seulement : « le compteur n'avance qu'en promenade libre ».
;   - EssayerSeReposer : la FACON de l'appeler. A, en exploration, sur la case du point de retour du personnage joue
;     (TablePointsRetour de changement.asm, a moins d'une case pres) et sans habitant a qui parler : SeReposer. Appelee
;     par EssayerParler (fin de EssayerParler_corps, script.asm : UNE ligne). Sortie : retenue 1 = on s'est repose.
;   - JourCourant : A = le jour de la semaine (JOUR_) : celui que l'episode en cours impose (TableEpisodesJour, fabriquee
;     par tools/episodes.py depuis la ligne `jour` de donnees/episodes/), sinon le compteur commun SVC_JOUR.
;     Le compteur n'est JAMAIS change par un episode : c'est la lecture qui choisit.
;
;  Ses variables : une SECTION a la fin. Ses numeros : saisons.inc. Sa banque : BANQUE_TEMPS (materiel.inc).
;  Banque 0 : seulement les quatre entrees ; le reste est en banque BANQUE_TEMPS.
; ============================================================

INCLUDE "saisons.inc"

; les valeurs de saisons.inc qui doivent rester celles de la table de presence (croisements.asm)
ASSERT MOMENT_MATIN == CRO_MATIN && MOMENT_JOUR == CRO_JOUR && MOMENT_SOIR == CRO_SOIR

SECTION "Saisons_banque0", ROM0

EXPORT InitTemps, CmdMoment, CmdSaison, AppliquerTemps
EXPORT wTempsArg, wTempsPret, wTempsBase
EXPORT SeReposer, EssayerSeReposer, JourCourant, TempsReposer, TempsSurRetour, wTempsRefus, wTempsJour, wTempsRetour

; InitTemps
;   Entree : aucune (une fois, au demarrage : ecran eteint, interruptions coupees, avant le premier ChargerEcran).
;   Sortie : retour avec ret ; modifie tout. Met a zero les variables du chantier (le moment : le matin, la saison :
;   l'automne, sont deja a zero : wCroisementsMoment est remis a zero par InitCroisements, la saison est dans la
;   sauvegarde).
InitTemps:
    xor a
    ld [wTempsPret], a
    ld [wTempsHeros], a
    ld [wTempsArg], a
    ld [wTempsRefus], a
    ld [wTempsJour], a
    ret

; AppliquerTemps : appelee par ChargerEcran apres la copie des palettes. Entree : aucune. Sortie : ret ; modifie tout.
AppliquerTemps:
    ld a, BANQUE_TEMPS
    ld hl, TempsChargement
    jp AppelLointain

; CmdMoment : commande de script `moment N` (db parametre : MOMENT_ de saisons.inc ; plus grand que MOMENT_NUIT = la nuit).
;   Entree : la banque du script est visible ; le curseur du script est juste apres l'octet de commande.
;   Sortie : retenue 0 = commande suivante. (Le parametre est lu ici : il doit l'etre avant de changer de banque.)
CmdMoment:
    call ScriptOctet
    ld [wTempsArg], a
    ld a, BANQUE_TEMPS
    ld hl, TempsPoserMoment
    call AppelLointain
    and a                   ; retenue 0
    ret

; CmdSaison : commande de script `saison N` (db parametre : SAISON_ de saisons.inc ; hors limites = l'automne).
;   Entree et sortie : comme CmdMoment.
CmdSaison:
    call ScriptOctet
    ld [wTempsArg], a
    ld a, BANQUE_TEMPS
    ld hl, TempsPoserSaison
    call AppelLointain
    and a                   ; retenue 0
    ret

; SeReposer : voir « LE REPOS » en tete de fichier. Sortie : retenue 0 = fait, retenue 1 = refuse. Modifie tout.
; (AppelLointain ne rend pas la retenue : la reponse passe par wTempsRefus.)
SeReposer:
    ld a, BANQUE_TEMPS
    ld hl, TempsReposer
    call AppelLointain
    ld a, [wTempsRefus]
    and a
    ret z                       ; retenue 0
    scf
    ret

; EssayerSeReposer : la touche A pres du point de retour. Sortie : retenue 1 = on s'est repose. Modifie tout.
EssayerSeReposer:
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_A, a
    jr z, .non
    ld a, BANQUE_TEMPS
    ld hl, TempsSurRetour
    call AppelLointain
    ld a, [wTempsRefus]
    and a
    jr nz, .non                 ; pas sur le point de retour
    call SeReposer
    ccf                         ; fait (0) -> retenue 1 ; refuse (1) -> retenue 0
    ret
.non
    and a                       ; retenue 0
    ret

; JourCourant : A = le jour de la semaine (JOUR_). Modifie A, B, HL.
JourCourant:
    ld a, BANQUE_TEMPS
    ld hl, TempsJour
    call AppelLointain
    ld a, [wTempsJour]
    ret

; TempsPointRetour : wTempsRetour = ecran, X, Y, regard du point de retour du personnage joue (la table est en banque
; BANQUE_EPISODES : on la regarde d'ici, en banque 0, sans y toucher). Modifie tout.
TempsPointRetour:
    ld a, [wHerosJoue]
    cp HEROS_NB
    jr c, .bon
    xor a
.bon
    add a
    add a                       ; PR_TAILLE = 4 (changement.asm)
    ld e, a
    ld d, 0
    ld hl, TablePointsRetour
    add hl, de
    ldh a, [hBanque]
    push af
    ld a, BANQUE_EPISODES
    call ChangerBanque
    ld de, wTempsRetour
    ld b, 4
.octet
    ld a, [hli]
    ld [de], a
    inc de
    dec b
    jr nz, .octet
    pop af
    jp ChangerBanque

; ------------------------------------------------------------
;  Le corps, en banque BANQUE_TEMPS
; ------------------------------------------------------------
SECTION "Saisons_corps", ROMX, BANK[BANQUE_TEMPS]

INCLUDE "saisons_donnees.inc"       ; TableSaisons, TableMoments (fabriques par tools/saisons.py)
INCLUDE "episodes_jours.inc"        ; T53 : TableEpisodesJour (fabriquee par tools/episodes.py)

; TempsChargement : voir AppliquerTemps. Garde la copie de jour (wTempsBase), puis calcule.
TempsChargement:
    ; un autre personnage (ou le premier chargement) : on relit le moment dans la sauvegarde
    ld a, [wSauveNum]
    inc a                       ; 0 = « personne encore » dans wTempsHeros
    ld b, a
    ld a, [wTempsHeros]
    cp b
    jr z, .relu
    ld a, b
    ld [wTempsHeros], a
    ld a, [wSauvePerso + SVP_SAISON + 1]
    cp MOMENT_NB
    jr c, .moment
    xor a
.moment
    ld [wCroisementsMoment], a
.relu
    ld hl, wPalDecor            ; les deux copies de travail se suivent : 64 + 64 octets
    ld de, wTempsBase
    ld bc, 128
    call Copier
    ld a, 1
    ld [wTempsPret], a
    jp TempsCalculer

; TempsRecalculer : calcule depuis wTempsBase et envoie. Sans effet tant qu'aucun ecran n'a ete charge.
TempsRecalculer:
    ld a, [wTempsPret]
    and a
    ret z
    call TempsCalculer
    jp DemanderPalettes

; TempsPoserMoment : `moment N`, N dans wTempsArg.
TempsPoserMoment:
    ld a, [wTempsArg]
    cp MOMENT_NB
    jr c, .ok
    ld a, MOMENT_NUIT
.ok
    ld [wCroisementsMoment], a
    ld [wSauvePerso + SVP_SAISON + 1], a
    jr TempsRecalculer

; TempsPoserSaison : `saison N`, N dans wTempsArg.
TempsPoserSaison:
    ld a, [wTempsArg]
    cp SAISON_NB
    jr c, .ok
    ld a, SAISON_AUTOMNE
.ok
    ld [wSauvePerso + SVP_SAISON], a
    jr TempsRecalculer

; TempsCalculer : de wTempsBase vers wPalDecor et wPalPersos, selon la saison et le moment. Modifie tout.
TempsCalculer:
    ; la liste de couleurs de la saison : wTempsPaires (adresse), wTempsNb (nombre)
    ld a, [wSauvePerso + SVP_SAISON]
    cp SAISON_NB
    jr c, .saisonOk
    xor a
.saisonOk
    add a
    ld e, a
    ld d, 0
    ld hl, TableSaisons
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ld a, [hli]
    ld [wTempsNb], a
    ld a, l
    ld [wTempsPaires], a
    ld a, h
    ld [wTempsPaires + 1], a
    ; les blocs du moment : wTempsBlocDecor, wTempsBlocPersos (0 = matin et jour : pas de formule)
    xor a
    ld [wTempsBlocDecor + 1], a
    ld [wTempsBlocPersos + 1], a
    ld a, [wCroisementsMoment]
    cp MOMENT_SOIR
    jr c, .decor
    sub MOMENT_SOIR             ; 0 = soir, 1 = nuit
    cp 2
    jr c, .momentOk
    ld a, 1
.momentOk
    add a
    add a                       ; 4 octets par moment : bloc decor, bloc persos
    ld e, a
    ld d, 0
    ld hl, TableMoments
    add hl, de
    ld a, [hli]
    ld [wTempsBlocDecor], a
    ld a, [hli]
    ld [wTempsBlocDecor + 1], a
    ld a, [hli]
    ld [wTempsBlocPersos], a
    ld a, [hl]
    ld [wTempsBlocPersos + 1], a

.decor
    ; ---- les 8 palettes de decor ----
    ld hl, wTempsBase
    ld de, wPalDecor
    xor a
    ld [wTempsPal], a
.palDecor
    ld b, 4
.coulDecor
    ld a, [hli]
    ld [wTempsCoul], a
    ld a, [hli]
    ld [wTempsCoul + 1], a
    push hl
    push de
    push bc
    ; la saison : palettes 0, 2 et 6
    ld a, [wTempsPal]
    and a
    jr z, .saison
    cp 2
    jr z, .saison
    cp 6
    jr nz, .moment
.saison
    call TempsSaison
.moment
    ld a, [wTempsPal]
    cp 7
    jr z, .rangerDecor          ; l'interface ne change jamais
    ld hl, wTempsBlocDecor
    call TempsMoment
.rangerDecor
    pop bc
    pop de
    ld a, [wTempsCoul]
    ld [de], a
    inc de
    ld a, [wTempsCoul + 1]
    ld [de], a
    inc de
    pop hl
    dec b
    jr nz, .coulDecor
    ld a, [wTempsPal]
    inc a
    ld [wTempsPal], a
    cp 8
    jr nz, .palDecor

    ; ---- les 8 palettes de personnages (pas de saison) ----
    ld b, 32
.coulPersos
    ld a, [hli]
    ld [wTempsCoul], a
    ld a, [hli]
    ld [wTempsCoul + 1], a
    push hl
    push de
    push bc
    ld hl, wTempsBlocPersos
    call TempsMoment
    pop bc
    pop de
    ld a, [wTempsCoul]
    ld [de], a
    inc de
    ld a, [wTempsCoul + 1]
    ld [de], a
    inc de
    pop hl
    dec b
    jr nz, .coulPersos
    ret

; TempsSaison : wTempsCoul devient la couleur de la saison si elle est dans la liste. Modifie tout.
TempsSaison:
    ld a, [wTempsNb]
    and a
    ret z
    ld b, a
    ld a, [wTempsPaires]
    ld l, a
    ld a, [wTempsPaires + 1]
    ld h, a
.paire
    ld a, [hli]
    ld c, a
    ld a, [hli]
    ld d, a                     ; dc = la couleur de reference
    ld a, [wTempsCoul]
    cp c
    jr nz, .suivante
    ld a, [wTempsCoul + 1]
    cp d
    jr nz, .suivante
    ld a, [hli]
    ld [wTempsCoul], a
    ld a, [hl]
    ld [wTempsCoul + 1], a
    ret
.suivante
    inc hl
    inc hl
    dec b
    jr nz, .paire
    ret

; TempsMoment : applique le moment a wTempsCoul. Entree : hl = l'adresse d'un mot qui est l'adresse du bloc du moment
; (octet haut a zero = pas de formule). Modifie tout.
TempsMoment:
    ld a, [hli]
    ld c, a
    ld a, [hl]
    and a
    ret z                       ; matin et jour
    ld h, a
    ld l, c                     ; hl = le bloc : 3 tables de 32, puis le nombre d'exceptions et les exceptions
    ld a, l
    ld [wTempsBloc], a
    ld a, h
    ld [wTempsBloc + 1], a
    ld de, 96
    add hl, de
    ld a, [hli]
    and a
    jr z, .formule
    ld b, a
.exception
    ld a, [hli]
    ld c, a
    ld a, [hli]
    ld d, a
    ld a, [wTempsCoul]
    cp c
    jr nz, .autre
    ld a, [wTempsCoul + 1]
    cp d
    jr nz, .autre
    ld a, [hli]
    ld [wTempsCoul], a
    ld a, [hl]
    ld [wTempsCoul + 1], a
    ret
.autre
    inc hl
    inc hl
    dec b
    jr nz, .exception
.formule
    ; rouge : les 5 bits bas du premier octet
    ld a, [wTempsCoul]
    and $1F
    call TempsTable             ; table 0
    ld [wTempsR], a
    ; vert : 3 bits hauts du premier octet, 2 bits bas du second
    ld a, [wTempsCoul]
    swap a
    rrca
    and 7                       ; bits 5 a 7 -> 0 a 2
    ld b, a
    ld a, [wTempsCoul + 1]
    and 3
    sla a
    sla a
    sla a
    or b                        ; le vert, 0 a 31
    ld c, a
    ld a, 32
    call TempsTableC            ; table 1
    ld [wTempsG], a
    ; bleu : bits 2 a 6 du second octet
    ld a, [wTempsCoul + 1]
    rrca
    rrca
    and $1F
    ld c, a
    ld a, 64
    call TempsTableC            ; table 2
    ld [wTempsB], a
    ; on remonte : premier octet = rouge | (vert & 7) << 5 ; second = vert >> 3 | bleu << 2
    ld a, [wTempsG]
    and 7
    swap a
    sla a                       ; (vert & 7) << 5
    ld b, a
    ld a, [wTempsR]
    or b
    ld [wTempsCoul], a
    ld a, [wTempsG]
    srl a
    srl a
    srl a
    ld b, a
    ld a, [wTempsB]
    sla a
    sla a
    or b
    ld [wTempsCoul + 1], a
    ret

; TempsTable : A = la composante (0 a 31) de la table 0 ; TempsTableC : C = la composante, A = decalage de la table
; (0, 32 ou 64) dans le bloc wTempsBloc. Rend A = la composante transformee. Modifie BC, DE, HL.
TempsTable:
    ld c, a
    xor a
TempsTableC:
    add c
    ld c, a
    ld b, 0
    ld a, [wTempsBloc]
    ld l, a
    ld a, [wTempsBloc + 1]
    ld h, a
    add hl, bc
    ld a, [hl]
    ret

; ------------------------------------------------------------
;  T53 : le repos et le jour de la semaine
; ------------------------------------------------------------

; TempsJour : le jour de la semaine -> wTempsJour. Modifie tout.
TempsJour:
    ld a, [wEpisodeEnCours]
    cp EPISODE_AUCUN
    jr z, .libre
    cp NB_EPISODES
    jr nc, .libre               ; numero inconnu : le compteur
    ld e, a
    ld d, 0
    ld hl, TableEpisodesJour
    add hl, de
    ld a, [hl]
    jr .borne
.libre
    ld a, [wSauveCommun + SVC_JOUR]
.borne
    cp JOUR_NB
    jr c, .range
    xor a                       ; hors limites (sauvegarde abimee) : lundi
.range
    ld [wTempsJour], a
    ret

; TempsSurRetour : le personnage joue est-il sur son point de retour (meme ecran, a moins d'une case pres) ?
; Sortie : wTempsRefus = 0 si oui, 1 sinon. Modifie tout.
TempsSurRetour:
    ld a, 1
    ld [wTempsRefus], a
    call TempsPointRetour
    ld a, [wEcranNum]
    ld b, a
    ld a, [wTempsRetour]
    cp b
    ret nz
    ldh a, [hJoueurX]
    ld b, a
    ld a, [wTempsRetour + 1]
    call TempsEcart
    ret nc
    ldh a, [hJoueurY]
    ld b, a
    ld a, [wTempsRetour + 2]
    call TempsEcart
    ret nc
    xor a
    ld [wTempsRefus], a
    ret

; TempsEcart : retenue 1 si |A - B| < 8 (la meme case, a un pixel pres de la grille de 8). Modifie A.
TempsEcart:
    sub b
    jr nc, .positif
    cpl
    inc a
.positif
    cp 8                        ; retenue 1 si A < 8
    ret

; TempsReposer : le corps de SeReposer. Sortie : wTempsRefus (0 = fait, 1 = refuse). Modifie tout.
TempsReposer:
    ld a, 1
    ld [wTempsRefus], a
    ld a, [wEpisodeEnCours]
    cp EPISODE_AUCUN
    ret nz                      ; pendant un episode, c'est lui qui impose le jour
    ld a, [wMissionEnCours]
    cp MISSION_AUCUNE
    ret nz                      ; pendant une mission, on ne se repose pas
    ld a, [wCroisementsMoment]
    cp MOMENT_NB
    jr c, .connu
    xor a
.connu
    inc a
    cp MOMENT_NB
    jr c, .memeJour
    ld a, [wSauveCommun + SVC_JOUR] ; apres la nuit : le matin du jour suivant
    inc a
    cp JOUR_NB
    jr c, .jour
    xor a                       ; apres le dimanche : le lundi
.jour
    ld [wSauveCommun + SVC_JOUR], a
    xor a                       ; le matin
.memeJour
    ld [wCroisementsMoment], a
    ld [wSauvePerso + SVP_SAISON + 1], a
    call TempsRecharger         ; les couleurs et les personnages croises du nouveau moment
    call SauverPartie
    xor a
    ld [wTempsRefus], a
    ret

; TempsRecharger : recharge l'ecran courant, a la meme place, entre deux fondus (comme ChgCorps, changement.asm).
; Modifie tout.
TempsRecharger:
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    xor a
    ld [wTrNiveau], a
.sortie
    ld a, [wTrNiveau]
    inc a
    ld [wTrNiveau], a
    call TempsPasFondu
    ld a, [wTrNiveau]
    cp TR_NIVEAUX
    jr nz, .sortie
    di
.finDImage
    ldh a, [rLY]
    cp 144
    jr c, .finDImage
    xor a
    ldh [rLCDC], a
    ldh [hFileLec], a
    ldh [hFileEcr], a
    ldh [hPalettes], a
    ld a, [wEcranNum]
    call ChargerEcran           ; la place du joueur (hJoueurX, hJoueurY, hDirection) ne bouge pas
    call AfficherEcranEteint
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    ld a, TR_NIVEAUX
    ld [wTrNiveau], a
    call FondrePalettes
    call EnvoyerPalettes        ; tout blanc
    xor a
    ldh [hImage], a
    ldh [hAnim], a
    ldh [rSCX], a
    ldh [rSCY], a
    call PreparerPersonnages
    call hCopieOAM              ; ecran eteint : copie directe permise
    xor a
    ldh [rIF], a
    ld a, %10010011             ; decor et personnages
    ldh [rLCDC], a
    ei
.entree
    ld a, [wTrNiveau]
    dec a
    ld [wTrNiveau], a
    call TempsPasFondu
    ld a, [wTrNiveau]
    and a
    jr nz, .entree
    xor a
    ldh [hTouches], a
    ldh [hTouchesNouvelles], a  ; la touche A qui a lance le repos ne sert pas deux fois
    ret

; TempsPasFondu : un pas du fondu au niveau wTrNiveau, puis CHG_PAS_IMAGES images d'attente (la boucle ne tourne pas :
; la fin d'image fait seule son travail). Modifie tout.
TempsPasFondu:
    call FondrePalettes
    call DemanderPalettes
    ld b, CHG_PAS_IMAGES
.image
    halt
    nop
    ldh a, [hVBlank]
    and a
    jr z, .image
    xor a
    ldh [hVBlank], a
    dec b
    jr nz, .image
    ret

SECTION "Saisons_variables", WRAM0
wTempsBase:       ds 128        ; les palettes de l'ecran, de jour et d'automne (decor 64, personnages 64)
wTempsPret:       ds 1          ; 1 = wTempsBase est remplie (un ecran a ete charge)
wTempsHeros:      ds 1          ; wSauveNum + 1 du personnage dont on a relu le moment (0 = personne)
wTempsArg:        ds 1          ; le parametre de la commande de script, passe a la banque BANQUE_TEMPS
wTempsCoul:       ds 2          ; la couleur en cours de calcul
wTempsPal:        ds 1          ; le numero de la palette de decor en cours
wTempsNb:         ds 1          ; nombre de couleurs de la liste de la saison
wTempsPaires:     ds 2          ; adresse de cette liste
wTempsBlocDecor:  ds 2          ; adresse du bloc du moment pour le decor (octet haut 0 = aucun)
wTempsBlocPersos: ds 2          ; la meme pour les personnages
wTempsBloc:       ds 2          ; le bloc en cours d'utilisation
wTempsR:          ds 1
wTempsG:          ds 1
wTempsB:          ds 1
wTempsRefus:      ds 1          ; T53 : reponse de SeReposer / TempsSurRetour (0 = oui, 1 = non)
wTempsJour:       ds 1          ; T53 : reponse de JourCourant
wTempsRetour:     ds 4          ; T53 : le point de retour du personnage joue : ecran, X, Y, regard
