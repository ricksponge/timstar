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

; --- les lieux (projection exacte de la grille 2D euclidienne 6x4) -----------------------------------------------
; Colonnes x=0..5 -> col = 2, 5, 8, 11, 14, 17 (pas de 3) ; rangees y=0..3 -> rang = 3, 6, 9, 12 (pas de 3).
; Tous les ecrans exterieurs apparaissent au fur et a mesure de l'exploration, relies par leurs vraies routes !
DEF MASQUE_VILLAGE EQU (1 << HEROS_GENDARME) | (1 << HEROS_ELEVE)
DEF MASQUE_QUARTIER EQU (1 << HEROS_ELEVE)
CarteTableLieux:
    ; Rangee y=0 (rang 3) : College (x=0), Fresque (x=3)
    CARTE_LIEU MASQUE_QUARTIER, E_MOU_05,   2,  3,  4,  3, CarteNomCollege
    CARTE_LIEU MASQUE_QUARTIER, E_BOURG_11, 11, 3, 13,  3, CarteNomFresque
    ; Rangee y=1 (rang 6) : Rue (x=0), Maman (x=1), T10 (x=2), Grande Rue (x=3), Marche (x=4), Belvedere (x=5)
    CARTE_LIEU MASQUE_QUARTIER, E_MOU_03,   2,  6,  1,  5, CarteNomVide
    CARTE_LIEU MASQUE_QUARTIER, E_MOU_02,   5,  6,  4,  5, CarteNomMaman
    CARTE_LIEU MASQUE_QUARTIER, E_BOURG_12, 8,  6,  8,  5, CarteNomTram
    CARTE_LIEU MASQUE_QUARTIER, E_BOURG_09, 11, 6, 11,  5, CarteNomVide
    CARTE_LIEU MASQUE_QUARTIER, E_BOURG_10, 14, 6, 13,  5, CarteNomMarche
    CARTE_LIEU MASQUE_QUARTIER, E_BOURG_07, 17, 6, 17,  5, CarteNomVide
    ; Rangee y=2 (rang 9) : Papa (x=0), Ecole (x=1), Mairie (x=2), Mail (x=3), Parc (x=4), Etang (x=5)
    CARTE_LIEU MASQUE_QUARTIER, E_MOU_01,   2,  9,  1, 10, CarteNomPapa
    CARTE_LIEU MASQUE_VILLAGE,  E_BOURG_06, 5,  9,  4,  8, CarteNomEcole
    CARTE_LIEU MASQUE_VILLAGE,  E_BOURG_04, 8,  9,  7,  8, CarteNomMairie
    CARTE_LIEU MASQUE_QUARTIER, E_BOURG_08, 11, 9, 11,  8, CarteNomVide
    CARTE_LIEU MASQUE_QUARTIER, E_BOURG_13, 14, 9, 13,  8, CarteNomParc
    CARTE_LIEU MASQUE_QUARTIER, E_BOURG_14, 17, 9, 16,  8, CarteNomEtang
    ; Rangee y=3 (rang 12) : Brigade (x=1), Garage (x=2), Jardins (x=3), Papi (x=4), Piscine (x=5)
    CARTE_LIEU MASQUE_VILLAGE,  E_BOURG_01, 5, 12,  2, 13, CarteNomBrigade
    CARTE_LIEU MASQUE_VILLAGE,  E_BOURG_02, 8, 12,  7, 13, CarteNomRue
    CARTE_LIEU MASQUE_QUARTIER, E_BOURG_05, 11, 12, 11, 13, CarteNomVide
    CARTE_LIEU MASQUE_QUARTIER, E_BOURG_16, 14, 12, 13, 13, CarteNomPapi
    CARTE_LIEU MASQUE_QUARTIER, E_BOURG_15, 17, 12, 16, 13, CarteNomPisc
    db CARTE_FIN

; --- les traits (toutes les liaisons reelles de la carte 2D) -------------------------------------------------------
CarteTableTraits:
    ; Horizontaux y=1 (rang 6)
    CARTE_TRAIT MASQUE_QUARTIER, E_MOU_03,   E_MOU_02,   3,  6, CTS_H, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_MOU_02,   E_BOURG_12, 6,  6, CTS_H, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_BOURG_12, E_BOURG_09, 9,  6, CTS_H, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_BOURG_09, E_BOURG_10, 12, 6, CTS_H, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_BOURG_10, E_BOURG_07, 15, 6, CTS_H, 2
    ; Horizontaux y=2 (rang 9)
    CARTE_TRAIT MASQUE_QUARTIER, E_MOU_01,   E_BOURG_06, 3,  9, CTS_H, 2
    CARTE_TRAIT MASQUE_VILLAGE,  E_BOURG_06, E_BOURG_04, 6,  9, CTS_H, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_BOURG_04, E_BOURG_08, 9,  9, CTS_H, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_BOURG_08, E_BOURG_13, 12, 9, CTS_H, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_BOURG_13, E_BOURG_14, 15, 9, CTS_H, 2
    ; Horizontaux y=3 (rang 12)
    CARTE_TRAIT MASQUE_VILLAGE,  E_BOURG_01, E_BOURG_02, 6, 12, CTS_H, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_BOURG_02, E_BOURG_05, 9, 12, CTS_H, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_BOURG_05, E_BOURG_16, 12, 12, CTS_H, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_BOURG_16, E_BOURG_15, 15, 12, CTS_H, 2
    ; Verticaux
    CARTE_TRAIT MASQUE_QUARTIER, E_MOU_05,   E_MOU_03,   2,  4, CTS_V, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_MOU_03,   E_MOU_01,   2,  7, CTS_V, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_MOU_02,   E_BOURG_06, 5,  7, CTS_V, 2
    CARTE_TRAIT MASQUE_VILLAGE,  E_BOURG_06, E_BOURG_01, 5, 10, CTS_V, 2
    CARTE_TRAIT MASQUE_VILLAGE,  E_BOURG_04, E_BOURG_02, 8, 10, CTS_V, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_BOURG_11, E_BOURG_09, 11, 4, CTS_V, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_BOURG_09, E_BOURG_08, 11, 7, CTS_V, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_BOURG_08, E_BOURG_05, 11, 10, CTS_V, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_BOURG_10, E_BOURG_13, 14, 7, CTS_V, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_BOURG_13, E_BOURG_16, 14, 10, CTS_V, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_BOURG_07, E_BOURG_14, 17, 7, CTS_V, 2
    CARTE_TRAIT MASQUE_QUARTIER, E_BOURG_14, E_BOURG_15, 17, 10, CTS_V, 2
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
    CARTE_DEDANS E_INT_08, E_BOURG_09
    CARTE_DEDANS E_INT_09, E_MOU_02
    CARTE_DEDANS E_INT_10, E_MOU_02
    CARTE_DEDANS E_INT_11, E_MOU_01
    CARTE_DEDANS E_INT_14, E_BOURG_10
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

; --- les noms courts (jamais de debordement) -------------------------------------------------------------------------
CarteNomEcole:    db "Écol", 0
CarteNomMairie:   db "Mair", 0
CarteNomBrigade:  db "Brig.", 0
CarteNomRue:      db "Gar.", 0
CarteNomCollege:  db "Collège", 0
CarteNomPapa:     db "Papa", 0
CarteNomMaman:    db "Mam.", 0
CarteNomFresque:  db "Fresq", 0
CarteNomTram:     db "T10", 0
CarteNomMarche:   db "Marc", 0
CarteNomParc:     db "Parc", 0
CarteNomEtang:    db "Éta", 0
CarteNomPapi:     db "Papi", 0
CarteNomPisc:     db "Pis", 0
CarteNomVide:     db 0
