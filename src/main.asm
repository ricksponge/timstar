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
INCLUDE "gfx.inc"            ; dessins, cartes, palettes (fabrique par tools/dessins.py)
