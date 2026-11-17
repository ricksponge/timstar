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
;  DEUX COPIES : copie A en SAUVE_COPIE_A, copie B en SAUVE_COPIE_B. On ecrit A puis B. A la lecture on prend
;  la PREMIERE copie valable (A, sinon B). Si l'on coupe le courant pendant l'ecriture de A, sa somme est
;  fausse et B (l'ancienne sauvegarde) reste bonne ; si on le coupe pendant B, A est deja bonne. Aucune copie
;  valable = partie neuve, sans bruit. PROVISOIRE T28 : aujourd'hui une copie est prise ou refusee EN ENTIER
;  (bloc commun + bloc du personnage) ; T28 choisira la bonne copie BLOC PAR BLOC et remettra un personnage
;  abime des deux cotes a SVP_JAMAIS sans toucher aux trois autres ni a la collection.
;
;  EN MEMOIRE VIVE : les deux blocs du moment, wSauveCommun et wSauvePerso (SVC_TAILLE + SVP_TAILLE octets).
;  C'est la boite aux lettres des autres chantiers : chacun ECRIT son champ dedans quand il veut et le RELIT
;  apres la reprise. SauverPartie recopie les tampons tels quels et refait les deux sommes : il n'efface
;  jamais le champ d'un autre. wSauveNum dit de quel personnage est le bloc qui est dans wSauvePerso.
;
;  LA VERSION 1 (T21 : 51 octets, signature « BRIG », version 1) N'EST PLUS RELUE : SAUVE_VERSION vaut 2 et
;  une sauvegarde de version 1 est refusee sans bruit (partie neuve). Le format change avant toute diffusion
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
;                      c'est-a-dire tout wDrapeaux tant que T29 n'a pas coupe les drapeaux en deux moities),
;                      SVC_SOMME. Les autres champs restent a zero jusqu'au ticket qui les ecrit.
;      bloc personnage : SVP_ETAT, SVP_POSITION (ecran, X, Y, regard), la mission en cours (SVP_MISSION,
;                      SVP_ETAPE, SVP_POINTS, SVP_NOTES : voir EmpaqueterMission), SVP_SOMME.
;      SVP_PRENOM (8 octets) ne sert plus a rien : les prenoms sont fixes (decision de l'auteur, ex-T34). Il
;                      reste la comme OCTETS GARDES, a zero, pour ne pas decaler le bloc.
;      SVP_ETAPES et SVP_APPRECIATIONS (les 64 missions) attendent T19/T37 : apres une reprise, aucune mission
;                      n'est « finie » ni « notee », seule la mission en cours est retrouvee (comme avant T27,
;                      mais la place y est maintenant).
; ============================================================

; T25/T27 : les octets du format, les tailles, la version et la place des deux copies. Ce fichier fait foi.
INCLUDE "sauvegarde.inc"

; la partie neuve : devant la brigade
DEF DEPART_X EQU 72
DEF DEPART_Y EQU 78

SECTION "VariablesSauvegarde", WRAM0
wSauveCommun:   ds SVC_TAILLE   ; le bloc commun, tel qu'il part dans la cartouche
wSauvePerso:    ds SVP_TAILLE   ; le bloc du personnage joue
wSauveNum:      ds 1            ; de quel personnage est wSauvePerso (0 a SVP_NB_PERSONNAGES - 1)

SECTION "Sauvegarde", ROM0

EXPORT wSauveCommun, wSauvePerso, wSauveNum
EXPORT SauverPartie, LireSauvegarde, ReprendreOuCommencer, EffacerSauvegarde, CmdSauver, EssayerSauver

; ------------------------------------------------------------
; T25 : deux points d'accroche, vides. Routines en banque 0 (appelees depuis la banque 1 et depuis la boucle).
; ------------------------------------------------------------

; SauverFinMission
;   PROVISOIRE T28 : sauvegarde automatique de fin de mission (doc v2/02, partie 8). Aujourd'hui : rien ; le script
;   de la mission garde la partie avec `sauver` (T21).
;   Entree : appelee UNE fois par FmFermer (fin_mission.asm), quand le joueur a appuye sur A sur le bilan.
;   Sortie : retour avec ret ; modifie tout. Ne doit rien afficher (l'ecran de fin est encore la).
SauverFinMission:
    ret

; TempsDeJeuImage
;   PROVISOIRE T28 : compteur du temps de jeu (SVC_TEMPS et SVP_TEMPS). Aujourd'hui : rien. Aucun ticket du plan ne
;   l'ecrit : T28 par defaut, a confirmer par la session principale.
;   Entree : appelee UNE fois par image par Boucle (boucle.asm), dans tous les etats.
;   Sortie : retour avec ret ; modifie tout. Doit rester tres courte (quelques instructions par image).
TempsDeJeuImage:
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
; EmpaqueterMission : ecrit la mission en cours dans le bloc du personnage.
; DepaqueterMission : l'inverse. Les quatre octets (T19, places par T27) :
;     SVP_MISSION   mission en cours + 1 ; 0 = aucune (wMissionEnCours vaut MISSION_AUCUNE)
;     SVP_ETAPE     etape en cours, 1 a 8 (wMissionEtape) ; 0 s'il n'y a pas de mission
;     SVP_POINTS    points de la mission en cours (wPointsMission)
;     SVP_NOTES     les notes recues (wMissionNotes) : bit 0 = note 1 ... bit 3 = note 4
; CE QUI N'EST PAS ENCORE RANGE : les tables wMissionEtapes (etape de chacune des missions) et wMissionNiveaux
; (meilleure appreciation). Leur place existe maintenant dans le bloc (SVP_ETAPES, 64 octets, et
; SVP_APPRECIATIONS, 16 octets) mais c'est T19/T37 qui les remplira : apres une reprise, aucune mission n'est
; « finie » ni « notee », et seule la mission en cours (avec son etape) est retrouvee.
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

DepaqueterMission:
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
    ; ---- le bloc du personnage joue ----
    ld a, [wSauvePerso + SVP_ETAT]
    cp SVP_FINI
    jr z, .etat                 ; une aventure finie le reste
    ld a, SVP_EN_COURS
.etat
    ld [wSauvePerso + SVP_ETAT], a
    ld a, [wEcranNum]
    ld [wSauvePerso + SVP_ECRAN], a
    ldh a, [hJoueurX]
    ld [wSauvePerso + SVP_X], a
    ldh a, [hJoueurY]
    ld [wSauvePerso + SVP_Y], a
    ldh a, [hDirection]
    ld [wSauvePerso + SVP_REGARD], a
    call EmpaqueterMission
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
SauverPartie:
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
CommunValable:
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
; PersoValable : le bloc de personnage de wSauvePerso est-il une aventure commencee et utilisable ?
; Sortie : retenue 0 = oui, retenue 1 = non. Modifie tout.
; Verifie : l'etat du bloc, la somme de controle, puis que l'ecran existe et que la position et le regard
; sont dans leurs limites (un bloc qui passe la somme sans ces conditions serait un accident).
; ------------------------------------------------------------
PersoValable:
    ld a, [wSauvePerso + SVP_ETAT]
    and a
    jr z, .refus                ; SVP_JAMAIS : ce personnage n'a jamais ete joue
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
; CopieValable : les deux blocs lus (commun et personnage) sont-ils utilisables ?
; Sortie : retenue 0 = oui, retenue 1 = non. Modifie tout.
; PROVISOIRE T28 : une copie est prise ou refusee en entier ; T28 choisira bloc par bloc.
; ------------------------------------------------------------
CopieValable:
    call CommunValable
    ret c
    jp PersoValable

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
; LireSauvegarde : la premiere copie valable (A puis B) dans les deux tampons.
; Sortie : retenue 0 = trouvee ; retenue 1 = aucune (les tampons contiennent alors n'importe quoi :
; ReprendreOuCommencer les revide). Modifie tout.
; ------------------------------------------------------------
LireSauvegarde:
    ld hl, SAUVE_COPIE_A
    call LireCopie
    call CopieValable
    ret nc
    ld hl, SAUVE_COPIE_B
    call LireCopie
    jr CopieValable             ; et on revient avec sa retenue

; ------------------------------------------------------------
; ReprendreOuCommencer : voir l'en-tete. Sortie : A = l'ecran a charger. Modifie tout.
; ------------------------------------------------------------
ReprendreOuCommencer:
    call ViderTampons           ; une memoire vive qui n'est pas a zero au demarrage ne doit rien inventer
    call LireSauvegarde
    jr c, .neuve
    ld a, [wSauvePerso + SVP_X]
    ldh [hJoueurX], a
    ld a, [wSauvePerso + SVP_Y]
    ldh [hJoueurY], a
    ld a, [wSauvePerso + SVP_REGARD]
    ldh [hDirection], a
    ld a, [wSauveCommun + SVC_DERNIER]
    ld [wHerosJoue], a          ; PROVISOIRE T30 : le contrat de heros.asm confie a T30 la pose de wHerosJoue
                                ; a la reprise (SVC_DERNIER). T27 la fait ici pour que le bloc relu et le
                                ; bloc reecrit soient ceux du MEME personnage. T30 peut la reprendre.
    ld hl, wSauveCommun + SVC_DRAPEAUX
    ld de, wDrapeaux
    ld bc, SVC_DRAPEAUX_NB
    call Copier
    call DepaqueterMission
    ld a, [wSauvePerso + SVP_ECRAN]
    ret
.neuve
    call ViderTampons           ; les blocs lus n'etaient pas valables : on repart de zero
    call InitDrapeaux
    call InitPoints
    ld a, DEPART_X
    ldh [hJoueurX], a
    ld a, DEPART_Y
    ldh [hJoueurY], a
    xor a
    ldh [hDirection], a         ; DIR_BAS
    ld a, E_BOURG_01
    ret

; ------------------------------------------------------------
; EffacerSauvegarde : met a zero les deux copies entieres, les quatre personnages compris (la signature
; n'y est plus : refusees). Modifie tout.
; ------------------------------------------------------------
EffacerSauvegarde:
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

; ------------------------------------------------------------
; CmdSauver : la commande de script `sauver` (sans parametre). Sauve, puis montre « Partie gardee. »
; et attend la fin du texte, comme `dire`. Retenue 1 = rendre la main (le texte est a l'ecran).
; ------------------------------------------------------------
CmdSauver:
    call SauverPartie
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
