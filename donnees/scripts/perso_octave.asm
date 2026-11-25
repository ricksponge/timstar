; ============================================================
;  AIGUILLAGE d'Octave, salle A12 (A11) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Octave (MOU-10) n'a qu'UN script dans son fichier d'ecran : celui-ci.
;    1. « Un coin calme » est EN COURS ou a commencer -> Script_CoinOctave (un_coin_calme.asm). Ce script rend lui-meme la main a
;       l'Octave d'avant tant que la visite n'est pas finie ou qu'une autre mission est en cours.
;    2. sinon : comme avant                           -> Script_CahierOctave (cahier_oublie.asm : la feuille de « Cahier oublie », sa place)
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoOctave", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_OctaveAiguillage:
    aiguiller DR_COIN_PRIS, DR_COIN_FINI, Script_CoinOctave             ; « Un coin calme » en cours
    proposer DR_COIN_PRIS, DR_COIN_FINI, Script_CoinOctave              ; « Un coin calme » a commencer
    aller Script_CahierOctave                                           ; l'Octave d'avant
