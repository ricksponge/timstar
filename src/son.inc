; ============================================================
;  Son : constantes du chantier S (ticket T56)
;  Aucun code ici : ce fichier ne produit aucun octet.
;  Il est inclus par src/son.asm, et PAR PERSONNE D'AUTRE (voir la regle 4 du skill chantier-parallele).
;  src/bruitages.asm s'en sert quand meme : main.asm l'inclut APRES son.asm, donc les constantes y sont connues.
; ============================================================

; --- les registres de la puce sonore ---
; rNR52 ($FF26) est deja dans materiel.inc : on ne le redefinit pas ici.
; Les 4 registres d'une voie se suivent : c'est ce qui permet au lecteur de bruitages d'ecrire
; les 4 d'un coup, sans savoir de quelle voie il s'agit.
;
; Voie 1 : onde carree avec glissement. RESERVEE A LA MUSIQUE (melodie, T57). T56 n'y touche jamais.
DEF rNR10 EQU $FF10   ; glissement de hauteur
DEF rNR11 EQU $FF11   ; timbre + longueur
DEF rNR12 EQU $FF12   ; enveloppe (volume de depart et descente)
DEF rNR13 EQU $FF13   ; hauteur, octet bas
DEF rNR14 EQU $FF14   ; hauteur, 3 bits hauts + declenchement (bit 7)
; Voie 2 : onde carree. LES BRUITAGES A NOTE (doc 06 partie 5). Prêtee a la musique entre deux bruitages.
DEF rNR21 EQU $FF16
DEF rNR22 EQU $FF17
DEF rNR23 EQU $FF18
DEF rNR24 EQU $FF19
; Voie 3 : onde programmable. RESERVEE A LA MUSIQUE (basse, T57). T56 n'y touche jamais.
DEF rNR30 EQU $FF1A
DEF rNR31 EQU $FF1B
DEF rNR32 EQU $FF1C
DEF rNR33 EQU $FF1D
DEF rNR34 EQU $FF1E
; Voie 4 : bruit. LES BRUITAGES DE BRUIT. Prêtee a la musique (percussions) entre deux bruitages.
DEF rNR41 EQU $FF20
DEF rNR42 EQU $FF21
DEF rNR43 EQU $FF22
DEF rNR44 EQU $FF23
; Reglages communs aux 4 voies
DEF rNR50 EQU $FF24   ; volume general, a gauche et a droite
DEF rNR51 EQU $FF25   ; quelle voie va a gauche, laquelle va a droite

; --- les reglages du demarrage (InitSon) ---
DEF SON_ALLUME EQU $80   ; rNR52, bit 7 : la puce est allumee. Puce eteinte, tous les autres registres sont ignores.
DEF SON_VOLUME EQU $77   ; rNR50 : volume 7 (le plus fort) a gauche et a droite
DEF SON_COTES  EQU $FF   ; rNR51 : les 4 voies sortent des deux cotes (au casque : au milieu)

; --- qui a droit a quelle voie (doc 06 partie 5) ---
DEF VOIE_MELODIE EQU 1   ; musique seule (T57)
DEF VOIE_NOTE    EQU 2   ; bruitages a note
DEF VOIE_BASSE   EQU 3   ; musique seule (T57)
DEF VOIE_BRUIT   EQU 4   ; bruitages de bruit
; Le bit de chaque voie dans rNR52 en LECTURE : 1 = la voie sonne encore.
DEF NR52_VOIE1 EQU $01   ; %00000001
DEF NR52_VOIE2 EQU $02   ; %00000010
DEF NR52_VOIE3 EQU $04   ; %00000100
DEF NR52_VOIE4 EQU $08   ; %00001000

; --- les timbres de l'onde carree (rNR21, bits 7 et 6) ---
DEF TIMBRE_FIN   EQU $40   ; %01000000 : 25 %, plus fin, plus discret
DEF TIMBRE_PLEIN EQU $80   ; %10000000 : 50 %, plus plein, plus clair

; --- les notes : la valeur a mettre dans la hauteur (2048 - 131072 / frequence) ---
; Mesure : la note rendue est a moins de 0,5 % de la note juste (calcul fait dans le compte rendu de T56).
DEF NOTE_DO5  EQU 1798
DEF NOTE_MI5  EQU 1849
DEF NOTE_SOL5 EQU 1881
DEF NOTE_LA5  EQU 1899
DEF NOTE_DO6  EQU 1923
DEF NOTE_MI6  EQU 1949
DEF NOTE_SOL6 EQU 1964
DEF NOTE_DO7  EQU 1985

; --- les bruitages : leur numero (le parametre de la commande de script `son N`) ---
; Les trois premiers, dans l'ordre de la doc 06 partie 7 marche 2, adaptes aux ecrans du jalon 2.
DEF BRUIT_VALIDER EQU 0   ; on valide une boite de dialogue (voie 2 : deux notes montantes)
DEF BRUIT_CARNET  EQU 1   ; on ouvre le carnet (voie 4 : froissement de page)
DEF BRUIT_COFFRE  EQU 2   ; on ouvre le coffre surprise (voie 2 : trois notes montantes, la recompense)
; Ticket BRUITAGES (25 novembre 2026) : onze bruitages doux de plus, branches aux bons moments (liste : docs/reprise.md, section son).
DEF BRUIT_PAS     EQU 3   ; un pas en marchant, tous les 16 pixels (voie 4 : un petit tap sourd)
DEF BRUIT_PORTE   EQU 4   ; on change d'ecran : porte ou bord (voie 4 : un souffle doux)
DEF BRUIT_OBJET   EQU 5   ; un objet est donne (voie 2 : un tintement et son echo)
DEF BRUIT_CURSEUR EQU 6   ; le curseur d'un choix bouge (voie 2 : un tout petit tic)
DEF BRUIT_MISSION EQU 7   ; mission reussie : l'ecran de fin de mission (voie 2 : cinq notes montantes, distinct du coffre)
DEF BRUIT_MJBON  EQU 8   ; mini-jeu : un coup reussi, un but, un sac complet (voie 2 : deux notes claires)
DEF BRUIT_MJRATE EQU 9   ; mini-jeu : un coup rate, un tir arrete (voie 2 : deux notes douces qui montent, comme une question)
DEF BRUIT_PAROLE  EQU 10  ; on parle a quelqu'un (voie 2 : un petit « pop »)
DEF BRUIT_SAUVE   EQU 11  ; « Partie gardee. » (voie 2 : deux notes qui se posent)
DEF BRUIT_FIN     EQU 12  ; l'ecran du tresor, la fin du jeu (voie 2 : arpege lumineux, 1,8 seconde)
DEF BRUIT_MUR     EQU 13  ; on tape dans un mur ou un personnage (voie 4 : un « toc » discret)
DEF BRUIT_NB      EQU 14  ; nombre de bruitages ecrits (un numero plus grand ne joue rien)
DEF BRUIT_AUCUN   EQU $FF ; wSonDemande : aucune demande en attente

; --- le format d'un bruitage (donnees : src/bruitages.asm, banque BANQUE_SON) ---
;   db voie                  ; VOIE_NOTE ou VOIE_BRUIT
;   puis des PAS, l'un apres l'autre :
;   db duree, r1, r2, r3, r4 ; duree en images (1 a 255), puis les 4 registres de la voie
;   db 0                     ; duree 0 = fin : le lecteur rend la voie
DEF SON_PAS_TAILLE EQU 5

; Les macros qui ecrivent un pas (elles verifient ce qu'on leur donne).
MACRO pas_note          ; pas_note duree, timbre, enveloppe, note
    ASSERT (\1) >= 1 && (\1) <= 255, "pas_note : duree de 1 a 255 images"
    ASSERT (\4) >= 0 && (\4) < 2048, "pas_note : la hauteur tient sur 11 bits (NOTE_xxx)"
    db \1, \2, \3, LOW(\4), $80 | HIGH(\4)   ; bit 7 de rNR24 : declenche la note
ENDM

MACRO pas_bruit         ; pas_bruit duree, enveloppe, grain
    ASSERT (\1) >= 1 && (\1) <= 255, "pas_bruit : duree de 1 a 255 images"
    db \1, 0, \2, \3, $80                    ; longueur inutilisee ; bit 7 de rNR44 : declenche le bruit
ENDM

MACRO fin_bruitage      ; fin_bruitage : derniere ligne d'un bruitage
    db 0
ENDM
