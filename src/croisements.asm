; ============================================================
;  Croisements : les trois autres heros dans la commune (ticket T50)
;  Chantier F (croisements).
;
;  CONTRAT
;  - Quand on joue l'un des quatre heros, on peut croiser les trois autres en ville. Un autre heros est un PERSONNAGE
;    DE DECOR ordinaire (P_CROISE_xxx : donnees/persos/croise_*.txt) ; il n'est pas dans le fichier d'ecran : la table
;    de presence (croisements_table.inc) dit qui est ou, selon le heros joue et le moment de la journee.
;  - `CroisementsPoser` est appelee par `PoserPersonnages` (ecran.asm), une fois la liste des habitants faite et avant
;    le premier dessin. Entree : wEcranNum, wHerosJoue, le moment (CroisementsMoment). Sortie : l'autre heros, s'il y
;    en a un, est ajoute a wPresents, ses 4 cases sont bloquees, et il est dessine avec les autres. Modifie : tout.
;  - Ses TUILES : `ChargerJeuPersos` (jeux_persos.asm) les charge avec l'ecran, a JEUX_TUILE, comme un habitant. Un
;    ecran n'a qu'un jeu de tuiles : si l'ecran a deja un habitant d'un jeu (place, brigade, ecole), personne n'est
;    croise la (CroisementsPoser ne pose rien). Le heros JOUE, lui, n'est jamais touche : HEROS_TUILE, heros.asm.
;  - Ce qui est FIXE, qu'on ait deja lance l'autre aventure ou non : l'apparence (un dessin par heros, aucune
;    sauvegarde n'est lue) et le nom (Maximilien, Emilie, Timothee, Rouxy : les prenoms ne se saisissent pas).
;  - Changer de MOMENT : ecrire le nouveau moment (T52 : `CroisementsMoment`), puis recharger l'ecran
;    (ChargerEcran puis, ecran eteint, AfficherEcranEteint : les tuiles du nouvel arrivant). Sur un ecran allume, RIEN
;    ne bouge tant qu'on ne recharge pas.
;  - Le gendarme n'est croise qu'en civil (croise_gendarme.png) : il n'a pas de dessin en uniforme pour ce role.
;  - Il n'y a PAS de script : on ne peut pas encore leur parler (les scenes de croisement sont dans les episodes).
;
;  Ses variables : une SECTION a lui, a la fin de ce fichier. Sa table : croisements_table.inc. Sa banque :
;  BANQUE_CROISEMENTS (24) pour le corps et la table ; en banque 0 il ne reste que les deux entrees (InitCroisements,
;  CroisementsPoser, qui saute en banque 24 par AppelLointain : la banque 0 est comptee au plus juste).
; ============================================================

; les trois moments de la journee de la table. PROVISOIRE T52 : c'est T52 qui tient le vrai moment (SC_MOMENT, octet
; de sauvegarde SVP_SAISON). Ses valeurs doivent rester celles-ci : matin 0, jour 1, soir 2 (docs/v2/02, partie 4).
DEF CRO_MATIN EQU 0
DEF CRO_JOUR  EQU 1
DEF CRO_SOIR  EQU 2
DEF CRO_MOMENTS EQU 3

; une ligne de la table : ecran, joueur, moment, puis l'entree au FORMAT D'UN PERSONNAGE DE FICHIER D'ECRAN
; (PERSO_TAILLE octets : code, colonne, ligne, regard, attitude, drapeau, script dw), que PoserPersonnages lit telle quelle.
DEF CROISE_TAILLE EQU 3 + PERSO_TAILLE

MACRO croise            ; croise ECRAN, JOUEUR, MOMENT, AUTRE, COLONNE, LIGNE, REGARD
    ASSERT (\2) != HEROS_GENDARME || (\4) != P_CROISE_GENDARME, "le gendarme ne se croise pas lui-meme"
    ASSERT (\2) != HEROS_ELEVE || (\4) != P_CROISE_ELEVE, "l'eleve ne se croise pas lui-meme"
    ASSERT (\2) != HEROS_EDUCATRICE || (\4) != P_CROISE_EDUCATRICE, "l'educatrice ne se croise pas elle-meme"
    ASSERT (\2) != HEROS_ROUXY || (\4) != P_CROISE_ROUXY, "Rouxy ne se croise pas lui-meme"
    db \1, \2, \3
    db \4, \5, \6, \7, ATT_IMMOBILE, DR_TOUJOURS
    dw 0
ENDM

SECTION "Croisements_banque0", ROM0

EXPORT InitCroisements, CroisementsPoser, CroisementsCorps, CroisementsMoment, TableCroisements, TableCroisePerso
EXPORT wCroisementsMoment, wCroisementsJeu

; InitCroisements
;   Entree : aucune (une fois, au demarrage : ecran eteint, interruptions coupees, avant le premier ChargerEcran).
;   Sortie : retour avec ret ; modifie tout. Met a zero les variables du chantier : le matin.
InitCroisements:
    xor a
    ld [wCroisementsMoment], a
    ret

; CroisementsPoser : appelee par PoserPersonnages (ecran.asm). Saute au corps, en banque BANQUE_CROISEMENTS.
CroisementsPoser:
    ld a, BANQUE_CROISEMENTS
    ld hl, CroisementsCorps
    jp AppelLointain

SECTION "Croisements_corps", ROMX, BANK[BANQUE_CROISEMENTS]

; CroisementsMoment : le moment de la journee, pour la table.
;   PROVISOIRE T52 : T52 remplace le corps de cette routine par la lecture du vrai moment (celui du script `moment N`
;   et de la sauvegarde). Aujourd'hui : la variable wCroisementsMoment, que personne n'ecrit encore (= le matin).
;   Sortie : A = CRO_MATIN, CRO_JOUR ou CRO_SOIR. Ne modifie que A.
CroisementsMoment:
    ld a, [wCroisementsMoment]
    ret

; CroisementsPoser : ajoute l'autre heros de cet ecran, s'il y en a un (voir le CONTRAT en tete de fichier).
;   Une ligne de la table convient si son ecran est wEcranNum, son joueur wHerosJoue et son moment le moment courant.
;   Appelee par PoserPersonnages (via CroisementsPoser et AppelLointain) : elle lui rend la main (`jp`) apres avoir pose
;   le personnage de la table. La table est lue ici, banque 24 visible : PoserPersonnages.traiter ne change pas de banque.
CroisementsCorps:
    xor a
    ld [wCroisementsJeu], a     ; personne pour l'instant
    call JeuDeLEcran
    and a
    ret nz                      ; l'ecran a deja un jeu de tuiles a lui : on n'y croise personne
    call CroisementsMoment
    ld d, a                     ; d = le moment
    ld a, [wHerosJoue]
    ld c, a                     ; c = le heros joue
    ld a, [wEcranNum]
    ld b, a                     ; b = l'ecran
    ld hl, TableCroisements
.ligne
    ld a, [hl]
    cp FIN
    ret z                       ; fin de la table : personne
    cp b
    jr nz, .autre
    push hl
    inc hl
    ld a, [hli]                 ; le joueur
    cp c
    jr nz, .pasCelleCi
    ld a, [hli]                 ; le moment
    cp d
    jr nz, .pasCelleCi
    pop af                      ; (la pile est rendue ; hl = l'entree au format d'un personnage de fichier)
    push hl
    ld a, [hl]                  ; son code (P_...)
    ld e, a
    ld d, 0
    ld hl, TablePersoJeu
    add hl, de
    ld a, [hl]
    ld [wCroisementsJeu], a     ; son jeu de tuiles : ChargerJeuPersos le lit
    pop hl
    jp PoserPersonnages.traiter ; lit l'entree dans la banque 0, la pose, et rend la main a PoserPersonnages
.pasCelleCi
    pop hl
.autre
    ld a, CROISE_TAILLE
    add l
    ld l, a
    jr nc, .ligne
    inc h
    jr .ligne

; TableCroisePerso : pour chaque HEROS_ (heros.asm), le personnage de decor qui le montre quand on le croise. Pour les
; outils et les futurs scripts ; l'ordre est celui des constantes HEROS_.
TableCroisePerso:
    db P_CROISE_GENDARME, P_CROISE_ELEVE, P_CROISE_EDUCATRICE, P_CROISE_ROUXY
ASSERT HEROS_GENDARME == 0 && HEROS_ELEVE == 1 && HEROS_EDUCATRICE == 2 && HEROS_ROUXY == 3
ASSERT @ - TableCroisePerso == HEROS_NB

; la table de presence : lignes `croise`, terminee par FIN
TableCroisements:
INCLUDE "croisements_table.inc"
    db FIN

SECTION "Croisements_variables", WRAM0
wCroisementsJeu:    ds 1        ; le jeu de tuiles de l'autre heros croise sur l'ecran courant (0 = personne)
wCroisementsMoment: ds 1        ; PROVISOIRE T52 : le moment de la journee (CRO_...) ; 0 = le matin
