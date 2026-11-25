; ============================================================
;  Carnet, page 5 Episodes (avancement, rejouer) (ticket T42)
;  Chantier K (carnet). Charpente posee par T39 : la page est branchee dans TablePagesCarnet et TablePagesTouches
;  (carnet.asm). Ses etiquettes sont dans l'EXPORT ci-dessous ; ses variables dans une SECTION a elle ; ses sections
;  ROM s'appellent CarnetPage5_xxx (tools/budget.py les reconnait ainsi).
;
;  CONTRAT DE LA PAGE
;    - Entree : CarnetPage5 par la charpente (apres CarnetFond et CarnetReperes). Elle ecrit seulement dans
;      wCarnetImage. Elle compose d'apres son etat (wP5Mode...), comme la page 6 : le carnet la recompose apres
;      chaque touche prise (retenue 1).
;    - Ce qu'elle montre : LISTE (wP5Mode = P5_LISTE) : tous les episodes de l'aventure du personnage joue (ceux de
;      TableEpisodes qui ont un titre, de 6 a 32 par aventure ; au dela de P5_VISIBLES lignes la liste defile), un par
;      rangee, avec leur avancement : coche = fini (bit de wEpisodesTermines), fleche = en cours (wEpisodeEnCours),
;      case vide = pas encore. Ni note ni appreciation. Seuls les episodes FINIS recoivent le curseur.
;      CHOIX (P5_CHOIX) : apres A sur un episode fini : « Tout l'episode » puis chacune de ses missions.
;    - Touches : CarnetPage5Touches (TablePagesTouches, appelee a chaque image par le carnet).
;        liste : haut / bas = l'episode fini d'avant / d'apres ; A = le choix ; B, Start, gauche, droite = a la charpente.
;        choix : haut / bas = la ligne ; A = rejouer ; B = revient a la liste (retenue 1) ; Start, gauche, droite = charpente.
;        A rejouer : ferme le carnet (FermerCarnet) PUIS appelle RejouerEpisode ou RejouerMission (rejouer.asm, T37).
;        Refuse (retenue 1 de T37, rien n'a bouge) : le carnet est rouvert dans la meme image et la page dit
;        « Rejeu impossible. ». Accepte : le carnet reste ferme, hEtat = ETAT_TRANSITION (le jeu fait le reste).
;        PENDANT UNE MISSION (wMissionEnCours) la page est inerte : A, haut et bas ne font rien et la page le dit
;        (« Mission en cours. »). B, Start, gauche et droite restent a la charpente.
;      Quand on quitte la page (B, Start, gauche, droite) elle se remet en liste, curseur sur le premier fini.
;    - Ce qu'elle laisse derriere elle : rien de sauvegarde. Un rejeu lance : voir rejouer.asm.
;
;  Le corps de la page vit en banque BANQUE_CARNET ; la banque 0 n'a que les entrees (3), la lecture d'un episode (la
;  table est dans une autre banque) et le lancement.
; ============================================================

DEF P5_LISTE     EQU 0      ; wP5Mode
DEF P5_CHOIX     EQU 1
DEF P5_VISIBLES  EQU 12     ; lignes de la liste (rangees 2 a 13)
DEF P5_RANGEE_0  EQU 2      ; la premiere rangee de la liste
DEF P5_RANGEE_MSG EQU 14    ; un message
DEF P5_RANGEE_AIDE EQU 15   ; le rappel des touches
DEF P5_AUCUN     EQU $FF    ; wP5Cur : aucun episode fini a choisir
DEF P5_FINI      EQU 2      ; wP5Etat : fini, en cours (1), pas encore (0)
DEF P5_EN_COURS  EQU 1
DEF P5_TITRE_MAX EQU 15     ; caracteres d'un titre dans la liste (colonnes 4 a 18)
DEF P5_MISSION_MAX EQU 16   ; caracteres d'un titre de mission dans le choix (colonnes 3 a 18)
DEF P5_MSG_RIEN  EQU 0
DEF P5_MSG_REFUS EQU 1
DEF P5_LANCE_EPISODE EQU 1  ; wP5Lancer
DEF P5_LANCE_MISSION EQU 2

SECTION "CarnetPage5_vars", WRAM0
wP5Mode:     ds 1           ; P5_LISTE ou P5_CHOIX
wP5Cur:      ds 1           ; liste : l'index (dans wP5Liste) de l'episode choisi, P5_AUCUN s'il n'y en a pas
wP5Haut:     ds 1           ; liste : l'index de la premiere ligne visible
wP5ChoixCur: ds 1           ; choix : 0 = l'episode entier, k = la mission k (1 a 4)
wP5Ep:       ds 1           ; le numero de l'episode du choix
wP5Msg:      ds 1           ; P5_MSG_...
wP5Nb:       ds 1           ; episodes dans la liste
wP5Liste:    ds 32          ; leurs numeros (EP_xxx), par rang croissant
wP5Etat:     ds 32          ; leur avancement (0, P5_EN_COURS, P5_FINI)
wP5Entree:   ds 5           ; l'episode lu : nombre de missions, puis leurs numeros
wP5Titre:    ds P5_TITRE_MAX + 1   ; son titre (premiere ligne), fini par 0 ; vide = pas d'episode a ce numero
wP5Inerte:   ds 1           ; 1 = une mission est en cours : la page ne prend rien
wP5Rang:     ds 1           ; travail : la rangee dessinee
wP5Idx:      ds 1           ; travail : la ligne dessinee
wP5Lancer:   ds 1           ; demande de la banque du corps a la banque 0 : 0, P5_LANCE_EPISODE, P5_LANCE_MISSION
wP5Cible:    ds 1           ; le numero a rejouer
wP5Rendu:    ds 1           ; la retenue de P5Touches (AppelLointain ne rend pas les drapeaux de la routine)

SECTION "CarnetPage5_banque0", ROM0

EXPORT CarnetPage5, CarnetPage5Touches, P5Lire, P5Ajuster, P5Deplacer, P5Composer
EXPORT wP5Mode, wP5Cur, wP5Haut, wP5ChoixCur, wP5Ep, wP5Msg, wP5Nb, wP5Liste, wP5Etat, wP5Entree, wP5Titre, wP5Inerte, P5Init

; CarnetPage5 : la page « Épisodes ».
;   Entree : le tampon wCarnetImage vient d'etre rempli par CarnetFond et CarnetReperes ; wCarnetPage = CARNET_PAGE_EPISODES.
;   Sortie : retour avec ret ; modifie tout ; ecrit seulement dans wCarnetImage (jamais en memoire video).
CarnetPage5:
    ld a, BANQUE_CARNET
    ld hl, P5Composer
    jp AppelLointain

; CarnetPage5Touches : appelee a chaque image par le carnet quand la page 5 est affichee (CarnetTouchesPage).
;   Sortie : retenue 1 = touche prise (le carnet recompose la page), retenue 0 = a la charpente.
;   A sur « rejouer » : ferme le carnet puis lance le rejeu (voir le contrat en tete). Modifie tout.
CarnetPage5Touches:
    xor a
    ld [wP5Lancer], a
    ld a, BANQUE_CARNET
    ld hl, P5Touches
    call AppelLointain
    ld a, [wP5Lancer]
    and a
    jr nz, .lancer
    ld a, [wP5Rendu]
    rra                         ; le bit 0 devient la retenue
    ret
.lancer
    call FermerCarnet           ; hCarnet = 0 et ETAT_EXPLORATION : T37 l'exige (comme VoyageOuvrir)
    ld a, [wP5Lancer]
    cp P5_LANCE_EPISODE
    ld a, [wP5Cible]            ; (ld ne change pas les drapeaux)
    jr nz, .mission
    call RejouerEpisode         ; retenue 1 = refuse, rien n'a bouge
    jr .retour
.mission
    call RejouerMission
.retour
    jr c, .refus
    xor a                       ; c'est parti : la page repart de zero pour la prochaine fois
    ld [wP5Mode], a
    ld [wP5Cur], a
    ld [wP5Haut], a
    ld [wP5Msg], a
    ldh [hTouchesNouvelles], a  ; le carnet, juste apres, ne doit pas revoir ce A
    ret                         ; retenue 0
.refus
    ld a, ETAT_CARNET           ; on rouvre dans la meme image : la fenetre n'a pas eu le temps de s'eteindre
    ldh [hEtat], a
    ld a, 1
    ldh [hCarnet], a
    ld a, P5_MSG_REFUS
    ld [wP5Msg], a
    scf                         ; le carnet recompose la page (avec le message)
    ret

; P5Lire : C = numero d'episode -> wP5Entree (nombre de missions, puis leurs 4 numeros) et wP5Titre (le titre, sa premiere
;   ligne, P5_TITRE_MAX caracteres au plus, fini par 0). Premier octet de wP5Titre a 0 = il n'y a pas d'episode a ce numero.
;   TableEpisodes est dans BANQUE_EPISODES : cette routine, en banque 0, la rend visible le temps de lire. Modifie tout.
P5Lire:
    xor a
    ld [wP5Titre], a
    ld a, c
    cp NB_EPISODES
    ret nc
    ldh a, [hBanque]
    push af
    ld a, BANQUE_EPISODES
    call ChangerBanque
    call EpisodeAdresse         ; HL = l'entree de C
    ld de, wP5Entree
    ld b, EPI_TITRE             ; nombre de missions + leurs 4 numeros
.entree
    ld a, [hli]
    ld [de], a
    inc de
    dec b
    jr nz, .entree
    ld a, [hli]                 ; EPI_TITRE : l'adresse du titre
    ld h, [hl]
    ld l, a
    or h
    jr z, .fin                  ; 0 = pas d'episode
    ld de, wP5Titre
    ld b, P5_TITRE_MAX
.titre
    ld a, [hli]
    and a
    jr z, .fini
    cp TXT_LIGNE
    jr z, .fini                 ; la premiere ligne seulement
    ld [de], a
    inc de
    dec b
    jr nz, .titre
.fini
    xor a
    ld [de], a
.fin
    pop af
    jp ChangerBanque

TxtTitrePage5:  db " Épisodes ", 0

; ============================================================
;  Le corps, dans la banque du chantier
; ============================================================
SECTION "CarnetPage5_corps", ROMX, BANK[BANQUE_CARNET]

; P5Case : B = colonne, C = rangee -> HL = la case du tampon. BC rendus. Modifie AF, HL.
P5Case:
    push de
    ld hl, wCarnetImage
    ld de, CARNET_COLS
    ld a, c
    and a
.rangee
    jr z, .colonne
    add hl, de
    dec a
    jr .rangee
.colonne
    ld e, b
    ld d, 0
    add hl, de
    pop de
    ret

; P5EtatDe : D = un index de la liste -> A = son avancement. Garde D. Modifie HL, E.
P5EtatDe:
    push de
    ld hl, wP5Etat
    ld e, d
    ld d, 0
    add hl, de
    pop de
    ld a, [hl]
    ret

; P5Statut : B = le premier numero de l'aventure, C = le rang (0 a 31) -> A = P5_FINI, P5_EN_COURS ou 0. Modifie D, E, HL.
P5Statut:
    ld a, c
    rrca
    rrca
    rrca
    and %00011111               ; rang / 8 : l'octet
    ld e, a
    ld d, 0
    ld hl, wEpisodesTermines
    add hl, de
    ld d, [hl]
    ld a, c
    and %00000111
    ld e, a                     ; le bit
    ld a, d
    inc e
.decale
    dec e
    jr z, .pret
    rrca
    jr .decale
.pret
    rra                         ; le bit 0 passe dans la retenue
    ld a, P5_FINI
    ret c
    ld a, b
    add c
    ld d, a
    ld a, [wEpisodeEnCours]
    cp d
    ld a, P5_EN_COURS
    ret z
    xor a
    ret

; P5Construire : remplit wP5Liste, wP5Etat, wP5Nb pour l'aventure du personnage joue. Modifie tout.
P5Construire:
    xor a
    ld [wP5Nb], a
    ld a, [wHerosJoue]
    add a
    add a
    add a
    add a
    add a                       ; x 32 (EPISODE_RANGS_MAX) : le numero du premier episode de l'aventure
    ld b, a
    ld c, 0                     ; le rang
.rang
    ld a, b
    add c
    cp NB_EPISODES
    ret nc
    push bc
    ld c, a
    call P5Lire
    pop bc
    ld a, [wP5Titre]
    and a
    jr z, .suivant              ; pas d'episode a ce rang
    call P5Statut               ; A = l'avancement
    push af
    ld a, [wP5Nb]
    ld e, a
    ld d, 0
    ld hl, wP5Etat
    add hl, de
    pop af
    ld [hl], a
    ld hl, wP5Liste
    add hl, de
    ld a, b
    add c
    ld [hl], a
    ld a, e
    inc a
    ld [wP5Nb], a
.suivant
    inc c
    ld a, c
    cp EPISODE_RANGS_MAX
    jr nz, .rang
    ret

; P5Ajuster : met le curseur sur un episode fini (le premier a partir de wP5Cur, en bouclant), ou P5_AUCUN ; fait defiler
; la liste pour que la ligne choisie se voie. Modifie tout.
P5Ajuster:
    ld a, [wP5Nb]
    and a
    jr z, .aucun
    ld b, a
    ld a, [wP5Cur]
    cp b
    jr c, .ok
    xor a                       ; hors liste (ou P5_AUCUN) : on repart du debut
.ok
    ld d, a
    ld c, b                     ; autant d'essais que d'episodes
.cherche
    call P5EtatDe
    cp P5_FINI
    jr z, .trouve
    inc d
    ld a, d
    cp b
    jr c, .suite
    ld d, 0
.suite
    dec c
    jr nz, .cherche
.aucun
    ld a, P5_AUCUN
    ld [wP5Cur], a
    xor a
    ld [wP5Haut], a
    ret
.trouve
    ld a, d
    ld [wP5Cur], a
    ld a, [wP5Haut]
    ld b, a
    ld a, d
    cp b
    jr nc, .pasAvant
    ld [wP5Haut], a             ; au-dessus de la fenetre : elle remonte
    ret
.pasAvant
    ld a, b
    add P5_VISIBLES
    ld e, a
    ld a, d
    cp e
    ret c                       ; dans la fenetre
    ld a, d
    sub P5_VISIBLES - 1         ; en dessous : la ligne choisie devient la derniere
    ld [wP5Haut], a
    ret

; P5Deplacer : B = 1 (bas) ou $FF (haut) -> wP5Cur sur l'episode fini d'apres ou d'avant, en bouclant. Modifie tout.
P5Deplacer:
    ld a, [wP5Nb]
    ld c, a                     ; autant d'essais que d'episodes
    ld a, [wP5Cur]
    ld d, a
.pas
    ld a, d
    add b
    ld d, a
    cp $FF
    jr nz, .pasHaut
    ld a, [wP5Nb]
    dec a
    ld d, a
    jr .teste
.pasHaut
    ld a, [wP5Nb]
    cp d
    jr nz, .teste
    ld d, 0
.teste
    call P5EtatDe
    cp P5_FINI
    jr z, .trouve
    dec c
    jr nz, .pas
    ret
.trouve
    ld a, d
    ld [wP5Cur], a
    ret

; ------------------------------------------------------------
; P5Init (T97) : mise a zero des variables de la page, UNE fois au demarrage (InitChangement l'appelle, comme P6Init).
; Pourquoi : la memoire de travail n'est pas videe au demarrage (PyBoy la met a zero, une vraie console et mGBA non).
; wP5Haut valait $FF : la liste d'episodes s'ouvrait defilee tout en bas (mesure : TIMSTAR_WRAM=FF, test_carnet_episodes).
; Modifie AF.
; ------------------------------------------------------------
P5Init:
    xor a
    ld [wP5Mode], a             ; la liste
    ld [wP5Cur], a
    ld [wP5Haut], a             ; la premiere ligne en haut
    ld [wP5ChoixCur], a
    ld [wP5Ep], a
    ld [wP5Msg], a
    ld [wP5Nb], a
    ld [wP5Inerte], a
    ld [wP5Lancer], a
    ld [wP5Cible], a
    ld [wP5Rendu], a
    ret

; ------------------------------------------------------------
; P5Composer : toute la page (titre, liste ou choix, curseur, message). Modifie tout.
; ------------------------------------------------------------
P5Composer:
    CTEXTE TxtTitrePage5, 1, 0
    ld a, [wP5Mode]
    cp P5_CHOIX + 1
    jr c, .modeBon
    xor a                       ; l'etat d'avant le demarrage : la liste
    ld [wP5Mode], a
.modeBon
    ld a, [wMissionEnCours]
    cp MISSION_AUCUNE
    ld a, 0
    jr z, .inerte
    inc a
.inerte
    ld [wP5Inerte], a
    call P5Construire
    call P5Ajuster
    ld a, [wP5Mode]
    cp P5_CHOIX
    jp z, P5ComposerChoix
    ; ---- la liste
    ld a, [wP5Nb]
    and a
    jr nz, .liste
    CTEXTE TxtP5Aucun, 2, 4
    ret
.liste
    ld a, [wP5Haut]
    ld [wP5Idx], a
    ld a, P5_RANGEE_0
    ld [wP5Rang], a
.ligne
    call P5Ligne
    ld a, [wP5Idx]
    inc a
    ld [wP5Idx], a
    ld hl, wP5Nb
    cp [hl]
    jr z, .fini                 ; la liste est finie
    ld a, [wP5Rang]
    inc a
    ld [wP5Rang], a
    cp P5_RANGEE_0 + P5_VISIBLES
    jr nz, .ligne
    ld a, SYMBOLE_SUITE         ; il y en a d'autres plus bas
    ld [wCarnetImage + CARNET_COLS * (P5_RANGEE_0 + P5_VISIBLES - 1) + 18], a
.fini
    ld a, [wP5Inerte]
    and a
    jr z, .libre
    CTEXTE TxtP5Inerte, 1, P5_RANGEE_AIDE
    jr P5Message
.libre
    ld a, [wP5Cur]
    cp P5_AUCUN
    jr nz, .rejouable
    CTEXTE TxtP5Rien, 1, P5_RANGEE_AIDE
    jr P5Message
.rejouable
    CTEXTE TxtP5Rejouer, 1, P5_RANGEE_AIDE
    ; tombe sur P5Message

; P5Message : le message de la page (rangee P5_RANGEE_MSG). Modifie tout.
P5Message:
    ld a, [wP5Msg]
    cp P5_MSG_REFUS
    ret nz
    CTEXTE TxtP5Refus, 1, P5_RANGEE_MSG
    ret

; P5Ligne : dessine la ligne wP5Idx de la liste a la rangee wP5Rang : l'avancement (colonne 2), le titre (colonne 4) et,
; si c'est l'episode choisi et que la page n'est pas inerte, le curseur (colonne 1). Modifie tout.
P5Ligne:
    ld a, [wP5Idx]
    ld d, a
    call P5EtatDe
    cp P5_FINI
    ld a, SYMBOLE_COCHE
    jr z, .pose
    ld a, [wP5Idx]
    ld d, a
    call P5EtatDe
    cp P5_EN_COURS
    ld a, SYMBOLE_SUITE
    jr z, .pose
    ld a, SYMBOLE_PICT_CASE
.pose
    push af
    ld a, [wP5Rang]
    ld c, a
    ld b, 2
    call P5Case
    pop af
    ld [hl], a
    ld a, [wP5Idx]
    ld e, a
    ld d, 0
    ld hl, wP5Liste
    add hl, de
    ld c, [hl]
    call P5Lire                 ; wP5Titre
    ld a, [wP5Rang]
    ld c, a
    ld b, 4
    ld hl, wP5Titre
    call CarnetTexte
    ld a, [wP5Inerte]
    and a
    ret nz
    ld a, [wP5Cur]
    ld b, a
    ld a, [wP5Idx]
    cp b
    ret nz
    ld a, [wP5Rang]
    ld c, a
    ld b, 1
    call P5Case
    ld [hl], SYMBOLE_CHOIX
    ret

; P5ComposerChoix : « Tout l'episode » et les missions de l'episode wP5Ep, le curseur sur wP5ChoixCur. Modifie tout.
P5ComposerChoix:
    ld a, [wP5Ep]
    ld c, a
    call P5Lire                 ; wP5Entree et wP5Titre : (P5Construire les avait remplacees)
    ld hl, wP5Titre
    ld b, 2
    ld c, 2
    call CarnetTexte
    CTEXTE TxtP5Tout, 3, 4
    xor a
    ld [wP5Idx], a
.mission
    ld a, [wP5Idx]
    ld hl, wP5Entree
    cp [hl]
    jr z, .curseur
    ld e, a
    ld d, 0
    ld hl, wP5Entree + 1
    add hl, de
    ld a, [hl]
    call EpisodeTitreMission    ; wEcTitreMission : le titre de la mission
    xor a
    ld [wEcTitreMission + P5_MISSION_MAX], a
    ld a, [wP5Idx]
    add 5
    ld c, a
    ld b, 3
    ld hl, wEcTitreMission
    call CarnetTexte
    ld a, [wP5Idx]
    inc a
    ld [wP5Idx], a
    jr .mission
.curseur
    ld a, [wP5ChoixCur]
    add 4
    ld c, a
    ld b, 1
    call P5Case
    ld [hl], SYMBOLE_CHOIX
    CTEXTE TxtP5Rejouer, 1, P5_RANGEE_AIDE
    CTEXTE TxtP5Retour, 11, P5_RANGEE_AIDE         ; « A Rejouer » (colonnes 1 a 9) et « B Retour » (11 a 18) sur la meme rangee
    jp P5Message

; ------------------------------------------------------------
; Les touches
; ------------------------------------------------------------
; P5Touches : CarnetPage5Touches, dans la banque lointaine : range la retenue dans wP5Rendu.
P5Touches:
    call P5Touches0
    ld a, 0
    rla
    ld [wP5Rendu], a
    ret

; P5Touches0 : retenue 1 = touche prise. Modifie tout. Un lancement est demande par wP5Lancer / wP5Cible (retenue 0).
P5Touches0:
    ldh a, [hTouchesNouvelles]
    ld b, a
    ld a, [wMissionEnCours]
    cp MISSION_AUCUNE
    jr nz, .pasPrise            ; pendant une mission : la page est inerte
    bit TOUCHE_START, b
    jr nz, .pasPrise            ; Start ferme toujours le carnet
    ld a, [wP5Mode]
    and a
    jr nz, .choix
    bit TOUCHE_A, b
    jr nz, .aListe
    jr .croix
.choix
    bit TOUCHE_B, b
    jr nz, .retourListe
    bit TOUCHE_A, b
    jr nz, .aChoix
.croix
    bit TOUCHE_BAS, b
    jr nz, .bas
    bit TOUCHE_HAUT, b
    jr nz, .haut
.pasPrise
    ld a, b
    and (1 << TOUCHE_B) | (1 << TOUCHE_START) | (1 << TOUCHE_GAUCHE) | (1 << TOUCHE_DROITE)
    jr z, .rien                 ; pas de touche, ou A / haut / bas ignores : rien a remettre
    xor a                       ; la page est quittee (page tournee ou carnet ferme) : la liste, curseur au debut
    ld [wP5Mode], a
    ld [wP5Cur], a
    ld [wP5Haut], a
    ld [wP5Msg], a
.rien
    and a                       ; retenue 0
    ret
.bas
    ld c, 1
    jr .bouge
.haut
    ld c, $FF
.bouge
    xor a
    ld [wP5Msg], a
    ld a, [wP5Mode]
    and a
    jr nz, .bougeChoix
    ld a, [wP5Cur]
    cp P5_AUCUN
    jr z, .rien                 ; rien a choisir
    ld b, c
    call P5Deplacer
    scf
    ret
.bougeChoix
    ld a, [wP5Entree]
    inc a
    ld d, a                     ; les lignes : l'episode entier + ses missions
    ld a, [wP5ChoixCur]
    add c
    cp $FF
    jr nz, .pasDessus
    ld a, d
    dec a
.pasDessus
    cp d
    jr c, .poseChoix
    xor a
.poseChoix
    ld [wP5ChoixCur], a
    scf
    ret
.aListe
    ld a, [wP5Cur]
    cp P5_AUCUN
    jr z, .rien
    ld e, a
    ld d, 0
    ld hl, wP5Liste
    add hl, de
    ld a, [hl]
    ld [wP5Ep], a
    ld c, a
    call P5Lire                 ; wP5Entree : le choix s'appuie dessus
    xor a
    ld [wP5ChoixCur], a
    ld [wP5Msg], a
    ld a, P5_CHOIX
    ld [wP5Mode], a
    scf
    ret
.retourListe
    xor a
    ld [wP5Mode], a
    ld [wP5Msg], a
    scf
    ret
.aChoix
    xor a
    ld [wP5Msg], a
    ld a, [wP5ChoixCur]
    and a
    jr nz, .uneMission
    ld a, [wP5Ep]
    ld [wP5Cible], a
    ld a, P5_LANCE_EPISODE
    ld [wP5Lancer], a
    and a                       ; retenue 0
    ret
.uneMission
    ld e, a
    ld d, 0
    ld hl, wP5Entree            ; l'octet 0 est le nombre : la mission k est a l'octet k
    add hl, de
    ld a, [hl]
    ld [wP5Cible], a
    ld a, P5_LANCE_MISSION
    ld [wP5Lancer], a
    and a
    ret

TxtP5Aucun:   db "Aucun épisode.", 0
TxtP5Tout:    db "Tout l'épisode", 0
TxtP5Inerte:  db "Mission en cours.", 0
TxtP5Rien:    db "Rien à rejouer.", 0
TxtP5Refus:   db "Rejeu impossible.", 0
TxtP5Rejouer: db SYMBOLE_BOUTON_A, " Rejouer", 0
TxtP5Retour:  db SYMBOLE_BOUTON_B, " Retour", 0
