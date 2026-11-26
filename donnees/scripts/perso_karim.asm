; ============================================================
;  AIGUILLAGE de Karim (T98, A3, A9) : un personnage, plusieurs missions. Regle : docs/v2/42-un-personnage-plusieurs-missions.md.
;
;  Karim (MOU-08) n'a qu'UN script dans son fichier d'ecran : celui-ci. Il regarde l'etat des missions et passe la main au script
;  de la bonne. Les scripts des missions ne se connaissent pas entre eux.
; (M2, 25 nov. 2026) ORDRE DES LIGNES, de haut en bas :
;    0. une mission de Karim est EN COURS (« Quatre adultes », « Cinq lieux », « Le mot de retard », « Oser demander », « A qui parler ? »,
;       « Karate », « Le plan du hall »)                              -> le script de CETTE mission
;    1. une AUTRE mission est en cours (`autres_missions`, src/script.inc : la liste de toutes les missions de l'eleve)
;                                                                     -> le Karim ordinaire (une seule mission a la fois)
;    2. sinon il LANCE la premiere mission pas finie, dans l'ordre : « Oser demander », « A qui parler ? », « Karate », « Le plan du hall » (A13, en dernier).
;       SIMPL-B (decision de l'auteur) : PARLER a Karim lance la mission, SANS question (plus de « Tu as un moment ? / Plus tard »). Le drapeau
;       `..._plus_tard` n'est plus pose par ce fichier : `proposer_reporte` le LIT encore (il passe son tour s'il est leve : les tests et « Karate »,
;       qui pose sa propre question dans karate.asm, s'en servent). Une mission finie, la suivante est lancee : aucune n'est cachee derriere une autre.
;    3. la liste est finie (tout est fini ou reporte) : s'il reste une mission pas finie, on baisse les « plus tard » et on recommence
;       le tour ; sinon -> le Karim ordinaire (scripts_college.asm).
;  Une mission de plus pour Karim : une ligne ici, dans la liste (et sa ligne `sinon ..._FINI` du tour), rien dans les autres missions.
;  Une mission de plus pour le JEU : une ligne dans `autres_missions` (src/script.inc), une seule.
;  Les scripts cibles sont dans la banque BANQUE_SCRIPTS_SUITE, comme celui-ci (un `aller` ne change pas de banque).
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoKarim", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_KarimAiguillage:
    aiguiller DR_QUATRE_PRIS, DR_QUATRE_FINI, Script_QuatreKarim                ; « Quatre adultes » en cours (A8)
    aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, Script_VisiteKarim    ; « Cinq lieux » en cours
    aiguiller DR_RETARD_PRIS, DR_RETARD_FINI, Script_RetardKarim                ; « Le mot de retard » en cours
    aiguiller DR_OSER_PRIS, DR_OSER_FINI, Script_OserKarim                      ; « Oser demander » en cours
    aiguiller DR_PARLER_PRIS, DR_PARLER_FINI, Script_ParlerKarim                ; « A qui parler ? » en cours
    aiguiller DR_KARATE_PRIS, DR_KARATE_FINI, Script_KarateKarim                ; « Karate » en cours
    aiguiller DR_PLAN_PRIS, DR_PLAN_FINI, Script_PlanKarim                      ; « Le plan du hall » en cours (A13)
    autres_missions .ordinaire                                                  ; une autre mission est en cours : Karim n'en propose pas
    proposer_reporte DR_OSER_PRIS, DR_OSER_FINI, DR_OSER_PLUS_TARD, Script_OserKarim         ; SIMPL-B : plus de question « Oui / Plus tard » : parler lance la mission
    proposer_reporte DR_PARLER_PRIS, DR_PARLER_FINI, DR_PARLER_PLUS_TARD, Script_ParlerKarim
    proposer_reporte DR_KARATE_PRIS, DR_KARATE_FINI, DR_KARATE_PLUS_TARD, Script_KarateKarim   ; Karate pose sa propre question
    proposer_reporte DR_PLAN_PRIS, DR_PLAN_FINI, DR_PLAN_PLUS_TARD, Script_PlanKarim          ; « Le plan du hall » (A13) : en dernier
    sinon DR_OSER_FINI, .nouveau_tour                                           ; la liste est faite : une mission reportee reste a jouer
    sinon DR_PARLER_FINI, .nouveau_tour
    sinon DR_KARATE_FINI, .nouveau_tour
    sinon DR_PLAN_FINI, .nouveau_tour
.ordinaire
    aller Script_CollegeKarim                                                   ; le Karim ordinaire
.nouveau_tour
    oter DR_OSER_PLUS_TARD
    oter DR_PARLER_PLUS_TARD
    oter DR_KARATE_PLUS_TARD
    oter DR_PLAN_PLUS_TARD
    aller Script_KarimAiguillage                                                ; on recommence : la premiere mission pas finie est reproposee
