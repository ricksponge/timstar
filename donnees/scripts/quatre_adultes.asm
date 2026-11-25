; ============================================================
;  Mission « Quatre adultes » (paquet A du reservoir, A8, numero 28) : reconnaitre quatre adultes a qui parler, par leur nom.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/quatre_adultes.txt (M_QUATRE_ADULTES, 28) ; textes : donnees/textes/quatre_adultes.txt ;
;  drapeaux : quatre_... (propres a l'eleve) ; ecrans : mou-06 (Samia), mou-08 (Karim), mou-12 (Lise), mou-10 (Mme Chartier).
;
;  DEROULE (une etape = une personne et un endroit) :
;    1. Samia, a la grille (MOU-06) : elle commence la mission APRES la visite (« Cinq lieux » finie) : son nom, un carnet oublie.
;    2-4. Karim (hall), Lise (son bureau), Mme Chartier (A12) : DANS L'ORDRE QU'ON VEUT. Chacun dit son nom et UNE chose pour laquelle
;         on peut le voir ; un point et une note. L'agenda montre le prochain adulte pas encore vu (Karim, Lise, puis Mme Chartier).
;         Le dernier finit la mission. Reparler a un adulte deja vu : il redit son texte, sans point de plus.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1), aucun choix a faire.
;
;  PARTAGE DES PERSONNAGES (T98) : chaque adulte n'a qu'UN script dans son ecran : son AIGUILLAGE (donnees/scripts/perso_samia.asm,
;  perso_karim.asm, perso_lise.asm, perso_chartier.asm). Ce fichier-ci ne connait AUCUNE autre mission de ces adultes.
;
;  UNE SEULE MISSION A LA FOIS (docs/v2/42, section 2) : Samia ne commence rien si une autre mission de Timothee est en cours : elle redevient la
;  Samia ordinaire. LISTE ECRITE A LA MAIN (une mission de plus = une ligne de plus ici).
;
;  PROVISOIRE : les quatre cartes d'adultes (el_carte_samia, el_carte_karim, el_carte_chartier, et celle de Lise a ajouter) ne sont pas
;  donnees : aucune commande de script ne donne un objet.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsQuatreAdultes", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  Samia (MOU-06) : appelee par son aiguillage quand la mission est en cours, ou a commencer (la visite est finie)
; ------------------------------------------------------------
Script_QuatreSamia:
    si DR_QUATRE_PRIS, .rappel
    aiguiller DR_PORTES_PRIS, DR_PORTES_FINI, Script_VisiteSamia        ; une autre mission est en cours : la Samia ordinaire
    aiguiller DR_CAHIER_PRIS, DR_CAHIER_FINI, Script_VisiteSamia
    aiguiller DR_OSER_PRIS, DR_OSER_FINI, Script_VisiteSamia
    aiguiller DR_PLATEAU_PRIS, DR_PLATEAU_FINI, Script_VisiteSamia
    aiguiller DR_RESPIRE_PRIS, DR_RESPIRE_FINI, Script_VisiteSamia
    aiguiller DR_SAC_PRIS, DR_SAC_FINI, Script_VisiteSamia
    aiguiller DR_COIN_PRIS, DR_COIN_FINI, Script_VisiteSamia
    aiguiller DR_RECRE_PRIS, DR_RECRE_FINI, Script_VisiteSamia
    aiguiller DR_VISITE_GRILLE_PRIS, DR_VISITE_GRILLE_FINI, Script_VisiteSamia
    aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, Script_VisiteSamia
    aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, Script_VisiteSamia
    aiguiller DR_PARLER_PRIS, DR_PARLER_FINI, Script_VisiteSamia
    aiguiller DR_SPORT_PRIS, DR_SPORT_FINI, Script_VisiteSamia
    aiguiller DR_KARATE_PRIS, DR_KARATE_FINI, Script_VisiteSamia
    aiguiller DR_CHEMIN_PRIS, DR_CHEMIN_FINI, Script_VisiteSamia
    aiguiller DR_CARNET_PRIS, DR_CARNET_FINI, Script_VisiteSamia
    aiguiller DR_AFFICHE_PRIS, DR_AFFICHE_FINI, Script_VisiteSamia
    aiguiller DR_AIDER_PRIS, DR_AIDER_FINI, Script_VisiteSamia
    mission M_QUATRE_ADULTES            ; la mission commence : etape 1, zero point
    dire TEXTE_QUATRE_SAMIA
    points 1
    note 1
    poser DR_QUATRE_SAMIA
    poser DR_QUATRE_PRIS
    aller Script_QuatreSuite
.rappel
    dire TEXTE_QUATRE_SAMIA_RAPPEL
    fin

; ------------------------------------------------------------
;  Karim (MOU-08), Lise (MOU-12), Mme Chartier (MOU-10) : appeles par leur aiguillage quand la mission est en cours
; ------------------------------------------------------------
Script_QuatreKarim:
    dire TEXTE_QUATRE_KARIM
    si DR_QUATRE_KARIM, .fin            ; deja vu : il redit son texte, pas de point de plus
    poser DR_QUATRE_KARIM
    points 1
    note 2
    aller Script_QuatreSuite
.fin
    fin

Script_QuatreLise:
    dire TEXTE_QUATRE_LISE
    si DR_QUATRE_LISE, .fin
    poser DR_QUATRE_LISE
    points 1
    note 3
    aller Script_QuatreSuite
.fin
    fin

Script_QuatreChartier:
    dire TEXTE_QUATRE_CHARTIER
    si DR_QUATRE_CHARTIER, .fin
    poser DR_QUATRE_CHARTIER
    points 1
    note 4
    aller Script_QuatreSuite
.fin
    fin

; ------------------------------------------------------------
;  Apres un adulte : l'agenda passe au prochain pas encore vu ; quand les quatre sont vus, la mission finit
; ------------------------------------------------------------
Script_QuatreSuite:
    sinon DR_QUATRE_KARIM, .karim
    sinon DR_QUATRE_LISE, .lise
    sinon DR_QUATRE_CHARTIER, .chartier
    dire TEXTE_QUATRE_FIN
    poser DR_QUATRE_FINI
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin
.karim
    etape 2
    fin
.lise
    etape 3
    fin
.chartier
    etape 4
    fin
