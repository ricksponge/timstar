; ============================================================
;  Cadre commun des mini-jeux (ticket T55)
;  Chantier N (mini-jeux). Un mini-jeu futur n'est plus qu'un fichier : voir « AJOUTER UN MINI-JEU » plus bas.
;
;  CONTRAT (ce dont les tickets de mini-jeux, T56 et le carnet ont besoin)
;    - Entree : la commande de script `minijeu N` (CmdMiniJeu), ou LancerMiniJeu (A = le numero, B = l'etat ou revenir ;
;      retenue 1 = refuse). Rien d'autre ne lance cet ecran. N va de 0 a MJ_NB - 1 (minijeux.inc).
;      Un mini-jeu FERME ne s'ouvre pas : son bit « ouvert » (SVC_MINIJEUX, octets 0 et 1 du champ, un bit par jeu, le bit n
;      de l'octet n/8) est a zero. Un mini-jeu qui n'a pas encore de routine d'arrivee ne s'ouvre pas non plus. Dans les deux cas
;      la commande ne fait rien et le script CONTINUE a la commande suivante. MiniJeuOuvrir (A = N) leve le bit : c'est ce
;      qu'appelleront la cle, la page complete ou l'episode qui ouvrent le jeu (doc v2/02, 9.1). MiniJeuEstOuvert (A = N ;
;      retenue 1 = ouvert) et MiniJeuRecord (A = N ; rend A = le record) servent au carnet.
;    - Sortie : hEtat = l'etat demande (ETAT_SCRIPT pour `minijeu N`, plus de parleur, wScriptAttente = SCA_RIEN : le
;      script reprend a la commande suivante ; ETAT_EXPLORATION pour LancerMiniJeu avec B = ETAT_EXPLORATION). L'ecran
;      d'exploration est recharge (ChargerEcran sur wEcranNum), le heros n'a pas bouge, les personnages sont revenus,
;      la fenetre est eteinte (hBoite = 0, hCarnet = 0), la file video est vide. Le carnet ne s'ouvre pas pendant un
;      mini-jeu : il ne s'ouvre que depuis l'exploration (EtatExploration), et l'etat est ETAT_MINIJEU.
;    - Touche B : quitte, A TOUT MOMENT (pendant le fondu d'entree comme pendant le jeu). Aucune autre touche n'est prise
;      par le cadre : toutes les autres sont au mini-jeu. Aucun compte a rebours, aucun echec : le cadre ne sait pas
;      perdre, il ne fait que garder le meilleur score.
;    - Sauvegarde : le RECORD (4 bits par jeu, 0 a 15 : MJ_RECORD_MAX) est dans le bloc COMMUN (SVC_MINIJEUX, octets 2 a 8) :
;      les quatre personnages partagent le meme. L'octet 2 + N / 2 ; les bits bas pour N pair, les bits hauts pour N impair.
;      Le cadre ne change le record que s'il est battu, et alors il GARDE la partie (SauverPartie) en fermant.
;      Aucun octet de sauvegarde n'est ajoute.
;
;  L'ECRAN (20 x 18 cases, tout en tuiles de la police, banque video 1 ; ecran eteint pendant qu'on le dessine)
;    rangees 0 et 17, colonnes 0 et 19 : le cadre de la boite de dialogue
;    rangee 1 : le titre du mini-jeu (MJ_E_TITRE)       rangees 3 a 13 : la zone du mini-jeu (colonnes 1 a 18)
;    rangee 15 : « Record :  N » (se met a jour tout seul quand il est battu)       rangee 16 : « (B) Quitter »
;  Rien ne passe par la fenetre : ni hBoite ni hCarnet. Le decor est seul a l'ecran (le bit des personnages de LCDC est
;  eteint) tout le temps du mini-jeu. Les tuiles de la zone d'exploration restent en memoire video : un mini-jeu qui charge
;  les siennes les met a la place, puis le cadre force le rechargement de celles de la zone en revenant.
;
;  LES PHASES (wMjPhase) : MJ_SORTIE (fondu), MJ_CHARGE (decor), MJ_ENTREE (fondu), MJ_JEU, MJ_FERME (record garde, fondu),
;  MJ_RECHARGE (exploration revient), MJ_REENTREE (fondu, puis la main). Comme fin_mission.asm et coffre.asm.
;
;  AJOUTER UN MINI-JEU (le futur ticket d'un mini-jeu ne touche que ceci) :
;    1. Un fichier src/<nom>.asm, dans une SECTION "MiniJeux_<nom>", ROMX, BANK[BANQUE_MINIJEUX], avec trois choses :
;         <Nom>Arrivee   ecran ETEINT : dessine le decor dans la zone (MjPoser, MjEcrire, MjEcrireCentre, MjNombrePoser)
;                        et met ses variables a zero (wMjLocal : 16 octets a lui). Modifie tout.
;         <Nom>Tour      appelee a chaque image : lit hTouchesNouvelles (jamais B : il quitte), redessine par la file
;                        (DemanderCase, MjNombreFile ; jamais d'ecriture directe ecran allume) et rend A = le score
;                        de la partie en cours (0 a 15 ; plus est meilleur). Modifie tout.
;         <Nom>Titre     le titre, `db "...", 0`.
;    2. Une ligne dans MiniJeuxTable ci-dessous, a la place de `mj_vide` du numero du jeu : `mj_jeu <Nom>Arrivee, <Nom>Tour, <Nom>Titre`.
;    3. Une ligne INCLUDE de son fichier, a la fin de CE fichier.
;  Son numero est celui de sa place dans la table. Un mini-jeu qui a besoin d'une banque de plus la demande (petit ticket qui modifie T25).
; ============================================================

INCLUDE "minijeux.inc"

SECTION "MiniJeux_variables", WRAM0

wMjActif:     ds 1       ; 1 = un mini-jeu est lance (de LancerMiniJeu a la fin du retour a l'exploration)
wMjPhase:     ds 1       ; MJ_...
wMjAttente:   ds 1       ; images a attendre avant la suite
wMjJeu:       ds 1       ; le numero du mini-jeu lance
wMjRetour:    ds 1       ; l'etat ou le jeu revient a la fin
wMjSortir:    ds 1       ; 1 = B a ete tape : on quitte des que possible
wMjMeilleur:  ds 1       ; le meilleur score connu (le record sauvegarde, ou mieux si la partie l'a battu)
wMjAffiche:   ds 1       ; ce que la rangee « Record » montre a l'ecran
wMjUnites:    ds 1       ; (brouillon de MjNombreFile)
wMjLocal:     ds 16      ; la place du mini-jeu : ses variables (le cadre n'y touche pas)
wMjFin:

SECTION "MiniJeux_banque0", ROM0

EXPORT InitMiniJeux, EtatMiniJeu, CmdMiniJeu
EXPORT wMjActif, wMjPhase, wMjAttente, wMjJeu, wMjRetour, wMjSortir, wMjMeilleur, wMjAffiche, wMjLocal

; InitMiniJeux
;   Entree : aucune (une fois, au demarrage : ecran eteint, interruptions coupees, avant le premier ChargerEcran).
;   Sortie : retour avec ret ; modifie tout. Met a zero les variables du chantier (aucun mini-jeu n'est lance).
InitMiniJeux:
    ld hl, wMjActif
    ld b, wMjFin - wMjActif
    xor a
.octet
    ld [hli], a
    dec b
    jr nz, .octet
    ret

; EtatMiniJeu : l'etat « mini-jeu » (un tour par image). Le corps est dans la banque du chantier.
;   Entree : aucune (appelee une fois par image tant que l'etat est actif, par EtatCourant).
EtatMiniJeu:
    ld a, BANK(MiniJeuTour)
    ld hl, MiniJeuTour
    jp AppelLointain

; Les entrees du cadre : la banque 0 ne garde que 6 octets chacune (entree_lointaine, materiel.inc) ; le corps est en
; banque BANQUE_MINIJEUX. Elles ne changent ni A, B, HL ni la retenue en entrant ; ce que le corps rend est dit ici.
entree_lointaine LancerMiniJeu          ; A = le numero, B = l'etat de retour -> retenue 1 = refuse (ferme, inconnu ou deja lance)
entree_lointaine MiniJeuOuvrir          ; A = le numero : le mini-jeu est ouvert (rien si le numero est hors liste)
entree_lointaine MiniJeuEstOuvert       ; A = le numero -> retenue 1 = ouvert
entree_lointaine MiniJeuRecord          ; A = le numero -> A = le record (0 a 15)

; CmdMiniJeu : commande de script `minijeu N` (db parametre : le numero du mini-jeu).
;   Entree : la banque du script est visible ; le curseur du script est juste apres l'octet de commande.
;   Sortie : retenue 0 = commande suivante (le mini-jeu est ferme : on ne fait rien), retenue 1 = rendre la main : le
;   mini-jeu est lance, le script reprendra a la commande suivante quand il sera fini (hEtat = ETAT_SCRIPT au retour).
;   Doit rester en banque 0 : ScriptOctet lit le parametre dans la banque du script (ressources-partagees.md, piege 2).
CmdMiniJeu:
    call ScriptOctet            ; le parametre (1 octet)
    bit 7, a
    jr z, .lancer
    res 7, a                    ; `minijeu_ouvre N` (script.inc) : la mission qui lance le jeu l'ouvre d'abord (doc v2/02, 9.1 : « un episode »)
    push af
    call MiniJeuOuvrir          ; (rien si N est hors liste : LancerMiniJeu le refuse ensuite)
    pop af
.lancer
    ld b, ETAT_SCRIPT
    call LancerMiniJeu          ; retenue 1 = refuse
    jr c, .refuse
    xor a                       ; SCA_RIEN : comme FmTerminer, rangee des maintenant (le script ne tourne pas pendant le jeu)
    ld [wScriptAttente], a
    ld a, SCRIPT_RIEN
    ld [wScriptParleur], a
    scf                         ; le mini-jeu a pris la main
    ret
.refuse
    and a                       ; retenue 0 : la commande suivante
    ret

; ============================================================
;  Le corps du cadre, dans la banque du chantier
; ============================================================
SECTION "MiniJeux_corps", ROMX, BANK[BANQUE_MINIJEUX]

EXPORT MiniJeuTour, MiniJeuxTable, MjPoser, MjEcrire, MjEcrireCentre, MjNombrePoser, MjNombreFile

; Une ligne de la table pour un mini-jeu qui n'existe pas encore, une pour un mini-jeu ecrit.
MACRO mj_vide
    dw 0, 0, 0
ENDM
MACRO mj_jeu                    ; mj_jeu Arrivee, Tour, Titre
    dw \1, \2, \3
ENDM

; LA TABLE : une ligne par mini-jeu, dans l'ordre de leur numero (0 a MJ_NB - 1). C'est ici qu'un mini-jeu s'ajoute.
; Les numeros 10 a 13 sont les quatre vrais mini-jeux ; le mini-jeu d'essai de T55 n'existe plus (le « Foot » a pris sa place, 13). MJ_NB = 14 est
; le maximum que SVC_MINIJEUX peut garder : un numero 14 ou plus demande un ticket de sauvegarde (un octet de plus). Les places 0 a 9 sont vides.
MiniJeuxTable:
    mj_vide                                         ; 0
    mj_vide                                         ; 1
    mj_vide                                         ; 2
    mj_vide                                         ; 3
    mj_vide                                         ; 4
    mj_vide                                         ; 5
    mj_vide                                         ; 6
    mj_vide                                         ; 7
    mj_vide                                         ; 8
    mj_vide                                         ; 9
MjLigneSac:
    mj_jeu SacArrivee, SacTour, SacTitre            ; 10 : MJ_SAC « Mon sac » (src/mon_sac.asm)
MjLigneRespire:
    mj_jeu RespireArrivee, RespireTour, RespireTitre ; 11 : MJ_RESPIRE « Je respire » (src/respire.asm)
MjLigneKarate:
    mj_jeu KarateArrivee, KarateTour, KarateTitre   ; 12 : MJ_KARATE « Karate » (src/karate.asm)
MjLigneFoot:
    mj_jeu FootArrivee, FootTour, FootTitre         ; 13 : MJ_FOOT « Foot : tir au but » (src/foot.asm)
MiniJeuxTableFin:
ASSERT MiniJeuxTableFin - MiniJeuxTable == MJ_NB * MJ_E_TAILLE, "MiniJeuxTable : une ligne par mini-jeu (MJ_NB)"
ASSERT MjLigneSac - MiniJeuxTable == MJ_SAC * MJ_E_TAILLE, "« Mon sac » est a la place MJ_SAC"
ASSERT MjLigneRespire - MiniJeuxTable == MJ_RESPIRE * MJ_E_TAILLE, "« Je respire » est a la place MJ_RESPIRE"
ASSERT MjLigneKarate - MiniJeuxTable == MJ_KARATE * MJ_E_TAILLE, "« Karate » est a la place MJ_KARATE"
ASSERT MjLigneFoot - MiniJeuxTable == MJ_FOOT * MJ_E_TAILLE, "« Foot » est a la place MJ_FOOT"
ASSERT MJ_NB <= 14, "SVC_MINIJEUX : MJ_NB bits d'ouverture dans 2 octets, MJ_NB records de 4 bits dans 7 octets (14 au plus)"

; ------------------------------------------------------------
; Les outils de la table et de la sauvegarde
; ------------------------------------------------------------

; MjEntree : HL = la ligne de la table du mini-jeu wMjJeu. Modifie AF, DE, HL.
MjEntree:
    ld a, [wMjJeu]
    ld l, a
    ld h, 0
    add hl, hl                  ; 2 n
    ld d, h
    ld e, l
    add hl, hl                  ; 4 n
    add hl, de                  ; 6 n = MJ_E_TAILLE
    ld de, MiniJeuxTable
    add hl, de
    ret

; MjLireChamp : A = MJ_E_xxx -> HL = le mot (adresse) que la ligne du mini-jeu wMjJeu a a cet endroit. Modifie AF, C, DE, HL.
MjLireChamp:
    ld c, a
    call MjEntree
    ld a, c
    add l
    ld l, a
    jr nc, .lire
    inc h
.lire
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ret

; MjAppeler : A = MJ_E_ARRIVEE ou MJ_E_TOUR : appelle la routine du mini-jeu wMjJeu. Rend ce qu'elle rend.
MjAppeler:
    call MjLireChamp
    jp hl

; MjBit : A = un numero de mini-jeu (0 a MJ_NB - 1) -> HL = l'octet d'ouverture, C = le masque de son bit. Modifie AF, BC, HL.
MjBit:
    ld hl, wSauveCommun + SVC_MINIJEUX
    cp 8
    jr c, .octet
    inc hl                      ; le deuxieme octet : les jeux 8 a 15
    sub 8
.octet
    ld b, a
    ld c, 1
    inc b
.masque
    dec b
    ret z
    sla c
    jr .masque

; MiniJeuEstOuvert : A = le numero -> retenue 1 = ouvert. Hors liste : retenue 0. Modifie AF, BC, HL.
MiniJeuEstOuvert_corps:
    cp MJ_NB
    jr nc, .ferme
    call MjBit
    ld a, [hl]
    and c
    ret z                       ; retenue 0 (and l'a remise a zero)
    scf
    ret
.ferme
    and a
    ret

; MiniJeuOuvrir : A = le numero : leve son bit « ouvert ». Hors liste : rien. Modifie AF, BC, HL.
MiniJeuOuvrir_corps:
    cp MJ_NB
    ret nc
    call MjBit
    ld a, [hl]
    or c
    ld [hl], a
    ret

; MjAdresseRecord : A = le numero -> HL = l'octet du record, A inchange (le bit 0 dit : poids faible ou fort). Modifie DE, HL.
MjAdresseRecord:
    push af
    srl a
    ld e, a
    ld d, 0
    ld hl, wSauveCommun + SVC_MINIJEUX + 2
    add hl, de
    pop af
    ret

; MiniJeuRecord : A = le numero -> A = son record (0 a 15). Hors liste : 0. Modifie AF, C, DE, HL.
MiniJeuRecord_corps:
    cp MJ_NB
    jr nc, .zero
    call MjAdresseRecord
    ld c, a
    ld a, [hl]
    bit 0, c
    jr z, .bas
    swap a
.bas
    and $0F
    ret
.zero
    xor a
    ret

; MjEcrireRecord : A = le numero, B = le record (0 a 15) -> range dans le bloc commun. Modifie AF, B, DE, HL.
MjEcrireRecord:
    call MjAdresseRecord
    bit 0, a
    jr nz, .haut
    ld a, [hl]
    and $F0
    or b
    ld [hl], a
    ret
.haut
    ld a, b
    swap a
    ld b, a
    ld a, [hl]
    and $0F
    or b
    ld [hl], a
    ret

; ------------------------------------------------------------
; LancerMiniJeu : A = le numero, B = l'etat ou revenir. Retenue 1 = refuse : le mini-jeu est ferme, n'existe pas encore,
; ou un autre est deja lance ; rien n'a change. Retenue 0 = lance : l'etat passe a ETAT_MINIJEU et EtatMiniJeu fait tout,
; image par image. Modifie tout.
; ------------------------------------------------------------
LancerMiniJeu_corps:
    cp MJ_NB
    jr nc, .refus
    ld c, a
    ld a, [wMjActif]
    and a
    jr nz, .refus               ; un seul mini-jeu a la fois (et on ne touche a rien de ce qui sert a celui-la)
    ld a, c
    ld [wMjJeu], a
    ld a, b
    ld [wMjRetour], a
    ld a, c
    call MiniJeuEstOuvert_corps
    jr nc, .refus               ; ferme
    call MjEntree
    ld a, [hli]
    or [hl]
    jr z, .refus                ; pas de routine d'arrivee : le mini-jeu n'existe pas encore
    call FermerBoite
    ld hl, wPalDecor            ; les palettes d'origine, pour le fondu
    ld de, wPalSauve
    ld bc, 128
    call Copier
    xor a
    ld [wTrNiveau], a
    ld [wMjPhase], a            ; MJ_SORTIE
    ld [wMjAttente], a
    ld [wMjSortir], a
    ldh [hImage], a             ; le heros se tient immobile
    ldh [hAnim], a
    inc a
    ld [wMjActif], a
    ld a, ETAT_MINIJEU
    ldh [hEtat], a
    and a                       ; retenue 0 : lance
    ret
.refus
    scf
    ret

; ------------------------------------------------------------
; MiniJeuTour : un tour par image.
; ------------------------------------------------------------
MiniJeuTour:
    ld a, [wMjActif]
    and a
    ret z                       ; l'etat a ete pose a la main sans lancer de mini-jeu (un essai) : on ne fait rien, comme avant T55
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_B, a
    jr z, .pasB
    ld a, 1
    ld [wMjSortir], a           ; B : on quitte, a tout moment
.pasB
    ld a, [wMjSortir]
    and a
    jr z, .attendre
    ld a, [wMjPhase]
    cp MJ_ENTREE
    jp z, MjVersFerme           ; pendant le fondu d'entree comme pendant le jeu : tout de suite
    cp MJ_JEU
    jp z, MjVersFerme
.attendre
    ld a, [wMjAttente]
    and a
    jr z, .agir
    dec a
    ld [wMjAttente], a
    ret
.agir
    ld a, [wMjPhase]
    cp MJ_SORTIE
    jr z, MjFondreSortie
    cp MJ_CHARGE
    jp z, MjCharger
    cp MJ_ENTREE
    jr z, MjFondreEntree
    cp MJ_JEU
    jp z, MjJouer
    cp MJ_FERME
    jr z, MjFondreSortie
    cp MJ_RECHARGE
    jp z, MjRecharger
    jr MjFondreEntree           ; MJ_REENTREE

; Fondu vers le blanc (wTrNiveau 0 = vraies couleurs, TR_NIVEAUX = blanc) : MJ_SORTIE -> MJ_CHARGE (ou MJ_RECHARGE si B
; a deja ete tape : l'ecran est blanc, il n'y a rien a dessiner), MJ_FERME -> MJ_RECHARGE.
MjFondreSortie:
    ld a, [wTrNiveau]
    cp TR_NIVEAUX
    jr z, .fini
    inc a
    ld [wTrNiveau], a
    call FondrePalettes
    call DemanderPalettes
    ld a, TR_PAUSE
    ld [wMjAttente], a
    ret
.fini
    ld a, [wMjPhase]
    cp MJ_FERME
    ld a, MJ_RECHARGE
    jr z, .pose
    ld a, [wMjSortir]
    and a
    ld a, MJ_CHARGE
    jr z, .pose
    ld a, MJ_RECHARGE
.pose
    ld [wMjPhase], a
    ret

; Fondu depuis le blanc : MJ_ENTREE -> MJ_JEU, MJ_REENTREE -> la main a l'etat de retour.
MjFondreEntree:
    ld a, [wTrNiveau]
    and a
    jr z, .fini
    dec a
    ld [wTrNiveau], a
    call FondrePalettes
    call DemanderPalettes
    ld a, TR_PAUSE
    ld [wMjAttente], a
    ret
.fini
    ld a, [wMjPhase]
    cp MJ_REENTREE
    jr z, MjTerminer
    ld a, MJ_JEU
    ld [wMjPhase], a
    ret

; Fin : la main a l'etat demande. Pour un script, comme FmTerminer : le script reprend a la commande suivante.
MjTerminer:
    xor a
    ld [wMjActif], a
    ld a, [wMjRetour]
    ldh [hEtat], a
    cp ETAT_SCRIPT
    ret nz
    xor a                       ; SCA_RIEN
    ld [wScriptAttente], a
    ld a, SCRIPT_RIEN
    ld [wScriptParleur], a      ; la liste des presents a ete refaite : plus de parleur
    ret

; MJ_JEU : on joue. Le mini-jeu rend le score ; le cadre garde le meilleur et le montre.
MjJouer:
    ld a, MJ_E_TOUR
    call MjAppeler              ; A = le score de la partie en cours
    cp MJ_RECORD_MAX + 1
    jr c, .borne
    ld a, MJ_RECORD_MAX
.borne
    ld b, a
    ld a, [wMjMeilleur]
    cp b
    jr nc, .montrer             ; le meilleur est toujours le meilleur
    ld a, b
    ld [wMjMeilleur], a
.montrer
    ld a, [wMjAffiche]
    ld b, a
    ld a, [wMjMeilleur]
    cp b
    ret z                       ; l'ecran est a jour
    ld b, MJ_COL_RECORD
    ld c, MJ_RANGEE_RECORD
    call MjNombreFile
    ret c                       ; la file a refuse : on recommence a l'image suivante
    ld a, [wMjMeilleur]
    ld [wMjAffiche], a
    ret

; On quitte (B) : le record est garde, puis fondu vers le blanc. Depuis MJ_ENTREE, le fondu repart d'ou il en est.
MjVersFerme:
    call MjGarderRecord
    ld a, [wMjPhase]
    cp MJ_JEU
    jr nz, .phase               ; (le fondu d'entree n'est pas fini : les palettes de wPalSauve sont toujours les bonnes)
    ld hl, wPalDecor            ; le mini-jeu a peut-etre change ses couleurs : on part de celles d'ici
    ld de, wPalSauve
    ld bc, 128
    call Copier
    xor a
    ld [wTrNiveau], a
.phase
    xor a
    ld [wMjAttente], a
    ld a, MJ_FERME
    ld [wMjPhase], a
    ret

; MjGarderRecord : si la partie a battu le record sauvegarde, le range et GARDE la partie (SauverPartie). Modifie tout.
MjGarderRecord:
    ld a, [wMjJeu]
    call MiniJeuRecord_corps
    ld b, a
    ld a, [wMjMeilleur]
    cp b
    ret z
    ret c                       ; (le record sauvegarde est deja plus haut : on ne le baisse jamais)
    ld b, a
    ld a, [wMjJeu]
    call MjEcrireRecord
    jp SauverPartie             ; (entree en banque 0 : elle revient a nous, banque comprise)

; ------------------------------------------------------------
; MJ_CHARGE et MJ_RECHARGE : ecran eteint
; ------------------------------------------------------------
MjCharger:
    call MjEteindre
    ld hl, MjPalettes           ; les couleurs de l'ecran : l'interface partout
    ld de, wPalDecor
    ld bc, 64
    call Copier
    call MjFond                 ; le cadre et les espaces
    ld a, MJ_E_TITRE
    call MjLireChamp
    ld c, MJ_RANGEE_TITRE
    ld e, MJ_ATTR_TEXTE
    call MjEcrireCentre
    ld hl, MjTexteInvite
    ld c, MJ_RANGEE_INVITE
    ld e, MJ_ATTR_INVITE
    call MjEcrireCentre
    ld hl, MjTexteRecord
    ld b, MJ_COL_RECORD - 9
    ld c, MJ_RANGEE_RECORD
    ld e, MJ_ATTR_TEXTE
    call MjEcrire
    ld a, [wMjJeu]
    call MiniJeuRecord_corps    ; le record garde
    ld [wMjMeilleur], a
    ld [wMjAffiche], a
    ld b, MJ_COL_RECORD
    ld c, MJ_RANGEE_RECORD
    call MjNombrePoser
    ld a, MJ_E_ARRIVEE
    call MjAppeler              ; le decor du mini-jeu
    ld hl, wPalDecor            ; les couleurs d'arrivee du fondu (le mini-jeu a pu changer les siennes)...
    ld de, wPalSauve
    ld bc, 128
    call Copier
    ld a, TR_NIVEAUX
    ld [wTrNiveau], a
    call FondrePalettes         ; ... et on repart de tout blanc
    call EnvoyerPalettes
    xor a
    ldh [rIF], a
    ld a, %10010001             ; decor seul : les personnages ne s'affichent pas
    ldh [rLCDC], a
    ei
    ld a, MJ_ENTREE
    ld [wMjPhase], a
    ld a, TR_PAUSE
    ld [wMjAttente], a
    ret

MjRecharger:
    call MjEteindre
    ld a, $FF
    ld [wZoneTuiles], a         ; un mini-jeu a pu prendre la place des tuiles : le moteur rechargera celles de la zone
    ld a, [wEcranNum]
    call ChargerEcran
    call AfficherEcranEteint
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    ld a, TR_NIVEAUX
    ld [wTrNiveau], a
    call FondrePalettes
    call EnvoyerPalettes
    call PreparerPersonnages    ; le heros et les habitants reviennent
    call hCopieOAM              ; ecran eteint : copie directe permise
    xor a
    ldh [rIF], a
    ld a, %10010011             ; decor et personnages
    ldh [rLCDC], a
    ei
    ld a, MJ_REENTREE
    ld [wMjPhase], a
    ld a, TR_PAUSE
    ld [wMjAttente], a
    ret

; MjEteindre : eteint l'ecran proprement (pendant la fin d'image), file et palettes remises a zero.
MjEteindre:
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
; Dessiner : ecran ETEINT (MjPoser, MjEcrire, MjEcrireCentre, MjNombrePoser) ou allume, par la file (MjNombreFile)
; ------------------------------------------------------------

; MjPoser : ecrit une case. B = colonne, C = rangee, D = tuile (banque video 1), E = attribut. ECRAN ETEINT seulement.
; Rend BC, DE, HL intacts. Modifie AF.
MjPoser:
    push hl
    ld l, c
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl                  ; 32 x rangee
    ld a, l
    add b                       ; (les 5 bits bas de l sont a zero : pas de retenue)
    ld l, a
    ld a, h
    add HIGH(CARTE_FOND)
    ld h, a
    xor a
    ldh [rVBK], a
    ld [hl], d                  ; la tuile (banque 0 de la carte)
    inc a
    ldh [rVBK], a
    ld [hl], e                  ; l'attribut (banque 1 de la carte)
    xor a
    ldh [rVBK], a
    pop hl
    ret

; MjEcrire : HL = texte (octets de la police) fini par 0 ou TXT_LIGNE, B = colonne, C = rangee, E = attribut. ECRAN ETEINT.
; Rend HL derriere la fin. Modifie AF, B, D, HL.
MjEcrire:
.lettre
    ld a, [hli]
    and a
    ret z
    cp TXT_LIGNE
    ret z
    ld d, a
    call MjPoser
    inc b
    jr .lettre

; MjEcrireCentre : comme MjEcrire, mais la ligne est centree sur les 20 colonnes (la colonne B est calculee). ECRAN ETEINT.
MjEcrireCentre:
    push hl
    ld b, 0
.compte
    ld a, [hli]
    and a
    jr z, .fini
    cp TXT_LIGNE
    jr z, .fini
    inc b
    jr .compte
.fini
    ld a, 20
    sub b
    jr nc, .centre
    xor a                       ; un texte de plus de 20 lettres commence au bord (il ne doit jamais deborder avant la rangee)
.centre
    srl a
    ld b, a
    pop hl
    jr MjEcrire

; MjDizaineUnite : A = un nombre de 0 a 99 -> D = les dizaines, A = les unites. Modifie AF, D.
MjDizaineUnite:
    ld d, 0
.dizaine
    cp 10
    ret c
    sub 10
    inc d
    jr .dizaine

; MjNombrePoser : A = un nombre (0 a 99), B = colonne, C = rangee : deux cases (la dizaine reste vide si elle est a zero).
; ECRAN ETEINT. Rend BC. Modifie AF, DE, HL.
MjNombrePoser:
    call MjDizaineUnite
    ld [wMjUnites], a
    ld a, d
    and a
    ld d, TUILE_ESPACE
    jr z, .dizaine
    add MJ_CHIFFRE0
    ld d, a
.dizaine
    ld e, MJ_ATTR_TEXTE
    call MjPoser
    inc b
    ld a, [wMjUnites]
    add MJ_CHIFFRE0
    ld d, a
    call MjPoser
    dec b
    ret

; MjNombreFile : comme MjNombrePoser, mais ECRAN ALLUME : les deux cases passent par la file (DemanderCase).
; Retenue 1 = la file a refuse : rien n'est sur, on recommence a l'image suivante. Rend BC. Modifie AF, DE, HL.
MjNombreFile:
    call MjDizaineUnite
    ld [wMjUnites], a
    ld a, d
    and a
    ld d, TUILE_ESPACE
    jr z, .dizaine
    add MJ_CHIFFRE0
    ld d, a
.dizaine
    ld e, MJ_ATTR_TEXTE
    call DemanderCase
    ret c
    inc b
    ld a, [wMjUnites]
    add MJ_CHIFFRE0
    ld d, a
    call DemanderCase
    dec b                       ; (ne change pas la retenue)
    ret

; MjFond : les 360 cases : le cadre tout autour, des espaces dedans (palette de l'interface). ECRAN ETEINT.
MjFond:
    ld c, 0
.rangee
    ld b, 0
.colonne
    call MjTuileCadre
    ld e, MJ_ATTR_TEXTE
    call MjPoser
    inc b
    ld a, b
    cp 20
    jr c, .colonne
    inc c
    ld a, c
    cp 18
    jr c, .rangee
    ret

; MjTuileCadre : B = colonne, C = rangee -> D = la tuile (coin, bord ou espace). Modifie AF, HL.
MjTuileCadre:
    ld hl, MjRangees
    ld a, c
    and a
    jr z, .modele               ; rangee 0 : le haut
    ld hl, MjRangees + 3
    cp 17
    jr nz, .modele
    ld hl, MjRangees + 6        ; rangee 17 : le bas
.modele
    ld a, b
    and a
    jr z, .tuile                ; colonne 0 : le bord gauche
    inc hl
    cp 19
    jr nz, .tuile
    inc hl                      ; colonne 19 : le bord droit
.tuile
    ld d, [hl]
    ret

MjRangees:
    db TUILE_CADRE_HG, TUILE_CADRE_H, TUILE_CADRE_HD
    db TUILE_CADRE_G,  TUILE_ESPACE,  TUILE_CADRE_D
    db TUILE_CADRE_BG, TUILE_CADRE_B, TUILE_CADRE_BD

; ------------------------------------------------------------
; Les textes et les couleurs du cadre
; ------------------------------------------------------------
MjTexteInvite: db "<BOUTON_B> Quitter", 0
MjTexteRecord: db "Record :", 0      ; (MJ_COL_RECORD - 9 : le nombre commence 9 colonnes plus loin)

; les 8 palettes de l'ecran : l'interface partout (blanc, bleu clair, marine, noir : la palette 7 de donnees/palettes.txt).
; Un mini-jeu qui veut d'autres couleurs les change dans sa routine d'arrivee, dans wPalDecor.
MACRO MJ_RGB
    dw (\3 << 10) | (\2 << 5) | \1
ENDM
MjPalettes:
    REPT 8
        MJ_RGB 31, 31, 31
        MJ_RGB 13, 22, 29
        MJ_RGB 4, 6, 13
        MJ_RGB 2, 2, 2
    ENDR
MjPalettesFin:
ASSERT MjPalettesFin - MjPalettes == 64

; MjChargerTuiles : ecran ETEINT. Copie BC octets de tuiles 2bpp depuis HL dans VRAM banque 0 ($8000).
MjChargerTuiles:
    xor a
    ldh [rVBK], a
    ld de, $8000
    jp Copier

INCLUDE "minijeux_art.inc"

; Les mini-jeux sont inclus ici, apres tout ce qu'ils utilisent.
INCLUDE "respire.asm"           ; C2 : le mini-jeu « Je respire »
INCLUDE "karate.asm"            ; le mini-jeu « Karate »
INCLUDE "foot.asm"              ; le mini-jeu « Foot : tir au but »
INCLUDE "mon_sac.asm"           ; C1 : le mini-jeu « Mon sac »
