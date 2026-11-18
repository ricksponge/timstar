; ============================================================
;  La table de presence des autres heros (ticket T50) : OU est chacun des trois autres, selon QUI on joue et
;  QUEL MOMENT de la journee il est (docs/v2/02, partie 4 : « pas l'endroit ou on les a laisses »).
;
;  UNE LIGNE = UN AUTRE HEROS A UN ENDROIT :
;
;      croise ECRAN, JOUEUR, MOMENT, AUTRE, COLONNE, LIGNE, REGARD
;
;      ECRAN    E_... (build/donnees/ecrans.inc) : l'ecran ou on le croise. UN SEUL autre heros par ecran, pour un
;               joueur et un moment donnes (un ecran ne charge qu'un jeu de tuiles : jeux_persos.asm).
;      JOUEUR   HEROS_GENDARME, HEROS_ELEVE, HEROS_EDUCATRICE ou HEROS_ROUXY : le heros qu'on joue.
;      MOMENT   CRO_MATIN, CRO_JOUR ou CRO_SOIR.
;      AUTRE    P_CROISE_GENDARME (Maximilien, en civil), P_CROISE_ELEVE (Timothee), P_CROISE_EDUCATRICE (Emilie)
;               ou P_CROISE_ROUXY : jamais le heros joue lui-meme.
;      COLONNE, LIGNE   la case de son coin haut-gauche (il occupe 2 x 2 cases, comme tout personnage a poses).
;      REGARD   REGARD_HAUT, REGARD_BAS, REGARD_GAUCHE ou REGARD_DROITE.
;
;  REGLES (tools/tests/test_croisements.py les controle sur CETTE table) :
;    - l'ecran EXISTE et c'est un ecran de la VILLE : jamais un ecran du village (celui de la brigade et du bourg : la zone de
;      depart du gendarme et ce qu'on atteint a pied depuis elle, voir ecrans_du_village ; le gendarme y est en service, et les trois autres n'y vont pas) ;
;    - l'ecran n'a pas de jeu de tuiles a lui (aucun habitant « place », « brigade », « ecole »...) ;
;    - sa case et ses 3 voisines sont libres (ni mur, ni personnage, ni porte) ;
;    - le gendarme n'est jamais « en service » : il n'existe que le dessin civil, P_CROISE_GENDARME.
;
;  PROVISOIRE (le ticket qui place les croisements) : la table est VIDE. Ce ticket ajoute ses lignes ici, une par heros et par moment.
;  Le classement ville / village n'est plus un prefixe (T73, #174) : test_croisements.py le lit dans les donnees
;  (ecrans_du_village). MOU-01 a 03, MOU-05 a 12 et INT-07, 09, 10, 11 sont de la ville : une ligne `croise` y est acceptee.
; ============================================================

; (aucune ligne pour l'instant)
