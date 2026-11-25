; ============================================================
;  Mission « Le bon chemin » (paquet A du reservoir, A7, numero 27) : refaire le trajet de demain matin, de la porte a la grille.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/bon_chemin.txt (M_LE_BON_CHEMIN, 27) ; textes : donnees/textes/bon_chemin.txt ;
;  drapeaux : chemin_... (propres a l'eleve) ; ecrans : MOU-01, MOU-02 (departs), MOU-03 (passage), MOU-05 (panneau), MOU-06 (grille).
;
;  LIMITE DU MOTEUR : `mode=marche` n'est pas lu (docs/v2/40). Chaque etape est donc une zone que l'on REGARDE avec A, devant soi.
;
;  DEROULE :
;    1. Devant la maison de papa (MOU-01) OU de maman (MOU-02), A : « Demain matin, je pars d'ici. » La mission commence. Les deux departs
;       sont equivalents (memes drapeaux, meme suite) : « les deux chemins arrivent au meme carrefour » (MOU-03).
;    2. Le passage pieton (MOU-03), A : on regarde a gauche, a droite, on traverse sans courir.
;    3. Le panneau du college (MOU-05), A.
;    4. La grille (MOU-06), A : la mission est finie. L'ordre 2-3-4 est libre ; la grille donne les points qui manquent.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1, rien n'est retire). Avant la mission, chaque zone dit
;  un mot simple et ne commence rien.
;
;  UNE SEULE MISSION A LA FOIS (docs/v2/42, section 2) : un depart ne commence rien si une autre mission de Timothee est en cours.
;
;  PROVISOIRE (ticket d'accessoires) : l'autocollant « le portail » (`el_portail`) n'est pas donne par le script.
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
    aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, Script_ChemOccupe
    aiguiller DR_PORTES_PRIS, DR_PORTES_FINI, Script_ChemOccupe
    aiguiller DR_CAHIER_PRIS, DR_CAHIER_FINI, Script_ChemOccupe
    aiguiller DR_OSER_PRIS, DR_OSER_FINI, Script_ChemOccupe
    aiguiller DR_PLATEAU_PRIS, DR_PLATEAU_FINI, Script_ChemOccupe
    aiguiller DR_RESPIRE_PRIS, DR_RESPIRE_FINI, Script_ChemOccupe
    aiguiller DR_SAC_PRIS, DR_SAC_FINI, Script_ChemOccupe
    aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, Script_ChemOccupe
    aiguiller DR_PARLER_PRIS, DR_PARLER_FINI, Script_ChemOccupe
    aiguiller DR_SPORT_PRIS, DR_SPORT_FINI, Script_ChemOccupe
    aiguiller DR_CARNET_PRIS, DR_CARNET_FINI, Script_ChemOccupe
    aiguiller DR_AFFICHE_PRIS, DR_AFFICHE_FINI, Script_ChemOccupe
    aiguiller DR_AIDER_PRIS, DR_AIDER_FINI, Script_ChemOccupe
    aiguiller DR_KARATE_PRIS, DR_KARATE_FINI, Script_ChemOccupe
    aiguiller DR_VISITE_GRILLE_PRIS, DR_VISITE_GRILLE_FINI, Script_ChemOccupe
    aiguiller DR_QUATRE_PRIS, DR_QUATRE_FINI, Script_ChemOccupe
    aiguiller DR_COIN_PRIS, DR_COIN_FINI, Script_ChemOccupe
    aiguiller DR_RECRE_PRIS, DR_RECRE_FINI, Script_ChemOccupe
    mission M_LE_BON_CHEMIN         ; la mission commence : etape 1, zero point
    dire TEXTE_CHEMIN_PAPA_DEPART
    aller Script_ChemSuiteDepart
.deja
    dire TEXTE_CHEMIN_DEPART_DEJA
    fin
.fini
    dire TEXTE_CHEMIN_DEPART_FINI
    fin

Script_ChemDepartMaman:
    si DR_CHEMIN_FINI, .fini
    si DR_CHEMIN_PRIS, .deja
    aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, Script_ChemOccupe
    aiguiller DR_PORTES_PRIS, DR_PORTES_FINI, Script_ChemOccupe
    aiguiller DR_CAHIER_PRIS, DR_CAHIER_FINI, Script_ChemOccupe
    aiguiller DR_OSER_PRIS, DR_OSER_FINI, Script_ChemOccupe
    aiguiller DR_PLATEAU_PRIS, DR_PLATEAU_FINI, Script_ChemOccupe
    aiguiller DR_RESPIRE_PRIS, DR_RESPIRE_FINI, Script_ChemOccupe
    aiguiller DR_SAC_PRIS, DR_SAC_FINI, Script_ChemOccupe
    aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, Script_ChemOccupe
    aiguiller DR_PARLER_PRIS, DR_PARLER_FINI, Script_ChemOccupe
    aiguiller DR_SPORT_PRIS, DR_SPORT_FINI, Script_ChemOccupe
    aiguiller DR_CARNET_PRIS, DR_CARNET_FINI, Script_ChemOccupe
    aiguiller DR_AFFICHE_PRIS, DR_AFFICHE_FINI, Script_ChemOccupe
    aiguiller DR_AIDER_PRIS, DR_AIDER_FINI, Script_ChemOccupe
    aiguiller DR_KARATE_PRIS, DR_KARATE_FINI, Script_ChemOccupe
    aiguiller DR_VISITE_GRILLE_PRIS, DR_VISITE_GRILLE_FINI, Script_ChemOccupe
    aiguiller DR_QUATRE_PRIS, DR_QUATRE_FINI, Script_ChemOccupe
    aiguiller DR_COIN_PRIS, DR_COIN_FINI, Script_ChemOccupe
    aiguiller DR_RECRE_PRIS, DR_RECRE_FINI, Script_ChemOccupe
    mission M_LE_BON_CHEMIN
    dire TEXTE_CHEMIN_MAMAN_DEPART
    aller Script_ChemSuiteDepart
.deja
    dire TEXTE_CHEMIN_DEPART_DEJA
    fin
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
    si DR_CHEMIN_PANNEAU, .fin      ; l'etape ne recule jamais
    etape 3
.fin
    fin
.libre
    dire TEXTE_CHEMIN_PASSAGE_LIBRE
    fin

; ------------------------------------------------------------
;  3. Le panneau du college (MOU-05)
; ------------------------------------------------------------
Script_ChemPanneau:
    sinon DR_CHEMIN_PRIS, .libre
    si DR_CHEMIN_FINI, .libre
    si DR_CHEMIN_PANNEAU, .libre
    dire TEXTE_CHEMIN_PANNEAU
    points 1                        ; on a repere le panneau
    note 3
    poser DR_CHEMIN_PANNEAU
    etape 4
    fin
.libre
    dire TEXTE_CHEMIN_PANNEAU_LIBRE
    fin

; ------------------------------------------------------------
;  4. La grille (MOU-06) : finit toujours la mission, avec les points qui manquent
; ------------------------------------------------------------
Script_ChemGrille:
    sinon DR_CHEMIN_PRIS, .libre
    si DR_CHEMIN_FINI, .libre
    si DR_CHEMIN_PASSAGE, .passage_ok
    points 1                        ; le passage n'a pas ete regarde : on le compte quand meme, rien ne se perd
    note 2
.passage_ok
    si DR_CHEMIN_PANNEAU, .panneau_ok
    points 1
    note 3
.panneau_ok
    dire TEXTE_CHEMIN_GRILLE
    note 4
    points 1
    poser DR_CHEMIN_FINI
    fin_mission                     ; l'ecran de fin ; le script reprend ensuite
    fin
.libre
    dire TEXTE_CHEMIN_GRILLE_LIBRE
    fin
