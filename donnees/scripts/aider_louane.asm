; ============================================================
;  Mission « Aider Louane » (paquet A du reservoir, A15, numero 32) : Louane a un peu peur ; on lui explique ce qu'on sait.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md). Meme forme que « Le premier plateau » (premier_plateau.asm).
;
;  Donnees : donnees/missions/aider_louane.txt (M_AIDER_LOUANE, 32) ; textes : donnees/textes/aider_louane.txt ;
;  drapeaux : aider_... (propres a l'eleve) ; ecran : donnees/ecrans/mou-05.txt (Louane, au parvis) ; AIGUILLAGE : donnees/scripts/perso_louane.asm.
;
;  DEROULE (une etape = une personne et un endroit) :
;    1. Louane, au parvis (MOU-05) : « J'ai un peu peur. Je ne sais pas ou aller. » La mission commence, puis la question :
;    2. « Qu'est-ce que tu sais ? » Trois reponses, toutes bonnes : la grille, la cour, le hall. Timothee explique ; Louane le remercie. Fin de mission.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1, rien n'est retire) ; chaque reponse finit la mission ;
;  si le jeu s'arrete entre la peur et la reponse, Louane repose la question (Script_AiderLouane, .question).
;
;  LIBRE, MAIS UNE SEULE MISSION A LA FOIS (docs/v2/42, section 2) : l'aiguillage de Louane ne la propose pas si une autre mission est en cours.
;
;  OBJET (OBJETS2) : la fin donne la carte de Louane, quelle que soit la reponse, une seule fois. Objet REUTILISE EN PLACE : la ligne
;  `ed_carte_masson` de donnees/collection/objets.txt (son numero ne change pas) s'affiche maintenant « Louane » (l'id garde l'ancien nom).
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsAiderLouane", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_AiderLouane:
    si DR_AIDER_PRIS, .question
    mission M_AIDER_LOUANE          ; la mission commence : etape 1, zero point
    dire TEXTE_AIDER_LOUANE_DEBUT
    points 1                        ; elle a dit sa peur
    note 1
    poser DR_AIDER_PRIS
    etape 2
.question
    choix TEXTE_AIDER_LOUANE_QUESTION
    selon .grille, .cour, .hall
.grille
    dire TEXTE_AIDER_LOUANE_GRILLE
    aller .merci
.cour
    dire TEXTE_AIDER_LOUANE_COUR
    aller .merci
.hall
    dire TEXTE_AIDER_LOUANE_HALL
.merci                              ; elle remercie quoi qu'il ait dit
    dire TEXTE_AIDER_LOUANE_MERCI
    note 2
    note 3
    note 4
    points 3                        ; il a explique : les trois derniers points d'un coup
    poser DR_AIDER_FINI
    donner_objet OBJET_ED_CARTE_MASSON  ; la carte de Louane (OBJETS2) : avant fin_mission, qui sauve la partie
    fin_mission                     ; l'ecran de fin ; le script reprend ensuite
    fin
