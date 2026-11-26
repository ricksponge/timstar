; ============================================================
;  Les missions : mission en cours, etapes, notes, appreciation (ticket T19)
;
;  Les DONNEES d'une mission (nom, etapes, seuils, script) viennent de donnees/missions/*.txt : tools/missions.py
;  en fait TableMissions (banque 0, 9 octets par numero, voir MI_xxx dans script.inc) et les textes (banque 1).
;  Ce fichier garde ce que le jeu RETIENT et les commandes de script qui le changent.
;
;  CE QUE LE JEU RETIENT (WRAM ; T20 les lit, T21 les range dans la sauvegarde)
;    wMissionEnCours  numero de la mission en cours, MISSION_AUCUNE ($FF) s'il n'y en a pas (une seule a la fois)
;    wMissionEtape    etape de la mission en cours (1 a 8) ; 0 s'il n'y a pas de mission en cours
;    wMissionNotes    les notes de la mission en cours : bit 0 = note 1 ... bit 3 = note 4
;    wMissionEtapes   25 octets, un par numero de mission : 0 = pas encore ouverte, 1 a 8 = etape en cours (la derniere
;                     etape atteinte si on l'a laissee pour une autre), MISSION_FINIE ($FF) = finie
;    wMissionNiveaux  25 octets : l'appreciation de chaque mission, 0 = pas encore notee, 1 a 3. Une mission refaite garde
;                     sa MEILLEURE appreciation.
;    wMissionNiveau   le niveau (1 a 3) de la derniere mission finie : c'est ce que l'ecran de fin affiche
;    wPointsMission   (script_choix.asm) les points d'attention de la mission en cours
;
;  LES COMMANDES (script.inc) : chacune rend « retenue 0 » (la suite du script) sauf fin_mission (retenue 1).
;    mission n    commence la mission n : elle devient la mission en cours, etape 1, points a zero (InitPoints),
;                 notes effacees. Une mission deja commencee ou finie REPART DE ZERO (son appreciation d'avant est gardee
;                 jusqu'a la fin de la nouvelle). Si une autre mission etait en cours, elle est LAISSEE : remise a zero (CINQ-LIEUX : AbandonnerMission, rejouer.asm), son donneur la repropose.
;                 Numero sans mission (TableMissions vide) : rien ne change. M1 : toute mission qui existe commence,
;                 dans l'ordre que le joueur veut (plus de « pas a son tour » : EpisodeMissionPermise est retiree).
;    etape n      la mission en cours passe a l'etape n (1 a son nombre d'etapes). Hors mission ou numero hors limites : ignore.
;    note n       ecrit la note n (1 a son nombre de notes) : bit n - 1 de wMissionNotes. Hors mission ou hors limites : ignore.
;    fin_mission  niveau 3 si points >= seuil 3, sinon niveau 2 si points >= seuil 2, sinon niveau 1 ; la mission est finie
;                 (MISSION_FINIE, niveau range, plus de mission en cours, notes effacees) puis l'ecran de fin se lance
;                 (fin_mission.asm). Hors mission : ignore.
;  Rien de tout cela ne se voit a l'ecran, sauf fin_mission.
; ============================================================

SECTION "VariablesMissions", WRAM0
wMissionEnCours:  ds 1
wMissionEtape:    ds 1
wMissionNotes:    ds 1
wMissionNiveau:   ds 1
wMissionEtapes:   ds MISSIONS_MAX
wMissionNiveaux:  ds MISSIONS_MAX

SECTION "Missions", ROM0

EXPORT wMissionEnCours, wMissionEtape, wMissionNotes, wMissionNiveau, wMissionEtapes, wMissionNiveaux
EXPORT InitMissions, MissionEntree, CmdMission, CmdEtape, CmdNote, CmdFinMission

; T62 : le corps de InitMissions et de CmdFinMission vit en banque BANQUE_SAUVEGARDE (entree_lointaine, materiel.inc : meme nom,
; memes registres). Les commandes a parametre (mission, etape, note) restent ici : ScriptOctet lit le parametre dans la banque
; du script, qui doit rester visible.
entree_lointaine InitMissions
entree_lointaine CmdFinMission

; MissionEntree : A = numero de mission (0 a 24) -> HL = son entree dans TableMissions. Modifie A, DE.
MissionEntree:
    ld l, a
    ld h, 0
    ld e, a
    ld d, 0
    add hl, hl
    add hl, hl
    add hl, hl                  ; 8 x numero
    add hl, de                  ; 9 x numero
    ld de, TableMissions
    add hl, de
    ret

; MissionTextes (T65) : A = numero de mission -> HL = l'adresse de ses textes, A = la banque ou ils sont (MISSIONS_BANQUE, ou
; BANQUE_MISSIONS_SUITE quand le bit 15 de MI_TEXTES est leve : SUITE_DRAPEAU, materiel.inc). Le bit est retire de HL.
; Ne change aucune banque. Modifie A, DE, HL. Un numero sans mission rend 0 dans HL (MissionEntree ne le verifie pas).
MissionTextes:
    call MissionEntree
    ld de, MI_TEXTES
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    bit 7, h
    ld a, MISSIONS_BANQUE
    ret z
    res 7, h
    ld a, BANQUE_MISSIONS_SUITE
    ret

; mission : db numero. Commence la mission.
CmdMission:
    call ScriptOctet
    cp NB_MISSIONS
    jr nc, .rien                ; pas de mission a ce numero
    ld c, a
    call MissionEntree
    ld a, [hl]                  ; MI_POINTS
    and a
    jr z, .rien                 ; une case vide de la table
    ld a, [wMissionEnCours]
    cp MISSION_AUCUNE
    jr z, .libre
    cp c
    jr z, .libre
    push bc                     ; CINQ-LIEUX : une autre mission etait en cours, le joueur en prend une nouvelle : l'ancienne est LAISSEE
    call AbandonnerMission      ; (remise a zero, repropose par son donneur) : aucune mission en cours ne bloque les autres
    pop bc
.libre
    ld a, c
    ld [wMissionEnCours], a
    xor a
    ld [wMissionNotes], a
    call InitPoints
    ld a, 1
    call MissionPoserEtape
.rien
    and a                       ; retenue a 0 : suite
    ret

; MissionPoserEtape : A = etape. La range pour la mission en cours (wMissionEtape et wMissionEtapes). Modifie AF, DE, HL.
MissionPoserEtape:
    ld [wMissionEtape], a
    push af
    xor a
    ld [wRelance], a            ; RELANCE : on a avance (mission, etape, chargement) : le compteur d'indices repart de zero
    pop af
    ld d, a
    ld a, [wMissionEnCours]
    ld e, a
    ld a, d
    ld d, 0
    ld hl, wMissionEtapes
    add hl, de
    ld [hl], a
    ret

; etape : db n. La mission en cours passe a l'etape n.
CmdEtape:
    call ScriptOctet
    ld b, a                     ; B = l'etape voulue
    ld a, [wMissionEnCours]
    cp MISSION_AUCUNE
    jr z, .rien
    call MissionEntree
    ld de, MI_NB_ETAPES
    add hl, de
    ld a, [hl]                  ; nombre d'etapes de la mission
    cp b
    jr c, .rien                 ; moins d'etapes que demande
    ld a, b
    and a
    jr z, .rien                 ; l'etape 0 n'existe pas
    call MissionPoserEtape
.rien
    and a
    ret

; note : db n. Leve le bit n - 1 de wMissionNotes.
CmdNote:
    call ScriptOctet
    ld c, a                     ; C = la note voulue
    ld a, [wMissionEnCours]
    cp MISSION_AUCUNE
    jr z, .rien
    call MissionEntree
    ld de, MI_NB_NOTES
    add hl, de
    ld a, [hl]
    cp c
    jr c, .rien                 ; moins de notes que demande
    ld a, c
    and a
    jr z, .rien
    ld a, 1
    dec c
    jr z, .masque
.decaler
    add a
    dec c
    jr nz, .decaler
.masque
    ld hl, wMissionNotes
    or [hl]
    ld [hl], a
.rien
    and a
    ret


SECTION "Missions_moteur", ROMX, BANK[BANQUE_SAUVEGARDE]

; InitMissions : au demarrage. Aucune mission en cours, aucune ouverte, aucune notee. Modifie AF, B, HL.
InitMissions_corps:
    ld a, MISSION_AUCUNE
    ld [wMissionEnCours], a
    xor a
    ld [wMissionEtape], a
    ld [wMissionNotes], a
    ld [wMissionNiveau], a
    ld hl, wMissionEtapes
    ld b, MISSIONS_MAX * 2      ; (etapes puis niveaux : les deux tables se suivent)
.vider
    ld [hli], a
    dec b
    jr nz, .vider
    ret

; fin_mission : pas de parametre. Appreciation, mission finie, puis l'ecran de fin (retenue 1 : le script rend la main).
CmdFinMission_corps:
    xor a
    ld [wRelance], a            ; RELANCE : la mission avance (elle se finit) : le compteur d'indices repart de zero
    ld a, [wMissionEnCours]
    cp MISSION_AUCUNE
    jr z, .rien
    ld c, a                     ; C = la mission
    call MissionEntree
    inc hl                      ; MI_SEUIL2
    ld a, [hli]
    ld d, a
    ld e, [hl]                  ; D = seuil du niveau 2, E = seuil du niveau 3
    ld a, [wPointsMission]
    cp e
    ld b, 3
    jr nc, .niveau              ; assez de points pour le niveau 3
    cp d
    ld b, 2
    jr nc, .niveau
    ld b, 1
.niveau
    ld a, b
    ld [wMissionNiveau], a
    ld d, 0
    ld e, c
    ld hl, wMissionNiveaux
    add hl, de
    ld a, [hl]
    cp b
    jr nc, .gardeLAncien        ; une meilleure appreciation existe deja : on la garde
    ld [hl], b
.gardeLAncien
    ld hl, wMissionEtapes
    add hl, de
    ld [hl], MISSION_FINIE
    ld a, MISSION_AUCUNE
    ld [wMissionEnCours], a
    xor a
    ld [wMissionEtape], a
    ld [wMissionNotes], a
    ld a, c
    call LancerFinMission       ; (fin_mission.asm) A = la mission qui vient de finir
    scf                         ; retenue 1 : rendre la main
    ret
.rien
    and a
    ret
