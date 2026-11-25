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
EXPORT Bruit_Pas, Bruit_Porte, Bruit_Objet, Bruit_Curseur, Bruit_Mission, Bruit_MjBon, Bruit_MjRate
EXPORT Bruit_Parole, Bruit_Sauve, Bruit_Fin, Bruit_Mur

; La table : un bruitage par numero BRUIT_xxx de son.inc, dans l'ordre.
TableBruitages:
    dw Bruit_Valider        ; BRUIT_VALIDER
    dw Bruit_Carnet         ; BRUIT_CARNET
    dw Bruit_Coffre         ; BRUIT_COFFRE
    dw Bruit_Pas            ; BRUIT_PAS
    dw Bruit_Porte          ; BRUIT_PORTE
    dw Bruit_Objet          ; BRUIT_OBJET
    dw Bruit_Curseur        ; BRUIT_CURSEUR
    dw Bruit_Mission        ; BRUIT_MISSION
    dw Bruit_MjBon          ; BRUIT_MJBON
    dw Bruit_MjRate         ; BRUIT_MJRATE
    dw Bruit_Parole         ; BRUIT_PAROLE
    dw Bruit_Sauve          ; BRUIT_SAUVE
    dw Bruit_Fin            ; BRUIT_FIN
    dw Bruit_Mur            ; BRUIT_MUR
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

; ============================================================
;  Ticket BRUITAGES (25 novembre 2026) : onze bruitages doux. Regles : chacun dure 1 seconde au plus (60 images), sauf BRUIT_FIN
;  (2 secondes au plus) ; une seule voie ; volume de depart au plus 10 sur 15 (le coffre et le « valider » sont a 8) ; rien d'aigu
;  au-dessus de NOTE_DO7 ; jamais de descente brutale ni de note grave « d'erreur ». Le rendu n'a PAS ete juge a l'oreille.
;  Enveloppe : volume (4 bits hauts), puis la descente ($x1 = vite, $x7 = lente). La duree d'un pas est en images (60 par seconde).
; ============================================================

; BRUIT_PAS : un pas. Un tap sourd et tres bas en volume (4 sur 15), grain a 7 bits, diviseur 4, decalage 6 : un tap d'environ 1 000 Hz (plus « sec » qu'un souffle).
; 3 images = 0,05 s. Joue une fois tous les 16 pixels de marche (src/joueur.asm), soit environ 4 fois par seconde en marchant.
Bruit_Pas:
    db VOIE_BRUIT
    pas_bruit 3, $41, $6C
    fin_bruitage

; BRUIT_PORTE : on change d'ecran. Un souffle en deux temps, le second plus bas et plus faible : « fouuu ». 10 images = 0,17 s.
Bruit_Porte:
    db VOIE_BRUIT
    pas_bruit 4, $63, $44   ; le souffle qui se leve
    pas_bruit 6, $42, $54   ; il retombe, plus grave
    fin_bruitage

; BRUIT_OBJET : un objet est donne. Un tintement tres haut (DO7), puis son echo deux fois plus faible : « ding... ding ».
; Fin et clair (timbre 25 %). 18 images = 0,3 s.
Bruit_Objet:
    db VOIE_NOTE
    pas_note  6, TIMBRE_FIN, $92, NOTE_DO7
    pas_note 12, TIMBRE_FIN, $52, NOTE_DO7
    fin_bruitage

; BRUIT_CURSEUR : le curseur d'un choix bouge. Un seul « tic » tres court sur MI6, volume 6. 2 images = 0,03 s.
Bruit_Curseur:
    db VOIE_NOTE
    pas_note  2, TIMBRE_FIN, $61, NOTE_MI6
    fin_bruitage

; BRUIT_MISSION : mission reussie. Cinq notes qui montent (SOL5, DO6, MI6, SOL6) puis un DO7 long qui s'eteint doucement.
; Plus long et plus haut que le coffre (qui n'a que trois notes DO6 MI6 SOL6) : on les distingue au nombre de notes.
; 6+6+6+6+26 = 50 images = 0,83 s.
Bruit_Mission:
    db VOIE_NOTE
    pas_note  6, TIMBRE_PLEIN, $82, NOTE_SOL5
    pas_note  6, TIMBRE_PLEIN, $82, NOTE_DO6
    pas_note  6, TIMBRE_PLEIN, $82, NOTE_MI6
    pas_note  6, TIMBRE_PLEIN, $82, NOTE_SOL6
    pas_note 26, TIMBRE_PLEIN, $85, NOTE_DO7
    fin_bruitage

; BRUIT_MJBON : un coup reussi, un but, un sac complet. Deux notes claires qui montent (SOL6 puis DO7), fines. 12 images = 0,2 s.
Bruit_MjBon:
    db VOIE_NOTE
    pas_note  4, TIMBRE_FIN, $92, NOTE_SOL6
    pas_note  8, TIMBRE_FIN, $92, NOTE_DO7
    fin_bruitage

; BRUIT_MJRATE : un coup rate, un tir arrete. JAMAIS punitif : deux notes douces, moyennes, qui MONTENT un peu (SOL5 puis LA5),
; comme une petite question « on essaie encore ? ». Volume 5. 14 images = 0,23 s.
Bruit_MjRate:
    db VOIE_NOTE
    pas_note  5, TIMBRE_PLEIN, $52, NOTE_SOL5
    pas_note  9, TIMBRE_PLEIN, $52, NOTE_LA5
    fin_bruitage

; BRUIT_PAROLE : on parle a quelqu'un. Un « pop » rond sur DO6 qui s'eteint tout de suite, volume 6. 5 images = 0,08 s.
Bruit_Parole:
    db VOIE_NOTE
    pas_note  5, TIMBRE_PLEIN, $61, NOTE_DO6
    fin_bruitage

; BRUIT_SAUVE : « Partie gardee. » Deux notes qui se posent : MI6 puis DO6 (elles descendent un peu : c'est « fini, c'est rangé »).
; Volume 7, la seconde s'eteint lentement. 17 images = 0,28 s.
Bruit_Sauve:
    db VOIE_NOTE
    pas_note  5, TIMBRE_FIN, $72, NOTE_MI6
    pas_note 12, TIMBRE_FIN, $73, NOTE_DO6
    fin_bruitage

; BRUIT_FIN : l'ecran du tresor, a la fin du jeu. Un arpege lumineux DO6 MI6 SOL6 DO7, un petit retour (SOL6 DO7), puis un DO7
; tenu qui s'eteint tres lentement. 28 + 12 + 70 = 110 images = 1,83 s. Volume 8 puis 10 : le plus plein des bruitages.
Bruit_Fin:
    db VOIE_NOTE
    pas_note  7, TIMBRE_PLEIN, $82, NOTE_DO6
    pas_note  7, TIMBRE_PLEIN, $82, NOTE_MI6
    pas_note  7, TIMBRE_PLEIN, $82, NOTE_SOL6
    pas_note  7, TIMBRE_PLEIN, $82, NOTE_DO7
    pas_note  6, TIMBRE_PLEIN, $82, NOTE_SOL6
    pas_note  6, TIMBRE_PLEIN, $82, NOTE_DO7
    pas_note 70, TIMBRE_PLEIN, $a7, NOTE_DO7
    fin_bruitage

; BRUIT_MUR : on tape dans un mur ou un personnage. Un « toc » sourd et court (grain a 7 bits, diviseur 6, decalage 7 : environ 350 Hz, plus grave que le pas ; volume 5). 3 images = 0,05 s.
; Joue une seule fois par appui sur la croix, jamais en continu si on garde la touche enfoncee (src/joueur.asm).
Bruit_Mur:
    db VOIE_BRUIT
    pas_bruit 3, $51, $7E
    fin_bruitage
