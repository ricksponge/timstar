; ============================================================
;  Carnet, page 3 sur 3 : REGLAGES (garder, options, effacer, tresor) (ticket T40 ; CARNET3 : elle s'appelait « Personnages »)
;  CARNET3 (26 novembre 2026) : c'est la troisieme et derniere page (CARNET_PAGE_REGLAGES). Le titre dit « Réglages ». Le menu n'a PAS de
;  ligne « Changer de personnage » (retiree par T80) ; le mecanisme (P6_QUI, P6_JOUER, ChangerHeros) reste pour les scenes d'empathie.
;  Les noms P6_xxx, CarnetPage6 et CarnetPage6Touches ne changent pas (des tests et changement.asm les lisent).
;  Chantier K (carnet). Charpente posee par T39 : la page est branchee dans TablePagesCarnet
;  (carnet.asm) et sait afficher SON TITRE. Son CONTENU est le travail de T40.
;
;  Il est deja inclus par main.asm : le ticket qui le remplit change le CONTENU des routines (et ajoute les
;  siennes), sans toucher a main.asm, boucle.asm ni materiel.inc, qui sont geles pour tout le jalon 2.
;  Ses variables : une SECTION a lui, a la fin de ce fichier (jamais dans variables.inc). Ses constantes : un
;  fichier .inc a lui, inclus d'ici et de nulle part ailleurs.
;  Ses etiquettes : les lister dans un EXPORT (sans cela rgbasm ne les met pas dans le fichier .sym si rien ne les appelle).
;  Nommer ses sections ROM CarnetPage6_xxx (par exemple CarnetPage6_banque0) : tools/budget.py les reconnait ainsi.
;  Si le contenu devient gros, son corps peut vivre en banque BANQUE_CARNET (21, vide aujourd'hui) :
;  la routine ci-dessous reste en banque 0 et appelle le corps avec AppelLointain (a = banque, hl = routine).
;
;
;  CONTRAT DE LA PAGE (T40)
;    - Entree : CarnetPage6 par la charpente (comme les autres pages). Elle compose d'apres l'etat de la page.
;    - Touches : CarnetPage6Touches, que le carnet appelle quand la page 6 est affichee (hTouchesNouvelles).
;      Retenue 1 = touche prise par la page (le carnet ne fait rien), retenue 0 = a la charpente (page suivante,
;      fermer). Au menu, gauche, droite, B et Start sont a la charpente ; dans un sous-menu, gauche, droite et B
;      sont pris par la page (B revient au menu) et Start ferme toujours le carnet.
;    - Sortie : rien a rendre. La page ecrit dans wCarnetImage et laisse le carnet la recomposer
;      et la renvoyer (CarnetTouchesPage, T48) : un appui = environ 12 images de redessin.
;    - Ce que la page laisse derriere elle : des options dans SVC_OPTIONS (et sur le terrain : wSonCoupe,
;      wCoffreEclairs) ; une sauvegarde quand une option change ou qu'on garde la partie.
;
;  LES BITS DE SVC_OPTIONS (un seul endroit : ici ; sauvegarde.inc dit seulement « options »)
;    bits 0 et 1 : vitesse du texte, RESERVES (pas encore branches : dialogue.asm remet le rythme a chaque texte)
;    bit  2      : eclairs du coffre, 1 = oui. C'est COFFRE_OPT_ECLAIRS (coffre.asm, pose par T45) : il n'a pas bouge
;    bit  3      : son coupe, 1 = silence (meme sens que wSonCoupe, T56)
;    bits 4 a 6  : libres
;    bit  7      : « le joueur a deja regle ses options ». A 0 (partie neuve), on ne touche a rien : le jeu garde ses
;                  valeurs d'origine (son oui, eclairs oui). Sans lui, un octet a zero voudrait dire « eclairs : non ».
;  OptionsAppliquer remet ces bits dans wSonCoupe et wCoffreEclairs ; elle est appelee par ReprendreOuCommencer.
;
;  EFFACER : deux confirmations, curseur sur « Non » chaque fois. Efface UN personnage (au choix). Jamais la
;  collection, ni le bloc commun. Le personnage joue repart de zero sur place (mission, points ; ses drapeaux propres) ; les trois autres sont remis a zero dans la cartouche.
;  CHANGER (T38) : la 1re ligne du menu. Refusee pendant une mission (P6_MSG_MISSION). Sinon : on choisit le personnage
;  (P6_QUI, le curseur part sur un AUTRE que le joueur), puis « Jouer avec : X » (P6_JOUER, curseur sur Oui) ; Oui appelle
;  ChangerHeros (changement.asm), qui garde la partie, change et ferme le carnet. Le curseur du menu ne part JAMAIS sur
;  « Changer » a l'ouverture : wP6Cur vaut 1 (« Garder ») au demarrage (InitChangement) et quand on quitte la page.
;  « effacer » garde un bloc valable (EN_COURS) pour le joueur (T28 : la copie se prend en entier, un bloc
;  « jamais joue » ferait refuser la copie ET perdre la collection).
;  T71 : « effacer » ne touche QUE la moitie propre du personnage (SVP_DRAPEAUX, dans son bloc). La moitie commune
;  (wDrapeaux / SVC_DRAPEAUX : jalon 1, moteur, evenements, coffres) ne bouge jamais : les trois autres la partagent.
; ============================================================

DEF OPT_BIT_SON_COUPE  EQU 3
DEF OPT_BIT_POSEES     EQU 7
DEF OPT_MASQUE_GARDE   EQU %01110011   ; les bits que cette page ne change pas (vitesse, libres)
ASSERT (OPT_MASQUE_GARDE & ((1 << COFFRE_OPT_ECLAIRS) | (1 << OPT_BIT_SON_COUPE) | (1 << OPT_BIT_POSEES))) == 0

; les ecrans de la page (wP6Mode)
DEF P6_MENU    EQU 0
DEF P6_OPTIONS EQU 1
DEF P6_CHOIX   EQU 2    ; quel personnage effacer
DEF P6_CONF1   EQU 3    ; premiere confirmation
DEF P6_CONF2   EQU 4    ; seconde confirmation
; T103 : la case ou Timothee arrive apres le tresor (BOURG-16, ses pieds ; regard vers le bas). L'etoile est juste en dessous : colonne 8, ligne 11
; (donnees/ecrans/bourg-16.txt, ligne « perso etoile »). Une seule definition : les tests la lisent ici.
DEF ETOILE_ARR_COL   EQU 8
DEF ETOILE_ARR_LIGNE EQU 10
DEF P6_QUI    EQU 5    ; T38 : avec quel personnage jouer
DEF P6_JOUER  EQU 6    ; T38 : « Jouer avec : X »
DEF P6_TRESOR EQU 7    ; T76 : l'indice du tresor (8 boites ; fond sombre, une etoile)
DEF P6_NB_MODES EQU 8
DEF TRESOR_BOITES   EQU 8   ; les huit boites de donnees/textes/tresor.txt (TEXTE_TRESOR_1 a _8, de suite)
DEF TRESOR_RANGEE_ETOILE EQU 3     ; l'etoile : 2 x 2 cases, colonnes 9 et 10
DEF TRESOR_RANGEE_TEXTE  EQU 8     ; les 3 lignes du texte : rangees 8 a 10
DEF TRESOR_RANGEE_AIDE   EQU 16    ; « A Suite » et « B Retour »

; les messages (wP6Msg)
DEF P6_MSG_RIEN    EQU 0
DEF P6_MSG_GARDEE  EQU 1
DEF P6_MSG_MISSION EQU 2
DEF P6_MSG_EFFACE  EQU 3

SECTION "CarnetPage6_vars", WRAM0
wP6Mode:    ds 1        ; P6_...
wP6Cur:     ds 1        ; ligne choisie dans la liste de l'ecran
wP6Cible:   ds 1        ; le personnage qu'on va effacer (HEROS_...)
wP6Msg:     ds 1        ; P6_MSG_...
wP6Rendu:   ds 1        ; la retenue de P6Touches (AppelLointain ne rend pas les drapeaux de la routine)
wP6Boite:   ds 1        ; T76 : la boite du tresor qu'on lit (0 a TRESOR_BOITES - 1)
wP6Direct:  ds 1        ; T76 : 1 = le tresor a ete lance par LancerTresor (le carnet se ferme a la fin), 0 = ouvert par le menu
wP6PalDark: ds 1        ; T76 : 1 = la palette 7 est la palette sombre du tresor (wP6PalSauve garde la vraie)
wP6PalSauve: ds 8       ; T76 : la palette de decor 7 d'avant le tresor
wP6Tampon:  ds 64       ; T76 : copie de la boite lue (le texte est en banque 11 a 20, ce code en banque 21)

SECTION "CarnetPage6_banque0", ROM0

EXPORT CarnetPage6, CarnetPage6Touches, OptionsAppliquer
EXPORT wP6Mode, wP6Cur, wP6Cible, wP6Msg, wP6Boite, wP6Direct, wP6PalDark, wP6PalSauve, P6Init

; T76 : le tresor. Deux entrees de 6 octets (entree_lointaine) ; les corps sont en banque BANQUE_CARNET, plus bas.
;   TresorPret      retenue 0 = l'aventure de l'eleve est finie (l'indice est debloque), retenue 1 = pas encore. Ne change rien.
;   LancerTresor    ouvre l'ecran du tresor (le carnet, page « Personnages », mode tresor). Retenue 1 = refuse, rien n'est
;                   change : l'indice n'est pas debloque, OU le jeu n'est pas en exploration (un dialogue ou un script court
;                   encore : la lettre des parents doit etre finie et fermee d'abord). A appeler depuis la boucle du jeu.
entree_lointaine TresorPret
entree_lointaine LancerTresor

; Seules ces trois routines vivent en banque 0 ; tout le reste est en banque BANQUE_CARNET (voir plus bas).

; CarnetPage6 : la page « Personnages ». Entree : la charpente vient de dessiner le cadre et les reperes.
; Compose la page d'apres son etat (wP6Mode...). Elle NE remet PAS la page au menu : le carnet la recompose apres
; chaque touche prise. C'est CarnetPage6Touches qui remet l'etat a zero quand on quitte la page. Modifie tout.
CarnetPage6:
    ld a, BANQUE_CARNET
    ld hl, P6Composer
    jp AppelLointain

; CarnetPage6Touches : les touches de la page (hTouchesNouvelles), appelee par le carnet (CarnetTouchesPage).
; Sortie : retenue 1 = touche prise (le carnet recompose la page), retenue 0 = a la charpente. Modifie tout.
CarnetPage6Touches:
    ld a, BANQUE_CARNET
    ld hl, P6Touches
    call AppelLointain
    ld a, [wP6Rendu]
    rra                         ; le bit 0 devient la retenue
    ret

; OptionsAppliquer : au demarrage, apres la lecture de la sauvegarde (ReprendreOuCommencer l'appelle) : SVC_OPTIONS
; -> wSonCoupe et wCoffreEclairs. Bit « deja regle » a 0 : on ne change rien. RENDE TOUS LES REGISTRES (A porte
; l'ecran a charger).
OptionsAppliquer:
    push af
    push bc
    ld a, [wSauveCommun + SVC_OPTIONS]
    ld b, a
    bit OPT_BIT_POSEES, b
    jr z, .fin
    xor a
    bit OPT_BIT_SON_COUPE, b
    jr z, .son
    inc a
.son
    ld [wSonCoupe], a
    xor a
    bit COFFRE_OPT_ECLAIRS, b
    jr z, .eclairs
    inc a
.eclairs
    ld [wCoffreEclairs], a
.fin
    pop bc
    pop af
    ret

; ============================================================
;  Le corps de la page, en banque BANQUE_CARNET (21)
; ============================================================
SECTION "CarnetPage6_corps", ROMX, BANK[BANQUE_CARNET]

; P6Init (T96) : mise a zero des variables de la page, UNE fois au demarrage (InitChangement l'appelle par AppelLointain).
; Pourquoi : la memoire de travail n'est PAS videe au demarrage. PyBoy la remplit de zeros, mais une vraie console et
; mGBA y laissent un motif (00 00 .. FF FF ..). wP6Mode valait alors $FF : P6Composer sautait dans une table qui n'a que
; 8 entrees, le processeur partait dans la memoire de travail et le jeu etait perdu (mesure dans mGBA, 24 nov. 2026).
; Modifie AF.
P6Init:
    xor a
    ld [wP6Mode], a             ; le menu
    ld [wP6Cur], a              ; la ligne 0 : « Garder » (T80)
    ld [wP6Cible], a
    ld [wP6Msg], a
    ld [wP6Rendu], a
    ld [wP6Boite], a
    ld [wP6Direct], a
    ld [wP6PalDark], a          ; pas de palette sombre en attente (sinon P6TresorSortir ecraserait la palette 7)
    ret

; P6Touches : CarnetPage6Touches, dans la banque lointaine : range la retenue dans wP6Rendu.
P6Touches:
    call P6Touches0
    ld a, 0
    rla
    ld [wP6Rendu], a
    ret

; Les ecrans : premiere rangee du curseur, nombre de lignes. Une ligne tous les 2 rangees.
P6TableEcrans:
    ASSERT @ - P6TableEcrans == P6_MENU * 2
    db 4, 3         ; Garder, Options, Effacer (T80 : plus de ligne « Changer » : un seul personnage jouable)
    ASSERT @ - P6TableEcrans == P6_OPTIONS * 2
    db 5, 3         ; Son, Eclairs, Retour
    ASSERT @ - P6TableEcrans == P6_CHOIX * 2
    db 4, 4         ; les quatre personnages
    ASSERT @ - P6TableEcrans == P6_CONF1 * 2
    db 8, 2         ; Non, Oui
    ASSERT @ - P6TableEcrans == P6_CONF2 * 2
    db 9, 2         ; Non, Oui
    ASSERT @ - P6TableEcrans == P6_QUI * 2
    db 4, 4         ; les quatre personnages
    ASSERT @ - P6TableEcrans == P6_JOUER * 2
    db 8, 2         ; Non, Oui
    ASSERT @ - P6TableEcrans == P6_TRESOR * 2
    db 0, 0         ; T76 : le tresor n'a pas de curseur
    ASSERT @ - P6TableEcrans == P6_NB_MODES * 2

P6Corps:
    dw P6CorpsMenu, P6CorpsOptions, P6CorpsChoix, P6CorpsConf1, P6CorpsConf2, P6CorpsQui, P6CorpsJouer, P6CorpsTresor

; P6Ecran : A = l'ecran -> B = premiere rangee du curseur, C = nombre de lignes. Modifie AF, DE, HL.
P6Ecran:
    ld a, [wP6Mode]
    add a
    ld e, a
    ld d, 0
    ld hl, P6TableEcrans
    add hl, de
    ld b, [hl]
    inc hl
    ld c, [hl]
    ld a, [wP6Mode]
    and a
    ret nz
    push bc                     ; T76 : au menu, une ligne de plus (« Tresor ») quand l'indice est debloque
    call TresorPret_corps
    pop bc
    ret c
    inc c
    ret

; ------------------------------------------------------------
; P6Composer : refait toute la page dans wCarnetImage (cadre, reperes, titre, corps, curseur, message).
; Modifie tout.
; ------------------------------------------------------------
P6Composer:
    ld a, [wP6Mode]
    cp P6_TRESOR
    jp z, P6ComposerTresor
    call CarnetFond
    call CarnetReperes
    CTEXTE TxtTitrePage6, 1, 0
    ld a, [wP6Mode]
    add a
    ld e, a
    ld d, 0
    ld hl, P6Corps
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    call P6AppelerHL
    call P6PoserCurseur
    ld a, [wP6Msg]
    and a
    ret z
    dec a
    add a
    add a                       ; 4 octets par message : deux adresses
    ld e, a
    ld d, 0
    ld hl, P6Messages
    add hl, de
    ld a, [hli]
    ld e, a
    ld a, [hli]
    ld d, a
    ld a, [hli]
    push af
    ld a, [hl]
    ld h, a
    pop af
    ld l, a                     ; hl = 2e ligne, de = 1re ligne
    push hl
    ld h, d
    ld l, e
    ld b, 2
    ld c, 13
    call CarnetTexte
    pop hl
    ld a, [hl]
    and a
    ret z
    ld b, 2
    ld c, 14
    jp CarnetTexte

P6AppelerHL:
    jp hl

; P6Case : B = colonne, C = rangee -> HL = la case du tampon. BC rendus. Modifie AF, HL.
P6Case:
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

; P6PoserCurseur : dans le tampon, colonne 1 : le curseur sur la ligne choisie, des espaces sur les autres. Modifie tout.
P6PoserCurseur:
    call P6Ecran                ; b = rangee, c = nombre de lignes
    ld a, c
    ld d, a                     ; d = lignes qui restent
    ld c, b                     ; c = rangee
    ld e, 0                     ; e = numero de la ligne
.ligne
    ld b, 1
    call P6Case
    ld a, [wP6Cur]
    cp e
    ld a, CARNET_ESPACE
    jr nz, .ecrire
    ld a, SYMBOLE_CHOIX
.ecrire
    ld [hl], a
    inc c
    inc c
    inc e
    dec d
    jr nz, .ligne
    ret

; ------------------------------------------------------------
; Les corps des ecrans (dans le tampon, apres le fond). Chacun modifie tout.
; ------------------------------------------------------------
P6CorpsMenu:
    CTEXTE P6TxtTuEs, 2, 2
    ld a, [wHerosJoue]
    call P6Nom
    ld b, 8
    ld c, 2
    call CarnetTexte
    ; T80 : la ligne « Changer » n'est plus affichee (un seul personnage jouable). Son code (P6_QUI, P6_JOUER, ChangerHeros)
    ; reste : c'est le mecanisme des scenes d'empathie. Pour la remettre : une ligne ici et la ligne 0 de P6MenuA.
    CTEXTE P6TxtGarder, 3, 4
    CTEXTE P6TxtOptions, 3, 6
    CTEXTE P6TxtEffacer, 3, 8
    call TresorPret_corps       ; T76 : debloque seulement quand l'aventure de l'eleve est finie
    ret c
    CTEXTE P6TxtTresor, 3, 10
    ret

P6CorpsOptions:
    CTEXTE P6TxtOptions, 2, 2
    ld hl, P6TxtSonOui
    ld a, [wSonCoupe]
    and a
    jr z, .son
    ld hl, P6TxtSonNon
.son
    ld b, 3
    ld c, 5
    call CarnetTexte
    ld hl, P6TxtEclairsOui
    ld a, [wCoffreEclairs]
    and a
    jr nz, .eclairs
    ld hl, P6TxtEclairsNon
.eclairs
    ld b, 3
    ld c, 7
    call CarnetTexte
    CTEXTE P6TxtRetour, 3, 9
    CTEXTE P6TxtAideA, 3, 12
    ret

P6CorpsChoix:
    CTEXTE P6TxtEffacerLequel, 2, 2
    xor a
.nom
    push af
    call P6Nom
    ld b, 3
    pop af
    push af
    add a
    add 4
    ld c, a
    call CarnetTexte
    pop af
    inc a
    cp HEROS_NB
    jr nz, .nom
    CTEXTE P6TxtAideB, 3, 13
    ret

; T38 : avec quel personnage jouer. Les quatre prenoms comme pour « Effacer ».
P6CorpsQui:
    CTEXTE P6TxtQuiJouer, 2, 2
    xor a
.nom
    push af
    call P6Nom
    ld b, 3
    pop af
    push af
    add a
    add 4
    ld c, a
    call CarnetTexte
    pop af
    inc a
    cp HEROS_NB
    jr nz, .nom
    CTEXTE P6TxtAideB, 3, 13
    ret

; T38 : « Jouer avec : X », Non puis Oui. Rien n'est perdu : la partie en cours est gardee d'abord.
P6CorpsJouer:
    CTEXTE P6TxtJouerAvec, 2, 2
    ld a, [wP6Cible]
    call P6Nom
    ld b, 3
    ld c, 4
    call CarnetTexte
    CTEXTE P6TxtNon, 3, 8
    CTEXTE P6TxtOui, 3, 10
    CTEXTE P6TxtGardeeAvant, 2, 13
    ret

P6CorpsConf1:
    CTEXTE P6TxtEffacerCe, 2, 2
    CTEXTE P6TxtPersonnage, 2, 3
    ld a, [wP6Cible]
    call P6Nom
    ld b, 3
    ld c, 5
    call CarnetTexte
    CTEXTE P6TxtNon, 3, 8
    CTEXTE P6TxtOui, 3, 10
    CTEXTE P6TxtCollection, 2, 13
    ret

P6CorpsConf2:
    CTEXTE P6TxtDefinitif, 2, 2
    CTEXTE P6TxtPerdre, 2, 4
    ld a, [wP6Cible]
    call P6Nom
    ld b, 3
    ld c, 5
    call CarnetTexte
    CTEXTE P6TxtVraiment, 2, 7
    CTEXTE P6TxtNon, 3, 9
    CTEXTE P6TxtOui, 3, 11
    CTEXTE P6TxtCollection, 2, 13
    ret

; P6Nom : A = HEROS_... -> HL = son prenom (texte fini par 0). Modifie AF, DE, HL.
P6Nom:
    cp HEROS_NB
    jr c, .bon
    xor a
.bon
    add a
    ld e, a
    ld d, 0
    ld hl, TablePrenoms         ; la table des prenoms vit dans heros.asm (T34)
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ret


; ------------------------------------------------------------
; CarnetPage6Touches : les touches de la page (hTouchesNouvelles). Appelee par le carnet quand la page 6 est
; affichee. Sortie : retenue 1 = touche prise, retenue 0 = a la charpente. Modifie tout.
; ------------------------------------------------------------
P6Touches0:
    ldh a, [hTouchesNouvelles]
    ld b, a
    ld a, [wP6Mode]
    cp P6_TRESOR
    jp z, P6TouchesTresor       ; T76 : le tresor prend ses touches, Start compris. T104 : AVANT le test de Start ci-dessous (avant, Start
                                ; fermait le carnet sans passer par P6TresorPartir : Timothee restait la, sans etoile)
    bit TOUCHE_START, b
    jr nz, .pasPrise            ; Start ferme toujours le carnet
    and a
    jr nz, .sousMenu
    ; au menu : haut, bas et A seulement
    bit TOUCHE_A, b
    jp nz, P6MenuA
    jr .croix
.sousMenu
    bit TOUCHE_B, b
    jp nz, P6Retour
    bit TOUCHE_A, b
    jp nz, P6A
    bit TOUCHE_GAUCHE, b
    jp nz, P6Cote
    bit TOUCHE_DROITE, b
    jp nz, P6Cote
.croix
    bit TOUCHE_BAS, b
    jr nz, .bas
    bit TOUCHE_HAUT, b
    jr nz, .haut
.pasPrise
    ld a, b
    and (1 << TOUCHE_B) | (1 << TOUCHE_START) | (1 << TOUCHE_GAUCHE) | (1 << TOUCHE_DROITE)
    jr z, .rien                 ; pas de touche, ou haut / bas / A deja traites : rien a remettre
    xor a                       ; la page est quittee (page tournee ou carnet ferme) : menu, curseur sur « Garder »
    ld [wP6Mode], a
    ld [wP6Msg], a
    xor a
    ld [wP6Cur], a              ; (ligne 0 : « Garder » ; T80 : « Changer » n'est plus dans le menu)
    xor a
.rien
    and a                       ; retenue 0
    ret
.bas
    call P6Ecran                ; c = nombre de lignes
    ld a, [wP6Cur]
    inc a
    cp c
    jr c, .pose
    xor a
    jr .pose
.haut
    ld a, [wP6Cur]
    and a
    jr nz, .moins
    call P6Ecran
    ld a, c
.moins
    dec a
.pose
    ld [wP6Cur], a
    scf
    ret

; ------------------------------------------------------------
; A au menu. T80 : la ligne 0 = Garder, 1 = Options, 2 = Effacer, 3 = Tresor.
; ------------------------------------------------------------
P6MenuA:
    xor a
    ld [wP6Msg], a
    ld a, [wP6Cur]
    and a
    jr z, .garder
    dec a
    jr z, .options
    dec a
    jr nz, .tresor              ; T76 : la 5e ligne, seulement quand elle est affichee
    ; --- Effacer : on demande lequel ; le curseur part sur le personnage joue
    ld a, P6_CHOIX
    ld [wP6Mode], a
    ld a, [wHerosJoue]
    cp HEROS_NB
    jr c, .curseur
    xor a
.curseur
    ld [wP6Cur], a
    jr P6Change
.options
    ld a, P6_OPTIONS
    ld [wP6Mode], a
    xor a
    ld [wP6Cur], a
    jr P6Change
.tresor
    call TresorPret_corps       ; la ligne n'existe pas tant que l'indice n'est pas debloque : on ne l'ouvre pas non plus
    jr c, P6Change
    xor a
    ld [wP6Direct], a
    call P6TresorEntrer
    jr P6Change
.garder
    ; hors mission seulement (docs/v2/02, partie 8)
    ld a, [wMissionEnCours]
    cp MISSION_AUCUNE
    ld a, P6_MSG_MISSION
    jr nz, .message
    call SauverPartie
    ld a, P6_MSG_GARDEE
.message
    ld [wP6Msg], a
    jr P6Change
.changer
    ; hors mission seulement : sinon le message, comme « Garder »
    ld a, [wMissionEnCours]
    cp MISSION_AUCUNE
    ld a, P6_MSG_MISSION
    jr nz, .message
    ld a, P6_QUI
    ld [wP6Mode], a
    ld a, [wHerosJoue]
    inc a
    and HEROS_NB - 1            ; le curseur part sur un AUTRE personnage que le joueur
    ASSERT HEROS_NB == 4
    ld [wP6Cur], a
P6Change:                       ; la page change : la touche est prise, le carnet recompose et renvoie la page
    scf
    ret

; B dans un sous-menu : on revient au menu (le curseur sur la ligne d'ou l'on vient).
P6Retour:
    ld a, [wP6Mode]
    cp P6_JOUER
    jr nz, .pasJouer
    ld a, P6_QUI                ; « Jouer avec : X » : B (ou Non) revient a la liste, sur X
    ld [wP6Mode], a
    ld a, [wP6Cible]
    ld [wP6Cur], a
    jr P6Change
.pasJouer
    ld b, 2                     ; effacer et ses confirmations : la ligne « Effacer »
    cp P6_OPTIONS
    jr nz, .pasOptions
    ld b, 1                     ; la ligne « Options »
.pasOptions
    cp P6_QUI
    jr nz, .menu
    ld b, 0                     ; la liste des personnages (plus atteinte depuis T80) : la premiere ligne
.menu
    xor a
    ld [wP6Mode], a
    ld a, b
    ld [wP6Cur], a
    jr P6Change

; gauche ou droite dans un sous-menu : sur une option, la change ; sinon rien (mais la touche est prise : la
; page ne tourne pas pendant une confirmation).
P6Cote:
    ld a, [wP6Mode]
    cp P6_OPTIONS
    jr nz, P6Prise
    ld a, [wP6Cur]
    cp 2
    jr nc, P6Prise              ; « Retour »
    jp P6Bascule

P6Prise:
    scf
    ret

; A dans un sous-menu.
P6A:
    ld a, [wP6Mode]
    cp P6_OPTIONS
    jp z, .options
    cp P6_CHOIX
    jr z, .choix
    cp P6_QUI
    jr z, .qui
    cp P6_JOUER
    jr z, .jouer
    ; confirmations : la ligne 0 = Non, la ligne 1 = Oui
    ld b, a
    ld a, [wP6Cur]
    and a
    jr z, P6Retour              ; Non
    ld a, b
    cp P6_CONF1
    jr nz, .effacer
    ld a, P6_CONF2              ; premier Oui : la seconde confirmation, curseur sur Non
    ld [wP6Mode], a
    xor a
    ld [wP6Cur], a
    jr P6Change
.effacer
    call P6Effacer
    xor a
    ld [wP6Mode], a
    ld a, 1                     ; T80 : la ligne « Options » (c'etait 2 avec « Changer » en ligne 0)
    ld [wP6Cur], a
    ld a, P6_MSG_EFFACE
    ld [wP6Msg], a
    jr P6Change
.qui
    ld a, [wP6Cur]
    ld [wP6Cible], a
    ld b, a
    ld a, [wHerosJoue]
    cp b
    jp z, P6Retour              ; c'est deja le personnage joue : rien a changer, retour au menu
    ld a, P6_JOUER
    ld [wP6Mode], a
    ld a, 1
    ld [wP6Cur], a              ; le curseur est sur « Oui » (rien n'est perdu : la partie est gardee d'abord)
    jp P6Change
.jouer
    ld a, [wP6Cur]
    and a
    jp z, P6Retour              ; Non
    ld a, [wP6Cible]
    call ChangerHeros           ; garde, fondu, recharge, fondu, ferme le carnet. Retenue 1 : refuse (mission)
    jr nc, .change
    ld a, P6_MSG_MISSION
    ld [wP6Msg], a
    xor a
    ld [wP6Mode], a
    ld [wP6Cur], a              ; T80 : « Garder » est la ligne 0
    jp P6Change
.change
    xor a
    ld [wP6Mode], a             ; la page est remise au menu pour la prochaine ouverture
    ld [wP6Msg], a
    ld [wP6Cur], a              ; T80 : « Garder » est la ligne 0
    and a                       ; retenue 0 : le carnet est ferme, rien a recomposer
    ret
.choix
    ld a, [wP6Cur]
    ld [wP6Cible], a
    ld a, P6_CONF1
    ld [wP6Mode], a
    xor a
    ld [wP6Cur], a              ; le curseur est sur « Non »
    jp P6Change
.options
    ld a, [wP6Cur]
    cp 2
    jp nc, P6Retour             ; « Retour »
    ; tombe sur P6Bascule

; P6Bascule : change l'option de la ligne wP6Cur (0 = son, 1 = eclairs), la range dans SVC_OPTIONS et garde la partie
; (une option changee doit survivre a l'extinction). Redessine la ligne. Retenue 1.
P6Bascule:
    ld a, [wP6Cur]
    and a
    jr nz, .eclairs
    ld a, [wSonCoupe]
    xor 1
    ld [wSonCoupe], a
    jr .range
.eclairs
    ld a, [wCoffreEclairs]
    xor 1
    ld [wCoffreEclairs], a
.range
    call OptionsRanger
    call SauverPartie
    jp P6Change

; ------------------------------------------------------------
; OptionsRanger : met le son et les eclairs du terrain dans SVC_OPTIONS (et leve le bit « deja regle »).
; Les autres bits ne bougent pas. Modifie AF, B.
; ------------------------------------------------------------
OptionsRanger:
    ld a, [wSauveCommun + SVC_OPTIONS]
    and OPT_MASQUE_GARDE
    or 1 << OPT_BIT_POSEES
    ld b, a
    ld a, [wSonCoupe]
    and a
    jr z, .son
    set OPT_BIT_SON_COUPE, b
.son
    ld a, [wCoffreEclairs]
    and a
    jr z, .eclairs
    set COFFRE_OPT_ECLAIRS, b
.eclairs
    ld a, b
    ld [wSauveCommun + SVC_OPTIONS], a
    ret

; ------------------------------------------------------------
; P6Effacer : efface le personnage wP6Cible. Jamais le bloc commun (la collection y est).
;   - le personnage joue : son bloc est vide, le jeu repart de zero sur place (ses drapeaux propres,
;     mission, points), puis la partie est gardee ;
;   - un autre : son bloc est mis a zero dans les deux copies de la cartouche (une somme de zeros vaut zero).
; Modifie tout.
; ------------------------------------------------------------
P6Effacer:
    ld a, [wP6Cible]
    ld b, a
    ld a, [wHerosJoue]
    cp b
    jr z, .joue
    ld a, [wSauveNum]
    push af
    ld a, b
    ld [wSauveNum], a           ; AdressePerso lit ce numero
    call OuvrirSauvegarde
    ld hl, SAUVE_COPIE_A
    call AdressePerso
    call .zero
    ld hl, SAUVE_COPIE_B
    call AdressePerso
    call .zero
    call FermerSauvegarde
    pop af
    ld [wSauveNum], a
    ret
.joue
    ld hl, wSauvePerso
    ld b, SVP_TAILLE
    call ViderBloc
    ; T71 : on ne touche PAS a wDrapeaux (la moitie commune : jalon 1, moteur, evenements, coffres, vus par les quatre).
    ; Les drapeaux propres du personnage sont dans wSauvePerso + SVP_DRAPEAUX : ViderBloc vient de les mettre a zero.
    call InitPoints
    call InitMissions
    call RecalculerCollision    ; la liste des presents d'apres les drapeaux (aucun ecran video touche)
    jp SauverPartie
.zero
    ld bc, SVP_TAILLE
.octet
    xor a
    ld [hli], a
    dec bc
    ld a, b
    or c
    jr nz, .octet
    ret

; ------------------------------------------------------------
; Les textes (14 caracteres de large au plus par ligne de liste : colonnes 3 a 18)
; ------------------------------------------------------------
TxtTitrePage6:  db " Réglages ", 0

P6TxtTuEs:        db "Tu es", 0
P6TxtChanger:     db "Changer", 0
P6TxtJouerAvec:   db "Jouer avec :", 0
P6TxtQuiJouer:    db "Jouer avec qui ?", 0
P6TxtGardeeAvant: db "Rien n'est perdu.", 0
P6TxtGarder:      db "Garder la partie", 0
P6TxtOptions:     db "Options", 0
P6TxtEffacer:     db "Effacer", 0
P6TxtSonOui:      db "Son : oui", 0
P6TxtSonNon:      db "Son : non", 0
P6TxtEclairsOui:  db "Éclairs : oui", 0
P6TxtEclairsNon:  db "Éclairs : non", 0
P6TxtRetour:      db "Retour", 0
P6TxtAideA:       db SYMBOLE_BOUTON_A, " change", 0
P6TxtAideB:       db SYMBOLE_BOUTON_B, " retour", 0
P6TxtEffacerLequel: db "Effacer lequel ?", 0
P6TxtEffacerCe:   db "Effacer ce", 0
P6TxtPersonnage:  db "personnage :", 0
P6TxtDefinitif:   db "C'est définitif !", 0
P6TxtPerdre:      db "Perdre l'aventure", 0
P6TxtVraiment:    db "Vraiment ?", 0
P6TxtNon:         db "Non", 0
P6TxtOui:         db "Oui", 0
P6TxtCollection:  db "Collection gardée", 0
P6TxtMsgGardee:   db "Partie gardée.", 0
P6TxtMsgMission1: db "Finis d'abord", 0
P6TxtMsgMission2: db "ta mission.", 0
P6TxtMsgEfface:   db "Aventure effacée.", 0
P6TxtVide:        db 0

P6Messages:                  ; par message, de P6_MSG_GARDEE : la 1re ligne, la 2e ligne
    dw P6TxtMsgGardee, P6TxtVide
    dw P6TxtMsgMission1, P6TxtMsgMission2
    dw P6TxtMsgEfface, P6TxtVide

; ============================================================
;  T76 : L'ECRAN DU TRESOR (ticket #185)
;
;  CONTRAT
;    - Quand : seulement quand le drapeau DR_ELEVE_AVENTURE_FINIE est leve (l'aventure de Timothee est terminee), quel que soit
;      le personnage joue, et jamais avant. TresorPret le dit ; la ligne « Tresor » du menu de la page n'existe pas sans lui ; LancerTresor
;      le refuse sans lui. Aucun autre chemin n'ouvre le texte.
;    - Entree : LancerTresor (apres la lettre des parents, jamais pendant : il refuse si hEtat n'est pas ETAT_EXPLORATION), ou la ligne
;      « Tresor » du menu de la page Personnages du carnet (se relit autant qu'on veut, apres extinction : le drapeau est commun, gardé).
;    - Ce qu'on voit : fond sombre (la palette de decor 7 est remplacee le temps de l'ecran), une etoile, huit boites de trois lignes
;      (donnees/textes/tresor.txt, TEXTE_TRESOR_1 a _8 : une boite par texte). Aucun chrono. A = la boite suivante, B = la
;      precedente. Gauche et droite ne font rien (la page ne tourne pas).
;    - Sortie : A sur la derniere boite leve DR_TRESOR_VU, remet la palette 7, puis : si LancerTresor l'a lance, le carnet se ferme
;      (retour a l'exploration) ; si c'est le menu, retour au menu sur la ligne « Tresor ». B sur la premiere boite : meme sortie, sans
;      lever DR_TRESOR_VU. Start : remet la palette et ferme le carnet.
;    - Ce qu'il laisse derriere lui : DR_TRESOR_VU, rien d'autre (palette 7 remise, wP6Mode = menu).
; ============================================================

; TresorPret_corps : retenue 0 = debloque, 1 = pas encore. Modifie AF, BC, HL.
TresorPret_corps:
    ld a, DR_ELEVE_AVENTURE_FINIE
    call TesterOctet
    jr z, .non
    and a
    ret
.non
    scf
    ret

; LancerTresor_corps : voir plus haut. Modifie tout.
LancerTresor_corps:
    ldh a, [hEtat]
    and a
    jr nz, .refuse              ; ETAT_EXPLORATION = 0
    call TresorPret_corps
    ret c
    ld a, 1
    ld [wP6Direct], a
    call P6TresorEntrer
    ld a, CARNET_PAGE_REGLAGES
    ld [wCarnetPage], a
    call CarnetComposer
    call CarnetEnvoyer
    ld a, ETAT_CARNET
    ldh [hEtat], a
    ld a, 1
    ldh [hCarnet], a
    and a
    ret
.refuse
    scf
    ret

; P6TresorEntrer : commence le tresor a la premiere boite, palette sombre. Modifie tout.
P6TresorEntrer:
    ld a, BRUIT_FIN             ; BRUITAGES : l'arpege lumineux de la fin (une fois a l'ouverture de l'ecran du tresor)
    call DemanderBruitage
    ld a, MUS_FIN               ; INTRO-MUSIQUE : le theme de la fin (une fois, 19 secondes) ; P6TresorSortir l'arrete
    call LancerMusique
    ld a, P6_TRESOR
    ld [wP6Mode], a
    xor a
    ld [wP6Boite], a
    ld [wP6Msg], a
    call P6GardeTresor          ; T104 : la 1re page est lisible une seconde avant que A ou B la quitte
    ld a, [wP6PalDark]
    and a
    ret nz                      ; deja sombre : la vraie palette est deja gardee
    ld hl, wPalDecor + 7 * 8
    ld de, wP6PalSauve
    ld bc, 8
    call Copier
    ld hl, P6PalTresor
    ld de, wPalDecor + 7 * 8
    ld bc, 8
    call Copier
    ld a, 1
    ld [wP6PalDark], a
    jp DemanderPalettes

; P6GardeTresor (T104) : une page du tresor vient d'apparaitre. Si le tresor est lance par LancerTresor (la fin, l'etoile : wP6Direct = 1),
; A et B l'ignorent FIN_GARDE_PAGE images (P6TouchesTresor). Ouvert par le menu de la page : rien, le joueur lit a son rythme. Modifie A.
P6GardeTresor:
    ld a, [wP6Direct]
    and a
    ret z
    ld a, FIN_GARDE_PAGE
    ld [wFinGarde], a
    ret

; P6TresorSortir : remet la palette 7 et le menu. Rend B = 1 si le tresor avait ete lance par LancerTresor. Modifie tout sauf B.
P6TresorSortir:
    ld a, MUS_ARRET             ; INTRO-MUSIQUE : on quitte l'ecran du tresor (A final, B, Start) : la musique s'arrete
    call LancerMusique
    ld a, [wP6PalDark]
    and a
    jr z, .pasSombre
    ld hl, wP6PalSauve
    ld de, wPalDecor + 7 * 8
    ld bc, 8
    call Copier
    xor a
    ld [wP6PalDark], a
    call DemanderPalettes
.pasSombre
    ld a, [wP6Direct]
    ld b, a
    xor a
    ld [wP6Direct], a
    ld [wP6Mode], a
    ld [wP6Boite], a
    ld a, 3                     ; la ligne « Tresor » (T80 : 4 avant) ; apres LancerTresor : « Garder », comme a chaque ouverture
    bit 0, b
    jr z, .curseur
    xor a                       ; (T80 : « Garder » est la ligne 0)
.curseur
    ld [wP6Cur], a
    ret

; P6TouchesTresor : les touches du tresor. Retenue 1 = prise (le carnet recompose), 0 = a la charpente.
P6TouchesTresor:
    ldh a, [hTouchesNouvelles]
    ld c, a
    bit TOUCHE_START, c
    jr nz, .start               ; (Start n'attend jamais : il ferme et transporte, T104)
    ld a, [wP6Direct]
    and a
    jr z, .libre                ; ouvert par le menu : aucun delai
    ld a, [wFinGarde]
    and a
    jr z, .libre
    dec a
    ld [wFinGarde], a           ; T104 : la page vient d'apparaitre : A et B (et la croix) attendent la fin du compte a rebours
    xor a
    ldh [hTouchesNouvelles], a  ; la touche est consommee ici : la charpente du carnet (B, gauche, droite) ne la verra pas. Retenue 0 et non 1 :
    ret                         ; une touche « prise » recompose et renvoie la page (plusieurs images), le compte a rebours irait dix fois trop lentement
.libre
    bit TOUCHE_A, c
    jr nz, .a
    bit TOUCHE_B, c
    jr nz, .b
    ld a, c
    and (1 << TOUCHE_GAUCHE) | (1 << TOUCHE_DROITE)
    jr nz, .prise               ; prises, sans effet : la page ne tourne pas
    and a
    ret
.prise
    scf
    ret
.start
    call P6TresorSortir
    bit 0, b
    jr z, .startMenu
    call P6TresorPartir         ; T103 : lance par LancerTresor : le carnet se ferme et Timothee repart devant l'etoile
.startMenu
    and a                       ; retenue 0 : le carnet voit Start et se ferme (T103 : la touche a ete rendue, il ne voit plus rien)
    ret
.a
    ld a, [wP6Boite]
    cp TRESOR_BOITES - 1
    jr c, .suivante
    ld a, DR_TRESOR_VU          ; derniere boite : lu jusqu'au bout
    call PoserOctet
    jr .sortie
.suivante
    inc a
    ld [wP6Boite], a
    call P6GardeTresor          ; T104 : la page suivante est lisible une seconde
    jr .prise
.b
    ld a, [wP6Boite]
    and a
    jr z, .sortie
    dec a
    ld [wP6Boite], a
    call P6GardeTresor
    jr .prise
.sortie
    call P6TresorSortir
    bit 0, b
    jr z, .prise                ; ouvert par le menu : on y revient
    call P6TresorPartir         ; lance par LancerTresor : le carnet se ferme (retour a l'exploration), puis (T103) devant l'etoile
    and a
    ret

; P6TresorPartir (T103) : le tresor lance par LancerTresor est fini. Ferme le carnet, puis fait partir Timothee (fondu, comme une porte)
; vers BOURG-16, sur la case ETOILE_ARR_COL / ETOILE_ARR_LIGNE, regard vers le bas : l'etoile est juste en dessous. Meme chemin la 1re fois
; (la fin vient d'etre jouee, n'importe ou) et quand on rejoue depuis l'etoile (on revient devant elle). Modifie tout.
; Piege : le carnet rendrait « B ou Start » a FermerCarnet apres nous (hEtat = exploration : il effacerait le fondu). On consomme donc les touches.
P6TresorPartir:
    call FermerCarnet
    xor a
    ldh [hTouchesNouvelles], a
    ld a, FIN_GARDE_ARRIVEE     ; T104 : devant l'etoile, A est ignore FIN_GARDE_ARRIVEE images d'exploration (EssayerParler) : un A en rafale
    ld [wFinGarde], a           ; qui ferme le tresor ne relance pas la fin tout de suite
    ld a, ETOILE_ARR_COL
    ld [wTrArrCol], a
    ld a, ETOILE_ARR_LIGNE
    ld [wTrArrLigne], a
    ld a, E_BOURG_16
    ld c, COTE_PORTE
    jp LancerTransition

; P6SauverEtoile (T104) : garde la partie comme si Timothee etait deja devant l'etoile (BOURG-16, case ETOILE_ARR_COL / ETOILE_ARR_LIGNE, regard vers
; le bas), puis remet sa vraie place : le jeu ne bouge pas. Appelee par CmdTresor (scripts_lettre.asm), juste avant que l'ecran du tresor s'ouvre.
; Pourquoi : la fin joue ses boites a l'endroit ou Timothee a lu son 36e point, et le drapeau « aventure finie » est deja leve. Une sauvegarde
; faite la, puis une extinction, rendait Timothee la, sans que la fin se rejoue ni que rien dise ou est l'etoile. Les pieds de Timothee : x = 8 x colonne - 4,
; y = 8 x ligne - 8 (comme PlacerHeros, transition.asm). Le SauverPartie en banque 0 ne touche qu'a la sauvegarde. Modifie tout.
ASSERT ETOILE_ARR_COL * 8 >= 4 && ETOILE_ARR_COL * 8 - 4 <= 255 && ETOILE_ARR_LIGNE * 8 >= 8 && ETOILE_ARR_LIGNE * 8 - 8 <= 255, "P6SauverEtoile : case hors de l'ecran"
P6SauverEtoile:
    ld a, [wEcranNum]
    push af
    ldh a, [hJoueurX]
    push af
    ldh a, [hJoueurY]
    push af
    ldh a, [hDirection]
    push af
    ld a, E_BOURG_16
    ld [wEcranNum], a
    ld a, ETOILE_ARR_COL * 8 - 4
    ldh [hJoueurX], a
    ld a, ETOILE_ARR_LIGNE * 8 - 8
    ldh [hJoueurY], a
    ld a, DIR_BAS
    ldh [hDirection], a
    call SauverPartie
    pop af
    ldh [hDirection], a
    pop af
    ldh [hJoueurY], a
    pop af
    ldh [hJoueurX], a
    pop af
    ld [wEcranNum], a
    ret

; P6ComposerTresor : le tampon du carnet pour la boite wP6Boite : cadre, une etoile, trois lignes, l'aide. Modifie tout.
P6ComposerTresor:
    call CarnetFond
    ld hl, wCarnetImage + TRESOR_RANGEE_ETOILE * CARNET_COLS + 9
    ld a, TUILE_ETOILE_HG
    ld [hli], a
    ld a, TUILE_ETOILE_HD
    ld [hl], a
    ld hl, wCarnetImage + (TRESOR_RANGEE_ETOILE + 1) * CARNET_COLS + 9
    ld a, TUILE_ETOILE_BG
    ld [hli], a
    ld a, TUILE_ETOILE_BD
    ld [hl], a
    ; le texte : on copie la boite (banque des textes) dans wP6Tampon
    ld a, [wP6Boite]
    cp TRESOR_BOITES
    jr c, .bonne
    xor a
.bonne
    ld c, a
    ld b, 0
    ld hl, TEXTE_TRESOR_1
    add hl, bc
    ld b, h
    ld c, l
    call LireEntreeTexte        ; a = banque, hl = adresse
    ld de, wP6Tampon
    ld bc, 64
    call CopierLointain
    ; on saute le nom du locuteur (aucun : juste TXT_FIN), puis chaque ligne
    ld hl, wP6Tampon
.nom
    ld a, [hli]
    and a
    jr nz, .nom
    ld b, 0                     ; numero de ligne
.debutLigne
    push hl
    ld hl, wCarnetImage + TRESOR_RANGEE_TEXTE * CARNET_COLS + 1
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
    jr z, .fini                 ; TXT_FIN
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
    ; l'aide : A = la suite (ou fermer, a la derniere boite) ; B = la precedente (pas a la premiere)
    ld hl, P6TxtTresorSuite
    ld a, [wP6Boite]
    cp TRESOR_BOITES - 1
    jr c, .aide
    ld hl, P6TxtTresorFin
.aide
    ld b, 1
    ld c, TRESOR_RANGEE_AIDE
    call CarnetTexte
    ld a, [wP6Boite]
    and a
    ret z
    ld hl, P6TxtTresorRetour
    ld b, 11
    ld c, TRESOR_RANGEE_AIDE
    jp CarnetTexte

P6CorpsTresor:
    ret                         ; (le tresor se compose lui-meme : P6ComposerTresor)

P6TxtTresor:        db "Trésor", 0
P6TxtTresorSuite:   db SYMBOLE_BOUTON_A, " Suite", 0
P6TxtTresorFin:     db SYMBOLE_BOUTON_A, " Fermer", 0
P6TxtTresorRetour:  db SYMBOLE_BOUTON_B, " Retour", 0

; La palette de decor 7 pendant le tresor : fond bleu nuit, bord et lueurs bleutes, encre doree (RGB555, octet bas d'abord).
P6PalTresor:
    dw $1842, $59CA, $6A90, $4BBF
