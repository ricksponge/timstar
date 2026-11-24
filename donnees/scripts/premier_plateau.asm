; ============================================================
;  Mission « Le premier plateau » (paquet A du reservoir, A10, numero 17) : le self a un sens.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md). Meme forme que « Oser demander » (oser_demander.asm).
;
;  Donnees : donnees/missions/premier_plateau.txt (M_PREMIER_PLATEAU, 17) ; textes : donnees/textes/premier_plateau.txt ;
;  drapeaux : plateau_... (propres a l'eleve) ; ecran : donnees/ecrans/mou-11.txt (Lila, au self).
;
;  DEROULE (une etape = une personne et un endroit) :
;    1. Lila, au self (MOU-11) : elle dit son texte d'accueil, puis le sens du self (plateau, comptoir, table, sortie).
;    2. Lila, au self          : on lui reparle : « Ou veux-tu t'asseoir ? » Trois reponses, toutes bonnes (pres de Lila, au bout, seul).
;                                Puis elle rappelle qu'on rapporte le plateau a la sortie. Fin de mission.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1), quel que soit le choix.
;
;  PARTAGE DE LILA : un personnage n'a qu'UN script. Script_PlateauLila passe la main a Script_VisiteLila (meme banque) PENDANT « Cinq lieux »
;  (drapeaux visite_lieux_...) et apres sa mission : rien ne change pour la visite. RISQUE : si T95 renomme DR_VISITE_LIEUX_PRIS / _FINI,
;  `make` refuse ce fichier : corriger ces deux lignes.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPremierPlateau", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_PlateauLila:
    sinon DR_VISITE_LIEUX_PRIS, .libre  ; la visite n'a pas commence « Cinq lieux »...
    si DR_VISITE_LIEUX_FINI, .libre     ; ... ou elle est finie : Lila est libre
    aller Script_VisiteLila             ; « Cinq lieux » en cours : c'est la Lila de la visite
.libre
    si DR_PLATEAU_FINI, .autre
    si DR_PLATEAU_PRIS, .suite
    mission M_PREMIER_PLATEAU           ; la mission commence : etape 1, zero point
    dire TEXTE_COLLEGE_LILA_SELF        ; son accueil d'avant
    dire TEXTE_PLATEAU_LILA_DEBUT
    points 1                            ; on connait le sens du self
    note 1
    poser DR_PLATEAU_PRIS
    etape 2
    fin
.suite
    choix TEXTE_PLATEAU_LILA_QUESTION
    selon .pres, .bout, .seul
.pres
    dire TEXTE_PLATEAU_LILA_PRES
    aller .fin
.bout
    dire TEXTE_PLATEAU_LILA_BOUT
    aller .fin
.seul
    dire TEXTE_PLATEAU_LILA_SEUL
.fin                                    ; la place est choisie : le plateau, trois points d'un coup
    note 2
    note 3
    dire TEXTE_PLATEAU_LILA_FIN
    note 4
    points 3
    poser DR_PLATEAU_FINI
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin
.autre
    aller Script_VisiteLila             ; son texte de la rentree
