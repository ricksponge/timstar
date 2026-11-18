; ============================================================
;  Scripts du college Romain Rolland et des deux maisons de Timothee (ticket T69, GitHub #169)
;
;  Textes : donnees/textes/college.txt et donnees/textes/deux_maisons.txt (ecrits et relus avant ce ticket : on les branche,
;  on ne les reecrit pas). Ecrans : MOU-01 a MOU-03, MOU-05 a MOU-12, INT-07 a INT-11 (donnees/ecrans/).
;  Tous ces scripts sont dans la SECONDE banque des scripts (BANQUE_SCRIPTS_SUITE, ticket T65) : un fichier d'ecran ecrit
;  `script=Nom` et l'outil met le bit 15 sur l'adresse tout seul.
;
;  QUI LES LANCE
;   - un personnage : `perso ... script=Nom` (touche A devant lui, comme au bourg) ;
;   - un panneau, un plan, une plaque, un objet : `declencheur ... mode=a script=Nom` (touche A devant la zone ; src/lecture.asm) ;
;   - une SCENE, qu'aucun ecran ne lance seul (elle est ecrite ici, un episode la prendra) :
;       Script_CollegeLiseCouloir   Lise vient chercher Timothee dans le couloir (« Quand elle est venue le chercher »)
;       Script_MatinPapa, Script_MatinMaman   le matin, d'ou l'on part
;       Script_CheminCarrefour      l'indice du jeu « Le chemin de demain »
;
;  Les regles de confort de l'auteur tiennent ici : une boite = une consigne, aucun point en jeu (`points` n'est jamais
;  ecrit dans ce fichier : se tromper ne coute rien), rien ne presse, une reponse ne ferme aucune porte.
;  Les drapeaux sont propres a l'eleve (donnees/drapeaux.txt, `@propre eleve`) : ils retiennent seulement « deja vu ».
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsCollege", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  LE PARVIS (MOU-05)
; ------------------------------------------------------------

; Le grand panneau du parvis (declencheur, une boite sans nom)
Script_CollegePanneau:
    dire TEXTE_COLLEGE_PANNEAU
    fin

; Ryan, 6e. La premiere fois il se presente. Si Timothee a vu son cahier oublie chez maman, il lui prete une feuille
; (une seule fois). Ensuite, la question de copains : « Tu dors ou ce soir ? » (deux reponses, aucune ne change rien).
Script_CollegeRyan:
    sinon DR_COLLEGE_RYAN_VU, .premiere
    sinon DR_MAISON_CAHIER_OUBLIE, .soir
    si DR_COLLEGE_FEUILLE_PRISE, .soir
    dire TEXTE_OUBLI_COLLEGE_FEUILLE
    poser DR_COLLEGE_FEUILLE_PRISE
    fin
.soir
    choix TEXTE_RYAN_OU_DORS
    selon .papa, .maman
.papa
    dire TEXTE_RYAN_OU_DORS_PAPA
    fin
.maman
    dire TEXTE_RYAN_OU_DORS_MAMAN
    fin
.premiere
    dire TEXTE_COLLEGE_RYAN_PARVIS
    poser DR_COLLEGE_RYAN_VU
    fin

; Louane, 6e : « J'ai un peu peur. Et toi ? » Les trois reponses sont bonnes ; elle repond a chacune.
Script_CollegeLouane:
    choix TEXTE_COLLEGE_LOUANE_PARVIS
    selon .moiAussi, .unPeu, .caVa
.moiAussi
    dire TEXTE_COLLEGE_LOUANE_MOI_AUSSI
    fin
.unPeu
    dire TEXTE_COLLEGE_LOUANE_UN_PEU
    fin
.caVa
    dire TEXTE_COLLEGE_LOUANE_CA_VA
    fin

; ------------------------------------------------------------
;  LA GRILLE (MOU-06), LA COUR (MOU-07)
; ------------------------------------------------------------

; Samia, vie scolaire, a la grille : elle regarde le carnet, puis la fois suivante elle se presente.
Script_CollegeSamia:
    sinon DR_COLLEGE_SAMIA_VUE, .premiere
    dire TEXTE_COLLEGE_SAMIA_GRILLE_BIS
    fin
.premiere
    dire TEXTE_COLLEGE_SAMIA_GRILLE
    poser DR_COLLEGE_SAMIA_VUE
    fin

; Malo, 4e : il montre le hall ; la fois suivante il redit le chemin.
Script_CollegeMalo:
    sinon DR_COLLEGE_MALO_VU, .premiere
    dire TEXTE_COLLEGE_MALO_COUR_BIS
    fin
.premiere
    dire TEXTE_COLLEGE_MALO_COUR
    poser DR_COLLEGE_MALO_VU
    fin

; Agathe, 5e
Script_CollegeAgathe:
    dire TEXTE_COLLEGE_AGATHE_COUR
    fin

; L'enseigne du self, au-dessus de sa porte (declencheur)
Script_CollegePorteSelf:
    dire TEXTE_COLLEGE_PORTE_SELF
    fin

; ------------------------------------------------------------
;  LE HALL (MOU-08), LE COULOIR (MOU-09)
; ------------------------------------------------------------

; Karim, vie scolaire : il se presente, puis explique les numeros de salle.
Script_CollegeKarim:
    sinon DR_COLLEGE_KARIM_VU, .premiere
    dire TEXTE_COLLEGE_KARIM_NUMEROS
    fin
.premiere
    dire TEXTE_COLLEGE_KARIM_HALL
    poser DR_COLLEGE_KARIM_VU
    fin

; Le plan du college, au mur du hall (declencheur)
Script_CollegePlan:
    dire TEXTE_COLLEGE_PLAN
    fin

; Hugo cherche sa salle
Script_CollegeHugo:
    dire TEXTE_COLLEGE_HUGO_COULOIR
    fin

; SCENE (aucun ecran ne la lance seul) : Lise vient proposer son aide dans le couloir. Trois reponses, toutes accueillies :
; « Oui, merci », « Je regarde », « Plus tard » (sa porte reste ouverte).
Script_CollegeLiseCouloir:
    choix TEXTE_COLLEGE_LISE_COULOIR
    selon .oui, .regarde, .plusTard
.oui
    dire TEXTE_COLLEGE_LISE_COULOIR_OUI
    fin
.regarde
    dire TEXTE_COLLEGE_LISE_COULOIR_REGARDE
    fin
.plusTard
    dire TEXTE_COLLEGE_LISE_COULOIR_PLUS_TARD
    fin

; ------------------------------------------------------------
;  LA SALLE A12 (MOU-10), LE SELF (MOU-11)
; ------------------------------------------------------------

; Mme Chartier, professeure principale
Script_CollegeChartier:
    dire TEXTE_COLLEGE_CHARTIER_CLASSE
    fin

; Octave offre la place a cote de lui : trois reponses, aucune ne cree de dette (« je te garde la place pour demain »).
Script_CollegeOctave:
    choix TEXTE_COLLEGE_OCTAVE_PLACE
    selon .oui, .devant, .saisPas
.oui
    dire TEXTE_COLLEGE_OCTAVE_OUI
    fin
.devant
    dire TEXTE_COLLEGE_OCTAVE_DEVANT
    fin
.saisPas
    dire TEXTE_COLLEGE_OCTAVE_SAIS_PAS
    fin

; Lila, au self
Script_CollegeLila:
    dire TEXTE_COLLEGE_LILA_SELF
    fin

; ------------------------------------------------------------
;  LE BUREAU DE LISE (MOU-12) : la porte est ouverte
; ------------------------------------------------------------

; Lise. 1re fois : elle se presente (« Ma porte est ouverte »). 2e fois : « Tu veux me dire quelque chose ? » avec trois
; reponses (« Je suis perdu », « Il y a du bruit », « Juste bonjour »). Ensuite : un simple bonjour.
Script_CollegeLiseBureau:
    sinon DR_COLLEGE_LISE_VUE, .visite
    si DR_COLLEGE_LISE_BUREAU_VU, .bis
    poser DR_COLLEGE_LISE_BUREAU_VU
    choix TEXTE_COLLEGE_LISE_BUREAU
    selon .perdu, .bruit, .bonjour
.perdu
    dire TEXTE_COLLEGE_LISE_PERDU
    fin
.bruit
    dire TEXTE_COLLEGE_LISE_BRUIT
    fin
.bonjour
    dire TEXTE_COLLEGE_LISE_BONJOUR
    fin
.bis
    dire TEXTE_COLLEGE_LISE_BIS
    fin
.visite
    dire TEXTE_COLLEGE_LISE_VISITE
    poser DR_COLLEGE_LISE_VUE
    fin

; ------------------------------------------------------------
;  LES DEUX MAISONS (MOU-01, MOU-02, INT-07, INT-09, INT-11) : un fait ordinaire, rien n'est explique
; ------------------------------------------------------------

; Les deux plaques de rue (declencheurs sur le mur, MOU-01 et MOU-02)
Script_PlaqueRuePaulRivet:
    dire TEXTE_PLAQUE_RUE_PAUL_RIVET
    fin

Script_PlaqueSquareFrancoisRude:
    dire TEXTE_PLAQUE_SQUARE_FRANCOIS_RUDE
    fin

; SCENES du matin (un episode les lance, selon la maison d'ou l'on part)
Script_MatinPapa:
    dire TEXTE_MATIN_PAPA
    fin

Script_MatinMaman:
    dire TEXTE_MATIN_MAMAN
    fin

; SCENE : l'indice du jeu « Le chemin de demain »
Script_CheminCarrefour:
    dire TEXTE_CHEMIN_CARREFOUR
    fin

; Le sac de sport, par terre dans la chambre chez papa (INT-11, declencheur) : une affaire oubliee, ca s'arrange
Script_OubliSacSport:
    dire TEXTE_OUBLI_SAC_SPORT
    fin

; Le cahier, sur la table chez maman (INT-09, declencheur) : Ryan pretera une feuille (Script_CollegeRyan)
Script_OubliCahier:
    dire TEXTE_OUBLI_CAHIER
    poser DR_MAISON_CAHIER_OUBLIE
    fin
