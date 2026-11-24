; ============================================================
;  Mission « Oser demander » (paquet A du reservoir, A2, numero 13) : la phrase toute faite pour demander son chemin.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md). Meme forme que « Les trois portes » (trois_portes.asm).
;
;  Donnees : donnees/missions/oser_demander.txt (M_OSER_DEMANDER, 13) ; textes : donnees/textes/oser_demander.txt ;
;  drapeaux : oser_... (propres a l'eleve) ; ecran : donnees/ecrans/mou-08.txt (Karim, a la vie scolaire).
;
;  DEROULE (une etape = une personne et un endroit) :
;    1. Karim, au guichet (MOU-08) : il dit son texte d'accueil ; Timothee se demande comment demander le self.
;    2. Karim, au guichet          : on lui reparle (A) : « Tu commences comment ? » Trois reponses, toutes bonnes (« Bonjour ! »,
;                                    « Excusez-moi... », « Je ne sais pas »). Karim redit la phrase entiere, puis le chemin du self.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1), quel que soit le choix ; une 2e conversation finit
;  toujours la mission.
;
;  PARTAGE DE KARIM : un personnage n'a qu'UN script (donnees/ecrans/mou-08.txt). Script_OserKarim est le script de Karim ; PENDANT
;  « Cinq lieux » (la visite, drapeaux visite_lieux_...), il passe tout de suite la main a Script_VisiteKarim (meme banque) : rien ne
;  change pour la visite. Apres la mission, il passe aussi la main a Script_VisiteKarim, qui redit son texte de la rentree.
;  RISQUE : si le ticket qui decoupe « Cinq lieux » (T95) renomme DR_VISITE_LIEUX_PRIS / DR_VISITE_LIEUX_FINI, ce script ne
;  s'assemblera plus (message clair de make) : on corrige ces deux lignes.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsOserDemander", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_OserKarim:
    sinon DR_VISITE_LIEUX_PRIS, .libre  ; la visite n'a pas commence « Cinq lieux »...
    si DR_VISITE_LIEUX_FINI, .libre     ; ... ou elle est finie : Karim est libre
    aller Script_VisiteKarim            ; « Cinq lieux » en cours : c'est le Karim de la visite
.libre
    si DR_OSER_FINI, .autre
    si DR_OSER_PRIS, .suite
    mission M_OSER_DEMANDER             ; la mission commence : etape 1, zero point
    dire TEXTE_COLLEGE_KARIM_HALL       ; son accueil d'avant
    poser DR_COLLEGE_KARIM_VU           ; il s'est presente : ensuite il redit ses numeros de salle (comme dans scripts_college.asm)
    dire TEXTE_OSER_KARIM_DEBUT
    points 1                            ; on sait ce qu'on veut demander
    note 1
    poser DR_OSER_PRIS
    etape 2
    fin
.suite
    choix TEXTE_OSER_KARIM_QUESTION
    selon .bonjour, .excusez, .saisPas
.bonjour
    dire TEXTE_OSER_KARIM_BONJOUR
    aller .chemin
.excusez
    dire TEXTE_OSER_KARIM_EXCUSEZ
    aller .chemin
.saisPas
    dire TEXTE_OSER_KARIM_SAIS_PAS
.chemin                                 ; la phrase est dite et repetee : le chemin, trois points d'un coup
    note 2
    note 3
    dire TEXTE_OSER_KARIM_CHEMIN
    note 4
    points 3
    poser DR_OSER_FINI
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin
.autre
    aller Script_VisiteKarim            ; son texte de la rentree
