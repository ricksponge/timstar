; ============================================================
;  Carnet, page 1 En cours (propre au personnage : carnet, agenda, cahier, truffe) (ticket T43)
;  Chantier K (carnet). Charpente posee par T39 (carnet.asm) ; le contenu est celui de T43.
;
;  CONTRAT DE LA PAGE
;    - Entree : CarnetPage1 par la charpente (CarnetComposer), apres CarnetFond et CarnetReperes. wHerosJoue dit qui lit.
;    - Sortie : ret ; modifie tout ; n'ecrit que dans wCarnetImage. Aucune touche prise (la page est une lecture).
;    - La page repond TOUJOURS a « que dois-je faire maintenant ? », avec ou sans mission en cours.
;  QUATRE PAGES, UNE PAR PERSONNAGE (docs/v2/02, partie 8)
;    gendarme    « En cours » : mission, etape, notes (la page de T20, inchangee : CarnetPageMissions)
;    eleve       « Agenda » : MAINTENANT (l'etape en cours) puis ENSUITE (l'etape d'apres), un pictogramme par mot, une idee
;                par ligne ; la mission en petit en bas. Jamais de note, jamais d'appreciation, aucun chiffre.
;    educatrice  « Cahier » : la mission, l'etape (et « 2/4 »), les notes, une coche devant chaque note
;    Rouxy       « Truffe » : AUCUN TEXTE (le titre de la rangee 0 est un pictogramme). Une case par etape de la mission
;                (cochee = faite, fleche = c'est ici, vide = a venir) et une case par note (patte = trouvee). Sans mission :
;                la truffe, une fleche, une personne (« va voir quelqu'un »).
;  Les donnees viennent de CarnetChargerDonnees (carnet.asm : la VRAIE mission en cours) ; l'etape d'APRES est lue par
;  CarnetEtapeSuivante (ci-dessous, banque 0 : elle change de banque). Les compteurs (nombre d'etapes et de notes) de Rouxy
;  et de l'educatrice sont lus dans TableMissions (MI_NB_ETAPES, MI_NB_NOTES).
;  Les pictogrammes et les constantes : carnet/pages12.inc. Le corps vit en banque BANQUE_CARNET ; la banque 0 ne garde que
;  CarnetPage1 et CarnetEtapeSuivante.
; ============================================================

INCLUDE "carnet/pages12.inc"

SECTION "CarnetPage1_vars", WRAM0
wP1Suivante: ds CARNET_LIGNE * 2    ; l'etape d'apres, 2 lignes comme wCarnetEtape (vide = pas d'etape d'apres)
wP12Un:      ds 2                   ; une tuile suivie d'un 0 : le « texte » d'un pictogramme (P12Tuile)
wP12Nombre:  ds 4                   ; « n/N » ecrit en chiffres, fini par 0
wP12Reste:   ds 1                   ; compteur de cases restant a dessiner
wP12Rang:    ds 1                   ; rang de la case en cours
wP12Pas:     ds 1                   ; ecart de colonnes entre deux cases
wP12Rangee:  ds 1                   ; rangee de la ligne en cours (liste d'indices)
wP12Trouves: ds 1                   ; combien de cases sont acquises
wP12Fiche:   ds 1                   ; numero de la fiche en cours (page de l'educatrice)
wP1Puce:     ds 2                   ; adresse de la puce des notes (P1Notes)

SECTION "CarnetPage1_banque0", ROM0

EXPORT CarnetPage1, CarnetEtapeSuivante, CarnetPageMissions
EXPORT wP1Suivante, wP12Un, wP12Nombre, wP12Reste, wP12Rang, wP12Pas, wP12Rangee, wP12Trouves, wP12Fiche

; CarnetPage1 : la page « En cours ».
;   Entree : le tampon wCarnetImage vient d'etre rempli par CarnetFond et CarnetReperes.
;   Sortie : retour avec ret ; modifie tout ; ecrit seulement dans wCarnetImage (jamais en memoire video).
CarnetPage1:
    call CarnetChargerDonnees       ; la vraie mission en cours (carnet.asm, T20)
    call CarnetEtapeSuivante
    ld a, BANQUE_CARNET
    ld hl, P1Composer
    jp AppelLointain

; CarnetEtapeSuivante : range dans wP1Suivante (2 lignes) le texte de l'etape APRES l'etape en cours, ou le vide.
;   Entree : CarnetChargerDonnees vient de s'executer (wCarnetMission, wCarnetTextes). Modifie tout.
;   Vide s'il n'y a pas de mission, pas d'etape d'apres, ou une case sans texte. Elle change de banque : elle reste ici.
CarnetEtapeSuivante:
    xor a
    ld [wP1Suivante], a
    ld [wP1Suivante + CARNET_LIGNE], a
    ld a, [wCarnetMission]
    and a
    ret z
    ld a, [wMissionEtape]           ; etape en cours (1 a 8) : la suivante est la case d'indice wMissionEtape
    cp MISSION_ETAPES_MAX
    ret nc                          ; derniere etape possible : rien apres
    add a
    add MT_ETAPES
    ld b, a
    ldh a, [hBanque]
    push af
    ld a, [wCarnetBanque]           ; T65 : MISSIONS_BANQUE ou BANQUE_MISSIONS_SUITE
    call ChangerBanque
    ld a, b
    call CarnetPointeurA            ; hl = le texte (0 = pas de texte)
    ld a, h
    or l
    jr z, .fin
    ld de, wP1Suivante
    call CarnetCopierCoupe
.fin
    pop af
    jp ChangerBanque

; ============================================================
;  Le corps, en banque BANQUE_CARNET (21)
; ============================================================
SECTION "CarnetPage1_corps", ROMX, BANK[BANQUE_CARNET]

ASSERT HEROS_GENDARME == 0 && HEROS_ELEVE == 1 && HEROS_EDUCATRICE == 2 && HEROS_ROUXY == 3, "TableTitres suit l'ordre des heros"

; Les titres de la rangee 0, deux par personnage (page 1 puis page 2), dans l'ordre de HEROS_...
; Les titres du gendarme sont ceux que lisent les tests de la charpente (test_carnet.py).
TableTitres:
    dw TxtTitrePage1, TxtTitrePage2
    dw P1TxtTitreEleve1, P1TxtTitreEleve2
    dw P1TxtTitreEduc1, P1TxtTitreEduc2
    dw P1TxtTitreRouxy1, P1TxtTitreRouxy2
TxtTitrePage1:   db " En cours ", 0
P1TxtTitreEleve1:  db " Agenda ", 0
P1TxtTitreEduc1:   db " Cahier ", 0
P1TxtTitreRouxy1:  db " <PICT_TRUFFE> ", 0     ; Rouxy : aucun mot, meme pas le titre
P1TxtTitreEleve2:  db " Mes repères ", 0
P1TxtTitreEduc2:   db " Fiches ", 0
P1TxtTitreRouxy2:  db " <PICT_OS> ", 0

; P12Titre : ecrit le titre du personnage joue. Entree : A = 0 (page 1) ou 1 (page 2). Modifie tout.
P12Titre:
    ld b, a
    ld a, [wHerosJoue]
    cp HEROS_NB
    jr c, .connu
    xor a                           ; heros inconnu : le gendarme
.connu
    add a
    add b                           ; 2 titres par heros
    add a                           ; 2 octets par adresse
    ld e, a
    ld d, 0
    ld hl, TableTitres
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ld b, 1
    ld c, 0
    jp CarnetTexte

; P12Tuile : ecrit UNE tuile dans le tampon. Entree : A = tuile, B = colonne, C = rangee. Sortie : BC rendu ; modifie AF, DE, HL.
P12Tuile:
    ld [wP12Un], a
    xor a
    ld [wP12Un + 1], a
    ld hl, wP12Un
    jp CarnetTexte

; P12Etat : une case est-elle acquise ? Entree : A = le drapeau de la case (P12_TOUJOURS, P12_PAS_ENCORE ou un numero).
;   Sortie : retenue 1 = acquise, 0 = non. Modifie AF, BC, HL.
P12Etat:
    cp P12_TOUJOURS
    jr z, .oui
    cp P12_PAS_ENCORE
    jr z, .non
    call TesterDrapeau              ; (drapeaux.asm) NZ = leve
    jr z, .non
.oui
    scf
    ret
.non
    and a
    ret

; P12Rangee : une rangee de cases, chacune acquise (sa tuile) ou vide (PX_CASE).
;   Entree : HL = la table (2 octets par case : le drapeau, la tuile quand la case est acquise), A = nombre de cases,
;   B = colonne de la premiere, C = rangee, wP12Pas = ecart de colonnes entre deux cases.
;   Sortie : HL = la case d'apres dans la table ; wP12Trouves compte les cases acquises (a mettre a 0 par l'appelant). Modifie tout.
P12Rangee:
    ld [wP12Reste], a
.case
    ld a, [hli]                     ; le drapeau
    push hl
    push bc
    call P12Etat
    pop bc
    pop hl
    ld a, [hli]                     ; la tuile quand elle est acquise (les drapeaux ne sont pas touches)
    jr c, .acquise
    ld a, PX_CASE
    jr .pose
.acquise
    push af
    ld a, [wP12Trouves]
    inc a
    ld [wP12Trouves], a
    pop af
.pose
    push hl
    call P12Tuile
    pop hl
    ld a, [wP12Pas]
    add b
    ld b, a
    ld a, [wP12Reste]
    dec a
    ld [wP12Reste], a
    jr nz, .case
    ret

; P12Compte : un nombre de la mission en cours. Entree : A = MI_NB_ETAPES ou MI_NB_NOTES. Sortie : A = le nombre. Modifie BC, DE, HL.
P12Compte:
    ld b, a
    ld a, [wMissionEnCours]
    call MissionEntree
    ld c, b
    ld b, 0
    add hl, bc
    ld a, [hl]
    ret

; ------------------------------------------------------------
; P1Composer : choisit la page du personnage joue. Entree : la charpente a dessine le cadre. Modifie tout.
; ------------------------------------------------------------
P1Composer:
    xor a
    call P12Titre
    ld a, [wHerosJoue]
    cp HEROS_ELEVE
    jp z, P1Eleve
    cp HEROS_EDUCATRICE
    jp z, P1Educatrice
    cp HEROS_ROUXY
    jp z, P1Rouxy
    jp CarnetPageMissions           ; le gendarme (et tout numero inconnu)

; ------------------------------------------------------------
; La page MISSIONS du gendarme (T20, inchangee ; deplacee ici par T43 pour liberer la banque 0)
;
;   rangee  2 : « Mission en cours »        (titre de la rubrique, colonne 2)
;   rangees 3, 4 : le titre de la mission   (contenu, colonne 3 ; la rangee 4 ne sert que si le titre est coupe)
;   rangee  5 : « Étape »
;   rangees 6, 7 : l'etape en cours (de meme)
;   rangee  8 : « Notes »
;   rangees 9 a 16 : 4 notes au plus, 2 lignes chacune, une puce « - » devant la premiere
; Sans mission : un message simple. Modifie tout.
; ------------------------------------------------------------
CarnetPageMissions:
    ld a, [wCarnetMission]
    and a
    jr nz, .avecMission
    ; --- aucune mission ---
    CTEXTE TxtAucune1, 3, 4
    CTEXTE TxtAucune2, 3, 5
    CTEXTE TxtAucune3, 3, 8
    CTEXTE TxtAucune4, 3, 9
    ret
.avecMission
    CTEXTE TxtMission, 2, 2
    CTEXTE wCarnetTitre, 3, 3
    CTEXTE wCarnetTitre + CARNET_LIGNE, 3, 4
    CTEXTE TxtEtape, 2, 5
    CTEXTE wCarnetEtape, 3, 6
    CTEXTE wCarnetEtape + CARNET_LIGNE, 3, 7
    CTEXTE TxtNotes, 2, 8
    ld hl, TxtPuce
    jp P1Notes

; P1Notes : les notes de la mission, des rangees 9 a 16. Entree : HL = la puce (texte d'un caractere), colonne 2.
; Sans note : « Rien encore. ». Modifie tout.
P1Notes:
    ld a, l
    ld [wP1Puce], a
    ld a, h
    ld [wP1Puce + 1], a
    ld a, [wCarnetNbNotes]
    and a
    jr nz, .notes
    CTEXTE TxtAucuneNote, 3, 9
    ret
.notes
    cp CARNET_MAX_NOTES + 1
    jr c, .nbBon
    ld a, CARNET_MAX_NOTES          ; jamais plus de 4 notes a l'ecran
.nbBon
    ld [wCarnetTmp], a              ; notes restantes
    ld hl, wCarnetNotes
    ld c, 9                         ; rangee de la prochaine ligne
.note
    push hl
    ld a, [wP1Puce]
    ld l, a
    ld a, [wP1Puce + 1]
    ld h, a
    ld b, 2
    call CarnetTexte                ; la puce (BC rendu)
    pop hl
    ld b, 3
    call CarnetTexte                ; 1re ligne de la note (HL rendu)
    ld de, CARNET_LIGNE
    add hl, de
    inc c
    call CarnetTexte                ; 2e ligne
    ld de, CARNET_LIGNE
    add hl, de
    inc c
    ld a, [wCarnetTmp]
    dec a
    ld [wCarnetTmp], a
    jr nz, .note
    ret

TxtMission:     db "Mission en cours", 0
TxtEtape:       db "Étape", 0
TxtNotes:       db "Notes", 0
TxtPuce:        db "-", 0
TxtAucuneNote:  db "Rien encore.", 0
TxtAucune1:     db "Aucune mission", 0
TxtAucune2:     db "en cours.", 0
TxtAucune3:     db "Parle aux", 0
TxtAucune4:     db "habitants.", 0

; ------------------------------------------------------------
; L'AGENDA de l'eleve : maintenant, ensuite, la mission en petit. Pas de note, pas de chiffre.
;   rangee 2 : fleche + « Maintenant » ; rangees 4, 5 : l'etape en cours
;   rangee 7 : double fleche + « Ensuite » ; rangees 9, 10 : l'etape d'apres
;   rangee 12 : dossier + « Ma mission » ; rangees 14, 15 : son titre (seulement avec une mission)
; ------------------------------------------------------------
P1Eleve:
    PICT PX_FLECHE, 2, 2
    CTEXTE P1TxtMaintenant, 4, 2
    ld a, [wCarnetMission]
    and a
    jr z, .sansMission
    CTEXTE wCarnetEtape, 3, 4
    CTEXTE wCarnetEtape + CARNET_LIGNE, 3, 5
    PICT PX_SUITE, 2, 7
    CTEXTE P1TxtEnsuite, 4, 7
    ld a, [wP1Suivante]
    and a
    jr z, .rienApres
    CTEXTE wP1Suivante, 3, 9
    CTEXTE wP1Suivante + CARNET_LIGNE, 3, 10
    jr .mission
.rienApres
    CTEXTE P1TxtElevePresque1, 3, 9
    CTEXTE P1TxtElevePresque2, 3, 10
.mission
    PICT PX_DOSSIER, 2, 12
    CTEXTE P1TxtMaMission, 4, 12
    CTEXTE wCarnetTitre, 3, 14
    CTEXTE wCarnetTitre + CARNET_LIGNE, 3, 15
    ret
.sansMission
    CTEXTE P1TxtEleveSans1, 3, 4
    CTEXTE P1TxtEleveSans2, 3, 5
    PICT PX_SUITE, 2, 7
    CTEXTE P1TxtEnsuite, 4, 7
    CTEXTE P1TxtEleveViendra1, 3, 9
    CTEXTE P1TxtEleveViendra2, 3, 10
    ret

P1TxtMaintenant:     db "Maintenant", 0
P1TxtEnsuite:        db "Ensuite", 0
P1TxtMaMission:      db "Ma mission", 0
P1TxtEleveSans1:     db "Parle aux gens", 0
P1TxtEleveSans2:     db "autour de toi.", 0
P1TxtEleveViendra1:  db "Une mission", 0
P1TxtEleveViendra2:  db "viendra.", 0
P1TxtElevePresque1:  db "C'est presque", 0
P1TxtElevePresque2:  db "fini.", 0

; ------------------------------------------------------------
; Le CAHIER de l'educatrice : la mission, l'etape (« 2/4 »), les notes cochees.
;   rangee 2 : dossier + « Mission » ; rangees 3, 4 : son titre
;   rangee 5 : case + « Étape » + « n/N » ; rangees 6, 7 : l'etape en cours
;   rangee 8 : « Notes » ; rangees 9 a 16 : jusqu'a 4 notes, une coche devant chacune
; ------------------------------------------------------------
P1Educatrice:
    ld a, [wCarnetMission]
    and a
    jr nz, .avecMission
    PICT PX_DOSSIER, 2, 2
    CTEXTE P1TxtEduMission, 4, 2
    CTEXTE TxtAucune1, 3, 4
    CTEXTE TxtAucune2, 3, 5
    CTEXTE P1TxtEduSans1, 3, 8
    ret
.avecMission
    PICT PX_DOSSIER, 2, 2
    CTEXTE P1TxtEduMission, 4, 2
    CTEXTE wCarnetTitre, 3, 3
    CTEXTE wCarnetTitre + CARNET_LIGNE, 3, 4
    PICT PX_CASE, 2, 5
    CTEXTE TxtEtape, 4, 5
    ld a, [wMissionEtape]           ; « n/N » en chiffres : l'etape et le nombre d'etapes
    add CHARVAL("0")
    ld [wP12Nombre], a
    ld a, CHARVAL("/")
    ld [wP12Nombre + 1], a
    ld a, MI_NB_ETAPES
    call P12Compte
    add CHARVAL("0")
    ld [wP12Nombre + 2], a
    xor a
    ld [wP12Nombre + 3], a
    CTEXTE wP12Nombre, 10, 5
    CTEXTE wCarnetEtape, 3, 6
    CTEXTE wCarnetEtape + CARNET_LIGNE, 3, 7
    CTEXTE TxtNotes, 2, 8
    ld hl, P1TxtPuceCoche
    jp P1Notes

P1TxtEduMission:   db "Mission", 0
P1TxtEduSans1:     db "Parle à l'équipe", 0
P1TxtPuceCoche:    db SYMBOLE_COCHE, 0

; ------------------------------------------------------------
; La TRUFFE de Rouxy : aucun texte, des cases.
;   Avec une mission : rangee 3 = la truffe puis une case par etape (de la colonne 4, une colonne sur deux) :
;   cochee = faite, fleche = c'est ici, vide = a venir. Rangee 6 = une patte puis une case par note : patte = trouvee.
;   Sans mission : rangee 6 = la truffe, une fleche, une personne.
; ------------------------------------------------------------
P1Rouxy:
    ld a, [wCarnetMission]
    and a
    jr nz, .avecMission
    PICT PX_TRUFFE, 6, 6
    PICT PX_FLECHE, 9, 6
    PICT PX_PERSONNE, 12, 6
    ret
.avecMission
    PICT PX_TRUFFE, 2, 3
    ld a, MI_NB_ETAPES
    call P12Compte
    and a
    jr z, .notes
    ld [wP12Reste], a
    ld a, 1
    ld [wP12Rang], a
    ld b, 4
    ld c, 3
.etape
    ld a, [wMissionEtape]
    ld d, a
    ld a, [wP12Rang]
    cp d                            ; rang - etape en cours
    ld a, PX_CASE_COCHEE
    jr c, .poseEtape                ; avant l'etape en cours : faite
    ld a, PX_FLECHE
    jr z, .poseEtape                ; c'est ici
    ld a, PX_CASE                   ; a venir
.poseEtape
    call P12Tuile                   ; BC rendu
    inc b
    inc b
    ld hl, wP12Rang
    inc [hl]
    ld hl, wP12Reste
    dec [hl]
    jr nz, .etape
.notes
    PICT PX_PATTE, 2, 6
    ld a, MI_NB_NOTES
    call P12Compte
    and a
    ret z
    cp CARNET_MAX_NOTES + 1
    jr c, .nbBon
    ld a, CARNET_MAX_NOTES
.nbBon
    ld [wP12Reste], a
    ld a, [wMissionNotes]
    ld [wP12Rang], a                ; les bits des notes, decales un a un
    ld b, 4
    ld c, 6
.note
    ld hl, wP12Rang
    srl [hl]                        ; retenue = la note est ecrite
    ld a, PX_CASE
    jr nc, .poseNote
    ld a, PX_PATTE
.poseNote
    call P12Tuile
    inc b
    inc b
    ld hl, wP12Reste
    dec [hl]
    jr nz, .note
    ret
