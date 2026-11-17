; ============================================================
;  Voyage rapide (ticket T54)
;  Chantier M (temps). FICHIER POSE PAR T25 : les routines ci-dessous sont VIDES.
;
;  Il est deja inclus par main.asm : le ticket qui le remplit change le CONTENU des routines (et ajoute les
;  siennes), sans toucher a main.asm, boucle.asm ni materiel.inc, qui sont geles pour tout le jalon 2.
;  Ses variables : une SECTION a lui, a la fin de ce fichier (jamais dans variables.inc). Ses constantes : un
;  fichier .inc a lui, inclus d'ici et de nulle part ailleurs. Sa banque : voir BANQUE_... dans materiel.inc.
;  Ses etiquettes : les lister dans un EXPORT (sans cela rgbasm ne les met pas dans le fichier .sym si rien ne les appelle).
;  Nommer ses sections ROM Voyage_xxx (par exemple Voyage_banque0) : tools/budget.py les reconnait ainsi.
; ============================================================

SECTION "Voyage_banque0", ROM0

; (vide : T54 y ecrit le voyage rapide. Pas d'etat ni d'init propre : InitTemps l'appelle.)
