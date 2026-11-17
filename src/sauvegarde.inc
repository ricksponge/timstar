; ============================================================
;  Sauvegarde a quatre personnages : les octets RESERVES (ticket T25)
;
;  Source : docs/v2/02-systemes-communs.md, partie 10 (tableaux a la lettre). Ce fichier ne produit aucun octet.
;  Il pose, au meme endroit, le NOM, la PLACE et la TAILLE de chaque champ des deux blocs, avec le chantier qui
;  l'ecrit. Regle 7 du plan : chaque chantier ecrit dans SON champ par son nom ; personne n'ajoute un octet dans
;  un bloc. Si un champ manque : s'arreter et le demander (petit ticket qui modifie T25), ne pas l'inventer.
;
;  PROVISOIRE T27 : le code de sauvegarde.asm lit et ecrit encore l'ANCIEN format (SV_..., 51 octets, version 1).
;  T27 le remplace par ces blocs, a la taille elargie, et met SAUVE_VERSION a jour ; il peut redecouper la
;  RESERVE de chaque bloc, jamais deplacer un champ nomme sans prevenir les chantiers qui l'ecrivent.
;
;  Un « bloc » : le bloc COMMUN (SVC_..., 112 octets) puis, pour chacun des 4 personnages, un bloc de 158 octets
;  (SVP_...). Chaque bloc finit par sa propre somme de controle sur 16 bits (T28). Les offsets sont ceux de
;  l'INTERIEUR du bloc ; la place des blocs dans la memoire de la cartouche est decidee par T27.
; ============================================================

; ---------- bloc commun : 112 octets ----------
DEF SVC_SIGNATURE   EQU 0     ; 5 : signature (4) et version du format (1)                       T27
DEF SVC_DERNIER     EQU 5     ; 1 : dernier personnage joue                                      T27, T38
DEF SVC_OPTIONS     EQU 6     ; 1 : options (vitesse du texte, eclairs, son)                     T40, T45, T56
DEF SVC_JOUR        EQU 7     ; 1 : jour de la semaine                                           T53
DEF SVC_GRAINE      EQU 8     ; 2 : graine du hasard                                             T44
DEF SVC_COLLECTION  EQU 10    ; 32 : collection, 256 objets, 1 bit chacun                        T44, T47, T48
DEF SVC_LIEUX       EQU 42    ; 16 : lieux decouverts, 128 ecrans, 1 bit chacun                  T41
DEF SVC_DRAPEAUX    EQU 58    ; 32 : drapeaux COMMUNS (256) : voir les PLAGE_ de materiel.inc    T29
DEF SVC_MINIJEUX    EQU 90    ; 9 : 13 mini-jeux ouverts (2) et 13 records de 4 bits (7)         T55
DEF SVC_JETONS      EQU 99    ; 1 : jetons                                                       T44
DEF SVC_TEMPS       EQU 100   ; 4 : temps de jeu total                                           T28 (TempsDeJeuImage)
DEF SVC_RESERVE     EQU 104   ; 6 : reserve                                                      a demander
DEF SVC_SOMME       EQU 110   ; 2 : somme de controle du bloc                                    T28
DEF SVC_TAILLE      EQU 112
ASSERT SVC_SIGNATURE + 5 == SVC_DERNIER
ASSERT SVC_DERNIER + 1 == SVC_OPTIONS
ASSERT SVC_OPTIONS + 1 == SVC_JOUR
ASSERT SVC_JOUR + 1 == SVC_GRAINE
ASSERT SVC_GRAINE + 2 == SVC_COLLECTION
ASSERT SVC_COLLECTION + 32 == SVC_LIEUX
ASSERT SVC_LIEUX + 16 == SVC_DRAPEAUX
ASSERT SVC_DRAPEAUX + 32 == SVC_MINIJEUX
ASSERT SVC_MINIJEUX + 9 == SVC_JETONS
ASSERT SVC_JETONS + 1 == SVC_TEMPS
ASSERT SVC_TEMPS + 4 == SVC_RESERVE
ASSERT SVC_RESERVE + 6 == SVC_SOMME
ASSERT SVC_SOMME + 2 == SVC_TAILLE

; ---------- bloc d'un personnage : 158 octets ----------
DEF SVP_ETAT        EQU 0     ; 1 : etat (jamais joue, en cours, fini)                           T33, T38
DEF SVP_PRENOM      EQU 1     ; 8 : prenom                                                       T34
DEF SVP_APPARENCE   EQU 9     ; 1 : apparence                                                    T33
DEF SVP_EPISODE     EQU 10    ; 3 : episode, mission, etape en cours                             T35
DEF SVP_SAISON      EQU 13    ; 2 : saison, moment                                               T52
DEF SVP_POSITION    EQU 15    ; 4 : ecran, X, Y, regard                                          T27 (comme le format actuel)
DEF SVP_ETAPES      EQU 19    ; 64 : etape de chacune des 64 missions                            T19, T37
DEF SVP_APPRECIATIONS EQU 83  ; 16 : appreciations, 2 bits x 64                                  T19, T37
DEF SVP_EPISODES    EQU 99    ; 4 : episodes termines, 32 bits                                   T35
DEF SVP_DRAPEAUX    EQU 103   ; 32 : drapeaux PROPRES (256) : voir les PLAGE_ de materiel.inc    T29
DEF SVP_ACCESSOIRES EQU 135   ; 2 : accessoires portes                                           T49
DEF SVP_CARNET      EQU 137   ; 8 : pages propres du carnet (indices, odeurs, reperes)           T43
DEF SVP_COFFRES     EQU 145   ; 2 : nombre de coffres, compteur du rare                          T44
DEF SVP_TEMPS       EQU 147   ; 3 : temps de jeu du personnage                                   T28 (TempsDeJeuImage)
DEF SVP_RESERVE     EQU 150   ; 6 : reserve                                                      a demander
DEF SVP_SOMME       EQU 156   ; 2 : somme de controle du bloc                                    T28
DEF SVP_TAILLE      EQU 158
ASSERT SVP_ETAT + 1 == SVP_PRENOM
ASSERT SVP_PRENOM + 8 == SVP_APPARENCE
ASSERT SVP_APPARENCE + 1 == SVP_EPISODE
ASSERT SVP_EPISODE + 3 == SVP_SAISON
ASSERT SVP_SAISON + 2 == SVP_POSITION
ASSERT SVP_POSITION + 4 == SVP_ETAPES
ASSERT SVP_ETAPES + 64 == SVP_APPRECIATIONS
ASSERT SVP_APPRECIATIONS + 16 == SVP_EPISODES
ASSERT SVP_EPISODES + 4 == SVP_DRAPEAUX
ASSERT SVP_DRAPEAUX + 32 == SVP_ACCESSOIRES
ASSERT SVP_ACCESSOIRES + 2 == SVP_CARNET
ASSERT SVP_CARNET + 8 == SVP_COFFRES
ASSERT SVP_COFFRES + 2 == SVP_TEMPS
ASSERT SVP_TEMPS + 3 == SVP_RESERVE
ASSERT SVP_RESERVE + 6 == SVP_SOMME
ASSERT SVP_SOMME + 2 == SVP_TAILLE

; Une copie = 112 + 4 x 158 = 744 octets ; deux copies = 1 488 octets, soit 18 % des 8 Ko (doc v2/02, partie 10).
DEF SVP_NB_PERSONNAGES EQU 4
ASSERT SVC_TAILLE + SVP_NB_PERSONNAGES * SVP_TAILLE == 744
