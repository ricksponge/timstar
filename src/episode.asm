; ============================================================
;  Episodes : table, machine d'episode, carton, fin d'episode (tickets T35 a T37)
;  Chantier G (episodes). FICHIER POSE PAR T25 : les routines ci-dessous sont VIDES.
;
;  Il est deja inclus par main.asm : le ticket qui le remplit change le CONTENU des routines (et ajoute les
;  siennes), sans toucher a main.asm, boucle.asm ni materiel.inc, qui sont geles pour tout le jalon 2.
;  Ses variables : une SECTION a lui, a la fin de ce fichier (jamais dans variables.inc). Ses constantes : un
;  fichier .inc a lui, inclus d'ici et de nulle part ailleurs. Sa banque : voir BANQUE_... dans materiel.inc.
;  Ses etiquettes : les lister dans un EXPORT (sans cela rgbasm ne les met pas dans le fichier .sym si rien ne les appelle).
;  Nommer ses sections ROM Episode_xxx (par exemple Episode_banque0) : tools/budget.py les reconnait ainsi.
; ============================================================

SECTION "Episode_banque0", ROM0

EXPORT InitEpisode, EtatCarton, EtatFinEpisode, CmdEpisode, CmdCarton, CmdFinEpisode

; InitEpisode
;   PROVISOIRE T35 : initialisation de la machine d'episode. Vide : rien a mettre a zero pour l'instant.
;   Entree : aucune (une fois, au demarrage : ecran eteint, interruptions coupees, avant le premier ChargerEcran).
;   Sortie : retour avec ret ; modifie tout. Met a zero les variables du chantier.
InitEpisode:
    ret

; EtatCarton
;   PROVISOIRE T36 : le carton d'episode (numero, titre, saison). Vide : rend la main tout de suite.
;   Entree : aucune (appelee une fois par image tant que l'etat est actif, par EtatCourant).
;   Sortie : retour avec ret ; modifie tout. Le ticket qui l'ecrit change hEtat quand l'ecran est fini.
EtatCarton:
    ret

; EtatFinEpisode
;   PROVISOIRE T36 : l'ecran de fin d'episode. Vide : rend la main tout de suite.
;   Entree : aucune (appelee une fois par image tant que l'etat est actif, par EtatCourant).
;   Sortie : retour avec ret ; modifie tout. Le ticket qui l'ecrit change hEtat quand l'ecran est fini.
EtatFinEpisode:
    ret

; CmdEpisode : commande de script `episode N` (db parametre).
;   PROVISOIRE T35 : commande reservee par T25. Vide : elle ne fait rien et le script continue.
;   Entree : la banque du script est visible ; le curseur du script est juste apres l'octet de commande.
;   Sortie : retenue 0 = commande suivante, retenue 1 = rendre la main jusqu'a l'image suivante (voir script.asm).
CmdEpisode:
    call ScriptOctet        ; le parametre (1 octet) : on le lit pour que le script reste aligne
    and a                   ; retenue 0
    ret

; CmdCarton : commande de script `carton`.
;   PROVISOIRE T36 : commande reservee par T25. Vide : elle ne fait rien et le script continue.
;   Entree : la banque du script est visible ; le curseur du script est juste apres l'octet de commande.
;   Sortie : retenue 0 = commande suivante, retenue 1 = rendre la main jusqu'a l'image suivante (voir script.asm).
CmdCarton:
    and a                   ; retenue 0
    ret

; CmdFinEpisode : commande de script `fin_episode`.
;   PROVISOIRE T36 : commande reservee par T25. Vide : elle ne fait rien et le script continue.
;   Entree : la banque du script est visible ; le curseur du script est juste apres l'octet de commande.
;   Sortie : retenue 0 = commande suivante, retenue 1 = rendre la main jusqu'a l'image suivante (voir script.asm).
CmdFinEpisode:
    and a                   ; retenue 0
    ret
