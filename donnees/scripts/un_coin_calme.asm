; ============================================================
;  Mission « Un coin calme » (paquet A du reservoir, A11, numero 29) : il existe un endroit calme ou l'on entre quand on veut.
;  Un fichier de script par mission (T84, donnees/scripts/LISEZMOI.md).
;
;  Donnees : donnees/missions/un_coin_calme.txt (M_UN_COIN_CALME, 29) ; textes : donnees/textes/un_coin_calme.txt ;
;  drapeaux : coin_... (propres a l'eleve) ; ecrans : mou-10 (Octave), mou-08 (Octave au hall), mou-12 (Lise, Octave au bureau).
;
;  DEROULE (une etape = une personne et un endroit) :
;    1. Octave, en A12 (MOU-10)  : « Il y a trop de bruit ici. » Deux reponses, les deux marchent. La mission commence.
;    2. Octave, au hall (MOU-08) : le moteur ne deplace pas un personnage : Octave « suit » en APPARAISSANT au hall (presence=coin_hall)
;                                  des qu'on a quitte la salle. On lui parle : il hoche la tete (sans un mot) et il est au bureau de Lise.
;    3. Lise, son bureau (MOU-12): Octave y est (presence=coin_bureau). Lise ouvre sans question (« Entrez, la porte est ouverte »).
;    4. Lise, un livre           : « Un livre ? Ou juste rester ? » Trois reponses, toutes bonnes (un livre, rester assis, repartir).
;                                  « On repart quand on veut. » Fin de mission.
;  AUCUNE explication, AUCUN mot de sante : Lise est un adulte qui aide. Aller chez Lise sans Octave marche aussi : Lise dit
;  « Octave peut venir avec toi », rien n'est perdu.
;
;  ON NE PEUT PAS PERDRE NI SE BLOQUER : 4 points donnes en avancant (seuils 1 1), quelle que soit la reponse.
;
;  PARTAGE DES PERSONNAGES (T98) : Octave (MOU-10) a son AIGUILLAGE, donnees/scripts/perso_octave.asm ; Lise a le sien (perso_lise.asm).
;  UNE SEULE MISSION A LA FOIS : Octave ne commence rien tant qu'une autre mission est en cours (il redevient l'Octave d'avant).
;  LISTE ECRITE A LA MAIN (une mission de plus = une ligne de plus ici).
;
;  LIMITE (supposee, non bloquante) : l'Octave de la salle A12 est toujours la (un personnage ne disparait pas selon un drapeau : seul
;  `presence=` fait apparaitre). Le hall et le bureau montrent un second Octave pendant la mission.
;  OBJET (T100) : la fin chez Lise donne l'autocollant « le coin calme » (`donner_objet OBJET_EL_COIN_CALME`), une seule fois.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsUnCoinCalme", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; ------------------------------------------------------------
;  Octave (MOU-10) : appele par son aiguillage, quand la mission est en cours ou a commencer
; ------------------------------------------------------------
Script_CoinOctave:
    si DR_COIN_PRIS, .rappel
    autres_missions Script_CahierOctave
    mission M_UN_COIN_CALME             ; la mission commence : etape 1, zero point
    choix TEXTE_COIN_OCTAVE_DEBUT
    selon .oui, .lise
.oui
    dire TEXTE_COIN_OCTAVE_OUI
    aller .parti
.lise
    dire TEXTE_COIN_OCTAVE_LISE
.parti                                  ; Octave suit : il apparait au hall
    points 1
    note 1
    poser DR_COIN_PRIS
    poser DR_COIN_HALL
    etape 2
    fin
.rappel
    dire TEXTE_COIN_OCTAVE_RAPPEL
    fin

; ------------------------------------------------------------
;  Octave au hall (MOU-08) : il n'est la que pendant la mission (presence=coin_hall)
; ------------------------------------------------------------
Script_CoinOctaveHall:
    dire TEXTE_COIN_OCTAVE_HALL
    si DR_COIN_BUREAU, .fin             ; deja venu : rien de plus
    poser DR_COIN_BUREAU                ; au bureau de Lise, Octave sera deja la
    oter DR_COIN_HALL
    points 1
    note 2
    etape 3
.fin
    fin

; ------------------------------------------------------------
;  Octave au bureau de Lise (MOU-12) : presence=coin_bureau
; ------------------------------------------------------------
Script_CoinOctaveBureau:
    dire TEXTE_COIN_OCTAVE_BUREAU
    fin

; ------------------------------------------------------------
;  Lise (MOU-12) : appelee par son aiguillage quand la mission est en cours
; ------------------------------------------------------------
Script_CoinLise:
    sinon DR_COIN_BUREAU, .seul         ; Octave n'est pas encore venu : rien n'est perdu
    si DR_COIN_ASSIS, .livre
    dire TEXTE_COIN_LISE_ACCUEIL
    points 1
    note 3
    poser DR_COIN_ASSIS
    etape 4
    fin
.seul
    dire TEXTE_COIN_LISE_SEUL
    fin
.livre
    choix TEXTE_COIN_LISE_LIVRE
    selon .unLivre, .assis, .repartir
.unLivre
    dire TEXTE_COIN_LISE_LIVRE_OK
    aller .fin
.assis
    dire TEXTE_COIN_LISE_ASSIS
    aller .fin
.repartir
    dire TEXTE_COIN_LISE_REPARTIR
.fin                                    ; quel que soit le choix : on repart quand on veut
    dire TEXTE_COIN_LISE_FIN
    note 4
    points 1
    oter DR_COIN_BUREAU
    poser DR_COIN_FINI
    donner_objet OBJET_EL_COIN_CALME    ; l'autocollant « le coin calme » (T100) : avant fin_mission, qui sauve la partie
    fin_mission                         ; l'ecran de fin ; le script reprend ensuite
    fin
