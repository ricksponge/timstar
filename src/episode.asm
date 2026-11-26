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
;  CONTRAT DU CARTON ET DE L'ECRAN DE FIN D'EPISODE (T36). Ce dont T37, T38 et T46 ont besoin.
;    - Entree : les deux commandes de script, et rien d'autre.
;        `carton`       montre le carton de l'episode EN COURS (wEpisodeEnCours). Hors episode : ne fait rien.
;        `fin_episode`  termine l'episode en cours (marque de T35) PUIS montre l'ecran de fin. Si l'episode ne peut
;                       pas se terminer (une mission reste a faire, ou pas d'episode) : rien ne s'affiche.
;      Le script rend la main (retenue 1) et reprend a la commande suivante quand l'ecran est ferme.
;    - Sortie : ETAT_SCRIPT, wScriptAttente = SCA_RIEN, plus de parleur. L'ecran d'exploration est recharge
;      (ChargerEcran sur wEcranNum), le heros n'a pas bouge, les personnages sont revenus.
;    - Touche A : une seule, elle ferme (apres une garde courte, ECE_GARDE). Aucune autre touche.
;    - La partie est GARDEE aux deux ecrans (SauverPartie), des que l'ecran est entierement visible et AVANT que le
;      joueur appuie : « Partie gardee. » apparait alors. L'episode en cours et les episodes termines sont ranges
;      dans le bloc du personnage (EpisodeEmpaqueter) juste avant.
;    - Ce qu'il laisse derriere lui : wEcNumero (l'episode montre), wEcMode (ECE_CARTON ou ECE_FIN). le coffre d'episode
;      (dore, rare garanti) s'ouvre a la fin de ECE_ATTENTE de l'ecran de fin, sur A, avant le fondu (T70, EcFermer) :
;      il prend la main, recharge l'exploration et rend la main au script. Le carton n'ouvre aucun coffre.
;    - LE CARTON (20 x 18, tuiles de la police, banque video 1) : rangee 2-3 une etoile doree ; rangee 5 « Episode N »
;      (N = le rang dans l'aventure) ; rangees 8 et 9 le titre (1 ou 2 lignes, centrees) ; rangee 12 la saison ;
;      rangee 15 « Partie gardee. » ; rangee 16 l'invite qui clignote.
;    - L'ECRAN DE FIN : rangee 1 « Episode termine » ; rangees 3 et 4 le titre ; des rangees 6 : les missions DANS
;      L'ORDRE DE L'EPISODE. Gendarme et educatrice : le titre de la mission, puis son appreciation (« Bon travail »)
;      sur la rangee d'en dessous. Eleve et Rouxy : AUCUNE appreciation (doc v2/02, 5 et question 6) : une coche et le
;      titre. Rangee 14 « A suivre » s'il y a un episode derriere ; rangee 15 « Partie gardee. » ; rangee 16 l'invite.
;    - Les phases (wEcPhase) : SORTIE (fondu vers le blanc) CHARGE (ecran eteint, on dessine) ENTREE (fondu depuis le
;      blanc) GARDER (la partie est gardee) ATTENTE (A) FERME (fondu) RECHARGE (ecran eteint, l'exploration revient)
;      REENTREE (fondu, puis la main au script). Modele : src/fin_mission.asm.
;
;  CE QU'EST UN EPISODE (doc v2/02, partie 5)
;  Une aventure est une suite d'episodes. Un episode : un carton (numero, titre, saison), une ouverture,
;  2 a 4 missions, une scene de fin, un ecran de fin d'episode. M1 (25 novembre 2026, decision de l'auteur) : un episode est un
;  CHAPITRE (un rangement, un titre, un carton). Le joueur choisit ses missions DANS L'ORDRE QU'IL VEUT : le moteur n'en refuse plus
;  aucune « parce que ce n'est pas son tour ». Seule regle gardee : UNE mission a la fois (les gardes sont dans les scripts).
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
;                                   joue (wHerosJoue). Rien ne s'affiche : le carton est `carton` (T36, plus bas).
;    fin_episode    (SC_FINEPISODE) termine l'episode en cours : son bit passe a 1 dans wEpisodesTermines et il
;                                   n'y a plus d'episode en cours. REFUSE (ne marque rien) si une mission de la
;                                   liste n'est pas finie : on ne termine pas un episode en sautant une mission.
;                                   Puis l'ecran de fin d'episode (T36) s'affiche, s'il a vraiment ete termine.
;  Les quatre moments d'un episode, et qui les tient : le carton = `carton` (T36) ; l'ouverture et la scene de fin
;  = des scripts ordinaires (contenu) ; les missions = la liste de la table, dans l'ordre (ici) ; l'ecran de fin
;  = `fin_episode` (T36 pour l'ecran, T35 pour la marque).
;
;  PLUS D'ORDRE IMPOSE, ET LA REPRISE (T66, puis M1)
;  - M1 : EpisodeMissionPermise n'existe plus. `mission N` (CmdMission, missions.asm) commence toute mission qui existe, dans
;    n'importe quel ordre. wEpisodeAttendue (la premiere mission de la liste qui n'est pas finie) ne sert plus qu'a `fin_episode`, qui
;    refuse de marquer un episode termine tant qu'une de ses missions reste a faire.
;  - EpisodeEmpaqueter ecrit les octets de l'episode dans le bloc de personnage de la sauvegarde ; SauverPartie l'appelle elle-meme
;    (ChgEmpaqueter, changement.asm), comme le carton et l'ecran de fin d'episode (T36) le faisaient deja. EpisodeDepaqueter les
;    relit : ReprendreOuCommencer (sauvegarde.asm) l'appelle a la reprise par ChgApresLecture, apres les tables des missions.
;
;  LA FIN DU JEU A 70 % (M1)
;  - Toutes les missions de l'eleve pesent pareil (BarreCompter, carnet/barre.asm : « faite » = une appreciation ou MISSION_FINIE ;
;    le total vient de TableEpisodes, jamais ecrit en dur). Des que faites x 100 >= FIN_POURCENT x total, la fin est GAGNEE.
;  - UN SEUL POINT D'ACCROCHE : CmdFin (script.asm) appelle FinJeuControler a la fin de TOUT script. Rien a ecrire dans les scripts.
;    La fin se joue donc juste apres le script de la mission qui franchit le seuil : son ecran de fin, son coffre, ce que le script dit
;    encore (la scene du bus, la fin d'episode), PUIS Script_FinDuJeu (scripts_lettre.asm) : fin douce, lettre, drapeau, etoile.
;  - La condition est CALCULEE a chaque fois, sans variable : seul le drapeau DR_ELEVE_AVENTURE_FINIE dit « deja jouee ». Il n'est
;    JAMAIS baisse par le moteur (avant M1, EpisodeRecalculer le baissait a chaque `mission`) : la fin ne se joue qu'une fois,
;    et le joueur peut continuer a jouer jusqu'a 100 %. Ajouter une mission recule le seuil, comme avant (T85) : rien a rouvrir.
; ============================================================

; --- les limites. Les tests et tools/episodes.py les lisent ICI. ---
DEF EPISODE_AUCUN        EQU $FF  ; wEpisodeEnCours : aucun episode en cours
DEF EPISODES_OCTETS      EQU 4    ; les octets de « episodes termines » d'une aventure
DEF EPISODE_RANGS_MAX    EQU 32   ; episodes par aventure (un bit chacun)
DEF EPISODE_MISSIONS_MAX EQU 4    ; missions par episode (doc v2/02, partie 5 : 2 a 4)
DEF FIN_POURCENT         EQU 70   ; M1 : la fin du jeu se gagne quand faites x 100 >= FIN_POURCENT x total (missions de l'eleve)
; T102 : le nouveau jeu compte des LECTURES : LU_NB, LU_SEUIL et les deux suites de drapeaux sont definis dans carnet/barre.asm (un seul endroit).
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

; --- le carton et l'ecran de fin (T36). Les tests lisent ces numeros ICI. ---
DEF ECE_CARTON  EQU 0           ; wEcMode : le carton d'episode
DEF ECE_FIN     EQU 1           ; wEcMode : l'ecran de fin d'episode
DEF ECE_SORTIE   EQU 0          ; wEcPhase, dans cet ordre
DEF ECE_CHARGE   EQU 1
DEF ECE_ENTREE   EQU 2
DEF ECE_GARDER   EQU 3
DEF ECE_ATTENTE  EQU 4
DEF ECE_FERME    EQU 5
DEF ECE_RECHARGE EQU 6
DEF ECE_REENTREE EQU 7
DEF ECE_DELAI_GARDER EQU 20     ; images entre l'ecran entierement visible et la sauvegarde
DEF ECE_GARDE        EQU 16     ; images pendant lesquelles A est ignore une fois tout visible
DEF ECE_CLIGNOTE     EQU 24     ; images entre deux changements de l'invite
DEF ECE_TITRE_MAX    EQU 18     ; un titre de mission lu en banque 1 : 18 caracteres au plus (la largeur d'une ligne)
DEF ECE_TITRE_FIN_MAX EQU 16    ; T94 : sur l'ecran de FIN d'episode (eleve, Rouxy) le titre suit la coche : colonnes 3 a 18 = 16 lettres ; au-dela le
                                ; cadre (colonne 19) serait ecrase. Un titre de mission de l'eleve ou de Rouxy fait donc 16 caracteres AU PLUS (test_fin_eleve).
; les rangees (le cadre fait les rangees 0 et 17)
DEF ECE_R_ETOILE   EQU 2        ; carton : l'etoile (rangees 2 et 3)
DEF ECE_R_NUMERO   EQU 5        ; carton : « Episode N »
DEF ECE_R_TITRE    EQU 8        ; carton : le titre (8, 9)
DEF ECE_R_SAISON   EQU 12       ; carton : la saison
DEF ECE_R_ENTETE   EQU 1        ; fin : « Episode termine »
DEF ECE_R_FIN_TITRE EQU 3       ; fin : le titre (3, 4)
DEF ECE_R_MISSIONS EQU 6        ; fin : la premiere mission
DEF ECE_R_SUITE    EQU 14       ; fin : « A suivre »
DEF ECE_R_GARDEE   EQU 15       ; les deux : « Partie gardee. »
DEF ECE_R_INVITE   EQU 16
; les palettes de decor de ces ecrans (le jeu les refait toutes en revenant a l'exploration)
DEF ECE_PAL_OR     EQU 0        ; l'etoile du carton
DEF ECE_PAL_BRUN   EQU 3        ; « Episode N », « Episode termine », les appreciations
DEF ECE_PAL_GARDEE EQU 4        ; « Partie gardee. » : cachee, puis montree une fois la partie gardee
DEF ECE_PAL_INVITE EQU 6
DEF ECE_PAL_TEXTE  EQU 7        ; l'interface : cadre, titres
DEF ECE_ATTR_TEXTE EQU %00001000 | ECE_PAL_TEXTE    ; bit 3 : tuile de la banque video 1 (la police)
DEF ECE_ATTR_BRUN  EQU %00001000 | ECE_PAL_BRUN
DEF ECE_ATTR_OR    EQU %00001000 | ECE_PAL_OR

; NB_EPISODES et les EP_xxx (fabriques par tools/episodes.py). Aucun octet : ce fichier n'est que des DEF.
INCLUDE "episodes.inc"

SECTION "Episode_banque0", ROM0

EXPORT InitEpisode, EtatCarton, EtatFinEpisode, CmdEpisode, CmdCarton, CmdFinEpisode, CmdEpisodeSuivant, wEpSuivTrouve
EXPORT EpisodeMettreAJour, EpisodeEmpaqueter, EpisodeDepaqueter
EXPORT wEpisodeEnCours, wEpisodeEtape, wEpisodeAttendue, wEpisodesTermines
EXPORT wEcMode, wEcPhase, wEcNumero, EpisodeTitreMission, LancerEcranEpisode

; FinJeuControler (M1) : appelee par CmdFin a la fin de chaque script. Si l'eleve a fini assez de missions (FIN_POURCENT) et que la fin
;   n'a pas encore ete jouee, lance Script_FinDuJeu. Entree de 6 octets ; le corps est en banque BANQUE_EPISODES. Ne change aucun registre.
entree_lointaine FinJeuControler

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
    ld [wLettrePart], a         ; T81 : la lettre (scripts_lettre.asm) repart de sa premiere moitie
    ld [wFinGarde], a           ; T104 : aucun compte a rebours de la fin au demarrage (dialogue.asm)
    ld hl, wEpisodesTermines
    ld b, EPISODES_OCTETS
.vider
    ld [hli], a
    dec b
    jr nz, .vider
    jp RejouerInit              ; T37 : aucun rejeu en route (rejouer.asm)

; EtatCarton, EtatFinEpisode (T36)
;   Le carton d'episode et l'ecran de fin d'episode : DEUX etats, UNE seule routine (le mode, wEcMode, dit lequel).
;   Entree : aucune (appelee une fois par image tant que l'etat est actif, par EtatCourant). Le code est en banque
;            BANQUE_EPISODES (EcranTour). Sortie : retour avec ret ; modifie tout. A la fin, hEtat = ETAT_SCRIPT.
EtatCarton:
EtatFinEpisode:
    ldh a, [hBanque]
    push af
    ld a, BANQUE_EPISODES
    call ChangerBanque
    call EcranTour
    pop af
    jp ChangerBanque

; LancerEcranEpisode : lance le carton (A = ECE_CARTON) ou l'ecran de fin (A = ECE_FIN) de l'episode wEcNumero.
;   Entree : wEcNumero = le numero de l'episode a montrer. Sortie : hEtat = ETAT_CARTON ou ETAT_FIN_EPISODE ; modifie tout.
LancerEcranEpisode:
    ld [wEcMode], a
    call FermerBoite
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier                 ; les palettes d'origine, pour le fondu
    xor a                       ; ECE_SORTIE
    ld [wEcPhase], a
    ld [wTrNiveau], a
    ld [wEcAttente], a
    ldh [hImage], a             ; le heros se tient immobile
    ldh [hAnim], a
    ld a, [wEcMode]
    and a
    ld a, ETAT_CARTON
    jr z, .pose
    ld a, ETAT_FIN_EPISODE
.pose
    ldh [hEtat], a
    ret

; EpisodeTitreMission : le titre d'une mission, lu dans sa banque (MISSIONS_BANQUE ou BANQUE_MISSIONS_SUITE : la banque 10 ne peut pas le lire).
;   Entree : A = numero de mission. Sortie : wEcTitreMission = le titre (octets de la police, ECE_TITRE_MAX au plus,
;   fini par 0 ; une ligne seulement). Rend la banque visible d'avant. Modifie tout.
EpisodeTitreMission:
    call MissionTextes          ; T65 : HL = les textes de la mission, A = leur banque (MISSIONS_BANQUE ou la suite)
    ld b, a
    ldh a, [hBanque]
    push af
    ld a, b
    call ChangerBanque
    ld a, [hli]
    ld h, [hl]
    ld l, a                     ; MT_TITRE (0) : l'adresse du titre
    ld de, wEcTitreMission
    ld b, ECE_TITRE_MAX
.copie
    ld a, [hli]
    and a
    jr z, .fin
    cp TXT_LIGNE
    jr z, .fin                  ; une seule ligne
    ld [de], a
    inc de
    dec b
    jr nz, .copie
.fin
    xor a
    ld [de], a
    pop af
    jp ChangerBanque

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
;   Montre le carton de l'episode en cours (numero, titre, saison) et garde la partie. Hors episode : ne fait rien.
;   Entree : la banque du script est visible ; le curseur du script est juste apres l'octet de commande.
;   Sortie : retenue 0 = commande suivante (hors episode), retenue 1 = rendre la main (l'ecran se deroule) ; modifie tout.
CmdCarton:
    ld a, [wEpisodeEnCours]
    cp EPISODE_AUCUN
    jr z, .rien
    ld [wEcNumero], a
    ld a, ECE_CARTON
    call LancerEcranEpisode
    scf                         ; retenue 1 : rendre la main
    ret
.rien
    and a                       ; retenue 0
    ret

; CmdFinEpisode : commande de script `fin_episode`.
;   Termine l'episode en cours (sa marque dans wEpisodesTermines), s'il est vraiment fini, puis montre l'ecran de fin
;   d'episode et garde la partie. Si l'episode ne peut pas se terminer, ou s'il n'y en a pas : rien ne s'affiche.
;   Entree : la banque du script est visible.
;   Sortie : retenue 0 = commande suivante (rien montre), retenue 1 = rendre la main. Modifie tout.
CmdFinEpisode:
    ld a, [wEpisodeEnCours]
    cp EPISODE_AUCUN
    jr z, .rien                 ; pas d'episode : rien a terminer
    ld [wEcNumero], a           ; l'episode qu'on va fermer (apres, wEpisodeEnCours ne le dit plus)
    ld a, BANQUE_EPISODES
    ld hl, EpisodeFinir
    call AppelLointain
    ld a, [wEpisodeEnCours]
    cp EPISODE_AUCUN
    jr nz, .rien                ; refuse : une mission reste a faire
    ld a, ECE_FIN
    call LancerEcranEpisode
    scf                         ; retenue 1 : rendre la main
    ret
.rien
    and a                       ; retenue 0
    ret

; CmdEpisodeSuivant : commande de script `episode_suivant .etiquette` (dw adresse, T81).
;   Entre dans le premier episode de l'aventure du heros qui n'est PAS fini et qui a AU MOINS UNE mission (les episodes sans
;   mission, declares avec un titre seulement, ne comptent pas : sans ce filtre ils empecheraient la fin pour toujours).
;   Rien ne s'affiche. S'il n'y en a plus, le script saute a l'etiquette : c'est la fin du jeu, calculee.
;   Entree : la banque du script est visible ; le curseur est juste apres l'octet de commande.
;   Sortie : retenue 0 (suite, ou saut fait). Modifie tout. Elle lit son parametre : elle reste en banque 0 (regle 4 de CLAUDE.md).
CmdEpisodeSuivant:
    call ScriptOctet
    ld c, a
    call ScriptOctet
    ld b, a                     ; BC = l'etiquette de la fin
    push bc
    ld a, BANQUE_EPISODES
    ld hl, EpisodeSuivantEntrer
    call AppelLointain          ; (ne rend pas la retenue : la reponse est dans wEpSuivTrouve)
    pop bc
    ld a, [wEpSuivTrouve]
    and a
    ret nz                      ; on est entre dans l'episode suivant : commande suivante
    jp ScriptSauter             ; plus d'episode : la fin

; EpisodeMettreAJour : recalcule wEpisodeEtape et wEpisodeAttendue depuis wMissionEtapes.
;   Entree : aucune. Sortie : ret ; modifie tout. (Le corps est en banque BANQUE_EPISODES.)
EpisodeMettreAJour:
    ld a, BANQUE_EPISODES
    ld hl, EpisodeRecalculer
    jp AppelLointain            ; et on revient a l'appelant

; EpisodeEmpaqueter : ecrit l'episode dans un bloc de personnage de la sauvegarde.
;   Appelee par ChgEmpaqueter (T66, donc par SauverPartie), et par le carton et l'ecran de fin d'episode (T36) juste avant.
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

; EpisodeDepaqueter : relit l'episode depuis un bloc de personnage de la sauvegarde. Appelee par ChgApresLecture (T66).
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

EXPORT EpisodeEntrer, EpisodeRecalculer, EpisodeFinir, EpisodeAdresse, EpisodeSuivant, EpisodeSuivantEntrer
EXPORT FinJeuControler_corps

; FinJeuControler_corps (M1) : la fin du jeu a 70 %. Voir « LA FIN DU JEU A 70 % » en tete de fichier.
;   Entree : aucune (appelee a la fin de chaque script par CmdFin). Sortie : ret ; modifie tout (l'entree rend les registres d'avant).
;   Ne fait rien si ce n'est pas l'eleve, si la fin est deja gagnee (drapeau DR_ELEVE_AVENTURE_FINIE), ou s'il n'a aucune mission a faire.
;   Sinon, si faites x 100 >= FIN_POURCENT x total : lance Script_FinDuJeu (LancerScript : ETAT_SCRIPT, le script commence a la prochaine image).
FinJeuControler_corps:
    ld a, [wHerosJoue]
    cp HEROS_ELEVE
    ret nz                      ; seule l'aventure de l'eleve a une fin
    ld a, DR_ELEVE_AVENTURE_FINIE
    call TesterOctet
    ret nz                      ; deja gagnee : elle ne se joue qu'une fois
    ld a, BANQUE_CARNET
    ld hl, BarreCompter
    call AppelLointain          ; wBarreFaites et wBarreTotal : la meme definition de « faite » que la barre du carnet
    ld a, [wBarreTotal]
    and a
    ret z                       ; aucune mission : rien a gagner
    ld b, a
    ld de, FIN_POURCENT
    call .fois
    push hl                     ; FIN_POURCENT x total
    ld a, [wBarreFaites]
    ld b, a
    ld de, 100
    call .fois                  ; HL = faites x 100
    pop de
    ld a, h
    cp d
    ret c                       ; octet haut plus petit : pas encore
    jr nz, .gagnee
    ld a, l
    cp e
    ret c                       ; meme octet haut, octet bas plus petit : pas encore
.gagnee
    ld a, BANK(Script_FinDuJeu)
    ld hl, Script_FinDuJeu
    jp LancerScript             ; (rend la main a l'appelant) la fin se joue des l'image suivante

; .fois : HL = B x DE (B de 0 a 255). Modifie A, B, HL.
.fois
    ld hl, 0
    ld a, b
    and a
    ret z
.ajouter
    add hl, de
    dec b
    jr nz, .ajouter
    ret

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
    ; M1 : plus rien ici sur la fin du jeu. Avant, ce code baissait DR_ELEVE_AVENTURE_FINIE a chaque recalcul tant qu'un episode avec des
    ; missions restait a jouer : une fin gagnee se perdait des la mission suivante. Le drapeau n'est plus jamais baisse par le moteur.
EpisodeRecalculerMission:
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

; EpisodeSuivant (T81) : le premier episode de l'aventure du heros qui n'est pas fini et qui a au moins une mission.
;   C'est LA definition de « il reste un episode » : `episode_suivant`, « A suivre » (EcDessinerFin) et le drapeau de fin s'en servent.
;   Entree : aucune (lit wHerosJoue et wEpisodesTermines). Sortie : retenue 0 = trouve, C = son numero ; retenue 1 = aucun.
;   Modifie tout. Une entree vide (titre a zero) ou sans mission est sautee.
EpisodeSuivant:
    ld a, [wHerosJoue]
    rrca
    rrca
    rrca
    and %11100000               ; heros x 32 (EPISODE_RANGS_MAX) : le premier numero de son aventure
    ld [wEpSuivBase], a
    xor a
    ld [wEpSuivI], a
.rang
    ld a, [wEpSuivBase]
    ld hl, wEpSuivI
    add [hl]
    cp NB_EPISODES
    jr nc, .aucun               ; plus d'entree dans la table
    ld c, a
    call EpisodeAdresse
    ld a, [hl]                  ; EPI_NB_MISSIONS
    and a
    jr z, .suivant              ; pas de mission : il ne compte pas
    ld de, EPI_TITRE
    add hl, de
    ld a, [hli]
    or [hl]
    jr z, .suivant              ; entree vide
    ld a, [wEpSuivI]
    ld b, a
    srl a
    srl a
    srl a
    ld e, a
    ld d, 0
    ld hl, wEpisodesTermines
    add hl, de
    ld a, b
    and %00000111
    ld b, a
    ld a, [hl]
    inc b
.decaler
    rrca
    dec b
    jr nz, .decaler             ; la retenue = le bit de ce rang
    jr c, .suivant              ; deja fini
    ld a, [wEpSuivBase]
    ld hl, wEpSuivI
    add [hl]
    ld c, a
    and a                       ; retenue 0 : trouve
    ret
.suivant
    ld hl, wEpSuivI
    inc [hl]
    ld a, [hl]
    cp EPISODE_RANGS_MAX
    jr c, .rang
.aucun
    scf
    ret

; EpisodeSuivantEntrer : le corps de `episode_suivant` (T81). Appelee par AppelLointain depuis CmdEpisodeSuivant.
;   Sortie : wEpSuivTrouve = 1 si l'on est entre dans un episode, 0 sinon. Modifie tout.
EpisodeSuivantEntrer:
    xor a
    ld [wEpSuivTrouve], a
    call EpisodeSuivant
    ret c
    call EpisodeEntrer          ; C = le numero ; rien ne s'affiche
    ld a, 1
    ld [wEpSuivTrouve], a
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
    jp EpisodeRecalculer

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

; ============================================================
;  Le carton et l'ecran de fin d'episode (T36), en banque BANQUE_EPISODES. Modele : src/fin_mission.asm.
;  Appeles chaque image par EtatCarton / EtatFinEpisode (banque 0) : EcranTour.
; ============================================================

SECTION "Episode_ecrans", ROMX, BANK[BANQUE_EPISODES]

EcranTour:
    ld a, [wEcPhase]
    cp ECE_ATTENTE
    jp z, EcAttente
    ld a, [wEcAttente]
    and a
    jr z, .agir
    dec a
    ld [wEcAttente], a
    ret
.agir
    ld a, [wEcPhase]
    cp ECE_SORTIE
    jp z, EcFondreSortie
    cp ECE_CHARGE
    jp z, EcCharger
    cp ECE_ENTREE
    jp z, EcFondreEntree
    cp ECE_GARDER
    jp z, EcGarder
    cp ECE_FERME
    jp z, EcFondreSortie
    cp ECE_RECHARGE
    jp z, EcRecharger
    jp EcFondreEntree           ; ECE_REENTREE

; --- les fondus : comme transition.asm (wTrNiveau 0 = vraies couleurs, TR_NIVEAUX = blanc) ---

; Fondu vers le blanc ; a la fin, phase suivante (SORTIE -> CHARGE, FERME -> RECHARGE).
EcFondreSortie:
    ld a, [wTrNiveau]
    cp TR_NIVEAUX
    jr z, .fini
    inc a
    ld [wTrNiveau], a
    call FondrePalettes
    call DemanderPalettes
    ld a, TR_PAUSE
    ld [wEcAttente], a
    ret
.fini
    ld a, [wEcPhase]
    inc a
    ld [wEcPhase], a
    ret

; Fondu depuis le blanc ; a la fin : ENTREE -> GARDER ; REENTREE -> on rend la main au script.
EcFondreEntree:
    ld a, [wTrNiveau]
    and a
    jr z, .fini
    dec a
    ld [wTrNiveau], a
    call FondrePalettes
    call DemanderPalettes
    ld a, TR_PAUSE
    ld [wEcAttente], a
    ret
.fini
    ld a, [wEcPhase]
    cp ECE_REENTREE
    jr z, EcTerminer
    ld a, ECE_GARDER
    ld [wEcPhase], a
    ld a, ECE_DELAI_GARDER
    ld [wEcAttente], a
    ret

; Retour au script : il reprend a la commande qui suit `carton` ou `fin_episode`.
EcTerminer:
    ld a, ETAT_SCRIPT
    ldh [hEtat], a
    xor a                       ; SCA_RIEN
    ld [wScriptAttente], a
    ld a, SCRIPT_RIEN
    ld [wScriptParleur], a      ; la liste des presents a ete refaite : plus de parleur
    ret

; EcPoserPalette : A = numero de palette (0 a 7), HL = ses 4 couleurs (8 octets) -> wPalDecor. Modifie tout.
EcPoserPalette:
    add a
    add a
    add a
    ld e, a
    ld d, 0
    push hl
    ld hl, wPalDecor
    add hl, de
    ld d, h
    ld e, l
    pop hl
    ld bc, 8
    jp Copier

; ECE_GARDER : la partie est gardee (l'episode en cours et les episodes termines d'abord), puis « Partie gardee. »
; apparait et on attend A.
EcGarder:
    ld hl, wSauvePerso
    call EpisodeEmpaqueter
    call SauverPartie
    ld hl, EcPaletteInterface
    ld a, ECE_PAL_GARDEE
    call EcPoserPalette
    call DemanderPalettes
    ld a, ECE_ATTENTE
    ld [wEcPhase], a
    ld a, ECE_GARDE
    ld [wEcGarde], a
    ld a, ECE_CLIGNOTE
    ld [wEcClignote], a
    ld a, 1
    ld [wEcVisible], a
    xor a
    ld [wEcAttente], a
    ret

; ECE_ATTENTE : A ferme l'ecran (apres la garde) ; sinon l'invite clignote.
EcAttente:
    ld a, [wEcGarde]
    and a
    jr z, .touche
    dec a
    ld [wEcGarde], a
    jr .clignote
.touche
    ldh a, [hTouchesNouvelles]
    bit TOUCHE_A, a
    jr nz, EcFermer
.clignote
    ld a, [wEcClignote]
    dec a
    ld [wEcClignote], a
    ret nz
    ld a, ECE_CLIGNOTE
    ld [wEcClignote], a
    ld a, [wEcVisible]
    xor 1
    ld [wEcVisible], a
    ld hl, EcPaletteCachee
    jr z, .poser
    ld hl, EcPaletteInterface
.poser
    ld a, ECE_PAL_INVITE
    call EcPoserPalette
    jp DemanderPalettes

; Le joueur a vu l'ecran et appuie sur A : on ferme. A la FIN d'un episode (pas au carton), le coffre dore prend la main
; avant le fondu (T70) : la scene fait elle-meme le fondu, recharge l'exploration et rend la main au script (ETAT_SCRIPT),
; comme CoffreFinMission pour une mission. On ne repasse donc pas par FERME / RECHARGE / REENTREE.
EcFermer:
    ld a, [wEcMode]
    cp ECE_FIN
    jr nz, .sans_coffre
    xor a                       ; SCA_RIEN : le script ne tourne pas pendant la scene
    ld [wScriptAttente], a
    ld a, SCRIPT_RIEN
    ld [wScriptParleur], a
    ld a, ETAT_SCRIPT
    jp CoffreEpisode            ; (banque 0) hEtat = ETAT_COFFRE ; l'ecran de fin ne revient pas
.sans_coffre
    ld hl, EcPaletteInterface   ; l'invite redevient visible avant le fondu
    ld a, ECE_PAL_INVITE
    call EcPoserPalette
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    xor a
    ld [wTrNiveau], a
    ld [wEcAttente], a
    ld a, ECE_FERME
    ld [wEcPhase], a
    ret

; ============================================================
;  Dessiner (ecran ETEINT : ecritures directes permises)
; ============================================================

; ECE_CHARGE : on eteint, on dessine, on rallume tout blanc.
EcCharger:
    di
.attendre
    ldh a, [rLY]
    cp 144
    jr c, .attendre             ; on n'eteint l'ecran que pendant la fin d'image
    xor a
    ldh [rLCDC], a
    ldh [hFileLec], a           ; plus rien ne passe par la file ni les demandes de palettes
    ldh [hFileEcr], a
    ldh [hPalettes], a
    ld hl, EcPalettesDepart
    ld de, wPalDecor
    ld bc, 64
    call Copier
    call EcFond
    ld a, [wEcMode]
    and a
    call z, EcDessinerCarton
    ld a, [wEcMode]
    cp ECE_FIN
    call z, EcDessinerFin
    ; « Partie gardee. » (cachee jusqu'a la sauvegarde) et l'invite
    ld hl, EcTexteGardee
    ld c, ECE_R_GARDEE
    ld e, %00001000 | ECE_PAL_GARDEE
    call EcEcrireCentre
    ld hl, EcTexteInvite
    ld c, ECE_R_INVITE
    ld e, %00001000 | ECE_PAL_INVITE
    call EcEcrireCentre
    ld hl, wPalDecor            ; les couleurs d'arrivee du fondu...
    ld de, wPalSauve
    ld bc, 128
    call Copier
    ld a, TR_NIVEAUX
    ld [wTrNiveau], a
    call FondrePalettes         ; ... et on repart de tout blanc
    call EnvoyerPalettes
    xor a
    ldh [rIF], a
    ld a, %10010001             ; decor seul : les personnages ne s'affichent pas
    ldh [rLCDC], a
    ei
    ld a, ECE_ENTREE
    ld [wEcPhase], a
    ld a, TR_PAUSE
    ld [wEcAttente], a
    ret

; ECE_RECHARGE : on eteint, on remet l'ecran d'exploration, on rallume tout blanc.
EcRecharger:
    di
.attendre
    ldh a, [rLY]
    cp 144
    jr c, .attendre
    xor a
    ldh [rLCDC], a
    ldh [hFileLec], a
    ldh [hFileEcr], a
    ldh [hPalettes], a
    ld a, [wEcranNum]
    call ChargerEcran           ; (le meme ecran : la liste des presents est refaite d'apres les drapeaux)
    call AfficherEcranEteint
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    ld a, TR_NIVEAUX
    ld [wTrNiveau], a
    call FondrePalettes
    call EnvoyerPalettes
    call PreparerPersonnages    ; le heros et les habitants reviennent
    call hCopieOAM              ; ecran eteint : copie directe permise
    xor a
    ldh [rIF], a
    ld a, %10010011
    ldh [rLCDC], a
    ei
    ld a, ECE_REENTREE
    ld [wEcPhase], a
    ld a, TR_PAUSE
    ld [wEcAttente], a
    ret

; EcPoser : ecrit une case. B = colonne, C = rangee, D = tuile (banque video 1), E = attribut.
; Ecran eteint seulement. Rend BC, DE, HL intacts. Modifie AF.
EcPoser:
    push hl
    ld l, c
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl                  ; 32 x rangee
    ld a, l
    add b                       ; (les 5 bits bas de l sont a zero : pas de retenue)
    ld l, a
    ld a, h
    add HIGH(CARTE_FOND)
    ld h, a
    xor a
    ldh [rVBK], a
    ld [hl], d                  ; la tuile (banque 0 de la carte)
    inc a
    ldh [rVBK], a
    ld [hl], e                  ; l'attribut (banque 1 de la carte)
    xor a
    ldh [rVBK], a
    pop hl
    ret

; EcFond : les 360 cases : le cadre tout autour, des espaces dedans (palette de l'interface).
EcFond:
    ld c, 0
.rangee
    ld b, 0
.colonne
    call EcTuileCadre
    ld e, ECE_ATTR_TEXTE
    call EcPoser
    inc b
    ld a, b
    cp 20
    jr c, .colonne
    inc c
    ld a, c
    cp 18
    jr c, .rangee
    ret

; EcTuileCadre : B = colonne, C = rangee -> D = la tuile (coin, bord ou espace). Modifie AF, HL.
EcTuileCadre:
    ld hl, EcRangees
    ld a, c
    and a
    jr z, .modele               ; rangee 0 : le haut
    ld hl, EcRangees + 3
    cp 17
    jr nz, .modele
    ld hl, EcRangees + 6        ; rangee 17 : le bas
.modele
    ld a, b
    and a
    jr z, .tuile                ; colonne 0 : le bord gauche
    inc hl
    cp 19
    jr nz, .tuile
    inc hl                      ; colonne 19 : le bord droit
.tuile
    ld d, [hl]
    ret

EcRangees:
    db TUILE_CADRE_HG, TUILE_CADRE_H, TUILE_CADRE_HD
    db TUILE_CADRE_G,  TUILE_ESPACE,  TUILE_CADRE_D
    db TUILE_CADRE_BG, TUILE_CADRE_B, TUILE_CADRE_BD

; EcEcrireChaine : HL = texte (octets de la police) fini par 0 ou TXT_LIGNE, B = colonne, C = rangee, E = attribut.
; Rend HL derriere la fin et A = ce qui l'a fini (0 = fin du texte, TXT_LIGNE = une autre ligne suit). Modifie AF, B, D, HL.
EcEcrireChaine:
.lettre
    ld a, [hli]
    and a
    ret z
    cp TXT_LIGNE
    ret z
    ld d, a
    call EcPoser
    inc b
    jr .lettre

; EcEcrireCentre : comme EcEcrireChaine, mais la ligne est centree (la colonne B est calculee). Modifie AF, B, D, HL.
EcEcrireCentre:
    push hl
    ld b, 0
.compte
    ld a, [hli]
    and a
    jr z, .fini
    cp TXT_LIGNE
    jr z, .fini
    inc b
    jr .compte
.fini
    ld a, 20
    sub b
    srl a
    ld b, a
    pop hl
    jr EcEcrireChaine

; EcEntree : HL = l'entree de TableEpisodes de l'episode montre (wEcNumero). Modifie A, C, DE, HL.
EcEntree:
    ld a, [wEcNumero]
    ld c, a
    jp EpisodeAdresse

; EcTitre : HL = l'adresse du titre de l'episode montre. Modifie A, C, DE, HL.
EcTitre:
    call EcEntree
    ld de, EPI_TITRE
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ret

; EcTitreCentre : ecrit le titre (une ou deux lignes, centrees) a partir de la rangee C, avec l'attribut du texte.
EcTitreCentre:
    push bc                     ; (EcTitre se sert de C)
    call EcTitre
    pop bc
.ligne
    ld e, ECE_ATTR_TEXTE
    call EcEcrireCentre
    and a
    ret z                       ; la derniere ligne est ecrite
    inc c
    jr .ligne

; ------------------------------------------------------------
; Le carton : l'etoile, « Episode N », le titre, la saison.
; ------------------------------------------------------------
EcDessinerCarton:
    ld b, 9                     ; l'etoile doree, 2 x 2 cases, au milieu
    ld c, ECE_R_ETOILE
    ld e, ECE_ATTR_OR
    ld d, TUILE_ETOILE_HG
    call EcPoser
    inc b
    ld d, TUILE_ETOILE_HD
    call EcPoser
    dec b
    inc c
    ld d, TUILE_ETOILE_BG
    call EcPoser
    inc b
    ld d, TUILE_ETOILE_BD
    call EcPoser
    call EcNumeroEpisode        ; « Episode N » dans wEcTampon
    ld hl, wEcTampon
    ld c, ECE_R_NUMERO
    ld e, ECE_ATTR_BRUN
    call EcEcrireCentre
    ld c, ECE_R_TITRE
    call EcTitreCentre
    call EcEntree
    ld de, EPI_SAISON
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ld c, ECE_R_SAISON
    ld e, ECE_ATTR_TEXTE
    jp EcEcrireCentre

; EcNumeroEpisode : wEcTampon = « Episode N » (N = le rang dans l'aventure, 1 a EPISODE_RANGS_MAX), fini par 0.
EcNumeroEpisode:
    ld hl, EcTexteEpisode
    ld de, wEcTampon
.mot
    ld a, [hli]
    and a
    jr z, .chiffres
    ld [de], a
    inc de
    jr .mot
.chiffres
    ld a, [wEcNumero]
    and EPISODE_RANGS_MAX - 1
    inc a                       ; le rang : 1 a 32
    ld c, 0
.dizaines
    cp 10
    jr c, .unites
    sub 10
    inc c
    jr .dizaines
.unites
    ld b, a
    ld a, c
    and a
    jr z, .sansDizaine
    add CHARVAL("0")
    ld [de], a
    inc de
.sansDizaine
    ld a, b
    add CHARVAL("0")
    ld [de], a
    inc de
    xor a
    ld [de], a
    ret

; ------------------------------------------------------------
; L'ecran de fin : « Episode termine », le titre, les missions, « A suivre ».
; ------------------------------------------------------------
EcDessinerFin:
    ld hl, EcTexteFini
    ld c, ECE_R_ENTETE
    ld e, ECE_ATTR_BRUN
    call EcEcrireCentre
    ld c, ECE_R_FIN_TITRE
    call EcTitreCentre
    ld a, ECE_R_MISSIONS
    ld [wEcRangee], a
    xor a
    ld [wEcI], a
.mission
    call EcEntree
    ld a, [hl]                  ; EPI_NB_MISSIONS
    ld b, a
    ld a, [wEcI]
    cp b
    jr nc, .suite               ; toutes les missions de la liste sont ecrites
    ld e, a
    ld d, 0
    inc hl                      ; EPI_MISSIONS : la liste, dans l'ordre
    add hl, de
    ld a, [hl]
    ld [wEcMission], a
    call EpisodeTitreMission    ; (banque 0 : lit le titre en banque 1 et rend la banque 10)
    call EcLigneMission
    ld hl, wEcI
    inc [hl]
    jr .mission
.suite
    ; « A suivre » : s'il reste un episode a jouer, par LA MEME definition que la fin du jeu (T81, EpisodeSuivant :
    ; non fini ET avec au moins une mission). Un episode declare sans mission ne dit pas « A suivre ».
    call EpisodeSuivant
    ret c
    ld hl, EcTexteSuite
    ld c, ECE_R_SUITE
    ld e, ECE_ATTR_TEXTE
    jp EcEcrireCentre

; EcLigneMission : ecrit la mission wEcMission (son titre est dans wEcTitreMission) a la rangee wEcRangee, puis
; avance wEcRangee. Gendarme et educatrice : titre, puis appreciation en dessous (2 rangees). Eleve et Rouxy :
; AUCUNE appreciation, une coche et le titre (1 rangee). Modifie tout.
EcLigneMission:
    ld a, [wHerosJoue]
    cp HEROS_ELEVE
    jr z, .sansNote
    cp HEROS_ROUXY
    jr z, .sansNote
    ld a, [wEcRangee]
    ld c, a
    ld b, 1
    ld hl, wEcTitreMission
    ld e, ECE_ATTR_TEXTE
    call EcEcrireChaine
    ld a, [wEcMission]          ; son appreciation (0 = pas encore notee : rien)
    ld e, a
    ld d, 0
    ld hl, wMissionNiveaux
    add hl, de
    ld a, [hl]
    and a
    jr z, .avance
    dec a                       ; niveau 1 a 3 -> 0 a 2
    add a
    ld e, a
    ld hl, EcNiveaux
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a
    ld a, [wEcRangee]
    inc a
    ld c, a
    ld b, 2                     ; (decale d'une case : « Excellent travail » fait 17 lettres, de 2 a 18)
    ld e, ECE_ATTR_BRUN
    call EcEcrireChaine
.avance
    ld a, [wEcRangee]
    add 2
    ld [wEcRangee], a
    ret
.sansNote
    ld a, [wEcRangee]
    ld c, a
    ld b, 1
    ld d, CHARVAL("<COCHE>")
    ld e, ECE_ATTR_BRUN
    call EcPoser
    ld b, 3
    ld hl, wEcTitreMission
    ld e, ECE_ATTR_TEXTE
    call EcEcrireChaine
    ld hl, wEcRangee
    inc [hl]
    ret

EcTexteEpisode: db "Épisode ", 0
EcTexteFini:    db "Chose apprise !", 0
EcTexteSuite:   db "La suite arrive", 0
EcTexteGardee:  db "Partie gardée.", 0
EcTexteInvite:  db "<BOUTON_A> Continuer", 0
EcNiveaux:      dw EcTexteNiveau1, EcTexteNiveau2, EcTexteNiveau3
EcTexteNiveau1: db "Bien vu !", 0           ; PIVOT : plus de note, les trois niveaux disent la meme chose
EcTexteNiveau2: db "Bien vu !", 0
EcTexteNiveau3: db "Bien vu !", 0

; --- les palettes (4 couleurs de 2 octets : FM_RGB, defini dans fin_mission.asm) ---
EcPaletteInterface:         ; blanc, bleu clair, marine, noir : la palette 7 de l'interface (donnees/palettes.txt)
    FM_RGB 31, 31, 31
    FM_RGB 13, 22, 29
    FM_RGB 4, 6, 13
    FM_RGB 2, 2, 2
EcPaletteBrun:              ; comme l'interface, mais en brun dore (le brun du contour des etoiles)
    FM_RGB 31, 31, 31
    FM_RGB 13, 22, 29
    FM_RGB 17, 11, 2
    FM_RGB 2, 2, 2
EcPaletteOr:                ; l'etoile : fond blanc, reflet, or, contour brun
    FM_RGB 31, 31, 31
    FM_RGB 31, 30, 21
    FM_RGB 30, 24, 6
    FM_RGB 17, 11, 2
EcPaletteCachee:            ; invisible : tout est blanc
    FM_RGB 31, 31, 31
    FM_RGB 31, 31, 31
    FM_RGB 31, 31, 31
    FM_RGB 31, 31, 31

; les 8 palettes de depart : 0 l'etoile, 1 et 2 l'interface, 3 le brun, 4 « Partie gardee. » (cachee), 5 a 7 l'interface
EcPalettesDepart:
    FM_RGB 31, 31, 31
    FM_RGB 31, 30, 21
    FM_RGB 30, 24, 6
    FM_RGB 17, 11, 2
    REPT 2
        FM_RGB 31, 31, 31
        FM_RGB 13, 22, 29
        FM_RGB 4, 6, 13
        FM_RGB 2, 2, 2
    ENDR
    FM_RGB 31, 31, 31
    FM_RGB 13, 22, 29
    FM_RGB 17, 11, 2
    FM_RGB 2, 2, 2
    REPT 4
        FM_RGB 31, 31, 31
    ENDR
    REPT 3
        FM_RGB 31, 31, 31
        FM_RGB 13, 22, 29
        FM_RGB 4, 6, 13
        FM_RGB 2, 2, 2
    ENDR
EcPalettesDepartFin:
ASSERT EcPalettesDepartFin - EcPalettesDepart == 64

SECTION "Episode_variables", WRAM0

wEpisodeEnCours:    ds 1
wEpisodeEtape:      ds 1
wEpisodeAttendue:   ds 1
wEpisodesTermines:  ds EPISODES_OCTETS
; le carton et l'ecran de fin (T36)
wEcMode:            ds 1        ; ECE_CARTON ou ECE_FIN
wEcPhase:           ds 1        ; ECE_SORTIE ... ECE_REENTREE
wEcAttente:         ds 1        ; images a attendre avant la prochaine action
wEcNumero:          ds 1        ; le numero de l'episode montre
wEcGarde:           ds 1        ; images a attendre avant d'accepter A
wEcClignote:        ds 1        ; images avant le prochain changement de l'invite
wEcVisible:         ds 1        ; 1 = l'invite est visible
wEcRangee:          ds 1        ; ecran de fin : la rangee de la prochaine mission
wEcI:               ds 1        ; ecran de fin : la place dans la liste des missions
wEcMission:         ds 1        ; ecran de fin : le numero de la mission en cours d'ecriture
wEpSuivBase:        ds 1        ; T81 : EpisodeSuivant : le premier numero de l'aventure du heros
wEpSuivI:           ds 1        ; T81 : EpisodeSuivant : le rang examine (0 a 31)
wEpSuivTrouve:      ds 1        ; T81 : 1 = `episode_suivant` est entre dans un episode
wEcTampon:          ds 20       ; « Episode N »
wEcTitreMission:    ds ECE_TITRE_MAX + 1   ; le titre de la mission en cours d'ecriture

; T37 : rejouer une mission ou un episode fini (src/rejouer.asm : son CONTRAT, ses entrees, ses variables)
INCLUDE "rejouer.asm"

; TableEpisodes et les textes (titre, saison), en banque BANQUE_EPISODES : ce fichier ouvre sa propre section,
; il reste donc a la FIN (fabrique par tools/episodes.py depuis donnees/episodes/*.txt).
INCLUDE "episodes_donnees.inc"
