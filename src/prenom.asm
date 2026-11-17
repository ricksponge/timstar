; ============================================================
;  Saisie du prenom (ticket T34)
;  Chantier C (accueil). FICHIER POSE PAR T25 : les routines ci-dessous sont VIDES.
;
;  Il est deja inclus par main.asm : le ticket qui le remplit change le CONTENU des routines (et ajoute les
;  siennes), sans toucher a main.asm, boucle.asm ni materiel.inc, qui sont geles pour tout le jalon 2.
;  Ses variables : une SECTION a lui, a la fin de ce fichier (jamais dans variables.inc). Ses constantes : un
;  fichier .inc a lui, inclus d'ici et de nulle part ailleurs. Sa banque : voir BANQUE_... dans materiel.inc.
;  Ses etiquettes : les lister dans un EXPORT (sans cela rgbasm ne les met pas dans le fichier .sym si rien ne les appelle).
;  Nommer ses sections ROM Prenom_xxx (par exemple Prenom_banque0) : tools/budget.py les reconnait ainsi.
; ============================================================

SECTION "Prenom_banque0", ROM0

EXPORT EtatPrenom

; EtatPrenom
;   PROVISOIRE T34 : la saisie du prenom (1 a 8 lettres). Vide : rend la main tout de suite.
;   Entree : aucune (appelee une fois par image tant que l'etat est actif, par EtatCourant).
;   Sortie : retour avec ret ; modifie tout. Le ticket qui l'ecrit change hEtat quand l'ecran est fini.
EtatPrenom:
    ret
