; ============================================================
;  Mission « Le jeu de roles » (paquet A du reservoir, A16, numero 8, episode 9) : Agathe joue une petite perdue, Timothee est l'adulte qui aide.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md). Version sans mecanique de moteur de la scene d'empathie (la classe devient la cour).
;
;  Donnees : donnees/missions/le_jeu_de_roles.txt (M_LE_JEU_DE_ROLES, 8) ; textes : donnees/textes/le_jeu_de_roles.txt ; drapeaux : roles_... (propres a l'eleve) ;
;  ecran : donnees/ecrans/mou-07.txt (Agathe, dans la cour) ; AIGUILLAGE : donnees/scripts/perso_agathe.asm.
;
;  DEROULE (une etape = une personne et un endroit) :
;    1. Agathe, dans la cour (MOU-07) : « On joue a un jeu ? Je suis perdue et toi, tu m'aides. » (Oui / Plus tard). La mission commence, un point.
;    2. « Snif... Je suis perdue. » Trois questions calmes, toutes bonnes : « Ton prenom ? » / « On s'assoit ? » / « Je suis la. » Agathe repond.
;       Elle dit la regle (si on est perdu, on reste la et on cherche un adulte), donne l'autocollant « le preau » (objet existant), fin de mission.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1) ; chaque reponse finit la mission. Aucun chronometre.
;  UNE SEULE MISSION A LA FOIS (docs/v2/42, section 2) : l'aiguillage d'Agathe ne la propose pas si une autre mission est en cours.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsLeJeuDeRoles", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_RolesAgathe:
    si DR_ROLES_PRIS, .question
    mission M_LE_JEU_DE_ROLES           ; la mission commence : etape 1, zero point
    dire TEXTE_ROLES_DEBUT
    points 1                            ; elle a dit qu'elle est perdue
    note 1
    poser DR_ROLES_PRIS
    etape 2
.question
    choix TEXTE_ROLES_QUESTION
    selon .prenom, .assoir, .present
.prenom
    dire TEXTE_ROLES_PRENOM
    aller .fin
.assoir
    dire TEXTE_ROLES_ASSOIR
    aller .fin
.present
    dire TEXTE_ROLES_PRESENT
.fin                                    ; elle dit la regle quelle que soit la question
    dire TEXTE_ROLES_FIN
    note 2
    note 3
    note 4
    points 3                            ; il a aide : les trois derniers points d'un coup
    poser DR_ROLES_FINI
    donner_objet OBJET_EL_PREAU         ; l'autocollant « le preau » (objet existant) : avant fin_mission, qui sauve la partie
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin
