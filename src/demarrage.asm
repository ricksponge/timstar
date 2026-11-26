; ============================================================
;  Point d'entree de la cartouche et mise en route du jeu
; ============================================================

SECTION "Entete", ROM0[$0100]
    nop
    jp Demarrage
    ds $0150 - @, 0   ; logo et controles, remplis par rgbfix

SECTION "Programme", ROM0[$0150]
Demarrage:
    di
    ld sp, $FFFE

    ; la routine de transfert rapide des personnages va en memoire rapide
    call InitCopieOAM

    ; la puce MBC5 : memoire de sauvegarde fermee, 9e bit a 0, banque 1 visible
    xor a
    ld [rRAMG], a
    ld [rROMB1], a
    ld a, 1
    call ChangerBanque

    ; essai d'un appel vers la banque 1 : la routine y ecrit $A5 dans hDemo
    ld hl, DemoBanque1
    ld a, BANK(DemoBanque1)
    call AppelLointain

    ; attendre la fin de l'image avant d'eteindre l'ecran
.attendre
    ldh a, [rLY]
    cp 144
    jr c, .attendre
    xor a
    ldh [rLCDC], a
    ldh [rNR52], a
    ldh [rVBK], a

    ; les dessins des tuiles des personnages (communs a toutes les zones) : ils commencent
    ; a la tuile PERSOS_PREMIERE_TUILE. Ceux de la zone sont charges avec l'ecran (ecran.asm).
    ld hl, Tuiles_Persos
    ld de, $8000 + 16 * PERSOS_PREMIERE_TUILE
    ld bc, Tuiles_PersosFin - Tuiles_Persos
    ld a, BANK(Tuiles_Persos)   ; T23 : les dessins sont en banque BANQUE_TUILES_FIXES
    call CopierLointain

    ; la police et le cadre de la boite de dialogue (banque video 1), boite fermee
    call InitDialogue
    call InitCarnet             ; T20 : carnet ferme
    call InitPoints             ; T18 : zero point pour la mission en cours
    call InitMissions           ; T19 : aucune mission en cours
    ; T25 : un appel par chantier du jalon 2, vers une routine VIDE de son fichier (rien a mettre a zero pour
    ; l'instant). Le ticket qui a des variables remplit la sienne ; ce fichier n'a plus a changer. Ordre : les
    ; heros d'abord, le son en dernier (rNR52 a ete coupe plus haut : InitSon le rallume).
    call InitHeros              ; heros.asm (T30)
    call InitAccueil            ; titre.asm (T32)
    call InitEpisode            ; episode.asm (T35)
    call InitChangement         ; changement.asm (T38)
    call InitCoffre             ; coffre.asm (T44)
    call InitCollection         ; collection.asm (T48)
    call InitCroisements        ; croisements.asm (T50)
    call InitTemps              ; saisons.asm (T52)
    call InitMiniJeux           ; minijeux.asm (T55)
    call InitSon                ; son.asm (T56)
    call SignalInit             ; T97 : signal.asm (la memoire de travail n'est pas videe au demarrage)
    ld a, BANQUE_CARNET         ; T97 : la page Decouvertes du carnet (decouvertes.asm), comme P6Init (changement.asm)
    ld hl, DecInit
    call AppelLointain

    ; la file d'ecritures video est vide ; aucune demande de palettes en attente
    xor a
    ldh [hFileLec], a
    ldh [hFileEcr], a
    ldh [hPalettes], a

    ; vider la table fantome des personnages : le gendarme et l'ecran la remplissent
    ld hl, wOAM
    ld b, OAM_TAILLE
    xor a
.viderOAM
    ld [hli], a
    dec b
    jr nz, .viderOAM

    ; l'ecran de depart, charge depuis les donnees : grille, collisions, personnages et
    ; palettes en memoire vive, puis dessin direct (l'ecran est eteint : c'est permis)
    call InitDrapeaux           ; T12 : aucun drapeau d'histoire leve (version provisoire)
    call InitEcran
    call ReprendreOuCommencer   ; T21 : sauvegarde valable = on reprend ; sinon partie neuve (devant la brigade)
    call ChargerEcran           ; (A = l'ecran ; ReprendreOuCommencer a aussi pose position, regard, drapeaux)
    call AfficherEcranEteint
    call EtatDeDepart           ; T25 : A = l'etat ou l'on commence (titre.asm ; ETAT_EXPLORATION jusqu'a T32)
    ldh [hEtat], a
    xor a
    ldh [hVBlank], a
    ldh [hTouches], a
    ldh [hTouchesNouvelles], a
    ldh [hImage], a             ; pose immobile
    ldh [hAnim], a
    ldh [rSCX], a
    ldh [rSCY], a

    ; le gendarme entre dans la table fantome, puis on la copie une premiere
    ; fois (ecran eteint : c'est permis) pour que la 1re image soit juste
    call PreparerPersonnages
    call hCopieOAM

    ; FIX-BOOT : si le jeu commence par le titre, les couleurs de la console passent au blanc AVANT de rallumer
    ; (sinon la facade de l'ecran de depart se voit pendant les images d'attente du titre). Le titre pose les siennes.
    ld a, BANQUE_ACCUEIL
    ld hl, TitreVoile
    call AppelLointain

    ; rallumer l'ecran : decor + personnages
    ld a, %10010011
    ldh [rLCDC], a
    xor a
    ldh [rIF], a
    ld a, 1
    ldh [rIE], a
    ei
    ; ... et on entre dans la boucle (boucle.asm)
    jp Boucle
