; ============================================================
;  Mission « A son rythme » (paquet A du reservoir, A17, numero 7, episode 9) : Louane n'arrive pas a fermer sa trousse ; on l'aide sans faire a sa place.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md). Meme forme que « Aider Louane » (aider_louane.asm) : UNE conversation.
;
;  Donnees : donnees/missions/a_son_rythme.txt (M_A_SON_RYTHME, 7) ; textes : donnees/textes/a_son_rythme.txt ; drapeaux : rythme_... (propres a l'eleve) ;
;  ecran : donnees/ecrans/mou-05.txt (Louane, au parvis) ; AIGUILLAGE : donnees/scripts/perso_louane.asm.
;
;  DEROULE (une etape = une personne et un endroit) :
;    1. Louane, au parvis (MOU-05) : « Ma trousse ne se ferme pas. Tu veux m'aider ? » (Oui / Plus tard). La mission commence, un point.
;    2. Trois gestes, tous bons : attendre / dire « vas-y » / montrer. Chacun donne une petite scene : « Clic ! » Louane remercie (elle aime finir seule,
;       avec quelqu'un a cote), donne la carte du pigeon (objet existant), fin de mission.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1, rien n'est retire) ; chaque geste finit la mission.
;  UNE SEULE MISSION A LA FOIS (docs/v2/42, section 2) : l'aiguillage de Louane ne la propose pas si une autre mission est en cours.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsASonRythme", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_RythmeLouane:
    si DR_RYTHME_PRIS, .question
    mission M_A_SON_RYTHME              ; la mission commence : etape 1, zero point
    points 1                            ; elle a dit son souci
    note 1
    poser DR_RYTHME_PRIS
    etape 2
.question
    choix TEXTE_RYTHME_DEBUT
    selon .attendre, .encourager, .montrer
.attendre
    dire TEXTE_RYTHME_ATTENDRE
    aller .merci
.encourager
    dire TEXTE_RYTHME_ENCOURAGER
    aller .merci
.montrer
    dire TEXTE_RYTHME_MONTRER
.merci                                  ; elle remercie quel que soit le geste
    dire TEXTE_RYTHME_MERCI
    note 2
    note 3
    note 4
    points 3                            ; il a aide : les trois derniers points d'un coup
    poser DR_RYTHME_FINI
    donner_objet OBJET_CO_CARTE_PIGEON  ; la carte du pigeon (objet existant) : avant fin_mission, qui sauve la partie
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin
