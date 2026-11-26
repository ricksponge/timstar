; ============================================================
;  Mission « Je respire » (C2 du reservoir de missions, docs/v2/25-reservoir-missions.md section 5) : le mini-jeu de respiration.
;
;  Donnees : donnees/missions/respire.txt (M_JE_RESPIRE, numero 18) ; textes : donnees/textes/respire.txt ; drapeaux : respire_pris,
;  respire_fini ; le mini-jeu : src/respire.asm (place MJ_RESPIRE de MiniJeuxTable).
;
;  OU : le bureau de Lise (MOU-12). Lise y a le script RespireLise (donnees/ecrans/mou-12.txt, une seule ligne changee).
;  DEROULE
;    - Les trois premieres visites sont celles d'avant (`aller Script_CollegeLiseBureau` : elle se presente, puis « Tu veux me dire
;      quelque chose ? », puis « Re-bonjour »). Rien ne change pour elles ; la troisieme leve respire_bis.
;    - A la quatrieme visite, Lise propose : « Veux-tu respirer avec moi ? » Oui = la mission commence, le mini-jeu se lance
;      (`minijeu_ouvre` : il s'ouvre et se lance), puis Lise dit un mot et la mission finit. Non = « Ma porte est ouverte » :
;      rien n'est perdu, elle redemande la fois suivante.
;    - Ensuite, quand on revient : « On respire encore un peu ? » (le mini-jeu se relance, sans mission).
;  ON NE PEUT NI PERDRE NI SE BLOQUER : le mini-jeu n'a ni chrono ni echec ; B en sort a tout moment, et Lise dit la meme chose
;  qu'on ait fait les quatre respirations ou non. Les 4 points sont donnes en avancant (jamais retires) : niveau 3, aucun score vu.
;
;  SANS OBJET, par decision de l'auteur (« pas d'objet : C2 ») : aucune « carte pause » dans la collection, aucun `donner_objet` ici (OBJETS2).
;
; AVENTURE: eleve
; ============================================================

INCLUDE "minijeux.inc"             ; MJ_RESPIRE (le fichier se garde lui-meme : minijeux.asm l'inclut aussi)

SECTION "ScriptsJeRespire", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_RespireLise:
    si DR_RESPIRE_FINI, .encore
    si DR_RESPIRE_PRIS, .reprise              ; commencee, pas finie (partie quittee en route)
    autres_missions Script_CollegeLiseBureau  ; une autre mission est en cours : on demande « On change de mission ? » (Non = la Lise d'avant)
    mission M_JE_RESPIRE                       ; parler a Lise lance la mission : etape 1, zero point
    poser DR_RESPIRE_PRIS
    dire TEXTE_RESPIRE_LISE_DEBUT
    points 2
    etape 2
    aller .jouer
.reprise
    relance .indice                            ; RELANCE : au 3e retour sans avancer, un indice court AVANT la reprise
.question
    dire TEXTE_RESPIRE_LISE_REPRISE
.jouer
    minijeu_ouvre MJ_RESPIRE                   ; le script reprend ici quand l'enfant sort (B)
    points 2
    dire TEXTE_RESPIRE_LISE_FIN
    poser DR_RESPIRE_FINI
    fin_mission
    fin
.indice                                        ; l'indice dit OU aller, puis on va a la reprise (jamais de blocage)
    dire TEXTE_RESPIRE_LISE_INDICE
    aller .question
.encore
    dire TEXTE_RESPIRE_LISE_ENCORE
    minijeu_ouvre MJ_RESPIRE
    dire TEXTE_RESPIRE_LISE_MERCI
    fin
