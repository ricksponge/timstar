; ============================================================
;  Mission « Les trois portes » (paquet A du reservoir, A1, numero 12) : « Ou est ma salle ? », la premiere peur de la 6e.
;  MODELE des autres missions du paquet A (meme forme, meme budget). Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/trois_portes.txt (M_LES_TROIS_PORTES, numero 12) ; textes : donnees/textes/trois_portes.txt ;
;  drapeaux : portes_... (donnees/drapeaux.txt, propres a l'eleve) ; ecran : donnees/ecrans/mou-09.txt (Hugo et les trois plaques).
;
;  DEROULE (SIMPL-B : 3 etapes, vues du joueur : « va voir et reviens ») :
;    1. Hugo, au couloir (MOU-09)   : PARLER a Hugo lance la mission (aucune question). Il explique le code (A = batiment, 1 = etage, 2 = la 2e porte).
;    2. La plaque A12 (MOU-09)      : on la lit avec A. Les plaques A11 et A13 disent seulement « Ce n'est pas A12 » (aucun point, aucun recul).
;    3. Hugo, au couloir            : on lui dit que A12 est la porte du milieu ; il remercie ; fin de mission (plus de question A13).
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER
;    - aucun point n'est retire : 4 points, tous donnes en avancant (seuils 1 1) : 1 (le code), 2 (la plaque A12), 1 (le retour) ;
;    - RELANCE : on revient voir Hugo 3 fois de suite sans avoir lu la plaque A12 : il dit OU aller (« la 2e porte, celle du milieu »),
;      puis redit la consigne. (Avant SIMPL-B, la 2e fois il cherchait la porte a notre place : plus necessaire, l'indice dit ou aller.)
;    - les plaques disent toujours leur numero, mission ou pas ; Hugo redit tout apres la mission.
;
;  Le premier mot de Hugo est le texte d'avant la mission (college_hugo_couloir) : la scene d'accueil reste ce qu'elle etait.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsTroisPortes", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  Hugo (MOU-09)
; ------------------------------------------------------------
Script_PortesHugo:
    si DR_PORTES_FINI, .fini
    si DR_PORTES_TROUVE, .rendre
    si DR_PORTES_PRIS, .rappel
    autres_missions Script_CollegeHugo ; une autre mission est en cours : le Hugo d'avant (une seule mission a la fois)
    mission M_LES_TROIS_PORTES      ; la mission commence : etape 1, zero point
    dire TEXTE_COLLEGE_HUGO_COULOIR ; son accueil d'avant
    dire TEXTE_PORTES_HUGO_DEBUT
    points 1                        ; il a explique le code
    note 1
    poser DR_PORTES_PRIS
    etape 2
    fin
.rappel                             ; la plaque A12 n'est pas lue : on redit la consigne ; au 3e retour de suite, l'indice (RELANCE)
    relance .indice
.consigne
    dire TEXTE_PORTES_HUGO_RAPPEL
    fin
.indice                             ; il dit OU aller, puis la consigne comme d'habitude (on ne bloque jamais)
    dire TEXTE_PORTES_HUGO_INDICE
    aller .consigne
.rendre                             ; A12 est trouvee : merci, fin de la mission (plus de question)
    dire TEXTE_PORTES_HUGO_MERCI
    points 1
    dire TEXTE_PORTES_HUGO_ADIEU
    dire TEXTE_PORTES_RETENIR       ; TEXTES-H : « A retenir », dit par Timothee
    poser DR_PORTES_FINI
    fin_mission                     ; l'ecran de fin ; le script reprend ensuite
    fin
.fini
    dire TEXTE_PORTES_HUGO_FINI
    fin

; ------------------------------------------------------------
;  Les trois plaques (declencheurs de MOU-09, avec A) : sans la mission, elles disent leur numero.
; ------------------------------------------------------------
Script_PortesA11:
    sinon DR_PORTES_PRIS, .simple
    si DR_PORTES_TROUVE, .simple
    dire TEXTE_PORTES_A11_MISSION   ; « Ce n'est pas A12. Cherche encore. » : ni point, ni etape
    fin
.simple
    dire TEXTE_PORTES_A11
    fin

Script_PortesA13:
    sinon DR_PORTES_PRIS, .simple
    si DR_PORTES_TROUVE, .simple
    dire TEXTE_PORTES_A13_MISSION
    fin
.simple
    dire TEXTE_PORTES_A13
    fin

Script_PortesA12:
    sinon DR_PORTES_PRIS, .simple
    si DR_PORTES_TROUVE, .simple
    dire TEXTE_PORTES_A12_MISSION
    poser DR_PORTES_TROUVE          ; la bonne porte : il reste a le dire a Hugo
    points 2                        ; la plaque lue + la bonne porte
    note 2
    note 3
    note 4
    etape 3
    fin
.simple
    dire TEXTE_PORTES_A12
    fin
