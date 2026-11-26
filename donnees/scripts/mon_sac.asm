; ============================================================
;  Mission « Je fais mon sac » (C1 du reservoir de missions, docs/v2/25-reservoir-missions.md section 5) : le mini-jeu « Mon sac ».
;
;  Donnees : donnees/missions/mon_sac.txt (M_MON_SAC, numero 19) ; textes : donnees/textes/mon_sac.txt ; drapeaux : sac_pris, sac_fait,
;  sac_fini ; le mini-jeu : src/mon_sac.asm (place MJ_SAC de MiniJeuxTable) ; la liste des affaires : donnees/emploi-du-temps.txt.
;
;  OU : le bureau de la chambre de Timothee chez maman (INT-10), un declencheur `mode=a` (donnees/ecrans/int-10.txt, une ligne).
;  DEROULE
;    - 1re fois : le texte du soir, la mission commence (2 points), le mini-jeu s'ouvre et se lance (`minijeu_ouvre`).
;    - Au retour (B ou sac ferme) : si un sac COMPLET a ete ferme (le mini-jeu a leve DR_SAC_FAIT : un script ne lit pas le score), le mot
;      de la fin, les 2 autres points, la mission est finie. Sinon : « Tu peux y revenir » (la mission reste a l'etape 1, la seule).
;    - Les fois suivantes : mission commencee = « Ton sac t'attend » et le mini-jeu ; mission finie = « Un autre sac ? » et le mini-jeu.
;  ON NE PEUT NI PERDRE NI SE BLOQUER : pas de chrono, pas d'echec (des affaires en trop ne comptent pas contre l'enfant), recommencer
;  est toujours permis, sortir aussi ; aucun point n'est retire.
;
;  OBJET (OBJETS2) : la fin d'un sac complet donne « le porte-cles de sac » (`donner_objet OBJET_EL_ACC_PORTE_CLES`), une seule fois ;
;  « Un autre sac ? » (mission finie) ne le redonne pas.
;
; AVENTURE: eleve
; ============================================================

INCLUDE "minijeux.inc"             ; MJ_SAC (le fichier se garde lui-meme : minijeux.asm l'inclut aussi)

SECTION "ScriptsMonSac", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_SacChambre:
    si DR_SAC_FINI, .encore
    si DR_SAC_PRIS, .reprise
    autres_missions Script_SacOccupe           ; une autre mission est en cours : on ne commence rien (une seule mission a la fois)
    dire TEXTE_SAC_CHAMBRE_DEBUT
    mission M_MON_SAC                          ; etape 1, zero point
    poser DR_SAC_PRIS
    points 2
    aller .jouer                               ; SIMPL-C : une seule etape (le bureau) ; lire le bureau lance la mission ET le mini-jeu
.reprise
    dire TEXTE_SAC_CHAMBRE_REPRISE
.jouer
    minijeu_ouvre MJ_SAC                       ; le script reprend ici quand l'enfant sort
    si DR_SAC_FAIT, .fait
    dire TEXTE_SAC_CHAMBRE_PAS_FINI
    fin
.fait
    points 2
    dire TEXTE_SAC_CHAMBRE_FIN
    poser DR_SAC_FINI
    donner_objet OBJET_EL_ACC_PORTE_CLES       ; le porte-cles de sac (OBJETS2) : avant fin_mission, qui sauve la partie
    fin_mission
    fin
.encore
    dire TEXTE_SAC_CHAMBRE_ENCORE
    minijeu_ouvre MJ_SAC
    fin

Script_SacOccupe:                          ; une autre mission est en cours : on ne commence rien
    dire TEXTE_SAC_OCCUPE
    fin
