; AVENTURE: eleve
; ============================================================
;  L'interpreteur de scripts (ticket T16)
;
;  Un script se lit dans la ROM : wScriptBanque + wScriptPtr. L'etat ETAT_SCRIPT lit les commandes
;  une par une (voir script.inc) jusqu'a une commande qui rend la main (dire : le texte est a
;  l'ecran) ou jusqu'a `fin`. Au plus SCRIPT_CMD_MAX commandes par image : un script qui boucle
;  ne fige jamais le jeu. Pendant tout le script le gendarme ne bouge pas.
;
;  CONTRAT
;   - Lancer un script : A = banque, HL = adresse du premier octet, puis `call LancerScript`
;     (modifie tout). L'etat passe a ETAT_SCRIPT. Pas de parleur : `tourner QUI_PARLEUR` ne fait rien.
;   - Touche A en exploration : EssayerParler (appelee par EtatExploration), retenue 1 = un script
;     a demarre (le gendarme ne bouge pas cette image).
;   - `dire` lance LancerTexte (dialogue.asm) et reste dans ETAT_SCRIPT : c'est ce fichier qui
;     regarde wDlgResultat. Les autres etats ne sont pas touches.
;   - Fin du script : ETAT_EXPLORATION, et le parleur retrouve le regard qu'il avait avant.
;   - T17 : `poser` et `oter` changent un drapeau tout de suite ; si un script en a change un, `fin` appelle
;     RecalculerCollision (les personnages dont le drapeau a change apparaissent ou disparaissent, et tous les
;     autres reprennent le regard de leur fichier d'ecran). On ne le fait QU'A LA FIN : wScriptParleur est une
;     place dans wPresents, et ces places changent des qu'un personnage apparait ou disparait.
; ============================================================

DEF SCRIPT_PORTEE   EQU 10   ; le point sonde est 10 pixels devant les pieds du heros (tolerance genereuse)
DEF SCRIPT_CMD_MAX  EQU 32   ; commandes executees au plus par image
DEF SCRIPT_RIEN     EQU $FF  ; wScriptParleur : pas de parleur

; ce que le script attend (wScriptAttente)
DEF SCA_RIEN  EQU 0          ; rien : on lit la commande suivante
DEF SCA_TEXTE EQU 1          ; la fin du texte lance par `dire`
; T17 et la suite : d'autres attentes (delai...) viendront ici

SECTION "VariablesScript", WRAM0
wScriptBanque:        ds 1   ; banque du script en cours
wScriptPtr:           ds 2   ; prochain octet a lire
wScriptAttente:       ds 1   ; SCA_...
wScriptParleur:       ds 1   ; place du parleur dans wPresents (SCRIPT_RIEN = aucun)
wScriptRegardOrigine: ds 1   ; son regard avant qu'il se tourne vers le gendarme
wScriptNbCmd:         ds 1   ; commandes deja executees a cette image
wScriptIdx:           ds 1   ; (recherche) place en cours d'examen
wScriptT1:            ds 1   ; petits calculs de RegardVersJoueur
wScriptT2:            ds 1
wScriptT3:            ds 1
wScriptRecalcul:      ds 1   ; T17 : 1 = un drapeau a change, `fin` refait la liste des personnages presents

SECTION "Script", ROM0

EXPORT LancerScript, EssayerParler, EtatScript, RegardVersJoueur, TrouverParleur
EXPORT wScriptBanque, wScriptPtr, wScriptAttente, wScriptParleur, wScriptRegardOrigine, TableCommandes

; T62 : le corps de EssayerParler, TrouverParleur, RegardVersJoueur (et EcartAxe) vit en banque BANQUE_HEROS (entree_lointaine,
; materiel.inc : memes noms, memes registres). Ils ne lisent aucun script : la banque du script n'a pas a rester visible.
entree_lointaine EssayerParler
entree_lointaine TrouverParleur
entree_lointaine RegardVersJoueur

; ------------------------------------------------------------
; LancerScript : A = banque, HL = adresse du script. Modifie tout.
; ------------------------------------------------------------
LancerScript:
    ld [wScriptBanque], a
    ld a, l
    ld [wScriptPtr], a
    ld a, h
    ld [wScriptPtr + 1], a
    ld a, SCA_RIEN
    ld [wScriptAttente], a
    ld [wScriptRecalcul], a     ; (SCA_RIEN = 0) aucun drapeau n'a encore change
    ld a, SCRIPT_RIEN
    ld [wScriptParleur], a
    xor a
    ldh [hImage], a             ; le gendarme se tient immobile
    ldh [hAnim], a
    ld a, ETAT_SCRIPT
    ldh [hEtat], a
    jp NoterRepere              ; T92 : le repere de l'avancement au debut du script (sauvegarde.asm) ; CmdFin le relira
                                ; (jp : l'entree rend la main a notre appelant, comme le ret d'avant)

; AdresseEntree : A = place dans wPresents -> HL = l'entree. Modifie A, DE.
AdresseEntree:
    ld e, a
    add a
    add e
    add a                       ; x 6 (PRESENT_TAILLE)
    ld e, a
    ld d, 0
    ld hl, wPresents
    add hl, de
    ret

; FixerRegard : A = place dans wPresents, B = direction (DIR_...). Modifie A, DE, HL.
FixerRegard:
    call AdresseEntree
    inc hl
    inc hl
    inc hl
    ld [hl], b
    ret

; ------------------------------------------------------------
; EtatScript : l'etat « script » (un tour par image).
; ------------------------------------------------------------
EtatScript:
    ldh a, [hBanque]
    push af
    ld a, [wScriptAttente]
    cp SCA_TEXTE
    jr nz, .commandes
    call EtatDialogue           ; fait avancer le texte (il change de banque et la rend)
    ld a, ETAT_SCRIPT
    ldh [hEtat], a              ; a sa fin, le dialogue remet l'exploration : on reste dans le script
    ld a, [wDlgResultat]
    cp DLG_EN_COURS
    jr z, .rendre               ; le texte continue
    ld a, SCA_RIEN
    ld [wScriptAttente], a
.commandes
    xor a
    ld [wScriptNbCmd], a
.suivante
    ld a, [wScriptNbCmd]
    inc a
    ld [wScriptNbCmd], a
    cp SCRIPT_CMD_MAX + 1
    jr nc, .rendre              ; assez pour cette image
    ld a, [wScriptBanque]
    call ChangerBanque
    call ScriptOctet            ; A = la commande
    cp SC_NB
    jr c, .connue
    xor a                       ; commande inconnue : on arrete le script (SC_FIN)
.connue
    add a
    ld e, a
    ld d, 0
    ld hl, TableCommandes
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    call .appeler
    jr nc, .suivante            ; retenue 0 : commande suivante
.rendre
    pop af
    jp ChangerBanque
.appeler
    jp hl

; Une entree par commande, dans l'ordre des SC_... de script.inc (un ASSERT avant chaque ligne controle sa place).
TableCommandes:
    ASSERT @ - TableCommandes == SC_FIN * 2
    dw CmdFin
    ASSERT @ - TableCommandes == SC_DIRE * 2
    dw CmdDire
    ASSERT @ - TableCommandes == SC_TOURNER * 2
    dw CmdTourner
    ASSERT @ - TableCommandes == SC_CHOIX * 2
    dw CmdChoix                 ; T18 (script_choix.asm)
    ASSERT @ - TableCommandes == SC_SELON * 2
    dw CmdSelon
    ASSERT @ - TableCommandes == SC_POINTS * 2
    dw CmdPoints
    ASSERT @ - TableCommandes == SC_POSER * 2
    dw CmdPoser
    ASSERT @ - TableCommandes == SC_OTER * 2
    dw CmdOter
    ASSERT @ - TableCommandes == SC_SI * 2
    dw CmdSi
    ASSERT @ - TableCommandes == SC_SINON * 2
    dw CmdSinon
    ASSERT @ - TableCommandes == SC_ALLER * 2
    dw CmdAller
    ASSERT @ - TableCommandes == SC_SAUVER * 2
    dw CmdSauver                ; T21 (sauvegarde.asm)
    ASSERT @ - TableCommandes == SC_MISSION * 2
    dw CmdMission               ; T19 (missions.asm)
    ASSERT @ - TableCommandes == SC_ETAPE * 2
    dw CmdEtape
    ASSERT @ - TableCommandes == SC_NOTE * 2
    dw CmdNote
    ASSERT @ - TableCommandes == SC_FINMISSION * 2
    dw CmdFinMission
    ASSERT @ - TableCommandes == SC_EPISODE * 2
    dw CmdEpisode               ; T25 : vide (episode.asm, T35)
    ASSERT @ - TableCommandes == SC_CARTON * 2
    dw CmdCarton                ; T25 : vide (episode.asm, T36)
    ASSERT @ - TableCommandes == SC_FINEPISODE * 2
    dw CmdFinEpisode            ; T25 : vide (episode.asm, T36)
    ASSERT @ - TableCommandes == SC_COFFRE * 2
    dw CmdCoffre                ; T25 : vide (coffre.asm, T46)
    ASSERT @ - TableCommandes == SC_MINIJEU * 2
    dw CmdMiniJeu               ; T25 : vide (minijeux.asm, T55)
    ASSERT @ - TableCommandes == SC_SON * 2
    dw CmdSon                   ; T25 : vide (son.asm, T56)
    ASSERT @ - TableCommandes == SC_MUSIQUE * 2
    dw CmdMusique               ; T25 : vide (son.asm, T57)
    ASSERT @ - TableCommandes == SC_MOMENT * 2
    dw CmdMoment                ; T25 : vide (saisons.asm, T52)
    ASSERT @ - TableCommandes == SC_SAISON * 2
    dw CmdSaison                ; T25 : vide (saisons.asm, T52)
    ASSERT @ - TableCommandes == SC_EPISODESUIVANT * 2
    dw CmdEpisodeSuivant        ; T81 (episode.asm)
    ASSERT @ - TableCommandes == SC_LETTRE * 2
    dw CmdLettre                ; T81 (scripts_lettre.asm)
    ASSERT @ - TableCommandes == SC_TRESOR * 2
    dw CmdTresor                ; T81 (scripts_lettre.asm)
    ASSERT @ - TableCommandes == SC_DONNEROBJET * 2
    dw CmdDonnerObjet           ; T100 (donner_objet.asm)
    ASSERT @ - TableCommandes == SC_RELANCE * 2
    dw CmdRelance               ; RELANCE (relance.asm)
TableCommandesFin:
ASSERT (TableCommandesFin - TableCommandes) == SC_NB * 2

; ScriptOctet : lit l'octet du script et avance. La banque du script doit etre visible.
; Sortie : A = l'octet. Modifie HL.
ScriptOctet:
    ld hl, wScriptPtr
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ld a, [hli]
    push af
    ld a, l
    ld [wScriptPtr], a
    ld a, h
    ld [wScriptPtr + 1], a
    pop af
    ret

; --- les commandes : elles rendent retenue 0 (suite) ou retenue 1 (rendre la main) ---

; fin : le parleur reprend son regard, retour a l'exploration.
CmdFin:
    ld a, [wScriptParleur]
    cp SCRIPT_RIEN
    jr z, .fini
    ld b, a
    ld a, [wNbPresents]
    cp b
    jr z, .fini                 ; (la liste a change : on n'y touche pas)
    jr c, .fini
    ld a, [wScriptRegardOrigine]
    ld c, a
    ld a, b
    call AdresseEntree
    inc hl
    inc hl
    inc hl
    ld [hl], c
.fini
    ld a, SCRIPT_RIEN
    ld [wScriptParleur], a
    ld a, ETAT_EXPLORATION
    ldh [hEtat], a
    ; T17 : un drapeau a change pendant le script : on refait la liste des presents (un personnage
    ; apparait ou disparait). On le fait ICI, apres que le parleur a repris son regard et que plus rien
    ; ne se sert de sa place : RecalculerCollision peut changer toutes les places de wPresents.
    ld a, [wScriptRecalcul]
    and a
    jr z, .sansRecalcul
    xor a
    ld [wScriptRecalcul], a
    call RecalculerCollision
.sansRecalcul
    call SauverSiChange         ; T92 : si le script a fait avancer la partie, on la garde (sauvegarde.asm)
    call FinJeuControler        ; M1 : la fin du jeu a 70 % (episode.asm) : lance Script_FinDuJeu si le seuil est franchi
    scf
    ret

; dire : dw numero de texte. Lance le texte et attend sa fin.
CmdDire:
    call ScriptOctet
    ld c, a
    call ScriptOctet
    ld b, a                     ; BC = numero du texte
    call LancerTexte
    jr nc, .lance
    and a                       ; numero inconnu : rien lance, on passe a la commande suivante
    ret
.lance
    ld a, ETAT_SCRIPT
    ldh [hEtat], a              ; LancerTexte a pose ETAT_DIALOGUE : le script reste le chef
    ld a, SCA_TEXTE
    ld [wScriptAttente], a
    scf
    ret

; tourner : db qui, db direction.
CmdTourner:
    call ScriptOctet
    ld c, a                     ; C = qui
    call ScriptOctet
    ld b, a                     ; B = direction
    ld a, c
    cp QUI_PARLEUR
    jr nz, .place
    ld a, [wScriptParleur]
.place
    cp SCRIPT_RIEN
    jr z, .rien                 ; pas de parleur
    ld c, a                     ; C = place
    ld hl, wNbPresents
    cp [hl]
    jr nc, .rien                ; cette place n'existe pas
    ld a, b
    cp VERS_JOUEUR
    jr nz, .fixer
    push bc                     ; (RegardVersJoueur modifie BC : on garde la place)
    ld a, c
    call AdresseEntree
    call RegardVersJoueur
    pop bc
    ld b, a
.fixer
    ld a, c
    call FixerRegard
.rien
    and a                       ; retenue a 0 : suite
    ret

; ------------------------------------------------------------
;  T17 : drapeaux et sauts
; ------------------------------------------------------------

; poser : db numero de drapeau. Leve le drapeau ; la liste des presents sera refaite a `fin`.
; Si c'est une 1re decouverte (DR_LU_*) ou un bonus reussi, declenche le pop etoile + tintement (vie.asm) !
CmdPoser:
    call ScriptOctet
    push af
    call TesterOctet
    jr nz, .dejaPose            ; deja leve : pas de double fanfare
    pop af
    push af
    ; Verifie si c'est un point de decouverte (DR_LU_A01..C12 ou C13..C15) ou un bonus reussi
    cp DR_LU_A01
    jr c, .verifCommun
    cp DR_LU_C12 + 1
    jr c, .estDecouverte
.verifCommun
    cp DR_LU_C13
    jr c, .verifBonus
    cp DR_LU_C15 + 1
    jr c, .estDecouverte
.verifBonus
    cp DR_BONUS_QUETES_DETAIL0
    jr z, .estDecouverte
    cp DR_BONUS_QUETES_DETAIL2
    jr z, .estDecouverte
    cp DR_BONUS_CARTE_RENDUE
    jr nz, .dejaPose
.estDecouverte
    call VieDecouverte          ; pop etoile doree + tintement doux !
.dejaPose
    pop af
    call PoserOctet
    jr ScriptDrapeauChange

; oter : db numero de drapeau. Baisse le drapeau ; la liste des presents sera refaite a `fin`.
CmdOter:
    call ScriptOctet
    call OterOctet
ScriptDrapeauChange:
    ld a, 1
    ld [wScriptRecalcul], a
    and a                       ; retenue a 0 : suite
    ret

; si : db drapeau, dw adresse. Saute a l'adresse si le drapeau est leve.
CmdSi:
    call ScriptLireDrapeauEtAdresse
    jr nz, ScriptSauter
    and a
    ret

; sinon : db drapeau, dw adresse. Saute a l'adresse si le drapeau est baisse.
CmdSinon:
    call ScriptLireDrapeauEtAdresse
    jr z, ScriptSauter
    and a
    ret

; aller : dw adresse. Saute toujours.
CmdAller:
    call ScriptOctet
    ld c, a
    call ScriptOctet
    ld b, a
    ; ... et on enchaine sur ScriptSauter

; ScriptSauter : BC = adresse (dans la banque du script) -> le script reprend la. Retenue 0 : suite.
ScriptSauter:
    ld a, c
    ld [wScriptPtr], a
    ld a, b
    ld [wScriptPtr + 1], a
    and a
    ret

; ScriptLireDrapeauEtAdresse : lit db drapeau, dw adresse. Sortie : BC = l'adresse, NZ si le drapeau est
; leve, Z s'il est baisse. Modifie AF, BC, HL.
ScriptLireDrapeauEtAdresse:
    call ScriptOctet
    call TesterOctet          ; NZ = leve
    push af                     ; on garde le resultat du test
    call ScriptOctet
    ld c, a
    call ScriptOctet
    ld b, a
    pop af
    ret

SECTION "Script_moteur", ROMX, BANK[BANQUE_HEROS]

; ------------------------------------------------------------
; EssayerParler : appelee a chaque image d'exploration. Touche A tout juste enfoncee et un habitant
; qui a un script devant le gendarme : l'habitant se tourne vers lui et son script demarre.
; Sortie : retenue 1 = un script a demarre ; retenue 0 = rien ne s'est passe. Modifie tout.
; ------------------------------------------------------------
EssayerParler_corps:
    ld a, [wFinGarde]
    and a
    jr z, .libre
    cp FIN_GARDE_ECRIT
    jr z, .libre                ; (255 : une page de la fin s'ecrit, ce n'est pas le compte a rebours d'ici)
    ld b, a
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_A, a
    ld a, b
    jr z, .compte
    ld a, FIN_GARDE_ARRIVEE + 1 ; un A tape ici recommence le compte : il faut RELACHER A (FIN_GARDE_ARRIVEE images) avant de la rejouer
.compte
    dec a
    ld [wFinGarde], a           ; T104 : on vient d'arriver devant l'etoile : A attend FIN_GARDE_ARRIVEE images (un A en rafale ne la rejoue pas)
    and a                       ; retenue 0 : rien ne s'est passe
    ret
.libre
    call HerosChoisirAction     ; T31 : ce que A ferait ici (wHerosAction) ; un humain : ACTION_AUCUNE, sans calcul
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_A, a
    jp z, .rien
    call HerosAPeutParler       ; T31 : Rouxy ne parle pas (retenue 1) ; un humain : comme avant
    jp c, .rien
    call TrouverParleur_corps   ; Passe 1 : habitant avec script devant le heros (portee genereuse)
    jr nc, .parlerDevant
    call EssayerLire            ; Passe 2 : panneau / objet devant le heros (6 px puis 12 px)
    ret c
    call TrouverParleurProche_corps ; Passe 3 : habitant avec script juste a cote (360 degres)
    jr nc, .parlerProche
    call EssayerLireProche      ; Passe 4 : panneau / objet juste a cote (360 degres)
    ret c
    jr .rien
.parlerDevant
    ld [wScriptIdx], a          ; sauve l'index du personnage trouve AVANT xor a !
    xor a
    ld [wScriptT3], a           ; 0 = trouve devant (le heros garde sa direction)
    jr .lancerParole
.parlerProche
    ld a, 1
    ld [wScriptT3], a           ; 1 = trouve a cote (le heros se tourne vers lui)
    ld a, [wScriptT1]           ; recupere l'index du plus proche
    ld [wScriptIdx], a
.lancerParole
    ld a, [wScriptIdx]
    call AdresseEntree
    ld de, 4
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a                     ; HL = son script
    ld a, h
    or l
    jr z, .rien                 ; garde-fou : sans script
    ; T65 : le bit 15 de l'adresse dit « script de la seconde banque » (SUITE_DRAPEAU, materiel.inc) ; on le retire
    bit 7, h
    ld a, BANQUE_SCRIPTS
    jr z, .banqueScript
    res 7, h
    ld a, BANQUE_SCRIPTS_SUITE
.banqueScript
    call LancerScript
    ld a, BRUIT_PAROLE          ; BRUITAGES : un petit « pop » quand on adresse la parole a quelqu'un (une fois par conversation)
    call DemanderBruitage
    ld a, [wScriptIdx]
    call SignalServi            ; T89 : cette personne a servi (signal.asm ; ne change aucun registre)
    call VieInteractionPerso    ; vie.asm : petit coeur ou etoile qui monte au-dessus de l'habitant (conserve A)
    ld [wScriptParleur], a
    call AdresseEntree
    push hl
    inc hl
    inc hl
    inc hl
    ld a, [hl]
    ld [wScriptRegardOrigine], a
    pop hl
    ld a, [wScriptT3]           ; sauve l'indicateur proche avant RegardVersJoueur_corps
    push af
    call RegardVersJoueur_corps ; A = la direction qui regarde le heros
    ld b, a
    pop af
    and a
    jr z, .gardeRegardHeros
    ld a, b
    xor 1                       ; direction opposee : le heros se tourne face a l'habitant
    ldh [hDirection], a
.gardeRegardHeros
    ld a, [wScriptParleur]
    call FixerRegard
    scf                         ; un script a demarre
    ret
.rien
    jp EssayerSeReposer         ; T53 : personne a qui parler : A sur le point de retour = se reposer (retenue 1 si fait, sinon 0)

; ------------------------------------------------------------
; TrouverParleur : qui est devant le heros ? On prend un point SCRIPT_PORTEE pixels devant ses
; pieds, dans le sens de son regard, et on cherche un personnage (avec script) dans un carre
; elargi de 24 x 24 autour de lui (marge de 4 pixels de chaque cote).
; Sortie : retenue 0 + A = sa place dans wPresents ; retenue 1 = personne. Modifie tout.
; ------------------------------------------------------------
TrouverParleur_corps:
    ldh a, [hJoueurX]
    ld b, a
    ldh a, [hJoueurY]
    ld c, a                     ; les pieds : x + 4 a x + 11, y + 8 a y + 15
    ldh a, [hDirection]
    and a                       ; DIR_BAS
    jr nz, .pasBas
    ld a, b
    add 8
    ld b, a
    ld a, c
    add 15 + SCRIPT_PORTEE
    ld c, a
    jr .sonde
.pasBas
    cp DIR_HAUT
    jr nz, .pasHaut
    ld a, b
    add 8
    ld b, a
    ld a, c
    add 8
    sub SCRIPT_PORTEE
    jr nc, .okHaut
    xor a                       ; borne a 0 (bord haut)
.okHaut
    ld c, a
    jr .sonde
.pasHaut
    cp DIR_GAUCHE
    jr nz, .droite
    ld a, b
    add 4
    sub SCRIPT_PORTEE
    jr nc, .okGauche
    xor a                       ; borne a 0 (bord gauche)
.okGauche
    ld b, a
    ld a, c
    add 12
    ld c, a
    jr .sonde
.droite
    ld a, b
    add 11 + SCRIPT_PORTEE
    ld b, a
    ld a, c
    add 12
    ld c, a
.sonde                          ; B = x du point, C = y du point
    ld a, [wNbPresents]
    and a
    jr z, .personne
    xor a
    ld [wScriptIdx], a
.entree
    ld a, [wScriptIdx]
    call AdresseEntree          ; HL = l'entree : code, colonne, ligne, regard, scriptLo, scriptHi
    push hl
    ld de, 4
    add hl, de
    ld a, [hli]
    or [hl]
    pop hl
    jr z, .suivant              ; ignore les personnages sans script (ex. voiture)
    inc hl
    ld a, [hli]                 ; colonne
    add a
    add a
    add a
    add 8                       ; centre X du personnage
    sub b
    jr nc, .dxPos
    cpl
    inc a
.dxPos
    cp 13                       ; |B - centreX| <= 12 (zone 25 px de large)
    jr nc, .suivant
    ld a, [hl]                  ; ligne
    add a
    add a
    add a
    add 8                       ; centre Y du personnage
    sub c
    jr nc, .dyPos
    cpl
    inc a
.dyPos
    cp 13                       ; |C - centreY| <= 12 (zone 25 px de haut)
    jr nc, .suivant
    ld a, [wScriptIdx]          ; trouve
    and a                       ; retenue a 0
    ret
.suivant
    ld a, [wScriptIdx]
    inc a
    ld [wScriptIdx], a
    ld hl, wNbPresents
    cp [hl]
    jr c, .entree
.personne
    scf
    ret

; ------------------------------------------------------------
; TrouverParleurProche_corps : cherche le personnage (avec script) le plus proche autour du heros
; (rayon de 22 pixels en X et en Y entre centres), quelle que soit la direction regardee.
; Sortie : retenue 0 + A et wScriptT1 = sa place dans wPresents ; retenue 1 = personne. Modifie tout.
; ------------------------------------------------------------
TrouverParleurProche_corps:
    ld a, [wNbPresents]
    and a
    jr z, .personne
    ld a, $FF
    ld [wScriptT1], a           ; meilleur index ($FF = aucun)
    ld [wScriptT2], a           ; meilleure distance Manhattan
    ldh a, [hJoueurX]
    add 8
    ld b, a                     ; B = centre X du heros
    ldh a, [hJoueurY]
    add 12
    ld c, a                     ; C = centre Y des pieds du heros
    xor a
    ld [wScriptIdx], a
.entree
    ld a, [wScriptIdx]
    call AdresseEntree
    push hl
    ld de, 4
    add hl, de
    ld a, [hli]
    or [hl]
    pop hl
    jr z, .suivant              ; ignore les personnages sans script
    inc hl
    ld a, [hli]                 ; colonne
    add a
    add a
    add a
    add 8
    sub b
    jr nc, .dxPos
    cpl
    inc a
.dxPos
    cp 23                       ; |dx| <= 22 pixels
    jr nc, .suivant
    ld d, a                     ; D = |dx|
    ld a, [hl]                  ; ligne
    add a
    add a
    add a
    add 8
    sub c
    jr nc, .dyPos
    cpl
    inc a
.dyPos
    cp 23                       ; |dy| <= 22 pixels
    jr nc, .suivant
    add d                       ; A = |dx| + |dy|
    ld hl, wScriptT2
    cp [hl]
    jr nc, .suivant             ; pas plus proche que le meilleur actuel
    ld [hl], a
    ld a, [wScriptIdx]
    ld [wScriptT1], a
.suivant
    ld a, [wScriptIdx]
    inc a
    ld [wScriptIdx], a
    ld hl, wNbPresents
    cp [hl]
    jr c, .entree
    ld a, [wScriptT1]
    cp $FF
    jr z, .personne
    and a                       ; retenue 0
    ret
.personne
    scf
    ret

; ------------------------------------------------------------
; RegardVersJoueur : HL = une entree de wPresents -> A = la direction (DIR_...) dans laquelle ce
; personnage regarde le gendarme. On compare, sur chaque axe, l'ecart entre le carre du personnage
; (16 x 16) et les pieds du gendarme (8 x 8) : le plus grand ecart donne l'axe. Si les deux se
; recouvrent sur un axe, c'est l'autre axe qui compte. Modifie tout.
; ------------------------------------------------------------
RegardVersJoueur_corps:
    inc hl
    ld a, [hli]                 ; colonne
    add a
    add a
    add a
    ld b, a                     ; bord gauche du personnage
    ld a, [hl]                  ; ligne
    add a
    add a
    add a
    ld [wScriptT1], a           ; bord haut
    ldh a, [hJoueurX]
    add 4
    ld c, a                     ; bord gauche des pieds
    call EcartAxe
    ld [wScriptT2], a           ; ecart horizontal + 1
    ld a, e
    ld [wScriptT3], a           ; le gendarme est a gauche (1) ou a droite (0)
    ld a, [wScriptT1]
    ld b, a
    ldh a, [hJoueurY]
    add 8
    ld c, a                     ; bord haut des pieds
    call EcartAxe               ; A = ecart vertical + 1, E = au-dessus (1) ou en dessous (0)
    ld d, a
    ld a, [wScriptT2]
    cp d
    jr c, .vertical             ; ecart horizontal plus petit
    and a
    jr z, .bas                  ; les deux a 0 : on se recouvre, il regarde vers le bas
    ld a, [wScriptT3]           ; horizontal : le gendarme est a gauche -> il regarde a gauche
    and a
    ld a, DIR_DROITE
    ret z
    ld a, DIR_GAUCHE
    ret
.vertical
    ld a, e
    and a
    ld a, DIR_BAS
    ret z
    ld a, DIR_HAUT
    ret
.bas
    ld a, DIR_BAS
    ret

; EcartAxe : B = debut du personnage (16 de long), C = debut des pieds du gendarme (8 de long).
; Sortie : A = ecart entre les deux + 1 (0 = ils se recouvrent), E = 1 si le gendarme est avant le
; personnage (a gauche ou au-dessus), 0 sinon. Modifie A, D, E.
EcartAxe:
    ld a, b
    add 16
    ld d, a                     ; fin du personnage
    ld a, c
    cp d
    jr c, .pasApres
    sub d                       ; les pieds commencent apres la fin du personnage
    inc a
    ld e, 0
    ret
.pasApres
    ld a, c
    add 8
    ld d, a                     ; fin des pieds
    ld a, b
    cp d
    jr c, .recouvre
    sub d                       ; le personnage commence apres la fin des pieds
    inc a
    ld e, 1
    ret
.recouvre
    xor a
    ld e, 0
    ret

