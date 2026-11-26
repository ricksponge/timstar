; ============================================================
;  Mission « Un pain merci » (numero 9, episode 9) : au village voisin, Sophie Garnier veut un pain de chez Rene Girard ; on le demande poliment et on le porte.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md). Ecrans et mecaniques qui existent (rien de nouveau) : idee proche de B7, sans boulangerie ni Enzo.
;
;  Donnees : donnees/missions/un_pain_merci.txt (M_UN_PAIN_MERCI, 9) ; textes : donnees/textes/un_pain_merci.txt ; drapeaux : pain_... (propres a l'eleve) ;
;  ecrans : BOURG-04 (Sophie, la place) et BOURG-02 (Rene, devant sa boulangerie), jeu de personnages « place » dans les deux.
;  BANQUE : les scripts de Sophie et de Rene (« Le doudou perdu ») sont en banque 9 : un `aller` ne change pas de banque, donc celui-ci y est aussi.
;
;  DEROULE (une etape = une personne et un endroit) :
;    1. Sophie, sur la place (BOURG-04) : PARLER lance la mission : « J'aimerais un pain de chez Rene. » (son AIGUILLAGE perso_sophie.asm ; SIMPL-D : plus de question Oui / Plus tard).
;    2. Rene, dans la rue (BOURG-02, au sud de la place) : « Tu commences ta phrase comment ? » Trois facons, toutes bonnes. Il donne le pain.   etape 3
;    3. Sophie : elle remercie, donne l'autocollant « la boulangerie » (objet existant), fin de mission.
;  Aucune somme d'argent. RELANCE : si on parle 3 fois de suite a Sophie sans avancer, elle dit OU aller (pain_indice), puis redit son rappel.
;  UNE SEULE MISSION A LA FOIS : Sophie ne propose rien si une autre mission est en cours.
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1) ; Rene ne s'en mele qu'une fois la mission commencee (avant, il redit son texte d'avant).
;  Hors mission, Sophie et Rene redisent leurs textes d'avant (« Le doudou perdu ») : leurs aiguillages (perso_sophie.asm, perso_girard.asm) y renvoient.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsUnPainMerci", ROMX, BANK[BANQUE_SCRIPTS]

; ------------------------------------------------------------
;  Sophie (BOURG-04) : appelee par son aiguillage, la mission est en cours ou vient d'etre acceptee (Oui)
; ------------------------------------------------------------
Script_PainSophie:
    si DR_PAIN_PRIS, .suite
    mission M_UN_PAIN_MERCI             ; la mission commence : etape 1, zero point
    dire TEXTE_PAIN_DEBUT
    points 1
    note 1
    poser DR_PAIN_PRIS
    etape 2
    fin
.suite
    si DR_PAIN_PAIN, .fin
    relance .indice                     ; RELANCE : au 3e passage sans avancer, un indice AVANT le rappel
.question
    dire TEXTE_PAIN_RAPPEL
    fin
.indice                                 ; l'indice dit OU aller, puis le rappel comme d'habitude
    dire TEXTE_PAIN_INDICE
    aller .question
.fin                                    ; le pain est la : elle remercie
    dire TEXTE_PAIN_FIN
    note 4
    points 1
    poser DR_PAIN_FINI
    donner_objet OBJET_CO_BOULANGERIE   ; l'autocollant « la boulangerie » (objet existant) : avant fin_mission, qui sauve la partie
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin

; ------------------------------------------------------------
;  Rene Girard (BOURG-02) : appele par son aiguillage quand la mission est en cours
; ------------------------------------------------------------
Script_PainGirard:
    si DR_PAIN_PAIN, .deja
    choix TEXTE_PAIN_QUESTION
    selon .bonjour, .excusez, .svp
.bonjour
    dire TEXTE_PAIN_BONJOUR
    aller .donne
.excusez
    dire TEXTE_PAIN_EXCUSEZ
    aller .donne
.svp
    dire TEXTE_PAIN_SVP
.donne                                  ; quelle que soit la phrase : le pain
    note 2
    note 3
    points 2
    poser DR_PAIN_PAIN
    etape 3
    fin
.deja
    dire TEXTE_PAIN_DEJA
    fin
