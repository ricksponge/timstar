; ============================================================
;  Mission « La recreation » (paquet A du reservoir, A12, numero 30) : la cour est pleine, on choisit sa place.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/recreation.txt (M_LA_RECREATION, 30) ; textes : donnees/textes/recreation.txt ;
;  drapeaux : recre_... (propres a l'eleve) ; ecran : mou-07 (Karim qui surveille, Agathe, Malo, le banc).
;
;  DEROULE (une etape = une personne et un endroit) :
;    1. Karim, en recre (MOU-07) : il surveille la cour (toujours la, M2 : plus de presence=visite_lieux_fini). La mission commence :
;                                  « C'est la recre ! Va ou tu veux : Agathe, Malo, ou le banc. »
;    2. Agathe, Malo, le banc    : TROIS places, trois bonnes reponses. On choisit en allant vers l'un (A) : il accueille, et la mission
;                                  finit tout de suite. Le banc est une zone qu'on regarde avec A (depuis la case en dessous, face au banc).
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1), quelle que soit la place.
;
;  PARTAGE DES PERSONNAGES (T98) : Agathe et Malo ont chacun leur AIGUILLAGE (perso_agathe.asm, perso_malo.asm) : la recre n'est lue que
;  quand elle est en cours. Karim n'a ici que ce script (une copie de Karim, dans la cour, differente de celui du hall).
;  UNE SEULE MISSION A LA FOIS : Karim ne commence rien si une autre mission est en cours : il dit « Bonne recre ! ».
;  LISTE ECRITE A LA MAIN (une mission de plus = une ligne de plus ici).
;
;  OBJET (OBJETS2) : la fin donne la carte d'Agathe, quelle que soit la place choisie, une seule fois. Objet REUTILISE EN PLACE : la ligne
;  `ed_carte_lefevre` de donnees/collection/objets.txt (son numero ne change pas) s'affiche maintenant « Agathe » (l'id garde l'ancien nom).
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsRecreation", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  Karim, qui surveille la cour (MOU-07)
; ------------------------------------------------------------
Script_RecreKarim:
    si DR_RECRE_FINI, .bonne
    si DR_RECRE_PRIS, .rappel
    autres_missions Script_RecreKarimOrdinaire
    mission M_LA_RECREATION             ; la mission commence : etape 1, zero point
    dire TEXTE_RECRE_KARIM_DEBUT
    points 1                            ; on sait qu'on choisit sa place
    note 1
    note 2
    poser DR_RECRE_PRIS
    etape 2
    fin
.rappel
    dire TEXTE_RECRE_KARIM_RAPPEL
    fin
.bonne
    aller Script_RecreKarimOrdinaire

Script_RecreKarimOrdinaire:
    dire TEXTE_RECRE_KARIM_FINI
    fin

; ------------------------------------------------------------
;  Les trois places : Agathe, Malo (appeles par leur aiguillage, la recre est en cours), le banc (zone lue avec A)
; ------------------------------------------------------------
Script_RecreAgathe:
    dire TEXTE_RECRE_AGATHE
    aller Script_RecreFin

Script_RecreMalo:
    dire TEXTE_RECRE_MALO
    aller Script_RecreFin

Script_RecreBanc:
    sinon DR_RECRE_PRIS, .simple        ; avant la recre : seulement un banc
    si DR_RECRE_FINI, .simple
    dire TEXTE_RECRE_BANC
    aller Script_RecreFin
.simple
    dire TEXTE_RECRE_BANC_SIMPLE
    fin

; La place est choisie : trois points d'un coup, la mission finit
Script_RecreFin:
    dire TEXTE_RECRE_FIN                ; TEXTES-H : « A retenir », dit par Timothee
    note 3
    note 4
    points 3
    poser DR_RECRE_FINI
    donner_objet OBJET_ED_CARTE_LEFEVRE ; la carte d'Agathe (OBJETS2) : avant fin_mission, qui sauve la partie
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin
