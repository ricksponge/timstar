; ============================================================
;  Coffres : tirage, scene d'ouverture, les trois sortes (tickets T44 a T46)
;  Chantier I (coffres). T45 remplit la scene d'ouverture ; T44 (tirage) et T46 (les trois sortes) viendront.
;
;  CONTRAT DE LA SCENE (ce dont T44 et T46 ont besoin)
;    - Entree : LancerCoffre (banque 0), A = le NUMERO DE L'OBJET a montrer (son rang dans
;      donnees/collection/objets.txt, celui des constantes OBJET_xxx), ou COFFRE_JETON ($FF) quand la pioche
;      est vide et que le coffre donne un jeton. LancerCoffre range ce numero dans wCoffreObjet.
;      T44 tire l'objet, T46 appelle LancerCoffre. Rien d'autre ne lance cet ecran.
;      Avant d'appeler, on peut poser :
;        wCoffreSorte  COFFRE_BOIS (mission), COFFRE_DORE (episode) ou COFFRE_BLEU (cache) : la couleur du
;                      coffre, rien d'autre. LancerCoffre ne la change pas (InitCoffre la met a COFFRE_BOIS).
;      Apres l'appel, on peut poser :
;        wCoffreRetour l'etat ou le jeu revient quand la scene est finie (LancerCoffre met ETAT_EXPLORATION).
;                      L'ecran RECHARGE est toujours celui de l'exploration (wEcranNum) : un retour vers
;                      ETAT_FIN_MISSION demande a T46 de redessiner l'ecran de fin lui-meme.
;    - Sortie : hEtat = wCoffreRetour, l'ecran d'exploration recharge, le heros n'a pas bouge, la partie
;      est gardee (SauverPartie) juste avant le fondu de sortie.
;    - Touche A : une premiere fois pour OUVRIR le coffre (c'est le joueur qui ouvre), une seconde fois
;      pour fermer la scene. Aucune autre touche. Une garde courte ignore le A tape trop tot.
;    - Option « eclairs » : wCoffreEclairs (1 = oui, 0 = non) enleve l'eclat de lumiere (le couvercle change
;      d'image, sans flash de palettes). PROVISOIRE T27/T40 : cet octet viendra du bit COFFRE_OPT_ECLAIRS
;      de SVC_OPTIONS (sauvegarde.inc) quand la sauvegarde a quatre personnages sera en service.
;
;  L'ECRAN (20 x 18 cases, ecran eteint pendant qu'on le dessine ; modele : src/fin_mission.asm)
;    rangees 0 et 17 : le cadre de la boite, tout autour      rangee 1  : « Coffre surprise »
;    rangees 2 a 11  : la scene (colonnes 7 a 12) : le coffre, l'objet qui monte, son cadre
;    rangee 12 : la famille de l'objet (« Autocollant »)      rangee 13 : son nom (« Le lavoir »)
;    rangees 14 et 15 : « Nouveau ! » et « Rangé au carnet »  rangee 16 : l'invite, qui clignote
;  Les tuiles du coffre sont la zone « coffre » (donnees/tuiles/coffre.png) : la scene les copie en memoire
;  video, ecran eteint, a la place des tuiles de la zone d'exploration, et remet wZoneTuiles a $FF pour que
;  le moteur recharge la vraie zone en revenant. Les textes sont des tuiles de la police (banque video 1).
;  Rien ne passe par la fenetre : ni hBoite ni hCarnet (voir ressources-partagees.md, section 3).
;  Ecran allume : aucune ecriture directe en memoire video. Tout passe par la file (DemanderCase) : la scene
;  tient une image voulue (wCoffreCible) et une image affichee (wCoffreEcran), et n'envoie que ce qui change.
;
;  LES PHASES (wCoffrePhase), dans cet ordre
;    COF_DEPART    on garde les palettes, on lit l'objet (famille, nom, rarete)
;    COF_SORTIE    fondu vers le blanc de l'ecran d'exploration
;    COF_CHARGE    ecran eteint : tuiles du coffre, cadre, en-tete, invite « (A) Ouvrir »
;    COF_ENTREE    fondu depuis le blanc
;    COF_ARRIVEE   le coffre arrive au centre (il descend d'une case)
;    COF_ATTENDRE  on attend A : c'est le joueur qui ouvre (l'invite clignote)
;    COF_LEVE      le couvercle se leve en 3 images
;    COF_ECLAT     l'eclat de lumiere, par les palettes (sauf si les eclairs sont refuses)
;    COF_MONTE     l'objet monte hors du coffre, jusque dans son cadre
;    COF_DIRE      la famille, le nom, puis « Nouveau ! » et « Rangé au carnet »
;    COF_FIN       l'invite devient « (A) Continuer » et clignote : on attend A
;    COF_GARDER    la partie est gardee
;    COF_FERME     fondu vers le blanc
;    COF_RECHARGE  ecran eteint : l'ecran d'exploration revient
;    COF_REENTREE  fondu depuis le blanc, puis la main a l'etat wCoffreRetour
; ============================================================

; Les constantes et les donnees dont la scene a besoin et que main.asm inclut plus loin (les deux fichiers
; sont proteges : on peut les inclure plusieurs fois). zone_coffre.inc apporte les tuiles du coffre
; (donnees/tuiles/coffre.png) et sa table de blocs ; collection.inc les constantes des objets (T47).
INCLUDE "collection.inc"
INCLUDE "zone_coffre.inc"

DEF COF_DEPART   EQU 0
DEF COF_SORTIE   EQU 1
DEF COF_CHARGE   EQU 2
DEF COF_ENTREE   EQU 3
DEF COF_ARRIVEE  EQU 4
DEF COF_ATTENDRE EQU 5
DEF COF_LEVE     EQU 6
DEF COF_ECLAT    EQU 7
DEF COF_MONTE    EQU 8
DEF COF_DIRE     EQU 9
DEF COF_FIN      EQU 10
DEF COF_GARDER   EQU 11
DEF COF_FERME    EQU 12
DEF COF_RECHARGE EQU 13
DEF COF_REENTREE EQU 14

; le numero range dans wCoffreObjet quand le coffre ne contient pas d'objet (pioche vide : doc v2/02, 6.4)
DEF COFFRE_JETON EQU $FF
; les trois sortes de coffre (doc v2/02, 6.1) : la sorte ne change que les couleurs du coffre. T46 les branche.
DEF COFFRE_BOIS EQU 0       ; coffre de mission
DEF COFFRE_DORE EQU 1       ; coffre d'episode
DEF COFFRE_BLEU EQU 2       ; coffre cache
DEF COFFRE_SORTES EQU 3
; PROVISOIRE T27/T40 : le bit de l'option « eclairs » dans l'octet SVC_OPTIONS de la sauvegarde a quatre
; personnages (sauvegarde.inc : « options (vitesse du texte, eclairs, son) », T40, T45, T56). Les autres bits
; de cet octet sont a T40 (vitesse du texte) et T56 (son) : ce ticket n'en prend qu'un.
DEF COFFRE_OPT_ECLAIRS EQU 2

; le rythme, en images (60 par seconde). La scene entiere tient sous 10 secondes (doc v2/02, 6.2).
DEF COF_DELAI_ARRIVEE EQU 10    ; entre les deux pas de l'arrivee du coffre
DEF COF_DELAI_LEVE    EQU 9     ; entre deux images du couvercle
DEF COF_DELAI_ECLAT   EQU 8     ; duree de l'eclat
DEF COF_DELAI_MONTE   EQU 10    ; entre deux pas de l'objet qui monte
DEF COF_DELAI_DIRE    EQU 16    ; entre deux lignes de texte
DEF COF_GARDE         EQU 12    ; images pendant lesquelles A est ignore
DEF COF_CLIGNOTE      EQU 24    ; images entre deux changements de l'invite

; la scene : une grille de cases, colonnes COF_COL0 a COF_COL0 + COF_COLS - 1
DEF COF_COL0   EQU 7
DEF COF_LIG0   EQU 2
DEF COF_COLS   EQU 6
DEF COF_LIGS   EQU 10
DEF COF_CASES  EQU COF_COLS * COF_LIGS
DEF COF_PAR_IMAGE EQU 24        ; cases envoyees au plus a chaque image (la file en vide 32)

; les rangees de texte
DEF COF_RANGEE_ENTETE  EQU 1
DEF COF_RANGEE_FAMILLE EQU 12
DEF COF_RANGEE_NOM     EQU 13
DEF COF_RANGEE_NEUF    EQU 14   ; et 15 : « Nouveau ! » puis « Rangé au carnet »
DEF COF_RANGEE_INVITE  EQU 16

; le coffre dans la grille : 6 x 6 cases, posees a la ligne COF_HAUT_ARRIVEE puis COF_HAUT (il descend d'une case)
DEF COF_HAUT_ARRIVEE EQU 3
DEF COF_HAUT         EQU 4
DEF COF_PLAN_LIGS    EQU 6
; les etats du coffre (numero de plan, voir CoffrePlans)
DEF COF_ETAT_FERME      EQU 0
DEF COF_ETAT_ENTROUVERT EQU 1
DEF COF_ETAT_OUVERT     EQU 2
DEF COF_ETATS_NB        EQU 3
; l'objet : trois places, de l'interieur du coffre jusqu'a son cadre (ligne dans la grille, colonne 2)
DEF COF_OBJET_COL EQU 2
; les cases qui ne sont pas de la zone « coffre » : COF_VIDE et les morceaux du cadre de la police
DEF COF_VIDE     EQU $F0
DEF COF_CADRE_HG EQU $F1
DEF COF_CADRE_H  EQU $F2
DEF COF_CADRE_HD EQU $F3
DEF COF_CADRE_G  EQU $F4
DEF COF_CADRE_D  EQU $F5
DEF COF_CADRE_BG EQU $F6
DEF COF_CADRE_B  EQU $F7
DEF COF_CADRE_BD EQU $F8

; les palettes de decor de cet ecran (le jeu les refait toutes en revenant a l'exploration)
DEF COF_PAL_OBJET     EQU 3     ; l'objet : la palette de sa rarete (la zone « coffre » le dessine en palette 3)
DEF COF_PAL_COFFRE    EQU 4     ; le coffre : la palette de sa sorte (la zone le dessine en palette 4)
DEF COF_PAL_INVITE    EQU 6     ; l'invite, qui clignote
DEF COF_PAL_TEXTE     EQU 7     ; l'interface : cadre, en-tete, textes
DEF COF_ATTR_TEXTE    EQU %00001000 | COF_PAL_TEXTE    ; bit 3 : tuile de la banque video 1 (la police)
DEF COF_ATTR_INVITE   EQU %00001000 | COF_PAL_INVITE

SECTION "Coffre_variables", WRAM0

wCoffrePhase:    ds 1    ; COF_...
wCoffreAttente:  ds 1    ; images a attendre avant la suite
wCoffreObjet:    ds 1    ; LE NUMERO DE L'OBJET MONTRE (T44 le tire, T46 le passe a LancerCoffre), ou COFFRE_JETON
wCoffreSorte:    ds 1    ; COFFRE_BOIS, _DORE ou _BLEU (T46)
wCoffreRetour:   ds 1    ; l'etat ou l'on revient a la fin
wCoffreEclairs:  ds 1    ; 1 = eclat de lumiere, 0 = option « eclairs : non »
wCoffreRarete:   ds 1    ; COLL_RARE_... de l'objet montre
wCoffreFamille:  ds 1    ; numero de famille de l'objet
wCoffreEtat:     ds 1    ; COF_FERME, COF_ENTROUVERT, COF_OUVERT
wCoffreHaut:     ds 1    ; ligne de la grille ou commence le coffre
wCoffrePlace:    ds 1    ; place de l'objet : 0 = pas encore sorti, 1 a 3
wCoffreCadre:    ds 1    ; 1 = le cadre de l'objet est montre
wCoffreEtape:    ds 1    ; pas en cours dans la phase (couvercle, objet, lignes de texte)
wCoffreCase:     ds 1    ; ou en est l'envoi des cases a la file (COF_CASES = fini)
wCoffreClignote: ds 1
wCoffreVisible:  ds 1    ; 1 = l'invite est visible
wCoffreGardeA:   ds 1    ; images pendant lesquelles A est ignore
wCoffreColonne:  ds 1    ; colonne ou commence une rangee de texte centree
wCoffreNom:      ds 20   ; le nom de l'objet, octets de la police, fini par TXT_FIN
wCoffreType:     ds 20   ; le nom de sa famille, de meme
wCoffreTampon:   ds 32   ; de quoi lire un enregistrement ou un texte en banque lointaine
wCoffreCible:    ds COF_CASES   ; l'image voulue de la scene (un numero de bloc par case)
wCoffreEcran:    ds COF_CASES   ; ce qui est reellement a l'ecran

SECTION "Coffre_banque0", ROM0

EXPORT InitCoffre, EtatCoffre, CoffreFinMission, CoffreEpisode, CoffreOuvrir, CmdCoffre, LancerCoffre
EXPORT wCoffrePhase, wCoffreAttente, wCoffreObjet, wCoffreSorte, wCoffreRetour, wCoffreEclairs
EXPORT wCoffreRarete, wCoffreEtat, wCoffrePlace, wCoffreEtape, wCoffreCase, wCoffreGardeA

; InitCoffre
;   Entree : aucune (une fois, au demarrage : ecran eteint, interruptions coupees, avant le premier ChargerEcran).
;   Sortie : retour avec ret ; modifie tout. Met a zero les variables du chantier.
;   PROVISOIRE T44 : le hasard (hasard.asm) sera mis a zero ici aussi.
InitCoffre:
    xor a
    ld [wCoffrePhase], a
    ld [wCoffreAttente], a
    ld [wCoffreSorte], a        ; COFFRE_BOIS
    ld [wCoffreEtat], a
    ld [wCoffrePlace], a
    ld [wCoffreCadre], a
    ld [wCoffreEtape], a
    ld a, COF_CASES
    ld [wCoffreCase], a
    ld a, COFFRE_JETON
    ld [wCoffreObjet], a
    ld a, ETAT_EXPLORATION
    ld [wCoffreRetour], a
    ld a, 1                     ; les eclairs sont permis tant que l'option n'existe pas (T40)
    ld [wCoffreEclairs], a
    ret

; LancerCoffre : A = le numero de l'objet a montrer (COFFRE_JETON = un jeton). Lance la scene : l'etat passe
; a ETAT_COFFRE et EtatCoffre fait tout, image par image. Modifie tout.
LancerCoffre:
    ld [wCoffreObjet], a
    call FermerBoite
    xor a                       ; COF_DEPART
    ld [wCoffrePhase], a
    ld [wCoffreAttente], a
    ldh [hImage], a             ; le heros se tient immobile
    ldh [hAnim], a
    ld a, ETAT_EXPLORATION
    ld [wCoffreRetour], a
    ld a, ETAT_COFFRE
    ldh [hEtat], a
    ret

; EtatCoffre : l'etat « coffre » (un tour par image). Le corps est dans la banque du chantier.
EtatCoffre:
    ld a, BANK(CoffreTour)
    ld hl, CoffreTour
    jp AppelLointain

; ------------------------------------------------------------
; T46 : brancher les trois sortes de coffres. Une seule routine ouvre un coffre : CoffreOuvrir.
;   mission (bois) : CoffreFinMission, appelee par FmFermer apres le bilan.
;   episode (dore) : CoffreEpisode, a appeler par l'ecran de fin d'episode (T36). Le ticket T36 la branche.
;   cache   (bleu) : CmdCoffre, la commande de script `coffre N`.
; ------------------------------------------------------------

; CoffreOuvrir : tire l'objet et lance la scene.
;   Entree : B = TIRAGE_RARE_GARANTI (coffre d'episode) ou 0 ; C = la sorte (COFFRE_BOIS, _DORE, _BLEU) ;
;            D = l'etat ou revenir (wCoffreRetour) ; E = 1 si le niveau 3 donne le bonus du rare, sinon 0.
;   Sortie : la scene est lancee (hEtat = ETAT_COFFRE). Modifie tout.
;   L'avance du compteur du rare : 2 pour l'eleve et pour Rouxy (decision 8), 2 si E = 1 (niveau 3), sinon 1.
;   HasardMelanger : le joueur vient d'appuyer sur A, c'est de la que vient l'imprevu du tirage.
CoffreOuvrir:
    push bc
    push de
    call HasardMelanger
    pop de
    pop bc
    ld a, 1                     ; l'avance du compteur du rare
    bit 0, e
    jr z, .perso
    inc a                       ; niveau 3 : le rare arrive deux fois plus vite
.perso
    ld e, a                     ; E = l'avance (1 ou 2) ; le personnage peut encore la monter a 2
    ld a, [wHerosJoue]
    cp HEROS_ELEVE
    jr z, .deux
    cp HEROS_ROUXY
    jr nz, .tirer
.deux
    ld e, 2
.tirer
    push bc
    push de
    ld a, e
    call CollTirage             ; A = TIRAGE_OBJET ou TIRAGE_JETON ; B (demande) est deja la
    pop de
    pop bc
    cp TIRAGE_JETON
    ld a, COFFRE_JETON
    jr z, .lancer
    ld a, [wCollDernier]        ; le numero de l'objet tire
.lancer
    push af
    ld a, c
    ld [wCoffreSorte], a        ; la couleur du coffre (LancerCoffre ne la change pas)
    pop af
    push de
    call LancerCoffre           ; pose wCoffreObjet et remet wCoffreRetour a ETAT_EXPLORATION
    pop de
    ld a, d
    ld [wCoffreRetour], a
    ret

; CoffreFinMission
;   Entree : appelee UNE fois par FmFermer (fin_mission.asm) quand le joueur a appuye sur A sur le bilan ; wFmMission = la mission qui vient de finir.
;   Sortie : retenue 1 = le coffre a pris la main (hEtat = ETAT_COFFRE) : FmFermer ne ferme rien, la scene recharge
;   elle-meme l'ecran d'exploration et rend la main au script, comme FmTerminer (ETAT_SCRIPT, plus d'attente ni
;   de parleur : voir plus bas). On ne repasse donc PAS par l'ecran de fin. Modifie tout.
;   Le bonus du niveau 3 compte pour le gendarme et l'educatrice (wMissionNiveau) ; l'eleve et Rouxy avancent toujours de 2.
;   T37 : une mission REJOUEE ne donne qu'un jeton : RejouerFinMission (rejouer.asm) le fait avant le tirage.
CoffreFinMission:
    xor a                       ; SCA_RIEN : comme FmTerminer, rangee des maintenant (le script ne tourne pas pendant la scene)
    ld [wScriptAttente], a
    ld a, SCRIPT_RIEN
    ld [wScriptParleur], a
    call RejouerFinMission      ; T37 : une mission REJOUEE ne donne qu'un jeton (rejouer.asm) ; retenue 1 = c'est fait
    ret c
    ld a, [wMissionNiveau]
    cp 3
    ld e, 0
    jr c, .appel
    inc e                       ; niveau 3
.appel
    ld b, 0
    ld c, COFFRE_BOIS
    ld d, ETAT_SCRIPT
    call CoffreOuvrir
    scf                         ; le coffre a pris la main
    ret

; CoffreEpisode : le coffre doree de fin d'episode : un objet rare garanti.
;   Entree : A = l'etat ou revenir quand la scene est finie (la scene recharge l'ecran d'EXPLORATION : si l'ecran
;   de fin d'episode doit revenir, c'est a lui de se redessiner). Aucun bonus d'appreciation.
;   Sortie : hEtat = ETAT_COFFRE. Modifie tout.
;   PROVISOIRE T36 : personne ne l'appelle encore ; l'ecran de fin d'episode (T36) doit le faire, apres le badge
;   (le badge n'est pas un objet du tirage : CollMarquer avec son numero).
CoffreEpisode:
    ld d, a
    ld b, TIRAGE_RARE_GARANTI
    ld c, COFFRE_DORE
    ld e, 0
    jp CoffreOuvrir

; CmdCoffre : commande de script `coffre N` (db parametre) : le coffre cache numero N (0 a PLAGE_COFFRES_NB - 1).
;   Entree : la banque du script est visible ; le curseur du script est juste apres l'octet de commande.
;   Sortie : retenue 0 = commande suivante, retenue 1 = rendre la main jusqu'a l'image suivante (voir script.asm).
;   Un coffre cache s'ouvre UNE fois pour les quatre : son drapeau (PLAGE_COFFRES_DEBUT + N) est dans wDrapeaux,
;   commun aux quatre personnages ; une fois leve, la commande ne fait plus rien. Un numero hors plage ne fait rien.
;   Il donne un objet tire dans la pioche du personnage qui l'ouvre (avance du rare : 1).
;   PROVISOIRE : le doc dit « un objet commun fixe a l'avance » ; il n'y a encore aucun objet commun (T44 l'a mesure),
;   donc l'objet est tire. A reprendre quand les objets communs existent.
CmdCoffre:
    call ScriptOctet            ; le parametre (1 octet) : on le lit pour que le script reste aligne
    cp PLAGE_COFFRES_NB
    jr nc, .rien
    add PLAGE_COFFRES_DEBUT
    push af
    call TesterDrapeau          ; (modifie BC : le numero reste sur la pile)
    jr nz, .pris                ; deja ouvert (par un autre personnage ou une autre fois)
    pop af
    call PoserDrapeau
    xor a
    ld [wScriptAttente], a      ; SCA_RIEN
    ld a, SCRIPT_RIEN
    ld [wScriptParleur], a
    ld b, 0
    ld c, COFFRE_BLEU
    ld d, ETAT_SCRIPT
    ld e, 0
    call CoffreOuvrir
    scf
    ret
.pris
    pop af
.rien
    and a                       ; retenue 0
    ret

; ============================================================
;  Le corps de la scene, dans la banque du chantier
; ============================================================
SECTION "Coffre_scene", ROMX, BANK[BANQUE_COFFRES]

; (les tests lisent ces tables dans la cartouche, par le fichier des symboles)
EXPORT CoffreTour, CoffrePalettes, CoffrePalettesSorte, CoffrePalettesRarete, CoffrePaletteEclat

; ------------------------------------------------------------
; CoffreTour : un tour par image.
; ------------------------------------------------------------
CoffreTour:
    call CoffreEnvoyer          ; ce qui reste a dessiner part en premier
    ret c                       ; il en reste : la suite attend l'image prochaine
    ld a, [wCoffreAttente]
    and a
    jr z, .agir
    dec a
    ld [wCoffreAttente], a
    ret
.agir
    ld a, [wCoffrePhase]
    cp COF_DEPART
    jp z, CofDepart
    cp COF_SORTIE
    jp z, CofFondreSortie
    cp COF_CHARGE
    jp z, CofCharger
    cp COF_ENTREE
    jp z, CofFondreEntree
    cp COF_ARRIVEE
    jp z, CofArrivee
    cp COF_ATTENDRE
    jp z, CofAttendre
    cp COF_LEVE
    jp z, CofLever
    cp COF_ECLAT
    jp z, CofEclat
    cp COF_MONTE
    jp z, CofMonter
    cp COF_DIRE
    jp z, CofDire
    cp COF_FIN
    jp z, CofFin
    cp COF_GARDER
    jp z, CofGarder
    cp COF_FERME
    jp z, CofFondreSortie
    cp COF_RECHARGE
    jp z, CofRecharger
    jp CofFondreEntree          ; COF_REENTREE

; passe a la phase suivante, avec A images d'attente
CofSuite:
    ld [wCoffreAttente], a
    ld a, [wCoffrePhase]
    inc a
    ld [wCoffrePhase], a
    ret

; ------------------------------------------------------------
; COF_DEPART : on garde les palettes pour le fondu, on lit l'objet.
; ------------------------------------------------------------
CofDepart:
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    xor a                       ; (COF_DEPART remet la scene a zero : lancer la scene, c'est donc
    ld [wTrNiveau], a           ;  poser wCoffreObjet, wCoffrePhase = COF_DEPART et hEtat = ETAT_COFFRE)
    ld [wCoffreEtat], a
    ld [wCoffreEtape], a
    ld [wCoffrePlace], a
    ld [wCoffreCadre], a
    ld a, COF_CASES
    ld [wCoffreCase], a         ; rien a envoyer tant que l'ecran n'est pas dessine
    call CofLireObjet
    xor a
    jr CofSuite

; ------------------------------------------------------------
; Les fondus : comme transition.asm et fin_mission.asm (wTrNiveau 0 = vraies couleurs, TR_NIVEAUX = blanc).
; ------------------------------------------------------------
CofFondreSortie:
    ld a, [wTrNiveau]
    cp TR_NIVEAUX
    jr z, .fini
    inc a
    ld [wTrNiveau], a
    call FondrePalettes
    call DemanderPalettes
    ld a, TR_PAUSE
    ld [wCoffreAttente], a
    ret
.fini
    xor a
    jr CofSuite

CofFondreEntree:
    ld a, [wTrNiveau]
    and a
    jr z, .fini
    dec a
    ld [wTrNiveau], a
    call FondrePalettes
    call DemanderPalettes
    ld a, TR_PAUSE
    ld [wCoffreAttente], a
    ret
.fini
    ld a, [wCoffrePhase]
    cp COF_REENTREE
    jr z, CofTerminer
    xor a
    jr CofSuite

; Fin de la scene : la main a l'etat demande (ETAT_EXPLORATION par defaut).
CofTerminer:
    ld a, [wCoffreRetour]
    ldh [hEtat], a
    ret

; ------------------------------------------------------------
; COF_CHARGE : ecran eteint, on dessine la scene ; COF_RECHARGE : ecran eteint, l'exploration revient.
; ------------------------------------------------------------
CofCharger:
    call CofEteindre
    ld hl, CoffrePalettes       ; les couleurs de la scene (8 palettes de decor)
    ld de, wPalDecor
    ld bc, 64
    call Copier
    call CofCouleursCoffre      ; la sorte de coffre et la rarete de l'objet donnent leurs palettes
    call CofCouleursObjet
    call CofTuiles              ; les tuiles de la zone « coffre » en memoire video
    call CofFond                ; le cadre et les espaces
    call CofTextesFixes         ; l'en-tete et l'invite « (A) Ouvrir »
    call CofVider               ; la grille de la scene : tout vide, des deux cotes
    call CofAllumer
    ld a, TR_PAUSE
    jp CofSuite

CofRecharger:
    call CofEteindre
    ld a, $FF
    ld [wZoneTuiles], a         ; nos tuiles ont pris la place : le moteur rechargera celles de la zone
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
    call PreparerPersonnages
    call hCopieOAM              ; ecran eteint : copie directe permise
    xor a
    ldh [rIF], a
    ld a, %10010011             ; decor et personnages
    ldh [rLCDC], a
    ei
    ld a, TR_PAUSE
    jp CofSuite

; Eteindre l'ecran proprement (fin d'image), file et palettes remises a zero.
CofEteindre:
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

; Rallumer : decor seul (les personnages de l'exploration ne doivent pas se voir), tout blanc pour le fondu.
CofAllumer:
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier                 ; les couleurs d'arrivee du fondu
    ld a, TR_NIVEAUX
    ld [wTrNiveau], a
    call FondrePalettes
    call EnvoyerPalettes
    xor a
    ldh [rIF], a
    ld a, %10010001             ; decor seul : les personnages ne s'affichent pas
    ldh [rLCDC], a
    ei
    ret

; Les tuiles de la zone « coffre » en memoire video (ecran eteint), a la place de celles de la zone.
; wZoneTuiles = $FF : le moteur rechargera la vraie zone en revenant a l'exploration.
CofTuiles:
    xor a
    ldh [rVBK], a
    ld hl, TableBanquesZones
    ld de, ZONE_COFFRE
    add hl, de
    ld a, [hl]
    push af                     ; la banque des tuiles de cette zone
    ld a, ZONE_COFFRE
    call AdresseZone
    ld a, [hli]
    ld e, a
    ld a, [hli]
    ld d, a                     ; de = les tuiles
    ld a, [hli]
    ld c, a
    ld a, [hl]
    ld b, a                     ; bc = leur taille en octets
    ld h, d
    ld l, e
    ld de, $8000
    pop af
    call CopierLointain
    ld a, $FF
    ld [wZoneTuiles], a
    ret

; ============================================================
;  La scene : une grille de COF_CASES cases, envoyee par la file
; ============================================================

; CofVider : la grille entiere est vide, a l'ecran comme dans l'image voulue (apres un dessin ecran eteint).
CofVider:
    ld hl, wCoffreCible
    ld b, COF_CASES * 2         ; wCoffreEcran suit wCoffreCible
    ld a, COF_VIDE
.case
    ld [hli], a
    dec b
    jr nz, .case
    ld a, COF_CASES
    ld [wCoffreCase], a         ; rien a envoyer
    ret

; CoffreComposer : refait wCoffreCible d'apres wCoffreEtat, wCoffreHaut, wCoffrePlace et wCoffreCadre,
; puis demande l'envoi de ce qui change. Modifie tout.
CoffreComposer:
    ld hl, wCoffreCible
    ld b, COF_CASES
    ld a, COF_VIDE
.vide
    ld [hli], a
    dec b
    jr nz, .vide
    ; le coffre : un plan de COF_PLAN_LIGS lignes de COF_COLS cases, pose a la ligne wCoffreHaut
    ld a, [wCoffreEtat]
    ld l, a
    ld h, 0
    add hl, hl                  ; 2 octets par adresse
    ld de, CoffrePlans
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a                     ; hl = le plan
    ld a, [wCoffreHaut]
    call CofCaseGrille          ; de = la case de la grille, ligne a, colonne 0
    ld b, COF_PLAN_LIGS
.ligne
    ld c, COF_COLS
.case
    ld a, [hli]
    ld [de], a
    inc de
    dec c
    jr nz, .case
    dec b
    jr nz, .ligne
    ; le cadre de l'objet : 4 x 4 cases en haut de la grille
    ld a, [wCoffreCadre]
    and a
    jr z, .objet
    ld hl, CoffreCadre
    xor a
    call CofCaseGrille
    ld b, 4
.ligneCadre
    push de
    inc de                      ; le cadre commence a la colonne 1 de la grille
    ld c, 4
.caseCadre
    ld a, [hli]
    ld [de], a
    inc de
    dec c
    jr nz, .caseCadre
    pop de
    ld a, e
    add COF_COLS
    ld e, a
    jr nc, .suiteCadre
    inc d
.suiteCadre
    dec b
    jr nz, .ligneCadre
.objet
    ld a, [wCoffrePlace]
    and a
    jr z, .fini
    dec a
    ld e, a
    ld d, 0
    ld hl, CoffrePlaces
    add hl, de
    ld a, [hl]                  ; la ligne de la grille ou se pose l'objet
    call CofCaseGrille
    ld hl, CoffreObjet
    ld b, 2
.ligneObjet
    push de
    ld a, e
    add COF_OBJET_COL
    ld e, a
    jr nc, .colObjet
    inc d
.colObjet
    ld a, [hli]
    ld [de], a
    inc de
    ld a, [hli]
    ld [de], a
    pop de
    ld a, e
    add COF_COLS
    ld e, a
    jr nc, .suiteObjet
    inc d
.suiteObjet
    dec b
    jr nz, .ligneObjet
.fini
    xor a
    ld [wCoffreCase], a         ; on repart du debut de la grille
    ret

; CofCaseGrille : A = ligne de la grille -> DE = wCoffreCible + COF_COLS * ligne. Modifie AF, DE, (HL garde sa valeur).
CofCaseGrille:
    push hl
    ld l, a
    ld h, 0
    add hl, hl                  ; x2
    ld d, h
    ld e, l
    add hl, hl                  ; x4
    add hl, de                  ; x6 = COF_COLS
    ld de, wCoffreCible
    add hl, de
    ld d, h
    ld e, l
    pop hl
    ret

; CoffreEnvoyer : envoie a la file les cases qui ont change (COF_PAR_IMAGE au plus).
; Sortie : retenue 1 = il en reste pour l'image suivante, retenue 0 = tout est a l'ecran. Modifie tout.
CoffreEnvoyer:
    ld a, [wCoffreCase]
    cp COF_CASES
    jr c, .travail
    and a                       ; retenue 0 : rien a faire
    ret
.travail
    ld c, COF_PAR_IMAGE
.case
    ld a, [wCoffreCase]
    cp COF_CASES
    jr nc, .fini
    push bc
    call CofCaseSuivante
    pop bc
    jr c, .plus_de_place
    dec c
    jr nz, .case
    scf                         ; la part de cette image est faite
    ret
.plus_de_place
    scf
    ret
.fini
    and a
    ret

; CofCaseSuivante : envoie la case wCoffreCase si elle a change, puis avance.
; Sortie : retenue 1 = la file a refuse (on recommencera). Modifie tout.
CofCaseSuivante:
    ld a, [wCoffreCase]
    ld e, a
    ld d, 0
    ld hl, wCoffreCible
    add hl, de
    ld a, [hl]
    ld hl, wCoffreEcran
    add hl, de
    cp [hl]
    jr z, .avancer              ; la case est deja bonne
    ; colonne et ligne a l'ecran, d'apres le numero de case
    ld c, COF_LIG0
    push af
    ld a, e
.diviser
    cp COF_COLS
    jr c, .reste
    sub COF_COLS
    inc c
    jr .diviser
.reste
    add COF_COL0
    ld b, a                     ; b = colonne, c = ligne
    pop af                      ; a = le bloc voulu
    push bc
    call CoffreBloc             ; d = tuile, e = attribut
    pop bc
    call DemanderCase
    ret c                       ; la file a refuse : la case reste a refaire
    ; la case est passee : on retient ce qui est desormais a l'ecran
    ld a, [wCoffreCase]
    ld e, a
    ld d, 0
    ld hl, wCoffreCible
    add hl, de
    ld a, [hl]
    ld hl, wCoffreEcran
    add hl, de
    ld [hl], a
.avancer
    ld a, [wCoffreCase]
    inc a
    ld [wCoffreCase], a
    and a                       ; retenue 0 : on peut continuer
    ret

; CoffreBloc : A = numero de case (un bloc de la zone « coffre », ou COF_VIDE / un morceau de cadre)
; -> D = tuile, E = attribut. Modifie AF, DE, HL.
CoffreBloc:
    cp COF_VIDE
    jr nc, .police
    ld l, a
    ld h, 0
    ld d, h
    ld e, l
    add hl, hl
    add hl, de                  ; 3 octets par bloc : tuile, palette, collision
    ld de, Blocs_Coffre
    add hl, de
    ld d, [hl]                  ; la tuile
    inc hl
    ld a, [hl]                  ; sa palette (banque video 0 : pas de bit 3)
    ld e, a
    ret
.police
    sub COF_VIDE
    ld l, a
    ld h, 0
    ld de, CoffreTuilesPolice
    add hl, de
    ld d, [hl]
    ld e, COF_ATTR_TEXTE
    ret

; ============================================================
;  Les phases animees
; ============================================================

; COF_ARRIVEE : le coffre arrive au centre (deux pas), puis on attend le joueur.
CofArrivee:
    ld a, [wCoffreEtape]
    and a
    jr nz, .pose
    ld a, COF_ETAT_FERME
    ld [wCoffreEtat], a
    ld a, COF_HAUT_ARRIVEE
    ld [wCoffreHaut], a
    call CoffreComposer
    ld a, 1
    ld [wCoffreEtape], a
    ld a, COF_DELAI_ARRIVEE
    ld [wCoffreAttente], a
    ret
.pose
    ld a, COF_HAUT
    ld [wCoffreHaut], a
    call CoffreComposer
    xor a
    ld [wCoffreEtape], a
    xor a
    jp CofSuite

; COF_ATTENDRE : c'est le joueur qui ouvre (doc v2/02, 6.2, pas 2). L'invite clignote.
CofAttendre:
    call CofGardeEtTouche
    jr nc, .clignote
    call CofInviteEteinte
    xor a
    ld [wCoffreEtape], a
    ld a, COF_DELAI_LEVE
    jp CofSuite
.clignote
    jp CofClignoter

; COF_LEVE : le couvercle se leve en 3 images (ferme, entrouvert, ouvert).
CofLever:
    ld a, [wCoffreEtape]
    inc a
    ld [wCoffreEtape], a
    dec a
    jr nz, .pasPremier
    ld a, BRUIT_COFFRE              ; T61 : le couvercle commence a se lever
    call DemanderBruitage
.pasPremier
    ld a, [wCoffreEtape]
    cp COF_ETATS_NB
    jr nc, .fini
    ld [wCoffreEtat], a
    call CoffreComposer
    ld a, COF_DELAI_LEVE
    ld [wCoffreAttente], a
    ret
.fini
    xor a
    ld [wCoffreEtape], a
    ld a, COF_DELAI_ECLAT
    jp CofSuite

; COF_ECLAT : l'eclat de lumiere, par les palettes. L'option « eclairs : non » ne laisse que le changement
; d'image du couvercle (doc v2/02, 6.2).
CofEclat:
    ld a, [wCoffreEtape]
    and a
    jr nz, .fin
    ld a, [wCoffreEclairs]
    and a
    jr z, .sans
    ld hl, CoffrePaletteEclat
    ld a, COF_PAL_COFFRE
    call CoffrePoserPalette
    ld hl, CoffrePaletteEclat
    ld a, COF_PAL_OBJET
    call CoffrePoserPalette
    call DemanderPalettes
.sans
    ld a, 1
    ld [wCoffreEtape], a
    ld a, COF_DELAI_ECLAT
    ld [wCoffreAttente], a
    ret
.fin
    call CofCouleursCoffre      ; les vraies couleurs reviennent
    call CofCouleursObjet
    call DemanderPalettes
    xor a
    ld [wCoffreEtape], a
    ld [wCoffrePlace], a
    ld a, COF_DELAI_MONTE
    jp CofSuite

; COF_MONTE : l'objet monte hors du coffre, jusque dans son cadre.
CofMonter:
    ld a, [wCoffrePlace]
    inc a
    ld [wCoffrePlace], a
    cp COF_PLACES_NB
    jr z, .cadre
    jr nc, .fini
    call CoffreComposer
    ld a, COF_DELAI_MONTE
    ld [wCoffreAttente], a
    ret
.cadre
    ld a, 1
    ld [wCoffreCadre], a        ; la derniere place : l'objet est dans son cadre
    call CoffreComposer
    ld a, COF_DELAI_MONTE
    ld [wCoffreAttente], a
    ret
.fini
    ld a, COF_PLACES_NB
    ld [wCoffrePlace], a
    xor a
    ld [wCoffreEtape], a
    ld a, COF_DELAI_DIRE
    jp CofSuite

; COF_DIRE : la famille, le nom, puis « Nouveau ! » et « Rangé au carnet », une ligne a la fois.
CofDire:
    ld a, [wCoffreEtape]
    cp 4
    jr nc, .fini
    push af
    call CofLigneDire           ; retenue 1 = la file a refuse : on recommencera
    pop bc
    ret c
    ld a, b
    inc a
    ld [wCoffreEtape], a
    ld a, COF_DELAI_DIRE
    ld [wCoffreAttente], a
    ret
.fini
    call CofInviteFin
    ret c                       ; la file a refuse : on recommencera
    xor a
    ld [wCoffreEtape], a
    jp CofSuite

; CofLigneDire : ecrit la ligne numero A (0 famille, 1 nom, 2 « Nouveau ! », 3 « Rangé au carnet »).
CofLigneDire:
    and a
    jr nz, .nom
    ld hl, wCoffreType
    ld c, COF_RANGEE_FAMILLE
    jr .ecrire
.nom
    dec a
    jr nz, .neuf
    ld hl, wCoffreNom
    ld c, COF_RANGEE_NOM
    jr .ecrire
.neuf
    dec a
    push af
    ld a, TEXTE_COFFRE_NOUVEAU
    call CofLireTexte           ; les deux lignes de « Nouveau ! » dans le tampon
    pop af
    ld hl, wCoffreTampon
    ld c, COF_RANGEE_NEUF
    and a
    jr z, .ecrire
    call CofLigneSuivante       ; la deuxieme ligne du meme texte
    inc c
.ecrire
    ld e, COF_ATTR_TEXTE
    jp CoffreRangeeFile

; COF_FIN : l'invite « (A) Continuer » clignote ; A ferme la scene.
CofFin:
    call CofGardeEtTouche
    jr nc, .clignote
    call CofInviteEteinte
    xor a
    jp CofSuite
.clignote
    jp CofClignoter

; COF_GARDER : la partie est gardee (doc v2/02, 6.2, pas 6, et question 9 : sauvegarde automatique a chaque coffre).
CofGarder:
    call SauverPartie           ; (banque 0 : l'appel ne change pas de banque)
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    xor a
    ld [wTrNiveau], a
    jp CofSuite

; --- l'invite et son clignotement ---
CofInviteFin:
    ld a, TEXTE_COFFRE_CONTINUER
    call CofLireTexte
    ld hl, wCoffreTampon
    ld c, COF_RANGEE_INVITE
    ld e, COF_ATTR_INVITE
    call CoffreRangeeFile
    ret c
    ld a, COF_GARDE
    ld [wCoffreGardeA], a
    ld a, COF_CLIGNOTE
    ld [wCoffreClignote], a
    ld a, 1
    ld [wCoffreVisible], a
    ld hl, CoffrePaletteTexte
    ld a, COF_PAL_INVITE
    call CoffrePoserPalette
    jp DemanderPalettes

; L'invite s'eteint quand le joueur a appuye (plus de clignotement pendant l'animation).
CofInviteEteinte:
    ld hl, CoffrePaletteCachee
    ld a, COF_PAL_INVITE
    call CoffrePoserPalette
    jp DemanderPalettes

; CofGardeEtTouche : retenue 1 = le joueur vient d'appuyer sur A (apres la garde). Modifie AF, HL.
CofGardeEtTouche:
    ld a, [wCoffreGardeA]
    and a
    jr z, .touche
    dec a
    ld [wCoffreGardeA], a
    and a                       ; retenue 0
    ret
.touche
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_A, a
    jr nz, .oui
    and a
    ret
.oui
    scf
    ret

CofClignoter:
    ld a, [wCoffreClignote]
    dec a
    ld [wCoffreClignote], a
    ret nz
    ld a, COF_CLIGNOTE
    ld [wCoffreClignote], a
    ld a, [wCoffreVisible]
    xor 1
    ld [wCoffreVisible], a
    ld hl, CoffrePaletteCachee
    jr z, .poser
    ld hl, CoffrePaletteTexte
.poser
    ld a, COF_PAL_INVITE
    call CoffrePoserPalette
    jp DemanderPalettes

; ============================================================
;  Les couleurs
; ============================================================

; CoffrePoserPalette : A = numero de palette (0 a 7), HL = ses 4 couleurs (8 octets) -> wPalDecor. Modifie tout.
CoffrePoserPalette:
    add a
    add a
    add a
    ld e, a
    ld d, 0
    push hl
    ld hl, wPalDecor
    add hl, de
    ld d, h
    ld e, l
    pop hl
    ld bc, 8
    jp Copier

; La sorte de coffre (bois, dore, bleu) donne ses couleurs a la palette du coffre.
CofCouleursCoffre:
    ld a, [wCoffreSorte]
    cp COFFRE_SORTES
    jr c, .bon
    xor a
.bon
    add a
    add a
    add a                       ; 8 octets par palette
    ld e, a
    ld d, 0
    ld hl, CoffrePalettesSorte
    add hl, de
    ld a, COF_PAL_COFFRE
    jp CoffrePoserPalette

; La rarete de l'objet donne ses couleurs a la palette de l'objet (trois raretes : doc v2/02, 6.3).
CofCouleursObjet:
    ld a, [wCoffreRarete]
    cp COLL_RARE_NB
    jr c, .bon
    xor a
.bon
    add a
    add a
    add a
    ld e, a
    ld d, 0
    ld hl, CoffrePalettesRarete
    add hl, de
    ld a, COF_PAL_OBJET
    jp CoffrePoserPalette

; ============================================================
;  Lire l'objet montre : sa famille, son nom, sa rarete (TableObjets, banque BANQUE_COLLECTION, T47)
; ============================================================
CofLireObjet:
    ld a, [wCoffreObjet]
    cp COLL_NB
    jr c, .objet
    ; un jeton (ou un numero inconnu) : pas de famille, un nom a nous
    ld a, COLL_RARE_COURANT
    ld [wCoffreRarete], a
    xor a
    ld [wCoffreFamille], a
    ld hl, wCoffreType
    ld [hl], TXT_FIN            ; aucune famille a montrer
    ld a, TEXTE_COFFRE_JETON
    call CofLireTexte
    ld hl, wCoffreTampon
    ld de, wCoffreNom
    jp CofCopierLigne
.objet
    ; l'enregistrement de l'objet : COLL_REC_TAILLE octets
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl                  ; 8 octets par objet
    ld de, TableObjets
    add hl, de
    ld de, wCoffreTampon
    ld bc, COLL_REC_TAILLE
    ld a, BANK(TableObjets)
    call CopierLointain
    ld a, [wCoffreTampon + COLL_REC_RARETE]
    ld [wCoffreRarete], a
    ld a, [wCoffreTampon + COLL_REC_FAMILLE]
    ld [wCoffreFamille], a
    ; son nom : l'adresse est dans l'enregistrement (nom, TXT_FIN, les lignes du detail, TXT_FIN)
    ld a, [wCoffreTampon + COLL_REC_TEXTE]
    ld l, a
    ld a, [wCoffreTampon + COLL_REC_TEXTE + 1]
    ld h, a
    ld de, wCoffreTampon
    ld bc, 24
    ld a, BANK(TableObjets)
    call CopierLointain
    ld hl, wCoffreTampon
    ld de, wCoffreNom
    call CofCopierLigne
    ; le nom de sa famille : TableFamilles + COLL_FAMTAILLE * famille (la page, puis le nom)
    ld a, [wCoffreFamille]
    ld hl, 0
    ld de, COLL_FAMTAILLE
    and a
    jr z, .sansBoucle
.multiplier
    add hl, de
    dec a
    jr nz, .multiplier
.sansBoucle
    ld de, TableFamilles
    add hl, de
    inc hl                      ; le premier octet est la page
    ld de, wCoffreTampon
    ld bc, COLL_FAMTAILLE - 1
    ld a, BANK(TableFamilles)
    call CopierLointain
    ld hl, wCoffreTampon
    ld de, wCoffreType
    ; (le nom d'une famille est complete par des TXT_FIN : CofCopierLigne s'arrete au premier)
CofCopierLigne:
    ; HL = octets de la police finis par TXT_FIN ou TXT_LIGNE -> DE (19 octets au plus, plus TXT_FIN)
    ld b, 19
.lettre
    ld a, [hli]
    and a
    jr z, .fin
    cp TXT_LIGNE
    jr z, .fin
    ld [de], a
    inc de
    dec b
    jr nz, .lettre
.fin
    xor a
    ld [de], a
    ret

; CofLireTexte : A = numero de texte (TEXTE_...) -> ses octets dans wCoffreTampon (le locuteur est saute).
; Modifie tout.
CofLireTexte:
    ld l, a
    ld h, 0
    ld c, l
    ld b, h
    add hl, hl
    add hl, bc                  ; 3 octets par texte
    ld de, TableTextes
    add hl, de
    ld a, [hli]
    ld [wCoffreTampon], a       ; la banque
    ld a, [hli]
    ld e, a
    ld d, [hl]                  ; de = l'adresse du texte
    ld h, d
    ld l, e
    ld de, wCoffreTampon + 1
    ld bc, 31
    ld a, [wCoffreTampon]
    call CopierLointain
    ; le texte commence par le nom du locuteur, fini par TXT_FIN : on le saute
    ld hl, wCoffreTampon + 1
.locuteur
    ld a, [hli]
    and a
    jr nz, .locuteur
    ld de, wCoffreTampon
.copier
    ld a, [hli]
    ld [de], a
    inc de
    and a
    jr nz, .copier
    ret

; CofLigneSuivante : HL = un texte -> HL apres le premier TXT_LIGNE (la ligne suivante). Modifie AF, HL.
CofLigneSuivante:
    ld a, [hli]
    and a
    ret z
    cp TXT_LIGNE
    jr nz, CofLigneSuivante
    ret

; ============================================================
;  Ecrire du texte : ecran eteint (direct) ou ecran allume (par la file)
; ============================================================

; CoffrePoser : ecrit une case. B = colonne, C = rangee, D = tuile, E = attribut. ECRAN ETEINT seulement.
; Rend BC, DE, HL intacts. Modifie AF.
CoffrePoser:
    push hl
    ld l, c
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl                  ; 32 x rangee
    ld a, l
    add b
    ld l, a
    ld a, h
    add HIGH(CARTE_FOND)
    ld h, a
    xor a
    ldh [rVBK], a
    ld [hl], d
    inc a
    ldh [rVBK], a
    ld [hl], e
    xor a
    ldh [rVBK], a
    pop hl
    ret

; CofFond : les 360 cases : le cadre tout autour, des espaces dedans. ECRAN ETEINT.
CofFond:
    ld c, 0
.rangee
    ld b, 0
.colonne
    call CofTuileCadre
    ld e, COF_ATTR_TEXTE
    call CoffrePoser
    inc b
    ld a, b
    cp 20
    jr c, .colonne
    inc c
    ld a, c
    cp 18
    jr c, .rangee
    ret

; CofTuileCadre : B = colonne, C = rangee -> D = la tuile (coin, bord ou espace). Modifie AF, HL.
CofTuileCadre:
    ld hl, CoffreRangees
    ld a, c
    and a
    jr z, .modele
    ld hl, CoffreRangees + 3
    cp 17
    jr nz, .modele
    ld hl, CoffreRangees + 6
.modele
    ld a, b
    and a
    jr z, .tuile
    inc hl
    cp 19
    jr nz, .tuile
    inc hl
.tuile
    ld d, [hl]
    ret

; CofTextesFixes : l'en-tete et l'invite de depart. ECRAN ETEINT (la file est a zero).
CofTextesFixes:
    ld a, TEXTE_COFFRE_ENTETE
    call CofLireTexte
    ld hl, wCoffreTampon
    ld c, COF_RANGEE_ENTETE
    ld e, COF_ATTR_TEXTE
    call CofEcrireCentre
    ld a, TEXTE_COFFRE_OUVRIR
    call CofLireTexte
    ld hl, wCoffreTampon
    ld c, COF_RANGEE_INVITE
    ld e, COF_ATTR_INVITE
    call CofEcrireCentre
    ld a, COF_GARDE
    ld [wCoffreGardeA], a
    ld a, COF_CLIGNOTE
    ld [wCoffreClignote], a
    ld a, 1
    ld [wCoffreVisible], a
    ret

; CofEcrireCentre : HL = texte (fini par TXT_FIN ou TXT_LIGNE), C = rangee, E = attribut. ECRAN ETEINT.
; Modifie AF, B, D, HL.
CofEcrireCentre:
    push hl
    call CofLongueur            ; b = nombre de lettres
    ld a, 20
    sub b
    srl a
    ld b, a
    pop hl
.lettre
    ld a, [hli]
    and a
    ret z
    cp TXT_LIGNE
    ret z
    ld d, a
    call CoffrePoser
    inc b
    jr .lettre

; CofLongueur : HL = texte -> B = sa longueur (jusqu'a TXT_FIN ou TXT_LIGNE). Modifie AF, B, HL.
CofLongueur:
    ld b, 0
.compte
    ld a, [hli]
    and a
    ret z
    cp TXT_LIGNE
    ret z
    inc b
    jr .compte

; CoffreRangeeFile : ecrit une rangee entiere (20 cases : le texte, centre, et des espaces autour) par la
; file. HL = texte, C = rangee, E = attribut. Sortie : retenue 1 = la file a refuse, rien n'est sur :
; l'appelant recommencera a l'image suivante (envoyer deux fois la meme case ne gene pas). Modifie tout.
CoffreRangeeFile:
    push hl
    push de
    call CofLongueur
    ld a, 20
    sub b
    srl a
    ld [wCoffreColonne], a  ; la colonne ou le texte commence
    pop de
    pop hl
    ld b, 1                     ; les colonnes 0 et 19 sont le cadre
.colonne
    ld a, [wCoffreColonne]
    cp b
    jr z, .texte
    jr c, .texte
.espace
    ld d, TUILE_ESPACE
    push hl
    push de
    ld e, COF_ATTR_TEXTE
    call DemanderCase
    pop de
    pop hl
    ret c
    jr .suite
.texte
    ld a, [hl]
    and a
    jr z, .espace
    cp TXT_LIGNE
    jr z, .espace
    ld d, a
    push hl
    push de
    call DemanderCase
    pop de
    pop hl
    ret c
    inc hl
.suite
    inc b
    ld a, b
    cp 19
    jr c, .colonne
    and a                       ; retenue 0 : la rangee est passee
    ret

; ============================================================
;  Les donnees de la scene
; ============================================================

; Les tuiles de la police qui servent a la scene (COF_VIDE et les morceaux du cadre, dans cet ordre).
CoffreTuilesPolice:
    db TUILE_ESPACE, TUILE_CADRE_HG, TUILE_CADRE_H, TUILE_CADRE_HD
    db TUILE_CADRE_G, TUILE_CADRE_D, TUILE_CADRE_BG, TUILE_CADRE_B, TUILE_CADRE_BD

CoffreRangees:
    db TUILE_CADRE_HG, TUILE_CADRE_H, TUILE_CADRE_HD
    db TUILE_CADRE_G,  TUILE_ESPACE,  TUILE_CADRE_D
    db TUILE_CADRE_BG, TUILE_CADRE_B, TUILE_CADRE_BD

; Le cadre de l'objet : 4 x 4 cases, en haut de la grille.
CoffreCadre:
    db COF_CADRE_HG, COF_CADRE_H, COF_CADRE_H, COF_CADRE_HD
    db COF_CADRE_G,  COF_VIDE,    COF_VIDE,    COF_CADRE_D
    db COF_CADRE_G,  COF_VIDE,    COF_VIDE,    COF_CADRE_D
    db COF_CADRE_BG, COF_CADRE_B, COF_CADRE_B, COF_CADRE_BD

; Les trois places de l'objet qui monte : la ligne de la grille (il est toujours a la colonne COF_OBJET_COL).
CoffrePlaces:
    db 6    ; dans le coffre ouvert
    db 4    ; il sort
    db 1    ; dans son cadre
DEF COF_PLACES_NB EQU 3

CoffrePlans:
    dw CoffrePlanFerme, CoffrePlanEntrouvert, CoffrePlanOuvert

; ferme : 6 lignes de COF_COLS cases
CoffrePlanFerme:
    db COF_VIDE, COF_VIDE, COF_VIDE, COF_VIDE, COF_VIDE, COF_VIDE
    db COF_VIDE, COF_VIDE, COF_VIDE, COF_VIDE, COF_VIDE, COF_VIDE
    db BLOC_COF_T00, BLOC_COF_T01, BLOC_COF_T02, BLOC_COF_T03, BLOC_COF_T04, BLOC_COF_T05
    db BLOC_COF_T06, BLOC_COF_T07, BLOC_COF_T08, BLOC_COF_T09, BLOC_COF_T07, BLOC_COF_T10
    db BLOC_COF_T11, BLOC_COF_T12, BLOC_COF_T13, BLOC_COF_T14, BLOC_COF_T12, BLOC_COF_T15
    db BLOC_COF_T16, BLOC_COF_T17, BLOC_COF_T18, BLOC_COF_T19, BLOC_COF_T20, BLOC_COF_T21

; entrouvert : 6 lignes de COF_COLS cases
CoffrePlanEntrouvert:
    db COF_VIDE, COF_VIDE, COF_VIDE, COF_VIDE, COF_VIDE, COF_VIDE
    db BLOC_COF_T00, BLOC_COF_T01, BLOC_COF_T02, BLOC_COF_T03, BLOC_COF_T04, BLOC_COF_T05
    db BLOC_COF_T06, BLOC_COF_T07, BLOC_COF_T08, BLOC_COF_T09, BLOC_COF_T07, BLOC_COF_T10
    db BLOC_COF_T22, BLOC_COF_T23, BLOC_COF_T24, BLOC_COF_T25, BLOC_COF_T26, BLOC_COF_T27
    db BLOC_COF_T11, BLOC_COF_T12, BLOC_COF_T13, BLOC_COF_T14, BLOC_COF_T12, BLOC_COF_T15
    db BLOC_COF_T16, BLOC_COF_T17, BLOC_COF_T18, BLOC_COF_T19, BLOC_COF_T20, BLOC_COF_T21

; ouvert : 6 lignes de COF_COLS cases
CoffrePlanOuvert:
    db BLOC_COF_T28, BLOC_COF_T29, BLOC_COF_T30, BLOC_COF_T03, BLOC_COF_T04, BLOC_COF_T31
    db BLOC_COF_T32, BLOC_COF_T33, BLOC_COF_T34, BLOC_COF_T35, BLOC_COF_T33, BLOC_COF_T36
    db BLOC_COF_T37, BLOC_COF_T38, BLOC_COF_T38, BLOC_COF_T38, BLOC_COF_T38, BLOC_COF_T39
    db BLOC_COF_T37, BLOC_COF_T40, BLOC_COF_T41, BLOC_COF_T38, BLOC_COF_T42, BLOC_COF_T39
    db BLOC_COF_T11, BLOC_COF_T12, BLOC_COF_T13, BLOC_COF_T14, BLOC_COF_T12, BLOC_COF_T15
    db BLOC_COF_T16, BLOC_COF_T17, BLOC_COF_T18, BLOC_COF_T19, BLOC_COF_T20, BLOC_COF_T21

; L'objet : 2 x 2 cases (le paquet surprise de donnees/tuiles/coffre.png)
CoffreObjet:
    db BLOC_COF_T43, BLOC_COF_T44
    db BLOC_COF_T45, BLOC_COF_T46

; --- les couleurs (4 couleurs de 2 octets : rouge + vert x 32 + bleu x 1024, chaque canal de 0 a 31) ---
MACRO COF_RGB
    dw (\3 << 10) | (\2 << 5) | \1
ENDM

; les 8 palettes de depart : seules celles du coffre (4), de l'objet (3), de l'invite (6) et de
; l'interface (7) servent ; les autres sont blanches.
CoffrePalettes:
    REPT 3
        COF_RGB 31, 31, 31
        COF_RGB 31, 31, 31
        COF_RGB 31, 31, 31
        COF_RGB 31, 31, 31
    ENDR
    ; 3 : l'objet (CofCouleursObjet la remplace par celle de la rarete)
    COF_RGB 31, 31, 31
    COF_RGB 29, 27, 24
    COF_RGB 27, 21, 13
    COF_RGB 11, 7, 3
    ; 4 : le coffre (CofCouleursCoffre la remplace par celle de la sorte)
    COF_RGB 31, 31, 31
    COF_RGB 27, 21, 13
    COF_RGB 11, 7, 3
    COF_RGB 30, 26, 9
    ; 5 : libre
    COF_RGB 31, 31, 31
    COF_RGB 31, 31, 31
    COF_RGB 31, 31, 31
    COF_RGB 31, 31, 31
    ; 6 : l'invite, et 7 : l'interface (les couleurs de la boite de dialogue)
    REPT 2
        COF_RGB 31, 31, 31
        COF_RGB 13, 22, 29
        COF_RGB 4, 6, 13
        COF_RGB 2, 2, 2
    ENDR
CoffrePalettesFin:
ASSERT CoffrePalettesFin - CoffrePalettes == 64

; les trois sortes de coffre : fond, bois clair, contour, ferrure
CoffrePalettesSorte:
    COF_RGB 31, 31, 31      ; COFFRE_BOIS : le coffre de mission
    COF_RGB 27, 21, 13
    COF_RGB 11, 7, 3
    COF_RGB 30, 26, 9
    COF_RGB 31, 31, 31      ; COFFRE_DORE : le coffre d'episode
    COF_RGB 31, 27, 14
    COF_RGB 18, 12, 2
    COF_RGB 31, 31, 23
    COF_RGB 31, 31, 31      ; COFFRE_BLEU : le coffre cache
    COF_RGB 17, 24, 29
    COF_RGB 4, 6, 13
    COF_RGB 25, 30, 31
CoffrePalettesSorteFin:
ASSERT CoffrePalettesSorteFin - CoffrePalettesSorte == 8 * COFFRE_SORTES

; les trois raretes de l'objet : fond, papier, ruban, contour
CoffrePalettesRarete:
    COF_RGB 31, 31, 31      ; COLL_RARE_COURANT
    COF_RGB 29, 27, 24
    COF_RGB 27, 21, 13
    COF_RGB 11, 7, 3
    COF_RGB 31, 31, 31      ; COLL_RARE_RARE
    COF_RGB 25, 28, 31
    COF_RGB 13, 22, 29
    COF_RGB 3, 5, 13
    COF_RGB 31, 31, 31      ; COLL_RARE_TRESOR
    COF_RGB 31, 29, 22
    COF_RGB 30, 26, 9
    COF_RGB 15, 9, 4
CoffrePalettesRareteFin:
ASSERT CoffrePalettesRareteFin - CoffrePalettesRarete == 8 * COLL_RARE_NB

; l'eclat de lumiere : tout s'eclaircit d'un coup (option « eclairs »)
CoffrePaletteEclat:
    COF_RGB 31, 31, 31
    COF_RGB 31, 31, 31
    COF_RGB 31, 31, 24
    COF_RGB 31, 29, 16

; les couleurs de l'interface, et le blanc qui cache (l'invite qui clignote)
CoffrePaletteTexte:
    COF_RGB 31, 31, 31
    COF_RGB 13, 22, 29
    COF_RGB 4, 6, 13
    COF_RGB 2, 2, 2
CoffrePaletteCachee:
    COF_RGB 31, 31, 31
    COF_RGB 31, 31, 31
    COF_RGB 31, 31, 31
    COF_RGB 31, 31, 31
