; ============================================================
;  AIGUILLAGE de Malo (A12, M2, Foot, Vestiaire) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Malo (MOU-07) n'a qu'UN script dans son fichier d'ecran : celui-ci. Il porte la visite (les deux missions de l'episode 1).
;  ORDRE DES LIGNES, de haut en bas :
;    0. une mission de Malo est EN COURS : « La recreation » -> Script_RecreMalo (recreation.asm) ; « Tir au but » -> Script_FootMalo (foot.asm) ;
;       « Le vestiaire » -> Script_VestCour (le_vestiaire.asm : il redit la porte ; le Malo du VESTIAIRE, MOU-15, a son propre script) ;
;       la visite (« Derriere la grille », « Cinq lieux ») -> Script_VisiteMalo (scripts_visite.asm)
;    1. une AUTRE mission est en cours (`autres_missions`, src/script.inc)  -> comme avant (une seule mission a la fois)
;    2. sinon il PROPOSE, dans cet ordre : d'abord « Tir au but » (le script de la mission pose sa propre question et leve foot_plus_tard en disant non),
;       puis « Le vestiaire » (la question est posee ici, par `proposer_offre` ; « Plus tard » leve vest_plus_tard). Une offre par conversation.
;    3. « Plus tard » : l'offre reportee est sautee, Malo passe a la suivante ; quand il n'y en a plus que de reportees (ou de finies), il est comme
;       avant (il ouvre la visite, ou il est le Malo ordinaire) et baisse les deux drapeaux « plus tard » : la fois d'apres il repropose.
;       Ni le tir au but, ni le vestiaire, ni la visite ne sont caches derriere une autre : le tour tourne.
;       Exemple, rien de fini : 1re conversation = foot ; (plus tard) 2e = vestiaire ; (plus tard) 3e = la visite ; 4e = foot de nouveau.
;       Foot fini : 1re = vestiaire ; (plus tard) 2e = la visite ; 3e = vestiaire. Les deux finis : toujours la visite / le Malo ordinaire.
;  « La recreation » ne commence que apres la visite (Karim, dans la cour, ne la propose qu'alors) : jamais en meme temps.
;  Une mission de plus pour Malo : une ligne `aiguiller` en haut, une ligne de proposition. Une mission de plus pour le JEU : `autres_missions`.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoMalo", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_MaloAiguillage:
    aiguiller DR_RECRE_PRIS, DR_RECRE_FINI, Script_RecreMalo                    ; « La recreation » en cours
    aiguiller DR_FOOT_PRIS, DR_FOOT_FINI, Script_FootMalo                       ; « Tir au but » en cours
    aiguiller DR_VISITE_GRILLE_PRIS, DR_VISITE_GRILLE_FINI, Script_VisiteMalo   ; la visite, mission 1, en cours
    aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, Script_VisiteMalo     ; la visite, mission 2, en cours
    aiguiller DR_VEST_PRIS, DR_VEST_FINI, Script_VestCour                       ; « Le vestiaire » en cours
    autres_missions Script_CollegeMalo                                          ; une autre mission est en cours : on demande « On change de mission ? » ; Non = le Malo d'avant (CINQ-LIEUX)
    proposer_reporte DR_FOOT_PRIS, DR_FOOT_FINI, DR_FOOT_PLUS_TARD, Script_FootMalo   ; « Tir au but » pose sa propre question
    proposer_offre DR_VEST_PRIS, DR_VEST_FINI, DR_VEST_PLUS_TARD, Script_VestCour, TEXTE_VEST_OFFRE, TEXTE_VEST_OFFRE_NON   ; « Le vestiaire »
    sinon DR_FOOT_FINI, .nouveau_tour                                           ; une offre reportee : un tour comme avant, puis il repropose
    sinon DR_VEST_FINI, .nouveau_tour
.ordinaire
    aller Script_VisiteMalo                                                     ; la visite, ou le Malo d'avant
.nouveau_tour
    oter DR_FOOT_PLUS_TARD
    oter DR_VEST_PLUS_TARD
    aller Script_VisiteMalo
