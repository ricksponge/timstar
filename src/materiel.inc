; ============================================================
;  Constantes du materiel de la console (adresses, bits)
;  Aucun code ici : ce fichier ne produit aucun octet.
; ============================================================

; --- adresses du materiel de la console ---
DEF rP1   EQU $FF00   ; manette
DEF rIF   EQU $FF0F   ; interruptions en attente
DEF rNR52 EQU $FF26   ; son (marche / arret)
DEF rLCDC EQU $FF40   ; reglages de l'ecran
DEF rSCY  EQU $FF42   ; defilement vertical
DEF rSCX  EQU $FF43   ; defilement horizontal
DEF rLY   EQU $FF44   ; ligne en cours de dessin
DEF rDMA  EQU $FF46   ; transfert rapide vers la table des personnages
DEF rVBK  EQU $FF4F   ; banque de memoire video
DEF rBCPS EQU $FF68   ; palettes du decor : position
DEF rBCPD EQU $FF69   ; palettes du decor : donnee
DEF rOCPS EQU $FF6A   ; palettes des personnages : position
DEF rOCPD EQU $FF6B   ; palettes des personnages : donnee
DEF rIE   EQU $FFFF   ; interruptions autorisees
DEF rWY   EQU $FF4A   ; fenetre : ligne ou elle commence (T14)
DEF rWX   EQU $FF4B   ; fenetre : colonne + 7 ou elle commence (T14)

; --- la boite de dialogue, dans la couche « fenetre » (voir dialogue.asm) ---
DEF BOITE_WY EQU 104  ; 13 rangees de cases au-dessus : la boite fait les 5 dernieres
DEF BOITE_WX EQU 7    ; tout a gauche

; --- la puce MBC5 de la cartouche : on lui parle en ecrivant dans la ROM ---
DEF rRAMG   EQU $0000   ; $0A ouvre la memoire de sauvegarde, $00 la ferme
DEF rROMB0  EQU $2000   ; numero de la banque de ROM visible en $4000-$7FFF
DEF rROMB1  EQU $3000   ; 9e bit du numero (toujours 0 : on reste sous 4 Mo)
DEF rRAMB   EQU $4000   ; banque de la memoire de sauvegarde (une seule : 8 Ko)

; --- file d'ecritures video ---
DEF FILE_PAR_IMAGE EQU 32   ; cases ecrites au plus a chaque fin d'image
DEF CARTE_FOND     EQU $9800 ; carte de fond : 32 x 32 cases

DEF TABLE_OAM EQU $FE00   ; table des personnages affichee par la console
DEF OAM_TAILLE EQU 160    ; 40 personnages (objets) de 4 octets

; --- limites de deplacement du gendarme (coin haut-gauche, en pixels) ---
DEF X_MAX EQU 160 - 16
DEF Y_MAX EQU 144 - 16

; --- touches : numero du bit dans hTouches et hTouchesNouvelles ---
; (1 = enfoncee ; la croix dans les 4 bits bas, les boutons dans les 4 bits hauts)
DEF TOUCHE_DROITE EQU 0
DEF TOUCHE_GAUCHE EQU 1
DEF TOUCHE_HAUT   EQU 2
DEF TOUCHE_BAS    EQU 3
DEF TOUCHE_A      EQU 4
DEF TOUCHE_B      EQU 5
DEF TOUCHE_SELECT EQU 6
DEF TOUCHE_START  EQU 7

; --- directions du regard d'un personnage (hDirection) ---
; Numero de ligne dans les tables de poses fabriquees par tools/dessins.py
; (ordre de la constante DIRECTIONS de cet outil : bas, haut, gauche, droite).
DEF DIR_BAS    EQU 0
DEF DIR_HAUT   EQU 1
DEF DIR_GAUCHE EQU 2
DEF DIR_DROITE EQU 3

; --- les etats du jeu (numero = place dans TableEtats, voir boucle.asm) ---
DEF ETAT_EXPLORATION EQU 0
DEF ETAT_DIALOGUE    EQU 1   ; une boite de dialogue est ouverte (dialogue.asm, T15)
DEF ETAT_TRANSITION  EQU 2   ; T09 : fondu, chargement du nouvel ecran, fondu inverse (transition.asm)
DEF ETAT_SCRIPT      EQU 3   ; un script se deroule (script.asm, T16) ; il pilote lui-meme les textes
DEF ETAT_CARNET      EQU 4   ; T20 : le carnet est ouvert (carnet.asm)
DEF ETAT_FIN_MISSION EQU 5   ; T19 : ecran de fin de mission avec appreciation (fin_mission.asm)
; --- jalon 2 (T25) : les 7 etats reserves d'avance. Chacun pointe vers une routine VIDE qui rend la main
; tout de suite, dans le fichier de son chantier (voir src/titre.asm, choix.asm, prenom.asm, coffre.asm, episode.asm,
; minijeux.asm). Le ticket qui l'ecrit remplace le CONTENU de la routine, jamais ce numero ni la table.
DEF ETAT_TITRE       EQU 6   ; T32 : ecran titre (titre.asm)
DEF ETAT_CHOIX       EQU 7   ; T33 : « Qui veux-tu etre ? » (choix.asm)
DEF ETAT_PRENOM      EQU 8   ; T34 : saisie du prenom (prenom.asm)
DEF ETAT_COFFRE      EQU 9   ; T45 : scene d'ouverture du coffre (coffre.asm)
DEF ETAT_CARTON      EQU 10  ; T36 : carton d'episode (episode.asm)
DEF ETAT_FIN_EPISODE EQU 11  ; T36 : ecran de fin d'episode (episode.asm)
DEF ETAT_MINIJEU     EQU 12  ; T55 : cadre des mini-jeux (minijeux.asm)
DEF ETAT_NB          EQU 13  ; nombre d'etats (boucle.asm le controle par des ASSERT ; les tests lisent ces numeros ici)
; Les 6 premiers sont ceux du jalon 1 (exploration, dialogue, transition, script, carnet, fin de mission).
; Le plan du jalon 2 parle de « 12 etats » parce qu'il oublie ETAT_SCRIPT : 6 + 7 = 13.

; --- les banques de ROM des chantiers du jalon 2 (T25) ---
; Une banque par chantier : son code et ses donnees (jamais en banque 0 : voir le budget, tools/budget.py).
; Sa routine d'etat reste en banque 0 (la table de sauts ne change pas de banque) et appelle le corps avec
; AppelLointain (banques.asm). Les banques deja prises : 0 moteur, 1 fin de mission, 3 tuiles fixes, 4 et 5 zones,
; 6 a 8 ecrans, 9 scripts, 11 a 15 textes, 31 fin de cartouche (voir ressources-partagees.md, section 1).
; Apres T26 (cartouche de 1 Mo : 64 banques) les banques 32 a 62 sont libres : on les demande au ticket T25.
DEF BANQUE_ACCUEIL          EQU 2    ; chantier C : titre, choix du personnage, prenom (T32 a T34)
DEF BANQUE_EPISODES         EQU 10   ; chantiers G et D : episodes, carton, fin d'episode, changement de personnage (T35 a T38)
DEF BANQUE_TEXTES_SUITE_PREMIERE EQU 16  ; textes des aventures : tools/textes.py passera de « 11 a 15 » a « 11 a 20 »
DEF BANQUE_TEXTES_SUITE_DERNIERE EQU 20  ; (la reservation est ici ; la modification de l'outil est au premier ticket qui en a besoin)
DEF BANQUE_CARNET           EQU 21   ; chantier K : les trois pages du carnet depuis CARNET3 (six avant) (T39 a T43, T48)
DEF BANQUE_COFFRES          EQU 22   ; chantier I : coffre, hasard (T44 a T46)
DEF BANQUE_COLLECTION       EQU 23   ; chantier J : collection (T47 a T49)
DEF BANQUE_CROISEMENTS      EQU 24   ; chantier F : les trois autres heros, evenements communs (T50, T51)
DEF BANQUE_TEMPS            EQU 25   ; chantier M : saisons, moments, voyage rapide (T52 a T54)
DEF BANQUE_MINIJEUX         EQU 26   ; chantier N : cadre des mini-jeux (T55)
DEF BANQUE_SON              EQU 27   ; chantier S : moteur de son et bruitages (T56)
DEF BANQUE_MUSIQUE          EQU 28   ; chantier S : moteur de musique et morceaux (T57)
DEF BANQUE_SAUVEGARDE       EQU 29   ; chantier A : format par blocs, copies, sommes (T27, T28), si le code quitte la banque 0
DEF BANQUE_HEROS            EQU 30   ; chantier E : les quatre heros, action A, case bas (T30, T31)
DEF BANQUE_MISSIONS_SUITE   EQU 32   ; T65 : seconde banque des titres, notes et textes de mission (la premiere : MISSIONS_BANQUE, banque 1)
DEF BANQUE_SCRIPTS_SUITE    EQU 33   ; T65 : seconde banque des scripts (la premiere : BANQUE_SCRIPTS, banque 9)
; T65 : comment une adresse dit dans quelle des deux banques elle est. Une adresse de banque ROM est toujours entre $4000 et
; $7FFF : son bit 15 est libre. Il est leve quand l'objet (script d'un personnage, textes d'une mission) est dans la SECONDE
; banque. L'outil ecrit `dw Script_X + ((BANK(Script_X) == BANQUE_SCRIPTS_SUITE) * SUITE_DRAPEAU)` (tools/cartes.py,
; tools/missions.py) : le choix se fait a l'edition de liens, personne n'a besoin de savoir dans quelle banque est un script.
; Le moteur retire le bit en lisant : EssayerParler (script.asm) pour les scripts, MissionTextes (missions.asm) pour les textes.
DEF SUITE_DRAPEAU           EQU $8000

; --- T62 : une routine dont le corps vit hors de la banque 0 ---
; `entree_lointaine Nom` ecrit, en banque 0, la routine d'entree Nom (6 octets) ; le corps s'appelle Nom_corps et vit dans
; une SECTION ROMX de la banque voulue. L'entree ne change AUCUN registre ni drapeau, a l'aller comme au retour
; (SautLointain, banques.asm) : le corps recoit et rend ce qu'il recevait et rendait en banque 0 (A, BC, DE, HL, retenue).
; Le corps ne doit ni changer de banque lui-meme (ChangerBanque) ni etre appele depuis une interruption.
MACRO entree_lointaine
    EXPORT \1               ; (visible dans le fichier .sym, que les tests lisent)
\1:
    call SautLointain
    db BANK(\1_corps)
    dw \1_corps
ENDM

; --- les plages de drapeaux (T25) : qui a droit a quels numeros ---
; 512 numeros (doc v2/02, partie 10) : 256 COMMUNS (les quatre aventures les voient) puis 256 PROPRES
; (ceux du personnage joue ; chaque aventure a les siens, la meme numerotation pour les quatre).
; Ce sont des RESERVATIONS : l'outil des drapeaux (tools/drapeaux.py, T29) les fera respecter. Un octet = 8 drapeaux.
; Les feuilles se suivent sans trou : la premiere commence a 0, chacune commence ou la precedente finit.
DEF MOITIE_COMMUNE_DEBUT   EQU 0
DEF MOITIE_COMMUNE_NB      EQU 256
DEF MOITIE_PROPRE_DEBUT    EQU 256
DEF MOITIE_PROPRE_NB       EQU 256
DEF PLAGE_JALON1_DEBUT     EQU 0     ; les 15 drapeaux deja ecrits au jalon 1 (bourg, panneau, doudou) : T29 decide ou ils vont
DEF PLAGE_JALON1_NB        EQU 32
DEF PLAGE_MOTEUR_COMMUN_DEBUT EQU 32 ; drapeaux du moteur et des essais, communs (jetons de test, episode d'essai)
DEF PLAGE_MOTEUR_COMMUN_NB EQU 16
DEF PLAGE_EVENEMENTS_DEBUT EQU 48    ; evenements communs : UN OCTET chacun (4 bits « vecu par », 4 bits de detail) : 16 evenements (T51)
DEF PLAGE_EVENEMENTS_NB    EQU 128
DEF PLAGE_COFFRES_DEBUT    EQU 176   ; coffres caches : un drapeau chacun, ouvert une fois pour les quatre : 64 coffres (T46)
DEF PLAGE_COFFRES_NB       EQU 64
DEF PLAGE_RESERVE_COMMUN_DEBUT EQU 240 ; reserve, a demander
DEF PLAGE_RESERVE_COMMUN_NB EQU 16
DEF PLAGE_MOTEUR_PROPRE_DEBUT EQU 256 ; drapeaux du moteur et des essais, propres au personnage (episode d'essai, rejouer)
DEF PLAGE_MOTEUR_PROPRE_NB EQU 3     ; T101 : 32 -> 4 ; fusion Lea (25 nov.) : 4 -> 3 (un seul drapeau du moteur en sert ; la place rendue va a la zone BIS)
DEF PLAGE_AVENTURE_BIS_DEBUT EQU 259 ; T101 : la 2e zone de l aventure (29 places depuis la fusion Lea) : l outil y passe quand la 1re est pleine (decalages 3 a 31)
DEF PLAGE_AVENTURE_BIS_NB  EQU 29
DEF PLAGE_AVENTURE_DEBUT   EQU 288   ; l'aventure du personnage : une plage par mission, declaree par la mission (T37)
DEF PLAGE_AVENTURE_NB      EQU 224
; ZONE HAUTE (ticket PLACE, 25 nov.) : la 3e zone des drapeaux PROPRES. Un octet de drapeau de script (0 a 127 = commun) n'en
; nommait que 127 propres (128 a 254). Les octets ZONE_HAUTE_OCTET a 127 ne designent plus un commun mais le drapeau PROPRE de
; decalage ZONE_HAUTE_DECALAGE + (octet - ZONE_HAUTE_OCTET) : 64 places de plus par personnage, dans SVP_DRAPEAUX (decalages 127 a
; 190, deja dans le bloc de sauvegarde : aucun octet de sauvegarde de plus). Ce ne sont PAS des PLAGE_ : elles recouvrent le milieu de
; PLAGE_AVENTURE, que verifier.py ne doit pas voir comme une plage de plus. L'outil (tools/drapeaux.py) y range les drapeaux
; `@propre <qui>` quand les deux autres zones sont pleines, et n'accorde plus que les octets 0 a ZONE_HAUTE_OCTET - 1 aux communs.
; Le prix : au plus (ZONE_HAUTE_OCTET - PLAGE_EVENEMENTS_DEBUT) / 8 = 2 evenements nommables dans un script (il n'y en a qu'un).
DEF ZONE_HAUTE_OCTET        EQU 64    ; le premier octet de drapeau qui designe un propre de la zone haute
DEF ZONE_HAUTE_DECALAGE     EQU 127   ; le decalage propre de cet octet (PLAGE_AVENTURE : juste apres le decalage 126)
DEF ZONE_HAUTE_NB           EQU 64    ; 64 places : octets 64 a 127
