; ============================================================
;  Son : puce sonore, bruitages, musique (tickets T56, T57)
;  Chantier S (son). FICHIER POSE PAR T25 : les routines ci-dessous sont VIDES.
;
;  Il est deja inclus par main.asm : le ticket qui le remplit change le CONTENU des routines (et ajoute les
;  siennes), sans toucher a main.asm, boucle.asm ni materiel.inc, qui sont geles pour tout le jalon 2.
;  Ses variables : une SECTION a lui, a la fin de ce fichier (jamais dans variables.inc). Ses constantes : un
;  fichier .inc a lui, inclus d'ici et de nulle part ailleurs. Sa banque : voir BANQUE_... dans materiel.inc.
;  Ses etiquettes : les lister dans un EXPORT (sans cela rgbasm ne les met pas dans le fichier .sym si rien ne les appelle).
;  Nommer ses sections ROM Son_xxx (par exemple Son_banque0) : tools/budget.py les reconnait ainsi.
; ============================================================

SECTION "Son_banque0", ROM0

EXPORT InitSon, SonImage, CmdSon, CmdMusique

; InitSon
;   PROVISOIRE T56 : allumer la puce sonore (demarrage.asm la coupe avant : rNR52 = 0). Vide : rien a mettre a zero pour l'instant.
;   Entree : aucune (une fois, au demarrage : ecran eteint, interruptions coupees, avant le premier ChargerEcran).
;   Sortie : retour avec ret ; modifie tout. Met a zero les variables du chantier.
InitSon:
    ret

; SonImage
;   PROVISOIRE T56 : l'appel du son a la fin d'image. Aujourd'hui : aucun son. Rester en banque 0 ; un corps en banque BANQUE_SON se change et se rend dans la routine.
;   Entree : aucune. Appelee par InterruptionVBlank (interruptions.asm), UNE fois par image, apres l'envoi des palettes ou de la file et le reglage de la fenetre, avant de lever hVBlank. Contexte d'interruption : seul AF est sauve.
;   Sortie : retour avec ret. DOIT rendre TOUS les registres tels quels (push/pop de ce qu'elle utilise) ; ne jamais laisser une autre banque de ROM visible ; compter son temps (video.asm donne le budget de la fin d'image).
SonImage:
    ret

; CmdSon : commande de script `son N` (db parametre).
;   PROVISOIRE T56 : commande reservee par T25. Vide : elle ne fait rien et le script continue.
;   Entree : la banque du script est visible ; le curseur du script est juste apres l'octet de commande.
;   Sortie : retenue 0 = commande suivante, retenue 1 = rendre la main jusqu'a l'image suivante (voir script.asm).
CmdSon:
    call ScriptOctet        ; le parametre (1 octet) : on le lit pour que le script reste aligne
    and a                   ; retenue 0
    ret

; CmdMusique : commande de script `musique N` (db parametre).
;   PROVISOIRE T57 : commande reservee par T25. Vide : elle ne fait rien et le script continue.
;   Entree : la banque du script est visible ; le curseur du script est juste apres l'octet de commande.
;   Sortie : retenue 0 = commande suivante, retenue 1 = rendre la main jusqu'a l'image suivante (voir script.asm).
CmdMusique:
    call ScriptOctet        ; le parametre (1 octet) : on le lit pour que le script reste aligne
    and a                   ; retenue 0
    ret
