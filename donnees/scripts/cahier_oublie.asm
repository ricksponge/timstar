; ============================================================
;  Mission « Cahier oublie » (paquet A du reservoir, A4, numero 15) : « Sortez le cahier de maths. » Il n'est pas dans le sac.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md). Meme forme que « Les trois portes » (trois_portes.asm).
;
;  Donnees : donnees/missions/cahier_oublie.txt (M_CAHIER_OUBLIE, 15) ; textes : donnees/textes/cahier_oublie.txt ;
;  drapeaux : cahier_... (propres a l'eleve) ; ecran : donnees/ecrans/mou-10.txt (Mme Chartier et Octave).
;
;  RELANCE : si on revient trois fois de suite voir Mme Chartier sans etre alle voir Octave, elle donne un conseil (cahier_indice) avant la question.
;  DEROULE (une etape = une personne et un endroit) :
;    1. Chartier, en A12 (MOU-10)  : elle demande le cahier ; il n'est pas dans le sac.
;    2. Chartier, en A12           : on lui parle (A) : trois reponses, toutes bonnes : « Pas de cahier » (lever la main), « Je vois
;                                    Octave », « Rien, merci » (elle remarque et donne une feuille). Les deux premiers/troisieme finissent la mission.
;    3. Chartier, bureau           : seulement si on est alle voir Octave (il donne une feuille) : on le dit aussi a Mme Chartier.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1, rien n'est retire), quel que soit le chemin ;
;  Mme Chartier finit toujours la mission quand on lui parle ; Octave et Mme Chartier redisent leur texte d'avant apres la mission.
;
;  Les deux textes d'accueil d'avant (college_chartier_classe, college_octave_place) restent ce qu'ils etaient : le script de Mme Chartier
;  les redit d'abord ; celui d'Octave leur passe la main (`aller`, meme banque) quand la mission n'est pas en cours.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsCahierOublie", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  Mme Chartier (MOU-10)
; ------------------------------------------------------------
Script_CahierChartier:
    si DR_CAHIER_FINI, .fini
    si DR_CAHIER_PRIS, .suite
    autres_missions Script_CollegeChartier ; une autre mission est en cours : la Mme Chartier d'avant (une seule mission a la fois)
    mission M_CAHIER_OUBLIE         ; la mission commence : etape 1, zero point
    dire TEXTE_COLLEGE_CHARTIER_CLASSE ; son accueil d'avant
    dire TEXTE_CAHIER_CHARTIER_DEBUT
    points 1                        ; on a vu que le cahier manque
    note 1
    poser DR_CAHIER_PRIS
    etape 2
    fin
.suite
    si DR_CAHIER_OCTAVE, .octave
    relance .indice                 ; RELANCE : au 3e retour sans etre alle voir Octave, un petit conseil AVANT la question
.question
    choix TEXTE_CAHIER_CHARTIER_QUESTION
    selon .main, .versOctave, .rien
.main                               ; lever la main
    dire TEXTE_CAHIER_MAIN
    note 2
    aller .conclure
.rien                               ; ne rien dire : elle remarque
    dire TEXTE_CAHIER_RIEN
    note 4
.conclure                           ; dit + feuille + elle est au courant : trois points d'un coup
    dire TEXTE_CAHIER_RETENIR       ; TEXTES-H : « A retenir », dit par Timothee
    points 3
    poser DR_CAHIER_FINI
    fin_mission                     ; l'ecran de fin ; le script reprend ensuite
    fin
.indice                             ; l'indice (RELANCE) : un conseil, puis la question comme d'habitude (on ne bloque jamais)
    dire TEXTE_CAHIER_INDICE
    aller .question
.versOctave                         ; rien ne se perd : l'etape ne bouge pas
    dire TEXTE_CAHIER_VERS_OCTAVE
    fin
.octave                             ; Octave a deja donne la feuille : elle est au courant maintenant
    dire TEXTE_CAHIER_CHARTIER_OCTAVE
    dire TEXTE_CAHIER_RETENIR       ; TEXTES-H : « A retenir », dit par Timothee
    note 4
    points 1
    poser DR_CAHIER_FINI
    fin_mission
    fin
.fini
    aller Script_CollegeChartier    ; son texte de la rentree

; ------------------------------------------------------------
;  Octave (MOU-10)
; ------------------------------------------------------------
Script_CahierOctave:
    sinon DR_CAHIER_PRIS, .normal
    si DR_CAHIER_FINI, .normal
    si DR_CAHIER_OCTAVE, .normal
    dire TEXTE_CAHIER_OCTAVE_AIDE
    points 2                        ; il l'a dit, il a une feuille
    note 3
    poser DR_CAHIER_OCTAVE
    etape 3
    fin
.normal
    aller Script_CollegeOctave      ; sa place, trois reponses (scripts_college.asm)
