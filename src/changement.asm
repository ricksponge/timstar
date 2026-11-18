; ============================================================
;  Changement de personnage : garder, recharger, point de retour (ticket T38)
;  Chantier D (changement). Il n'a pas d'etat a lui : il tourne dans l'etat du carnet.
;
;  CONTRAT
;    ChangerHeros (A = le personnage voulu, HEROS_...) : appelee par la page Personnages du carnet (carnet/page6.asm),
;    carnet OUVERT, en exploration, apres la confirmation « Jouer avec X ? Oui ».
;      - Refuse (retenue 1, RIEN n'est touche) : une mission est en cours, ou c'est deja le personnage joue, ou le
;        numero n'existe pas.
;      - Sinon : GARDE la partie du personnage joue (SauverPartie, qui range seule l'episode, la mission, ses tables, son rejeu), fait un
;        fondu vers le blanc, RECHARGE le bloc du personnage voulu (copie A, sinon copie B, sinon « jamais joue »),
;        pose le heros (HerosPoser, ecran eteint), relit ses tables, son episode, son rejeu, sa mission, ses coffres, charge SON ecran a SA
;        place (ou son POINT DE RETOUR, voir plus bas), fait le fondu inverse, ferme le carnet. Sortie : retenue 0,
;        hEtat = ETAT_EXPLORATION, hCarnet = 0. Dure environ 25 images, sans rendre la main (comme CarnetEnvoyer).
;    Ce qui est a TOUT LE MONDE n'est pas touche : wDrapeaux (les 256 drapeaux communs ; les 256 propres sont SVP_DRAPEAUX du bloc du personnage : ils changent avec lui, T29), la collection, les
;    jetons, la graine, les options, wSauveCommun. Ce qui est PROPRE vient du bloc du personnage : position, regard,
;    mission, points, notes, episode et episodes termines, etapes des missions, coffres.
;
;  LE POINT DE RETOUR (docs/v2/02 partie 3, docs/v2/04 partie 4). Un personnage qui n'a jamais joue, ou dont l'endroit
;  garde n'est plus accessible (l'ecran n'existe plus, la place est hors de l'ecran, ou la case est bloquee), repart de
;  son point de retour (TablePointsRetour : ecran, X, Y, regard). Il garde alors son episode et sa mission.
;  wChgRetour dit si le dernier changement est reparti du point de retour (1) ou de l'endroit garde (0).
;  PROVISOIRE (ticket des ecrans de depart : la chambre, le bureau, le panier) : les quatre points de retour sont devant la
;  brigade, comme le depart. T50 n'a pas pose les vrais ecrans : il montre les autres heros en ville.
;
;  ChgApresLecture : a appeler apres qu'un bloc de personnage a ete lu dans wSauvePerso (wSauveNum et wHerosJoue sont ceux
;    du personnage) : relit ce qui est a lui : les coffres, les deux tables des missions, l'episode, le rejeu en cours. Choix (T33)
;    l'appelle apres ChPreparerPartie ; ReprendreOuCommencer (sauvegarde.asm, T66) l'appelle a la reprise : sans elle, la partie
;    reprise a un episode, des tables et un compteur de coffres a zero, et la garder ECRASERAIT ceux de la cartouche.
;    Les tables viennent AVANT l'episode (EpisodeDepaqueter recalcule la mission attendue depuis elles).
;  ChgEmpaqueter : l'inverse. SauverPartie l'appelle (T66) : l'episode, les deux tables (80 octets : wMissionEtapes puis
;    wMissionNiveaux, 2 x MISSIONS_MAX = SVP_ETAPES + SVP_APPRECIATIONS) et le rejeu en cours. Pendant un rejeu, le champ
;    « position » du bloc garde l'endroit de RETOUR (wRejouerRetour) : c'est la que le joueur est remis a la reprise, rejeu en route.
; ============================================================

DEF CHG_PAS_IMAGES   EQU 2     ; images entre deux pas du fondu (comme TR_PAUSE + 1, transition.asm)
ASSERT SVP_ETAPES + 2 * MISSIONS_MAX <= SVP_EPISODES, "les deux tables de missions ne tiennent plus dans SVP_ETAPES + SVP_APPRECIATIONS"

SECTION "VariablesChangement", WRAM0
wChgCible:   ds 1       ; le personnage voulu (HEROS_...)
wChgRetour:  ds 1       ; 1 = le dernier changement est reparti du point de retour, 0 = de l'endroit garde
wChgRefus:   ds 1       ; 1 = ChgCorps a refuse (la banque ne rend pas la retenue : la reponse passe par ici)

SECTION "Changement_banque0", ROM0

EXPORT InitChangement, ChangerHeros, TablePointsRetour, ChgCorps, wChgCible, wChgRetour, wChgRefus

; InitChangement
;   Entree : aucune (une fois, au demarrage : ecran eteint, interruptions coupees, avant le premier ChargerEcran).
;   Sortie : retour avec ret ; modifie tout. Met a zero les variables du chantier.
InitChangement:
    xor a
    ld [wChgCible], a
    ld [wChgRetour], a
    ld [wChgRefus], a
    inc a
    ld [wP6Cur], a              ; le menu de la page Personnages s'ouvre sur « Garder » (ligne 1), pas sur « Changer »
    ret

; ------------------------------------------------------------
; ChangerHeros : voir le contrat en tete de fichier. Entree : A = le personnage voulu.
; Sortie : retenue 0 = fait, retenue 1 = refuse. Modifie tout. Le corps est en banque BANQUE_EPISODES (la banque 0 est
; pleine) : AppelLointain ne rend pas la retenue, la reponse passe par wChgRefus.
; ------------------------------------------------------------
ChangerHeros:
    ld [wChgCible], a
    ld a, BANQUE_EPISODES
    ld hl, ChgCorps
    call AppelLointain
    ld a, [wChgRefus]
    and a
    ret z                       ; retenue 0
    scf
    ret

; ------------------------------------------------------------
; ChgApresLecture et ChgEmpaqueter : voir l'en-tete. Les corps sont en banque BANQUE_EPISODES (la banque 0 est comptee) :
; entree_lointaine, meme nom, aucun registre change.
; ------------------------------------------------------------
entree_lointaine ChgApresLecture
entree_lointaine ChgEmpaqueter


SECTION "Changement_corps", ROMX, BANK[BANQUE_EPISODES]

; Les points de retour : par personnage (dans l'ordre HEROS_...), 4 octets : l'ecran, X, Y, le regard.
; PROVISOIRE (ecrans de depart, voir l'en-tete) : les quatre sont devant la brigade (DEPART_X, DEPART_Y, regard vers le bas).
DEF PR_TAILLE EQU 4
TablePointsRetour:
    ASSERT HEROS_GENDARME == 0 && HEROS_ELEVE == 1 && HEROS_EDUCATRICE == 2 && HEROS_ROUXY == 3
    db E_BOURG_01, DEPART_X, DEPART_Y, DIR_BAS     ; HEROS_GENDARME
    db E_BOURG_01, DEPART_X, DEPART_Y, DIR_BAS     ; HEROS_ELEVE
    db E_BOURG_01, DEPART_X, DEPART_Y, DIR_BAS     ; HEROS_EDUCATRICE
    db E_BOURG_01, DEPART_X, DEPART_Y, DIR_BAS     ; HEROS_ROUXY
    ASSERT @ - TablePointsRetour == HEROS_NB * PR_TAILLE

; ------------------------------------------------------------
; ChgApresLecture : voir l'en-tete. Entree : wSauvePerso, wSauveNum, wHerosJoue du meme personnage. Modifie tout.
; Un bloc « jamais joue » n'a ni episode, ni table, ni rejeu : EPISODE_AUCUN, des tables a zero et aucun episode termine
; (un bloc a zero voudrait dire « episode 0 »). Les coffres de ce personnage vont dans wCollCoffres / wCollRetard.
; ------------------------------------------------------------
ChgApresLecture_corps:
    call DepaqueterCollection   ; (sauvegarde.asm) range SVP_COFFRES chez wSauveNum ; relit aussi le commun, deja a jour
    ld hl, wSauvePerso + SVP_ETAPES
    ld de, wMissionEtapes
    ld bc, MISSIONS_MAX
    call Copier
    ld hl, wSauvePerso + SVP_ETAPES + MISSIONS_MAX
    ld de, wMissionNiveaux
    ld bc, MISSIONS_MAX
    call Copier                 ; (un bloc a zero donne des tables a zero)
    call RejouerInit            ; aucun rejeu, sauf si le bloc en garde un (rejouer.asm)
    ld a, [wSauvePerso + SVP_ETAT]
    ASSERT SVP_JAMAIS == 0
    and a
    jr z, .neuf
    call RejouerDepaqueter      ; (rejouer.asm) le rejeu en cours de ce personnage, s'il y en a un
    ld hl, wSauvePerso
    jp EpisodeDepaqueter
.neuf
    ld a, EPISODE_AUCUN
    ld [wEpisodeEnCours], a
    ld hl, wEpisodesTermines
    ld b, EPISODES_OCTETS
    call ViderBloc
    jp EpisodeMettreAJour

; ------------------------------------------------------------
; ChgEmpaqueter : le personnage joue range dans wSauvePerso ce qui n'est pas range ailleurs : son episode (episode.asm), les
; tables de ses missions, son rejeu en cours. Appelee par EmpaqueterPartie, APRES la position (le rejeu la remplace par le retour).
; Modifie tout.
; ------------------------------------------------------------
ChgEmpaqueter_corps:
    ld hl, wSauvePerso
    call EpisodeEmpaqueter
    ld hl, wMissionEtapes
    ld de, wSauvePerso + SVP_ETAPES
    ld bc, MISSIONS_MAX
    call Copier
    ld hl, wMissionNiveaux
    ld de, wSauvePerso + SVP_ETAPES + MISSIONS_MAX
    ld bc, MISSIONS_MAX
    call Copier
    jp RejouerEmpaqueter        ; (rejouer.asm) et on revient

; ------------------------------------------------------------
; ChgImages : attend B images (la boucle ne tourne pas : la fin d'image fait seule son travail). Modifie AF, B.
; ------------------------------------------------------------
ChgImages:
.image
    halt
    nop
    ldh a, [hVBlank]
    and a
    jr z, .image
    xor a
    ldh [hVBlank], a
    dec b
    jr nz, .image
    ret

; ChgPasFondu : un pas du fondu au niveau wTrNiveau, puis l'attente. Modifie tout.
ChgPasFondu:
    call FondrePalettes
    call DemanderPalettes
    ld b, CHG_PAS_IMAGES
    jp ChgImages

; ------------------------------------------------------------
; ChgCorps : le corps de ChangerHeros. Entree : wChgCible. Sortie : wChgRefus (0 = fait, 1 = refuse). Modifie tout.
; ------------------------------------------------------------
ChgCorps:
    ld a, 1
    ld [wChgRefus], a           ; refuse tant qu'on n'est pas alle au bout
    ld a, [wChgCible]
    cp HEROS_NB
    jp nc, .refus
    ld b, a
    ld a, [wHerosJoue]
    cp b
    jp z, .refus                ; c'est deja lui
    ld a, [wMissionEnCours]
    cp MISSION_AUCUNE
    jp nz, .refus               ; pas pendant une mission
    ; ---- 1. garder le personnage joue (SauverPartie range l'episode, les tables et le rejeu) ----
    call SauverPartie
    ; ---- 2. fondu vers le blanc (le carnet est a l'ecran) ----
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    xor a
    ld [wTrNiveau], a
.sortie
    ld a, [wTrNiveau]
    inc a
    ld [wTrNiveau], a
    call ChgPasFondu
    ld a, [wTrNiveau]
    cp TR_NIVEAUX
    jr nz, .sortie
    ; ---- 3. ecran eteint : le personnage voulu, son bloc, son ecran ----
    di
.finDImage
    ldh a, [rLY]
    cp 144
    jr c, .finDImage
    xor a
    ldh [rLCDC], a
    ldh [hFileLec], a
    ldh [hFileEcr], a
    ldh [hPalettes], a
    ldh [hCarnet], a            ; le carnet est ferme : la fenetre ne se rallumera pas
    ld a, [wChgCible]
    call ChgLireBloc            ; wSauveNum, wSauvePerso : son bloc
    ld a, [wChgCible]
    call HerosPoser             ; wHerosJoue ET ses dessins (ecran eteint : copie directe), avant ChargerEcran
    call ChgApresLecture        ; ses coffres, les etapes de ses missions, son episode, son rejeu
    call DepaqueterMission      ; sa mission en cours, ses points, ses notes
    call ChgChoisirLieu         ; A = l'ecran ; hJoueurX, hJoueurY, hDirection
    call ChargerEcran
    ld a, [wChgRetour]
    and a
    jr nz, .charge
    ; l'endroit garde existe : la place est-elle libre dans CET ecran ? (wCollision vient d'etre chargee)
    ldh a, [hJoueurX]
    ld b, a
    ldh a, [hJoueurY]
    ld c, a
    call EstLibre
    jr z, .charge
    ld a, 1
    ld [wChgRetour], a          ; la place est bloquee : le point de retour
    call ChgPoserRetour         ; A = son ecran
    call ChargerEcran
.charge
    call SauverPartie           ; le nouveau personnage devient le dernier joue (SVC_DERNIER) : on le retrouve apres extinction
    call AfficherEcranEteint
    ld hl, wPalDecor
    ld de, wPalSauve
    ld bc, 128
    call Copier
    ld a, TR_NIVEAUX
    ld [wTrNiveau], a
    call FondrePalettes
    call EnvoyerPalettes        ; tout blanc
    xor a
    ldh [hImage], a             ; pose immobile, comme au demarrage
    ldh [hAnim], a
    ldh [rSCX], a
    ldh [rSCY], a
    call PreparerPersonnages
    call hCopieOAM              ; ecran eteint : copie directe permise
    xor a
    ldh [rIF], a
    ld a, %10010011             ; decor et personnages
    ldh [rLCDC], a
    ei
    ; ---- 4. fondu inverse ----
.entree
    ld a, [wTrNiveau]
    dec a
    ld [wTrNiveau], a
    call ChgPasFondu
    ld a, [wTrNiveau]
    and a
    jr nz, .entree
    ASSERT ETAT_EXPLORATION == 0
    xor a
    ldh [hEtat], a              ; l'exploration reprend
    ldh [hTouches], a
    ldh [hTouchesNouvelles], a
    xor a
    ld [wChgRefus], a           ; fait
.refus
    ret

; ------------------------------------------------------------
; ChgLireBloc : A = le personnage -> son bloc dans wSauvePerso (wSauveNum = A), pris dans la copie A si elle est bonne,
; sinon dans la copie B, sinon a zero (« jamais joue »). Ne touche pas au bloc commun. Modifie tout.
; ------------------------------------------------------------
ChgLireBloc:
    ld [wSauveNum], a
    ld hl, SAUVE_COPIE_A
    call LirePerso
    call ChgBlocBon
    ret nc
    ld hl, SAUVE_COPIE_B
    call LirePerso
    call ChgBlocBon
    ret nc
    ld hl, wSauvePerso
    ld b, SVP_TAILLE
    jp ViderBloc

; ChgBlocBon : le bloc de wSauvePerso est-il lisible ? Retenue 0 = oui. Seulement l'etat et la somme : l'endroit garde
; est juge plus tard (ChgChoisirLieu), il ne doit pas faire perdre l'episode. Modifie tout.
ChgBlocBon:
    ld a, [wSauvePerso + SVP_ETAT]
    cp SVP_FINI + 1
    jr nc, .mauvais
    ld hl, wSauvePerso
    ld b, SVP_SOMME
    call SommeBloc
    ld a, [wSauvePerso + SVP_SOMME]
    cp e
    jr nz, .mauvais
    ld a, [wSauvePerso + SVP_SOMME + 1]
    cp d
    jr nz, .mauvais
    and a
    ret
.mauvais
    scf
    ret

; ------------------------------------------------------------
; ChgChoisirLieu : ou le personnage repart. Sortie : A = l'ecran ; hJoueurX, hJoueurY, hDirection posees ;
; wChgRetour = 1 si c'est le point de retour. Jamais joue, ou ecran inconnu, ou place hors de l'ecran, ou regard
; impossible : le point de retour. (La case libre est controlee par l'appelant, une fois l'ecran charge.) Modifie tout.
; ------------------------------------------------------------
ChgChoisirLieu:
    xor a
    ld [wChgRetour], a
    ld a, [wSauvePerso + SVP_ETAT]
    and a
    jr z, .retour               ; SVP_JAMAIS
    ld a, [wSauvePerso + SVP_ECRAN]
    call EcranExiste
    jr nc, .retour
    ld a, [wSauvePerso + SVP_X]
    cp X_MAX + 1
    jr nc, .retour
    ld a, [wSauvePerso + SVP_Y]
    cp Y_MAX + 1
    jr nc, .retour
    ld a, [wSauvePerso + SVP_REGARD]
    cp DIR_DROITE + 1
    jr nc, .retour
    ld a, [wSauvePerso + SVP_X]
    ldh [hJoueurX], a
    ld a, [wSauvePerso + SVP_Y]
    ldh [hJoueurY], a
    ld a, [wSauvePerso + SVP_REGARD]
    ldh [hDirection], a
    ld a, [wSauvePerso + SVP_ECRAN]
    ret
.retour
    ld a, 1
    ld [wChgRetour], a
    ; tombe sur ChgPoserRetour

; ChgPoserRetour : pose la position et le regard du point de retour du personnage wHerosJoue. Sortie : A = son ecran.
; Modifie tout.
ChgPoserRetour:
    ld a, [wHerosJoue]
    cp HEROS_NB
    jr c, .bon
    xor a
.bon
    add a
    add a                       ; PR_TAILLE = 4
    ASSERT PR_TAILLE == 4
    ld e, a
    ld d, 0
    ld hl, TablePointsRetour
    add hl, de
    ld a, [hli]
    ld c, a                     ; l'ecran
    ld a, [hli]
    ldh [hJoueurX], a
    ld a, [hli]
    ldh [hJoueurY], a
    ld a, [hl]
    ldh [hDirection], a
    ld a, c
    ret
