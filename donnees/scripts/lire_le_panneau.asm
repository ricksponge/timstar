; ============================================================
;  Mission « Lire le panneau » (paquet A du reservoir, A14, numero 31) : l'affiche du hall dit que la classe change de salle.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md). Meme forme que « Les trois portes » (trois_portes.asm).
;
;  Donnees : donnees/missions/lire_le_panneau.txt (M_LIRE_LE_PANNEAU, 31) ; textes : donnees/textes/lire_le_panneau.txt ;
;  drapeaux : affiche_... (propres a l'eleve) ; ecrans : donnees/ecrans/mou-08.txt (l'affiche, mur du hall), mou-09.txt (la porte A13).
;
;  DEROULE (une etape = une personne ou un objet, et un endroit) :
;    1. L'affiche, au hall (MOU-08), A : « A12 : francais en salle A13 aujourd'hui. » La mission commence.
;    2. La porte A13, a l'etage (MOU-09), A : une voix dit « C'est ici, entrez ! » (la porte reste fermee, aucun ecran de plus). On salue :
;       « Bonjour ! », « Merci ! » ou « J'arrive ! » : trois reponses, toutes bonnes. Fin de mission.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1, rien n'est retire) ; on relit l'affiche et la porte autant qu'on veut.
;
;  UN DECLENCHEUR, DEUX USAGES. La plaque A13 de MOU-09 avait deja son script (Script_PortesA13, « Les trois portes ») : le declencheur nomme maintenant
;  Script_AfficheA13, un AIGUILLAGE (meme regle que donnees/scripts/perso_karim.asm) : « Lire le panneau » en cours -> la voix ; sinon -> Script_PortesA13 comme avant.
;  Les deux scripts sont dans la meme banque que Script_PortesA13 (BANQUE_SCRIPTS) : un `aller` ne change pas de banque.
;
;  LIBRE, MAIS UNE SEULE MISSION A LA FOIS (docs/v2/42, section 2) : l'affiche ne commence rien si une autre mission de Timothee est en cours.
;
;  PROVISOIRE : le hall n'a pas de tuile d'affiche (aucun dessin) : le declencheur est sur le mur du fond ; l'autocollant « l'affiche » n'est pas donne.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsLireLePanneau", ROMX, BANK[BANQUE_SCRIPTS]

; ------------------------------------------------------------
;  L'affiche du hall (MOU-08, declencheur A)
; ------------------------------------------------------------
Script_AfficheMur:
    si DR_AFFICHE_FINI, .fini
    si DR_AFFICHE_PRIS, .rappel
    aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, Script_AfficheOccupe
    aiguiller DR_VISITE_GRILLE_PRIS, DR_VISITE_GRILLE_FINI, Script_AfficheOccupe
    aiguiller DR_PORTES_PRIS, DR_PORTES_FINI, Script_AfficheOccupe
    aiguiller DR_CAHIER_PRIS, DR_CAHIER_FINI, Script_AfficheOccupe
    aiguiller DR_OSER_PRIS, DR_OSER_FINI, Script_AfficheOccupe
    aiguiller DR_PLATEAU_PRIS, DR_PLATEAU_FINI, Script_AfficheOccupe
    aiguiller DR_RESPIRE_PRIS, DR_RESPIRE_FINI, Script_AfficheOccupe
    aiguiller DR_SAC_PRIS, DR_SAC_FINI, Script_AfficheOccupe
    aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, Script_AfficheOccupe
    aiguiller DR_PARLER_PRIS, DR_PARLER_FINI, Script_AfficheOccupe
    aiguiller DR_QUATRE_PRIS, DR_QUATRE_FINI, Script_AfficheOccupe
    aiguiller DR_COIN_PRIS, DR_COIN_FINI, Script_AfficheOccupe
    aiguiller DR_RECRE_PRIS, DR_RECRE_FINI, Script_AfficheOccupe
    aiguiller DR_SPORT_PRIS, DR_SPORT_FINI, Script_AfficheOccupe
    aiguiller DR_CHEMIN_PRIS, DR_CHEMIN_FINI, Script_AfficheOccupe
    aiguiller DR_CARNET_PRIS, DR_CARNET_FINI, Script_AfficheOccupe
    aiguiller DR_AIDER_PRIS, DR_AIDER_FINI, Script_AfficheOccupe
    mission M_LIRE_LE_PANNEAU       ; la mission commence : etape 1, zero point
    dire TEXTE_AFFICHE_MUR
    points 2                        ; l'affiche est lue et comprise
    note 1
    note 2
    poser DR_AFFICHE_PRIS
    etape 2
    fin
.rappel
    dire TEXTE_AFFICHE_MUR_RAPPEL
    fin
.fini
    dire TEXTE_AFFICHE_MUR_FINI
    fin

Script_AfficheOccupe:               ; une autre mission est en cours : on ne commence rien
    dire TEXTE_AFFICHE_OCCUPE
    fin

; ------------------------------------------------------------
;  La porte A13 (MOU-09, declencheur A) : l'aiguillage du declencheur
; ------------------------------------------------------------
Script_AfficheA13:
    aiguiller DR_AFFICHE_PRIS, DR_AFFICHE_FINI, Script_AffichePorte     ; « Lire le panneau » en cours
    aller Script_PortesA13                                              ; la plaque d'avant (trois_portes.asm)

Script_AffichePorte:
    note 3
    choix TEXTE_AFFICHE_PORTE
    selon .bonjour, .merci, .arrive
.bonjour
    dire TEXTE_AFFICHE_PORTE_BONJOUR
    aller .fin
.merci
    dire TEXTE_AFFICHE_PORTE_MERCI
    aller .fin
.arrive
    dire TEXTE_AFFICHE_PORTE_ARRIVE
.fin
    dire TEXTE_AFFICHE_PORTE_FIN
    note 4
    points 2                        ; on est a la bonne porte, on a salue
    poser DR_AFFICHE_FINI
    fin_mission                     ; l'ecran de fin ; le script reprend ensuite
    fin
