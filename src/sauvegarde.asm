; ============================================================
;  Sauvegarde de la partie, par BLOCS (tickets T21 puis T27)
;
;  La memoire de sauvegarde de la cartouche ($A000-$BFFF, 8 Ko, gardee par la pile) reste FERMEE tout
;  le temps : on ne l'ouvre que le temps de copier quelques octets, puis on la referme tout de suite
;  (une coupure de courant pendant qu'elle est ouverte pourrait l'abimer). Rien d'autre ne l'ouvre.
;
;  LE FORMAT (T27) : les octets sont nommes dans sauvegarde.inc, qui fait foi. Une copie = un bloc COMMUN
;  de SVC_TAILLE octets (ce que les quatre aventures partagent) suivi de SVP_NB_PERSONNAGES blocs de
;  SVP_TAILLE octets, un par personnage, dans l'ordre des HEROS_ de heros.asm. Chaque bloc porte sa propre
;  somme de controle sur 16 bits, a la fin (octet bas puis octet haut). Les quatre blocs de personnage sont
;  INDEPENDANTS : sauver n'ecrit que le bloc commun et le bloc du personnage joue, jamais les trois autres.
;
;  DEUX COPIES : copie A en SAUVE_COPIE_A, copie B en SAUVE_COPIE_B. On ecrit A puis B. A la lecture on prend,
;  pour chaque bloc, la PREMIERE copie ou il est valable (A, sinon B). Si l'on coupe le courant pendant
;  l'ecriture de A, sa somme est fausse et B (l'ancienne sauvegarde) reste bonne ; si on le coupe pendant B, A est deja bonne. Aucune copie
;  valable = partie neuve, sans bruit. BLOC PAR BLOC (T28) : a la lecture, chaque
;  bloc est pris dans la copie ou il est bon. Le bloc commun : A, sinon B, sinon partie neuve. Le bloc du
;  personnage que designe ce bloc commun : A, sinon B, sinon il repasse a SVP_JAMAIS (tout a zero) SANS toucher
;  au bloc commun (collection, jetons, drapeaux communs) ni aux trois autres personnages (on ne les lit meme
;  pas, et on ne les ecrit pas). Un bloc « jamais joue » dont la somme est juste est un bloc BON : on ne va pas
;  chercher une vieille aventure dans l'autre copie.
;
;  EN MEMOIRE VIVE : les deux blocs du moment, wSauveCommun et wSauvePerso (SVC_TAILLE + SVP_TAILLE octets).
;  C'est la boite aux lettres des autres chantiers : chacun ECRIT son champ dedans quand il veut et le RELIT
;  apres la reprise. SauverPartie recopie les tampons tels quels et refait les deux sommes : il n'efface
;  jamais le champ d'un autre. wSauveNum dit de quel personnage est le bloc qui est dans wSauvePerso.
;
;  LA VERSION 1 (T21 : 51 octets, signature « BRIG », version 1) N'EST PLUS RELUE : SAUVE_VERSION vaut 3 (T63 : les niveaux de mission passent de +25 a +40) et
;  une sauvegarde de version 1 ou 2 est refusee sans bruit (partie neuve). Le format change avant toute diffusion
;  (docs/v2/02-systemes-communs.md, partie 10).
;
;  ROUTINES (toutes dans la banque 0)
;      SauverPartie        range l'etat du jeu dans les deux copies. Modifie tout. Peut etre appelee
;                          a tout moment en exploration ou dans un script.
;      LireSauvegarde      cherche une copie valable et la met dans wSauveCommun et wSauvePerso. Retenue 0 =
;                          trouvee, retenue 1 = aucune. Modifie tout.
;      ReprendreOuCommencer  au demarrage : A = l'ecran a charger. Pose hJoueurX, hJoueurY, hDirection,
;                          wDrapeaux, les points et la mission : ceux de la sauvegarde si elle est valable,
;                          sinon ceux d'une partie neuve (E_BOURG_01, 72, 78, vers le bas, rien de leve).
;                          Ne dessine rien. Modifie tout.
;      EffacerSauvegarde   detruit les deux copies (pour « Nouvelle partie », T24). Modifie tout.
;      CmdSauver           commande de script `sauver` : sauve, puis affiche « Partie gardee. »
;      EssayerSauver       point de sauvegarde PROVISOIRE : la touche SELECT en exploration lance
;                          Script_Sauver (« Sauvegarder ? Oui / Non »). Retenue 1 = script lance.
;
;  CE QUE T27 RANGE AUJOURD'HUI, et ce qu'il laisse aux autres
;      bloc commun   : SVC_SIGNATURE (+ SVC_VERSION), SVC_DERNIER, SVC_DRAPEAUX (les 256 drapeaux communs,
;                      c'est-a-dire tout wDrapeaux ; depuis T29 les drapeaux PROPRES sont SVP_DRAPEAUX de wSauvePerso, sans copie),
;                      et depuis T28 la collection : SVC_COLLECTION (wCollObtenus), SVC_JETONS (wCollJetons),
;                      SVC_GRAINE (wGraine), puis SVC_SOMME. Les autres champs restent a zero jusqu'au ticket
;                      qui les ecrit.
;      bloc personnage : SVP_ETAT, SVP_POSITION (ecran, X, Y, regard), la mission en cours (SVP_MISSION,
;                      SVP_ETAPE, SVP_POINTS, SVP_NOTES : voir EmpaqueterMission), et depuis T28 SVP_COFFRES
;                      (wCollCoffres et wCollRetard DU PERSONNAGE JOUE seulement : un seul bloc est en memoire
;                      vive a la fois, T38 rechargera ceux des autres), SVP_SOMME.
;      SVP_PRENOM (8 octets) ne sert plus a rien : les prenoms sont fixes (decision de l'auteur, ex-T34). Il
;                      reste la comme OCTETS GARDES, a zero, pour ne pas decaler le bloc.
;      T66 : SauverPartie range AUSSI, toute seule, tout ce qui fait qu'une aventure reprend ou elle etait :
;                      l'episode en cours et les episodes termines (SVP_EPISODE_NUM, SVP_EPISODES), les deux tables des
;                      missions (wMissionEtapes puis wMissionNiveaux : 2 x MISSIONS_MAX octets = SVP_ETAPES + SVP_APPRECIATIONS,
;                      les 80 octets), et le REJEU EN COURS (SVP_REJEU_MISSION, SVP_REJEU_EPISODE ; pendant un rejeu, le
;                      champ « position » garde l'endroit de RETOUR, pas l'endroit ou l'on joue). ReprendreOuCommencer les
;                      relit (ChgApresLecture, changement.asm) : une mission finie, un episode en cours, un rejeu en route
;                      survivent a l'extinction, sans changer de personnage. Le temps de jeu compte seul (TempsDeJeuImage).
;
;  T92 : LA PARTIE SE GARDE TOUTE SEULE QUAND L'HISTOIRE AVANCE (ticket #206). Avant : la partie n'etait gardee qu'a la fin d'une
;  mission (FmFermer), aux deux ecrans d'episode, au coffre, au changement de personnage, au record d'un mini-jeu, au changement de
;  saison, et sur SELECT. Un drapeau pose, une etape franchie, un lieu trouve : rien n'etait garde. Eteindre apres 4 lieux sur 5
;  rendait la partie telle qu'elle etait au dernier de ces moments. Maintenant : LancerScript note un « repere » de l'avancement
;  (NoterRepere) et CmdFin le recalcule (SauverSiChange) ; s'il a change, SauverPartie est appelee. Le repere melange les 256
;  drapeaux communs, les 256 propres, la mission en cours (numero, etape, notes), ses points, les 40 etapes et les 40 appreciations.
;  On ne garde donc QU'A LA FIN d'un script (la partie est alors coherente : jamais entre un `poser` et l'`etape` qui le suit),
;  et seulement si le script a change quelque chose : parler a un personnage ne garde rien.
; ============================================================

; T25/T27 : les octets du format, les tailles, la version et la place des deux copies. Ce fichier fait foi.
INCLUDE "sauvegarde.inc"

; le temps de jeu : une seconde = 60 images
DEF TEMPS_IMAGES EQU 60
ASSERT ETAT_TITRE + 1 == ETAT_CHOIX && ETAT_CHOIX + 1 == ETAT_PRENOM, "TempsDeJeuImage : titre, choix et prenom se suivent"

; la partie neuve : devant la brigade
DEF DEPART_X EQU 72
DEF DEPART_Y EQU 78

SECTION "VariablesSauvegarde", WRAM0
wSauveCommun:   ds SVC_TAILLE   ; le bloc commun, tel qu'il part dans la cartouche
wSauvePerso:    ds SVP_TAILLE   ; le bloc du personnage joue
wSauveNum:      ds 1            ; de quel personnage est wSauvePerso (0 a SVP_NB_PERSONNAGES - 1)
wTempsImages:   ds 1            ; T66 : les images de la seconde en cours (0 a TEMPS_IMAGES - 1), voir TempsDeJeuImage
wSauveRepere:   ds 2            ; T92 : le repere de l'avancement au DEBUT du script en cours (NoterRepere), voir SauverSiChange

SECTION "Sauvegarde", ROM0

EXPORT wSauveCommun, wSauvePerso, wSauveNum, wTempsImages, wSauveRepere
EXPORT SauverPartie, LireSauvegarde, ReprendreOuCommencer, EffacerSauvegarde, CmdSauver, EssayerSauver

; ------------------------------------------------------------
; T25 : deux points d'accroche, vides. Routines en banque 0 (appelees depuis la banque 1 et depuis la boucle).
; ------------------------------------------------------------

; SauverFinMission
;   La sauvegarde automatique de fin de mission (doc v2/02, partie 8) : garde la partie, sans rien afficher.
;   Entree : appelee UNE fois par FmFermer (fin_mission.asm), quand le joueur a appuye sur A sur le bilan.
;   Sortie : retour avec ret ; modifie tout. Ne doit rien afficher (l'ecran de fin est encore la). La mission vient d'etre
;   marquee finie (wMissionEtapes) et son appreciation rangee (wMissionNiveaux) : SauverPartie range les deux tables.
SauverFinMission:
    jp SauverPartie             ; (entree_lointaine plus bas : meme nom, aucun registre change)

; TempsDeJeuImage
;   Le temps de jeu, compte en SECONDES : 60 images = 1 seconde (la console fait environ 59,7 images par seconde : l'erreur est
;   de 0,4 %). Il s'ecrit directement dans les deux tampons : SVC_TEMPS (4 octets, le total) et SVP_TEMPS (3 octets, le
;   personnage joue), poids faible d'abord ; SauverPartie les garde tels quels. Rien ne compte sur l'ecran titre, le choix du
;   personnage ni la saisie du prenom (ETAT_TITRE a ETAT_PRENOM). Pas de plafond : 3 octets de secondes = 194 jours de jeu.
;   Entree : appelee UNE fois par image par Boucle (boucle.asm), dans tous les etats.
;   Sortie : retour avec ret ; modifie AF, B, HL. Courte : 6 instructions les 59 images sur 60.
TempsDeJeuImage:
    ldh a, [hEtat]
    cp ETAT_TITRE
    jr c, .compte
    cp ETAT_PRENOM + 1
    ret c                       ; titre, choix, prenom : pas du temps de jeu
.compte
    ld hl, wTempsImages
    inc [hl]
    ld a, [hl]
    cp TEMPS_IMAGES
    ret nz
    ld [hl], 0
    ld hl, wSauveCommun + SVC_TEMPS
    ld b, 4
    call .plusUn
    ld hl, wSauvePerso + SVP_TEMPS
    ld b, 3
.plusUn                         ; HL = le premier octet (le plus faible), B = leur nombre : +1 avec retenue
    inc [hl]
    ret nz
    inc hl
    dec b
    jr nz, .plusUn
    ret

; La signature, rangee dans la ROM.
SauveSignature:
    db "BRIG"

; ------------------------------------------------------------
; OuvrirSauvegarde / FermerSauvegarde : les deux seules routines qui parlent a la puce pour la memoire
; de sauvegarde. Elle reste ouverte le moins longtemps possible : pas d'autre code entre les deux.
; ------------------------------------------------------------
OuvrirSauvegarde:
    xor a
    ld [rRAMB], a               ; banque 0 (la seule)
    ld a, $0A
    ld [rRAMG], a               ; $0A ouvre
    ret

FermerSauvegarde:
    xor a
    ld [rRAMG], a               ; $00 ferme
    ret

; ------------------------------------------------------------
; Les trois petits outils des blocs. Un bloc fait moins de 256 octets : son compteur tient dans B.
;   ViderBloc : HL = debut, B = nombre d'octets -> des zeros. Modifie AF, B, HL.
;   SommeBloc : HL = debut, B = nombre d'octets -> DE = leur somme sur 16 bits. Modifie AF, B, DE, HL.
;   ViderTampons : les deux tampons a zero, wSauveNum au personnage 0. Modifie tout.
; ------------------------------------------------------------
ViderBloc:
    xor a
.octet
    ld [hli], a
    dec b
    jr nz, .octet
    ret

SommeBloc:
    ld de, 0
.octet
    ld a, [hli]
    add e
    ld e, a
    jr nc, .suite
    inc d
.suite
    dec b
    jr nz, .octet
    ret

ViderTampons:
    ld hl, wSauveCommun
    ld b, SVC_TAILLE
    call ViderBloc
    ld hl, wSauvePerso
    ld b, SVP_TAILLE
    call ViderBloc
    xor a
    ld [wSauveNum], a
    ret

; ------------------------------------------------------------
; AdressePerso : HL = le debut d'une copie dans la cartouche -> HL = le bloc du personnage wSauveNum.
; Pas de multiplication : au plus trois additions. Modifie AF, B, DE, HL.
; ------------------------------------------------------------
AdressePerso:
    ld de, SVC_TAILLE
    add hl, de                  ; apres le bloc commun : le bloc du personnage 0
    ld a, [wSauveNum]
    and a
    ret z
    ld b, a
    ld de, SVP_TAILLE
.pas
    add hl, de
    dec b
    jr nz, .pas
    ret

; ------------------------------------------------------------
; T62 : le corps de la sauvegarde vit en banque BANQUE_SAUVEGARDE (la banque 0 etait pleine). En banque 0 il reste les
; petits outils (ouvrir, fermer, vider, sommer), la signature, les deux commandes de script et les entrees ci-dessous :
; chacune garde son nom et ne change aucun registre (entree_lointaine, materiel.inc). Les corps s'appellent Nom_corps.
; ------------------------------------------------------------
entree_lointaine SauverPartie
entree_lointaine DepaqueterMission
entree_lointaine DepaqueterCollection
entree_lointaine CommunValable
entree_lointaine PersoValable
entree_lointaine LirePerso
entree_lointaine ReprendreOuCommencer
entree_lointaine LireSauvegarde
entree_lointaine EffacerSauvegarde
entree_lointaine NoterRepere        ; T92 : appelee par LancerScript (script.asm)
entree_lointaine SauverSiChange     ; T92 : appelee par CmdFin (script.asm)

; ------------------------------------------------------------
; CmdSauver : la commande de script `sauver` (sans parametre). Sauve, puis montre « Partie gardee. »
; et attend la fin du texte, comme `dire`. Retenue 1 = rendre la main (le texte est a l'ecran).
; ------------------------------------------------------------
CmdSauver:
    call SauverPartie
    ld a, BRUIT_SAUVE           ; BRUITAGES : seulement la sauvegarde que le joueur VOIT (« Partie gardee. »), jamais l'automatique
    call DemanderBruitage
    ld bc, TEXTE_SAUVER_OK
    call LancerTexte
    jr nc, .lance
    and a                       ; texte inconnu (ne devrait pas arriver) : on passe a la suite
    ret
.lance
    ld a, ETAT_SCRIPT
    ldh [hEtat], a              ; LancerTexte a pose ETAT_DIALOGUE : le script reste le chef
    ld a, SCA_TEXTE
    ld [wScriptAttente], a
    scf
    ret

; ------------------------------------------------------------
; EssayerSauver : point de sauvegarde PROVISOIRE, en attendant le bureau de la brigade (T10) :
; SELECT en exploration lance « Sauvegarder ? Oui / Non ». Quand le bureau existera, on appellera
; LancerScript avec Script_Sauver depuis le declencheur du bureau et on retirera l'appel a cette routine.
; Sortie : retenue 1 = le script a demarre. Modifie tout.
; ------------------------------------------------------------
EssayerSauver:
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_SELECT, a
    jr z, .rien
    ld a, BANQUE_SCRIPTS
    ld hl, Script_Sauver
    call LancerScript
    scf
    ret
.rien
    and a
    ret


SECTION "Sauvegarde_moteur", ROMX, BANK[BANQUE_SAUVEGARDE]

; ------------------------------------------------------------
; T92 : la sauvegarde automatique a la fin d'un script qui a fait avancer la partie.
;
; CalculerRepere : le « repere » de l'avancement, sur deux octets : un melange par rotation et ou exclusif (A) et une somme (C),
; calcules sur tout ce qu'un script peut faire avancer : les 256 drapeaux communs (wDrapeaux), les 256 drapeaux propres
; (SVP_DRAPEAUX de wSauvePerso), la mission en cours (wMissionEnCours, wMissionEtape, wMissionNotes : trois octets qui se suivent
; dans missions.asm), les 40 etapes et les 40 appreciations, les points de la mission. Environ 190 octets lus : un peu plus de
; 2 000 cycles. Deux avancements differents donnent deux reperes differents, sauf coincidence (le melange seul pourrait
; s'annuler pour deux bits changes a 8 octets d'ecart ; la somme, elle, ne s'annule pas dans ce cas). Si deux avancements donnaient
; le meme repere, on garderait UNE fois de moins : jamais une sauvegarde fausse.
; Sortie : A et C. Modifie AF, BC, DE, HL.
; ------------------------------------------------------------
CalculerRepere:
    xor a
    ld c, a
    ld hl, wDrapeaux
    ld b, SVC_DRAPEAUX_NB
    call .melange
    ld hl, wSauvePerso + SVP_DRAPEAUX
    ld b, 32
    call .melange
    ld hl, wMissionEnCours
    ld b, 3
    call .melange
    ld hl, wMissionEtapes
    ld b, MISSIONS_MAX
    call .melange
    ld hl, wMissionNiveaux
    ld b, MISSIONS_MAX
    call .melange
    ld hl, wPointsMission
    ld b, 1
.melange                        ; HL = le premier octet, B = leur nombre, A = melange, C = somme : les met a jour
    ld e, a
    ld a, [hl]
    add c
    ld c, a
    ld a, e
    rlca
    xor [hl]
    inc hl
    dec b
    jr nz, .melange
    ret

; NoterRepere : le repere de maintenant est range dans wSauveRepere. Appelee par LancerScript, au debut de chaque script.
NoterRepere_corps:
    call CalculerRepere
    ld [wSauveRepere], a
    ld a, c
    ld [wSauveRepere + 1], a
    ret

; SauverSiChange : si le repere n'est plus celui du debut du script, garde la partie (SauverPartie). Appelee par CmdFin, a la
; FIN du script : la partie est coherente (rien n'est entre un `poser` et l'`etape` qui le suit). Sinon ne fait rien.
; Modifie tout.
SauverSiChange_corps:
    call CalculerRepere
    ld hl, wSauveRepere
    cp [hl]
    jr nz, .change
    inc hl
    ld a, c
    cp [hl]
    ret z                       ; rien n'a avance : on ne garde rien
.change
    jp SauverPartie_corps       ; (meme banque) il rend la main a l'entree, comme si elle l'avait appele

; ------------------------------------------------------------
; PoserSommes : refait les deux sommes de controle dans les tampons (la derniere chose avant d'ecrire).
; Modifie tout.
; ------------------------------------------------------------
PoserSommes:
    ld hl, wSauveCommun
    ld b, SVC_SOMME
    call SommeBloc
    ld a, e
    ld [wSauveCommun + SVC_SOMME], a
    ld a, d
    ld [wSauveCommun + SVC_SOMME + 1], a
    ld hl, wSauvePerso
    ld b, SVP_SOMME
    call SommeBloc
    ld a, e
    ld [wSauvePerso + SVP_SOMME], a
    ld a, d
    ld [wSauvePerso + SVP_SOMME + 1], a
    ret

; ------------------------------------------------------------
; EmpaqueterMission : ecrit la mission en cours dans le bloc du personnage.
; DepaqueterMission : l'inverse. Les quatre octets (T19, places par T27) :
;     SVP_MISSION   mission en cours + 1 ; 0 = aucune (wMissionEnCours vaut MISSION_AUCUNE)
;     SVP_ETAPE     etape en cours, 1 a 8 (wMissionEtape) ; 0 s'il n'y a pas de mission
;     SVP_POINTS    points de la mission en cours (wPointsMission)
;     SVP_NOTES     les notes recues (wMissionNotes) : bit 0 = note 1 ... bit 3 = note 4
; Les tables wMissionEtapes (etape de chacune des missions) et wMissionNiveaux (meilleure appreciation) sont rangees
; par ChgEmpaqueter (changement.asm), que EmpaqueterPartie appelle juste apres : SVP_ETAPES puis SVP_APPRECIATIONS, 80 octets.
; Elles sont relues par ChgApresLecture, avant la mission en cours.
; Au chargement, une mission en cours incoherente (numero hors limites, case vide de TableMissions, etape hors de
; 1 a 8) est ignoree : aucune mission, comme au debut. Modifient tout.
; ------------------------------------------------------------
EmpaqueterMission:
    xor a
    ld [wSauvePerso + SVP_MISSION], a
    ld [wSauvePerso + SVP_ETAPE], a
    ld [wSauvePerso + SVP_NOTES], a
    ld a, [wPointsMission]
    ld [wSauvePerso + SVP_POINTS], a
    ld a, [wMissionEnCours]
    cp MISSION_AUCUNE
    ret z                       ; pas de mission : les trois autres octets restent a zero
    inc a
    ld [wSauvePerso + SVP_MISSION], a
    ld a, [wMissionEtape]
    ld [wSauvePerso + SVP_ETAPE], a
    ld a, [wMissionNotes]
    ld [wSauvePerso + SVP_NOTES], a
    ret

DepaqueterMission_corps:
    ld a, [wSauvePerso + SVP_POINTS]
    ld [wPointsMission], a
    ld a, [wSauvePerso + SVP_MISSION]
    and a
    jr z, .aucune
    dec a                       ; le numero de la mission
    cp NB_MISSIONS
    jr nc, .aucune
    ld c, a
    call MissionEntree          ; (missions.asm) hl = son entree dans TableMissions
    ld a, [hl]                  ; MI_POINTS : 0 = pas de mission a ce numero
    and a
    jr z, .aucune
    ld de, MI_NB_ETAPES
    add hl, de
    ld b, [hl]                  ; B = son nombre d'etapes
    ld a, [wSauvePerso + SVP_ETAPE]
    and a
    jr z, .aucune               ; l'etape 0 n'existe pas
    cp b
    jr z, .bonneEtape
    jr nc, .aucune              ; plus d'etapes que la mission n'en a
.bonneEtape
    ld [wMissionEtape], a
    ld a, c
    ld [wMissionEnCours], a
    ld a, [wSauvePerso + SVP_NOTES]
    and (1 << MISSION_NOTES_MAX) - 1
    ld [wMissionNotes], a
    ld a, [wMissionEtape]
    jp MissionPoserEtape        ; range aussi l'etape dans wMissionEtapes (et revient)
.aucune
    ld a, MISSION_AUCUNE
    ld [wMissionEnCours], a
    xor a
    ld [wMissionEtape], a
    ld [wMissionNotes], a
    ret

; ------------------------------------------------------------
; EmpaqueterPartie : met l'etat du jeu dans les deux tampons, puis refait les sommes. N'efface rien d'autre :
; les champs des autres chantiers restent tels qu'ils sont dans les tampons. Modifie tout.
; ------------------------------------------------------------
EmpaqueterPartie:
    ; ---- le bloc commun ----
    ld hl, SauveSignature
    ld de, wSauveCommun + SVC_SIGNATURE
    ld bc, 4
    call Copier
    ld a, SAUVE_VERSION
    ld [wSauveCommun + SVC_VERSION], a
    ld a, [wHerosJoue]          ; qui est joue (heros.asm) : c'est son bloc qu'on ecrit
    cp SVP_NB_PERSONNAGES
    jr c, .heros
    xor a                       ; valeur impossible : on retombe sur le premier bloc
.heros
    ld [wSauveCommun + SVC_DERNIER], a
    ld [wSauveNum], a
    ld hl, wDrapeaux
    ld de, wSauveCommun + SVC_DRAPEAUX
    ld bc, SVC_DRAPEAUX_NB
    call Copier
    ld hl, wCollObtenus         ; T28 : la collection (collection.asm), les jetons, la graine du hasard
    ld de, wSauveCommun + SVC_COLLECTION
    ld bc, 32
    call Copier
    ld a, [wCollJetons]
    ld [wSauveCommun + SVC_JETONS], a
    ld a, [wGraine]
    ld [wSauveCommun + SVC_GRAINE], a
    ld a, [wGraine + 1]
    ld [wSauveCommun + SVC_GRAINE + 1], a
    ; ---- le bloc du personnage joue ----
    ld a, [wSauvePerso + SVP_ETAT]
    cp SVP_FINI
    jr z, .etat                 ; une aventure finie le reste
    ld a, SVP_EN_COURS
.etat
    ld [wSauvePerso + SVP_ETAT], a
    ld a, [wSauveNum]           ; T28 : les coffres de CE personnage (deux octets : le nombre, le compteur du rare)
    ld e, a
    ld d, 0
    ld hl, wCollCoffres
    add hl, de
    ld a, [hl]
    ld [wSauvePerso + SVP_COFFRES], a
    ld hl, wCollRetard
    add hl, de
    ld a, [hl]
    ld [wSauvePerso + SVP_COFFRES + 1], a
    ld a, [wEcranNum]
    ld [wSauvePerso + SVP_ECRAN], a
    ldh a, [hJoueurX]
    ld [wSauvePerso + SVP_X], a
    ldh a, [hJoueurY]
    ld [wSauvePerso + SVP_Y], a
    ldh a, [hDirection]
    ld [wSauvePerso + SVP_REGARD], a
    call EmpaqueterMission
    call ChgEmpaqueter          ; T66 : l'episode, les deux tables des missions, le rejeu en cours (changement.asm)
    jp PoserSommes

; ------------------------------------------------------------
; EcrireBlocs : HL = le debut d'une copie dans la cartouche. Y recopie le bloc commun et le bloc du
; personnage joue, et rien d'autre. La memoire de sauvegarde doit etre DEJA OUVERTE. Modifie tout.
; ------------------------------------------------------------
EcrireBlocs:
    push hl
    ld d, h
    ld e, l
    ld hl, wSauveCommun
    ld bc, SVC_TAILLE
    call Copier
    pop hl
    call AdressePerso
    ld d, h
    ld e, l
    ld hl, wSauvePerso
    ld bc, SVP_TAILLE
    jp Copier

; ------------------------------------------------------------
; SauverPartie : l'etat du jeu -> copie A, puis copie B. La memoire de sauvegarde n'est ouverte que
; pour les recopies (270 octets par copie : le bloc commun et un seul personnage). Modifie tout.
; ------------------------------------------------------------
SauverPartie_corps:
    call EmpaqueterPartie
    call OuvrirSauvegarde
    ld hl, SAUVE_COPIE_A
    call EcrireBlocs
    ld hl, SAUVE_COPIE_B
    call EcrireBlocs
    jp FermerSauvegarde         ; et on revient

; ------------------------------------------------------------
; CommunValable : le bloc commun de wSauveCommun est-il utilisable ?
; Sortie : retenue 0 = oui, retenue 1 = non. Modifie tout.
; Verifie : signature, version du format, numero de personnage possible, somme de controle.
; ------------------------------------------------------------
CommunValable_corps:
    ld hl, SauveSignature
    ld de, wSauveCommun + SVC_SIGNATURE
    ld b, 4
.signature
    ld a, [de]
    cp [hl]
    jr nz, .refus
    inc hl
    inc de
    dec b
    jr nz, .signature
    ld a, [wSauveCommun + SVC_VERSION]
    cp SAUVE_VERSION
    jr nz, .refus               ; une version 1 (T21) ou inconnue : refusee
    ld a, [wSauveCommun + SVC_DERNIER]
    cp SVP_NB_PERSONNAGES
    jr nc, .refus
    ld hl, wSauveCommun
    ld b, SVC_SOMME
    call SommeBloc
    ld a, [wSauveCommun + SVC_SOMME]
    cp e
    jr nz, .refus
    ld a, [wSauveCommun + SVC_SOMME + 1]
    cp d
    jr nz, .refus
    and a                       ; retenue 0 : valable
    ret
.refus
    scf
    ret

; ------------------------------------------------------------
; PersoValable : le bloc de personnage de wSauvePerso est-il BON (T28) ?
; Sortie : retenue 0 = bon, retenue 1 = abime. Modifie tout.
; Verifie : l'etat du bloc, la somme de controle, puis que l'ecran existe et que la position et le regard
; sont dans leurs limites (un bloc qui passe la somme sans ces conditions serait un accident).
; Un bloc SVP_JAMAIS dont la somme est juste est BON (le personnage n'a jamais ete joue) : l'appelant regarde
; SVP_ETAT pour savoir s'il y a une aventure a reprendre.
; ------------------------------------------------------------
PersoValable_corps:
    ld a, [wSauvePerso + SVP_ETAT]
    cp SVP_FINI + 1
    jr nc, .refus               ; un etat qui n'existe pas
    ld hl, wSauvePerso
    ld b, SVP_SOMME
    call SommeBloc
    ld a, [wSauvePerso + SVP_SOMME]
    cp e
    jr nz, .refus
    ld a, [wSauvePerso + SVP_SOMME + 1]
    cp d
    jr nz, .refus
    ld a, [wSauvePerso + SVP_ETAT]
    and a
    ret z                       ; SVP_JAMAIS, somme juste : bon (retenue 0), rien d'autre a verifier
    ld a, [wSauvePerso + SVP_ECRAN]
    call EcranExiste            ; retenue 1 = il existe
    jr nc, .refus
    ld a, [wSauvePerso + SVP_X]
    cp X_MAX + 1
    jr nc, .refus
    ld a, [wSauvePerso + SVP_Y]
    cp Y_MAX + 1
    jr nc, .refus
    ld a, [wSauvePerso + SVP_REGARD]
    cp DIR_DROITE + 1
    jr nc, .refus
    and a                       ; retenue 0 : valable
    ret
.refus
    scf
    ret

; ------------------------------------------------------------
; LireCopie : HL = le debut d'une copie dans la cartouche -> le bloc commun dans wSauveCommun, puis le bloc
; du personnage que ce bloc commun designe (SVC_DERNIER) dans wSauvePerso. Memoire ouverte le temps des deux
; recopies seulement. Modifie tout.
; ------------------------------------------------------------
LireCopie:
    push hl
    call OuvrirSauvegarde
    pop hl
    push hl
    ld de, wSauveCommun
    ld bc, SVC_TAILLE
    call Copier
    ld a, [wSauveCommun + SVC_DERNIER]
    cp SVP_NB_PERSONNAGES
    jr c, .numero
    xor a                       ; hors limites : on lit le bloc 0 pour rester dans la copie
.numero                         ;               (CommunValable refusera la copie de toute facon)
    ld [wSauveNum], a
    pop hl
    call AdressePerso
    ld de, wSauvePerso
    ld bc, SVP_TAILLE
    call Copier
    jp FermerSauvegarde

; ------------------------------------------------------------
; LirePerso : HL = le debut d'une copie dans la cartouche -> le bloc du personnage wSauveNum de CETTE copie dans
; wSauvePerso (le bloc commun n'est pas relu). Modifie tout.
; ------------------------------------------------------------
LirePerso_corps:
    push hl
    call OuvrirSauvegarde
    pop hl
    call AdressePerso
    ld de, wSauvePerso
    ld bc, SVP_TAILLE
    call Copier
    jp FermerSauvegarde

; ------------------------------------------------------------
; LireSauvegarde (T28) : chaque bloc est pris dans la copie ou il est bon.
; Sortie : retenue 0 = un bloc commun valable est dans wSauveCommun, wSauveNum dit quel personnage il designe, et
; wSauvePerso contient SON bloc (celui de A, sinon celui de B ; si les deux sont abimes : tout a zero, donc
; SVP_JAMAIS, et le bloc commun reste intact). Retenue 1 = aucun bloc commun valable : partie neuve (les tampons
; contiennent alors n'importe quoi : ReprendreOuCommencer les revide). Modifie tout.
; Deux lectures au plus quand tout va bien ou quand seule une copie est abimee ; trois si le bloc commun de A et
; le bloc du personnage de B sont abimes en meme temps.
; ------------------------------------------------------------
LireSauvegarde_corps:
    ld hl, SAUVE_COPIE_A
    call LireCopie              ; le bloc commun de A, et le bloc du personnage qu'il designe
    call CommunValable_corps
    jr c, .communB
    call PersoValable_corps
    ret nc                      ; A est bonne en entier
    ld hl, SAUVE_COPIE_B        ; le commun de A est bon, son personnage non : le meme personnage, dans B
    call LirePerso_corps
    call PersoValable_corps
    jr nc, .fini
    jr .abime
.communB
    ld hl, SAUVE_COPIE_B
    call LireCopie
    call CommunValable_corps
    ret c                       ; aucun bloc commun valable : partie neuve
    call PersoValable_corps
    ret nc                      ; le commun et le personnage de B
    ld hl, SAUVE_COPIE_A        ; le personnage de B est abime : on essaie celui de A
    call LirePerso_corps
    call PersoValable_corps
    jr nc, .fini
.abime
    ld hl, wSauvePerso          ; abime des deux cotes : ce personnage repasse a « jamais joue »
    ld b, SVP_TAILLE
    call ViderBloc
.fini
    and a                       ; retenue 0 : on a un bloc commun
    ret

; ------------------------------------------------------------
; ReprendreOuCommencer : voir l'en-tete. Sortie : A = l'ecran a charger. Modifie tout.
; ------------------------------------------------------------
ReprendreOuCommencer_corps:
    call ViderTampons           ; une memoire vive qui n'est pas a zero au demarrage ne doit rien inventer
    call LireSauvegarde_corps
    jr c, .neuve
    ; le bloc commun est bon : ce qui est a tout le monde revient, que le personnage ait une aventure ou non
    ld a, [wSauveCommun + SVC_DERNIER]
    ld [wHerosJoue], a          ; qui est joue : pose ici pour que le bloc relu et le bloc reecrit soient ceux du MEME
                                ; personnage. Seulement le numero : les dessins sont ceux de HerosPoser (choix.asm).
    ld hl, wSauveCommun + SVC_DRAPEAUX
    ld de, wDrapeaux
    ld bc, SVC_DRAPEAUX_NB
    call Copier
    call ChgApresLecture        ; T28 : la collection, les jetons, la graine, les coffres de ce personnage ; T66 : et l'episode,
                                ; les tables des missions, le rejeu en cours (changement.asm). AVANT la mission en cours.
    ld a, [wSauvePerso + SVP_ETAT]
    and a
    jr z, .debut                ; SVP_JAMAIS : ce personnage n'a pas d'aventure (jamais joue, ou bloc abime)
    ld a, [wSauvePerso + SVP_X]
    ldh [hJoueurX], a
    ld a, [wSauvePerso + SVP_Y]
    ldh [hJoueurY], a
    ld a, [wSauvePerso + SVP_REGARD]
    ldh [hDirection], a
    call DepaqueterMission_corps
    call OptionsAppliquer       ; T40 : son et eclairs reglables, relus de SVC_OPTIONS (carnet/page6.asm ; rend tout)
    ld a, [wSauvePerso + SVP_ECRAN]
    ret
.debut
    call DepaqueterMission_corps      ; le bloc est a zero : aucune mission, aucun point. Le debut d'une aventure,
    jr .depart                  ; mais les drapeaux communs et la collection sont ceux de la sauvegarde
.neuve
    call ViderTampons           ; les blocs lus n'etaient pas valables : on repart de zero
    call InitDrapeaux
    call InitPoints
.depart
    ld a, DEPART_X
    ldh [hJoueurX], a
    ld a, DEPART_Y
    ldh [hJoueurY], a
    xor a
    ldh [hDirection], a         ; DIR_BAS
    ld a, E_BOURG_01
    ret

; ------------------------------------------------------------
; DepaqueterCollection (T28) : l'inverse de ce que EmpaqueterPartie range pour T44 : la collection, les jetons, la
; graine du hasard (jamais 0 : sinon on resème), et les deux octets de SVP_COFFRES, qui vont au personnage
; wSauveNum seulement (un seul bloc de personnage est en memoire vive). Modifie tout.
; ------------------------------------------------------------
DepaqueterCollection_corps:
    ld hl, wSauveCommun + SVC_COLLECTION
    ld de, wCollObtenus
    ld bc, 32
    call Copier
    ld a, [wSauveCommun + SVC_JETONS]
    ld [wCollJetons], a
    ld a, [wSauveCommun + SVC_GRAINE]
    ld [wGraine], a
    ld b, a
    ld a, [wSauveCommun + SVC_GRAINE + 1]
    ld [wGraine + 1], a
    or b
    call z, HasardSemer         ; une graine a zero ne sort plus de zero : on remet celle du depart
    ld a, [wSauveNum]
    ld e, a
    ld d, 0
    ld hl, wCollCoffres
    add hl, de
    ld a, [wSauvePerso + SVP_COFFRES]
    ld [hl], a
    ld hl, wCollRetard
    add hl, de
    ld a, [wSauvePerso + SVP_COFFRES + 1]
    ld [hl], a
    ret

; ------------------------------------------------------------
; EffacerSauvegarde : met a zero les deux copies entieres, les quatre personnages compris (la signature
; n'y est plus : refusees). Modifie tout.
; ------------------------------------------------------------
EffacerSauvegarde_corps:
    call OuvrirSauvegarde
    ld hl, SAUVE_COPIE_A
    call .zero
    ld hl, SAUVE_COPIE_B
    call .zero
    jp FermerSauvegarde
.zero
    ld bc, SAUVE_TAILLE
.octet
    xor a
    ld [hli], a
    dec bc
    ld a, b
    or c
    jr nz, .octet
    ret


; Le script du point de sauvegarde : une question, puis `sauver` si la reponse est Oui (reponse 0).
SECTION "ScriptsSauvegarde", ROMX, BANK[BANQUE_SCRIPTS]

Script_Sauver:
    choix TEXTE_SAUVER_QUESTION
    selon .oui, .non
.oui
    sauver
    fin
.non
    fin
