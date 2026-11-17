; ============================================================
;  Collection : objets, page Collection du carnet, recompenses (tickets T47 a T49)
;  Chantier J (collection). FICHIER POSE PAR T25 : les routines ci-dessous sont VIDES.
;
;  Il est deja inclus par main.asm : le ticket qui le remplit change le CONTENU des routines (et ajoute les
;  siennes), sans toucher a main.asm, boucle.asm ni materiel.inc, qui sont geles pour tout le jalon 2.
;  Ses variables : une SECTION a lui, a la fin de ce fichier (jamais dans variables.inc). Ses constantes : un
;  fichier .inc a lui, inclus d'ici et de nulle part ailleurs. Sa banque : voir BANQUE_... dans materiel.inc.
;  Ses etiquettes : les lister dans un EXPORT (sans cela rgbasm ne les met pas dans le fichier .sym si rien ne les appelle).
;  Nommer ses sections ROM Collection_xxx (par exemple Collection_banque0) : tools/budget.py les reconnait ainsi.
; ============================================================

SECTION "Collection_banque0", ROM0

EXPORT InitCollection

; InitCollection
;   PROVISOIRE T48 : initialisation de la collection. Vide : rien a mettre a zero pour l'instant.
;   Entree : aucune (une fois, au demarrage : ecran eteint, interruptions coupees, avant le premier ChargerEcran).
;   Sortie : retour avec ret ; modifie tout. Met a zero les variables du chantier.
InitCollection:
    ret

; ---- T47 : les objets a collectionner (fabriques par tools/collection.py depuis donnees/collection/objets.txt) ----
; collection.inc : les constantes seules (COLL_xxx, OBJET_xxx) ; collection_donnees.inc : TableObjets, TableFamilles,
; TablePages, en banque BANQUE_COLLECTION (section Collection_donnees). Ces deux lignes restent a la FIN du fichier :
; le second fichier ouvre une autre section.
INCLUDE "collection.inc"
INCLUDE "collection_donnees.inc"
