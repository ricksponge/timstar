; ============================================================
;  Constantes du materiel de la console (adresses, bits)
;  Aucun code ici : ce fichier ne produit aucun octet.
; ============================================================

; --- adresses du materiel de la console ---
DEF rP1   EQU $FF00   ; manette
DEF rIF   EQU $FF0F   ; interruptions en attente
DEF rNR52 EQU $FF26   ; son (marche / arret)
DEF rLCDC EQU $FF40   ; reglages de l'ecran
DEF rSCY  EQU $FF42   ; defilement vertical
DEF rSCX  EQU $FF43   ; defilement horizontal
DEF rLY   EQU $FF44   ; ligne en cours de dessin
DEF rDMA  EQU $FF46   ; transfert rapide vers la table des personnages
DEF rVBK  EQU $FF4F   ; banque de memoire video
DEF rBCPS EQU $FF68   ; palettes du decor : position
DEF rBCPD EQU $FF69   ; palettes du decor : donnee
DEF rOCPS EQU $FF6A   ; palettes des personnages : position
DEF rOCPD EQU $FF6B   ; palettes des personnages : donnee
DEF rIE   EQU $FFFF   ; interruptions autorisees
DEF rWY   EQU $FF4A   ; fenetre : ligne ou elle commence (T14)
DEF rWX   EQU $FF4B   ; fenetre : colonne + 7 ou elle commence (T14)

; --- la boite de dialogue, dans la couche « fenetre » (voir dialogue.asm) ---
DEF BOITE_WY EQU 104  ; 13 rangees de cases au-dessus : la boite fait les 5 dernieres
DEF BOITE_WX EQU 7    ; tout a gauche

; --- la puce MBC5 de la cartouche : on lui parle en ecrivant dans la ROM ---
DEF rRAMG   EQU $0000   ; $0A ouvre la memoire de sauvegarde, $00 la ferme
DEF rROMB0  EQU $2000   ; numero de la banque de ROM visible en $4000-$7FFF
DEF rROMB1  EQU $3000   ; 9e bit du numero (toujours 0 : on reste sous 4 Mo)
DEF rRAMB   EQU $4000   ; banque de la memoire de sauvegarde (une seule : 8 Ko)

; --- file d'ecritures video ---
DEF FILE_PAR_IMAGE EQU 32   ; cases ecrites au plus a chaque fin d'image
DEF CARTE_FOND     EQU $9800 ; carte de fond : 32 x 32 cases

DEF TABLE_OAM EQU $FE00   ; table des personnages affichee par la console
DEF OAM_TAILLE EQU 160    ; 40 personnages (objets) de 4 octets

; --- limites de deplacement du gendarme (coin haut-gauche, en pixels) ---
DEF X_MAX EQU 160 - 16
DEF Y_MAX EQU 144 - 16

; --- touches : numero du bit dans hTouches et hTouchesNouvelles ---
; (1 = enfoncee ; la croix dans les 4 bits bas, les boutons dans les 4 bits hauts)
DEF TOUCHE_DROITE EQU 0
DEF TOUCHE_GAUCHE EQU 1
DEF TOUCHE_HAUT   EQU 2
DEF TOUCHE_BAS    EQU 3
DEF TOUCHE_A      EQU 4
DEF TOUCHE_B      EQU 5
DEF TOUCHE_SELECT EQU 6
DEF TOUCHE_START  EQU 7

; --- directions du regard d'un personnage (hDirection) ---
; Numero de ligne dans les tables de poses fabriquees par tools/dessins.py
; (ordre de la constante DIRECTIONS de cet outil : bas, haut, gauche, droite).
DEF DIR_BAS    EQU 0
DEF DIR_HAUT   EQU 1
DEF DIR_GAUCHE EQU 2
DEF DIR_DROITE EQU 3

; --- les etats du jeu (numero = place dans TableEtats, voir boucle.asm) ---
DEF ETAT_EXPLORATION EQU 0
DEF ETAT_DIALOGUE    EQU 1   ; une boite de dialogue est ouverte (dialogue.asm, T15)
DEF ETAT_TRANSITION  EQU 2   ; T09 : fondu, chargement du nouvel ecran, fondu inverse (transition.asm)
DEF ETAT_SCRIPT      EQU 3   ; un script se deroule (script.asm, T16) ; il pilote lui-meme les textes
DEF ETAT_CARNET      EQU 4   ; T20 : le carnet est ouvert (carnet.asm)
DEF ETAT_FIN_MISSION EQU 5   ; T19 : ecran de fin de mission avec appreciation (fin_mission.asm)
DEF ETAT_NB          EQU 6   ; nombre d'etats (boucle.asm le controle par des ASSERT ; les tests lisent ces numeros ici)
; Places reservees, a ecrire dans les tickets suivants (doc 07, section 3) :
;   TITRE
