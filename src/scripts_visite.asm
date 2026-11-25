; ============================================================
;  Episode 1 de Timothee, « La visite » (ticket T77, GitHub #187) : LE MODELE des treize autres episodes de l'eleve.
;  La recette pas a pas : docs/v2/30-recette-d-un-episode.md.
;
;  Donnees : donnees/missions/visite.txt (M_DERRIERE_LA_GRILLE 10, M_CINQ_LIEUX 11) ; textes : donnees/textes/visite.txt ;
;  drapeaux : visite_... (donnees/drapeaux.txt, propres a l'eleve) ; episode : eleve_01_la_visite (donnees/episodes/aventures.txt).
;  Tous les scripts sont dans la SECONDE banque des scripts (BANQUE_SCRIPTS_SUITE) : un fichier d'ecran ecrit `script=Nom`.
;
;  LES ECRANS (docs/v2/20 dit COL-xx, les donnees MOU-xx) : COL-01 = MOU-05 le parvis, COL-02 = MOU-06 la grille et MOU-07 la cour,
;  A0H = MOU-08 le hall, SELF = MOU-11. COL-03 (le preau) n'existe pas : la cour suffit. Aucun ecran pour l'infirmerie, le CDI et
;  les toilettes : on les trouve SUR LE PLAN du hall.
;
;  DEROULE
;   Mission 1 « Derriere la grille » (3 points, un par temps fort, dans l'ordre qu'on veut mais le chemin les range) :
;     le panneau du parvis (MOU-05) -> Samia a la grille (MOU-06) -> Malo dans la cour (MOU-07) : « Qu'est-ce que tu vois ? »
;     Louane lance l'episode (carton, saison, mission). Samia et Malo le lancent aussi si on les croise avant elle.
;   Mission 2 « Cinq lieux du plan » (5 points) : Malo la donne ; cinq lieux, DANS L'ORDRE QU'ON VEUT :
;     la vie scolaire (Karim, MOU-08), l'infirmerie, le CDI et les toilettes (trois questions au plan du hall, MOU-08),
;     le self (Lila, MOU-11). Les cinq trouves, on retourne voir Malo : il donne le plan plie, puis la scene du bus et `fin_episode`.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER
;    - aucun point n'est jamais retire ; tous sont donnes en avancant (donc niveau 3, et l'eleve ne voit aucun score) ;
;    - une mauvaise reponse au plan ramene a la meme question apres une phrase qui aide : on perd du temps, rien d'autre ;
;    - on peut relire un panneau, un plan, une replique : ils redisent la meme chose sans rien redonner ;
;    - ce qui manque, un personnage le redit (Malo, Louane, Samia).
;
;  UN ECRAN, PLUSIEURS EPOQUES. Ces ecrans servent aussi a la rentree : chaque personnage de la visite regarde l'etat de l'episode
;  (les drapeaux des deux missions, jamais un drapeau « a part » : « Rejouer » les baisse tous) et, quand la visite est finie, passe la
;  main a son script de la rentree (`aller Script_CollegeXxx`, scripts_college.asm, meme banque). Modele, a copier :
;      sinon DR_VISITE_GRILLE_PRIS, .debut        mission 1 pas commencee : on la commence
;      sinon DR_VISITE_GRILLE_FINI, .visite       mission 1 en cours
;      sinon DR_VISITE_LIEUX_FINI, .visite        mission 2 pas finie
;      aller Script_CollegeXxx                    tout est fini : le personnage ordinaire
;
;  PROVISOIRE (ticket a ouvrir : changement d ecran en script, et ecran de fin de mission de l eleve) : le plan « plie » n est qu une phrase (aucun objet de collection n'est donne) ; la scene du bus se joue sur l'ecran
;  de la cour (aucune commande de script ne change d'ecran) ; Timothee commence dans sa chambre, pas devant le portail (T72) : on
;  rejoint le parvis a pied. Le ticket qui voudra autre chose enleve ces trois lignes.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsVisite", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  VisiteDebut : l'ouverture de l'episode (entre dans l'episode, regle la saison et le moment, montre le carton, commence la mission 1).
;  Trois personnages la lancent (Louane, Samia, Malo) : la premiere voix qu'on entend ouvre la visite.
; ------------------------------------------------------------
MACRO VisiteDebut
    episode EP_ELEVE_01_LA_VISITE
    saison SAISON_ETE
    moment MOMENT_JOUR
    carton                          ; « Episode 1 / La visite / juin, en CM2 » ; la partie est gardee ; le script reprend apres
    mission M_DERRIERE_LA_GRILLE
    poser DR_VISITE_GRILLE_PRIS
ENDM

; ------------------------------------------------------------
;  MOU-05 : le parvis (Louane, Ryan, le panneau)
; ------------------------------------------------------------
Script_VisiteLouane:
    sinon DR_VISITE_GRILLE_PRIS, .debut
    sinon DR_VISITE_GRILLE_FINI, .visite
    sinon DR_VISITE_LIEUX_FINI, .apres
    aller Script_CollegeLouane
.debut
    VisiteDebut
    dire TEXTE_VISITE_LOUANE_DEBUT
    fin
.visite
    sinon DR_VISITE_PANNEAU, .panneau
    dire TEXTE_VISITE_LOUANE_GRILLE
    fin
.panneau
    dire TEXTE_VISITE_LOUANE_PANNEAU
    fin
.apres
    dire TEXTE_VISITE_LOUANE_APRES
    fin

Script_VisiteRyan:
    sinon DR_VISITE_GRILLE_PRIS, .visite
    sinon DR_VISITE_GRILLE_FINI, .visite
    sinon DR_VISITE_LIEUX_FINI, .visite
    aller Script_CollegeRyan
.visite
    dire TEXTE_VISITE_RYAN
    fin

; Le grand panneau (declencheur) : un point la premiere fois, ensuite on le relit sans rien changer.
Script_VisitePanneau:
    sinon DR_VISITE_GRILLE_PRIS, .normal
    si DR_VISITE_GRILLE_FINI, .normal
    dire TEXTE_VISITE_PANNEAU
    si DR_VISITE_PANNEAU, .fin
    poser DR_VISITE_PANNEAU
    points 1
    note 1
    si DR_VISITE_SAMIA, .malo       ; ordre libre : Samia deja vue, l'agenda passe directement a Malo
    etape 2
    dire TEXTE_VISITE_PANNEAU_LOUANE        ; T95 : c'est Louane, une personne, qui lit avec l'eleve et dit ou aller
    fin
.malo
    etape 3
    dire TEXTE_VISITE_PANNEAU_LOUANE_MALO
.fin
    fin
.normal
    aller Script_CollegePanneau

; ------------------------------------------------------------
;  MOU-06 : la grille (Samia)
; ------------------------------------------------------------
Script_VisiteSamia:
    sinon DR_VISITE_GRILLE_PRIS, .debut
    sinon DR_VISITE_GRILLE_FINI, .visite
    sinon DR_VISITE_LIEUX_FINI, .apres
    aller Script_CollegeSamia
.debut
    VisiteDebut
    aller Script_VisiteSamia        ; la mission est commencee : on rejoue la meme entree, qui prend l'autre chemin
.visite
    dire TEXTE_VISITE_SAMIA
    sinon DR_VISITE_PANNEAU, .louane
    dire TEXTE_VISITE_SAMIA_MALO
    aller .point
.louane                             ; T95 : le panneau n'est pas lu, Samia renvoie vers Louane (Malo le demanderait de toute facon)
    dire TEXTE_VISITE_SAMIA_LOUANE
.point
    si DR_VISITE_SAMIA, .fin
    poser DR_VISITE_SAMIA
    points 1
    note 2
    sinon DR_VISITE_PANNEAU, .fin   ; l'agenda reste sur Louane, au panneau
    etape 3
.fin
    fin
.apres
    dire TEXTE_VISITE_SAMIA_APRES
    fin

; ------------------------------------------------------------
;  MOU-07 : la cour (Malo : fin de la mission 1, puis toute la mission 2)
; ------------------------------------------------------------
Script_VisiteMalo:
    sinon DR_VISITE_GRILLE_PRIS, .debut1
    sinon DR_VISITE_GRILLE_FINI, .grille
    sinon DR_VISITE_LIEUX_PRIS, .debut2
    sinon DR_VISITE_LIEUX_FINI, .lieux
    aller Script_CollegeMalo
.debut1
    autres_missions Script_CollegeMalo ; M2 : une autre mission est en cours : Malo n'ouvre pas la visite (une seule mission a la fois)
    VisiteDebut
    aller Script_VisiteMalo
; --- mission 1 : « Qu'est-ce que tu vois ? » (trois reponses, toutes bonnes) ---
.grille
    sinon DR_VISITE_PANNEAU, .manquePanneau
    sinon DR_VISITE_SAMIA, .manqueSamia
    choix TEXTE_VISITE_MALO_COUR
    selon .monde, .portes, .grand
.monde
    dire TEXTE_VISITE_COUR_MONDE
    aller .finGrille
.portes
    dire TEXTE_VISITE_COUR_PORTES
    aller .finGrille
.grand
    dire TEXTE_VISITE_COUR_GRAND
.finGrille
    dire TEXTE_VISITE_COUR_FIN
    points 1
    note 3
    poser DR_VISITE_GRILLE_FINI
    fin_mission                     ; l'ecran de fin, puis le coffre ; le script reprend ensuite
    sauver                          ; « Partie gardee. »
    fin
.manquePanneau
    dire TEXTE_VISITE_MALO_MANQUE_PANNEAU
    fin
.manqueSamia
    dire TEXTE_VISITE_MALO_MANQUE_SAMIA
    fin
; --- mission 2 : donner les cinq lieux ---
.debut2
    autres_missions Script_CollegeMalo ; M2 : idem pour « Cinq lieux »
    mission M_CINQ_LIEUX
    poser DR_VISITE_LIEUX_PRIS
    dire TEXTE_VISITE_MALO_LIEUX
    fin
.lieux
    si DR_VISITE_LIEUX_TOUT, .rendu
    dire TEXTE_VISITE_MALO_RAPPEL
    fin
.rendu                              ; les cinq lieux sont trouves : le plan plie, la fin de la mission, la scene du bus, la fin de l'episode
    dire TEXTE_VISITE_MALO_FIN
    poser DR_VISITE_LIEUX_FINI
    fin_mission
    dire TEXTE_VISITE_FIN_BUS
    fin_episode                     ; l'ecran de fin d'episode, puis le coffre dore ; la partie est gardee aux deux ecrans
    apres_episode                   ; T85 : s'il reste un episode avec des missions on y entre, sinon la fin du jeu (la macro finit le script)

; ------------------------------------------------------------
;  MOU-08 : le hall (Karim = lieu 1, le plan = lieux 2 a 4)
;  Hors de la mission 2 : les personnages et le plan ordinaires.
; ------------------------------------------------------------
Script_VisiteKarim:
    sinon DR_VISITE_LIEUX_PRIS, .normal
    si DR_VISITE_LIEUX_FINI, .normal
    si DR_VISITE_VS, .deja
    dire TEXTE_VISITE_KARIM
    poser DR_VISITE_VS
    points 1
    note 1
    aller Visite_LieuxSuite
.deja
    dire TEXTE_VISITE_KARIM_DEJA
    fin
.normal
    aller Script_CollegeKarim

; Le plan : on le lit, puis trois questions, une a la fois. Un lieu deja trouve n'est pas redemande.
Script_VisitePlan:
    sinon DR_VISITE_LIEUX_PRIS, .normal
    si DR_VISITE_LIEUX_FINI, .normal
    dire TEXTE_VISITE_PLAN
.infirmerie
    si DR_VISITE_INFIRMERIE, .cdi
    choix TEXTE_VISITE_Q_INFIRMERIE ; 0 = A03 (juste), 1 = A12, 2 = la cour
    selon .infOui, .infNon, .infNon
.infNon
    dire TEXTE_VISITE_NON_INFIRMERIE
    aller .infirmerie               ; on perd du temps, jamais un point : la question revient
.infOui
    dire TEXTE_VISITE_OK_INFIRMERIE
    poser DR_VISITE_INFIRMERIE
    points 1
    note 2
.cdi
    si DR_VISITE_CDI, .toilettes
    choix TEXTE_VISITE_Q_CDI        ; 0 = A04 (juste), 1 = A03, 2 = le self
    selon .cdiOui, .cdiNon, .cdiNon
.cdiNon
    dire TEXTE_VISITE_NON_CDI
    aller .cdi
.cdiOui
    dire TEXTE_VISITE_OK_CDI
    poser DR_VISITE_CDI
    points 1
    note 3
.toilettes
    si DR_VISITE_TOILETTES, .suite
    choix TEXTE_VISITE_Q_TOILETTES  ; 0 = a droite (juste), 1 = a gauche, 2 = la cour
    selon .toiOui, .toiNon, .toiNon
.toiNon
    dire TEXTE_VISITE_NON_TOILETTES
    aller .toilettes
.toiOui
    dire TEXTE_VISITE_OK_TOILETTES
    poser DR_VISITE_TOILETTES
    points 1
    note 4
.suite
    aller Visite_LieuxSuite
.normal
    aller Script_CollegePlan

; ------------------------------------------------------------
;  MOU-11 : le self (Lila = lieu 5)
; ------------------------------------------------------------
Script_VisiteLila:
    sinon DR_VISITE_LIEUX_PRIS, .normal
    si DR_VISITE_LIEUX_FINI, .normal
    si DR_VISITE_SELF, .deja
    dire TEXTE_VISITE_LILA
    poser DR_VISITE_SELF
    points 1
    aller Visite_LieuxSuite
.deja
    dire TEXTE_VISITE_LILA_DEJA
    fin
.normal
    aller Script_CollegeLila

; ------------------------------------------------------------
;  Visite_LieuxSuite : apres chaque lieu. T95 : l'agenda nomme toujours LE PREMIER lieu qui manque (ordre libre, l'etape peut reculer) :
;    etape 1 Karim (vie scolaire) ; etape 2 le plan (infirmerie, CDI, toilettes : les trois d'un coup) ; etape 3 Lila (le self).
;  Quand les cinq sont trouves : une phrase, et la mission passe a l'etape 4 (Malo).
; ------------------------------------------------------------
Visite_LieuxSuite:
    sinon DR_VISITE_VS, .karim
    sinon DR_VISITE_INFIRMERIE, .plan
    sinon DR_VISITE_CDI, .plan
    sinon DR_VISITE_TOILETTES, .plan
    sinon DR_VISITE_SELF, .lila
    si DR_VISITE_LIEUX_TOUT, .encore
    poser DR_VISITE_LIEUX_TOUT
    etape 4
    dire TEXTE_VISITE_TOUT_TROUVE
    fin
.karim
    etape 1
    fin
.plan
    etape 2
    fin
.lila
    etape 3
.encore
    fin
