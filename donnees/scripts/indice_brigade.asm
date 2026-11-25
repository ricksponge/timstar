; ============================================================
;  Indice « Ou est la brigade ? » (jalon 6, decision de l'auteur du 25 nov. 2026).
;  Un habitant, dans le bois (BOURG-16), montre le chemin a pied vers le village voisin (bord ouest, puis la rue, puis la brigade).
;  Ce n'est PAS une mission : aucun drapeau, aucun point, aucun garde « une seule mission a la fois ». Il redit la meme chose a chaque fois.
;  Textes : donnees/textes/indice_brigade.txt. Ecran : donnees/ecrans/bourg-16.txt.
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsIndiceBrigade", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_IndiceBrigade:
    dire TEXTE_INDICE_BRIGADE
    fin
