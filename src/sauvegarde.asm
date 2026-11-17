; ============================================================
;  Sauvegarde de la partie (ticket T21)
;
;  La memoire de sauvegarde de la cartouche ($A000-$BFFF, 8 Ko, gardee par la pile) reste FERMEE tout
;  le temps : on ne l'ouvre que le temps de copier quelques octets, puis on la referme tout de suite
;  (une coupure de courant pendant qu'elle est ouverte pourrait l'abimer). Rien d'autre ne l'ouvre.
;
;  DEUX COPIES, un seul emplacement pour le joueur : copie A en $A000, copie B en $A080. On ecrit A
;  puis B. A la lecture on prend la PREMIERE copie valable (A, sinon B). Si l'on coupe le courant
;  pendant l'ecriture de A, sa somme de controle est fausse et B (l'ancienne sauvegarde) reste bonne ;
;  si on le coupe pendant B, A est deja bonne. Aucune copie valable = partie neuve, sans bruit.
;
;  FORMAT D'UNE COPIE (SAUVE_TAILLE = 51 octets, version SAUVE_VERSION = 1)
;      0-3    signature « BRIG »
;      4      numero de version du format (si le format change : le monter, les anciennes sont refusees)
;      5      ecran courant (wEcranNum)
;      6      hJoueurX
;      7      hJoueurY
;      8      hDirection
;      9-16   mission (8 octets) : octet 9 = points de la mission en cours (wPointsMission) ;
;             octets 10 a 12 = mission en cours + 1, etape, notes (T19) ; 13 a 16 libres (voir EmpaqueterMission)
;      17-48  wDrapeaux (32 octets, un drapeau = un bit, rang = numero de donnees/drapeaux.txt)
;      49-50  somme de controle : somme de tous les octets 0 a 48, sur 16 bits, octet bas puis octet haut
;
;  ROUTINES (toutes dans la banque 0)
;      SauverPartie        range l'etat du jeu dans les deux copies. Modifie tout. Peut etre appelee
;                          a tout moment en exploration ou dans un script.
;      LireSauvegarde      cherche une copie valable et la met dans wSauveTampon. Retenue 0 = trouvee,
;                          retenue 1 = aucune (rien d'autre n'est touche). Modifie tout.
;      ReprendreOuCommencer  au demarrage : A = l'ecran a charger. Pose hJoueurX, hJoueurY, hDirection,
;                          wDrapeaux et les points : ceux de la sauvegarde si elle est valable, sinon
;                          ceux d'une partie neuve (E_BOURG_01, 72, 78, vers le bas, rien de leve).
;                          Ne dessine rien. Modifie tout.
;      EffacerSauvegarde   detruit les deux copies (pour « Nouvelle partie », T24). Modifie tout.
;      CmdSauver           commande de script `sauver` : sauve, puis affiche « Partie gardee. »
;      EssayerSauver       point de sauvegarde PROVISOIRE : la touche SELECT en exploration lance
;                          Script_Sauver (« Sauvegarder ? Oui / Non »). Retenue 1 = script lance.
;
;  T19 (branche) : EmpaqueterMission / DepaqueterMission rangent la mission en cours, son etape et ses notes dans les
;  octets 10 a 12, sans changer la taille ni la version (les octets valaient 0 : la version 1 reste valable). Les tables
;  de toutes les missions (etapes, appreciations) ne tiennent pas : voir EmpaqueterMission.
; ============================================================

DEF SAUVE_VERSION   EQU 1
DEF SAUVE_TAILLE    EQU 51
DEF SAUVE_COPIE_A   EQU $A000
DEF SAUVE_COPIE_B   EQU $A080      ; la copie B est 128 octets plus loin : de la place pour grandir

DEF SV_SIGNATURE    EQU 0
DEF SV_VERSION      EQU 4
DEF SV_ECRAN        EQU 5
DEF SV_X            EQU 6
DEF SV_Y            EQU 7
DEF SV_DIR          EQU 8
DEF SV_MISSION      EQU 9
DEF SV_MISSION_NB   EQU 8
DEF SV_DRAPEAUX     EQU 17
DEF SV_DRAPEAUX_NB  EQU 32         ; la taille de wDrapeaux (drapeaux.asm)
DEF SV_SOMME        EQU 49
ASSERT SV_SOMME + 2 == SAUVE_TAILLE
ASSERT SV_DRAPEAUX + SV_DRAPEAUX_NB == SV_SOMME
ASSERT SV_MISSION + SV_MISSION_NB == SV_DRAPEAUX
ASSERT SAUVE_COPIE_A + SAUVE_TAILLE <= SAUVE_COPIE_B

; T25 : les octets reserves du jalon 2 (nouveau format par blocs : T27 le met en service ; aucun octet produit ici)
INCLUDE "sauvegarde.inc"

; la partie neuve : devant la brigade
DEF DEPART_X EQU 72
DEF DEPART_Y EQU 78

SECTION "VariablesSauvegarde", WRAM0
wSauveTampon:   ds SAUVE_TAILLE   ; une copie de travail : on y construit ou on y lit avant de toucher a la cartouche

SECTION "Sauvegarde", ROM0

EXPORT wSauveTampon, SauverPartie, LireSauvegarde, ReprendreOuCommencer, EffacerSauvegarde, CmdSauver, EssayerSauver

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
; SommeTampon : DE = somme (16 bits) des SV_SOMME premiers octets de wSauveTampon. Modifie AF, B, HL.
; ------------------------------------------------------------
SommeTampon:
    ld hl, wSauveTampon
    ld b, SV_SOMME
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

; ------------------------------------------------------------
; EmpaqueterMission : ecrit les variables de la mission dans les octets SV_MISSION a +7 du tampon.
; DepaqueterMission : l'inverse. Le contenu des 8 octets (T19) :
;     SV_MISSION + 0   points de la mission en cours (wPointsMission)
;     SV_MISSION + 1   mission en cours + 1 ; 0 = aucune (wMissionEnCours est MISSION_AUCUNE). Le « + 1 » garde
;                      valables les sauvegardes d'avant T19, ou ces octets valent 0 : elles disent « aucune mission »
;     SV_MISSION + 2   etape en cours, 1 a 8 (wMissionEtape) ; 0 s'il n'y a pas de mission
;     SV_MISSION + 3   les notes recues (wMissionNotes) : bit 0 = note 1 ... bit 3 = note 4
;     SV_MISSION + 4..7  libres (zero)
; CE QUI NE TIENT PAS : les tables wMissionEtapes (etape de chacune des 25 missions, ou « finie ») et wMissionNiveaux
; (meilleure appreciation de chacune, 2 bits x 25 = 50 bits) font 50 octets, ou 7 octets au mieux une fois tassees ;
; avec la mission en cours, il en faudrait 9 pour les 7 octets libres. On ne les range donc PAS : apres une reprise,
; aucune mission n'est « finie » ni « notee », et seule la mission en cours (avec son etape) est retrouvee. Pour les
; ranger : agrandir SV_MISSION_NB de 50 (SAUVE_TAILLE 51 -> 101, toujours sous les 128 octets qui separent les copies)
; et monter SAUVE_VERSION a 2 (voir le rapport de T19).
; Au chargement, une mission en cours incoherente (numero hors limites, case vide de TableMissions, etape hors de
; 1 a 8) est ignoree : aucune mission, comme au debut. Modifient tout.
; ------------------------------------------------------------
EmpaqueterMission:
    ld hl, wSauveTampon + SV_MISSION
    ld b, SV_MISSION_NB
    xor a
.vider
    ld [hli], a
    dec b
    jr nz, .vider
    ld a, [wPointsMission]
    ld [wSauveTampon + SV_MISSION], a
    ld a, [wMissionEnCours]
    cp MISSION_AUCUNE
    ret z                       ; pas de mission : le reste vaut 0
    inc a
    ld [wSauveTampon + SV_MISSION + 1], a
    ld a, [wMissionEtape]
    ld [wSauveTampon + SV_MISSION + 2], a
    ld a, [wMissionNotes]
    ld [wSauveTampon + SV_MISSION + 3], a
    ret

DepaqueterMission:
    ld a, [wSauveTampon + SV_MISSION]
    ld [wPointsMission], a
    ld a, [wSauveTampon + SV_MISSION + 1]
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
    ld a, [wSauveTampon + SV_MISSION + 2]
    and a
    jr z, .aucune               ; l'etape 0 n'existe pas
    cp b
    jr z, .bonneEtape
    jr nc, .aucune              ; plus d'etapes que la mission n'en a
.bonneEtape
    ld [wMissionEtape], a
    ld a, c
    ld [wMissionEnCours], a
    ld a, [wSauveTampon + SV_MISSION + 3]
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
; EmpaqueterPartie : construit une copie complete dans wSauveTampon d'apres l'etat du jeu. Modifie tout.
; ------------------------------------------------------------
EmpaqueterPartie:
    ld hl, SauveSignature
    ld de, wSauveTampon + SV_SIGNATURE
    ld bc, 4
    call Copier
    ld a, SAUVE_VERSION
    ld [wSauveTampon + SV_VERSION], a
    ld a, [wEcranNum]
    ld [wSauveTampon + SV_ECRAN], a
    ldh a, [hJoueurX]
    ld [wSauveTampon + SV_X], a
    ldh a, [hJoueurY]
    ld [wSauveTampon + SV_Y], a
    ldh a, [hDirection]
    ld [wSauveTampon + SV_DIR], a
    call EmpaqueterMission
    ld hl, wDrapeaux
    ld de, wSauveTampon + SV_DRAPEAUX
    ld bc, SV_DRAPEAUX_NB
    call Copier
    call SommeTampon
    ld a, e
    ld [wSauveTampon + SV_SOMME], a
    ld a, d
    ld [wSauveTampon + SV_SOMME + 1], a
    ret

; ------------------------------------------------------------
; SauverPartie : l'etat du jeu -> copie A, puis copie B. La memoire de sauvegarde n'est ouverte que
; pour les deux recopies. Modifie tout.
; ------------------------------------------------------------
SauverPartie:
    call EmpaqueterPartie
    call OuvrirSauvegarde
    ld hl, wSauveTampon
    ld de, SAUVE_COPIE_A
    ld bc, SAUVE_TAILLE
    call Copier
    ld hl, wSauveTampon
    ld de, SAUVE_COPIE_B
    ld bc, SAUVE_TAILLE
    call Copier
    jp FermerSauvegarde         ; et on revient

; ------------------------------------------------------------
; TamponValable : le contenu de wSauveTampon est-il une sauvegarde utilisable ?
; Sortie : retenue 0 = oui, retenue 1 = non. Modifie tout.
; Verifie : signature, version, somme de controle, puis que l'ecran existe et que la position et le
; regard sont dans leurs limites (une copie qui passe la somme sans ces conditions serait un accident).
; ------------------------------------------------------------
TamponValable:
    ld hl, SauveSignature
    ld de, wSauveTampon + SV_SIGNATURE
    ld b, 4
.signature
    ld a, [de]
    cp [hl]
    jr nz, .refus
    inc hl
    inc de
    dec b
    jr nz, .signature
    ld a, [wSauveTampon + SV_VERSION]
    cp SAUVE_VERSION
    jr nz, .refus
    call SommeTampon
    ld a, [wSauveTampon + SV_SOMME]
    cp e
    jr nz, .refus
    ld a, [wSauveTampon + SV_SOMME + 1]
    cp d
    jr nz, .refus
    ld a, [wSauveTampon + SV_ECRAN]
    call EcranExiste            ; retenue 1 = il existe
    jr nc, .refus
    ld a, [wSauveTampon + SV_X]
    cp X_MAX + 1
    jr nc, .refus
    ld a, [wSauveTampon + SV_Y]
    cp Y_MAX + 1
    jr nc, .refus
    ld a, [wSauveTampon + SV_DIR]
    cp DIR_DROITE + 1
    jr nc, .refus
    and a                       ; retenue 0 : valable
    ret
.refus
    scf
    ret

; ------------------------------------------------------------
; LireCopie : HL = adresse d'une copie dans la cartouche -> wSauveTampon. Memoire ouverte le temps
; de la recopie seulement. Modifie tout.
; ------------------------------------------------------------
LireCopie:
    push hl
    call OuvrirSauvegarde
    pop hl
    ld de, wSauveTampon
    ld bc, SAUVE_TAILLE
    call Copier
    jp FermerSauvegarde

; ------------------------------------------------------------
; LireSauvegarde : premiere copie valable (A puis B) dans wSauveTampon.
; Sortie : retenue 0 = trouvee ; retenue 1 = aucune. Modifie tout.
; ------------------------------------------------------------
LireSauvegarde:
    ld hl, SAUVE_COPIE_A
    call LireCopie
    call TamponValable
    ret nc
    ld hl, SAUVE_COPIE_B
    call LireCopie
    jr TamponValable            ; et on revient avec sa retenue

; ------------------------------------------------------------
; ReprendreOuCommencer : voir l'en-tete. Sortie : A = l'ecran a charger. Modifie tout.
; ------------------------------------------------------------
ReprendreOuCommencer:
    call LireSauvegarde
    jr c, .neuve
    ld a, [wSauveTampon + SV_X]
    ldh [hJoueurX], a
    ld a, [wSauveTampon + SV_Y]
    ldh [hJoueurY], a
    ld a, [wSauveTampon + SV_DIR]
    ldh [hDirection], a
    ld hl, wSauveTampon + SV_DRAPEAUX
    ld de, wDrapeaux
    ld bc, SV_DRAPEAUX_NB
    call Copier
    call DepaqueterMission
    ld a, [wSauveTampon + SV_ECRAN]
    ret
.neuve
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
; EffacerSauvegarde : met a zero les deux copies (la signature n'y est plus : refusees). Modifie tout.
; ------------------------------------------------------------
EffacerSauvegarde:
    call OuvrirSauvegarde
    ld hl, SAUVE_COPIE_A
    ld c, SAUVE_TAILLE
    call .zero
    ld hl, SAUVE_COPIE_B
    ld c, SAUVE_TAILLE
    call .zero
    jp FermerSauvegarde
.zero
    xor a
.octet
    ld [hli], a
    dec c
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
