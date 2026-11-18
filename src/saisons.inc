; ============================================================
;  Les numeros des saisons et des moments (T52). SEUL ENDROIT : le jeu, l'outil tools/saisons.py et les tests
;  les lisent ici. Un numero ne change plus une fois pris : `saison N` et `moment N` des scripts les utilisent.
; ============================================================

; les saisons (commande `saison N`, octet SVP_SAISON de la sauvegarde). 0 = la palette de reference : celle de
; donnees/palettes.txt, sans aucun changement (c'est aussi la valeur d'une partie neuve : « tout se joue en automne »).
DEF SAISON_AUTOMNE   EQU 0
DEF SAISON_HIVER     EQU 1
DEF SAISON_PRINTEMPS EQU 2
DEF SAISON_ETE       EQU 3
DEF SAISON_NB        EQU 4

; les moments (commande `moment N`, octet SVP_SAISON + 1). 0 a 2 sont ceux de la table de presence
; (CRO_MATIN, CRO_JOUR, CRO_SOIR de croisements.asm : memes valeurs, verifiees dans saisons.asm). 3 est AJOUTE par T52 :
; la nuit n'a pas de ligne dans la table de presence (personne n'y est croise).
; Palettes : matin et jour = les palettes de jour ; soir et nuit = leur propre jeu (donnees/saisons/moments.txt).
DEF MOMENT_MATIN EQU 0
DEF MOMENT_JOUR  EQU 1
DEF MOMENT_SOIR  EQU 2
DEF MOMENT_NUIT  EQU 3
DEF MOMENT_NB    EQU 4
