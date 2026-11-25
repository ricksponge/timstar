; ============================================================
;  Ecran « Qui veux-tu etre ? » (ticket T33)
;  Chantier C (accueil), banque BANQUE_ACCUEIL (code et donnees) ; la routine d'etat reste en banque 0.
;
;  Le titre (T32) rend la main avec hEtat = ETAT_CHOIX. Cet ecran montre les QUATRE personnages en vignettes (2 x 2),
;  le joueur en choisit un, et le jeu commence (ou reprend) avec lui. Les prenoms sont fixes : Maximilien (gendarme),
;  Emilie (educatrice), Timothee (eleve), Rouxy (le cocker). Il n'y a ni saisie de prenom ni choix d'apparence
;  (decision de l'auteur : une seule apparence par personnage).
;
;  CONTRAT (ce dont T36, T38 et T40 ont besoin)
;    - Entree : hEtat = ETAT_CHOIX, venant du titre : ecran allume et tout blanc (fondu fini), decor seul.
;      Rien d'autre ne lance cet ecran. Il detruit la carte de fond et prend les tuiles de la banque video 1 juste apres
;      la police (CH_TUILE0 et suivantes : les memes que celles du titre, qui ne servent plus).
;    - Touches : la croix deplace le curseur ; A choisit ; B revient au titre (ETAT_TITRE, InitAccueil rappelee).
;      Sur une vignette « Nouveau », A demande une CONFIRMATION (« C'est parti ? Oui / Non ») : gauche/droite
;      pour changer, A valide, B = Non. Sur une vignette commencee, A relance la partie TOUT DE SUITE : pas de
;      confirmation (elle ne s'affiche que la premiere fois qu'on joue un personnage).
;    - Sortie : hEtat = ETAT_EXPLORATION, l'ecran de la partie charge, le heros pose (HerosPoser), la partie
;      reprise (position, regard, mission en cours, drapeaux communs) ; pour un personnage « Nouveau » : SON ecran de
;      depart (T72 : brigade, chambre, panier ; voir plus bas), et la partie est GARDEE tout de suite (SauverPartie : le personnage devient « commence »
;      et le curseur se retrouvera sur lui au prochain lancement).
;    - Le curseur demarre sur le dernier personnage joue (SVC_DERNIER) ; sans sauvegarde : sur Timothee.
;
;  ECRAN (20 x 18 ; les vignettes sont de 10 x 5 cases ; le texte est en tuiles de la police, banque video 1) :
;    rangee 0      : « Qui veux-tu etre ? »
;    rangees 2-6   : vignettes du haut (Timothee, Emilie)    rangees 8-12 : vignettes du bas (Maximilien, Rouxy)
;    rangee 14, 15 : la question et les reponses (cachees, elles apparaissent a la confirmation)
;    rangee 17     : ce que font A et B
;    Une vignette : rangees 0-1 le portrait (2 x 2 cases), 2 le prenom, 3 « Nouveau » ou « Episode N »
;                   (« Termine » si l'aventure est finie), 4 le petit coffre et le nombre de coffres ouverts.
;  Rien ne s'ecrit en memoire video pendant que l'ecran est allume, SAUF les deux fleches de la confirmation (par la
;  file, DemanderCase). Le curseur, la confirmation et le fondu ne font que changer des PALETTES : la vignette
;  choisie est eclairee, les autres s'assombrissent a la confirmation, la question se revele.
;
;  LES PHASES (wChPhase), dans cet ordre
;    CH_CHARGE    lit les 4 personnages dans la cartouche, ecran eteint : dessine tout, rallume (tout blanc)
;    CH_ENTREE    fondu depuis le blanc
;    CH_CHOIX     le joueur choisit
;    CH_CONFIRME  « C'est parti ? Oui / Non » (vignette « Nouveau » seulement)
;    CH_SORTIE    fondu vers le blanc ; puis le titre (B) ou CH_LANCE
;    CH_LANCE     ecran eteint : le heros, la partie, l'ecran de jeu ; rallume tout blanc
;    CH_REENTREE  fondu depuis le blanc, puis hEtat = ETAT_EXPLORATION
;
;  CE QUE CET ECRAN LIT DE LA SAUVEGARDE (sans rien ecrire, sauf SauverPartie d'un personnage neuf)
;    Pour chaque personnage : SVP_ETAT, SVP_EPISODE_NUM, SVP_COFFRES (1er octet), pris dans la premiere copie valable.
;    La validite d'un bloc est celle de T28 (PersoValable : copie A, puis copie B, un bloc abime repasse a « jamais joue »).
;    SVP_EPISODE_NUM et SVP_COFFRES sont ecrits par SauverPartie (T66, T28) : la vignette dit le vrai episode.
;    T72 : chacun commence a SA place (le point de retour de changement.asm, TablePointsRetour) : Maximilien devant la brigade,
;    Timothee dans sa chambre (chez maman, ou chez papa si le drapeau maison_papa est leve), Rouxy dans son panier, Emilie PROVISOIRE
;    (ticket du Service, SRV-01 : l'ecran n'existe pas) dans la ville, devant chez elle.
;
;  T80 : l'auteur a decide qu'il n'y aurait qu'UN personnage jouable (Timothee). Le titre rend toujours la main a
;  ETAT_CHOIX, mais ChCharger (phase CH_CHARGE) ne dessine plus l'ecran quand wChMontrer vaut 0 (sa valeur normale) :
;  il lit la sauvegarde (ChLireTout), pose wChHeros = HEROS_ELEVE et saute a CH_LANCE. Tout ce qui suit (ChLancer,
;  ChPreparerPartie, ChgApresLecture, fondu d'entree, hEtat = ETAT_EXPLORATION) est inchange. L'ecran et son code
;  restent, pour quand l'auteur ouvrira d'autres personnages : mettre wChMontrer a 1 avant le titre le fait revenir.
;
;  INTRO-MUSIQUE : une PARTIE NEUVE (Timothee n'a jamais joue) passe par l'intro avant la chambre. Dans le chemin T80, ChCharger appelle
;  IntroDemarrer (src/intro.asm) : phase CH_INTRO (une phase de plus, apres CH_REENTREE ; hEtat reste ETAT_CHOIX) pour une partie neuve,
;  CH_LANCE comme avant pour une partie gardee. L'intro rend la main avec CH_LANCE, ecran allume et tout blanc : ChLancer ne change pas.
; ============================================================

; les phases
DEF CH_CHARGE    EQU 0          ; (0 : InitChoix et la remise a zero apres chaque sortie)
DEF CH_ENTREE    EQU 1
DEF CH_CHOIX     EQU 2
DEF CH_CONFIRME  EQU 3
DEF CH_SORTIE    EQU 4
DEF CH_LANCE     EQU 5
DEF CH_REENTREE  EQU 6
DEF CH_INTRO     EQU 7          ; INTRO-MUSIQUE : l'intro (src/intro.asm) est a l'ecran ; elle rend la main avec CH_LANCE

; la place de chaque chose (colonnes et rangees de la carte)
DEF CH_LARGEUR         EQU 10   ; une vignette : 10 cases de large
DEF CH_HAUTEUR         EQU 5    ; et 5 de haut
DEF CH_RANGEE_TITRE    EQU 0
DEF CH_RANGEE_HAUT     EQU 2
DEF CH_RANGEE_BAS      EQU 8
DEF CH_RANGEE_QUESTION EQU 14
DEF CH_RANGEE_REPONSE  EQU 15
DEF CH_RANGEE_ASTUCE   EQU 17
DEF CH_COL_OUI         EQU 7    ; « Oui » (3 cases) et sa fleche une case avant
DEF CH_COL_NON         EQU 13
DEF CH_NB_PLACES       EQU 4
DEF CH_RANGS_MAX       EQU 32   ; rangs d'episode par aventure (EPISODE_RANGS_MAX de episode.asm : verifie plus bas)

; l'etat d'une vignette est celui du bloc (SVP_JAMAIS, SVP_EN_COURS, SVP_FINI : sauvegarde.inc)
DEF CH_ZERO            EQU $30  ; le caractere « 0 » de la police

; les palettes de decor : une par vignette (0 a 3), puis les textes fixes
DEF CH_PAL_TITRE    EQU 4
DEF CH_PAL_ASTUCE   EQU 5       ; devient invisible pendant la confirmation
DEF CH_PAL_QUESTION EQU 6       ; invisible sauf pendant la confirmation (la question, les reponses, les fleches)
DEF CH_PAL_LIBRE    EQU 7
DEF CH_ATTR_TITRE    EQU %00001000 | CH_PAL_TITRE      ; (bit 3 : tuile de la banque video 1)
DEF CH_ATTR_ASTUCE   EQU %00001000 | CH_PAL_ASTUCE
DEF CH_ATTR_QUESTION EQU %00001000 | CH_PAL_QUESTION

; les tuiles : juste apres la police (banque video 1), comme celles du titre
DEF CH_TUILE0        EQU POLICE_NB_TUILES      ; 4 portraits de 4 tuiles, dans l'ordre des places
DEF CH_TUILE_COFFRE  EQU CH_TUILE0 + 16        ; la petite icone de coffre
DEF CH_NB_TUILES     EQU 17
ASSERT CH_TUILE0 + CH_NB_TUILES <= 256, "les dessins de l'ecran de choix debordent de la banque video 1"

; le rythme (images)
DEF CH_GARDE EQU 6              ; images pendant lesquelles A et B sont ignores apres l'apparition

SECTION "VariablesChoix", WRAM0
wChPhase:    ds 1       ; CH_...
wChAttente:  ds 1       ; images a attendre avant la suite
wChSlot:     ds 1       ; la place du curseur : 0 haut gauche, 1 haut droit, 2 bas gauche, 3 bas droit (bit 0 = colonne, bit 1 = rangee)
wChHeros:    ds 1       ; le personnage choisi (HEROS_...)
wChOui:      ds 1       ; pendant la confirmation : 0 = Oui, 1 = Non
wChSortie:   ds 1       ; 0 = on joue, 1 = on revient au titre
wChMontrer:  ds 1       ; T80 : 0 (normal) = l'ecran n'est PAS montre, le titre mene a Timothee ; 1 = l'ecran est montre (les tests d'ecran l'ecrivent a 1)
wChCopies:   ds 1       ; bit 0 : la copie A de la sauvegarde est valable ; bit 1 : la copie B l'est
; les quatre tables ci-dessous se suivent (4 octets chacune) : ChLireTout les remet a zero d'un coup
wChEtat:     ds 4       ; par personnage (HEROS_...) : SVP_JAMAIS, SVP_EN_COURS ou SVP_FINI
wChEpisode:  ds 4       ; son rang d'episode (1 a 32)
wChCoffres:  ds 4       ; son nombre de coffres ouverts
wChCopie:    ds 4       ; la copie ou son bloc a ete lu (0 = A, 1 = B)
wChPlace:    ds 1       ; (travail) la place de la vignette qu'on dessine
wChCol:      ds 1       ; (travail) sa colonne et sa rangee (coin haut gauche)
wChRang:     ds 1
wChAttr:     ds 1       ; (travail) l'attribut de ses cases
wChHerosTmp: ds 1       ; (travail) son personnage
wChN:        ds 1       ; (travail) ChEcrireNombre
wChPoids:    ds 1
wChDejaChiffre: ds 1

SECTION "Choix_banque0", ROM0

EXPORT EtatChoix, InitChoix
EXPORT wChMontrer, wChPhase, wChSlot, wChHeros, wChOui, wChSortie, wChCopies, wChEtat, wChEpisode, wChCoffres, wChCopie

; ------------------------------------------------------------
; InitChoix : appelee par InitAccueil (titre.asm) au demarrage et quand on revient au titre.
; Remet l'ecran de choix a son debut. Modifie AF.
; ------------------------------------------------------------
InitChoix:
    xor a                       ; CH_CHARGE
    ASSERT CH_CHARGE == 0
    ld [wChPhase], a
    ld [wChAttente], a
    ld [wChSortie], a
    ld [wChOui], a
    ld [wChSlot], a
    ld [wChHeros], a
    ld [wChCopies], a
    ld [wChMontrer], a          ; T97 : 0 = l'ecran n'est pas montre (jamais ecrit avant : sur une vraie console
    ret                         ;       la memoire n'est pas a zero, et Start menait a l'ecran de choix)

; ------------------------------------------------------------
; EtatChoix : l'etat « Qui veux-tu etre ? » (un tour par image). Le code est en banque BANQUE_ACCUEIL.
; ------------------------------------------------------------
EtatChoix:
    ldh a, [hBanque]
    push af
    ld a, BANK(ChoixTour)
    call ChangerBanque
    call ChoixTour
    pop af
    jp ChangerBanque

; ============================================================
;  Banque BANQUE_ACCUEIL
; ============================================================
SECTION "Choix_accueil", ROMX, BANK[BANQUE_ACCUEIL]

ChoixTour:
    ld a, [wChAttente]
    and a
    jr z, .agir
    dec a
    ld [wChAttente], a
    ret
.agir
    ld a, [wChPhase]
    cp CH_CHARGE
    jp z, ChCharger
    cp CH_ENTREE
    jp z, ChEntrer
    cp CH_CHOIX
    jp z, ChChoisir
    cp CH_CONFIRME
    jp z, ChConfirmer
    cp CH_SORTIE
    jp z, ChSortir
    cp CH_LANCE
    jp z, ChLancer
    cp CH_INTRO
    jp z, IntroTour             ; INTRO-MUSIQUE : l'intro (intro.asm, meme banque)
    jp ChReentrer

; ------------------------------------------------------------
; CH_CHARGE : on lit la sauvegarde, on eteint l'ecran, on dessine tout, on rallume (tout blanc).
; ------------------------------------------------------------
ChCharger:
    call ChLireTout
    ld a, [wChMontrer]
    and a
    jr nz, .montrer
    ; T80 : un seul personnage jouable. On ne dessine rien : le titre (ecran allume, tout blanc) mene droit a la partie
    ; de Timothee. On fait ce que faisait le choix d'un personnage (ChLireTout ci-dessus : les etats et les copies ;
    ; wChHeros ; puis ChLancer : HerosPoser, ChPreparerPartie, ChgApresLecture, ChargerEcran, SauverPartie si neuf).
    ld a, HEROS_ELEVE
    ld [wChHeros], a
    xor a
    ld [wChSortie], a
    jp IntroDemarrer            ; INTRO-MUSIQUE : partie neuve -> CH_INTRO ; partie gardee -> CH_LANCE (comme avant)
.montrer
    call ChPlacerCurseur
    call FermerBoite            ; par surete : la fenetre reste eteinte pendant tout l'ecran
    call ChEteindre
    ; les dessins, juste apres la police, en banque video 1 (meme banque de ROM : copie simple)
    ld a, 1
    ldh [rVBK], a
    ld hl, Tuiles_Choix
    ld de, $8000 + 16 * CH_TUILE0
    ld bc, Tuiles_ChoixFin - Tuiles_Choix
    call Copier
    xor a
    ldh [rVBK], a
    ; les palettes : les quatre vignettes (la bonne est eclairee), puis les textes fixes
    ld hl, ChPalFixes
    ld de, wPalDecor + 4 * 8
    ld bc, 32
    call Copier
    call ChPoserPalettesBrut
    call ChFond
    ld a, CH_NB_PLACES - 1
.vignette
    push af
    call ChVignette
    pop af
    dec a
    cp $FF
    jr nz, .vignette
    call ChTextes
    ; allume tout blanc : le fondu depuis le blanc commence au tour suivant
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    ld a, TR_NIVEAUX
    ld [wTrNiveau], a
    call FondrePalettes
    call EnvoyerPalettes
    xor a
    ldh [rIF], a
    ld a, %10010001             ; decor seul : ni personnages ni fenetre
    ldh [rLCDC], a
    ei
    ld a, CH_ENTREE
    ld [wChPhase], a
    ld a, TR_PAUSE
    ld [wChAttente], a
    ret

; ChEteindre : eteint l'ecran pendant la fin d'image ; la file et les demandes de palettes sont remises a zero.
ChEteindre:
    di
.attendre
    ldh a, [rLY]
    cp 144
    jr c, .attendre
    xor a
    ldh [rLCDC], a
    ldh [hFileLec], a
    ldh [hFileEcr], a
    ldh [hPalettes], a
    ret

; ------------------------------------------------------------
; CH_ENTREE : fondu depuis le blanc, un pas a la fois.
; ------------------------------------------------------------
ChEntrer:
    ld a, [wTrNiveau]
    and a
    jr z, .fini
    dec a
    ld [wTrNiveau], a
    call FondrePalettes
    call DemanderPalettes
    ld a, TR_PAUSE
    ld [wChAttente], a
    ret
.fini
    ld a, CH_CHOIX
    ld [wChPhase], a
    ld a, CH_GARDE
    ld [wChAttente], a          ; une touche tapee pendant le fondu ne compte pas
    ret

; ------------------------------------------------------------
; CH_CHOIX : la croix deplace le curseur, A choisit, B revient au titre.
; ------------------------------------------------------------
ChChoisir:
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_B, a
    jr nz, .titre
    bit TOUCHE_A, a
    jr nz, .valider
    ld c, a
    ld a, [wChSlot]
    bit TOUCHE_DROITE, c
    jr nz, .droite
    bit TOUCHE_GAUCHE, c
    jr nz, .gauche
    bit TOUCHE_HAUT, c
    jr nz, .haut
    bit TOUCHE_BAS, c
    ret z
    or %10                      ; bas
    jr .bouge
.haut
    and %01
    jr .bouge
.droite
    or %01
    jr .bouge
.gauche
    and %10
.bouge
    ld b, a
    ld a, [wChSlot]
    cp b
    ret z                       ; deja au bord : rien ne change
    ld a, b
    ld [wChSlot], a
    jp ChPoserPalettes          ; la vignette eclairee change
.titre
    ld a, 1
    ld [wChSortie], a
    jp ChPartir
.valider
    ld a, [wChSlot]
    ld e, a
    ld d, 0
    ld hl, ChPlaceHeros
    add hl, de
    ld a, [hl]
    ld [wChHeros], a            ; le personnage de cette vignette
    ld e, a
    ld hl, wChEtat
    add hl, de
    ld a, [hl]
    ASSERT SVP_JAMAIS == 0
    and a
    jr z, .nouveau
    xor a
    ld [wChSortie], a
    jp ChPartir                 ; une partie commencee : on la reprend tout de suite
.nouveau
    xor a
    ld [wChOui], a              ; le curseur de la confirmation commence sur « Oui »
    ld a, CH_CONFIRME
    ld [wChPhase], a
    call ChMarqueurs
    jp ChPoserPalettes          ; les autres vignettes s'assombrissent, la question se revele

; ------------------------------------------------------------
; CH_CONFIRME : « C'est parti ? Oui / Non ». Gauche et droite changent, A valide, B = Non.
; ------------------------------------------------------------
ChConfirmer:
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_B, a
    jr nz, .non
    bit TOUCHE_A, a
    jr nz, .valider
    ld c, a
    ld a, [wChOui]
    bit TOUCHE_GAUCHE, c
    jr nz, .oui
    bit TOUCHE_DROITE, c
    ret z
    ld b, 1                     ; vers « Non »
    jr .change
.oui
    ld b, 0
.change
    cp b
    ret z
    ld a, b
    ld [wChOui], a
    jp ChMarqueurs
.valider
    ld a, [wChOui]
    and a
    jr nz, .non
    xor a
    ld [wChSortie], a
    jp ChPartir                 ; « Oui » : on joue
.non
    ld a, CH_CHOIX
    ld [wChPhase], a
    jp ChPoserPalettes          ; l'ecran redevient celui du choix (la question se cache a nouveau)

; ChPartir : les couleurs d'arrivee du fondu sont celles de l'ecran, puis le fondu vers le blanc commence.
ChPartir:
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    xor a
    ld [wTrNiveau], a
    ld [wChAttente], a
    ld a, CH_SORTIE
    ld [wChPhase], a
    ret

; ------------------------------------------------------------
; CH_SORTIE : fondu vers le blanc ; a la fin, le titre (B) ou le chargement de la partie.
; ------------------------------------------------------------
ChSortir:
    ld a, [wTrNiveau]
    cp TR_NIVEAUX
    jr z, .fini
    inc a
    ld [wTrNiveau], a
    call FondrePalettes
    call DemanderPalettes
    ld a, TR_PAUSE
    ld [wChAttente], a
    ret
.fini
    ld a, [wChSortie]
    and a
    jr nz, .titre
    ld a, CH_LANCE
    ld [wChPhase], a            ; au tour suivant : on charge la partie
    ret
.titre
    call InitAccueil            ; le titre repart de son debut (InitAccueil rappelle InitChoix : la phase redevient CH_CHARGE)
    ld a, ETAT_TITRE
    ldh [hEtat], a
    ret

; ------------------------------------------------------------
; CH_LANCE : ecran eteint, le personnage, la partie, l'ecran de jeu ; on rallume tout blanc, decor et personnages.
; Ce qu'on fait ici est ce que fait le demarrage pour une partie reprise (ReprendreOuCommencer, ChargerEcran).
; ------------------------------------------------------------
ChLancer:
    call ChEteindre
    ld a, [wChHeros]
    call HerosPoser             ; wHerosJoue ET les dessins du personnage (ecran eteint : copie directe)
    call ChPreparerPartie       ; A = l'ecran de la partie
    push af                     ; T72 : ChgApresLecture modifie tout, A compris : sans cela ChargerEcran recevait un numero au hasard
    call ChgApresLecture        ; T38 : l'episode et les coffres de ce personnage (sans cela, les garder les ecraserait)
    pop af
    call ChargerEcran
    ld a, [wChHeros]
    ld e, a
    ld d, 0
    ld hl, wChEtat
    add hl, de
    ld a, [hl]
    and a
    call z, SauverPartie        ; un personnage neuf : la partie est gardee tout de suite
    call AfficherEcranEteint
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    ld a, TR_NIVEAUX
    ld [wTrNiveau], a
    call FondrePalettes
    call EnvoyerPalettes
    xor a
    ldh [hImage], a             ; pose immobile, comme au demarrage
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
    ld a, CH_REENTREE
    ld [wChPhase], a
    ld a, TR_PAUSE
    ld [wChAttente], a
    ret

; ChPreparerPartie : pose ce qu'il faut a la partie du personnage wChHeros. Sortie : A = l'ecran a charger.
; Un personnage « Nouveau » : bloc vide, devant la brigade, rien en cours. Un personnage commence : son bloc est relu
; dans la copie ou il etait valable, puis c'est ce que fait ReprendreOuCommencer. Modifie tout.
ChPreparerPartie:
    ld a, [wChHeros]
    ld [wSauveNum], a           ; de quel personnage est le bloc de wSauvePerso
    ld e, a
    ld d, 0
    ld hl, wChEtat
    add hl, de
    ld a, [hl]
    and a
    jr nz, .reprise
    ; ---- un personnage neuf ----
    ld hl, wSauvePerso
    ld b, SVP_TAILLE
    call ViderBloc
    call DepaqueterMission      ; aucune mission en cours, zero point
    jp ChgPoserRetour           ; T72 : SA place de depart (hJoueurX, hJoueurY, hDirection) et A = son ecran
.reprise
    ; ---- un personnage commence : son bloc, dans la copie ou on l'a trouve ----
    ld hl, wChCopie
    add hl, de
    ld a, [hl]
    ld hl, SAUVE_COPIE_A
    and a
    jr z, .copieA
    ld hl, SAUVE_COPIE_B
.copieA
    ld a, [wChHeros]
    call ChLireBloc
    ld a, [wSauvePerso + SVP_X]
    ldh [hJoueurX], a
    ld a, [wSauvePerso + SVP_Y]
    ldh [hJoueurY], a
    ld a, [wSauvePerso + SVP_REGARD]
    ldh [hDirection], a
    ld hl, wSauveCommun + SVC_DRAPEAUX
    ld de, wDrapeaux
    ld bc, SVC_DRAPEAUX_NB
    call Copier
    call DepaqueterMission
    ld a, [wSauvePerso + SVP_ECRAN]
    ret

; ------------------------------------------------------------
; CH_REENTREE : fondu depuis le blanc, puis l'exploration reprend.
; ------------------------------------------------------------
ChReentrer:
    ld a, [wTrNiveau]
    and a
    jr z, .fini
    dec a
    ld [wTrNiveau], a
    call FondrePalettes
    call DemanderPalettes
    ld a, TR_PAUSE
    ld [wChAttente], a
    ret
.fini
    call InitChoix              ; l'ecran est fini : il repartira de son debut si on revient
    xor a                       ; ETAT_EXPLORATION
    ASSERT ETAT_EXPLORATION == 0
    ldh [hEtat], a
    ret

; ============================================================
;  La sauvegarde, lue sans rien changer
; ============================================================

; ChLireCommun : HL = le debut d'une copie dans la cartouche -> son bloc commun dans wSauveCommun. Modifie tout.
ChLireCommun:
    push hl
    call OuvrirSauvegarde
    pop hl
    ld de, wSauveCommun
    ld bc, SVC_TAILLE
    call Copier
    jp FermerSauvegarde

; ChLireBloc : A = un personnage, HL = le debut d'une copie -> son bloc dans wSauvePerso (wSauveNum = A). Modifie tout.
ChLireBloc:
    ld [wSauveNum], a
    push hl
    call OuvrirSauvegarde
    pop hl
    call AdressePerso           ; HL = le bloc de ce personnage dans la copie
    ld de, wSauvePerso
    ld bc, SVP_TAILLE
    call Copier
    jp FermerSauvegarde

; ChLireTout : remplit wChEtat, wChEpisode, wChCoffres, wChCopie et wChCopies d'apres la cartouche.
; Une copie est utilisable si son bloc COMMUN est valable ; un personnage est « commence » si son bloc l'est dans
; la copie A, sinon dans la copie B. Sinon : jamais joue. A la fin, wSauveCommun est le bloc commun de la copie A
; si elle est valable, sinon de la B (comme le demarrage), et wSauvePerso n'a plus d'importance. Modifie tout.
ChLireTout:
    ld hl, wChEtat
    ld b, 16
    call ViderBloc              ; les quatre tables d'un coup
    xor a
    ld [wChCopies], a
    ld hl, SAUVE_COPIE_A
    call ChLireCommun
    call CommunValable
    jr c, .pasA
    ld a, 1
    ld [wChCopies], a
.pasA
    ld hl, SAUVE_COPIE_B
    call ChLireCommun
    call CommunValable
    jr c, .pasB
    ld a, [wChCopies]
    or 2
    ld [wChCopies], a
.pasB
    ld a, [wChCopies]
    and a
    jr nz, .quelqueChose
    jp ViderTampons             ; aucune copie valable : rien n'a jamais ete joue
.quelqueChose
    bit 0, a
    jr z, .heros
    ld hl, SAUVE_COPIE_A
    call ChLireCommun           ; wSauveCommun = celui de la copie A, qui vient d'etre ecrasee par celui de B
.heros
    xor a
.suivant
    ld [wChHerosTmp], a
    call ChLireUnHeros
    ld a, [wChHerosTmp]
    inc a
    cp CH_NB_PLACES
    jr nz, .suivant
    ret

; ChLireUnHeros : le personnage wChHerosTmp, dans la copie A puis dans la B. Modifie tout.
ChLireUnHeros:
    ld a, [wChCopies]
    bit 0, a
    jr z, .essaiB
    ld hl, SAUVE_COPIE_A
    ld a, [wChHerosTmp]
    call ChLireBloc
    call PersoValable
    jr nc, .bon
    ld a, [wChCopies]
.essaiB
    bit 1, a
    ret z
    ld hl, SAUVE_COPIE_B
    ld a, [wChHerosTmp]
    call ChLireBloc
    call PersoValable
    ret c
    ld a, 1                     ; trouve dans la copie B
    jr .range
.bon
    xor a                       ; trouve dans la copie A
.range
    ld [wChN], a                ; (provisoirement : la copie)
    ld a, [wChHerosTmp]
    ld e, a
    ld d, 0
    ld hl, wChCopie
    add hl, de
    ld a, [wChN]
    ld [hl], a
    ld hl, wChEtat
    add hl, de
    ld a, [wSauvePerso + SVP_ETAT]
    ld [hl], a
    ld hl, wChCoffres
    add hl, de
    ld a, [wSauvePerso + SVP_COFFRES]
    ld [hl], a
    ; le rang d'episode : le numero range est « personnage x 32 + rang - 1 » (episode.asm) ; autre chose = le 1er
    ld a, [wSauvePerso + SVP_EPISODE_NUM]
    ld b, a
    rlca
    rlca
    rlca                        ; les 3 bits du haut passent en bas : numero / 32
    and %00000111
    cp e
    ld a, 1
    jr nz, .rang
    ld a, b
    and CH_RANGS_MAX - 1
    inc a
.rang
    ld hl, wChEpisode
    add hl, de
    ld [hl], a
    ret

; ChPlacerCurseur : le curseur demarre sur le dernier personnage joue s'il est commence, sinon sur Timothee.
; Modifie tout.
ChPlacerCurseur:
    xor a
    ld [wChSlot], a
    ld a, [wChCopies]
    and a
    ret z                       ; pas de sauvegarde : Timothee
    ld a, [wSauveCommun + SVC_DERNIER]
    cp CH_NB_PLACES
    ret nc
    ld e, a
    ld d, 0
    ld hl, wChEtat
    add hl, de
    ld a, [hl]
    and a
    ret z                       ; il n'a pas de partie : Timothee
    ld hl, ChHerosPlace
    add hl, de
    ld a, [hl]
    ld [wChSlot], a
    ret

; ============================================================
;  Dessiner (ECRAN ETEINT seulement : ecritures directes permises). TiPoser, TiEcrireChaine, TiEcrireCentre et
;  TiPoserPalette sont ceux de titre.asm (meme banque).
; ============================================================

; ChFond : les 360 cases : des espaces, dans la palette du titre (le fond d'un seul tenant).
ChFond:
    ld c, 0
.rangee
    ld b, 0
.colonne
    ld d, TUILE_ESPACE
    ld e, CH_ATTR_TITRE
    call TiPoser
    inc b
    ld a, b
    cp 20
    jr c, .colonne
    inc c
    ld a, c
    cp 18
    jr c, .rangee
    ret

; ChTextes : le titre, ce que font A et B, la question et les reponses (ces deux-la sont cachees par leur palette).
ChTextes:
    ld hl, ChTexteTitre
    ld c, CH_RANGEE_TITRE
    ld e, CH_ATTR_TITRE
    call TiEcrireCentre
    ld hl, ChTexteAstuce
    ld c, CH_RANGEE_ASTUCE
    ld e, CH_ATTR_ASTUCE
    call TiEcrireCentre
    ld hl, ChTexteQuestion
    ld c, CH_RANGEE_QUESTION
    ld e, CH_ATTR_QUESTION
    call TiEcrireCentre
    ld hl, ChTexteOui
    ld b, CH_COL_OUI
    ld c, CH_RANGEE_REPONSE
    ld e, CH_ATTR_QUESTION
    call TiEcrireChaine
    ld hl, ChTexteNon
    ld b, CH_COL_NON
    ld c, CH_RANGEE_REPONSE
    ld e, CH_ATTR_QUESTION
    jp TiEcrireChaine

; ChEcrireCentre : HL = texte, B = colonne d'une case de CH_LARGEUR, C = rangee, E = attribut.
; Le texte est centre dans la case. Modifie AF, B, D, HL.
ChEcrireCentre:
    push hl
    ld d, 0
.compte
    ld a, [hli]
    and a
    jr z, .fini
    cp TXT_LIGNE
    jr z, .fini
    inc d
    jr .compte
.fini
    ld a, CH_LARGEUR
    sub d
    srl a
    add b
    ld b, a
    pop hl
    jp TiEcrireChaine

; ChChiffres : A = un nombre (0 a 255) -> A = son nombre de chiffres (1 a 3).
ChChiffres:
    cp 100
    jr nc, .trois
    cp 10
    jr nc, .deux
    ld a, 1
    ret
.deux
    ld a, 2
    ret
.trois
    ld a, 3
    ret

; ChEcrireNombre : A = un nombre (0 a 255), B = colonne, C = rangee, E = attribut. Pas de zero de tete.
; Sortie : B = la colonne apres le dernier chiffre. Modifie AF, D, HL.
ChEcrireNombre:
    ld [wChN], a
    xor a
    ld [wChDejaChiffre], a
    ld a, 100
    call .poids
    ld a, 10
    call .poids
    ld a, [wChN]                ; les unites : toujours ecrites (0 s'ecrit « 0 »)
    add CH_ZERO
    ld d, a
    call TiPoser
    inc b
    ret
.poids                          ; A = 100 ou 10 : le chiffre de ce poids (sauf un zero de tete)
    ld [wChPoids], a
    ld d, 0
.sous
    ld a, [wChN]
    ld hl, wChPoids
    cp [hl]
    jr c, .fait
    sub [hl]
    ld [wChN], a
    inc d
    jr .sous
.fait
    ld a, d
    and a
    jr nz, .ecrit
    ld a, [wChDejaChiffre]
    and a
    ret z                       ; un zero de tete : on ne l'ecrit pas
.ecrit
    ld a, 1
    ld [wChDejaChiffre], a
    ld a, d
    add CH_ZERO
    ld d, a
    call TiPoser
    inc b
    ret

; ChVignette : A = une place (0 a 3). Dessine sa vignette (10 x 5 cases) : fond, portrait, prenom, etat, coffres.
; Modifie tout.
ChVignette:
    ld [wChPlace], a
    or %00001000
    ld [wChAttr], a             ; la palette de la vignette = sa place (bit 3 : tuiles de la banque video 1)
    ld a, [wChPlace]
    add a
    ld e, a
    ld d, 0
    ld hl, ChOrigines
    add hl, de
    ld a, [hli]
    ld [wChCol], a
    ld a, [hl]
    ld [wChRang], a
    ld a, [wChPlace]
    ld e, a
    ld d, 0
    ld hl, ChPlaceHeros
    add hl, de
    ld a, [hl]
    ld [wChHerosTmp], a
    ; le fond : des espaces dans la palette de la vignette
    ld a, [wChRang]
    ld c, a
.rangee
    ld a, [wChCol]
    ld b, a
.case
    ld d, TUILE_ESPACE
    ld a, [wChAttr]
    ld e, a
    call TiPoser
    inc b
    ld a, [wChCol]
    add CH_LARGEUR
    cp b
    jr nz, .case
    inc c
    ld a, [wChRang]
    add CH_HAUTEUR
    cp c
    jr nz, .rangee
    ; le portrait : 4 tuiles au milieu, en haut
    ld a, [wChPlace]
    add a
    add a
    add CH_TUILE0
    ld d, a
    ld a, [wChCol]
    add 4
    ld b, a
    ld a, [wChRang]
    ld c, a
    ld a, [wChAttr]
    ld e, a
    call TiPoser                ; haut gauche
    inc b
    inc d
    call TiPoser                ; haut droite
    dec b
    inc c
    inc d
    call TiPoser                ; bas gauche
    inc b
    inc d
    call TiPoser                ; bas droite
    ; le prenom
    ld a, [wChHerosTmp]
    add a
    ld e, a
    ld d, 0
    ld hl, TablePrenoms         ; la table des prenoms vit dans heros.asm (T34)
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ld a, [wChCol]
    ld b, a
    ld a, [wChRang]
    add 2
    ld c, a
    ld a, [wChAttr]
    ld e, a
    call ChEcrireCentre
    ; l'etat
    ld a, [wChHerosTmp]
    ld e, a
    ld d, 0
    ld hl, wChEtat
    add hl, de
    ld a, [hl]
    ASSERT SVP_JAMAIS == 0
    and a
    jr nz, .commence
    ld hl, ChTexteNouveau       ; jamais joue : « Nouveau », rien d'autre
    ld a, [wChCol]
    ld b, a
    ld a, [wChRang]
    add 3
    ld c, a
    ld a, [wChAttr]
    ld e, a
    jp ChEcrireCentre
.commence
    cp SVP_FINI
    jr z, .fini
    ld a, [wChHerosTmp]         ; « Episode N »
    ld e, a
    ld d, 0
    ld hl, wChEpisode
    add hl, de
    ld a, [hl]
    push af
    ld hl, ChTexteEpisode
    ld a, [wChCol]
    ld b, a
    ld a, [wChRang]
    add 3
    ld c, a
    ld a, [wChAttr]
    ld e, a
    call TiEcrireChaine
    pop af
    call ChEcrireNombre
    jr .coffres
.fini
    ld hl, ChTexteTermine       ; aventure finie
    ld a, [wChCol]
    ld b, a
    ld a, [wChRang]
    add 3
    ld c, a
    ld a, [wChAttr]
    ld e, a
    call ChEcrireCentre
.coffres                        ; le petit coffre et le nombre de coffres ouverts
    ld a, [wChHerosTmp]
    ld e, a
    ld d, 0
    ld hl, wChCoffres
    add hl, de
    ld a, [hl]
    push af
    call ChChiffres
    add 2                       ; l'icone, une case vide, les chiffres
    ld b, a
    ld a, CH_LARGEUR
    sub b
    srl a
    ld b, a
    ld a, [wChCol]
    add b
    ld b, a
    ld a, [wChRang]
    add 4
    ld c, a
    ld a, [wChAttr]
    ld e, a
    ld d, CH_TUILE_COFFRE
    call TiPoser
    inc b
    inc b
    pop af
    jp ChEcrireNombre

; ============================================================
;  Les palettes (changer des couleurs est la seule chose qui bouge pendant que l'ecran est allume)
; ============================================================

; ChPoserPalettesBrut : les quatre palettes de vignette dans wPalDecor, d'apres la phase et le curseur :
; la vignette du curseur est eclairee ; pendant la confirmation les autres sont sombres. Modifie tout.
ChPoserPalettesBrut:
    xor a
.place
    ld [wChPlace], a
    ld hl, ChPalNormale
    ld c, a
    ld a, [wChSlot]
    cp c
    jr nz, .autre
    ld hl, ChPalChoisie
    jr .pose
.autre
    ld a, [wChPhase]
    cp CH_CONFIRME
    jr nz, .pose
    ld hl, ChPalSombre
.pose
    ld a, [wChPlace]
    add a
    add a
    add a                       ; 8 octets par palette
    ld e, a
    ld d, 0
    add hl, de
    ld a, [wChPlace]
    call TiPoserPalette
    ld a, [wChPlace]
    inc a
    cp CH_NB_PLACES
    jr nz, .place
    ret

; ChPoserPalettes : tout ce qui depend de la phase, puis demande l'envoi. Pendant la confirmation la question
; se montre et ce que font A et B se cache ; sinon l'inverse. Modifie tout.
ChPoserPalettes:
    call ChPoserPalettesBrut
    ld a, [wChPhase]
    cp CH_CONFIRME
    ld hl, ChPalAstuce
    ld de, ChPalCachee
    jr nz, .pose
    ld hl, ChPalCachee
    ld de, ChPalQuestion
.pose
    push de
    ld a, CH_PAL_ASTUCE
    call TiPoserPalette
    pop hl
    ld a, CH_PAL_QUESTION
    call TiPoserPalette
    jp DemanderPalettes

; ChMarqueurs : la fleche de la confirmation est devant « Oui » ou devant « Non » (par la file : l'ecran est allume).
; Modifie AF.
ChMarqueurs:
    ld b, CH_COL_OUI - 2
    ld c, CH_RANGEE_REPONSE
    ld e, CH_ATTR_QUESTION
    ld a, [wChOui]
    and a
    ld d, SYMBOLE_CHOIX
    jr z, .oui
    ld d, TUILE_ESPACE
.oui
    call DemanderCase
    ld b, CH_COL_NON - 2
    ld a, [wChOui]
    and a
    ld d, TUILE_ESPACE
    jr z, .non
    ld d, SYMBOLE_CHOIX
.non
    jp DemanderCase

; ------------------------------------------------------------
; Les tables
; ------------------------------------------------------------
; Les places : 0 haut gauche, 1 haut droit, 2 bas gauche, 3 bas droit. Le coin haut gauche (colonne, rangee) de chacune.
ChOrigines:
    db 0,  CH_RANGEE_HAUT
    db 10, CH_RANGEE_HAUT
    db 0,  CH_RANGEE_BAS
    db 10, CH_RANGEE_BAS
ASSERT @ - ChOrigines == CH_NB_PLACES * 2
ASSERT CH_LARGEUR * 2 == 20

; Qui est a quelle place (Timothee d'abord : c'est la que le curseur commence quand rien n'a ete joue).
ChPlaceHeros:
    db HEROS_ELEVE, HEROS_EDUCATRICE, HEROS_GENDARME, HEROS_ROUXY
ASSERT @ - ChPlaceHeros == CH_NB_PLACES
; et l'inverse : a quelle place est chaque personnage (dans l'ordre des HEROS_)
ChHerosPlace:
    ASSERT HEROS_GENDARME == 0 && HEROS_ELEVE == 1 && HEROS_EDUCATRICE == 2 && HEROS_ROUXY == 3
    db 2, 0, 1, 3
ASSERT @ - ChHerosPlace == HEROS_NB
ASSERT HEROS_NB == CH_NB_PLACES

; --- les textes (donnees/interface/choix/textes.txt) ---
EXPORT ChTexteTitre, ChTexteAstuce, ChTexteQuestion, ChTexteOui, ChTexteNon, ChTexteNouveau, ChTexteEpisode, ChTexteTermine
ChTexteTitre:    db "Qui veux-tu être ?", 0
ChTexteAstuce:   db "<BOUTON_A> Jouer <BOUTON_B> Titre", 0
ChTexteQuestion: db "C'est parti ?", 0
ChTexteOui:      db "Oui", 0
ChTexteNon:      db "Non", 0
ChTexteNouveau:  db "Nouveau", 0
ChTexteEpisode:  db "Episode ", 0
ChTexteTermine:  db "Terminé", 0

; --- les palettes (4 couleurs de 2 octets : rouge + vert x 32 + bleu x 1024, chaque canal de 0 a 31) ---
MACRO CH_RGB
    dw (\3 << 10) | (\2 << 5) | \1
ENDM
; La couleur 0 de chaque palette est la nuit bleue du titre : le fond de l'ecran est d'un seul tenant. Dans une
; vignette, la couleur 0 est le fond (et le trait fonce des portraits), la 1 la peau, la 2 le clair (le texte,
; qui devient dore quand la vignette est choisie), la 3 la couleur propre du personnage (kepi, cheveux, pelage...).
DEF CH_NUIT_R EQU 3
DEF CH_NUIT_V EQU 6
DEF CH_NUIT_B EQU 14

MACRO CH_PAL_NORMALE            ; \1 \2 \3 = la couleur propre
    CH_RGB CH_NUIT_R, CH_NUIT_V, CH_NUIT_B
    CH_RGB 30, 25, 20
    CH_RGB 31, 30, 22
    CH_RGB \1, \2, \3
ENDM
MACRO CH_PAL_CHOISIE            ; fond eclairci, texte dore
    CH_RGB 9, 15, 27
    CH_RGB 30, 25, 20
    CH_RGB 31, 28, 10
    CH_RGB \1, \2, \3
ENDM
MACRO CH_PAL_SOMBRE             ; tout s'assombrit (la confirmation met le personnage choisi en valeur)
    CH_RGB CH_NUIT_R, CH_NUIT_V, CH_NUIT_B
    CH_RGB 11, 9, 9
    CH_RGB 11, 13, 19
    CH_RGB (\1) / 2, (\2) / 2, (\3) / 2
ENDM

; Un jeu de quatre palettes, dans l'ordre des places : Timothee (rouge), Emilie (brun), Maximilien (bleu), Rouxy (roux).
ChPalNormale:
    CH_PAL_NORMALE 26, 11, 7
    CH_PAL_NORMALE 18, 10, 4
    CH_PAL_NORMALE 12, 22, 29
    CH_PAL_NORMALE 22, 13, 4
ChPalChoisie:
    CH_PAL_CHOISIE 26, 11, 7
    CH_PAL_CHOISIE 18, 10, 4
    CH_PAL_CHOISIE 12, 22, 29
    CH_PAL_CHOISIE 22, 13, 4
ChPalSombre:
    CH_PAL_SOMBRE 26, 11, 7
    CH_PAL_SOMBRE 18, 10, 4
    CH_PAL_SOMBRE 12, 22, 29
    CH_PAL_SOMBRE 22, 13, 4
ASSERT ChPalSombre - ChPalChoisie == CH_NB_PLACES * 8

; Les palettes des textes fixes (de 4 a 7) : le titre (la police ecrit avec la couleur 2), ce que font A et B,
; la question (cachee : la couleur 2 devient la nuit), et une palette libre.
ChPalFixes:
    ASSERT CH_PAL_TITRE == 4 && CH_PAL_ASTUCE == 5 && CH_PAL_QUESTION == 6 && CH_PAL_LIBRE == 7
ChPalTitre:
    CH_RGB CH_NUIT_R, CH_NUIT_V, CH_NUIT_B
    CH_RGB 31, 30, 22
    CH_RGB 31, 28, 12
    CH_RGB 2, 2, 2
ChPalAstuce:
    CH_RGB CH_NUIT_R, CH_NUIT_V, CH_NUIT_B
    CH_RGB 31, 30, 22
    CH_RGB 20, 24, 31
    CH_RGB 2, 2, 2
ChPalCachee:
    CH_RGB CH_NUIT_R, CH_NUIT_V, CH_NUIT_B
    CH_RGB CH_NUIT_R, CH_NUIT_V, CH_NUIT_B
    CH_RGB CH_NUIT_R, CH_NUIT_V, CH_NUIT_B
    CH_RGB CH_NUIT_R, CH_NUIT_V, CH_NUIT_B
    REPT 4
        CH_RGB CH_NUIT_R, CH_NUIT_V, CH_NUIT_B
    ENDR
ASSERT @ - ChPalFixes == 32
ChPalQuestion:
    CH_RGB CH_NUIT_R, CH_NUIT_V, CH_NUIT_B
    CH_RGB 31, 30, 22
    CH_RGB 31, 28, 10
    CH_RGB 2, 2, 2

; ============================================================
;  Les dessins : 4 portraits de 16 x 16 pixels (4 tuiles chacun : haut gauche, haut droit, bas gauche, bas droit),
; dans l'ordre des PLACES de l'ecran (Timothee, Emilie, Maximilien, Rouxy), puis la petite icone de coffre (8 x 8).
; Chaque chiffre est un pixel : 0 le fond (et le trait fonce), 1 la peau, 2 le clair, 3 la couleur propre du personnage.
; La meme image, lisible d'un coup d'oeil, est dans donnees/interface/choix/portraits.txt
; (tools/tests/test_choix_heros.py refuse que les deux se contredisent).
; ============================================================
EXPORT Tuiles_Choix, Tuiles_ChoixFin
Tuiles_Choix:
    ; eleve rangee 0, case 0
    dw `00000000
    dw `00000333
    dw `00003333
    dw `00033333
    dw `00033111
    dw `00031011
    dw `00001111
    dw `00001111
    ; eleve rangee 0, case 1
    dw `00000000
    dw `33300000
    dw `33330000
    dw `33333000
    dw `11133000
    dw `11013000
    dw `11110000
    dw `11110000
    ; eleve rangee 1, case 0
    dw `00001110
    dw `00000111
    dw `00000011
    dw `00002221
    dw `00022232
    dw `00222232
    dw `00222232
    dw `00222232
    ; eleve rangee 1, case 1
    dw `01110000
    dw `11100000
    dw `11000000
    dw `12222000
    dw `23222200
    dw `23222220
    dw `23222220
    dw `23222220
    ; educatrice rangee 0, case 0
    dw `00000333
    dw `00003333
    dw `00033333
    dw `00033111
    dw `00033111
    dw `00033101
    dw `00033111
    dw `00033110
    ; educatrice rangee 0, case 1
    dw `33300000
    dw `33333000
    dw `33333300
    dw `11133300
    dw `11133300
    dw `11013300
    dw `11133300
    dw `01133300
    ; educatrice rangee 1, case 0
    dw `00003311
    dw `00000331
    dw `00000031
    dw `00002221
    dw `00022222
    dw `00222222
    dw `00222222
    dw `00222222
    ; educatrice rangee 1, case 1
    dw `11133000
    dw `11330000
    dw `13000000
    dw `12222000
    dw `22222200
    dw `22222220
    dw `22222220
    dw `22222220
    ; gendarme rangee 0, case 0
    dw `00000000
    dw `00000333
    dw `00003332
    dw `00003333
    dw `00333333
    dw `00001111
    dw `00001011
    dw `00001111
    ; gendarme rangee 0, case 1
    dw `00000000
    dw `33300000
    dw `23333000
    dw `33333000
    dw `33333300
    dw `11110000
    dw `11010000
    dw `11110000
    ; gendarme rangee 1, case 0
    dw `00001110
    dw `00000111
    dw `00000021
    dw `00003322
    dw `00033332
    dw `00333332
    dw `00333332
    dw `00333332
    ; gendarme rangee 1, case 1
    dw `01110000
    dw `11100000
    dw `12000000
    dw `22330000
    dw `23333300
    dw `23333330
    dw `23333330
    dw `23333330
    ; rouxy rangee 0, case 0
    dw `00000000
    dw `00000111
    dw `00001111
    dw `00333111
    dw `03333111
    dw `03333101
    dw `03333111
    dw `03333122
    ; rouxy rangee 0, case 1
    dw `00000000
    dw `11100000
    dw `11110000
    dw `11133300
    dw `11133330
    dw `10133330
    dw `11133330
    dw `22133330
    ; rouxy rangee 1, case 0
    dw `03333120
    dw `03333112
    dw `00333111
    dw `00333011
    dw `00033000
    dw `00000000
    dw `00000000
    dw `00000000
    ; rouxy rangee 1, case 1
    dw `02133330
    dw `21133330
    dw `11133300
    dw `11033300
    dw `00033000
    dw `00000000
    dw `00000000
    dw `00000000
    ; icone coffre
    dw `00000000
    dw `02222220
    dw `02111120
    dw `02222220
    dw `02211220
    dw `02111120
    dw `02222220
    dw `00000000
Tuiles_ChoixFin:
ASSERT Tuiles_ChoixFin - Tuiles_Choix == CH_NB_TUILES * 16

ASSERT CH_RANGS_MAX == EPISODE_RANGS_MAX, "l'ecran de choix compte 32 rangs d'episode par aventure, pas episode.asm"

; INTRO-MUSIQUE : l'intro de la partie neuve, entre le titre et la chambre. Incluse ici parce que main.asm est gele.
INCLUDE "intro.asm"
