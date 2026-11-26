; ============================================================
;  Mission « Quatre adultes » (paquet A du reservoir, A8, numero 28) : reconnaitre quatre adultes a qui parler, par leur nom.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/quatre_adultes.txt (M_QUATRE_ADULTES, 28) ; textes : donnees/textes/quatre_adultes.txt ;
;  drapeaux : quatre_... (propres a l'eleve) ; ecrans : mou-06 (Samia), mou-08 (Karim), mou-12 (Lise), mou-10 (Mme Chartier).
;
;  DEROULE (SIMPL-B : 3 etapes dans le carnet, vues du joueur) :
;    1. Samia, a la grille (MOU-06) : PARLER a Samia lance la mission (aucune question, elle ne demande plus « Tu as une minute ? ») : son nom, sa carte.
;    2. Karim (hall), Lise (son bureau), Mme Chartier (A12) : DANS L'ORDRE QU'ON VEUT, sans retour chez Samia. Chacun dit son nom et UNE chose
;       pour laquelle on peut le voir ; un point, une note et sa carte. Carnet : « Autres adultes » (etape 2), puis « Dernier adulte »
;       (etape 3) quand il n'en reste qu'un. Le dernier adulte vu finit la mission, sur place. Reparler a un adulte deja vu : il redit son texte.
;
;  RELANCE : on revient 3 fois de suite sans avancer (Samia, ou un adulte deja vu) : un indice dit OU aller (le prochain adulte pas vu :
;  Karim, puis Lise, puis Mme Chartier).
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1), aucun choix a faire.
;
;  PARTAGE DES PERSONNAGES (T98) : chaque adulte n'a qu'UN script dans son ecran : son AIGUILLAGE (donnees/scripts/perso_samia.asm,
;  perso_karim.asm, perso_lise.asm, perso_chartier.asm). Ce fichier-ci ne connait AUCUNE autre mission de ces adultes.
;
;  UNE SEULE MISSION A LA FOIS (docs/v2/42, section 2) : Samia ne commence rien si une autre mission de Timothee est en cours : elle redevient la
;  Samia ordinaire. LISTE ECRITE A LA MAIN (une mission de plus = une ligne de plus ici).
;
;  OBJETS (OBJETS2) : CHAQUE adulte donne sa carte la premiere fois qu'on lui parle (une boite « Tu as recu un objet ! » apres son texte), une seule
;  fois : se reparler ne redonne rien. Samia, Karim, Mme Chartier : `el_carte_samia`, `el_carte_karim`, `el_carte_chartier`. Lise : objet REUTILISE EN
;  PLACE, la ligne `ed_carte_chevalier` de donnees/collection/objets.txt (son numero ne change pas) s'affiche maintenant « Lise ».
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsQuatreAdultes", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  Samia (MOU-06) : appelee par son aiguillage quand la mission est en cours, ou a commencer (SIMPL-B : sans question, parler lance la mission)
; ------------------------------------------------------------
Script_QuatreSamia:
    si DR_QUATRE_PRIS, .rappel
    ; (la garde « une autre mission est en cours » est DEJA passee dans l'aiguillage de Samia, perso_samia.asm)
    mission M_QUATRE_ADULTES            ; la mission commence : etape 1, zero point
    dire TEXTE_QUATRE_SAMIA
    points 1
    note 1
    poser DR_QUATRE_SAMIA
    poser DR_QUATRE_PRIS
    donner_objet OBJET_EL_CARTE_SAMIA   ; la carte de Samia (OBJETS2)
    aller Script_QuatreSuite
.rappel
    relance Script_QuatreIndice         ; RELANCE : au 3e retour de suite sans avancer, l'indice dit OU aller
    dire TEXTE_QUATRE_SAMIA_RAPPEL
    fin

; ------------------------------------------------------------
;  Karim (MOU-08), Lise (MOU-12), Mme Chartier (MOU-10) : appeles par leur aiguillage quand la mission est en cours
; ------------------------------------------------------------
Script_QuatreKarim:
    dire TEXTE_QUATRE_KARIM
    si DR_QUATRE_KARIM, .vu            ; deja vu : il redit son texte, pas de point de plus
    poser DR_QUATRE_KARIM
    points 1
    note 2
    donner_objet OBJET_EL_CARTE_KARIM   ; la carte de Karim (OBJETS2)
    aller Script_QuatreSuite
.vu
    relance Script_QuatreIndice         ; RELANCE : 3e retour de suite sans avancer : l'indice
    fin

Script_QuatreLise:
    dire TEXTE_QUATRE_LISE
    si DR_QUATRE_LISE, .vu
    poser DR_QUATRE_LISE
    points 1
    note 3
    donner_objet OBJET_ED_CARTE_CHEVALIER ; la carte de Lise (OBJETS2)
    aller Script_QuatreSuite
.vu
    relance Script_QuatreIndice         ; RELANCE : 3e retour de suite sans avancer : l'indice
    fin

Script_QuatreChartier:
    dire TEXTE_QUATRE_CHARTIER
    si DR_QUATRE_CHARTIER, .vu
    poser DR_QUATRE_CHARTIER
    points 1
    note 4
    donner_objet OBJET_EL_CARTE_CHARTIER ; la carte de Mme Chartier (OBJETS2) : le dernier adulte, donc avant fin_mission
    aller Script_QuatreSuite
.vu
    relance Script_QuatreIndice         ; RELANCE : 3e retour de suite sans avancer : l'indice
    fin

; ------------------------------------------------------------
;  Apres un adulte : le carnet dit « Autres adultes » (au moins deux restent), puis « Dernier adulte » (un seul reste) ;
;  quand les trois sont vus, la mission finit sur place
; ------------------------------------------------------------
Script_QuatreSuite:
    si DR_QUATRE_KARIM, .k
    si DR_QUATRE_LISE, .oui_un       ; Lise vue, Karim non
    aller .deux                      ; ni Karim ni Lise : au moins deux adultes restent
.k
    si DR_QUATRE_LISE, .kl
.oui_un                              ; exactement un de Karim et Lise est vu : Mme Chartier decide
    si DR_QUATRE_CHARTIER, .un
    aller .deux
.kl                                  ; Karim et Lise sont vus
    si DR_QUATRE_CHARTIER, .fini
.un                                  ; il reste un seul adulte
    etape 3
    fin
.deux
    etape 2
    fin
.fini
    dire TEXTE_QUATRE_FIN               ; TEXTES-H : « A retenir », dit par Timothee
    poser DR_QUATRE_FINI
    fin_mission                      ; l'ecran de fin ; le script reprend ensuite
    fin

; ------------------------------------------------------------
;  L'indice (RELANCE) : le prochain adulte pas encore vu, et OU aller
; ------------------------------------------------------------
Script_QuatreIndice:
    sinon DR_QUATRE_KARIM, .karim
    sinon DR_QUATRE_LISE, .lise
    dire TEXTE_QUATRE_INDICE_CHARTIER
    fin
.karim
    dire TEXTE_QUATRE_INDICE_KARIM
    fin
.lise
    dire TEXTE_QUATRE_INDICE_LISE
    fin
