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
;   Mission 1 « Derriere la grille » (SIMPL-A : TROIS etapes, plus de panneau ni de question) : parler a Louane LANCE la mission (premier point,
;     carton, saison) et elle dit d'aller voir Samia -> Samia a la grille (deuxieme point) -> Malo dans la cour : « Qu'est-ce que tu vois ? »
;     (troisieme point, fin). Samia et Malo la lancent aussi si on les croise avant Louane (la premiere voix qu'on entend ouvre la visite).
;     Le panneau du parvis se lit encore, sans rien changer. Le drapeau DR_VISITE_PANNEAU est leve au lancement (il ne sert plus qu'aux tests/carnet).
;     RELANCE : Louane (Samia pas vue), Samia (Malo pas vu), Malo (Samia pas vue) donnent un indice au 3e retour de suite sans avancer.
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
    poser DR_VISITE_PANNEAU         ; SIMPL-A : le panneau n'est plus une etape ; ce drapeau dit « Louane a accueilli l'eleve » (premier point)
    points 1
    note 1
    etape 2                         ; deja pris : la suite est Samia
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
    dire TEXTE_VISITE_LOUANE_DEBUT  ; SIMPL-A : parler a Louane LANCE la mission (plus de question) ; elle dit d'aller voir Samia
    fin
.visite
    si DR_VISITE_SAMIA, .versMalo
    relance .indice                 ; SIMPL-A : 3e retour de suite sans avancer : un indice qui dit OU aller
.redit
    dire TEXTE_VISITE_LOUANE_GRILLE
    fin
.indice
    dire TEXTE_VISITE_INDICE_SAMIA
    aller .redit
.versMalo
    dire TEXTE_VISITE_LOUANE_MALO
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

; Le grand panneau (declencheur) : pendant la visite on le lit, c'est tout (SIMPL-A : plus une etape, plus de point). Relu : rien ne change.
Script_VisitePanneau:
    sinon DR_VISITE_GRILLE_PRIS, .normal
    si DR_VISITE_GRILLE_FINI, .normal
    dire TEXTE_VISITE_PANNEAU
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
    si DR_VISITE_SAMIA, .redit
    dire TEXTE_VISITE_SAMIA
    dire TEXTE_VISITE_SAMIA_MALO    ; SIMPL-A : Samia dit toujours d'aller voir Malo (plus de panneau a lire avant)
    poser DR_VISITE_SAMIA
    points 1
    note 2
    etape 3
    fin
.redit                              ; deja vue : on redit OU aller, et au 3e retour sans avancer un indice
    relance .indice
.redit2
    dire TEXTE_VISITE_SAMIA_MALO
    fin
.indice
    dire TEXTE_VISITE_INDICE_MALO
    aller .redit2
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
    ; (CINQ-LIEUX : la garde « une autre mission est en cours » est DEJA passee dans l'aiguillage de Malo, perso_malo.asm : la redire ici poserait la question deux fois)
    VisiteDebut
    aller Script_VisiteMalo
; --- mission 1 : « Qu'est-ce que tu vois ? » (trois reponses, toutes bonnes) ---
.grille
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
.manqueSamia
    relance .indiceSamia            ; SIMPL-A : 3e retour de suite sans avancer : un indice qui dit OU aller
.redit
    dire TEXTE_VISITE_MALO_MANQUE_SAMIA
    fin
.indiceSamia
    dire TEXTE_VISITE_INDICE_SAMIA_MALO
    aller .redit
; --- mission 2 : donner les cinq lieux ---
.debut2
    choix TEXTE_OFFRE_MALO          ; CINQ-LIEUX : Malo DEMANDE (avant, la mission commencait toute seule et bloquait les autres)
    selon .ouiLieux, .nonLieux
.nonLieux
    poser DR_VISITE_GRILLE_PLUS_TARD ; SIMPL-A : drapeau libere (la grille ne se propose plus) : il dit « les cinq lieux, plus tard » (voir MaloAiguillage)
    dire TEXTE_OFFRE_MALO_NON       ; « Plus tard » : rien n'est commence, Malo redemandera
    fin
.ouiLieux
    dire TEXTE_OFFRE_MALO_OUI       ; TEXTES : Timothee redit « Oui » avant la suite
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

; Le plan : on le lit, et c'est tout (CINQ-LIEUX : plus aucune question, aucune mauvaise reponse). Les trois lieux du plan (infirmerie,
; CDI, toilettes) sont trouves d'un coup : trois points, trois notes, comme avant. Relu : rien ne change.
Script_VisitePlan:
    sinon DR_VISITE_LIEUX_PRIS, .normal
    si DR_VISITE_LIEUX_FINI, .normal
    dire TEXTE_VISITE_PLAN
    si DR_VISITE_INFIRMERIE, .cdi
    poser DR_VISITE_INFIRMERIE
    points 1
    note 2
.cdi
    si DR_VISITE_CDI, .toilettes
    poser DR_VISITE_CDI
    points 1
    note 3
.toilettes
    si DR_VISITE_TOILETTES, .suite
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
;  Quand les cinq sont trouves : la mission FINIT sur place (CINQ-LIEUX), puis la scene du bus et la fin de l'episode.
; ------------------------------------------------------------
Visite_LieuxSuite:
    sinon DR_VISITE_VS, .karim
    sinon DR_VISITE_INFIRMERIE, .plan
    sinon DR_VISITE_CDI, .plan
    sinon DR_VISITE_TOILETTES, .plan
    sinon DR_VISITE_SELF, .lila
    si DR_VISITE_LIEUX_TOUT, .encore
    poser DR_VISITE_LIEUX_TOUT      ; CINQ-LIEUX : la mission finit ICI, sur place (plus de retour chez Malo : trois etapes seulement)
    dire TEXTE_VISITE_TOUT_TROUVE
    poser DR_VISITE_LIEUX_FINI
    fin_mission
    dire TEXTE_VISITE_FIN_BUS
    fin_episode
    apres_episode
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
