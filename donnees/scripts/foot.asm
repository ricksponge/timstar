; ============================================================
;  Mission « Tir au but » : le mini-jeu « Foot : tir au but » (un but, un gardien qui change de coin, on choisit un coin et on tire).
;
;  Donnees : donnees/missions/foot.txt (M_FOOT, numero 34) ; textes : donnees/textes/foot.txt ; drapeaux : foot_bis, foot_pris,
;  foot_plus_tard, foot_fini ; le mini-jeu : src/foot.asm (place MJ_FOOT de MiniJeuxTable).
;
;  OU : la cour du college (MOU-07), Malo. Son fichier d'ecran ne change pas : MaloAiguillage (donnees/scripts/perso_malo.asm) passe la main a
;  Script_FootMalo (deux lignes : un `aiguiller`, un `proposer_reporte`). Cette mission ne connait aucune autre mission.
;  DEROULE
;    - Malo propose : « Veux-tu essayer un tir avec moi ? » Oui = la mission commence, Malo explique, le mini-jeu se lance (`minijeu_ouvre` :
;      il s'ouvre et se lance), puis Malo dit un mot et la mission finit.
;    - Plus tard = « Pas de souci » : rien n'est perdu ; la fois suivante il redemande, plus court (foot_bis).
;  ON NE PEUT NI PERDRE NI SE BLOQUER : le mini-jeu n'a ni chrono serre ni echec ; B en sort a tout moment, et Malo dit la meme chose qu'on ait
;  marque cinq buts ou aucun. Les 4 points sont donnes en avancant (jamais retires) : niveau 3, aucun score vu.
;
;  OBJET (OBJETS2) : la fin donne « Ballon de foot » (`donner_objet OBJET_CO_BALLON_FOOT`, objet commun), quel que soit le nombre de buts, une seule fois.
;
; AVENTURE: eleve
; ============================================================

INCLUDE "minijeux.inc"             ; MJ_FOOT (le fichier se garde lui-meme : minijeux.asm l'inclut aussi)

SECTION "ScriptsFoot", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_FootMalo:
    si DR_FOOT_BIS, .redemande
    choix TEXTE_FOOT_MALO_OFFRE
    selon .oui, .plusTard
.redemande
    choix TEXTE_FOOT_MALO_REDEMANDE
    selon .oui, .plusTard
.oui
    mission M_FOOT                             ; etape 1, zero point
    poser DR_FOOT_PRIS
    dire TEXTE_FOOT_MALO_DEBUT
    points 2
    etape 2
    minijeu_ouvre MJ_FOOT                      ; le script reprend ici quand l'enfant sort (B)
    points 2
    dire TEXTE_FOOT_MALO_FIN
    poser DR_FOOT_FINI
    donner_objet OBJET_CO_BALLON_FOOT          ; le ballon de foot (OBJETS2) : avant fin_mission, qui sauve la partie
    fin_mission
    fin
.plusTard
    poser DR_FOOT_BIS                          ; Malo redemandera plus court
    poser DR_FOOT_PLUS_TARD                    ; M2 : Malo propose autre chose d'abord (perso_malo.asm)
    dire TEXTE_FOOT_MALO_NON
    fin
