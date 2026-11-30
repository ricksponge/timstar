; ============================================================
;  La boucle du jeu : un tour par image, et la machine a etats
; ============================================================

SECTION "Boucle", ROM0
Boucle:
    halt
    nop
    ldh a, [hVBlank]
    and a
    jr z, Boucle
    xor a
    ldh [hVBlank], a

    call LireTouches            ; croix + boutons, tenues et nouvelles
    call EtatCourant            ; la logique de l'etat du jeu
    call PreparerPersonnages    ; remplit la table fantome (copiee a la fin d'image)
    call CacherSousBoite        ; boite de dialogue ouverte : cache les personnages en dessous
    call CarnetCacher           ; T20 : carnet ouvert : cache tous les personnages
    call TempsDeJeuImage        ; T25 : point d'accroche, un appel par image, tout etat (sauvegarde.asm)
    jr Boucle

; Appelle la routine de l'etat actuel (hEtat), par la table de sauts.
EtatCourant:
    ldh a, [hEtat]
    add a               ; 2 octets par adresse
    ld e, a
    ld d, 0
    ld hl, TableEtats
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    jp hl               ; la routine de l'etat rend la main avec ret

; Un etat = une routine. L'ordre doit suivre les ETAT_... de materiel.inc.
; Un ASSERT avant chaque ligne controle que sa place est bien le numero de l'etat (un oubli ou une inversion ne s'assemble pas).
; T25 : la table est COMPLETE (13 etats) et GELEE pour tout le jalon 2 : un chantier remplace le contenu de sa
; routine (dans son fichier), il ne touche ni cette table ni materiel.inc. Les routines des etats 6 a 12 sont vides.
; Une routine d'etat doit etre en banque 0 : le saut ne change pas de banque (corps lointain : AppelLointain).
TableEtats:
    ASSERT @ - TableEtats == ETAT_EXPLORATION * 2
    dw EtatExploration      ; ETAT_EXPLORATION
    ASSERT @ - TableEtats == ETAT_DIALOGUE * 2
    dw EtatDialogue         ; ETAT_DIALOGUE (dialogue.asm)
    ASSERT @ - TableEtats == ETAT_TRANSITION * 2
    dw EtatTransition       ; ETAT_TRANSITION (transition.asm)
    ASSERT @ - TableEtats == ETAT_SCRIPT * 2
    dw EtatScript           ; ETAT_SCRIPT (script.asm)
    ASSERT @ - TableEtats == ETAT_CARNET * 2
    dw EtatCarnet           ; ETAT_CARNET (carnet.asm, T20)
    ASSERT @ - TableEtats == ETAT_FIN_MISSION * 2
    dw EtatFinMission       ; ETAT_FIN_MISSION (fin_mission.asm, T19)
    ASSERT @ - TableEtats == ETAT_TITRE * 2
    dw EtatTitre            ; ETAT_TITRE (titre.asm, T32)
    ASSERT @ - TableEtats == ETAT_CHOIX * 2
    dw EtatChoix            ; ETAT_CHOIX (choix.asm, T33)
    ASSERT @ - TableEtats == ETAT_PRENOM * 2
    dw EtatPrenom           ; ETAT_PRENOM (prenom.asm, T34)
    ASSERT @ - TableEtats == ETAT_COFFRE * 2
    dw EtatCoffre           ; ETAT_COFFRE (coffre.asm, T45)
    ASSERT @ - TableEtats == ETAT_CARTON * 2
    dw EtatCarton           ; ETAT_CARTON (episode.asm, T36)
    ASSERT @ - TableEtats == ETAT_FIN_EPISODE * 2
    dw EtatFinEpisode       ; ETAT_FIN_EPISODE (episode.asm, T36)
    ASSERT @ - TableEtats == ETAT_MINIJEU * 2
    dw EtatMiniJeu          ; ETAT_MINIJEU (minijeux.asm, T55)
    ASSERT @ - TableEtats == ETAT_NB * 2

; Etat « exploration » : le gendarme marche.
EtatExploration:
    call EssayerCarnet      ; T20 : Start ouvre le carnet (carnet.asm)
    ret c
    call EssayerParler      ; touche A devant un habitant qui a un script : il demarre (script.asm)
    ret c                   ; (le gendarme ne bouge pas cette image)
    call EssayerSauver      ; T21 : SELECT = point de sauvegarde provisoire (sauvegarde.asm)
    ret c
    call DetecterBord       ; T09 : un bord franchi lance la transition (retenue a 1)
    ret c
    call DetecterPorte      ; T10 : la croix poussee contre une porte lance la transition (retenue a 1)
    ret c
    call VieTour            ; vie.asm : habitants vivants/mobiles, eau qui scintille, ambiance, bulle « ! »
    jp DeplacerJoueur
