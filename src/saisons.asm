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
;  Ses variables : une SECTION a la fin. Ses numeros : saisons.inc. Sa banque : BANQUE_TEMPS (materiel.inc).
;  Banque 0 : seulement les quatre entrees ; le reste est en banque BANQUE_TEMPS.
; ============================================================

INCLUDE "saisons.inc"

; les valeurs de saisons.inc qui doivent rester celles de la table de presence (croisements.asm)
ASSERT MOMENT_MATIN == CRO_MATIN && MOMENT_JOUR == CRO_JOUR && MOMENT_SOIR == CRO_SOIR

SECTION "Saisons_banque0", ROM0

EXPORT InitTemps, CmdMoment, CmdSaison, AppliquerTemps
EXPORT wTempsArg, wTempsPret, wTempsBase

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

; ------------------------------------------------------------
;  Le corps, en banque BANQUE_TEMPS
; ------------------------------------------------------------
SECTION "Saisons_corps", ROMX, BANK[BANQUE_TEMPS]

INCLUDE "saisons_donnees.inc"       ; TableSaisons, TableMoments (fabriques par tools/saisons.py)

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
