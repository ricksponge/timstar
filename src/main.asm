; ============================================================
;  BRIGADE - jeu Game Boy Color, ecrit en assembleur
;  Fichier principal : il ne contient que la liste des modules.
;  Un seul objet est assemble ; le Makefile relance l'assemblage
;  des que l'un de ces fichiers change.
; ============================================================

INCLUDE "materiel.inc"       ; adresses et constantes du materiel
INCLUDE "variables.inc"      ; toutes les variables (HRAM et WRAM)
INCLUDE "interruptions.asm"  ; fin d'image, transfert rapide des personnages
INCLUDE "demarrage.asm"      ; entete et mise en route
INCLUDE "boucle.asm"         ; boucle principale et machine a etats
INCLUDE "touches.asm"        ; la manette
INCLUDE "joueur.asm"         ; deplacement et collisions du gendarme
INCLUDE "perso.asm"          ; table des personnages
INCLUDE "video.asm"         ; file d'ecritures video et palettes (porte d'entree de l'ecran)
INCLUDE "copies.asm"         ; copies vers la memoire video
INCLUDE "banques.asm"        ; banques de ROM (+ banque 1 de demonstration)
INCLUDE "constantes.inc"     ; types de collision, premiere tuile des personnages (fabrique par tools/dessins.py)
INCLUDE "zone_bourg.inc"     ; tuiles et blocs de la zone bourg (fabrique par tools/dessins.py)
INCLUDE "persos.inc"         ; tuiles et constantes des personnages (fabrique par tools/dessins.py)
INCLUDE "ecrans.inc"         ; constantes, table des ecrans (banque 0) et ecrans (banques 6 a 8) (fabrique par tools/cartes.py)
INCLUDE "ecran_depart.inc"   ; tables de l'ecran affiche au demarrage, palettes (TRANSITOIRE : fabrique par tools/cartes.py, disparait avec T07)
