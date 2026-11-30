; ============================================================
;  La carte du carnet : LES DONNEES (ticket T41). Inclus par page3.asm, en banque BANQUE_CARNET, et de nulle part ailleurs.
;
;  POUR AJOUTER UN LIEU : une ligne CARTE_LIEU, et ses traits (CARTE_TRAIT) vers ses voisins. Rien d'autre :
;  ni numero, ni table de sauts, ni code. Un lieu n'apparait que s'il est DECOUVERT (SVC_LIEUX, voyage.asm) et que le
;  heros joue est dans son masque. Un trait n'apparait que si ses deux bouts le sont.
;
;  LE DESSIN. La page a 20 x 18 cases ; la carte vit dans les rangees 2 a 13 et les colonnes 1 a 18 (le bas est pris
;  par la legende : rangees 15 et 16). Un lieu = UNE case (colonne, rangee). Son nom s'ecrit ou on veut (colonne,
;  rangee du nom) : au-dessus du lieu s'il est en haut, au-dessous s'il est en bas, jamais sur un trait.
;  Les traits laissent UNE case vide a chaque bout (la case du « ! » est a gauche du lieu).
;
;  LES MASQUES : un bit par heros, comme voyage.asm (1 << HEROS_...). Aujourd'hui seul le village du gendarme existe ;
;  la ville (centre, college, quartier, service, parc) s'ajoutera ici, ligne par ligne, quand ses ecrans existeront :
;  les lieux de la ville auront le masque des trois autres heros.
; ============================================================

DEF CL_MASQUE   EQU 0   ; qui voit ce lieu
DEF CL_ECRAN    EQU 1   ; le numero d'ecran (E_...)
DEF CL_COL      EQU 2   ; la case du lieu
DEF CL_RANGEE   EQU 3
DEF CL_NOM_COL  EQU 4   ; ou le nom s'ecrit
DEF CL_NOM_RANG EQU 5
DEF CL_NOM      EQU 6   ; l'adresse du nom (2 octets)
DEF CL_TAILLE   EQU 8
DEF CARTE_FIN   EQU $FF ; ferme chaque table

DEF CT_MASQUE   EQU 0   ; qui voit ce trait
DEF CT_ECRAN_A  EQU 1   ; les deux lieux qu'il relie
DEF CT_ECRAN_B  EQU 2
DEF CT_COL      EQU 3   ; sa premiere case
DEF CT_RANGEE   EQU 4
DEF CT_SENS     EQU 5   ; CTS_H (vers la droite) ou CTS_V (vers le bas)
DEF CT_LONG     EQU 6   ; son nombre de cases
DEF CT_TAILLE   EQU 7
DEF CTS_H       EQU 0
DEF CTS_V       EQU 1

DEF CD_TAILLE   EQU 2   ; un interieur, et le lieu dehors qui le contient
DEF CA_TAILLE   EQU 3   ; un lancement : le heros, le rang de l'episode, l'ecran ou on le lance

MACRO CARTE_LIEU        ; \1 = masque, \2 = ecran, \3 = colonne, \4 = rangee, \5 = colonne du nom, \6 = rangee du nom, \7 = nom
    db \1, \2, \3, \4, \5, \6
    dw \7
ENDM

MACRO CARTE_TRAIT       ; \1 = masque, \2 et \3 = les deux ecrans, \4 = colonne, \5 = rangee, \6 = CTS_H ou CTS_V, \7 = longueur
    db \1, \2, \3, \4, \5, \6, \7
ENDM

MACRO CARTE_DEDANS      ; \1 = l'ecran interieur, \2 = le lieu dehors ou le point clignote quand on est dedans
    db \1, \2
ENDM

MACRO CARTE_LANCEMENT   ; \1 = heros, \2 = rang de l'episode (1 a 32), \3 = l'ecran ou on le lance : le « ! » s'y pose
    db \1, \2, \3
ENDM

; --- les lieux ---------------------------------------------------------------------------------------------------
; Depuis le 25 novembre 2026, Timothee (HEROS_ELEVE) est le seul heros jouable et le village du gendarme est un « village voisin
; a pied » (liaison BOURG-02 est <-> BOURG-16) : le village se voit donc avec le masque du gendarme ET celui de l'eleve.
DEF MASQUE_VILLAGE EQU (1 << HEROS_GENDARME) | (1 << HEROS_ELEVE)
DEF MASQUE_QUARTIER EQU (1 << HEROS_ELEVE)      ; le quartier de Timothee : ni le gendarme ni les autres ne le voient
; Le village du gendarme (les quatre ecrans du bourg), comme la carte de la version 1 :
;       ecole --- mairie
;         |         |
;      brigade --- rue
CarteTableLieux:
    CARTE_LIEU MASQUE_VILLAGE, E_BOURG_06, 5, 5, 3, 4, CarteNomEcole
    CARTE_LIEU MASQUE_VILLAGE, E_BOURG_04, 13, 5, 11, 4, CarteNomMairie
    CARTE_LIEU MASQUE_VILLAGE, E_BOURG_01, 5, 10, 2, 11, CarteNomBrigade
    CARTE_LIEU MASQUE_VILLAGE, E_BOURG_02, 13, 10, 11, 11, CarteNomRue
    ; Le quartier de Timothee (defaut de docs/reprise.md, section 5 : la page disait « Aucun lieu connu » meme a la fin, parce que
    ; AUCUN ecran de l'eleve n'avait de ligne ici). Les memes trois points que le voyage rapide (voyage.asm), hors du village :
    ; le college en haut (rangee 2), les deux maisons en bas (rangee 13), le nom a droite de la case. Seul l'eleve les voit.
    CARTE_LIEU MASQUE_QUARTIER, E_MOU_05, 7, 2, 9, 2, CarteNomCollege
    CARTE_LIEU MASQUE_QUARTIER, E_MOU_01, 3, 13, 5, 13, CarteNomPapa
    CARTE_LIEU MASQUE_QUARTIER, E_MOU_02, 10, 13, 12, 13, CarteNomMaman
    db CARTE_FIN

; --- les traits (les routes) ---------------------------------------------------------------------------------------
CarteTableTraits:
    CARTE_TRAIT MASQUE_VILLAGE, E_BOURG_06, E_BOURG_04, 7, 5, CTS_H, 5
    CARTE_TRAIT MASQUE_VILLAGE, E_BOURG_01, E_BOURG_02, 7, 10, CTS_H, 5
    CARTE_TRAIT MASQUE_VILLAGE, E_BOURG_06, E_BOURG_01, 5, 6, CTS_V, 4
    CARTE_TRAIT MASQUE_VILLAGE, E_BOURG_04, E_BOURG_02, 13, 6, CTS_V, 4
    db CARTE_FIN

; --- les interieurs : dedans, c'est le lieu de la porte qui clignote ----------------------------------------------------
; (les portes de donnees/ecrans : la brigade a deux pieces, l'ecole, la mairie et la boulangerie ont chacune la leur)
CarteTableDedans:
    CARTE_DEDANS E_INT_01, E_BOURG_01
    CARTE_DEDANS E_INT_02, E_BOURG_01
    CARTE_DEDANS E_INT_04, E_BOURG_04
    CARTE_DEDANS E_INT_05, E_BOURG_02
    CARTE_DEDANS E_INT_06, E_BOURG_06
    ; Le quartier de Timothee : dedans, c'est le lieu de la porte qui clignote (chez maman, chez papa, et tout le college : le hall, la cour,
    ; les salles et le CDI ont tous leur porte vers le parvis, MOU-05). La rue (MOU-03) n'a pas de lieu : rien ne clignote.
    CARTE_DEDANS E_INT_07, E_MOU_01
    CARTE_DEDANS E_INT_09, E_MOU_02
    CARTE_DEDANS E_INT_10, E_MOU_02
    CARTE_DEDANS E_INT_11, E_MOU_01
    CARTE_DEDANS E_INT_14, E_BOURG_04
    CARTE_DEDANS E_MOU_06, E_MOU_05
    CARTE_DEDANS E_MOU_07, E_MOU_05
    CARTE_DEDANS E_MOU_08, E_MOU_05
    CARTE_DEDANS E_MOU_09, E_MOU_05
    CARTE_DEDANS E_MOU_10, E_MOU_05
    CARTE_DEDANS E_MOU_11, E_MOU_05
    CARTE_DEDANS E_MOU_12, E_MOU_05
    CARTE_DEDANS E_MOU_13, E_MOU_05
    CARTE_DEDANS E_MOU_14, E_MOU_05
    CARTE_DEDANS E_MOU_15, E_MOU_05
    CARTE_DEDANS E_MOU_16, E_MOU_05
    db CARTE_FIN

; --- le « ! » : ou lancer l'episode suivant ---------------------------------------------------------------------------
; Une ligne par episode dont le lieu de lancement est connu (docs/v2 20 a 23). Un episode sans ligne n'a pas de « ! ».
; Le « ! » est pose a gauche du lieu, seulement quand aucun episode n'est en cours et que le lieu est decouvert.
CarteTableLancements:
    CARTE_LANCEMENT HEROS_GENDARME, 1, E_BOURG_01      ; « Premier jour » : la brigade, le bourg (docs/v2/21, episode 1)
    db CARTE_FIN

; --- les noms (16 caracteres au plus, jamais plus que la place avant le bord droit) ---------------------------------------
CarteNomEcole:    db "École", 0
CarteNomMairie:   db "Mairie", 0
CarteNomBrigade:  db "Brigade", 0
CarteNomRue:      db "Garage", 0
CarteNomCollege:  db "Collège", 0
CarteNomPapa:     db "Papa", 0
CarteNomMaman:    db "Maman", 0
