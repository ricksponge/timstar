; ============================================================
;  La lettre cachee des parents (ticket #149)
;
;  Six boites de dialogue, a la TOUTE FIN de l'aventure de l'eleve (decision de l'auteur). Le texte est dans
;  donnees/textes/lettre.txt : il a ete ecrit par l'auteur, on ne le change pas. Il tient en deux textes de trois
;  boites (un texte en tient quatre au plus) : lettre_a (boites 1 a 3), lettre_b (boites 4 a 6).
;  Aucun effet, aucune musique, aucun nom de locuteur : le texte se suffit.
;
;  COMMENT ON LA LANCE
;    LancerLettre (banque 0) : marque l'objet « La lettre » (OBJET_EL_LETTRE) puis lance Script_Lettre.
;    Le script rend la main a l'etat d'avant (ETAT_EXPLORATION) quand la derniere boite est fermee.
;    PROVISOIRE (le ticket du dernier episode de l'eleve) : aucune commande de script ne sait encore « appeler un autre script » ni « donner un objet » ;
;    le dernier episode de l'eleve (pas encore code) devra appeler LancerLettre. Voir les notes du ticket.
; ============================================================

SECTION "ScriptsLettre", ROMX, BANK[BANQUE_SCRIPTS]

Script_Lettre:
    dire TEXTE_LETTRE_A         ; boites 1 a 3
    dire TEXTE_LETTRE_B         ; boites 4 a 6
    fin

EXPORT LancerLettre   ; les tests le trouvent par le fichier des symboles

SECTION "Lettre_moteur", ROM0

; LancerLettre : donne l'objet « La lettre » (une seule fois, sans effet si on l'a deja) et lance la lettre.
;   Modifie tout. A appeler depuis la boucle du jeu, comme LancerScript.
LancerLettre:
    ld a, OBJET_EL_LETTRE
    call CollMarquer
    ld a, BANQUE_SCRIPTS
    ld hl, Script_Lettre
    jp LancerScript
