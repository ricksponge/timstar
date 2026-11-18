; ============================================================
;  Carnet, page 2 A moi (propre au personnage : indices, reperes, fiches, odeurs) (ticket T43)
;  Chantier K (carnet). Charpente posee par T39 (carnet.asm) ; le contenu est celui de T43.
;
;  CONTRAT DE LA PAGE
;    - Entree : CarnetPage2 par la charpente (CarnetComposer), apres CarnetFond et CarnetReperes. wHerosJoue dit qui lit.
;    - Sortie : ret ; modifie tout ; n'ecrit que dans wCarnetImage. Aucune touche prise (la page est une lecture).
;  QUATRE PAGES, UNE PAR PERSONNAGE (docs/v2/02, partie 8). Toutes sont conduites par des TABLES (en bas de ce fichier) :
;  une case de la page = une ligne de table = le drapeau qui l'allume. Quand une aventure aura ses vrais indices, ses
;  reperes, ses fiches ou ses odeurs, son ticket met le numero de SON drapeau dans la ligne (P12_PAS_ENCORE aujourd'hui) :
;  le code de la page ne change pas.
;    gendarme    « Indices » : une ligne par indice, repere (loupe + phrase) ou a trouver (case vide + « ????? »), et le
;                compte « Trouves : n/N ». PROVISOIRE (contenu des episodes ; T43 a fait la page) : la table ne contient que les 4 renseignements du « Doudou perdu »
;                (drapeaux du jalon 1) ; les 8 indices de l'enquete s'y ajoutent avec leur episode (tickets de contenu).
;    eleve       « Mes reperes » : trois reperes donnes des le debut (adulte, endroit calme, plan : pictogramme, mot, coche),
;                puis « Je sais : » et six cases, une par repere acquis (cochee) ou a venir (vide). Aucune note, aucun score,
;                jamais de chiffre, SAUF en bas (rangees 13 a 15, T90) : la barre « VERS LE TRESOR » et « n choses faites » (carnet/barre.asm : ce qui est
;                GAGNE, jamais ce qui manque ; decision de l'auteur). PROVISOIRE (contenu des episodes ; T43 a fait la page) : les six cases sont P12_PAS_ENCORE.
;    educatrice  « Fiches » : huit fiches (portrait), chacune avec trois cases de « chemin ». Que du positif, rien de prive.
;                PROVISOIRE (contenu des episodes ; T43 a fait la page) : les 24 cases sont P12_PAS_ENCORE (les fiches s'ouvrent avec les episodes).
;    Rouxy       AUCUN TEXTE : huit odeurs (une case vide tant que l'odeur est inconnue, son dessin ensuite), puis une barre
;                de huit os, un par cachette trouvee (les coffres, PLAGE_COFFRES : le gros plan des 64 viendra avec la carte),
;                puis la maison, toujours marquee. PROVISOIRE (contenu des episodes ; T43 a fait la page) : les huit odeurs sont P12_PAS_ENCORE.
;  Les routines communes (P12Tuile, P12Etat, P12Rangee, le titre) sont dans page1.asm ; les constantes dans pages12.inc.
; ============================================================

SECTION "CarnetPage2_banque0", ROM0

EXPORT CarnetPage2

; CarnetPage2 : la page « A moi ».
;   Entree : le tampon wCarnetImage vient d'etre rempli par CarnetFond et CarnetReperes ; wCarnetPage = CARNET_PAGE_AMOI.
;   Sortie : retour avec ret ; modifie tout ; ecrit seulement dans wCarnetImage (jamais en memoire video).
CarnetPage2:
    ld a, BANQUE_CARNET
    ld hl, P2Composer
    jp AppelLointain

; ============================================================
;  Le corps, en banque BANQUE_CARNET (21)
; ============================================================
SECTION "CarnetPage2_corps", ROMX, BANK[BANQUE_CARNET]

; Le titre du gendarme (lu par les tests de la charpente) ; les autres titres sont dans page1.asm (TableTitres).
TxtTitrePage2:   db " Indices ", 0

P2Composer:
    ld a, 1
    call P12Titre
    ld a, [wHerosJoue]
    cp HEROS_ELEVE
    jp z, P2Eleve
    cp HEROS_EDUCATRICE
    jp z, P2Educatrice
    cp HEROS_ROUXY
    jp z, P2Rouxy
    ; le gendarme (et tout numero inconnu) : les indices

; ------------------------------------------------------------
; Les INDICES du gendarme : une ligne toutes les 2 rangees des la rangee 3 (6 au plus) :
; loupe + phrase si l'indice est repere, case + « ????? » sinon ; rangee 15 : « Trouves : n/N ».
; ------------------------------------------------------------
P2Gendarme:
    xor a
    ld [wP12Trouves], a
    ld a, NB_INDICES
    ld [wP12Reste], a
    ld a, 3
    ld [wP12Rangee], a
    ld hl, TableIndices
.ligne
    ld a, [hli]                     ; le drapeau
    ld e, [hl]
    inc hl
    ld d, [hl]
    inc hl                          ; de = la phrase
    push hl                         ; la ligne d'apres
    push de
    call P12Etat
    pop de
    ld a, [wP12Rangee]
    ld c, a
    jr nc, .aTrouver
    ld hl, wP12Trouves
    inc [hl]
    push de
    ld b, 2
    ld a, PX_LOUPE
    call P12Tuile
    pop hl                          ; la phrase
    ld b, 4
    call CarnetTexte
    jr .suivante
.aTrouver
    ld b, 2
    ld a, PX_CASE
    call P12Tuile
    ld hl, P2TxtInconnu
    ld b, 4
    call CarnetTexte
.suivante
    ld a, [wP12Rangee]
    add 2
    ld [wP12Rangee], a
    pop hl
    ld a, [wP12Reste]
    dec a
    ld [wP12Reste], a
    jr nz, .ligne
    ; le compte « n/N »
    ld a, [wP12Trouves]
    add CHARVAL("0")
    ld [wP12Nombre], a
    ld a, CHARVAL("/")
    ld [wP12Nombre + 1], a
    ld a, NB_INDICES + CHARVAL("0")
    ld [wP12Nombre + 2], a
    xor a
    ld [wP12Nombre + 3], a
    CTEXTE P2TxtTrouves, 2, 15
    CTEXTE wP12Nombre, 12, 15
    ret

; ------------------------------------------------------------
; Les REPERES de l'eleve : trois reperes donnes des le debut (rangees 2, 4, 6 : pictogramme, mot, coche), puis rangee 9
; « Je sais : » et rangee 11 six cases (une colonne sur deux, de la colonne 3). Aucun chiffre.
; ------------------------------------------------------------
P2Eleve:
    call BarreVersTresor            ; T90 : la barre « VERS LE TRESOR » (rangees 13 a 15, carnet/barre.asm)
    PICT PX_ETOILE, 2, 2
    CTEXTE P2TxtRepAdulte, 4, 2
    PICT PX_CALME, 2, 4
    CTEXTE P2TxtRepCalme, 4, 4
    PICT PX_PLAN, 2, 6
    CTEXTE P2TxtRepPlan, 4, 6
    PICT SYMBOLE_COCHE, 18, 2
    PICT SYMBOLE_COCHE, 18, 4
    PICT SYMBOLE_COCHE, 18, 6
    CTEXTE P2TxtJeSais, 2, 9
    ld a, 2
    ld [wP12Pas], a
    xor a
    ld [wP12Trouves], a
    ld hl, TableRepaires
    ld a, NB_REPAIRES
    ld b, 3
    ld c, 11
    jp P12Rangee

; ------------------------------------------------------------
; Les FICHES de l'educatrice : huit fiches, quatre par rangee de fiches (colonnes 2, 6, 10, 14 ; rangees 3 et 9).
; Chacune : un portrait (colonne + 1) et, deux rangees dessous, trois cases de chemin (cochee = franchie).
; ------------------------------------------------------------
P2Educatrice:
    ld a, 1
    ld [wP12Pas], a
    xor a
    ld [wP12Fiche], a
    ld [wP12Trouves], a
    ld hl, TableFiches
.fiche
    push hl
    ld a, [wP12Fiche]
    and 3
    add a
    add a
    add 2
    ld b, a                         ; colonne de la fiche
    ld a, [wP12Fiche]
    cp 4
    ld c, 3
    jr c, .rangee
    ld c, 9
.rangee
    push bc
    inc b
    ld a, PX_PERSONNE
    call P12Tuile                   ; le portrait
    pop bc
    inc c
    inc c
    pop hl
    ld a, 3
    call P12Rangee                  ; les trois cases du chemin ; HL = la fiche d'apres
    ld a, [wP12Fiche]
    inc a
    ld [wP12Fiche], a
    cp NB_FICHES
    jr nz, .fiche
    ret

; ------------------------------------------------------------
; La page de ROUXY : aucun texte. Rangees 3 et 5 : huit odeurs (quatre par rangee, colonnes 4, 7, 10, 13 ; la truffe en tete de la rangee 3). Rangee 9 : un os
; puis huit cases (colonnes 4 a 18, une sur deux) : un os par cachette trouvee, jusqu'a huit. Rangee 12 : la maison et une case
; cochee (elle est toujours marquee).
; ------------------------------------------------------------
P2Rouxy:
    PICT PX_TRUFFE, 2, 3
    ld a, 3
    ld [wP12Pas], a
    ld hl, TableOdeurs
    ld a, 4
    ld b, 4
    ld c, 3
    call P12Rangee
    ld a, 4
    ld b, 4
    ld c, 5
    call P12Rangee
    ; les cachettes trouvees : les bits de PLAGE_COFFRES dans wDrapeaux
    ld hl, wDrapeaux + PLAGE_COFFRES_DEBUT / 8
    ld b, PLAGE_COFFRES_NB / 8
    ld c, 0
.octet
    ld a, [hli]
    ld d, 8
.bit
    srl a
    jr nc, .zero
    inc c
.zero
    dec d
    jr nz, .bit
    dec b
    jr nz, .octet
    ld a, c
    cp 9
    jr c, .borne
    ld a, 8                         ; la barre n'a que huit os
.borne
    ld [wP12Trouves], a
    PICT PX_OS, 2, 9
    ld a, 8
    ld [wP12Reste], a
    xor a
    ld [wP12Rang], a
    ld b, 4
    ld c, 9
.os
    ld a, [wP12Trouves]
    ld d, a
    ld a, [wP12Rang]
    cp d                            ; rang - trouvees : retenue = ce rang est parmi les trouvees
    ld a, PX_OS
    jr c, .poseOs
    ld a, PX_CASE
.poseOs
    call P12Tuile
    inc b
    inc b
    ld hl, wP12Rang
    inc [hl]
    ld hl, wP12Reste
    dec [hl]
    jr nz, .os
    PICT PX_MAISON, 2, 12
    PICT PX_CASE_COCHEE, 4, 12
    ret

; ------------------------------------------------------------
;  Les textes
; ------------------------------------------------------------
P2TxtInconnu:    db "?????", 0
P2TxtTrouves:    db "Trouvés :", 0
P2TxtRepAdulte:  db "Mon adulte", 0
P2TxtRepCalme:   db "Coin calme", 0
P2TxtRepPlan:    db "Mon plan", 0
P2TxtJeSais:     db "Je sais :", 0
P2TxtIndice1:    db "L'heure : 8 h", 0
P2TxtIndice2:    db "Trajet de Léa", 0
P2TxtIndice3:    db "Sans doudou", 0
P2TxtIndice4:    db "Sur le sentier", 0

; ------------------------------------------------------------
;  Les TABLES (voir pages12.inc pour le sens du drapeau)
; ------------------------------------------------------------

; Les indices du gendarme : le drapeau, l'adresse de la phrase (14 caracteres au plus, colonnes 4 a 18). 6 lignes au plus.
; PROVISOIRE (contenu des episodes ; T43 a fait la page) : les 4 renseignements du « Doudou perdu » (donnees/drapeaux.txt, T22). Les 8 indices de l'enquete s'y
; ajoutent avec leur episode.
TableIndices:
    db DR_DOUDOU_SOPHIE
    dw P2TxtIndice1
    db DR_DOUDOU_GIRARD
    dw P2TxtIndice2
    db DR_DOUDOU_NADIA
    dw P2TxtIndice3
    db DR_DOUDOU_AU_SOL
    dw P2TxtIndice4
TableIndicesFin:
DEF NB_INDICES EQU (TableIndicesFin - TableIndices) / 3
ASSERT NB_INDICES <= 6, "la page des indices n'a de place que pour 6 lignes (rangees 3 a 13)"

; Les reperes acquis de l'eleve : le drapeau, la tuile de la case acquise. Six cases : une page de six reperes (doc 20, 4.7).
; PROVISOIRE (contenu des episodes ; T43 a fait la page) : aucun repere n'est ecrit (les episodes de l'eleve les donneront).
TableRepaires:
    REPT 6
        db P12_PAS_ENCORE, PX_CASE_COCHEE
    ENDR
DEF NB_REPAIRES EQU 6

; Les fiches de l'educatrice : trois cases de chemin par jeune, huit jeunes (doc 22, 4.5). Rien de prive, que du positif.
; PROVISOIRE (contenu des episodes ; T43 a fait la page) : aucun chemin n'est parcouru (les episodes de l'educatrice ouvriront les fiches).
TableFiches:
    REPT 8 * 3
        db P12_PAS_ENCORE, PX_CASE_COCHEE
    ENDR
DEF NB_FICHES EQU 8

; Les odeurs de Rouxy : le drapeau, le dessin de la famille (volute = a manger, semelle = les gens, patte = les animaux,
; etoile = l'odeur inconnue). PROVISOIRE (contenu des episodes ; T43 a fait la page) : aucune odeur n'est ecrite (les episodes de Rouxy les donneront).
TableOdeurs:
    db P12_PAS_ENCORE, PX_VOLUTE
    db P12_PAS_ENCORE, PX_SEMELLE
    db P12_PAS_ENCORE, PX_PATTE
    db P12_PAS_ENCORE, PX_ETOILE
    db P12_PAS_ENCORE, PX_VOLUTE
    db P12_PAS_ENCORE, PX_SEMELLE
    db P12_PAS_ENCORE, PX_PATTE
    db P12_PAS_ENCORE, PX_ETOILE

INCLUDE "carnet/barre.asm"          ; T90 : la barre « VERS LE TRESOR » (page 2 de l'eleve), meme banque que la page
