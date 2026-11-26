; ============================================================
;  Scripts : constantes et macros (ticket T16)
;
;  Un script est une suite de commandes : un octet de commande, puis ses parametres.
;  On l'ecrit avec les macros ci-dessous, dans un fichier de la banque BANQUE_SCRIPTS
;  (voir src/scripts_bourg.asm). L'interpreteur est dans src/script.asm.
;
;      Script_Exemple:
;          dire TEXTE_BOURG01_HABITANT      ; parle, attend la fin du texte
;          tourner QUI_PARLEUR, DIR_BAS     ; (facultatif) change un regard
;          fin                              ; toujours la derniere commande
;
;  LES COMMANDES (numeros : on en AJOUTE a la suite, jamais d'espace) :
;      fin                       SC_FIN      termine le script, retour a l'exploration
;      dire TEXTE_xxx            SC_DIRE     dw numero de texte ; rend la main jusqu'a la fin du texte
;      tourner QUI, DIRECTION    SC_TOURNER  db qui, db direction
;      poser DR_X                SC_POSER    db numero de drapeau : le leve
;      oter DR_X                 SC_OTER     db numero de drapeau : le baisse
;      si DR_X, .etiquette       SC_SI       db drapeau, dw adresse : saute si le drapeau est LEVE
;      sinon DR_X, .etiquette    SC_SINON    db drapeau, dw adresse : saute si le drapeau est BAISSE
;      aller .etiquette          SC_ALLER    dw adresse : saute toujours
;      relance .etiquette        SC_RELANCE  dw adresse : 3e passage de suite SANS avoir avance : saute a l'indice ; avant : compte et continue
;  Les drapeaux DR_<NOM> sont declares dans donnees/drapeaux.txt (tools/drapeaux.py les fabrique). Une
;  etiquette de saut est une adresse de la MEME banque que le script : l'assembleur le verifie (ASSERT).
;  Quand un script a pose ou ote un drapeau, la liste des personnages presents est refaite A LA FIN du
;  script (un personnage dont c'est le drapeau apparait ou disparait) : `fin` appelle RecalculerCollision.
;      choix TEXTE_xxx           SC_CHOIX    dw numero de texte ; comme `dire`, le texte finit par {choix} et ses
;                                            reponses (donnees/textes) ; la reponse choisie (0, 1 ou 2) va dans wDlgReponse
;      selon e0, e1 [, e2]       SC_SELON    db n, puis n dw : saute a l'etiquette de la reponse choisie
;                                            (dans la meme banque) ; sans etiquette pour cette reponse : on continue
;      points N                  SC_POINTS   db n : ajoute n (0 a 255) a wPointsMission (points d'attention)
;      mission M_xxx             SC_MISSION  db numero de mission (T19) : commence la mission (points a zero, etape 1)
;      etape N                   SC_ETAPE    db n : la mission en cours passe a l'etape n (le texte du carnet change)
;      note N                    SC_NOTE     db n : la note n de la mission est ecrite dans le carnet
;      fin_mission               SC_FINMISSION calcule l'appreciation (1 a 3) d'apres les points, lance l'ecran de fin ;
;                                           le script reprend derriere (en general `fin`) quand le joueur l'a ferme
;      sauver                    SC_SAUVER   (T21) sauve la partie, puis « Partie gardee. » ; a mettre a la fin d'une mission
;  RESERVEES par T25 (numeros 16 a 24, macros en bas de ce fichier, routines vides dans le fichier du chantier) :
;      episode N, carton, fin_episode, coffre N, minijeu N, son N, musique N, moment N, saison N
;  PREVUES, pas encore ecrites (voir doc 07, 4.4) :
;      plus tard : indice, attendre, marcher, montrer, cacher
;  Pour en ajouter une : un SC_xxx de plus (avant SC_NB), une macro ici, une entree de TableCommandes
;  et sa routine dans script.asm. Une routine rend : retenue 0 = enchainer avec la commande suivante,
;  retenue 1 = rendre la main jusqu'a l'image suivante.
; ============================================================

; Tous les scripts appeles depuis un fichier d'ecran (script=Nom) vivent dans cette banque.
DEF BANQUE_SCRIPTS EQU 9

; --- les commandes ---
DEF SC_FIN     EQU 0
DEF SC_DIRE    EQU 1
DEF SC_TOURNER EQU 2
DEF SC_CHOIX   EQU 3        ; T18 : pose une question et ses reponses
DEF SC_SELON   EQU 4        ; T18 : saute selon la reponse choisie
DEF SC_POINTS  EQU 5        ; T18 : ajoute des points d'attention
DEF SC_POSER   EQU 6        ; T17 : leve un drapeau
DEF SC_OTER    EQU 7        ; T17 : baisse un drapeau
DEF SC_SI      EQU 8        ; T17 : saute si le drapeau est leve
DEF SC_SINON   EQU 9        ; T17 : saute si le drapeau est baisse
DEF SC_ALLER   EQU 10       ; T17 : saut simple
DEF SC_SAUVER  EQU 11       ; T21 : sauve la partie et dit « Partie gardee. »
DEF SC_MISSION     EQU 12   ; T19 : commence une mission
DEF SC_ETAPE       EQU 13   ; T19 : change l'etape de la mission en cours
DEF SC_NOTE        EQU 14   ; T19 : ecrit une note dans le carnet
DEF SC_FINMISSION EQU 15   ; T19 : finit la mission, ecran de fin (pas de _ dans le nom : tools/tests/test_drapeaux.py lit les SC_[A-Z]+)
; --- jalon 2 (T25) : les commandes reservees d'avance. Chaque numero pointe vers une routine VIDE (dans le fichier
; du chantier) qui lit son parametre et passe a la commande suivante. Le ticket qui la remplit ecrit la routine ;
; la macro ci-dessous et le numero ne bougent pas. Les neuf routines sont remplies (T35 a T57) et gardent UN octet de
; parametre (sauf carton et fin_episode). REGLE : si le parametre doit changer de taille, le ticket
; le dit a la session principale (un script deja ecrit avec l'ancien format se decalerait).
DEF SC_EPISODE    EQU 16    ; T35 : `episode N` : demarre l'episode N (episode.asm)
DEF SC_CARTON     EQU 17    ; T36 : `carton` : montre le carton de l'episode en cours (episode.asm)
DEF SC_FINEPISODE EQU 18    ; T36 : `fin_episode` : ecran de fin d'episode (episode.asm)
DEF SC_COFFRE     EQU 19    ; T46 : `coffre N` : ouvre le coffre N, sorte ou numero (coffre.asm)
DEF SC_MINIJEU    EQU 20    ; T55 : `minijeu N` : ouvre le mini-jeu N (minijeux.asm)
DEF SC_SON        EQU 21    ; T56 : `son N` : joue le bruitage N (son.asm)
DEF SC_MUSIQUE    EQU 22    ; T57 : `musique N` : lance le morceau N (son.asm)
DEF SC_MOMENT     EQU 23    ; T52 : `moment N` : matin, jour ou soir (saisons.asm)
DEF SC_SAISON     EQU 24    ; T52 : `saison N` : la saison de l'ecran (saisons.asm)
; --- T81 : brancher la fin du jeu. Trois commandes, a la suite. Numeros pris ICI par T81 (la mission les a donnes : aucun
; autre ticket ne les reservait). Le script reel qui les emploie : la macro `apres_episode` ci-dessous, appelee par
; src/scripts_visite.asm ; le test qui joue le chemin : tools/tests/test_fin_jeu.py.
DEF SC_EPISODESUIVANT EQU 25 ; T81 : `episode_suivant .etiquette` : entre dans le premier episode non fini qui a des missions, sinon saute (episode.asm)
DEF SC_LETTRE     EQU 26    ; T81 : `lettre` : donne l'objet « La lettre » et montre ses six boites (scripts_lettre.asm)
DEF SC_TRESOR     EQU 27    ; T81 : `tresor` : le script se termine et l'ecran du tresor s'ouvre (scripts_lettre.asm). DERNIERE commande d'un script.
DEF SC_DONNEROBJET EQU 28 ; T100 : `donner_objet OBJET_xxx` : ajoute l'objet a la collection (une fois) et dit « Tu as recu un objet ! » (donner_objet.asm)
DEF SC_RELANCE   EQU 29 ; RELANCE : `relance .etiquette` : au 3e passage sans avancer, saute a l'indice (relance.asm)
DEF SC_NB      EQU 30       ; nombre de commandes connues (une commande inconnue arrete le script)

; --- parametres de `tourner QUI, DIRECTION` ---
; QUI : QUI_PARLEUR = celui dont on execute le script ; 0 a 8 = la place dans la liste des presents
;       de l'ecran (l'ordre du fichier d'ecran, sans les absents)
DEF QUI_PARLEUR  EQU $FF
; DIRECTION : DIR_BAS, DIR_HAUT, DIR_GAUCHE, DIR_DROITE (materiel.inc), ou VERS_JOUEUR
DEF VERS_JOUEUR  EQU $FE

; --- les macros ---
MACRO fin
    db SC_FIN
ENDM

MACRO dire              ; dire TEXTE_xxx
    db SC_DIRE
    dw \1
ENDM

MACRO tourner           ; tourner QUI, DIRECTION
    db SC_TOURNER, \1, \2
ENDM

MACRO choix             ; choix TEXTE_xxx
    db SC_CHOIX
    dw \1
ENDM

MACRO selon             ; selon etiquette0, etiquette1 [, etiquette2] : une etiquette par reponse
    IF _NARG < 2 || _NARG > 3
        FAIL "selon : 2 ou 3 etiquettes (une par reponse)"
    ENDC
    db SC_SELON, _NARG
    REPT _NARG
        dw \1
        SHIFT
    ENDR
ENDM

MACRO points            ; points N : ajoute N aux points de la mission en cours (N peut etre 0)
    db SC_POINTS, \1
ENDM

; --- T17 : drapeaux et sauts ---
; Un drapeau doit etre un numero de drapeau (0 a 254), pas DR_TOUJOURS / DR_AUCUN ($FF).
; Une etiquette de saut doit etre dans la meme banque que la commande : le saut ne change pas de banque.
MACRO poser             ; poser DR_X
    ASSERT (\1) >= 0 && (\1) < $FF, "poser : ce n'est pas un drapeau (DR_xxx de donnees/drapeaux.txt)"
    db SC_POSER, \1
ENDM

MACRO oter              ; oter DR_X
    ASSERT (\1) >= 0 && (\1) < $FF, "oter : ce n'est pas un drapeau (DR_xxx de donnees/drapeaux.txt)"
    db SC_OTER, \1
ENDM

MACRO si                ; si DR_X, .etiquette : saute si le drapeau est leve
    ASSERT (\1) >= 0 && (\1) < $FF, "si : ce n'est pas un drapeau (DR_xxx de donnees/drapeaux.txt)"
    ASSERT BANK(\2) == BANK(@), "si : l'etiquette doit etre dans la meme banque que le script"
    db SC_SI, \1
    dw \2
ENDM

MACRO sinon             ; sinon DR_X, .etiquette : saute si le drapeau est baisse
    ASSERT (\1) >= 0 && (\1) < $FF, "sinon : ce n'est pas un drapeau (DR_xxx de donnees/drapeaux.txt)"
    ASSERT BANK(\2) == BANK(@), "sinon : l'etiquette doit etre dans la meme banque que le script"
    db SC_SINON, \1
    dw \2
ENDM

MACRO sauver            ; sauver : sauve la partie (src/sauvegarde.asm) puis affiche « Partie gardee. » (T21)
    db SC_SAUVER
ENDM

MACRO aller             ; aller .etiquette : saute toujours
    ASSERT BANK(\1) == BANK(@), "aller : l'etiquette doit etre dans la meme banque que le script"
    db SC_ALLER
    dw \1
ENDM

; --- T19 : les missions ---
; Les donnees d'une mission sont dans donnees/missions/*.txt (tools/missions.py) : M_xxx, NB_MISSIONS, TableMissions.
DEF MISSIONS_MAX     EQU 40     ; numeros de mission 0 a 39 (la taille des tables de la sauvegarde)
DEF MISSION_AUCUNE   EQU $FF    ; wMissionEnCours : pas de mission en cours
DEF MISSION_FINIE    EQU $FF    ; wMissionEtapes : la mission est finie (0 = pas encore ouverte, 1 a 8 = etape en cours)
DEF MISSION_ETAPES_MAX EQU 8
DEF MISSION_NOTES_MAX  EQU 4
; une entree de TableMissions (banque 0) : 9 octets
DEF MI_POINTS      EQU 0        ; points d'attention de la mission (0 = pas de mission a ce numero)
DEF MI_SEUIL2      EQU 1        ; points qu'il faut pour le niveau 2 (« Bon travail »)
DEF MI_SEUIL3      EQU 2        ; ... pour le niveau 3 (« Excellent travail »)
DEF MI_NB_ETAPES   EQU 3
DEF MI_NB_NOTES    EQU 4
DEF MI_SCRIPT      EQU 5        ; dw : adresse du script qui prend la mission (banque BANQUE_SCRIPTS ; bit 15 leve = BANQUE_SCRIPTS_SUITE)
DEF MI_TEXTES      EQU 7        ; dw : adresse des textes (banque MISSIONS_BANQUE ; bit 15 leve = BANQUE_MISSIONS_SUITE : lire par MissionTextes)
DEF MISSION_TAILLE EQU 9
; les textes d'une mission (banque MISSIONS_BANQUE) : une table de pointeurs (dw), chaque texte fini par 0
DEF MT_TITRE       EQU 0        ; dw : le titre
DEF MT_BILAN       EQU 2        ; 3 dw : la phrase de bilan de Marchand pour le niveau 1, 2, 3 (lignes separees par TXT_LIGNE)
DEF MT_ETAPES      EQU 8        ; 8 dw : le texte du carnet de chaque etape (etape 1 en premier ; 0 = pas d'etape)
DEF MT_NOTES       EQU 24       ; 4 dw : les notes (0 = pas de note)

MACRO mission           ; mission M_xxx : commence la mission (les points repartent de zero, etape 1)
    ASSERT (\1) >= 0 && (\1) < MISSIONS_MAX, "mission : numero de mission de 0 a 39 (M_xxx de donnees/missions)"
    db SC_MISSION, \1
ENDM

MACRO etape             ; etape N : la mission en cours passe a l'etape N (1 a 8)
    ASSERT (\1) >= 1 && (\1) <= MISSION_ETAPES_MAX, "etape : numero de 1 a 8"
    db SC_ETAPE, \1
ENDM

MACRO note              ; note N : la note N (1 a 4) de la mission en cours est ecrite dans le carnet
    ASSERT (\1) >= 1 && (\1) <= MISSION_NOTES_MAX, "note : numero de 1 a 4"
    db SC_NOTE, \1
ENDM

MACRO fin_mission       ; fin_mission : appreciation, ecran de fin (voir src/fin_mission.asm)
    db SC_FINMISSION
ENDM

; --- T25 : les macros des commandes du jalon 2 (un octet de parametre, sauf carton et fin_episode : format fige) ---
MACRO episode           ; episode N : demarre l'episode N (T35)
    db SC_EPISODE, \1
ENDM

MACRO carton            ; carton : montre le carton de l'episode en cours (T36)
    db SC_CARTON
ENDM

MACRO fin_episode       ; fin_episode : ecran de fin d'episode (T36)
    db SC_FINEPISODE
ENDM

MACRO coffre            ; coffre N : ouvre un coffre (T46)
    db SC_COFFRE, \1
ENDM

MACRO minijeu           ; minijeu N : ouvre le mini-jeu N (T55)
    db SC_MINIJEU, \1
ENDM

MACRO minijeu_ouvre     ; minijeu_ouvre N : ouvre le mini-jeu N s'il etait ferme, puis le lance (bit 7 du parametre, lu par CmdMiniJeu)
    db SC_MINIJEU, (\1) | $80
ENDM

MACRO son               ; son N : joue le bruitage N (T56)
    db SC_SON, \1
ENDM

MACRO musique           ; musique N : lance le morceau N (T57)
    db SC_MUSIQUE, \1
ENDM

MACRO moment            ; moment N : le moment de la journee (T52)
    db SC_MOMENT, \1
ENDM

MACRO saison            ; saison N : la saison (T52)
    db SC_SAISON, \1
ENDM

; --- T81 : la fin du jeu, calculee et jamais ecrite en dur ---
MACRO episode_suivant   ; episode_suivant .etiquette : entre (sans rien montrer) dans le premier episode de l'eleve qui n'est pas
                        ; fini ET qui a au moins une mission, puis passe a la commande suivante ; s'il n'y en a plus, saute a
                        ; l'etiquette (meme banque que le script). Aucun script ne dit « c'est le dernier episode » : on le calcule.
    ASSERT BANK(\1) == BANK(@), "episode_suivant : l'etiquette doit etre dans la meme banque que le script"
    db SC_EPISODESUIVANT
    dw \1
ENDM

MACRO lettre            ; lettre : donne l'objet « La lettre » puis montre les six boites (donnees/textes/lettre.txt). Rend la main comme `dire`.
    db SC_LETTRE
ENDM

MACRO donner_objet      ; donner_objet OBJET_xxx (T100) : donne l'objet de la collection au heros joue, une seule fois (sans effet s'il l'a deja),
                        ; puis une boite « Tu as recu un objet ! ». Rend la main comme `dire` quand l'objet est nouveau.
    db SC_DONNEROBJET, \1
ENDM

MACRO relance           ; relance .etiquette (RELANCE) : au 3e passage de suite sans avancer, saute a l'etiquette (l'indice) ; avant : continue.
                        ; Voir le contrat dans src/relance.asm. Mettre l'indice AVANT la question du personnage, et le faire finir par `aller` vers elle.
    ASSERT BANK(\1) == BANK(@), "relance : l'etiquette doit etre dans la meme banque que le script"
    db SC_RELANCE
    dw \1
ENDM

MACRO tresor            ; tresor : ferme le script (comme `fin`) puis ouvre l'ecran du tresor. A mettre en DERNIER : il refuse de s'ouvrir
                        ; pendant un script (LancerTresor veut ETAT_EXPLORATION), donc la commande rend d'abord la main a l'exploration.
    db SC_TRESOR
ENDM

; apres_episode : A METTRE JUSTE APRES `fin_episode`, dans le dernier script de CHAQUE episode (il n'y a rien d'autre a ecrire).
;   Il reste un episode a jouer : on y est entre sans bruit (l'ecran de fin disait « A suivre ») ; puis le script finit.
; M1 : la fin du jeu n'est PLUS ici. Elle se gagne a 70 % des missions de l'eleve (FIN_POURCENT, episode.asm) et se joue a la fin du
; script de la mission qui franchit le seuil (CmdFin appelle FinJeuControler, qui lance Script_FinDuJeu, scripts_lettre.asm). Un episode
; n'est qu'un chapitre : aucun ordre n'est impose.
MACRO apres_episode
    episode_suivant .fini\@
.fini\@
    fin
ENDM

; --- T98 : un personnage, plusieurs missions (aiguillage). AUCUNE commande de plus : ces deux macros n'ecrivent que des `si`, `sinon` et
; `aller` qui existent deja. Cout en banque 0 : 0 octet (mesure : tools/orchestration/pr/T98.md).
; Un personnage n'a qu'UN script dans son fichier d'ecran : celui-la est son AIGUILLAGE (donnees/scripts/perso_<nom>.asm). Il lit l'etat des
; missions (les drapeaux « pris » et « fini » de chacune, posés par la mission elle-meme) et passe la main au script de la bonne :
;     Script_KarimAiguillage:
;         aiguiller DR_X_PRIS, DR_X_FINI, Script_XKarim    ; la mission X est EN COURS : c'est elle
;         proposer  DR_Y_PRIS, DR_Y_FINI, Script_YKarim   ; sinon, la mission Y n'est pas commencee : elle commence ici
;         aller Script_CollegeKarim                        ; sinon : le personnage ordinaire
; Les scripts des missions ne se connaissent pas : ajouter une mission = deux lignes dans l'aiguillage, rien dans les autres.
; Les scripts cibles sont dans la MEME banque que l'aiguillage (les `aller` ne changent pas de banque : l'ASSERT de `aller` le dit).
; REGLE (docs/v2/42-un-personnage-plusieurs-missions.md) : on met d'abord les `aiguiller`, puis les `proposer`, puis le script ordinaire.
MACRO aiguiller         ; aiguiller DR_PRIS, DR_FINI, Script_Cible : la mission est EN COURS (prise, pas finie) -> saute au script cible
    sinon \1, .pas_en_cours\@
    si \2, .pas_en_cours\@
    aller \3
.pas_en_cours\@
ENDM

MACRO proposer          ; proposer DR_PRIS, DR_FINI, Script_Cible : la mission n'est ni commencee ni finie -> saute au script cible (qui la commence)
    si \2, .pas_a_commencer\@
    sinon \1, \3
.pas_a_commencer\@
ENDM

; --- M2 (25 novembre 2026) : missions LIBRES. `autres_missions` (la liste de toutes les missions de l'eleve) est dans src/script_eleve.inc
;     (le seul fichier de src/ qui nomme des drapeaux propres a l'eleve en dehors de ses scripts) ; `proposer_offre` et
;     `proposer_reporte` sont ici, ils ne nomment aucun drapeau.
INCLUDE "script_eleve.inc"

; 2. Deux missions proposees par le MEME personnage : la 2e est proposee quand la 1re est finie OU REPORTEE (« Plus tard »).
;    Sans cela, la 2e serait inatteignable tant que la 1re n'est pas finie (le jeu ne connait pas l'abandon : une mission commencee
;    se finit). Chaque mission proposee a un drapeau « plus tard » (dans sa plage, donnees/drapeaux.txt) : on le leve en disant non.
;      proposer_offre   DR_PRIS, DR_FINI, DR_PLUS_TARD, Script_X, TEXTE_OFFRE, TEXTE_NON : le personnage DEMANDE (Oui / Plus tard).
;                       Oui : Script_X (qui commence la mission). Plus tard : le drapeau se leve, le personnage repond, `fin`.
;      proposer_reporte DR_PRIS, DR_FINI, DR_PLUS_TARD, Script_X : comme `proposer`, mais passe son tour si la mission a ete reportee
;                       (pour une mission dont le script pose lui-meme la question, comme « Karate » : il leve DR_PLUS_TARD en disant non).
;    A la fin de la liste, si une mission n'est pas finie, le personnage recommence le tour (voir perso_karim.asm : `oter` des
;    drapeaux « plus tard », puis `aller` a son propre aiguillage). Une mission n'est donc jamais cachee derriere une autre.
; TEXTES (26 nov. 2026) : comme proposer_offre, avec un 7e parametre : la boite de Timothee qui redit « Oui » avant la suite.
; Meme logique, memes drapeaux, meme ordre : un seul `dire` de plus, apres « Oui ».
MACRO proposer_offre_echo
    si \2, .suivant\@
    si \1, .suivant\@
    si \3, .suivant\@
    choix \5
    selon .oui\@, .non\@
.oui\@
    dire \7
    aller \4
.non\@
    poser \3
    dire \6
    fin
.suivant\@
ENDM

MACRO proposer_offre
    si \2, .suivant\@
    si \1, .suivant\@
    si \3, .suivant\@
    choix \5
    selon .oui\@, .non\@
.oui\@
    aller \4
.non\@
    poser \3
    dire \6
    fin
.suivant\@
ENDM

MACRO proposer_reporte
    si \2, .suivant\@
    si \3, .suivant\@
    sinon \1, \4
.suivant\@
ENDM
