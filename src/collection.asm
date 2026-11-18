; ============================================================
;  Collection : objets, tirage du coffre, jetons, page Collection du carnet (tickets T44, T47 a T49)
;  Chantier J (collection).
;
;  CE QUE T44 A ECRIT ICI : la MEMOIRE de la collection (qui a quoi, combien de jetons) et le TIRAGE d'un coffre
;  (un objet jamais obtenu, le compte des rares, un jeton quand la pioche est vide). Les OBJETS eux-memes
;  (TableObjets, TableFamilles, TablePages) viennent de T47 : tools/collection.py les fabrique depuis
;  donnees/collection/objets.txt. On les lit, on ne les refait pas.
;
;  LES REGLES, du doc v2/02 partie 6.4, et les decisions du plan (questions 5, 6 et 8)
;  - Jamais de doublon : on ne tire que parmi les objets que le joueur n'a pas encore.
;  - La collection est COMMUNE aux quatre personnages (question 4) : un seul tableau de bits.
;  - La pioche d'un personnage = ses objets « a tirer » plus les objets communs « a tirer ». Un objet marque
;    « fixe » (badges, trophees) ne sort jamais d'un coffre au hasard.
;  - Rare garanti au premier coffre du personnage, sur demande (coffre d'episode : TIRAGE_RARE_GARANTI) et au plus
;    tard au COFFRE_RARE_LIMITE + 1 e coffre sans rare. Sinon une chance sur huit.
;  - Pioche vide : un jeton (question 5). Le coffre ne retire jamais rien (question 8).
;  - Le « tresor » ne sort jamais d'un coffre au hasard : il est choisi par l'auteur (coffres d'episode et caches).
;  - Aucune division : la Game Boy n'en a pas. On compte les objets possibles, on tire un nombre plus petit que ce
;    compte (hasard.asm), et on avance jusqu'a cet objet.
;
;  CONTRAT POUR LES AUTRES TICKETS (T45 la scene, T46 les trois sortes de coffres, T48 la page du carnet)
;      CollTirage      le tirage d'un coffre. Entree : A = l'avance du compteur du rare (1 d'habitude ; 2 pour une
;                      appreciation de niveau 3, et toujours 2 pour l'eleve et pour Rouxy, qui n'en ont pas),
;                      B = la demande (0, ou TIRAGE_RARE_GARANTI pour un coffre d'episode).
;                      Sortie : A = TIRAGE_OBJET (wCollDernier = le numero de l'objet, wCollRarete = sa rarete,
;                      l'objet est deja marque obtenu) ou A = TIRAGE_JETON (un jeton a ete donne). Modifie tout.
;      CollObtenu      A = un numero d'objet -> NZ s'il est deja obtenu. Modifie AF, BC, HL.
;      CollMarquer     A = un numero d'objet -> le marque obtenu (coffre cache, badge d'episode). Modifie AF, BC, HL.
;      CollJeton       ajoute un jeton (plafond JETONS_MAX). Modifie AF.
;      wCollObtenus    32 octets, un bit par objet : le bit n est l'objet numero n (comme wDrapeaux).
;      wCollJetons     les jetons (0 a JETONS_MAX), communs aux quatre.
;      wCollCoffres    un octet par personnage : le nombre de coffres ouverts.
;      wCollRetard     un octet par personnage : le compteur du rare (remis a 0 des qu'un rare sort).
;
;  SAUVEGARDE. Ces quatre variables sont la memoire vive de ce que src/sauvegarde.inc appelle SVC_COLLECTION
;  (32 octets), SVC_JETONS (1) et SVP_COFFRES (2 par personnage : nombre de coffres, compteur du rare).
;  Depuis T28, ces octets sont lus et ecrits par src/sauvegarde.asm, dans les deux sens, sans rien changer ici.
;  SVP_COFFRES n'est en memoire vive que pour le personnage joue : T38 rechargera les autres au changement.
;
;  Ce fichier est deja inclus par main.asm. Ses variables sont dans sa propre SECTION, a la fin.
;  Ses sections ROM s'appellent Collection_xxx (tools/budget.py les reconnait ainsi).
; ============================================================

; Les constantes des objets (COLL_xxx, OBJET_xxx), fabriquees par tools/collection.py (T47). Elles etaient en bas de
; ce fichier ; elles passent EN HAUT parce que le code ci-dessous les lit, et que rgbasm veut une constante definie
; avant son premier usage. Aucun octet n'en sort. Les DONNEES (TableObjets...) restent a la fin : elles ouvrent une
; autre section.
INCLUDE "collection.inc"

; Le tirage lit les quatre premiers champs d'un enregistrement de TableObjets a la suite : si T47 change l'ordre,
; l'assemblage s'arrete ici au lieu de tirer n'importe quoi.
ASSERT COLL_REC_FAMILLE == 0
ASSERT COLL_REC_RARETE == COLL_REC_FAMILLE + 1
ASSERT COLL_REC_PERSO == COLL_REC_RARETE + 1
ASSERT COLL_REC_TIRAGE == COLL_REC_PERSO + 1
ASSERT COLL_NB <= 255, "le tirage compte les objets dans un seul octet"
ASSERT COLL_MAX == 256, "la collection tient dans 32 octets de sauvegarde (SVC_COLLECTION)"

; Les quatre personnages de la collection (T47) et les quatre heros du jeu (heros.asm) sont numerotes pareil :
; wHerosJoue sert donc directement de numero de personnage et de place dans wCollCoffres.
ASSERT COLL_PERSO_GENDARME == HEROS_GENDARME
ASSERT COLL_PERSO_ELEVE == HEROS_ELEVE
ASSERT COLL_PERSO_EDUCATRICE == HEROS_EDUCATRICE
ASSERT COLL_PERSO_ROUXY == HEROS_ROUXY
ASSERT COLL_PERSO_COMMUN == HEROS_NB

DEF COLL_AUCUN          EQU $FF ; wCollDernier : aucun objet (le coffre a donne un jeton)
DEF COLL_BITS           EQU 32  ; la taille de wCollObtenus : 256 objets, un bit chacun
DEF JETONS_MAX          EQU 99  ; les jetons vont de 0 a 99 (doc 02, partie 6.4)
DEF COFFRE_RARE_LIMITE  EQU 4   ; 4 coffres comptes sans rare : le suivant (le 5e) en donne un a coup sur
DEF COFFRE_CHANCE_RARE  EQU 7   ; sinon une chance sur huit : les 3 bits bas du hasard a zero
DEF TIRAGE_OBJET        EQU 0   ; sortie de CollTirage : un objet (wCollDernier)
DEF TIRAGE_JETON        EQU 1   ; sortie de CollTirage : un jeton
DEF TIRAGE_RARE_GARANTI EQU $80 ; entree de CollTirage (le bit haut du registre B) : rare garanti (coffre d'episode)

; Le compteur du rare se remet a zero avec la rarete rare, et l'autre rarete s'obtient par un XOR : ces deux
; numeros doivent donc rester 0 et 1.
ASSERT COLL_RARE_COURANT == 0
ASSERT COLL_RARE_RARE == 1

SECTION "Collection_banque0", ROM0

EXPORT InitCollection, CollTirage, CollObtenu, CollMarquer, CollJeton
EXPORT wCollObtenus, wCollJetons, wCollCoffres, wCollRetard, wCollDernier, wCollRarete

; InitCollection
;   Partie neuve : personne n'a rien, aucun jeton, aucun coffre, et la graine du hasard est posee.
;   Entree : aucune (une fois, au demarrage : ecran eteint, interruptions coupees, avant le premier ChargerEcran).
;   Sortie : retour avec ret ; modifie tout.
;   C'est elle qui seme le hasard (HasardSemer, hasard.asm) : InitCoffre (coffre.asm) n'a rien a faire pour cela.
InitCollection:
    ld hl, wCollObtenus
    ld b, COLL_BITS + 1 + 2 * HEROS_NB + 2   ; les bits, les jetons, les deux compteurs, le dernier objet
    xor a
.vider
    ld [hli], a
    dec b
    jr nz, .vider
    ld a, COLL_AUCUN
    ld [wCollDernier], a
    ld [wCollRarete], a
    call InitCarnetPage4        ; T48 : les tuiles et la memoire de la page Collection du carnet
    jp HasardSemer

; CollTirage : le tirage d'un coffre (voir le CONTRAT en tete de fichier).
;   Entree : A = l'avance du compteur du rare (1 ou 2), B = la demande (TIRAGE_RARE_GARANTI ou 0).
;   Sortie : A = TIRAGE_OBJET ou TIRAGE_JETON. Modifie tout.
;   Le travail se fait en banque BANQUE_COLLECTION (il lit TableObjets) : on y va par AppelLointain, qui ne rend
;   aucun registre ; le resultat passe donc par wCollDernier.
CollTirage:
    ld [wCollAvance], a
    ld a, b
    ld [wCollDemande], a
    ld a, BANQUE_COLLECTION
    ld hl, CollTirageLointain
    call AppelLointain
    ld a, [wCollDernier]
    cp COLL_AUCUN
    ld a, TIRAGE_JETON
    ret z
    ld a, TIRAGE_OBJET
    ret

; CollObtenu : A = numero d'objet -> NZ s'il est deja obtenu, Z sinon. Modifie AF, BC, HL.
CollObtenu:
    call CollAdresseObjet
    ld a, [hl]
    and b
    ret

; CollMarquer : A = numero d'objet -> le marque obtenu. Modifie AF, BC, HL.
CollMarquer:
    call CollAdresseObjet
    ld a, [hl]
    or b
    ld [hl], a
    ret

; CollJeton : ajoute un jeton, sans depasser JETONS_MAX. Modifie AF.
CollJeton:
    ld a, [wCollJetons]
    cp JETONS_MAX
    ret nc
    inc a
    ld [wCollJetons], a
    ret

; CollAdresseObjet : A = numero -> HL = l'octet de wCollObtenus qui le contient, B = le masque de son bit.
;   Modifie AF, C, HL. Meme facon de faire que AdresseDrapeau (drapeaux.asm).
CollAdresseObjet:
    ld c, a
    srl a
    srl a
    srl a                       ; numero / 8 : l'octet
    ld hl, wCollObtenus
    add l
    ld l, a
    jr nc, .ok
    inc h
.ok
    ld a, c
    and 7                       ; le bit dans l'octet
    ld b, 1
.decaler
    ret z
    sla b
    dec a
    jr .decaler

; CollIndexHeros : HL = HL + le numero du heros joue (un octet par personnage). Modifie AF, HL.
CollIndexHeros:
    ld a, [wHerosJoue]
    add l
    ld l, a
    ret nc
    inc h
    ret

; ============================================================
;  Le tirage, en banque BANQUE_COLLECTION : il lit TableObjets, qui est dans cette banque.
; ============================================================

SECTION "Collection_tirage", ROMX, BANK[BANQUE_COLLECTION]

EXPORT CollTirageLointain, CollCompter, CollChoisir

; CollTirageLointain : le corps du tirage. Appelee par CollTirage (banque 0), banque BANQUE_COLLECTION visible.
;   Entree : wCollAvance, wCollDemande, wHerosJoue.
;   Sortie : wCollDernier = le numero de l'objet (deja marque obtenu) et wCollRarete = sa rarete, ou
;            wCollDernier = COLL_AUCUN et un jeton de plus. Modifie tout.
CollTirageLointain:
    ld a, COLL_AUCUN
    ld [wCollDernier], a
    ld [wCollRarete], a

    ; 1. Rare, ou courant ?
    ld a, [wCollDemande]
    and TIRAGE_RARE_GARANTI
    jr nz, .rare                    ; coffre d'episode : rare garanti
    ld hl, wCollCoffres
    call CollIndexHeros
    ld a, [hl]
    and a
    jr z, .rare                     ; premier coffre de ce personnage : rare garanti
    ld hl, wCollRetard
    call CollIndexHeros
    ld a, [hl]
    cp COFFRE_RARE_LIMITE
    jr nc, .rare                    ; trop de coffres sans rare : rare garanti
    call HasardProchain
    and COFFRE_CHANCE_RARE
    jr z, .rare                     ; une chance sur huit
    ld a, COLL_RARE_COURANT
    jr .voulue
.rare
    ld a, COLL_RARE_RARE
.voulue
    ld [wCollVoulue], a

    ; 2. Combien d'objets de cette rarete peut-il encore avoir ? Aucun : on prend l'autre rarete (la pioche n'est
    ;    pas vide pour autant). Aucun non plus : la pioche est vide, c'est un jeton.
    call CollCompter
    and a
    jr nz, .tirer
    ld a, [wCollVoulue]
    xor 1                           ; courant <-> rare
    ld [wCollVoulue], a
    call CollCompter
    and a
    jr z, .jeton

    ; 3. Un nombre au hasard plus petit que ce compte, puis on avance jusqu'a cet objet.
.tirer
    call HasardSousBorne
    call CollChoisir
    cp COLL_AUCUN
    jr z, .jeton                    ; ne doit jamais arriver : filet de securite
    ld [wCollDernier], a
    call CollMarquer
    ld a, [wCollVoulue]
    ld [wCollRarete], a
    call CollCoffreDePlus
    ; 4. Le compteur du rare : remis a zero par un rare, sinon il avance de wCollAvance (sans deborder).
    ld hl, wCollRetard
    call CollIndexHeros
    ld a, [wCollRarete]
    cp COLL_RARE_RARE
    jr nz, .retarder
    ld [hl], 0
    ret
.retarder
    ld a, [wCollAvance]
    add a, [hl]
    jr nc, .ranger
    ld a, 255
.ranger
    ld [hl], a
    ret

    ; La pioche est vide : un jeton. Le coffre compte quand meme, mais le compteur du rare ne bouge pas (il n'y a
    ; plus rien a attendre).
.jeton
    call CollJeton
    jp CollCoffreDePlus

; CollCoffreDePlus : un coffre de plus pour le heros joue (il s'arrete a 255). Modifie AF, HL.
CollCoffreDePlus:
    ld hl, wCollCoffres
    call CollIndexHeros
    ld a, [hl]
    inc a
    ret z                           ; 255 coffres : on n'en compte pas plus
    ld [hl], a
    ret

; CollCandidat : cet objet peut-il sortir du coffre maintenant ?
;   Entree : HL = le debut de son enregistrement dans TableObjets, C = son numero, wCollVoulue = la rarete voulue.
;   Sortie : retenue 1 = oui. Garde HL, B et C (CollCompter compte dans B) ; modifie AF, DE.
CollCandidat:
    push hl
    inc hl                          ; COLL_REC_RARETE
    ld a, [hli]
    ld e, a                         ; e = la rarete de l'objet (hl -> le personnage)
    ld a, [wCollVoulue]
    cp e
    jr nz, .non
    ld a, [hli]
    ld e, a                         ; e = son personnage (hl -> « a tirer »)
    ld a, [hl]
    and a
    jr z, .non                      ; objet « fixe » (badge, trophee) : jamais au hasard
    ld a, e
    cp COLL_PERSO_COMMUN
    jr z, .a_lui                    ; un objet commun est dans la pioche des quatre
    ld d, a
    ld a, [wHerosJoue]
    cp d
    jr nz, .non
.a_lui
    push bc
    ld a, c
    call CollObtenu                 ; NZ = deja obtenu
    pop bc
    jr nz, .non
    pop hl
    scf                             ; retenue 1 : il peut sortir
    ret
.non
    pop hl
    xor a                           ; retenue 0
    ret

; CollCompter : combien d'objets peuvent sortir du coffre maintenant (rarete wCollVoulue) ?
;   Sortie : A = le nombre, de 0 a COLL_NB. Modifie tout.
CollCompter:
    ld hl, TableObjets
    ld bc, 0                        ; b = le compte, c = le numero de l'objet
.boucle
    call CollCandidat
    jr nc, .suivant
    inc b
.suivant
    ld de, COLL_REC_TAILLE
    add hl, de
    inc c
    ld a, c
    cp COLL_NB
    jr nz, .boucle
    ld a, b
    ret

; CollChoisir : le numero du N-ieme objet qui peut sortir (N = 0 pour le premier).
;   Entree : A = N, plus petit que le compte rendu par CollCompter.
;   Sortie : A = le numero de l'objet, ou COLL_AUCUN si N est trop grand. Modifie tout.
CollChoisir:
    ld [wCollIndex], a
    ld hl, TableObjets
    ld c, 0
.boucle
    call CollCandidat
    jr nc, .suivant
    ld a, [wCollIndex]
    and a
    jr z, .trouve
    dec a
    ld [wCollIndex], a
.suivant
    ld de, COLL_REC_TAILLE
    add hl, de
    inc c
    ld a, c
    cp COLL_NB
    jr nz, .boucle
    ld a, COLL_AUCUN
    ret
.trouve
    ld a, c
    ret

; ============================================================
;  Les variables du chantier (jamais dans variables.inc).
;  Les six premieres sont la memoire vive de la sauvegarde (SVC_COLLECTION, SVC_JETONS, SVP_COFFRES) : InitCollection
;  les vide d'un coup, dans cet ordre, en comptant leurs octets. Ne pas en changer l'ordre sans la relire.
; ============================================================

SECTION "VariablesCollection", WRAM0

wCollObtenus:   ds COLL_BITS        ; 256 objets, un bit chacun : le bit n = l'objet n (SVC_COLLECTION)
wCollJetons:    ds 1                ; les jetons, 0 a JETONS_MAX, communs aux quatre (SVC_JETONS)
wCollCoffres:   ds HEROS_NB         ; par personnage : le nombre de coffres ouverts (SVP_COFFRES, 1er octet)
wCollRetard:    ds HEROS_NB         ; par personnage : le compteur du rare (SVP_COFFRES, 2e octet)
wCollDernier:   ds 1                ; le dernier objet tire, ou COLL_AUCUN (T45 l'affiche)
wCollRarete:    ds 1                ; sa rarete (T45 : le jingle et l'eclat)
; ce qui suit ne se garde pas : ce sont les papiers de brouillon du tirage
wCollAvance:    ds 1                ; l'avance demandee pour le compteur du rare
wCollDemande:   ds 1                ; la demande (TIRAGE_RARE_GARANTI)
wCollVoulue:    ds 1                ; la rarete que l'on cherche
wCollIndex:     ds 1                ; le rang de l'objet tire, pendant que l'on avance jusqu'a lui

; ---- T47 : les donnees des objets (fabriquees par tools/collection.py depuis donnees/collection/objets.txt) ----
; collection_donnees.inc : TableObjets, TableFamilles, TablePages, en banque BANQUE_COLLECTION (section
; Collection_donnees). Cette ligne reste a la FIN du fichier : elle ouvre une autre section.
INCLUDE "collection_donnees.inc"

; ---- T49 : porter un accessoire, en couleurs (src/accessoire.asm : ses sections, ses variables, son contrat) ----
; Les donnees (TableAccessoires, TableTenues) viennent de la ligne ci-dessus. Cette ligne reste la derniere du fichier.
INCLUDE "accessoire.asm"
