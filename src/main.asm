; ============================================================
;  BRIGADE - jeu Game Boy Color, ecrit en assembleur
;  Fichier principal : il ne contient que la liste des modules.
;  Un seul objet est assemble ; le Makefile relance l'assemblage
;  des que l'un de ces fichiers change.
; ============================================================

INCLUDE "materiel.inc"       ; adresses et constantes du materiel
INCLUDE "variables.inc"      ; toutes les variables (HRAM et WRAM)
INCLUDE "drapeaux.inc"       ; constantes DR_<NOM> des drapeaux (fabrique par tools/drapeaux.py, T17)
INCLUDE "script.inc"         ; constantes et macros des scripts (T16)
INCLUDE "charmap.inc"        ; table de caracteres de la police (fabrique par tools/police.py)
INCLUDE "interruptions.asm"  ; fin d'image, transfert rapide des personnages
INCLUDE "demarrage.asm"      ; entete et mise en route
INCLUDE "boucle.asm"         ; boucle principale et machine a etats
INCLUDE "touches.asm"        ; la manette
INCLUDE "joueur.asm"         ; deplacement et collisions du gendarme
INCLUDE "perso.asm"          ; table des personnages
INCLUDE "video.asm"         ; file d'ecritures video et palettes (porte d'entree de l'ecran)
INCLUDE "dialogue.asm"      ; boite de dialogue : police, fenetre, ligne de texte (T14)
INCLUDE "copies.asm"         ; copies vers la memoire video
INCLUDE "banques.asm"        ; banques de ROM (+ banque 1 de demonstration)
INCLUDE "constantes.inc"     ; types de collision, premiere tuile des personnages, banques des tuiles (fabrique par tools/dessins.py)
INCLUDE "police.inc"          ; tuiles de la police et du cadre (fabrique par tools/police.py)
INCLUDE "zone_bourg.inc"     ; tuiles et blocs de la zone bourg (fabrique par tools/dessins.py)
INCLUDE "zone_interieur.inc" ; tuiles et blocs de la zone interieur (T10, fabrique par tools/dessins.py)
INCLUDE "persos.inc"         ; tuiles et constantes des personnages (fabrique par tools/dessins.py)
INCLUDE "ecrans.inc"         ; constantes, table des ecrans (banque 0) et ecrans (banques 6 a 8) (fabrique par tools/cartes.py)
INCLUDE "textes.inc"         ; table des textes (banque 0) et textes (banques 11 a 15) (fabrique par tools/textes.py)
INCLUDE "ecran.asm"          ; charger un ecran depuis les donnees (grille, collisions, personnages, palettes)
INCLUDE "jeux_persos.asm"    ; le jeu de tuiles de personnages de chaque ecran (T22)
INCLUDE "drapeaux.asm"       ; drapeaux d'histoire, version provisoire (T12, repris par T17)
INCLUDE "transition.asm"     ; changer d'ecran par les bords, avec fondu (T09)
INCLUDE "script.asm"         ; interpreteur de scripts : etat script, touche A, commandes (T16)
INCLUDE "script_choix.asm"   ; commandes choix, selon, points et points de la mission (T18)
INCLUDE "sauvegarde.asm"      ; sauvegarde en deux copies, commande `sauver`, point de sauvegarde provisoire (T21)
INCLUDE "carnet.asm"          ; carnet : Start, page Missions (T20)
INCLUDE "missions.inc"       ; donnees des missions : TableMissions, M_xxx, textes en banque 1 (fabrique par tools/missions.py, T19)
INCLUDE "missions.asm"       ; mission en cours, etapes, notes, commandes mission / etape / note / fin_mission (T19)
INCLUDE "fin_mission.asm"    ; ecran de fin de mission avec appreciation (T19)
INCLUDE "scripts_bourg.asm"  ; scripts des habitants du bourg (T16), banque BANQUE_SCRIPTS
INCLUDE "scripts_mission_essai.asm"  ; scripts de la mission d'essai « Le panneau tombe » (T19), banque BANQUE_SCRIPTS
INCLUDE "scripts_doudou.asm"  ; mission « Le doudou perdu » (T22), banque BANQUE_SCRIPTS
