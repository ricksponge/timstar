; ============================================================
;  Changement de personnage : garder, recharger, point de retour (ticket T38)
;  Chantier D (changement). FICHIER POSE PAR T25 : les routines ci-dessous sont VIDES.
;
;  Il est deja inclus par main.asm : le ticket qui le remplit change le CONTENU des routines (et ajoute les
;  siennes), sans toucher a main.asm, boucle.asm ni materiel.inc, qui sont geles pour tout le jalon 2.
;  Ses variables : une SECTION a lui, a la fin de ce fichier (jamais dans variables.inc). Ses constantes : un
;  fichier .inc a lui, inclus d'ici et de nulle part ailleurs. Sa banque : voir BANQUE_... dans materiel.inc.
;  Ses etiquettes : les lister dans un EXPORT (sans cela rgbasm ne les met pas dans le fichier .sym si rien ne les appelle).
;  Nommer ses sections ROM Changement_xxx (par exemple Changement_banque0) : tools/budget.py les reconnait ainsi.
;  Aucun etat propre : le changement passe par ETAT_TRANSITION et le carnet (page Personnages, T40).
; ============================================================

SECTION "Changement_banque0", ROM0

EXPORT InitChangement

; InitChangement
;   PROVISOIRE T38 : initialisation du changement de personnage. Vide : rien a mettre a zero pour l'instant.
;   Entree : aucune (une fois, au demarrage : ecran eteint, interruptions coupees, avant le premier ChargerEcran).
;   Sortie : retour avec ret ; modifie tout. Met a zero les variables du chantier.
InitChangement:
    ret
