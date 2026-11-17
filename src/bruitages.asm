; ============================================================
;  Bruitages : les donnees (ticket T56) ; morceaux de musique (ticket T57)
;  Chantier S (son). Le lecteur est dans src/son.asm ; le format d'un pas est decrit dans src/son.inc.
;
;  Tout vit en banque BANQUE_SON : la fin d'image rend cette banque visible le temps de lire un pas
;  (voir SonImage), puis remet celle d'avant.
;
;  Un bruitage se lit comme une petite partition :
;      db  la voie             VOIE_NOTE (voie 2) ou VOIE_BRUIT (voie 4)
;      pas_note duree, timbre, enveloppe, note       (voie 2)
;      pas_bruit duree, enveloppe, grain             (voie 4)
;      fin_bruitage
;  duree : en images (60 par seconde). enveloppe : volume de depart (4 bits hauts) et vitesse de
;  descente (3 bits bas : 0 = ne descend pas, 1 = vite, 7 = lentement).
;
;  Nommer ses sections Bruitages_xxx : tools/budget.py les reconnait ainsi.
; ============================================================

SECTION "Bruitages_son", ROMX, BANK[BANQUE_SON]

EXPORT TableBruitages, Bruit_Valider, Bruit_Carnet, Bruit_Coffre

; La table : un bruitage par numero BRUIT_xxx de son.inc, dans l'ordre.
TableBruitages:
    dw Bruit_Valider        ; BRUIT_VALIDER
    dw Bruit_Carnet         ; BRUIT_CARNET
    dw Bruit_Coffre         ; BRUIT_COFFRE
ASSERT (@ - TableBruitages) / 2 == BRUIT_NB, "TableBruitages : il manque (ou il y a en trop) un bruitage"

; BRUIT_VALIDER : on valide une boite de dialogue.
; Deux notes montantes, rapides et fines (doc 06 partie 4, bruitage 2). 12 images = 0,2 seconde.
Bruit_Valider:
    db VOIE_NOTE
    pas_note  4, TIMBRE_FIN, $82, NOTE_DO6
    pas_note  8, TIMBRE_FIN, $82, NOTE_SOL6
    fin_bruitage

; BRUIT_CARNET : on ouvre le carnet.
; Un froissement de page : deux souffles courts, le second plus sourd (doc 06 partie 4, bruitage 6).
; 8 images = 0,13 seconde.
Bruit_Carnet:
    db VOIE_BRUIT
    pas_bruit 3, $72, $26   ; grain fin et clair : le papier qui se leve
    pas_bruit 5, $51, $37   ; grain plus gros et plus faible : la page qui retombe
    fin_bruitage

; BRUIT_COFFRE : on ouvre le coffre surprise, apres chaque mission reussie.
; Trois notes montantes, pleines et lumineuses : c'est le son « recompense » du jeu
; (doc 06 partie 4, bruitage 9). 24 images = 0,4 seconde.
Bruit_Coffre:
    db VOIE_NOTE
    pas_note  5, TIMBRE_PLEIN, $82, NOTE_DO6
    pas_note  5, TIMBRE_PLEIN, $82, NOTE_MI6
    pas_note 14, TIMBRE_PLEIN, $84, NOTE_SOL6   ; la derniere s'eteint plus lentement
    fin_bruitage
