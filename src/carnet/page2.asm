; ============================================================
;  Carnet, page 2 A moi (propre au personnage : indices, reperes, fiches, odeurs) (ticket T43)
;  Chantier K (carnet). FICHIER POSE PAR T25 : les routines ci-dessous sont VIDES.
;
;  Il est deja inclus par main.asm : le ticket qui le remplit change le CONTENU des routines (et ajoute les
;  siennes), sans toucher a main.asm, boucle.asm ni materiel.inc, qui sont geles pour tout le jalon 2.
;  Ses variables : une SECTION a lui, a la fin de ce fichier (jamais dans variables.inc). Ses constantes : un
;  fichier .inc a lui, inclus d'ici et de nulle part ailleurs. Sa banque : voir BANQUE_... dans materiel.inc.
;  Ses etiquettes : les lister dans un EXPORT (sans cela rgbasm ne les met pas dans le fichier .sym si rien ne les appelle).
;  Nommer ses sections ROM CarnetPage2_xxx (par exemple CarnetPage2_banque0) : tools/budget.py les reconnait ainsi.
;  Le tableau des pages (TablePagesCarnet, carnet.asm) et CARNET_NB_PAGES sont ecrits par T39 : ce fichier n'y est pas encore branche.
; ============================================================

SECTION "CarnetPage2_banque0", ROM0

EXPORT CarnetPage2

; CarnetPage2
;   PROVISOIRE T43 : composer page 2 A moi (propre au personnage : indices, reperes, fiches, odeurs). Vide : la page reste un cadre blanc.
;   Entree : le tampon wCarnetImage vient d'etre rempli par CarnetFond (cadre et fond blanc) ; wCarnetPage = la page. Appelee par CarnetComposer (carnet.asm).
;   Sortie : retour avec ret ; modifie tout ; ecrit seulement dans wCarnetImage (jamais en memoire video).
CarnetPage2:
    ret
