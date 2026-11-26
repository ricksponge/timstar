; ============================================================
;  BRIGADE - jeu Game Boy Color, ecrit en assembleur
;  Fichier principal : il ne contient que la liste des modules. GELE apres T25 (jalon 2) : tous les fichiers y sont deja.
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
INCLUDE "textes.inc"         ; table des textes (banque 11) et textes (banques 11 a 20) (fabrique par tools/textes.py)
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
INCLUDE "scripts_missions.inc"  ; UN fichier de script par mission : tous les donnees/scripts/*.asm (fabrique par tools/scripts_missions.py, T84)
INCLUDE "scripts_doudou.asm"  ; mission « Le doudou perdu » (T22), banque BANQUE_SCRIPTS
INCLUDE "scripts_lettre.asm"  ; la lettre cachee des parents (#149), banque BANQUE_SCRIPTS
INCLUDE "donner_objet.asm"    ; commande `donner_objet` (T100)
INCLUDE "relance.asm"         ; commande `relance` : un indice au 3e passage sans avancer (RELANCE)
INCLUDE "scripts_college.asm"  ; le college et les deux maisons de Timothee (T69), banque BANQUE_SCRIPTS_SUITE
INCLUDE "scripts_visite.asm"   ; episode 1 de Timothee, « La visite » (T77), banque BANQUE_SCRIPTS_SUITE
INCLUDE "lecture.asm"          ; lire un panneau : A devant un declencheur mode=a (T69)
INCLUDE "signal.asm"           ; la fleche qui montre ce qu'on peut toucher, apres six secondes sans rien faire (T89)

; --- T25 : les fichiers vides du jalon 2, un par chantier (main.asm est GELE apres T25 : aucune ligne a ajouter) ---
INCLUDE "heros.asm"          ; chantier E : heros variable (T30, T31)
INCLUDE "titre.asm"          ; chantier C : ecran titre, etat de depart (T32)
INCLUDE "choix.asm"          ; chantier C : choix du personnage (T33)
INCLUDE "prenom.asm"         ; chantier C : prenom (T34)
INCLUDE "episode.asm"        ; chantier G : episodes, carton, fin d'episode (T35 a T37)
INCLUDE "changement.asm"     ; chantier D : changement de personnage (T38)
INCLUDE "coffre.asm"         ; chantier I : coffres (T44 a T46)
INCLUDE "hasard.asm"         ; chantier I : le hasard (T44)
INCLUDE "collection.asm"     ; chantier J : collection (T47 a T49)
INCLUDE "croisements.asm"    ; chantier F : les autres heros (T50, T51)
INCLUDE "saisons.asm"        ; chantier M : saisons, moments (T52, T53)
INCLUDE "voyage.asm"         ; chantier M : voyage rapide (T54)
INCLUDE "minijeux.asm"       ; chantier N : cadre des mini-jeux (T55)
INCLUDE "son.asm"            ; chantier S : son (T56, T57)
INCLUDE "bruitages.asm"      ; chantier S : bruitages et musique (T56, T57)
INCLUDE "carnet/page1.asm"   ; chantier K : page 1 du carnet (T43)
INCLUDE "carnet/page2.asm"   ; chantier K : page 2 (T43)
INCLUDE "carnet/page3.asm"   ; chantier K : page 3, carte (T41)
INCLUDE "carnet/page4.asm"   ; chantier K : page 4, collection (T48)
INCLUDE "carnet/page5.asm"   ; chantier K : page 5, episodes (T42)
INCLUDE "carnet/page6.asm"   ; chantier K : page 6, personnages (T40)
