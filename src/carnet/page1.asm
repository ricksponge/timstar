; ============================================================
;  Carnet, page 1 En cours (propre au personnage : carnet, agenda, cahier, truffe) (ticket T43)
;  Chantier K (carnet). Charpente posee par T39 : la page est branchee dans TablePagesCarnet
;  (carnet.asm) et sait afficher SON TITRE. Son CONTENU est le travail de T43.
;
;  Il est deja inclus par main.asm : le ticket qui le remplit change le CONTENU des routines (et ajoute les
;  siennes), sans toucher a main.asm, boucle.asm ni materiel.inc, qui sont geles pour tout le jalon 2.
;  Ses variables : une SECTION a lui, a la fin de ce fichier (jamais dans variables.inc). Ses constantes : un
;  fichier .inc a lui, inclus d'ici et de nulle part ailleurs.
;  Ses etiquettes : les lister dans un EXPORT (sans cela rgbasm ne les met pas dans le fichier .sym si rien ne les appelle).
;  Nommer ses sections ROM CarnetPage1_xxx (par exemple CarnetPage1_banque0) : tools/budget.py les reconnait ainsi.
;  Si le contenu devient gros, son corps peut vivre en banque BANQUE_CARNET (21, vide aujourd'hui) :
;  la routine ci-dessous reste en banque 0 et appelle le corps avec AppelLointain (a = banque, hl = routine).
;
;  CE QUE LA CHARPENTE A DEJA DESSINE quand la routine est appelee (ne pas le refaire) :
;    - le cadre et le fond blanc (CarnetFond) ;
;    - en rangee 17 : « B Fermer » (colonne 1) et « n/6 » (colonne 12) (CarnetReperes).
;  CE QUE LA ROUTINE ECRIT : son titre en rangee 0 colonne 1, puis son contenu dans les rangees 1 a 16.
;  La macro CTEXTE (carnet.asm) ecrit un texte : CTEXTE <texte>, <colonne>, <rangee>.
; ============================================================

SECTION "CarnetPage1_banque0", ROM0

EXPORT CarnetPage1
EXPORT CarnetPageMissions

; CarnetPage1 : la page « En cours ».
;   Entree : le tampon wCarnetImage vient d'etre rempli par CarnetFond et CarnetReperes ; wCarnetPage = CARNET_PAGE_ENCOURS.
;   Sortie : retour avec ret ; modifie tout ; ecrit seulement dans wCarnetImage (jamais en memoire video).
;   PROVISOIRE T43 : la page est celle du gendarme (T20 : mission, etape, notes) pour les quatre
;   personnages. T43 choisira la page du personnage joue (agenda, cahier, truffe).
CarnetPage1:
    CTEXTE TxtTitrePage1, 1, 0
    call CarnetChargerDonnees   ; lit la vraie mission en cours (carnet.asm, T20)
    jp CarnetPageMissions

TxtTitrePage1:  db " En cours ", 0

; ------------------------------------------------------------
; La page MISSIONS
;
;   rangee  0 : le titre de la page, ecrit par CarnetPage1
;   rangee  2 : « Mission en cours »        (titre de la rubrique, colonne 2)
;   rangees 3, 4 : le titre de la mission   (contenu, colonne 3 ; la rangee 4 ne sert que si le titre est coupe)
;   rangee  5 : « Étape »
;   rangees 6, 7 : l'etape en cours (de meme)
;   rangee  8 : « Notes »
;   rangees 9 a 16 : 4 notes au plus, 2 lignes chacune, une puce « - » devant la premiere
;   rangee 17 : « B Fermer » et « n/6 », ecrits par la charpente (CarnetReperes)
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
    ld hl, TxtPuce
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
