; ============================================================
;  La fin du jeu : la lettre cachee des parents (ticket #149) et son branchement (T81)
;
;  Six boites de dialogue, a la TOUTE FIN de l'aventure de l'eleve (decision de l'auteur). Le texte est dans
;  donnees/textes/lettre.txt : il a ete ecrit par l'auteur, on ne le change pas. Il tient en deux textes de trois
;  boites (un texte en tient quatre au plus) : lettre_a (boites 1 a 3), lettre_b (boites 4 a 6).
;  Aucun effet, aucune musique, aucun nom de locuteur : le texte se suffit.
;
;  COMMENT ON Y ARRIVE (T81 : le chemin est branche, il n'y a plus de routine que seul un test appelle)
;    Le dernier script de chaque episode finit par `fin_episode` puis la macro `apres_episode` (script.inc) :
;        episode_suivant .fin    s'il reste un episode avec des missions, on y entre et le script finit ;
;        .fin : dire TEXTE_FIN_DOUCE, lettre, poser DR_ELEVE_AVENTURE_FINIE, tresor.
;    Rien n'est ecrit en dur : ni « dernier episode », ni un nombre de missions. Un episode nouveau fait reculer la fin.
;    M1 : ce chemin a change. La fin se gagne maintenant a 70 % des missions de l'eleve, dans n'importe quel ordre, et c'est le moteur qui
;    lance Script_FinDuJeu (plus bas) a la fin du script de la mission qui franchit le seuil (episode.asm, FinJeuControler). La macro
;    `apres_episode` n'ecrit plus la fin. Le reste de cette en-tete (les deux commandes) est toujours vrai.
;
;  LES DEUX COMMANDES
;    lettre  (SC_LETTRE)  : donne l'objet « La lettre » (OBJET_EL_LETTRE, une seule fois), puis montre lettre_a, puis lettre_b.
;                           Elle rend la main comme `dire` ; pour montrer deux textes sans appel de script, elle se REJOUE
;                           elle-meme une fois (wLettrePart : 0 = pas commencee, 1 = lettre_a montree) en reculant le curseur.
;    tresor  (SC_TRESOR)  : termine le script (CmdFin : exploration, regards, personnages) PUIS ouvre l'ecran du tresor
;                           (LancerTresor, carnet/page6.asm). LancerTresor refuse hors ETAT_EXPLORATION : c'est pourquoi la
;                           commande ferme d'abord le script, et pourquoi elle est la DERNIERE. Mesure : voir test_fin_jeu.py.
;
;  T85 : l'echafaudage (mission d'essai, episode d'essai, script du bureau) est retire. Le vrai episode 1 de l'eleve (scripts_visite.asm)
;  finit par `fin_episode` puis `apres_episode` : c'est tout ce qu'un episode a a ecrire.
; ============================================================

SECTION "ScriptsLettre", ROMX, BANK[BANQUE_SCRIPTS]

; M1 : LA SCENE FINALE, un seul exemplaire pour tout le jeu. Lancee par FinJeuControler (episode.asm, appelee par CmdFin) quand l'eleve
; a fini FIN_POURCENT des missions (70 %) et que la fin n'a pas encore ete jouee : la fin douce, la lettre des parents, le drapeau
; « aventure finie » (qui debloque le tresor), puis l'etoile. Aucun script de mission ne l'appelle : rien a ecrire dans un episode.
; Elle ne s'enchaine qu'une fois : le drapeau est pose AVANT `tresor`, et FinJeuControler ne lance plus rien tant qu'il est leve.
EXPORT Script_FinDuJeu
Script_FinDuJeu:
    dire TEXTE_FIN_DOUCE
    lettre
    poser DR_ELEVE_AVENTURE_FINIE
    tresor
.fin                            ; T104 : fin du script (FinGardeDebut reconnait les pages de la fin par l'adresse du script)

SECTION "VariablesLettre", WRAM0

EXPORT wLettrePart
wLettrePart: ds 1       ; 0 = la lettre n'est pas commencee, 1 = lettre_a est montree (la commande se rejoue pour lettre_b)

SECTION "Lettre_moteur", ROM0

; Les deux commandes sont des entrees de banque 0 (6 octets) ; leur corps vit en banque BANQUE_EPISODES (ni l'un ni l'autre ne lit
; de parametre dans le script : ils peuvent partir en banque).
entree_lointaine CmdLettre
entree_lointaine CmdTresor

SECTION "FinJeu_moteur", ROMX, BANK[BANQUE_EPISODES]

; CmdLettre_corps : `lettre`. Retenue 1 = rendre la main (un texte est a l'ecran) ; retenue 0 = suite (texte inconnu). Modifie tout.
CmdLettre_corps:
    ld a, [wLettrePart]
    and a
    jr nz, .partieB
    ld a, OBJET_EL_LETTRE
    call CollMarquer            ; l'objet « La lettre » (sans effet si on l'a deja)
    ld a, 1
    ld [wLettrePart], a
    ld hl, wScriptPtr           ; reculer d'un octet : la meme commande se rejouera pour la seconde moitie
    ld a, [hl]
    sub 1
    ld [hli], a
    ld a, [hl]
    sbc 0
    ld [hl], a
    ld bc, TEXTE_LETTRE_A
    jr .dire
.partieB
    xor a
    ld [wLettrePart], a
    ld bc, TEXTE_LETTRE_B
.dire
    call LancerTexte
    jr nc, .lance
    xor a
    ld [wLettrePart], a         ; numero inconnu : rien lance, on repart propre
    and a
    ret
.lance
    ld a, ETAT_SCRIPT
    ldh [hEtat], a              ; LancerTexte a pose ETAT_DIALOGUE : le script reste le chef
    ld a, SCA_TEXTE
    ld [wScriptAttente], a
    scf
    ret

; CmdTresor_corps : `tresor`. Ferme le script (CmdFin) puis ouvre l'ecran du tresor. Retenue 1 : rendre la main. Modifie tout.
;   T104 : AVANT CmdFin, la partie est gardee « a l'etoile » (P6SauverEtoile, carnet/page6.asm) : le drapeau « aventure finie » est deja leve
;   (poser, plus haut), alors la sauvegarde que CmdFin ferait d'elle-meme garderait ce drapeau LEVE avec la position d'ICI : eteindre pendant le
;   tresor ramenait Timothee la, sans etoile ni indice. Maintenant la sauvegarde dit BOURG-16, devant l'etoile. NoterRepere : on dit a CmdFin que
;   la partie vient d'etre gardee (sinon il la regarderait changee et la regarderait avec la position d'ici).
CmdTresor_corps:
    ld a, BANQUE_CARNET
    ld hl, P6SauverEtoile
    call AppelLointain
    call NoterRepere
    call CmdFin                 ; hEtat = ETAT_EXPLORATION (et la liste des personnages refaite si un drapeau a change)
    call LancerTresor           ; refuse (retenue 1) tant que le drapeau « aventure finie » n'est pas leve : le script a fini quand meme
    scf
    ret

; FinGardeDebut (T104) : appelee par DlgNettoie (dialogue.asm) au debut de CHAQUE boite. Si le script en cours est la fin du jeu
; (Script_FinDuJeu) ou l'etoile (Script_EtoileRejouer), wFinGarde = FIN_GARDE_ECRIT : DlgEcrit ignore A et B, puis DlgAttente fait
; attendre FIN_GARDE_PAGE images. Sinon wFinGarde = 0 : rien ne change. On reconnait le script a sa banque et a l'adresse de son
; pointeur (wScriptPtr, entre le debut du script et son etiquette « .fin ») : aucun octet de sauvegarde, aucun drapeau, aucune commande.
; Modifie tout. Appelee par AppelLointain (le texte visible est remis au retour).
EXPORT FinGardeDebut
FinGardeDebut:
    xor a
    ld [wFinGarde], a
    ld a, [wScriptPtr]
    ld c, a
    ld a, [wScriptPtr + 1]
    ld b, a                     ; BC = le pointeur du script
    ld a, [wScriptBanque]
    cp BANK(Script_FinDuJeu)
    jr nz, .etoile
    ld hl, Script_FinDuJeu
    ld de, Script_FinDuJeu.fin
    call .dedans
    jr c, .oui
    ld a, [wScriptBanque]
.etoile
    cp BANK(Script_EtoileRejouer)
    ret nz
    ld hl, Script_EtoileRejouer
    ld de, Script_EtoileRejouer.fin
    call .dedans
    ret nc
.oui
    ld a, FIN_GARDE_ECRIT
    ld [wFinGarde], a
    ret

; .dedans : HL = debut, DE = fin (comprise), BC = pointeur. Retenue 1 = debut <= BC <= fin. Modifie A.
.dedans
    ld a, c
    sub l
    ld a, b
    sbc h
    jr c, .hors                 ; BC < debut
    ld a, e
    sub c
    ld a, d
    sbc b
    jr c, .hors                 ; fin < BC
    scf
    ret
.hors
    and a
    ret
