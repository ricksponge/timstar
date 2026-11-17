; ============================================================
;  Episodes : table, machine d'episode, carton, fin d'episode (tickets T35 a T37)
;  Chantier G (episodes). FICHIER POSE PAR T25 ; la table et la machine sont de T35.
;
;  Il est deja inclus par main.asm : le ticket qui le remplit change le CONTENU des routines (et ajoute les
;  siennes), sans toucher a main.asm, boucle.asm ni materiel.inc, qui sont geles pour tout le jalon 2.
;  Ses variables : une SECTION a lui, a la fin de ce fichier (jamais dans variables.inc). Ses constantes : ici.
;  Sa banque : BANQUE_EPISODES (materiel.inc) ; le corps de la machine y vit, la banque 0 n'a que les entrees.
;  Ses etiquettes : les lister dans un EXPORT (sans cela rgbasm ne les met pas dans le fichier .sym si rien ne les appelle).
;  Ses sections ROM s'appellent Episode_xxx : tools/budget.py les reconnait ainsi.
;
;  CE QU'EST UN EPISODE (doc v2/02, partie 5)
;  Une aventure est une suite d'episodes. Un episode : un carton (numero, titre, saison), une ouverture,
;  2 a 4 missions DANS UN ORDRE IMPOSE, une scene de fin, un ecran de fin d'episode. L'ordre est libre entre
;  les aventures, impose a l'interieur d'une aventure.
;
;  LES DONNEES (T35) viennent de donnees/episodes/*.txt : tools/episodes.py en fait TableEpisodes et les textes
;  (titre, saison), tous en banque BANQUE_EPISODES, et les constantes NB_EPISODES et EP_xxx (episodes.inc).
;  Le NUMERO d'un episode (le parametre de `episode N`) vaut heros x EPISODE_RANGS_MAX + rang - 1 : le heros
;  (HEROS_... de heros.asm) et le rang dans son aventure (1 a 32) s'en deduisent, et deux aventures ne peuvent
;  pas se marcher dessus.
;
;  CE QUE LE JEU RETIENT (WRAM, a la fin du fichier)
;    wEpisodeEnCours    numero de l'episode en cours, EPISODE_AUCUN ($FF) hors episode
;    wEpisodeEtape      ou l'on en est dans la liste des missions de l'episode : 0 = la premiere mission reste a
;                       faire ... nombre de missions = toutes sont finies
;    wEpisodeAttendue   le numero de la mission que l'episode attend MAINTENANT (la premiere de sa liste qui
;                       n'est pas finie), MISSION_AUCUNE s'il n'en attend plus
;    wEpisodesTermines  EPISODES_OCTETS octets = 32 bits, un par rang de l'aventure du personnage joue
;                       (bit du rang - 1). C'est exactement le champ SVP_EPISODES de la sauvegarde (T27).
;  wEpisodeEtape et wEpisodeAttendue ne sont pas des souvenirs : ils se RECALCULENT depuis wMissionEtapes
;  (missions.asm), qui dit quelles missions sont finies. Rien a garder, rien a remettre d'accord.
;
;  LA MACHINE (T35) : les deux commandes de script que T25 avait reservees
;    episode N      (SC_EPISODE)    entre dans l'episode N, ou le REPREND (la commande est idempotente : la
;                                   rejouer ne fait que recalculer ou l'on en est). Refuse un numero qui n'existe
;                                   pas, une entree vide, et un episode qui n'est pas de l'aventure du personnage
;                                   joue (wHerosJoue). Rien ne s'affiche : le carton est `carton` (T36).
;    fin_episode    (SC_FINEPISODE) termine l'episode en cours : son bit passe a 1 dans wEpisodesTermines et il
;                                   n'y a plus d'episode en cours. REFUSE (ne marque rien) si une mission de la
;                                   liste n'est pas finie : on ne termine pas un episode en sautant une mission.
;                                   Rien ne s'affiche : l'ecran de fin est T36.
;  Les quatre moments d'un episode, et qui les tient : le carton = `carton` (T36) ; l'ouverture et la scene de fin
;  = des scripts ordinaires (contenu) ; les missions = la liste de la table, dans l'ordre (ici) ; l'ecran de fin
;  = `fin_episode` (T36 pour l'ecran, T35 pour la marque).
;
;  CE QUI N'EST PAS ENCORE BRANCHE (dit dans la demande de fusion de T35)
;  - EpisodeMissionPermise dit si une mission est bien celle que l'episode attend. PROVISOIRE : personne ne
;    l'appelle encore. `mission N` (CmdMission, missions.asm) ne lui demande pas la permission : c'est le ticket
;    qui touchera missions.asm (T37, « rejouer ») qui branchera le refus. Aujourd'hui, un script qui lance une
;    mission hors de l'ordre n'est pas arrete, mais il ne fait pas avancer l'episode et `fin_episode` refuse.
;  - EpisodeEmpaqueter / EpisodeDepaqueter rangent et relisent les octets de l'episode dans un bloc de personnage
;    de la sauvegarde. PROVISOIRE T27 : le code lit encore l'ancien format (sauvegarde.asm) et personne ne les
;    appelle. Tant que T27 n'est pas la, un episode termine est oublie quand on eteint.
; ============================================================

; --- les limites. Les tests et tools/episodes.py les lisent ICI. ---
DEF EPISODE_AUCUN        EQU $FF  ; wEpisodeEnCours : aucun episode en cours
DEF EPISODES_OCTETS      EQU 4    ; les octets de « episodes termines » d'une aventure
DEF EPISODE_RANGS_MAX    EQU 32   ; episodes par aventure (un bit chacun)
DEF EPISODE_MISSIONS_MAX EQU 4    ; missions par episode (doc v2/02, partie 5 : 2 a 4)
; La taille de la place gardee dans la sauvegarde fait foi : si elle change, ces deux lignes ne s'assemblent plus.
ASSERT EPISODES_OCTETS == SVP_DRAPEAUX - SVP_EPISODES, "episodes termines : SVP_EPISODES ne fait plus 4 octets"
ASSERT EPISODE_RANGS_MAX == EPISODES_OCTETS * 8, "EPISODE_RANGS_MAX doit etre 8 bits par octet garde"

; --- une entree de TableEpisodes (banque BANQUE_EPISODES) ---
DEF EPI_NB_MISSIONS EQU 0        ; 1 : nombre de missions de l'episode (0 a EPISODE_MISSIONS_MAX)
DEF EPI_MISSIONS    EQU 1        ; 4 : leurs numeros, DANS L'ORDRE (MISSION_AUCUNE : place vide)
DEF EPI_TITRE       EQU 5        ; dw : adresse du titre (0 = pas d'episode a ce numero)
DEF EPI_SAISON      EQU 7        ; dw : adresse de la saison
DEF EPISODE_TAILLE  EQU 9
ASSERT EPI_MISSIONS + EPISODE_MISSIONS_MAX == EPI_TITRE
ASSERT EPI_TITRE + 2 == EPI_SAISON
ASSERT EPI_SAISON + 2 == EPISODE_TAILLE
ASSERT EPISODE_TAILLE == 9, "EpisodeAdresse multiplie par 9 a la main"

; NB_EPISODES et les EP_xxx (fabriques par tools/episodes.py). Aucun octet : ce fichier n'est que des DEF.
INCLUDE "episodes.inc"

SECTION "Episode_banque0", ROM0

EXPORT InitEpisode, EtatCarton, EtatFinEpisode, CmdEpisode, CmdCarton, CmdFinEpisode
EXPORT EpisodeMettreAJour, EpisodeMissionPermise, EpisodeEmpaqueter, EpisodeDepaqueter
EXPORT wEpisodeEnCours, wEpisodeEtape, wEpisodeAttendue, wEpisodesTermines

; InitEpisode
;   Au demarrage : aucun episode en cours, aucun episode termine.
;   Entree : aucune (une fois, au demarrage : ecran eteint, interruptions coupees, avant le premier ChargerEcran).
;   Sortie : retour avec ret ; modifie AF, B, HL.
InitEpisode:
    ld a, EPISODE_AUCUN
    ld [wEpisodeEnCours], a
    ld a, MISSION_AUCUNE
    ld [wEpisodeAttendue], a
    xor a
    ld [wEpisodeEtape], a
    ld hl, wEpisodesTermines
    ld b, EPISODES_OCTETS
.vider
    ld [hli], a
    dec b
    jr nz, .vider
    ret

; EtatCarton
;   PROVISOIRE T36 : le carton d'episode (numero, titre, saison). Vide : rend la main tout de suite.
;   Entree : aucune (appelee une fois par image tant que l'etat est actif, par EtatCourant).
;   Sortie : retour avec ret ; modifie tout. Le ticket qui l'ecrit change hEtat quand l'ecran est fini.
EtatCarton:
    ret

; EtatFinEpisode
;   PROVISOIRE T36 : l'ecran de fin d'episode. Vide : rend la main tout de suite.
;   Entree : aucune (appelee une fois par image tant que l'etat est actif, par EtatCourant).
;   Sortie : retour avec ret ; modifie tout. Le ticket qui l'ecrit change hEtat quand l'ecran est fini.
EtatFinEpisode:
    ret

; CmdEpisode : commande de script `episode N` (db numero d'episode).
;   Entre dans l'episode N, ou le reprend. Rien ne s'affiche.
;   Entree : la banque du script est visible ; le curseur du script est juste apres l'octet de commande.
;   Sortie : retenue 0 = commande suivante (toujours : un numero refuse ne casse pas le script). Modifie tout.
CmdEpisode:
    call ScriptOctet            ; le parametre : le numero d'episode
    ld c, a
    ld a, BANQUE_EPISODES
    ld hl, EpisodeEntrer
    call AppelLointain
    and a                       ; retenue 0
    ret

; CmdCarton : commande de script `carton`.
;   PROVISOIRE T36 : commande reservee par T25. Vide : elle ne fait rien et le script continue.
;   Entree : la banque du script est visible ; le curseur du script est juste apres l'octet de commande.
;   Sortie : retenue 0 = commande suivante, retenue 1 = rendre la main jusqu'a l'image suivante (voir script.asm).
CmdCarton:
    and a                       ; retenue 0
    ret

; CmdFinEpisode : commande de script `fin_episode`.
;   Termine l'episode en cours (sa marque dans wEpisodesTermines), s'il est vraiment fini. Rien ne s'affiche :
;   T36 ajoutera l'ecran de fin d'episode (et la sauvegarde) derriere cette marque.
;   Entree : la banque du script est visible.
;   Sortie : retenue 0 = commande suivante. Modifie tout.
CmdFinEpisode:
    ld a, BANQUE_EPISODES
    ld hl, EpisodeFinir
    call AppelLointain
    and a                       ; retenue 0
    ret

; EpisodeMettreAJour : recalcule wEpisodeEtape et wEpisodeAttendue depuis wMissionEtapes.
;   Entree : aucune. Sortie : ret ; modifie tout. (Le corps est en banque BANQUE_EPISODES.)
EpisodeMettreAJour:
    ld a, BANQUE_EPISODES
    ld hl, EpisodeRecalculer
    jp AppelLointain            ; et on revient a l'appelant

; EpisodeMissionPermise : cette mission est-elle celle que l'episode attend maintenant ?
;   PROVISOIRE T37 : personne ne l'appelle encore (voir l'en-tete du fichier).
;   Entree : A = numero de mission.
;   Sortie : retenue 0 = permise (hors episode, ou episode sans mission restante : tout est permis) ;
;            retenue 1 = ce n'est pas son tour. Modifie tout.
EpisodeMissionPermise:
    push af                     ; le numero demande (AppelLointain se sert de A, B et HL)
    call EpisodeMettreAJour
    pop af
    ld c, a
    ld a, [wEpisodeEnCours]
    cp EPISODE_AUCUN
    jr z, .permise              ; hors episode : rien n'est impose
    ld a, [wEpisodeAttendue]
    cp MISSION_AUCUNE
    jr z, .permise              ; l'episode n'attend plus de mission
    cp c
    jr nz, .refus
.permise
    and a                       ; retenue 0
    ret
.refus
    scf
    ret

; EpisodeEmpaqueter : ecrit l'episode dans un bloc de personnage de la sauvegarde.
;   PROVISOIRE T27 : personne ne l'appelle encore (le code lit l'ancien format).
;   Entree : HL = le debut du bloc du personnage. Ecrit l'octet SVP_EPISODE (l'episode en cours) et les
;            EPISODES_OCTETS octets SVP_EPISODES. Ne touche PAS aux deux octets « mission » et « etape »
;            de SVP_EPISODE + 1 et + 2 : ils sont a la mission (T28).
;   Sortie : ret ; modifie tout.
EpisodeEmpaqueter:
    push hl
    ld de, SVP_EPISODE
    add hl, de
    ld a, [wEpisodeEnCours]
    ld [hl], a
    pop hl
    ld de, SVP_EPISODES
    add hl, de
    ld d, h
    ld e, l
    ld hl, wEpisodesTermines
    ld bc, EPISODES_OCTETS
    jp Copier                   ; et on revient

; EpisodeDepaqueter : relit l'episode depuis un bloc de personnage de la sauvegarde.
;   PROVISOIRE T27 : personne ne l'appelle encore.
;   Entree : HL = le debut du bloc du personnage.
;   Sortie : ret ; modifie tout. Un episode qui n'existe pas, ou qui n'est pas de l'aventure du personnage joue,
;            devient EPISODE_AUCUN (comme un depart). wEpisodeEtape et wEpisodeAttendue sont recalcules.
EpisodeDepaqueter:
    push hl
    ld de, SVP_EPISODES
    add hl, de
    ld de, wEpisodesTermines
    ld bc, EPISODES_OCTETS
    call Copier
    pop hl
    ld de, SVP_EPISODE
    add hl, de
    ld a, EPISODE_AUCUN
    ld [wEpisodeEnCours], a
    ld c, [hl]                  ; l'episode garde
    ld a, BANQUE_EPISODES
    ld hl, EpisodeEntrer        ; il controle le numero, l'entree et l'aventure
    call AppelLointain
    jp EpisodeMettreAJour       ; et on revient

; ============================================================
;  Le corps de la machine, en banque BANQUE_EPISODES. Appele par AppelLointain : la banque d'avant est remise
;  au retour. ATTENTION, AppelLointain ne rend pas la retenue (son `pop af`) : une reponse se lit dans la WRAM.
; ============================================================

SECTION "Episode_corps", ROMX, BANK[BANQUE_EPISODES]

EXPORT EpisodeEntrer, EpisodeRecalculer, EpisodeFinir, EpisodeAdresse

; EpisodeAdresse : C = numero d'episode (plus petit que NB_EPISODES) -> HL = son entree dans TableEpisodes.
;   Modifie A, DE, HL.
EpisodeAdresse:
    ld l, c
    ld h, 0
    ld e, l
    ld d, 0
    add hl, hl
    add hl, hl
    add hl, hl                  ; 8 x numero
    add hl, de                  ; 9 x numero (EPISODE_TAILLE)
    ld de, TableEpisodes
    add hl, de
    ret

; EpisodeEntrer : entre dans l'episode C, ou le reprend.
;   Entree : C = le numero. Sortie : ret ; modifie tout. Un numero refuse ne change rien du tout.
EpisodeEntrer:
    ld a, c
    cp NB_EPISODES
    ret nc                      ; pas d'episode a ce numero
    call EpisodeAdresse
    push hl
    ld de, EPI_TITRE
    add hl, de
    ld a, [hli]
    or [hl]                     ; adresse du titre a zero = entree vide
    pop hl
    ret z
    ld a, c
    rlca
    rlca
    rlca
    and %00000111               ; numero / 32 = le heros (ASSERT EPISODE_RANGS_MAX == 32 plus haut)
    ld b, a
    ld a, [wHerosJoue]
    cp b
    ret nz                      ; cet episode est d'une autre aventure : on n'y entre pas
    ld a, c
    ld [wEpisodeEnCours], a
    jr EpisodeRecalculer

; EpisodeRecalculer : d'apres wMissionEtapes, range dans wEpisodeEtape ou l'on en est et dans wEpisodeAttendue
;   la mission que l'episode attend maintenant (la premiere de sa liste qui n'est pas finie).
;   Entree : aucune (lit wEpisodeEnCours). Sortie : ret ; modifie tout.
;   Un episode sans mission ecrite : etape 0 et plus rien a attendre (il n'impose rien).
EpisodeRecalculer:
    xor a
    ld [wEpisodeEtape], a
    ld a, MISSION_AUCUNE
    ld [wEpisodeAttendue], a
    ld a, [wEpisodeEnCours]
    cp EPISODE_AUCUN
    ret z
    ld c, a
    call EpisodeAdresse
    ld a, [hl]                  ; EPI_NB_MISSIONS
    and a
    ret z                       ; aucune mission : rien a attendre
    ld b, a                     ; B = combien de missions
    inc hl                      ; EPI_MISSIONS : la liste, dans l'ordre
    ld c, 0                     ; C = la place dans la liste
.mission
    ld a, [hli]
    ld e, a                     ; E = le numero de la mission
    push hl
    ld d, 0
    ld hl, wMissionEtapes
    add hl, de
    ld a, [hl]                  ; son etape : MISSION_FINIE = finie
    pop hl
    cp MISSION_FINIE
    jr nz, .attendue
    inc c
    ld a, c
    cp b
    jr c, .mission
    ld a, b
    ld [wEpisodeEtape], a       ; toutes finies : l'etape vaut le nombre de missions
    ret
.attendue
    ld a, c
    ld [wEpisodeEtape], a
    ld a, e
    ld [wEpisodeAttendue], a
    ret

; EpisodeFinir : termine l'episode en cours.
;   Entree : aucune. Sortie : ret ; modifie tout.
;   Refuse s'il n'y a pas d'episode en cours, ou si une mission de sa liste n'est pas finie : rien n'est marque,
;   l'episode reste en cours (l'ordre des missions est ainsi impose jusqu'au bout).
EpisodeFinir:
    ld a, [wEpisodeEnCours]
    cp EPISODE_AUCUN
    ret z
    call EpisodeRecalculer      ; ou en est-on vraiment ?
    ld a, [wEpisodeAttendue]
    cp MISSION_AUCUNE
    ret nz                      ; une mission de la liste reste a faire : l'episode ne se termine pas
    ld a, [wEpisodeEnCours]
    and EPISODE_RANGS_MAX - 1   ; le rang - 1 : son bit dans wEpisodesTermines
    ld c, a
    call EpisodeMarquer
    ld a, EPISODE_AUCUN
    ld [wEpisodeEnCours], a
    jr EpisodeRecalculer

; EpisodeMarquer : leve le bit C (0 a 31) de wEpisodesTermines. Modifie tout.
EpisodeMarquer:
    ld a, c
    and %00000111               ; le bit dans son octet
    ld b, a
    ld a, 1
    jr z, .masquePret
.decaler
    add a
    dec b
    jr nz, .decaler
.masquePret
    ld b, a                     ; B = le masque
    ld a, c
    srl a
    srl a
    srl a                       ; l'octet (0 a EPISODES_OCTETS - 1)
    ld e, a
    ld d, 0
    ld hl, wEpisodesTermines
    add hl, de
    ld a, b
    or [hl]
    ld [hl], a
    ret

SECTION "Episode_variables", WRAM0

wEpisodeEnCours:    ds 1
wEpisodeEtape:      ds 1
wEpisodeAttendue:   ds 1
wEpisodesTermines:  ds EPISODES_OCTETS

; TableEpisodes et les textes (titre, saison), en banque BANQUE_EPISODES : ce fichier ouvre sa propre section,
; il reste donc a la FIN (fabrique par tools/episodes.py depuis donnees/episodes/*.txt).
INCLUDE "episodes_donnees.inc"
