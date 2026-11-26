; ============================================================
;  Mission « Le bon chemin » (paquet A du reservoir, A7, numero 27) : refaire le trajet de demain matin, de la porte a la grille.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/bon_chemin.txt (M_LE_BON_CHEMIN, 27) ; textes : donnees/textes/bon_chemin.txt ;
;  drapeaux : chemin_... (propres a l'eleve) ; ecrans : MOU-01, MOU-02 (departs), MOU-03 (passage), MOU-05 (panneau), MOU-06 (grille).
;
;  LIMITE DU MOTEUR : `mode=marche` n'est pas lu (docs/v2/40). Chaque etape est donc une zone que l'on REGARDE avec A, devant soi.
;
;  DEROULE (SIMPL-B : 3 etapes, vues du joueur) :
;    1. Devant la maison de papa (MOU-01) OU de maman (MOU-02), A : « Demain matin, je pars d'ici. » La mission commence (aucune question).
;       Les deux departs sont equivalents (memes drapeaux, meme suite) : « les deux chemins arrivent au meme carrefour » (MOU-03).
;    2. Le passage pieton (MOU-03), A : on regarde a gauche, a droite, on traverse sans courir.
;    3. La grille (MOU-06), A : la mission est finie. (Le panneau du college, MOU-05, n'est plus une etape : il dit son mot, sans rien compter.)
;       La grille finit TOUJOURS la mission et donne le point du passage si on l'a saute.
;
;  RELANCE : on revient 3 fois de suite sur sa porte de depart sans etre parti : un indice dit OU aller (le passage pieton, puis la grille).
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1, rien n'est retire) : 1 (le depart), 1 (le passage), 2 (la grille).
;  Avant la mission, chaque zone dit un mot simple et ne commence rien.
;
;  UNE SEULE MISSION A LA FOIS (docs/v2/42, section 2) : un depart ne commence rien si une autre mission de Timothee est en cours.
;
;  OBJET (T100) : la grille donne l'autocollant « le portail » (`donner_objet OBJET_EL_PORTAIL`), une seule fois, avant l'ecran de fin.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsBonChemin", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  1. Les deux departs (MOU-01 chez papa, MOU-02 chez maman)
; ------------------------------------------------------------
Script_ChemDepartPapa:
    si DR_CHEMIN_FINI, .fini
    si DR_CHEMIN_PRIS, .deja
    autres_missions Script_ChemOccupe
    mission M_LE_BON_CHEMIN         ; la mission commence : etape 1, zero point
    dire TEXTE_CHEMIN_PAPA_DEPART
    aller Script_ChemSuiteDepart
.deja                               ; deja parti : au 3e retour de suite, l'indice (RELANCE)
    relance .indice
.consigne
    dire TEXTE_CHEMIN_DEPART_DEJA
    fin
.indice
    dire TEXTE_CHEMIN_PAPA_INDICE
    aller .consigne
.fini
    dire TEXTE_CHEMIN_DEPART_FINI
    fin

Script_ChemDepartMaman:
    si DR_CHEMIN_FINI, .fini
    si DR_CHEMIN_PRIS, .deja
    autres_missions Script_ChemOccupe
    mission M_LE_BON_CHEMIN
    dire TEXTE_CHEMIN_MAMAN_DEPART
    aller Script_ChemSuiteDepart
.deja
    relance .indice
.consigne
    dire TEXTE_CHEMIN_DEPART_DEJA
    fin
.indice
    dire TEXTE_CHEMIN_MAMAN_INDICE
    aller .consigne
.fini
    dire TEXTE_CHEMIN_DEPART_FINI
    fin

Script_ChemSuiteDepart:             ; la fin commune des deux departs
    points 1                        ; on est parti
    note 1
    poser DR_CHEMIN_PRIS
    etape 2
    fin

Script_ChemOccupe:                  ; une autre mission est en cours : on ne commence rien
    dire TEXTE_CHEMIN_OCCUPE
    fin

; ------------------------------------------------------------
;  2. Le passage pieton (MOU-03)
; ------------------------------------------------------------
Script_ChemPassage:
    sinon DR_CHEMIN_PRIS, .libre
    si DR_CHEMIN_FINI, .libre
    si DR_CHEMIN_PASSAGE, .libre
    dire TEXTE_CHEMIN_PASSAGE
    points 1                        ; on regarde avant de traverser
    note 2
    poser DR_CHEMIN_PASSAGE
    etape 3                         ; la grille
    fin
.libre
    dire TEXTE_CHEMIN_PASSAGE_LIBRE
    fin

; ------------------------------------------------------------
;  Le panneau du college (MOU-05) : SIMPL-B, ce n'est plus une etape. Pendant la mission il dit son mot, sans point ni etape.
; ------------------------------------------------------------
Script_ChemPanneau:
    sinon DR_CHEMIN_PRIS, .libre
    si DR_CHEMIN_FINI, .libre
    dire TEXTE_CHEMIN_PANNEAU       ; « C'est le bon panneau ! » (rien ne se compte)
    fin
.libre
    dire TEXTE_CHEMIN_PANNEAU_LIBRE
    fin

; ------------------------------------------------------------
;  3. La grille (MOU-06) : finit toujours la mission, avec les points qui manquent
; ------------------------------------------------------------
Script_ChemGrille:
    sinon DR_CHEMIN_PRIS, .libre
    si DR_CHEMIN_FINI, .libre
    si DR_CHEMIN_PASSAGE, .passage_ok
    points 1                        ; le passage n'a pas ete regarde : on le compte quand meme, rien ne se perd
    note 2
.passage_ok
    dire TEXTE_CHEMIN_GRILLE
    note 3
    note 4
    points 2                        ; la grille + le panneau (qu'on a vu en chemin)
    poser DR_CHEMIN_FINI
    donner_objet OBJET_EL_PORTAIL   ; l'autocollant « le portail » (T100) : avant fin_mission, qui sauve la partie
    fin_mission                     ; l'ecran de fin ; le script reprend ensuite
    fin
.libre
    dire TEXTE_CHEMIN_GRILLE_LIBRE
    fin
