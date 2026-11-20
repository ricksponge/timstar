; ============================================================
;  Mission d'essai « Le panneau tombe » (ticket T19). Depuis T84 : un fichier de script par mission, dans donnees/scripts/.
;  Ce fichier est inclus tout seul par la fabrication (aucune liste a tenir). Les regles d'un fichier de mission sont dans
;  donnees/scripts/LISEZMOI.md. En bref : une ligne SECTION en banque (ROMX, BANK[BANQUE_SCRIPTS]), des etiquettes
;  Script_<Mission><Qui>, seulement les macros de src/script.inc (jamais de code machine).
;
;  Elle montre toute la chaine : prise de mission, etapes, notes, points, compte rendu, ecran de fin.
;  Ce n'est PAS « Le doudou perdu » (T22). Donnees : donnees/missions/essai.txt ; textes :
;  donnees/textes/mission_essai.txt ; drapeaux : panneau_pris, panneau_sophie_vue, panneau_rendu.
;
;  Deroulement (les etapes sont celles du fichier de la mission) :
;    1. Nadia Morel (BOURG-06) donne la mission               etape 1, puis etape 2 « Aller voir Sophie »
;    2. Sophie Garnier (BOURG-04), sur la place               etape 3 « Questionner Sophie », notes 1 et 2,
;                                                             puis etape 4 « Rendre compte »
;    3. Retour chez Nadia : deux questions, puis fin_mission  ecran de fin avec l'appreciation
;  Les 4 points d'attention : la bonne question a Sophie (1), la politesse envers elle (1), l'heure (1), la cause (1).
;  Seuils : 2 points = « Bon travail », 3 points ou plus = « Excellent travail ».
;  Les drapeaux servent a savoir ou en est la mission (il n'y a pas de commande qui lit l'etape).
; ============================================================

SECTION "ScriptsMissionEssai", ROMX, BANK[BANQUE_SCRIPTS]

; Nadia (BOURG-06) : jusqu'a T22, Script_Bourg06Nadia sautait ici. Depuis T22, Nadia est un temoin de « Le doudou perdu » :
; seul le test de la mission d'essai (tools/tests/test_missions.py) rebranche ce script.
Script_PanneauNadia:
    si DR_PANNEAU_RENDU, .fini
    si DR_PANNEAU_SOPHIE_VUE, .compteRendu
    si DR_PANNEAU_PRIS, .rappel
    mission M_PANNEAU_ECOLE         ; la mission commence : etape 1, zero point
    dire TEXTE_PANNEAU_NADIA_DEBUT
    poser DR_PANNEAU_PRIS
    etape 2
    fin
.rappel
    dire TEXTE_PANNEAU_NADIA_RAPPEL
    fin
.compteRendu                        ; question 1 : l'heure (reponse 1 = juste)
    choix TEXTE_PANNEAU_NADIA_Q1
    selon .q1Faux, .q1Juste, .q1Faux
.q1Juste
    points 1
.q1Faux                             ; question 2 : la cause (reponse 2 = juste)
    choix TEXTE_PANNEAU_NADIA_Q2
    selon .q2Faux, .q2Faux, .q2Juste
.q2Juste
    points 1
.q2Faux
    dire TEXTE_PANNEAU_NADIA_MERCI
    poser DR_PANNEAU_RENDU
    fin_mission                     ; l'ecran de fin ; le script reprend ensuite
    fin
.fini
    dire TEXTE_PANNEAU_NADIA_FIN
    fin

; Sophie (BOURG-04) : jusqu'a T22, Script_Bourg04Sophie sautait ici quand la mission avait ete prise. Depuis T22 Sophie
; est un temoin de « Le doudou perdu » : plus rien ne saute ici dans le jeu, seul le test de la mission d'essai
; (tools/tests/test_missions.py) la rebranche. EXPORT : pour que le symbole figure dans le fichier .sym.
EXPORT Script_PanneauSophie
Script_PanneauSophie:
    si DR_PANNEAU_SOPHIE_VUE, .deja
    etape 3
    choix TEXTE_PANNEAU_SOPHIE_A    ; « Que demandez-vous ? » : la reponse 2 est la bonne question
    note 1                          ; elle a dit l'heure : le carnet l'ecrit
    selon .peu, .peu, .vent
.peu
    dire TEXTE_PANNEAU_SOPHIE_PEU
    aller .politesse
.vent
    points 1
    note 2                          ; le vent de la nuit
    dire TEXTE_PANNEAU_SOPHIE_VENT
.politesse                          ; « Que repondez-vous ? » : la reponse 0 est la polie
    choix TEXTE_PANNEAU_SOPHIE_FIN
    selon .merci, .sec
.merci
    points 1
.sec
    dire TEXTE_PANNEAU_SOPHIE_ADIEU
    poser DR_PANNEAU_SOPHIE_VUE
    etape 4
    fin
.deja
    dire TEXTE_PANNEAU_SOPHIE_DEJA
    fin
