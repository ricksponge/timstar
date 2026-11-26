; ============================================================
;  Mission « Karate » : le mini-jeu « Karate » (une barre qui va et vient, un coup quand elle est dans le vert).
;
;  Donnees : donnees/missions/karate.txt (M_KARATE, numero 33) ; textes : donnees/textes/karate.txt ; drapeaux : karate_bis, karate_pris,
;  karate_fini ; le mini-jeu : src/karate.asm (place MJ_KARATE de MiniJeuxTable).
;
;  OU : le hall du college (MOU-08), Karim. Son fichier d'ecran ne change pas : KarimAiguillage (donnees/scripts/perso_karim.asm) passe la main a
;  Script_KarateKarim (deux lignes : un `aiguiller`, un `proposer`). Cette mission ne connait aucune autre mission.
;  DEROULE
;    - Karim propose : « Veux-tu essayer un coup avec moi ? » Oui = la mission commence, Karim explique, le mini-jeu se lance (`minijeu_ouvre` :
;      il s'ouvre et se lance), puis Karim dit un mot et la mission finit.
;    - Plus tard = « Pas de souci » : rien n'est perdu ; la fois suivante il redemande, plus court (karate_bis).
;  ON NE PEUT NI PERDRE NI SE BLOQUER : le mini-jeu n'a ni chrono serre ni echec ; B en sort a tout moment, et Karim dit la meme chose qu'on ait
;  reussi cinq coups ou aucun. Les 4 points sont donnes en avancant (jamais retires) : niveau 3, aucun score vu.
;
;  OBJET (T100) : la fin donne « Ceinture de karate » (`donner_objet OBJET_EL_CEINTURE_KARATE`), une seule fois, quel que soit le score.
;
; AVENTURE: eleve
; ============================================================

INCLUDE "minijeux.inc"             ; MJ_KARATE (le fichier se garde lui-meme : minijeux.asm l'inclut aussi)

SECTION "ScriptsKarate", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_KarateKarim:
    si DR_KARATE_BIS, .redemande
    choix TEXTE_KARATE_KARIM_OFFRE
    selon .oui, .plusTard
.redemande
    choix TEXTE_KARATE_KARIM_REDEMANDE
    selon .oui, .plusTard
.oui
    mission M_KARATE                           ; etape 1, zero point
    poser DR_KARATE_PRIS
    dire TEXTE_KARATE_TIMO_OUI                 ; TEXTES-H : Timothee redit son choix
    dire TEXTE_KARATE_KARIM_DEBUT
    points 2
    etape 2
    minijeu_ouvre MJ_KARATE                    ; le script reprend ici quand l'enfant sort (B)
    points 2
    dire TEXTE_KARATE_KARIM_FIN
    dire TEXTE_KARATE_RETENIR                  ; TEXTES-H : « A retenir », dit par Timothee
    poser DR_KARATE_FINI
    donner_objet OBJET_EL_CEINTURE_KARATE   ; la ceinture (T100) : avant fin_mission, qui sauve la partie
    fin_mission
    fin
.plusTard
    poser DR_KARATE_BIS                        ; Karim redemandera plus court
    poser DR_KARATE_PLUS_TARD                  ; M2 : Karim propose une autre mission d'abord (perso_karim.asm)
    dire TEXTE_KARATE_TIMO_PLUS_TARD           ; TEXTES-H : Timothee redit son choix
    dire TEXTE_KARATE_KARIM_NON
    fin
