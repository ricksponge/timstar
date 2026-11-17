; ============================================================
;  Le heros variable : quatre jeux de dessins, action A, case bas (tickets T30, T31)
;  Chantier E (heros). FICHIER POSE PAR T25 : les routines ci-dessous sont VIDES.
;
;  Il est deja inclus par main.asm : le ticket qui le remplit change le CONTENU des routines (et ajoute les
;  siennes), sans toucher a main.asm, boucle.asm ni materiel.inc, qui sont geles pour tout le jalon 2.
;  Ses variables : une SECTION a lui, a la fin de ce fichier (jamais dans variables.inc). Ses constantes : un
;  fichier .inc a lui, inclus d'ici et de nulle part ailleurs. Sa banque : voir BANQUE_... dans materiel.inc.
;  Ses etiquettes : les lister dans un EXPORT (sans cela rgbasm ne les met pas dans le fichier .sym si rien ne les appelle).
;  Nommer ses sections ROM Heros_xxx (par exemple Heros_banque0) : tools/budget.py les reconnait ainsi.
; ============================================================

SECTION "Heros_banque0", ROM0

EXPORT InitHeros
EXPORT HerosTypeBloque, HerosChoisirAction, HerosAPeutParler, HerosCible, TableActionsRouxy
EXPORT wHerosJoue, wHerosGueule, wHerosAction

; ------------------------------------------------------------
;  T31 : la case « bas » et le bouton A de Rouxy
;
;  CONTRAT POUR T30 (le heros variable) ET LES SUIVANTS
;  - `wHerosJoue` (1 octet, WRAM) : QUI EST JOUE. Valeurs : HEROS_GENDARME 0, HEROS_ELEVE 1, HEROS_EDUCATRICE 2,
;    HEROS_ROUXY 3 (HEROS_NB = 4). Le moteur le LIT (collision, action de A) ; il ne l'ECRIT jamais, sauf InitHeros
;    (a 0 = le gendarme, comme avant). PROVISOIRE T30 : c'est T30 qui le pose, quand le joueur choisit son personnage
;    (T33), quand la partie est reprise (SVC_DERNIER) et quand on change de personnage (T38), AVANT de charger
;    l'ecran. Si T30 numerote les personnages autrement (l'ordre des blocs de la sauvegarde), il change les quatre
;    HEROS_ ci-dessous, et rien d'autre : le reste du code ne compare qu'a HEROS_ROUXY.
;  - Case `bas` (TYPE_BAS, fabrique par tools/dessins.py) : bloque tout le monde, SAUF Rouxy. Le test est dans
;    HerosTypeBloque, appele par CaseSolide (joueur.asm), le seul endroit qui lit les types de wCollision pour le heros.
;  - Bouton A : `HerosChoisirAction` est appele a CHAQUE image d'exploration par EssayerParler (script.asm). Elle
;    range dans `wHerosAction` ce que A ferait MAINTENANT (ACTION_...), pour Rouxy ; ACTION_AUCUNE pour un humain
;    (son A ne change pas : parler, examiner). L'icone d'action (en haut a droite) n'a qu'a lire `wHerosAction`.
;  - `wHerosGueule` (1 octet) : l'objet que Rouxy porte, 0 = gueule vide. PROVISOIRE T-« porter » (doc 23, partie 2.5) :
;    personne ne le remplit encore, il reste a 0.
; ------------------------------------------------------------

; qui est joue
DEF HEROS_GENDARME      EQU 0
DEF HEROS_ELEVE         EQU 1
DEF HEROS_EDUCATRICE    EQU 2
DEF HEROS_ROUXY         EQU 3
DEF HEROS_NB            EQU 4

; ce qu'il y a juste devant le heros (doc 23, partie 2.4), dans l'ordre de priorite de la detection
DEF CIBLE_PERSONNE      EQU 0   ; une personne (ou un panier)
DEF CIBLE_ANIMAL        EQU 1   ; PROVISOIRE (ticket « animaux ») : pas encore detecte
DEF CIBLE_PORTE         EQU 2   ; une porte fermee. PROVISOIRE : pas encore detectee
DEF CIBLE_OBJET         EQU 3   ; un objet a porter. PROVISOIRE (ticket « porter ») : pas encore detecte
DEF CIBLE_ODEUR         EQU 4   ; une source d'odeur. PROVISOIRE (ticket « pistes d'odeur ») : pas encore detectee
DEF CIBLE_TERRE         EQU 5   ; de la terre meuble. PROVISOIRE (ticket « creuser ») : pas encore detectee
DEF CIBLE_RIEN          EQU 6   ; rien
DEF CIBLE_NB            EQU 7

; ce que A fait (doc 23, partie 2.4)
DEF ACTION_AUCUNE       EQU 0   ; humain : A garde son travail d'avant (parler, examiner)
DEF ACTION_CARESSER     EQU 1   ; se faire caresser : la reaction vient du script de la personne
DEF ACTION_DONNER       EQU 2   ; donner l'objet de la gueule. PROVISOIRE : sans effet avant le ticket « porter »
DEF ACTION_ABOYER       EQU 3   ; « ouaf » doux. PROVISOIRE : sans effet (bulle et bruitage : tickets suivants)
DEF ACTION_PRENDRE      EQU 4   ; prendre l'objet dans la gueule. PROVISOIRE : ticket « porter »
DEF ACTION_RENIFLER     EQU 5   ; renifler : la piste s'allume. PROVISOIRE : ticket « pistes d'odeur »
DEF ACTION_CREUSER      EQU 6   ; creuser, 3 appuis. PROVISOIRE : ticket « creuser »
DEF ACTION_POSER        EQU 7   ; poser l'objet par terre. PROVISOIRE : ticket « porter »
DEF ACTION_FLAIRER      EQU 8   ; lever la truffe vers la piste. PROVISOIRE : ticket « pistes d'odeur »
DEF ACTION_NB           EQU 9

; InitHeros
;   Initialisation du heros variable. T31 y met a zero ses trois octets ; T30 y ajoutera les siens.
;   Entree : aucune (une fois, au demarrage : ecran eteint, interruptions coupees, avant le premier ChargerEcran).
;   Sortie : retour avec ret ; modifie tout. Met a zero les variables du chantier.
InitHeros:
    xor a
    ld [wHerosJoue], a          ; HEROS_GENDARME, jusqu'a ce que T30 pose le vrai personnage
    ld [wHerosGueule], a        ; gueule vide
    ld [wHerosAction], a        ; ACTION_AUCUNE
    ret

; HerosTypeBloque : ce type de case bloque-t-il le heros joue ?
;   Entree : A = le type lu dans wCollision (TYPE_...).
;   Sortie : NZ = bloque, Z = libre. Modifie A et les drapeaux (rien d'autre).
;   Le bit 0 du type dit « bloque » (solide, eau). Une case `bas` est libre pour Rouxy et bloque tous les autres.
HerosTypeBloque:
    cp TYPE_BAS
    jr z, .bas
    and 1
    ret
.bas
    ld a, [wHerosJoue]
    cp HEROS_ROUXY
    jr z, .passe
    ld a, 1
    and a                       ; NZ : un humain ne passe pas
    ret
.passe
    xor a                       ; Z : Rouxy passe
    ret

; HerosCible : qu'y a-t-il juste devant le heros ?
;   Sortie : A = CIBLE_... Modifie tout.
;   On teste dans l'ordre de priorite du doc 23 (personne, animal, porte, objet, odeur, terre, rien). Aujourd'hui
;   seule la personne est reconnue (par TrouverParleur, script.asm) : les autres sondes s'ajoutent ICI, entre
;   la personne et « rien », chacune dans son ticket.
HerosCible:
    call TrouverParleur         ; retenue 0 = un personnage present est devant
    ld a, CIBLE_PERSONNE
    ret nc
    ld a, CIBLE_RIEN
    ret

; HerosChoisirAction : range dans wHerosAction ce que A ferait maintenant. Appelee a chaque image d'exploration.
;   Sortie : rien ; modifie tout. Un humain : ACTION_AUCUNE, sans autre calcul.
;   Rouxy : TableActionsRouxy[cible * 2 + (gueule pleine ? 1 : 0)].
HerosChoisirAction:
    ld a, [wHerosJoue]
    cp HEROS_ROUXY
    jr z, .chien
    xor a
    ld [wHerosAction], a        ; ACTION_AUCUNE
    ret
.chien
    call HerosCible
    add a
    ld c, a                     ; cible * 2
    ld a, [wHerosGueule]
    and a
    jr z, .vide
    ld a, 1
.vide
    add c
    ld c, a
    ld b, 0
    ld hl, TableActionsRouxy
    add hl, bc
    ld a, [hl]
    ld [wHerosAction], a
    ret

; HerosAPeutParler : A, tout juste enfonce, peut-il lancer le script de la personne devant ?
;   Appelee par EssayerParler (script.asm). Sortie : retenue 0 = oui, retenue 1 = non. Modifie A.
;   Un humain : toujours oui (comme avant T31). Rouxy ne parle pas : seules les actions « caresser » et « donner »
;   passent par la personne, dont le script donne la reaction (« Bon chien ! »). Les autres actions n'ont, pour
;   l'instant, aucun effet.
HerosAPeutParler:
    ld a, [wHerosJoue]
    cp HEROS_ROUXY
    jr nz, .oui
    ld a, [wHerosAction]
    cp ACTION_CARESSER
    jr z, .oui
    cp ACTION_DONNER
    jr z, .oui
    scf
    ret
.oui
    and a                       ; retenue a 0
    ret

; La table de A pour Rouxy (doc 23, partie 2.4) : une ligne par cible, [gueule vide, gueule pleine].
TableActionsRouxy:
    db ACTION_CARESSER, ACTION_DONNER       ; CIBLE_PERSONNE
    db ACTION_ABOYER,   ACTION_ABOYER       ; CIBLE_ANIMAL
    db ACTION_ABOYER,   ACTION_ABOYER       ; CIBLE_PORTE
    db ACTION_PRENDRE,  ACTION_PRENDRE      ; CIBLE_OBJET (un 2e objet pose le 1er a la place)
    db ACTION_RENIFLER, ACTION_RENIFLER     ; CIBLE_ODEUR
    db ACTION_CREUSER,  ACTION_CREUSER      ; CIBLE_TERRE
    db ACTION_FLAIRER,  ACTION_POSER        ; CIBLE_RIEN
ASSERT @ - TableActionsRouxy == CIBLE_NB * 2

SECTION "Heros_variables", WRAM0
wHerosJoue:     ds 1    ; HEROS_... : qui est joue (contrat en tete de section)
wHerosGueule:   ds 1    ; l'objet dans la gueule de Rouxy, 0 = rien
wHerosAction:   ds 1    ; ACTION_... : ce que A ferait maintenant (calcule a chaque image d'exploration)
