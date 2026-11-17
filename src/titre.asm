; ============================================================
;  Ecran titre (ticket T32) et mise en route de l'accueil
;  Chantier C (accueil). FICHIER POSE PAR T25 : les routines ci-dessous sont VIDES.
;
;  Il est deja inclus par main.asm : le ticket qui le remplit change le CONTENU des routines (et ajoute les
;  siennes), sans toucher a main.asm, boucle.asm ni materiel.inc, qui sont geles pour tout le jalon 2.
;  Ses variables : une SECTION a lui, a la fin de ce fichier (jamais dans variables.inc). Ses constantes : un
;  fichier .inc a lui, inclus d'ici et de nulle part ailleurs. Sa banque : voir BANQUE_... dans materiel.inc.
;  Ses etiquettes : les lister dans un EXPORT (sans cela rgbasm ne les met pas dans le fichier .sym si rien ne les appelle).
;  Nommer ses sections ROM Titre_xxx (par exemple Titre_banque0) : tools/budget.py les reconnait ainsi.
;  Les trois ecrans de l accueil : T32 (titre.asm), T33 (choix.asm), T34 (prenom.asm). Modele d'ecran plein cadre : fin_mission.asm.
; ============================================================

SECTION "Titre_banque0", ROM0

EXPORT EtatTitre, InitAccueil, EtatDeDepart

; EtatTitre
;   PROVISOIRE T32 : l'ecran titre. Vide : rend la main tout de suite.
;   Entree : aucune (appelee une fois par image tant que l'etat est actif, par EtatCourant).
;   Sortie : retour avec ret ; modifie tout. Le ticket qui l'ecrit change hEtat quand l'ecran est fini.
EtatTitre:
    ret

; InitAccueil
;   PROVISOIRE T32 : initialisation de l'accueil (titre, choix, prenom : tickets T32 a T34). Vide : rien a mettre a zero pour l'instant.
;   Entree : aucune (une fois, au demarrage : ecran eteint, interruptions coupees, avant le premier ChargerEcran).
;   Sortie : retour avec ret ; modifie tout. Met a zero les variables du chantier.
InitAccueil:
    ret

; EtatDeDepart
;   PROVISOIRE T32 : l'etat de depart. Aujourd'hui le jeu reprend ou commence directement en exploration.
;   Entree : aucune (une fois, a la fin de Demarrage, ecran de jeu deja charge, ecran eteint).
;   Sortie : A = l'etat ou le jeu commence (ETAT_EXPLORATION aujourd'hui ; T32 rendra ETAT_TITRE). Modifie AF.
EtatDeDepart:
    ASSERT ETAT_EXPLORATION == 0
    xor a                   ; ETAT_EXPLORATION
    ret
