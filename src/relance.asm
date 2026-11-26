; ============================================================
;  RELANCE : la commande de script `relance .etiquette` (SC_RELANCE, script.inc). Un indice si on tourne en rond.
;
;  CONTRAT
;    Idee    : si le joueur revient 3 fois de suite voir la meme personne (ou relire le meme objet) pour sa mission SANS avoir avance,
;              le jeu donne un indice. Un cadeau, pas un casse-tete : l'indice vient AVANT la question, il ne la remplace jamais.
;    Entree  : un parametre dans le script, dw = l'etiquette de l'indice (meme banque que le script ; l'ASSERT de la macro le verifie).
;    Effet   : le compteur wRelance (UN octet de memoire vive, NON sauvegarde) vaut 0 a 3.
;                - compteur deja a 3 : saute a l'etiquette (l'indice reste donne a chaque passage ; le compteur ne depasse jamais 3) ;
;                - sinon : ajoute 1 ; s'il vaut alors 3, saute a l'etiquette ; sinon continue avec la commande suivante.
;              Donc : passages 1 et 2 = pas d'indice, passage 3 et suivants = l'indice.
;    Sortie  : retenue 0 (toujours : saut ou suite, dans la meme image). Ne dit rien, ne montre rien : l'indice est un `dire` du script.
;    REMISE A ZERO de wRelance (la regle, la plus simple et la plus sure) :
;                - `mission`, `etape` (MissionPoserEtape, missions.asm : aussi au chargement d'une partie) et `fin_mission` : on a avance ;
;                - ChargerEcran (ecran.asm) : on change d'ecran, ou la partie commence (demarrage, nouvelle partie, chargement).
;              Un script qui n'appelle pas `relance` ne remet rien a zero : seuls comptent les passages dans les scripts qui l'appellent.
;              Limite assumee : le compteur est UN seul pour tout l'ecran (deux personnages qui appellent `relance` sur le meme ecran se
;              partagent le compte). Il en faudrait un par personnage pour faire autrement : c'est un octet de plus, non demande.
;    Laisse derriere elle : rien d'autre que wRelance.
;  Banque 0 : elle lit son parametre dans la banque du script, elle reste donc ici (comme CmdAller, CmdDonnerObjet). Une vingtaine d'octets.
; ============================================================

SECTION "VariablesRelance", WRAM0
wRelance:   ds 1            ; passages consecutifs dans un `relance` (0 a RELANCE_SEUIL). Jamais sauvegarde.

SECTION "Relance_moteur", ROM0

DEF RELANCE_SEUIL EQU 3     ; le passage numero 3 donne l'indice

EXPORT CmdRelance, wRelance

; CmdRelance : retenue 0 toujours. Modifie tout.
CmdRelance:
    ld a, [wRelance]
    cp RELANCE_SEUIL
    jp nc, CmdAller             ; deja a 3 : saute sans compter (CmdAller lit le parametre et saute)
    inc a
    ld [wRelance], a
    cp RELANCE_SEUIL
    jp nc, CmdAller             ; c'est le 3e passage : l'indice
    call ScriptOctet            ; pas encore : on saute les deux octets de l'etiquette
    call ScriptOctet
    and a                       ; retenue 0 : suite
    ret
