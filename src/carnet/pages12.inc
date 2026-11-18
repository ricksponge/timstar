; ============================================================
;  Pages 1 et 2 du carnet, propres a chaque personnage (ticket T43) : constantes communes aux deux fichiers
;  (src/carnet/page1.asm l'inclut, page2.asm vient apres). Rien ici n'est un octet de cartouche.
;
;  LES PICTOGRAMMES : 16 tuiles de 8 x 8, dans des cases libres de la planche de la police (donnees/interface/police.png,
;  declarees dans police.txt : « symbole pict_xxx »). Le numero de la tuile est l'octet du texte : db "<PICT_PATTE>" ou
;  SYMBOLE_PICT_PATTE. Numeros pris : $2A, $3C a $3E, $40, $5B a $60, $7B a $7F.
;
;  LES TABLES DE DONNEES des pages 2 (banque BANQUE_CARNET). Chaque case dit « quel drapeau la rend vraie » :
;    un numero de drapeau (0 a 253, lu par TesterDrapeau) ; P12_TOUJOURS = toujours acquise ; P12_PAS_ENCORE = aucun
;    drapeau ne la rend vraie AUJOURD'HUI (le contenu de l'aventure n'est pas ecrit : le ticket de contenu y met le
;    numero du drapeau de son episode). Une table se prolonge en ajoutant des lignes, sans toucher au code.
; ============================================================

DEF P12_TOUJOURS   EQU $FF
DEF P12_PAS_ENCORE EQU $FE

DEF PX_DOSSIER     EQU SYMBOLE_PICT_DOSSIER
DEF PX_FLECHE      EQU SYMBOLE_PICT_FLECHE
DEF PX_SUITE       EQU SYMBOLE_PICT_SUITE2
DEF PX_TRUFFE      EQU SYMBOLE_PICT_TRUFFE
DEF PX_CASE_COCHEE EQU SYMBOLE_PICT_CASE_COCHEE
DEF PX_PATTE       EQU SYMBOLE_PICT_PATTE
DEF PX_OS          EQU SYMBOLE_PICT_OS
DEF PX_PERSONNE    EQU SYMBOLE_PICT_PERSONNE
DEF PX_CASE        EQU SYMBOLE_PICT_CASE
DEF PX_ETOILE      EQU SYMBOLE_PICT_ETOILE
DEF PX_LOUPE       EQU SYMBOLE_PICT_LOUPE
DEF PX_CALME       EQU SYMBOLE_PICT_CALME
DEF PX_PLAN        EQU SYMBOLE_PICT_PLAN
DEF PX_VOLUTE      EQU SYMBOLE_PICT_VOLUTE
DEF PX_SEMELLE     EQU SYMBOLE_PICT_SEMELLE
DEF PX_MAISON      EQU SYMBOLE_PICT_MAISON

; Ecrit le pictogramme \1 a la colonne \2, rangee \3 dans wCarnetImage. Modifie AF, DE, HL (BC rendu).
MACRO PICT
    ld a, \1
    ld b, \2
    ld c, \3
    call P12Tuile
ENDM
