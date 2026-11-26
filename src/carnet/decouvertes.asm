; ============================================================
;  Carnet, page 1 sur 3 : DECOUVERTES (ticket CARNET3, decision de l'auteur du 26 novembre 2026)
;  Chantier K (carnet). Elle remplace En cours, A moi / Reperes et Episodes ; elle prolonge l'ancienne page 2 de l'eleve
;  (le compteur et la barre, carnet/barre.asm). Maquette validee : docs/archive/maquettes/2026-11-26-carnet-3-pages-decouvertes.md
;
;  CONTRAT DE L'ECRAN
;    - Entree : CarnetDecouvertes par la charpente (CarnetComposer), apres CarnetFond et CarnetReperes. Elle compose d'apres son
;      etat (wDecMode). Les touches : CarnetDecouvertesTouches (TablePagesTouches), appelee a chaque image par le carnet.
;    - Ce qu'on voit, LISTE (wDecMode = DEC_LISTE) :
;        rangee 0 le titre, rangees 1 a 4 le compteur « n sur N », « choses apprises », la barre, le repere « l'etoile » (carnet/barre.asm),
;        rangees DEC_RANGEE_0 a +5 : SIX lignes de la liste, le curseur (SYMBOLE_CHOIX) en colonne 1, le texte en colonne 3.
;        Une ligne par chose apprise, dans l'ordre des episodes : le titre de la mission correspondante (lu dans TableMissions, jamais
;        recopie). Les choses pas encore apprises sont « ??? » (choix de l'auteur), apres les apprises. Le mot « mission » n'est jamais
;        ecrit a l'ecran ; aucun mot de reussite ni d'echec.
;      DETAIL (DEC_DETAIL) : le titre en haut, « A retenir : » puis la phrase retenue (3 lignes de 18 caracteres au plus, un texte de
;        donnees/textes/decouvertes.txt, TEXTE_DEC_xxx, trouve par TableDecouvertes : numero de mission -> numero de texte).
;    - Touches : liste : haut / bas = la chose apprise d'avant / d'apres (la liste boucle), A = le detail ; B, Start, gauche, droite =
;      a la charpente (B ferme le carnet). Detail : B = revient a la liste (touche prise) ; Start, gauche, droite = a la charpente.
;      Rien a apprendre (0 sur N) : haut, bas et A ne font rien. Une chose apprise sans phrase (TableDecouvertes n'a pas sa ligne) :
;      A ne fait rien.
;    - Ce qu'elle laisse derriere elle : wBarreFaites, wBarreTotal, wBarrePixels, wBarreListe (barre.asm). Rien de sauvegarde.
;      Quand on quitte la page (page tournee, carnet ferme), elle se remet en liste, curseur sur la premiere ligne.
;    - Pour tous les personnages : elle lit les episodes du personnage joue (BarreCompter). Seul l'eleve a des episodes avec des missions
;      et des phrases aujourd'hui ; chez les trois autres, elle dit « 0 sur 0 ».
;
;  UNE DECOUVERTE DE PLUS = une donnee, aucune ligne de code : la mission dans un episode (donnees/episodes), son titre dans
;  donnees/missions, sa phrase dans donnees/textes/decouvertes.txt et UNE ligne `DECOUVERTE nom_de_la_mission` dans TableDecouvertes
;  (en bas de ce fichier). tools/tests/test_carnet_decouvertes.py refuse une mission d'episode de l'eleve sans ligne.
;
;  Le corps vit en banque BANQUE_CARNET ; la banque 0 n'a que les entrees, la lecture d'un titre de mission (elle change de banque).
; ============================================================

DEF DEC_LISTE        EQU 0      ; wDecMode
DEF DEC_DETAIL       EQU 1
DEF DEC_VISIBLES     EQU 6      ; lignes de la liste
DEF DEC_RANGEE_0     EQU 6      ; premiere rangee de la liste (rangees 6 a 11)
DEF DEC_RANGEE_AIDE  EQU 15     ; le rappel des touches
DEF DEC_TITRE_MAX    EQU 16     ; caracteres d'un titre de mission (TITRE_MAX de tools/missions.py) : colonnes 3 a 18 sur la liste
DEF DEC_COL_TEXTE    EQU 3
DEF DEC_TAMPON       EQU 64     ; octets copies d'un texte (banque des textes) : la boite de trois lignes en tient bien moins
DEF DEC_RANGEE_RETENIR EQU 3    ; detail : « A retenir : » (colonne 1)
DEF DEC_RANGEE_PHRASE  EQU 5    ; detail : la phrase (3 rangees, de la colonne 1 : 18 caracteres = colonnes 1 a 18)
DEF DEC_RANGEE_RETOUR  EQU 15   ; detail : « B Retour »

SECTION "CarnetDecouvertes_vars", WRAM0
wDecMode:   ds 1                    ; DEC_LISTE ou DEC_DETAIL
wDecCur:    ds 1                    ; l'index (dans wBarreListe) de la chose apprise choisie
wDecHaut:   ds 1                    ; l'index de la premiere ligne visible
wDecRendu:  ds 1                    ; la retenue de DecTouches (AppelLointain ne rend pas les drapeaux de la routine)
wDecLigne:  ds 1                    ; travail : la ligne dessinee (0 a DEC_VISIBLES - 1)
wDecTitre:  ds DEC_TITRE_MAX + 1    ; un titre de mission, fini par 0
wDecTampon: ds DEC_TAMPON           ; la boite de texte copiee depuis sa banque

SECTION "CarnetPage1_banque0", ROM0

EXPORT CarnetDecouvertes, CarnetDecouvertesTouches, DecInit, DecTitreMission
EXPORT wDecMode, wDecCur, wDecHaut, wDecTitre, wDecTampon

; CarnetDecouvertes : la page. Entree : le tampon vient d'etre rempli par CarnetFond et CarnetReperes. Modifie tout ; n'ecrit que
; dans wCarnetImage.
CarnetDecouvertes:
    ld a, BANQUE_CARNET
    ld hl, DecComposer
    jp AppelLointain

; CarnetDecouvertesTouches : les touches de la page (hTouchesNouvelles), appelee par le carnet (CarnetTouchesPage).
;   Sortie : retenue 1 = touche prise (le carnet recompose la page), retenue 0 = a la charpente. Modifie tout.
CarnetDecouvertesTouches:
    ld a, BANQUE_CARNET
    ld hl, DecTouches
    call AppelLointain
    ld a, [wDecRendu]
    rra                             ; le bit 0 devient la retenue
    ret

; DecInit : au demarrage (demarrage.asm, par AppelLointain) : la memoire de travail n'est pas videe sur une vraie console. Modifie AF.
DecInit:
    xor a
    ld [wDecMode], a
    ld [wDecCur], a
    ld [wDecHaut], a
    ld [wDecRendu], a
    ld [wDecLigne], a
    ret

; DecTitreMission : le titre de la mission A, copie en DE (DEC_TITRE_MAX + 1 octets : 16 caracteres au plus, puis 0).
;   Le titre est dans la banque des textes de la mission (MISSIONS_BANQUE ou la suite) : cette routine, en banque 0, la rend
;   visible le temps de lire, puis remet la banque d'avant. Modifie AF, BC, DE, HL.
DecTitreMission:
    push de
    call MissionTextes              ; hl = les textes de la mission, a = leur banque
    ld b, a
    ldh a, [hBanque]
    ld c, a                         ; c = la banque d'avant
    ld a, b
    call ChangerBanque
    ld a, [hli]                     ; MT_TITRE : la table des textes commence par l'adresse du titre
    ld h, [hl]
    ld l, a
    pop de
    ld b, DEC_TITRE_MAX
.copie
    ld a, [hli]
    and a
    jr z, .fin
    ld [de], a
    inc de
    dec b
    jr nz, .copie
.fin
    xor a
    ld [de], a
    ld a, c
    jp ChangerBanque

; ============================================================
;  Le corps, en banque BANQUE_CARNET (21)
; ============================================================
SECTION "CarnetPage1_corps", ROMX, BANK[BANQUE_CARNET]

DecTxtTitre: db " Découvertes ", 0
DecTxtRetenir:          db "À retenir :", 0
DecTxtInconnu:          db "???", 0
DecTxtCurseur:          db SYMBOLE_CHOIX, 0
DecTxtAideListe:        db SYMBOLE_BOUTON_A, " Lire  ", SYMBOLE_PICT_HAUT, SYMBOLE_SUITE, " Choisir", 0
DecTxtAideDetail:       db SYMBOLE_BOUTON_B, " Retour", 0

; DecNormaliser : rend wDecMode, wDecCur et wDecHaut valables (une memoire non videe, ou une liste qui a change). Entree : wBarreFaites
; a jour. Modifie AF.
DecNormaliser:
    ld a, [wDecMode]
    cp DEC_DETAIL
    jr z, .mode
    xor a                           ; tout ce qui n'est pas DEC_DETAIL est la liste
    ld [wDecMode], a
.mode
    ld a, [wBarreFaites]
    ld b, a
    ld a, [wDecCur]
    cp b
    jr c, .curseurBon
    xor a                           ; curseur hors de la liste (ou liste vide) : la premiere ligne
    ld [wDecCur], a
.curseurBon
    ; la ligne choisie doit etre visible : Haut <= Cur < Haut + DEC_VISIBLES
    ld a, [wDecCur]
    ld b, a
    ld a, [wDecHaut]
    cp b
    jr c, .pasAuDessus              ; Haut < Cur
    ld a, b
    ld [wDecHaut], a                ; Cur <= Haut : la ligne choisie est la premiere visible
    ret
.pasAuDessus
    add DEC_VISIBLES                ; (au plus 39 + 6 : tient sur un octet)
    cp b
    jr z, .descendre                ; Cur = Haut + DEC_VISIBLES : juste sous la derniere ligne visible
    ret nc                          ; Cur < Haut + DEC_VISIBLES : visible
.descendre
    ld a, b
    sub DEC_VISIBLES - 1
    ld [wDecHaut], a                ; la ligne choisie est la derniere visible
    ret

; DecComposer : toute la page dans wCarnetImage. Modifie tout.
DecComposer:
    call BarreCompter               ; wBarreFaites, wBarreTotal et wBarreListe : la liste de ce que le joueur a appris
    call DecNormaliser
    ld a, [wDecMode]
    cp DEC_DETAIL
    jp z, DecComposerDetail
    call BarreAfficher              ; le compteur, la barre, le repere (rangees 1 a 4 : le detail ne les montre pas)
    CTEXTE DecTxtTitre, 1, 0
    CTEXTE DecTxtAideListe, 1, DEC_RANGEE_AIDE
    xor a
    ld [wDecLigne], a
.ligne
    ld a, [wDecHaut]
    ld hl, wDecLigne
    add [hl]                        ; a = l'index de la ligne dans la liste complete
    ld b, a
    ld a, [wBarreTotal]
    cp b
    ret z                           ; plus de ligne a ecrire : le reste de la page est blanc
    ret c
    ld a, [wBarreFaites]
    cp b
    jr z, .pasApprise               ; index = faites : la premiere chose pas encore apprise
    jr c, .pasApprise
    ; --- une chose apprise : son titre, et le curseur si c'est la ligne choisie
    ld hl, wBarreListe
    ld e, b
    ld d, 0
    add hl, de
    ld a, [hl]                      ; le numero de la mission
    ld de, wDecTitre
    push bc
    call DecTitreMission
    pop bc
    ld a, [wDecLigne]
    add DEC_RANGEE_0
    ld c, a
    push bc                         ; b = index, c = rangee
    ld hl, wDecTitre
    ld b, DEC_COL_TEXTE
    call CarnetTexte
    pop bc
    ld a, [wDecCur]
    cp b
    jr nz, .suivante
    ld hl, DecTxtCurseur               ; la ligne choisie : le curseur en colonne 1 (c = la rangee)
    ld b, 1
    call CarnetTexte
    jr .suivante
.pasApprise
    ld a, [wDecLigne]
    add DEC_RANGEE_0
    ld c, a
    ld hl, DecTxtInconnu
    ld b, DEC_COL_TEXTE
    call CarnetTexte
.suivante
    ld hl, wDecLigne
    inc [hl]
    ld a, [hl]
    cp DEC_VISIBLES
    jr c, .ligne
    ret

; DecComposerDetail : le titre en haut, « A retenir : », la phrase, l'aide. Modifie tout.
DecComposerDetail:
    ld hl, wBarreListe
    ld a, [wDecCur]
    ld e, a
    ld d, 0
    add hl, de
    ld a, [hl]                      ; la mission
    push af
    ld de, wDecTitre
    call DecTitreMission
    ld a, CARNET_ESPACE
    ld [wCarnetImage + 1], a        ; une espace devant le titre, comme les titres des autres pages
    ld hl, wDecTitre
    ld b, 2
    ld c, 0
    call CarnetTexte
    CTEXTE DecTxtRetenir, 1, DEC_RANGEE_RETENIR
    CTEXTE DecTxtAideDetail, 1, DEC_RANGEE_RETOUR
    pop af
    call DecChercherTexte           ; bc = le numero de texte, retenue 1 = pas de phrase
    ret c
    call LireEntreeTexte            ; (banque 0) a = banque, hl = adresse
    ld de, wDecTampon
    ld bc, DEC_TAMPON
    call CopierLointain
    ; on saute le nom du locuteur (aucun : juste TXT_FIN), puis chaque ligne
    ld hl, wDecTampon
.nom
    ld a, [hli]
    and a
    jr nz, .nom
    ld b, 0                         ; numero de ligne
.debutLigne
    push hl
    ld hl, wCarnetImage + DEC_RANGEE_PHRASE * CARNET_COLS + 1
    ld de, CARNET_COLS
    ld a, b
.descend
    and a
    jr z, .place
    add hl, de
    dec a
    jr .descend
.place
    ld d, h
    ld e, l
    pop hl
.car
    ld a, [hli]
    and a
    jr z, .fini                     ; TXT_FIN
    cp TXT_LIGNE
    jr z, .ligneSuivante
    cp TXT_ATTENTE
    jr z, .fini
    ld [de], a
    inc de
    jr .car
.ligneSuivante
    inc b
    jr .debutLigne
.fini
    ret

; DecChercherTexte : A = numero de mission -> BC = le numero de son texte (TEXTE_DEC_xxx), retenue 0 ; retenue 1 = pas de phrase pour
; cette mission (TableDecouvertes n'a pas sa ligne). Modifie AF, BC, HL.
DecChercherTexte:
    ld b, a
    ld hl, TableDecouvertes
.cherche
    ld a, [hli]
    cp $FF
    jr z, .rien                     ; fin de la table
    cp b
    jr z, .trouve
    inc hl
    inc hl
    jr .cherche
.trouve
    ld a, [hli]
    ld c, a
    ld b, [hl]
    and a
    ret                             ; retenue 0
.rien
    scf
    ret

; ------------------------------------------------------------
;  Les touches
; ------------------------------------------------------------
; DecTouches : CarnetDecouvertesTouches, dans la banque lointaine : range la retenue dans wDecRendu.
DecTouches:
    call DecTouches0
    ld a, 0
    rla
    ld [wDecRendu], a
    ret

; DecTouches0 : retenue 1 = touche prise. Modifie tout.
DecTouches0:
    call DecNormaliser              ; (la liste wBarreListe est celle de la derniere composition : la page vient d'etre dessinee)
    ldh a, [hTouchesNouvelles]
    ld b, a
    bit TOUCHE_START, b
    jr nz, .pasPrise                ; Start ferme toujours le carnet
    ld a, [wDecMode]
    and a
    jr nz, .detail
    bit TOUCHE_A, b
    jr nz, .a
    bit TOUCHE_BAS, b
    jr nz, .bas
    bit TOUCHE_HAUT, b
    jr nz, .haut
.pasPrise
    ld a, b
    and (1 << TOUCHE_B) | (1 << TOUCHE_START) | (1 << TOUCHE_GAUCHE) | (1 << TOUCHE_DROITE)
    jr z, .rien                     ; pas de touche, ou A / haut / bas sans effet : rien a remettre
    xor a                           ; la page est quittee (page tournee ou carnet ferme) : la liste, curseur au debut
    ld [wDecMode], a
    ld [wDecCur], a
    ld [wDecHaut], a
.rien
    and a                           ; retenue 0
    ret
.detail
    bit TOUCHE_B, b
    jr z, .pasPrise
    xor a                           ; B : retour a la liste (le curseur reste sur la meme ligne)
    ld [wDecMode], a
    scf
    ret
.a
    ld a, [wBarreFaites]
    and a
    jr z, .rien                     ; rien a lire
    ld hl, wBarreListe
    ld a, [wDecCur]
    ld e, a
    ld d, 0
    add hl, de
    ld a, [hl]
    call DecChercherTexte
    jr c, .rien                     ; pas de phrase pour cette mission : A ne fait rien
    ld a, DEC_DETAIL
    ld [wDecMode], a
    scf
    ret
.bas
    ld a, [wBarreFaites]
    and a
    jr z, .rien
    ld c, a                         ; c = nombre de lignes choisissables
    ld a, [wDecCur]
    inc a
    cp c
    jr c, .pose
    xor a                           ; apres la derniere : la premiere
    jr .pose
.haut
    ld a, [wBarreFaites]
    and a
    jr z, .rien
    ld c, a
    ld a, [wDecCur]
    and a
    jr nz, .moins
    ld a, c                         ; avant la premiere : la derniere
.moins
    dec a
.pose
    ld [wDecCur], a
    scf
    ret

; ------------------------------------------------------------
;  TableDecouvertes : une ligne par chose a apprendre : le numero de la mission (M_xxx : donnees/missions) et le numero de son
;  texte (TEXTE_DEC_xxx : donnees/textes/decouvertes.txt, une boite de trois lignes de 18 caracteres : la phrase retenue).
;  Fin de table : $FF. Une ligne de plus = une decouverte de plus : le code ne change pas.
; ------------------------------------------------------------
MACRO DECOUVERTE
    db M_\1
    dw TEXTE_DEC_\1
ENDM

TableDecouvertes:
    DECOUVERTE DERRIERE_LA_GRILLE
    DECOUVERTE CINQ_LIEUX
    DECOUVERTE MON_SAC
    DECOUVERTE LE_SAC_DE_SPORT
    DECOUVERTE JE_RESPIRE
    DECOUVERTE LE_BON_CHEMIN
    DECOUVERTE LES_TROIS_PORTES
    DECOUVERTE QUATRE_ADULTES
    DECOUVERTE MOT_DE_RETARD
    DECOUVERTE OSER_DEMANDER
    DECOUVERTE A_QUI_PARLER
    DECOUVERTE CARNET_DE_LIAISON
    DECOUVERTE CAHIER_OUBLIE
    DECOUVERTE PREMIER_PLATEAU
    DECOUVERTE LIRE_LE_PANNEAU
    DECOUVERTE LA_RECREATION
    DECOUVERTE UN_COIN_CALME
    DECOUVERTE AIDER_LOUANE
    DECOUVERTE KARATE
    DECOUVERTE LE_CDI
    DECOUVERTE MA_PERMANENCE
    DECOUVERTE UN_LIVRE_COURT
    DECOUVERTE LE_VESTIAIRE
    DECOUVERTE A_L_ETANG
    DECOUVERTE AUX_JARDINS
    DECOUVERTE AVEC_ROUXY
    DECOUVERTE DOUDOU_PERDU
    DECOUVERTE LE_PLAN_DU_HALL
    DECOUVERTE A_SON_RYTHME
    DECOUVERTE LE_JEU_DE_ROLES
    DECOUVERTE UN_PAIN_MERCI
    db $FF

INCLUDE "carnet/barre.asm"          ; la barre et le compteur (meme banque que la page)
