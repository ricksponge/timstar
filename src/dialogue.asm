; ============================================================
;  La boite de dialogue (ticket T14)
;
;  La boite est dans la couche « fenetre » : 20 x 5 cases, carte $9C00,
;  posee en bas de l'ecran (WY = 104). Le decor n'est jamais touche.
;    rangee 0 : bord du haut (le nom de celui qui parle ira ici, T15)
;    rangees 1 a 3 : les 3 lignes de texte, colonnes 1 a 18 (18 caracteres)
;    rangee 4 : bord du bas (fleche « suite » en colonne 18, T15)
;    colonnes 0 et 19 : bords gauche et droit
;
;  Police : tuiles en memoire video BANQUE 1, des $8000. Le numero de la
;  tuile d'un caractere EST l'octet qui le represente dans les textes
;  (table : donnees/interface/police.txt). Octets $A0-$FF de la banque 1 libres.
;  Les cases de la boite ont l'attribut ATTR_BOITE : palette de decor 7
;  (interface), tuile prise en banque video 1.
;
;  Regle de l'ecran : rien n'ecrit dans la memoire video hors du demarrage
;  (ecran eteint). Tout passe par DemanderCase (file d'ecritures). La
;  fenetre est allumee/eteinte par la fin d'image (interruptions.asm) d'apres hBoite.
;
;  Ces routines peuvent ATTENDRE quelques images (halt) quand la file est
;  pleine ou pour finir de dessiner la boite : elles sont faites pour la
;  boucle du jeu, jamais pour l'interruption.
; ============================================================

DEF BOITE_LIGNE0  EQU 32    ; DemanderCase : ligne 32 + n = rangee n de la carte $9C00
DEF BOITE_COL_MAX EQU 19    ; derniere colonne (bord droit)
DEF ATTR_BOITE    EQU %00001111   ; palette 7 + tuiles de la banque video 1
DEF TUILE_ESPACE  EQU $20

; Y des objets (table fantome) : au-dessus de cette valeur, l'objet touche la boite
; (haut de l'objet = Y - 16, bas = Y - 9 ; la boite commence a l'ecran en 104)
DEF OBJ_Y_SOUS_BOITE EQU BOITE_WY + 9      ; 113
DEF OBJ_Y_CACHE      EQU 96                ; decalage qui envoie l'objet sous le bas de l'ecran

SECTION "VariablesDialogue", HRAM
hBoite: ds 1    ; 1 = boite ouverte (fenetre allumee), 0 = fermee

SECTION "Dialogue", ROM0

; Exportees : T15 s'en sert, et le test les appelle par leur nom (fichier de symboles).
EXPORT InitDialogue, EcrireCaseBoite, OuvrirBoite, FermerBoite, CacherSousBoite
EXPORT AfficherLigne, Tuiles_Police, Tuiles_PoliceFin

; ------------------------------------------------------------
; InitDialogue : au demarrage, ECRAN ETEINT. Charge la police et le cadre
; en banque video 1 ; boite fermee.   Modifie AF, BC, DE, HL.
; ------------------------------------------------------------
InitDialogue:
    xor a
    ldh [hBoite], a
    ld a, 1
    ldh [rVBK], a
    ld hl, Tuiles_Police
    ld de, $8000
    ld bc, Tuiles_PoliceFin - Tuiles_Police
    ld a, BANK(Tuiles_Police)   ; T23 : la police est en banque BANQUE_TUILES_FIXES
    call CopierLointain
    xor a
    ldh [rVBK], a
    ret

; ------------------------------------------------------------
; EcrireCaseBoite : met une tuile dans une case de la boite (via la file).
;   Entree : b = colonne (0-19), c = rangee (0-4), d = tuile (= octet du texte)
;   Sortie : BC, DE, HL rendus intacts. Modifie AF.
;   Si la file est pleine, attend la fin d'image et recommence.
; ------------------------------------------------------------
EcrireCaseBoite:
    push bc
    push de
    push hl                 ; DemanderCase abime HL
    ld a, c
    add BOITE_LIGNE0
    ld c, a
    ld e, ATTR_BOITE
.essai
    call DemanderCase
    jr nc, .fait
    halt                    ; file pleine : la fin d'image en vide 32
    nop
    jr .essai
.fait
    pop hl
    pop de
    pop bc
    ret

; ------------------------------------------------------------
; OuvrirBoite : dessine le cadre et un interieur blanc dans la fenetre, puis
; l'allume. Les personnages sous la boite sont caches. Ne fait rien si elle
; est deja ouverte. Dure 4 a 5 images (100 cases a dessiner, 32 par image) :
; le jeu attend pendant ce temps.   Modifie AF, BC, DE, HL.
; ------------------------------------------------------------
OuvrirBoite:
    ldh a, [hBoite]
    and a
    ret nz
    ld hl, RangeesBoite     ; 3 modeles : haut, milieu, bas (gauche, corps, droite)
    ld c, 0                 ; rangee
.rangee
    ld a, c                 ; modele = 0 pour la rangee 0, 1 pour 1-3, 2 pour la 4
    and a
    jr z, .modele
    ld hl, RangeesBoite + 3
    cp 4
    jr nz, .modele
    ld hl, RangeesBoite + 6
    jr .modele
.modele
    ld b, 0                 ; colonne
    ld d, [hl]              ; bord gauche
    call EcrireCaseBoite
    inc b
    inc hl
    ld d, [hl]              ; corps : 18 fois
.corps
    call EcrireCaseBoite
    inc b
    ld a, b
    cp BOITE_COL_MAX
    jr c, .corps
    inc hl
    ld d, [hl]              ; bord droit (b = 19)
    call EcrireCaseBoite
    inc c
    ld a, c
    cp 5
    jr nz, .rangee
    ; attendre que toute la file soit passee a l'ecran avant d'allumer
.vider
    ldh a, [hFileLec]
    ld b, a
    ldh a, [hFileEcr]
    cp b
    jr z, .pret
    halt
    nop
    jr .vider
.pret
    ld a, 1
    ldh [hBoite], a         ; la fin d'image allume la fenetre
    jr CacherSousBoite

; gauche, corps, droite de chaque modele de rangee
RangeesBoite:
    db TUILE_CADRE_HG, TUILE_CADRE_H, TUILE_CADRE_HD
    db TUILE_CADRE_G,  TUILE_ESPACE,  TUILE_CADRE_D
    db TUILE_CADRE_BG, TUILE_CADRE_B, TUILE_CADRE_BD

; ------------------------------------------------------------
; FermerBoite : eteint la fenetre (a la prochaine fin d'image) et rend les
; personnages caches. Ne fait rien si elle est deja fermee. Modifie AF, BC, HL.
; ------------------------------------------------------------
FermerBoite:
    ldh a, [hBoite]
    and a
    ret z
    xor a
    ldh [hBoite], a
    ld hl, wOAM
    ld b, 40
.objet
    ld a, [hl]
    cp OBJ_Y_SOUS_BOITE + OBJ_Y_CACHE   ; Y >= 209 : objet cache par nous
    jr c, .suivant
    sub OBJ_Y_CACHE
    ld [hl], a
.suivant
    ld a, l
    add 4
    ld l, a
    dec b
    jr nz, .objet
    ret

; ------------------------------------------------------------
; CacherSousBoite : appelee a CHAQUE image par la boucle, apres le calcul des
; personnages. Si la boite est ouverte, tout objet dont le bas touche la boite
; (Y de 113 a 159) est envoye sous l'ecran (Y + 96) ; FermerBoite le remet.
; Sans effet (retour immediat) quand la boite est fermee.  Modifie AF, B, HL.
; ------------------------------------------------------------
CacherSousBoite:
    ldh a, [hBoite]
    and a
    ret z
    ld hl, wOAM
    ld b, 40
.objet
    ld a, [hl]
    cp OBJ_Y_SOUS_BOITE
    jr c, .suivant
    cp 160
    jr nc, .suivant         ; deja hors de l'ecran
    add OBJ_Y_CACHE
    ld [hl], a
.suivant
    ld a, l
    add 4
    ld l, a
    dec b
    jr nz, .objet
    ret

; ------------------------------------------------------------
; AfficherLigne : ecrit une ligne de texte DEJA ENCODE dans la boite.
;   Entree : hl = texte (octets de la police, termine par TXT_FIN = $00),
;            b = ligne 0 a 2
;   Au plus 18 octets sont affiches (le reste est ignore) ; si le texte est
;   plus court, la fin de la ligne est effacee (espaces). Les octets sont
;   affiches tels quels : les codes de controle sont l'affaire de T15.
;   Sortie : hl derriere les octets lus. Modifie AF, BC, DE, HL.
;   La boite doit etre ouverte (sinon on dessine, sans la voir).
; ------------------------------------------------------------
AfficherLigne:
    ld a, b
    inc a
    ld c, a                 ; rangee de la boite = ligne + 1
    ld b, 1                 ; colonne de depart
.lettre
    ld a, [hl]
    and a
    jr z, .bourrage
    inc hl
    ld d, a
    call EcrireCaseBoite
    inc b
    ld a, b
    cp BOITE_COL_MAX
    jr c, .lettre
    ret                     ; 18 caracteres ecrits
.bourrage
    ld d, TUILE_ESPACE
.vide
    ld a, b
    cp BOITE_COL_MAX
    ret nc
    call EcrireCaseBoite
    inc b
    jr .vide

; ============================================================
;  Le dialogue : lire un texte (module « textes », T15), lettre par lettre
;
;  Un texte est une suite de boites (format : tools/textes.py, en tete).
;  LancerTexte ouvre la boite et passe a ETAT_DIALOGUE ; ensuite EtatDialogue
;  (appelee a chaque image par la boucle) fait tout, SANS jamais attendre :
;  quand la file d'ecritures video est pleine, elle reessaie a l'image suivante.
;  Le gendarme ne bouge pas (l'etat ne lit pas la croix). A la fin, le texte
;  ferme la boite et rend la main a ETAT_EXPLORATION.
;
;  Les phases d'une boite (wDlgPhase) :
;    DLG_NETTOIE : on efface la boite (lignes de texte, nom du locuteur, fleche)
;    DLG_ECRIT   : une lettre toutes les wDlgRythme images ; A = tout d'un coup
;    DLG_ATTENTE : boite pleine, la fleche « suite » clignote ; A = suite
;  Apres A : boite suivante (retour a DLG_NETTOIE) ou fermeture.
;
;  Resultat (wDlgResultat) : DLG_EN_COURS, DLG_FINI (texte fini) ou
;  DLG_FINI_CHOIX (fini sur un choix de reponse : le numero choisi est dans wDlgReponse).
;
;  LE CHOIX DE REPONSE (ticket T18)
;  Apres TXT_CHOIX le texte donne : un octet (nombre de reponses, 2 ou 3), puis chaque reponse
;  (16 caracteres au plus) suivie de TXT_FIN. Les reponses s'affichent DANS la boite, une par ligne,
;  le curseur (SYMBOLE_CHOIX) en colonne 1, la reponse en colonnes 2 a 17.
;    - si la question (derniere boite du texte) et les reponses tiennent ensemble dans les 3 lignes
;      (lignes de question + nombre de reponses <= 3), les reponses s'ecrivent juste sous la question,
;      sans attendre : on voit la question et les reponses en meme temps ;
;    - sinon la question reste a l'ecran, la fleche « suite » clignote, et A fait place aux reponses
;      (elles remplacent le texte de la boite ; le nom du locuteur reste en haut).
;  Phase DLG_CHOIX : haut / bas deplacent le curseur (il boucle : sous la derniere reponse on revient
;  a la premiere), A valide, B ne fait rien (on ne peut pas refuser de repondre). Aucun chrono.
;  Le curseur demarre sur la premiere reponse. Pendant DLG_CHOIX_GARDE images apres l'apparition des
;  reponses, les touches sont ignorees (pour qu'un A tape trop vite ne valide pas a l'aveugle).
;  A la validation : wDlgReponse = 0, 1 ou 2 ; wDlgResultat = DLG_FINI_CHOIX ; la boite se ferme.
;
;  RELIRE (ticket T68)
;  B remonte d'une boite (phases DLG_ECRIT, DLG_ATTENTE et DLG_CHOIX), A redescend. Rien n'est copie : le
;  texte est en ROM, on garde seulement ou commencait chaque boite lue (wDlgHist : DLG_HIST_NB places de
;  2 octets, une de plus que les 3 boites precedentes d'un texte de 4 boites). Remonter relit le texte
;  tel quel, boite pleine d'un coup (sans la lenteur ni les pauses), et rien d'autre.
;  AUCUNE CONSEQUENCE REJOUEE : ce fichier ne touche ni drapeau, ni mission, ni objet, ni wDlgResultat,
;  ni wDlgReponse (seul DlgChoix valide les ecrit, une seule fois, et ferme la boite). Les consequences
;  sont des commandes de SCRIPT, lues apres la fin du dialogue (DLG_FINI) : un texte n'en a pas.
;  Apres la reponse a une question la boite est fermee : on ne peut plus remonter. Pas de remontee avant
;  la premiere boite. Le repere : sur une boite deja lue, le coin bas gauche du cadre montre le symbole B.
;  Le choix sur un ecran a part (question puis reponses) : B revient a la question ; question et
;  reponses ensemble : B remonte a la boite d'avant.
; ============================================================

DEF DLG_RYTHME   EQU 2    ; images par lettre au lancement (1 = tres vite ; 3 = lent)
DEF DLG_CLIGNOTE EQU 16   ; images entre deux changements de la fleche (puissance de 2)
DEF DLG_NOM_MAX  EQU 16   ; caracteres du nom du locuteur (cases 2 a 17 de la rangee 0)

; phases d'une boite
DEF DLG_NETTOIE  EQU 0
DEF DLG_ECRIT    EQU 1
DEF DLG_ATTENTE  EQU 2
DEF DLG_CHOIX    EQU 3      ; les reponses sont a l'ecran, le curseur bouge (T18)

DEF DLG_HIST_NB EQU 4       ; T68 : boites precedentes gardees (3 suffisent : un texte a 4 boites au plus)

DEF DLG_CHOIX_GARDE EQU 10  ; images pendant lesquelles les touches sont ignorees a l'apparition des reponses

; T104 : LES PAGES DE LA FIN NE SE SAUTENT PAS. Pour la fin du jeu et l'etoile (fin douce, lettre, tresor), A et B sont ignores le temps de
; LIRE : tant que la page s'ecrit, puis FIN_GARDE_PAGE images apres qu'elle est pleine (environ une seconde). Le reste du jeu n'est pas touche :
; wFinGarde vaut 0 partout ailleurs. L'octet wFinGarde sert a trois choses, jamais ensemble :
;   FIN_GARDE_ECRIT  (255)  une page de la fin est en train de s'ecrire (DlgEcrit ignore A et B) ;
;   1 a FIN_GARDE_ARRIVEE   le compte a rebours : DlgAttente (apres l'ecriture), P6TouchesTresor (page du tresor), EssayerParler (devant l'etoile) ;
;   0                       rien : le jeu normal.
DEF FIN_GARDE_ECRIT   EQU 255
DEF FIN_GARDE_PAGE    EQU 60    ; images d'attente apres qu'une page est lisible (une seconde)
DEF FIN_GARDE_ARRIVEE EQU 90    ; images, devant l'etoile, avant que A puisse la rejouer (depuis le debut de l'exploration)

; ce qui suit une boite pleine (wDlgSortie)
DEF DLG_SORTIE_SUITE EQU 0   ; une autre boite
DEF DLG_SORTIE_FIN   EQU 1   ; le texte est fini
DEF DLG_SORTIE_CHOIX EQU 2   ; le texte est fini, un choix suit

; resultat du dernier texte (wDlgResultat)
DEF DLG_EN_COURS   EQU 0
DEF DLG_FINI       EQU 1
DEF DLG_FINI_CHOIX EQU 2

SECTION "VariablesTextes", WRAM0
wDlgBanque:    ds 1    ; banque de ROM du texte en cours
wDlgPtr:       ds 2    ; prochain octet a lire
wDlgPhase:     ds 1    ; DLG_NETTOIE, DLG_ECRIT, DLG_ATTENTE
wDlgSortie:    ds 1    ; DLG_SORTIE_... de la boite en cours
wDlgResultat:  ds 1    ; DLG_EN_COURS, DLG_FINI, DLG_FINI_CHOIX
wDlgRythme:    ds 1    ; images par lettre (reglable : remis a DLG_RYTHME a chaque lancement)
wDlgDelai:     ds 1    ; images a attendre avant la prochaine lettre
wDlgRapide:    ds 1    ; 1 = tout afficher d'un coup (A enfonce pendant l'ecriture)
wDlgCol:       ds 1    ; colonne (1-18) de la prochaine case
wDlgLigne:     ds 1    ; ligne de texte (0-2) de la prochaine lettre
wDlgRangee:    ds 1    ; (nettoyage) rangee de la boite (0-4) de la prochaine case
wDlgClignote:  ds 1    ; compteur d'images de la fleche
wDlgFleche:    ds 1    ; 1 = la fleche est a l'ecran, 0 = le bord
wDlgFlecheVoulue: ds 1 ; ce que le clignotement demande
wFinGarde:     ds 1    ; T104 : voir FIN_GARDE_xxx (la fin du jeu : A et B ignores le temps de lire). 0 = jeu normal
wDlgNomLen:    ds 1    ; longueur du nom du locuteur
wDlgNom:       ds DLG_NOM_MAX   ; le nom du locuteur (octets de la police)
wDlgPrenom:    ds 2    ; T34 : prochaine lettre du prenom du heros en cours d'ecriture ({prenom}) ; octet haut a 0 = aucun
; --- le choix de reponse (T18) ---
wDlgReponse:   ds 1    ; numero de la reponse validee (0, 1 ou 2) : lu par `selon`
wChoixNb:      ds 1    ; nombre de reponses (2 ou 3)
wChoixPtr:     ds 2    ; adresse de la premiere reponse (dans la banque du texte)
wChoixLigne:   ds 1    ; ligne de la boite (0-2) de la premiere reponse
wChoixCurseur: ds 1    ; reponse pointee par le curseur (0 a nb - 1)
wChoixGarde:   ds 1    ; images restantes pendant lesquelles les touches sont ignorees
wChoixIdx:     ds 1    ; (ecriture des reponses) numero en cours
; --- relire (T68) ---
wDlgDebut:     ds 2    ; debut (en-tete) de la boite en cours
wDlgHist:      ds DLG_HIST_NB * 2   ; debuts des boites d'avant (la derniere en bas de la pile)
wDlgHistN:     ds 1    ; nombre de boites d'avant
wDlgAvance:    ds 1    ; boites deja lues plus loin que la boite en cours
wDlgRelit:     ds 1    ; 1 = la boite en cours a deja ete lue (repere dans le cadre)

SECTION "DialogueTextes", ROM0

EXPORT LancerTexte, EtatDialogue, wDlgPhase, wDlgSortie, wDlgResultat, wDlgRythme, wDlgFleche
EXPORT wDlgPtr, wDlgBanque, wDlgNomLen
EXPORT wDlgReponse, wChoixNb, wChoixLigne, wChoixCurseur, wChoixGarde
EXPORT wDlgHist, wDlgHistN, wDlgAvance, wDlgRelit, wDlgDebut

; ------------------------------------------------------------
; LireEntreeTexte (T64) : donne la banque et l'adresse du texte numero bc. La table des textes
; (TableTextes) n'est plus en banque 0 : elle est au debut de la premiere banque des textes. Cette routine,
; seule a la lire, va la chercher puis remet la banque d'avant. Appelee par LancerTexte et CofLireTexte.
;   Entree : bc = numero (deja controle : < NB_TEXTES). Sortie : a = banque du texte, hl = adresse du texte.
;   Modifie AF, BC, DE, HL. Doit rester en banque 0 (elle change de banque).
; ------------------------------------------------------------
EXPORT LireEntreeTexte          ; visible dans le fichier .sym (tests)
LireEntreeTexte:
    ld h, b
    ld l, c
    add hl, hl
    add hl, bc                  ; 3 x numero
    ld de, TableTextes
    add hl, de
    ldh a, [hBanque]
    push af                     ; la banque d'avant
    ld a, BANK(TableTextes)
    call ChangerBanque
    ld a, [hli]
    ld e, a                     ; e = la banque du texte
    ld a, [hli]
    ld c, a
    ld a, [hl]
    ld b, a                     ; bc = l'adresse du texte
    pop af
    call ChangerBanque          ; ne change aucun registre
    ld a, e
    ld h, b
    ld l, c
    ret

; ------------------------------------------------------------
; LancerTexte : lance le texte numero bc (TEXTE_... de textes.inc).
;   Entree : bc = numero. Sortie : retenue a 0 = lance ; retenue a 1 = numero
;   inconnu, rien n'est change.   Modifie tout.
; Ouvre la boite (dure 4 a 5 images : le jeu attend, comme OuvrirBoite), arrete le
; gendarme (pose immobile), passe a ETAT_DIALOGUE. A appeler depuis la boucle du jeu.
; Pour lancer un texte plus tard (T16) : ld bc, TEXTE_XXX / call LancerTexte.
; ------------------------------------------------------------
LancerTexte:
    ld a, c
    sub LOW(NB_TEXTES)
    ld a, b
    sbc HIGH(NB_TEXTES)
    jr c, .connu                ; numero < NB_TEXTES
    scf                         ; inconnu : retenue a 1, rien lance
    ret
.connu
    call LireEntreeTexte        ; a = banque du texte, hl = son adresse
    ld [wDlgBanque], a
    ld a, l
    ld [wDlgPtr], a
    ld a, h
    ld [wDlgPtr + 1], a
    ld a, DLG_RYTHME
    ld [wDlgRythme], a
    ld a, DLG_EN_COURS
    ld [wDlgResultat], a
    xor a
    ld [wDlgHistN], a           ; T68 : rien a relire au debut
    ld [wDlgAvance], a
    ld [wDlgRelit], a
    ldh [hImage], a             ; le gendarme se tient immobile pendant tout le dialogue
    ldh [hAnim], a
    call OuvrirBoite
    ldh a, [hBanque]
    push af
    ld a, [wDlgBanque]
    call ChangerBanque
    call DlgLireEntete
    pop af
    call ChangerBanque
    ld a, ETAT_DIALOGUE
    ldh [hEtat], a
    and a                       ; retenue a 0 : lance
    ret

; ------------------------------------------------------------
; EtatDialogue : l'etat « dialogue » (un tour par image). Va chercher la banque du
; texte, travaille, remet la banque d'avant.
; ------------------------------------------------------------
EtatDialogue:
    ldh a, [hBanque]
    push af
    ld a, [wDlgBanque]
    call ChangerBanque
    call DlgTour
    pop af
    jp ChangerBanque

DlgTour:
    ld a, [wDlgPhase]
    cp DLG_ECRIT
    jp z, DlgEcrit
    jp nc, DlgPhaseHaute        ; attente (2) ou choix (3)
    ; DLG_NETTOIE : suite ci-dessous

; Efface la boite : rangee 0 = bord (avec le nom du locuteur), rangees 1 a 3 = espaces,
; puis la fleche (colonne 18, rangee 4) redevient le bord. Un curseur (wDlgRangee, wDlgCol)
; avance case par case ; file pleine = on reprend ici a l'image suivante.
DlgNettoie:
.case
    ld a, [wDlgRangee]
    cp 4
    jr z, .bordBas
    ld d, TUILE_ESPACE
    and a
    jr nz, .ecrire
    call DlgTuileNom            ; rangee 0 : bord ou nom du locuteur
.ecrire
    ld a, [wDlgCol]
    ld b, a
    ld a, [wDlgRangee]
    add BOITE_LIGNE0
    ld c, a
    ld e, ATTR_BOITE
    call DemanderCase
    ret c                       ; file pleine : on reessaiera a la prochaine image
    ld a, [wDlgCol]
    inc a
    ld [wDlgCol], a
    cp BOITE_COL_MAX
    jr c, .case
    ld a, 1
    ld [wDlgCol], a
    ld a, [wDlgRangee]
    inc a
    ld [wDlgRangee], a
    jr .case
.bordBas
    ld b, BOITE_COL_MAX - 1
    ld c, BOITE_LIGNE0 + 4
    ld d, TUILE_CADRE_B
    ld e, ATTR_BOITE
    call DemanderCase
    ret c
    ld a, [wDlgRelit]           ; T68 : coin bas gauche : le symbole B si on relit, le bord sinon
    and a
    ld d, TUILE_CADRE_B
    jr z, .repere
    ld d, SYMBOLE_BOUTON_B
.repere
    ld b, 1
    ld c, BOITE_LIGNE0 + 4
    ld e, ATTR_BOITE
    call DemanderCase
    ret c
    xor a
    ld [wDlgLigne], a
    ld [wDlgDelai], a
    ld [wDlgFleche], a
    ld a, [wDlgRelit]
    ld [wDlgRapide], a          ; on relit : la boite se remplit d'un coup
    ld a, 1
    ld [wDlgCol], a
    ld a, BANQUE_EPISODES       ; T104 : cette boite est-elle une page de la fin ? (scripts_lettre.asm) wFinGarde = FIN_GARDE_ECRIT ou 0
    ld hl, FinGardeDebut
    call AppelLointain
    ld a, DLG_ECRIT
    ld [wDlgPhase], a
    ret

; Tuile de la rangee 0 pour la colonne wDlgCol : le bord, ou le nom du locuteur
; (une espace, le nom, une espace). Sortie : d. Modifie AF, C, DE, HL.
DlgTuileNom:
    ld a, [wDlgNomLen]
    and a
    jr z, .bord
    ld c, a
    ld a, [wDlgCol]
    dec a
    jr z, .espace               ; colonne 1 : espace avant le nom
    dec a                       ; rang de la lettre = colonne - 2
    cp c
    jr c, .lettre
    jr z, .espace               ; juste derriere le nom : espace
.bord
    ld d, TUILE_CADRE_H
    ret
.espace
    ld d, TUILE_ESPACE
    ret
.lettre
    ld e, a
    ld d, 0
    ld hl, wDlgNom
    add hl, de
    ld d, [hl]
    ret

; hl = prochain octet du texte
DlgLirePtr:
    ld a, [wDlgPtr]
    ld l, a
    ld a, [wDlgPtr + 1]
    ld h, a
    ret

; avance le pointeur d'un octet
DlgAvancer:
    ld hl, wDlgPtr
    inc [hl]
    ret nz
    inc hl
    inc [hl]
    ret

; Lit l'en-tete d'une boite (nom du locuteur + TXT_FIN) et se prepare a nettoyer la boite.
; La banque du texte doit etre visible.
DlgLireEntete:
    call DlgLirePtr
    ld a, l                     ; T68 : on retient ou commence cette boite
    ld [wDlgDebut], a
    ld a, h
    ld [wDlgDebut + 1], a
    ld de, wDlgNom
    ld b, 0                     ; longueur
.nom
    ld a, [hli]
    and a                       ; TXT_FIN : fin du nom
    jr z, .fini
    ld c, a
    ld a, b
    cp DLG_NOM_MAX
    jr nc, .nom                 ; nom trop long (l'outil l'interdit) : on ignore le surplus
    ld a, c
    ld [de], a
    inc de
    inc b
    jr .nom
.fini
    ld a, b
    ld [wDlgNomLen], a
    ld a, l
    ld [wDlgPtr], a
    ld a, h
    ld [wDlgPtr + 1], a
    ld a, 1
    ld [wDlgCol], a
    xor a
    ld [wDlgRangee], a
    ld [wDlgPhase], a           ; DLG_NETTOIE
    ld [wDlgPrenom + 1], a      ; pas de prenom en cours
    ret

; Phase DLG_ECRIT : une lettre toutes les wDlgRythme images. A enfonce : on ecrit tout
; d'un coup (wDlgRapide), les pauses sont ignorees ; si la file se remplit, on continue
; a l'image suivante.
DlgEcrit:
    ld a, [wFinGarde]
    and a
    jr nz, .pasA                ; T104 : page de la fin : ni A (tout d'un coup) ni B (fermer) tant qu'elle s'ecrit
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_B, a
    jp nz, DlgFermer            ; T102 : B ferme le dialogue, a n'importe quelle boite
    bit TOUCHE_A, a
    jr z, .pasA
    ld a, 1
    ld [wDlgRapide], a
.pasA
    ld a, [wDlgRapide]
    and a
    jr nz, .octet
    ld a, [wDlgDelai]
    and a
    jr z, .octet
    dec a
    ld [wDlgDelai], a
    ret
.octet
    ; T34 : un prenom est en cours d'ecriture ? ses lettres passent avant la suite du texte
    ld hl, wDlgPrenom
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ld a, h
    and a
    jr z, .texte                ; non
    ld a, [hl]
    and a
    jr nz, .lettre              ; une lettre du prenom
    ld [wDlgPrenom + 1], a      ; fin du prenom : on reprend le texte
.texte
    call DlgLirePtr
    ld a, [hl]
    cp TXT_PRENOM
    jp z, .prenom
    cp TXT_FIN
    jp z, .fin
    cp TXT_ATTENTE
    jp z, .attente
    cp TXT_CHOIX
    jp z, .choix
    cp TXT_LIGNE
    jr z, .ligne
    cp TXT_PAUSE
    jr z, .pause
    ; une lettre
.lettre
    ld d, a
    ld a, [wDlgCol]
    cp BOITE_COL_MAX
    jr nc, .passer              ; deja au bout de la ligne (l'outil l'interdit) : on ignore
    ld b, a
    ld a, [wDlgLigne]
    inc a                       ; rangee de la boite = ligne + 1
    add BOITE_LIGNE0
    ld c, a
    ld e, ATTR_BOITE
    call DemanderCase
    ret c                       ; file pleine : meme lettre a l'image suivante
    ld a, [wDlgCol]
    inc a
    ld [wDlgCol], a
.passer
    ld a, [wDlgPrenom + 1]
    and a
    jr z, .avance               ; lettre du texte
    ld hl, wDlgPrenom           ; lettre du prenom : on avance dans le prenom
    inc [hl]
    jr nz, .apres
    inc hl
    inc [hl]
    jr .apres
.avance
    call DlgAvancer
.apres
    ld a, [wDlgRapide]
    and a
    jr nz, .octet               ; tout d'un coup : lettre suivante tout de suite
    ld a, [wDlgCol]
    and 3
    cp 1
    jr nz, .sansBipVoix
    ld a, BRUIT_CURSEUR         ; petit bip de voix doux pendant la frappe
    call DemanderBruitage
.sansBipVoix
    ld a, [wDlgRythme]
    sub 1
    jr nc, .delai
    xor a
.delai
    ld [wDlgDelai], a
    ret
.ligne
    call DlgAvancer
    ld a, [wDlgLigne]
    inc a
    ld [wDlgLigne], a
    ld a, 1
    ld [wDlgCol], a
    jp .octet                   ; changer de ligne ne prend pas de temps
.pause
    call DlgAvancer             ; le code
    call DlgLirePtr
    ld c, [hl]                  ; n images
    call DlgAvancer             ; le nombre
    ld a, [wDlgRapide]
    and a
    jp nz, .octet               ; tout d'un coup : pas de pause
    ld a, c
    ld [wDlgDelai], a
    ret
.fin
    ld a, DLG_SORTIE_FIN
    jr .pleine
.attente
    ld a, DLG_SORTIE_SUITE
    jr .pleine
.choix
    call DlgLirePtr             ; hl : le code TXT_CHOIX ; derriere lui, le nombre de reponses
    inc hl
    ld a, [hl]
    ld b, a
    ld a, [wDlgLigne]
    inc a                       ; lignes de la question
    add b                       ; + reponses
    cp 4
    jr nc, .choixApres          ; ne tient pas ensemble : la question reste, A fera place aux reponses
    ld a, [wDlgLigne]
    inc a
    ld [wChoixLigne], a         ; les reponses s'ecrivent juste sous la question
    xor a
    ld [wDlgRapide], a
    call DlgAvancer             ; le code TXT_CHOIX
    jp DlgChoixDebut
.choixApres
    ld a, DLG_SORTIE_CHOIX
.pleine
    ld [wDlgSortie], a
    call DlgAvancer             ; le code de fin de boite
    xor a
    ld [wDlgRapide], a
    ld [wDlgClignote], a
    ld [wDlgFleche], a          ; a l'ecran : le bord
    inc a
    ld [wDlgFlecheVoulue], a    ; on veut la fleche tout de suite
    ld a, [wFinGarde]
    and a
    jr z, .sansGarde
    ld a, FIN_GARDE_PAGE        ; T104 : page de la fin pleine : une seconde pour la lire
    ld [wFinGarde], a
.sansGarde
    ld a, DLG_ATTENTE
    ld [wDlgPhase], a
    ret
.prenom
    call DlgAvancer             ; le code TXT_PRENOM
    ld a, [wHerosJoue]
    add a
    ld e, a
    ld d, 0
    ld hl, TablePrenoms
    add hl, de
    ld a, [hli]
    ld [wDlgPrenom], a
    ld a, [hl]
    ld [wDlgPrenom + 1], a      ; adresse du prenom du heros joue (heros.asm)
    jp .octet

; Phase DLG_ATTENTE : la boite est pleine. La fleche change toutes les DLG_CLIGNOTE
; images ; A passe a la boite suivante, ou ferme (retour a l'exploration).
DlgAttente:
    ld a, [wDlgClignote]
    inc a
    ld [wDlgClignote], a
    and DLG_CLIGNOTE - 1
    jr nz, .pasChange
    ld a, [wDlgFlecheVoulue]
    xor 1
    ld [wDlgFlecheVoulue], a
.pasChange
    ld a, [wDlgFlecheVoulue]
    ld hl, wDlgFleche
    cp [hl]
    call nz, DlgEcrireFleche    ; (si la file etait pleine, on reessaie a l'image suivante)
    ld a, [wFinGarde]
    and a
    jr z, .libre
    dec a
    ld [wFinGarde], a           ; T104 : page de la fin : A et B attendent la fin du compte a rebours
    ret
.libre
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_B, a
    jr nz, DlgFermer            ; T102 : B ferme le dialogue, a n'importe quelle boite
    bit TOUCHE_A, a
    ret z
    ld a, BRUIT_VALIDER         ; T61 : on valide la boite
    call DemanderBruitage
    ld a, [wDlgSortie]
    and a                       ; DLG_SORTIE_SUITE ?
    jp z, DlgBoiteSuivante      ; oui : boite suivante
    cp DLG_SORTIE_CHOIX
    jp z, DlgChoixApresA        ; fin sur un choix : les reponses remplacent le texte
; T102 : DlgFermer = fin du dialogue (A sur la derniere boite, ET B a n'importe quelle boite : la 1re, la 2e, la 3e...). B la ferme que la boite
; s'ecrive encore (DLG_ECRIT) ou attende (DLG_ATTENTE). Le script qui a lance le texte reprend a la ligne d'apres, comme apres un A sur la
; derniere boite : `dire X` / `poser DR_LU_..` pose donc son drapeau meme si on a ferme avant la fin. Le choix de reponse (DLG_CHOIX) garde
; le B de T68 (relire) : le nouveau jeu n'en a aucun. Modifie AF, BC, HL.
DlgFermer:
    ld a, DLG_FINI
    ld [wDlgResultat], a
    call FermerBoite
    ld a, ETAT_EXPLORATION
    ldh [hEtat], a
    ret

; Ecrit la fleche (ou le bord) voulue en colonne 18, rangee 4.
DlgEcrireFleche:
    ld a, [wDlgFlecheVoulue]
    ld d, TUILE_CADRE_B
    and a
    jr z, .ecrire
    ld d, TUILE_CADRE_B_SUITE
.ecrire
    ld b, BOITE_COL_MAX - 1
    ld c, BOITE_LIGNE0 + 4
    ld e, ATTR_BOITE
    call DemanderCase
    ret c
    ld a, [wDlgFlecheVoulue]
    ld [wDlgFleche], a
    ret

; ------------------------------------------------------------
;  Le choix de reponse (T18)
; ------------------------------------------------------------

; La question est restee a l'ecran et A vient d'etre tape : on efface la fleche « suite » et les
; reponses prennent la place du texte, des la premiere ligne.
DlgChoixApresA:
    xor a
    ld [wChoixLigne], a
    ld [wDlgFleche], a
    ld [wDlgFlecheVoulue], a
    ld b, BOITE_COL_MAX - 1
    ld c, 4
    ld d, TUILE_CADRE_B
    call EcrireCaseBoite        ; la fleche redevient le bord du bas
    ; on continue ci-dessous

; Ecrit les reponses. Entree : wDlgPtr sur l'octet « nombre de reponses », wChoixLigne = ligne de la
; premiere reponse, wDlgRapide a 0. Les lignes sous les reponses sont effacees. Passe en DLG_CHOIX,
; curseur sur la premiere reponse. Ecrit directement dans la file (peut attendre une image si elle est pleine).
DlgChoixDebut:
    call DlgLirePtr
    ld a, [hli]
    ld [wChoixNb], a
    ld a, l
    ld [wChoixPtr], a
    ld a, h
    ld [wChoixPtr + 1], a
    xor a
    ld [wChoixCurseur], a
    ld [wChoixIdx], a
.reponse                        ; hl = la reponse en cours
    ld a, [wChoixIdx]
    ld b, a
    ld a, [wChoixLigne]
    add b
    ld b, a                     ; ligne de la boite
    ld d, TUILE_ESPACE
    ld a, [wChoixIdx]
    and a
    jr nz, .ecrire
    ld d, SYMBOLE_CHOIX         ; le curseur est sur la premiere
.ecrire
    call DlgEcrireReponse
    ld a, [wChoixIdx]
    inc a
    ld [wChoixIdx], a
    ld b, a
    ld a, [wChoixNb]
    cp b
    jr nz, .reponse
    ; effacer les lignes qui restent sous les reponses (jusqu'a la ligne 2)
    ld a, [wChoixLigne]
    ld hl, wChoixNb
    add [hl]
    ld [wChoixIdx], a           ; premiere ligne a vider
.vider
    ld a, [wChoixIdx]
    cp 3
    jr nc, .fini
    ld b, a
    ld hl, DlgTexteVide
    ld d, TUILE_ESPACE
    call DlgEcrireReponse
    ld hl, wChoixIdx
    inc [hl]
    jr .vider
.fini
    ld a, DLG_CHOIX_GARDE
    ld [wChoixGarde], a
    ld a, DLG_CHOIX
    ld [wDlgPhase], a
    ret

DlgTexteVide:
    db TXT_FIN

; DlgEcrireReponse : hl = reponse (finie par TXT_FIN), b = ligne de la boite (0-2), d = tuile de la
; colonne 1 (curseur ou espace). La reponse va en colonnes 2 a 18, le reste de la ligne est efface.
; Sortie : hl derriere le TXT_FIN. Modifie AF, BC, DE, HL.
DlgEcrireReponse:
    ld a, b
    inc a
    ld c, a                     ; rangee de la boite
    ld b, 1
    call EcrireCaseBoite        ; colonne 1 : le curseur ou une espace
    inc b
.lettre
    ld a, [hl]
    and a
    jr z, .fin
    inc hl
    ld d, a
    call EcrireCaseBoite
    inc b
    ld a, b
    cp BOITE_COL_MAX
    jr c, .lettre
.saute                          ; reponse trop longue (l'outil l'interdit) : on ignore le surplus
    ld a, [hli]
    and a
    jr nz, .saute
    ret
.fin
    inc hl                      ; derriere le TXT_FIN
    ld d, TUILE_ESPACE
.bourrage
    ld a, b
    cp BOITE_COL_MAX
    ret nc
    call EcrireCaseBoite
    inc b
    jr .bourrage

; Appelee par DlgTour quand la phase est 2 ou plus (A = la phase).
DlgPhaseHaute:
    cp DLG_ATTENTE
    jp z, DlgAttente
    ; DLG_CHOIX : suite ci-dessous

; Phase DLG_CHOIX : haut / bas deplacent le curseur (il boucle), A valide, B et les autres touches
; ne font rien. Aucun chrono.
DlgChoix:
    ld a, [wChoixGarde]
    and a
    jr z, .pret
    dec a
    ld [wChoixGarde], a
    ret                         ; juste apparues : on laisse un instant avant d'ecouter les touches
.pret
    ldh a, [hTouchesNouvelles]
    ld b, a
    bit TOUCHE_B, b
    jr nz, .recule             ; T68 : B relit (la reponse n'est pas encore donnee)
    bit TOUCHE_A, b
    jr nz, .valide
    bit TOUCHE_BAS, b
    jr nz, .bas
    bit TOUCHE_HAUT, b
    ret z
    ld a, [wChoixCurseur]       ; haut : la reponse d'avant, ou la derniere si on est sur la premiere
    and a
    jr nz, .pasPremiere
    ld a, [wChoixNb]
.pasPremiere
    dec a
    jr .change
.bas
    ld a, [wChoixCurseur]       ; bas : la reponse d'apres, ou la premiere si on est sur la derniere
    inc a
    ld hl, wChoixNb
    cp [hl]
    jr c, .change
    xor a
.change
    ld b, a
    ld a, BRUIT_CURSEUR         ; BRUITAGES : un tic, une seule fois par appui sur haut ou bas (la demande n'a lieu que sur une touche NOUVELLE)
    call DemanderBruitage
    ld a, b
    push af                     ; le nouveau numero
    ld a, [wChoixCurseur]
    ld d, TUILE_ESPACE
    call DlgCaseCurseur         ; l'ancien curseur s'efface
    pop af
    ld [wChoixCurseur], a
    ld d, SYMBOLE_CHOIX
    jp DlgCaseCurseur           ; le nouveau s'ecrit
.valide
    ld a, BRUIT_VALIDER         ; T61 : on valide la reponse
    call DemanderBruitage
    ld a, [wChoixCurseur]
    ld [wDlgReponse], a
    ld a, DLG_FINI_CHOIX
    ld [wDlgResultat], a
    call FermerBoite
    ld a, ETAT_EXPLORATION
    ldh [hEtat], a
    ret

; T68 : B pendant le choix. Reponses sur un ecran a part (wChoixLigne = 0) : on revient a la question
; (la boite en cours) ; question et reponses ensemble : on remonte a la boite d'avant.
.recule
    ld a, [wChoixLigne]
    and a
    jp nz, DlgBoitePrecedente
    ld hl, wDlgDebut
    ld a, [hli]
    ld [wDlgPtr], a
    ld a, [hl]
    ld [wDlgPtr + 1], a
    jr DlgRelue

; ------------------------------------------------------------
;  Relire (T68). Seul le pointeur du texte et le repere changent : aucune consequence.
; ------------------------------------------------------------

; A redescend : garde le debut de la boite qu'on quitte, puis lit la suivante. Elle est « relue » si on
; etait remonte (wDlgAvance > 0).
DlgBoiteSuivante:
    ld a, [wDlgHistN]
    cp DLG_HIST_NB
    jr nc, .lire                ; pile pleine (impossible : 4 boites au plus) : on n'empile pas
    add a
    ld e, a
    ld d, 0
    ld hl, wDlgHist
    add hl, de
    ld a, [wDlgDebut]
    ld [hli], a
    ld a, [wDlgDebut + 1]
    ld [hl], a
    ld hl, wDlgHistN
    inc [hl]
.lire
    xor a
    ld [wDlgRelit], a
    ld hl, wDlgAvance
    ld a, [hl]
    and a
    jp z, DlgLireEntete         ; boite jamais vue
    dec [hl]
    jr DlgRelue

; B remonte : reprend le debut de la boite d'avant. Rien a faire avant la premiere boite.
DlgBoitePrecedente:
    ld a, [wDlgHistN]
    and a
    ret z
    dec a
    ld [wDlgHistN], a
    add a
    ld e, a
    ld d, 0
    ld hl, wDlgHist
    add hl, de
    ld a, [hli]
    ld [wDlgPtr], a
    ld a, [hl]
    ld [wDlgPtr + 1], a
    ld hl, wDlgAvance
    inc [hl]
DlgRelue:
    ld a, 1
    ld [wDlgRelit], a
    jp DlgLireEntete

; DlgCaseCurseur : A = numero de la reponse, d = tuile -> l'ecrit en colonne 1 de sa ligne.
DlgCaseCurseur:
    ld hl, wChoixLigne
    add [hl]
    inc a                       ; rangee de la boite = ligne + 1
    ld c, a
    ld b, 1
    jp EcrireCaseBoite
