; ============================================================
;  Saisons, moments, jour de la semaine (tickets T52, T53)
;  Chantier M (temps). FICHIER POSE PAR T25 : les routines ci-dessous sont VIDES.
;
;  Il est deja inclus par main.asm : le ticket qui le remplit change le CONTENU des routines (et ajoute les
;  siennes), sans toucher a main.asm, boucle.asm ni materiel.inc, qui sont geles pour tout le jalon 2.
;  Ses variables : une SECTION a lui, a la fin de ce fichier (jamais dans variables.inc). Ses constantes : un
;  fichier .inc a lui, inclus d'ici et de nulle part ailleurs. Sa banque : voir BANQUE_... dans materiel.inc.
;  Ses etiquettes : les lister dans un EXPORT (sans cela rgbasm ne les met pas dans le fichier .sym si rien ne les appelle).
;  Nommer ses sections ROM Saisons_xxx (par exemple Saisons_banque0) : tools/budget.py les reconnait ainsi.
; ============================================================

SECTION "Saisons_banque0", ROM0

EXPORT InitTemps, CmdMoment, CmdSaison

; InitTemps
;   PROVISOIRE T52 : initialisation des saisons et des moments (voyage.asm aussi). Vide : rien a mettre a zero pour l'instant.
;   Entree : aucune (une fois, au demarrage : ecran eteint, interruptions coupees, avant le premier ChargerEcran).
;   Sortie : retour avec ret ; modifie tout. Met a zero les variables du chantier.
InitTemps:
    ret

; CmdMoment : commande de script `moment N` (db parametre).
;   PROVISOIRE T52 : commande reservee par T25. Vide : elle ne fait rien et le script continue.
;   Entree : la banque du script est visible ; le curseur du script est juste apres l'octet de commande.
;   Sortie : retenue 0 = commande suivante, retenue 1 = rendre la main jusqu'a l'image suivante (voir script.asm).
CmdMoment:
    call ScriptOctet        ; le parametre (1 octet) : on le lit pour que le script reste aligne
    and a                   ; retenue 0
    ret

; CmdSaison : commande de script `saison N` (db parametre).
;   PROVISOIRE T52 : commande reservee par T25. Vide : elle ne fait rien et le script continue.
;   Entree : la banque du script est visible ; le curseur du script est juste apres l'octet de commande.
;   Sortie : retenue 0 = commande suivante, retenue 1 = rendre la main jusqu'a l'image suivante (voir script.asm).
CmdSaison:
    call ScriptOctet        ; le parametre (1 octet) : on le lit pour que le script reste aligne
    and a                   ; retenue 0
    ret
