; ============================================================
;  Sauvegarde a quatre personnages : les octets du format (reserves par T25, MIS EN SERVICE par T27)
;
;  Source : docs/v2/02-systemes-communs.md, partie 10 (tableaux a la lettre). Ce fichier ne produit aucun octet.
;  Il pose, au meme endroit, le NOM, la PLACE et la TAILLE de chaque champ des deux blocs, avec le chantier qui
;  l'ecrit. Regle 7 du plan : chaque chantier ecrit dans SON champ par son nom ; personne n'ajoute un octet dans
;  un bloc.  Si un champ manque : s'arreter et le demander (petit ticket qui modifie T25), ne pas l'inventer.
;
;  COMMENT UN CHANTIER S'EN SERT (depuis T27)
;  Les deux blocs vivent en memoire vive, dans wSauveCommun et wSauvePerso (sauvegarde.asm). Un chantier ECRIT
;  son champ dans ce tampon quand il veut (`ld [wSauveCommun + SVC_OPTIONS], a`) et le RELIT au demarrage apres
;  ReprendreOuCommencer : SauverPartie recopie les tampons tels quels dans la cartouche et refait les deux sommes.
;  T27 n'efface jamais le champ d'un autre : ce qui est dans le tampon part dans la sauvegarde.
;
;  Un « bloc » : le bloc COMMUN (SVC_..., 112 octets) puis, pour chacun des 4 personnages, un bloc de 158 octets
;  (SVP_...). Chaque bloc finit par sa propre somme de controle sur 16 bits (T27 la calcule ; T28 s'en sert pour
;  rattraper un bloc abime). Les offsets sont ceux de l'INTERIEUR du bloc ; la place des deux copies dans la
;  memoire de la cartouche est en bas de ce fichier.
; ============================================================

; ---------- bloc commun : 112 octets ----------
DEF SVC_SIGNATURE   EQU 0     ; 5 : signature (4) et version du format (1)                       T27
DEF SVC_VERSION     EQU 4     ; dans SVC_SIGNATURE : le numero de version
DEF SVC_DERNIER     EQU 5     ; 1 : dernier personnage joue                                      T27, T38
DEF SVC_OPTIONS     EQU 6     ; 1 : options (vitesse du texte, eclairs, son)                     T40, T45, T56
DEF SVC_JOUR        EQU 7     ; 1 : jour de la semaine                                           T53
DEF SVC_GRAINE      EQU 8     ; 2 : graine du hasard                                             T44
DEF SVC_COLLECTION  EQU 10    ; 32 : collection, 256 objets, 1 bit chacun                        T44, T47, T48
DEF SVC_LIEUX       EQU 42    ; 16 : lieux decouverts, 128 ecrans, 1 bit chacun                  T41
DEF SVC_DRAPEAUX    EQU 58    ; 32 : drapeaux COMMUNS (256) : voir les PLAGE_ de materiel.inc    T27 (moitie commune), T29
DEF SVC_DRAPEAUX_NB EQU 32    ; la taille de wDrapeaux (drapeaux.asm) : les 256 drapeaux communs
DEF SVC_MINIJEUX    EQU 90    ; 9 : 13 mini-jeux ouverts (2) et 13 records de 4 bits (7)         T55
DEF SVC_JETONS      EQU 99    ; 1 : jetons                                                       T44
DEF SVC_TEMPS       EQU 100   ; 4 : temps de jeu total                                           T28 (TempsDeJeuImage)
DEF SVC_RESERVE     EQU 104   ; 6 : reserve                                                      a demander
DEF SVC_SOMME       EQU 110   ; 2 : somme de controle du bloc                                    T27, T28
DEF SVC_TAILLE      EQU 112
ASSERT SVC_SIGNATURE + 4 == SVC_VERSION
ASSERT SVC_SIGNATURE + 5 == SVC_DERNIER
ASSERT SVC_DERNIER + 1 == SVC_OPTIONS
ASSERT SVC_OPTIONS + 1 == SVC_JOUR
ASSERT SVC_JOUR + 1 == SVC_GRAINE
ASSERT SVC_GRAINE + 2 == SVC_COLLECTION
ASSERT SVC_COLLECTION + 32 == SVC_LIEUX
ASSERT SVC_LIEUX + 16 == SVC_DRAPEAUX
ASSERT SVC_DRAPEAUX + SVC_DRAPEAUX_NB == SVC_MINIJEUX
ASSERT SVC_MINIJEUX + 9 == SVC_JETONS
ASSERT SVC_JETONS + 1 == SVC_TEMPS
ASSERT SVC_TEMPS + 4 == SVC_RESERVE
ASSERT SVC_RESERVE + 6 == SVC_SOMME
ASSERT SVC_SOMME + 2 == SVC_TAILLE

; ---------- bloc d'un personnage : 158 octets ----------
DEF SVP_ETAT        EQU 0     ; 1 : etat (SVP_JAMAIS, SVP_EN_COURS, SVP_FINI)                    T27, T33, T38
DEF SVP_PRENOM      EQU 1     ; 8 : OCTETS GARDES (ancien prenom : les prenoms sont fixes)       plus personne (ex-T34)
DEF SVP_APPARENCE   EQU 9     ; 1 : apparence                                                    T33
DEF SVP_EPISODE     EQU 10    ; 3 : episode, mission, etape en cours                             T27 (mission, etape), T35
DEF SVP_EPISODE_NUM EQU 10    ; dans SVP_EPISODE : le numero d'episode en cours                  T35
DEF SVP_MISSION     EQU 11    ; dans SVP_EPISODE : mission en cours + 1 ; 0 = aucune             T27 (T19)
DEF SVP_ETAPE       EQU 12    ; dans SVP_EPISODE : l'etape de cette mission, 1 a 8               T27 (T19)
DEF SVP_SAISON      EQU 13    ; 2 : saison, moment                                               T52
DEF SVP_POSITION    EQU 15    ; 4 : ecran, X, Y, regard                                          T27
DEF SVP_ECRAN       EQU 15    ; dans SVP_POSITION : l'ecran (wEcranNum)
DEF SVP_X           EQU 16    ; dans SVP_POSITION : hJoueurX
DEF SVP_Y           EQU 17    ; dans SVP_POSITION : hJoueurY
DEF SVP_REGARD      EQU 18    ; dans SVP_POSITION : hDirection
DEF SVP_ETAPES      EQU 19    ; 64 : etape de chacune des missions (MISSIONS_MAX = 40 octets) ; T66 : suivi de wMissionNiveaux
DEF SVP_APPRECIATIONS EQU 83  ; 16 : la suite des 80 octets des deux tables (wMissionNiveaux : 40 octets, un par mission) T66
DEF SVP_EPISODES    EQU 99    ; 4 : episodes termines, 32 bits                                   T35
DEF SVP_DRAPEAUX    EQU 103   ; 32 : drapeaux PROPRES (256) : voir les PLAGE_ de materiel.inc    T29
DEF SVP_ACCESSOIRES EQU 135   ; 2 : accessoires portes                                           T49
DEF SVP_CARNET      EQU 137   ; 8 : pages propres du carnet (indices, odeurs, reperes)           T43
DEF SVP_COFFRES     EQU 145   ; 2 : nombre de coffres, compteur du rare                          T44
DEF SVP_TEMPS       EQU 147   ; 3 : temps de jeu du personnage                                   T28 (TempsDeJeuImage)
; T27 a redecoupe la RESERVE du bloc de personnage (6 octets) : les deux premiers vont a la mission en cours,
; qui n'avait pas de champ a elle. T66 en a pris deux autres pour le rejeu en cours (SVP_REJEU_...). Il en reste 2 a demander.
DEF SVP_POINTS      EQU 150   ; 1 : points de la mission en cours (wPointsMission)               T27 (T19)
DEF SVP_NOTES       EQU 151   ; 1 : notes recues dans la mission en cours (wMissionNotes)        T27 (T19)
DEF SVP_REJEU_MISSION EQU 152 ; 1 : rejeu en cours : la mission rejouee + 1 ; 0 = PAS de rejeu en cours (T66)   T66
DEF SVP_REJEU_EPISODE EQU 153 ; 1 : rejeu d'un episode entier : l'episode + 1 ; 0 = une mission seule (T66)      T66
DEF SVP_RESERVE     EQU 154   ; 2 : reserve                                                      a demander
DEF SVP_SOMME       EQU 156   ; 2 : somme de controle du bloc                                    T27, T28
DEF SVP_TAILLE      EQU 158
ASSERT SVP_ETAT + 1 == SVP_PRENOM
ASSERT SVP_PRENOM + 8 == SVP_APPARENCE
ASSERT SVP_APPARENCE + 1 == SVP_EPISODE
ASSERT SVP_EPISODE == SVP_EPISODE_NUM
ASSERT SVP_EPISODE_NUM + 1 == SVP_MISSION
ASSERT SVP_MISSION + 1 == SVP_ETAPE
ASSERT SVP_EPISODE + 3 == SVP_SAISON
ASSERT SVP_SAISON + 2 == SVP_POSITION
ASSERT SVP_POSITION == SVP_ECRAN
ASSERT SVP_ECRAN + 1 == SVP_X
ASSERT SVP_X + 1 == SVP_Y
ASSERT SVP_Y + 1 == SVP_REGARD
ASSERT SVP_POSITION + 4 == SVP_ETAPES
ASSERT SVP_ETAPES + 64 == SVP_APPRECIATIONS
ASSERT SVP_APPRECIATIONS + 16 == SVP_EPISODES
ASSERT SVP_EPISODES + 4 == SVP_DRAPEAUX
ASSERT SVP_DRAPEAUX + 32 == SVP_ACCESSOIRES
ASSERT SVP_ACCESSOIRES + 2 == SVP_CARNET
ASSERT SVP_CARNET + 8 == SVP_COFFRES
ASSERT SVP_COFFRES + 2 == SVP_TEMPS
ASSERT SVP_TEMPS + 3 == SVP_POINTS
ASSERT SVP_POINTS + 1 == SVP_NOTES
ASSERT SVP_NOTES + 1 == SVP_REJEU_MISSION
ASSERT SVP_REJEU_MISSION + 1 == SVP_REJEU_EPISODE
ASSERT SVP_REJEU_EPISODE + 1 == SVP_RESERVE
ASSERT SVP_RESERVE + 2 == SVP_SOMME
ASSERT SVP_SOMME + 2 == SVP_TAILLE

; L'etat d'un bloc de personnage (SVP_ETAT). Ces trois valeurs sont posees par T27 ; l'ecran de choix (T33) et le
; changement de personnage (T38) les relisent par leur nom.
; Un bloc a SVP_JAMAIS (ou dont la somme est fausse) n'est pas une aventure commencee : le jeu l'ignore.
DEF SVP_JAMAIS      EQU 0     ; jamais joue : la vignette dira « Nouveau »
DEF SVP_EN_COURS    EQU 1     ; aventure commencee
DEF SVP_FINI        EQU 2     ; aventure terminee

; Une copie = 112 + 4 x 158 = 744 octets ; deux copies = 1 488 octets, soit 18 % des 8 Ko (doc v2/02, partie 10).
DEF SVP_NB_PERSONNAGES EQU 4
DEF SAUVE_TAILLE    EQU 744
ASSERT SVC_TAILLE + SVP_NB_PERSONNAGES * SVP_TAILLE == SAUVE_TAILLE

; ---------- la place des deux copies dans la memoire de la cartouche ($A000-$BFFF, 8 Ko) ----------
; On ecrit la copie A puis la copie B ; a la lecture on prend la premiere valable. Les deux copies sont
; espacees de 1 024 octets (744 aujourd'hui) : de la place pour grandir sans deplacer la copie B.
DEF SAUVE_VERSION   EQU 3     ; v1 = ancien format de T21 ; v2 : niveaux a +25 dans les tables de missions (T63 : +40) : plus relues
DEF SAUVE_COPIE_A   EQU $A000
DEF SAUVE_COPIE_B   EQU $A400
ASSERT SAUVE_COPIE_A + SAUVE_TAILLE <= SAUVE_COPIE_B
ASSERT SAUVE_COPIE_B + SAUVE_TAILLE <= $C000
