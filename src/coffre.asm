; ============================================================
;  Coffres : tirage, scene d'ouverture, les trois sortes (tickets T44 a T46)
;  Chantier I (coffres). FICHIER POSE PAR T25 : les routines ci-dessous sont VIDES.
;
;  Il est deja inclus par main.asm : le ticket qui le remplit change le CONTENU des routines (et ajoute les
;  siennes), sans toucher a main.asm, boucle.asm ni materiel.inc, qui sont geles pour tout le jalon 2.
;  Ses variables : une SECTION a lui, a la fin de ce fichier (jamais dans variables.inc). Ses constantes : un
;  fichier .inc a lui, inclus d'ici et de nulle part ailleurs. Sa banque : voir BANQUE_... dans materiel.inc.
;  Ses etiquettes : les lister dans un EXPORT (sans cela rgbasm ne les met pas dans le fichier .sym si rien ne les appelle).
;  Nommer ses sections ROM Coffre_xxx (par exemple Coffre_banque0) : tools/budget.py les reconnait ainsi.
; ============================================================

SECTION "Coffre_banque0", ROM0

EXPORT InitCoffre, EtatCoffre, CoffreFinMission, CmdCoffre

; InitCoffre
;   PROVISOIRE T44 : initialisation des coffres (et du hasard : hasard.asm). Vide : rien a mettre a zero pour l'instant.
;   Entree : aucune (une fois, au demarrage : ecran eteint, interruptions coupees, avant le premier ChargerEcran).
;   Sortie : retour avec ret ; modifie tout. Met a zero les variables du chantier.
InitCoffre:
    ret

; EtatCoffre
;   PROVISOIRE T45 : la scene d'ouverture du coffre. Vide : rend la main tout de suite.
;   Entree : aucune (appelee une fois par image tant que l'etat est actif, par EtatCourant).
;   Sortie : retour avec ret ; modifie tout. Le ticket qui l'ecrit change hEtat quand l'ecran est fini.
EtatCoffre:
    ret

; CoffreFinMission
;   PROVISOIRE T46 : le coffre de mission, apres le bilan. Aujourd'hui : jamais de coffre.
;   Entree : appelee UNE fois par FmFermer (fin_mission.asm) quand le joueur a appuye sur A sur le bilan ; wFmMission = la mission qui vient de finir.
;   Sortie : retenue 0 = pas de coffre, FmFermer ferme l'ecran de fin comme avant. Retenue 1 = le coffre a pris la main (hEtat change) : FmFermer rend la main sans rien faire de plus ; le coffre remettra ETAT_FIN_MISSION et wFmPhase = FM_ATTENTE (le joueur rappuie sur A), et CoffreFinMission rendra alors retenue 0. Modifie tout.
CoffreFinMission:
    and a                   ; retenue 0 : pas de coffre
    ret

; CmdCoffre : commande de script `coffre N` (db parametre).
;   PROVISOIRE T46 : commande reservee par T25. Vide : elle ne fait rien et le script continue.
;   Entree : la banque du script est visible ; le curseur du script est juste apres l'octet de commande.
;   Sortie : retenue 0 = commande suivante, retenue 1 = rendre la main jusqu'a l'image suivante (voir script.asm).
CmdCoffre:
    call ScriptOctet        ; le parametre (1 octet) : on le lit pour que le script reste aligne
    and a                   ; retenue 0
    ret
