; AVENTURE: eleve
INCLUDE "minijeux.inc"
; ============================================================
;  Nouveaux lieux (Mairie du Plessis-Robinson, Garage de Tonton Mathieu,
;  Ancienne Ecole, Infirmerie du college), panneaux de direction,
;  eleves du college et 3 petites quetes bonus facultatives !
; ============================================================

SECTION "ScriptsBonusMonde", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

; --- Mairie du Plessis-Robinson (INT-04) ---
Script_MairiePlessis:
    dire TEXTE_MAIRIE_PLESSIS
    fin

Script_CartePlessis:
    dire TEXTE_CARTE_PLESSIS
    fin

Script_HistoirePlessis:
    dire TEXTE_HISTOIRE_PLESSIS
    fin

; --- Garage de Tonton Mathieu (INT-05) + Quete bonus 1 : cle de 12 ---
Script_QueteCleMathieu:
    si DR_BONUS_QUETES_DETAIL0, .deja      ; SUITE: .fin
    si DR_BONUS_QUETES_VU_ELEVE, .rendue   ; SUITE: .fin
    dire TEXTE_GARAGE_MATHIEU
    aller .fin
.rendue
    dire TEXTE_BONUS_CLE_MERCI
    poser DR_BONUS_QUETES_DETAIL0
    aller .fin
.deja
    dire TEXTE_BONUS_CLE_APRES
.fin
    poser DR_LU_C03
    fin

Script_AtelierOutils:
    dire TEXTE_ATELIER_OUTILS
    fin

Script_TrouverCleMathieu:
    si DR_BONUS_QUETES_DETAIL0, .rien      ; SUITE: .fin
    si DR_BONUS_QUETES_VU_ELEVE, .dejaPrise ; SUITE: .fin
    dire TEXTE_BONUS_CLE_TROUVEE
    poser DR_BONUS_QUETES_VU_ELEVE
    aller .fin
.dejaPrise
    dire TEXTE_BONUS_CLE_POCHE
    aller .fin
.rien
    dire TEXTE_GARAGE_VOITURE
.fin
    fin

; --- Quete bonus 3 : l'Excuse de tarot de Papi Jacques (BOURG-15) ---
Script_TrouverCarteJacques:
    si DR_BONUS_CARTE_RENDUE, .banc
    si DR_BONUS_QUETES_DETAIL3, .dejaPrise ; SUITE: .fin
    dire TEXTE_BONUS_CARTE_TROUVEE
    poser DR_BONUS_QUETES_DETAIL3
    aller .fin
.dejaPrise
    dire TEXTE_BONUS_CARTE_POCHE
    aller .fin
.banc
    dire TEXTE_BANC_PISCINE
.fin
    fin

; --- Ancienne Ecole des Tilleuls (INT-06) ---
Script_EcoleSouvenir:
    dire TEXTE_ECOLE_SOUVENIR
    fin

Script_EcoleTableau:
    dire TEXTE_ECOLE_TABLEAU
    fin

; --- Infirmerie du college (MOU-16) et plaque A13 ---
Script_InfirmerieCollege:
    dire TEXTE_INFIRMERIE_COLLEGE
    fin

Script_InfirmerieLit:
    dire TEXTE_INFIRMERIE_LIT
    fin

Script_PlaqueInfirmerie:
    dire TEXTE_PLAQUE_INFIRMERIE
    fin

; --- Eleves vivants du college (CDI, Permanence, Vestiaire EPS) ---
Script_VieCdi:
    dire TEXTE_VIE_CDI
    fin

Script_ViePerm:
    dire TEXTE_VIE_PERM
    fin

Script_VieSport:
    dire TEXTE_VIE_SPORT
    fin

; --- Panneaux de direction clairs pour ne jamais se perdre ---
Script_PanneauCarrefour:
    dire TEXTE_PANNEAU_CARREFOUR
    fin

Script_PanneauGarage:
    dire TEXTE_PANNEAU_GARAGE
    fin

Script_PanneauParc:
    dire TEXTE_PANNEAU_PARC
    fin

Script_PanneauPiscine:
    dire TEXTE_PANNEAU_PISCINE
    fin

; --- Brigade de Papa (INT-02), Fresque (BOURG-11) & 2 cachettes secretes ---
Script_BrigadeCollin:
    dire TEXTE_BRIGADE_COLLIN
    fin

Script_BrigadeTableau:
    dire TEXTE_BRIGADE_TABLEAU
    fin

Script_FresqueChat:
    dire TEXTE_FRESQUE_CHAT
    fin

Script_EtangPromeneur:
    dire TEXTE_ETANG_PROMENEUR
    fin

Script_EtangSecret:
    dire TEXTE_ETANG_SECRET
    fin

Script_ClairiereSecrete:
    dire TEXTE_CLAIRIERE_SECRETE
    fin

; --- Accueil de la Gendarmerie (INT-01) + Panneaux Mairie & Marche ---
Script_BrigadeAccueil:
    si DR_PANNEAU_RENDU, .deja
    si DR_PANNEAU_PRIS, .trouve
    dire TEXTE_BRIGADE_ACCUEIL
    fin
.trouve
    dire TEXTE_BRIGADE_BONUS_MERCI
    poser DR_PANNEAU_RENDU
    fin
.deja
    dire TEXTE_BRIGADE_APRES
    fin

Script_BrigadeAffiche:
    dire TEXTE_BRIGADE_AFFICHE
    poser DR_PANNEAU_PRIS
    fin

Script_PanneauMairie:
    dire TEXTE_PANNEAU_MAIRIE
    fin

Script_PanneauMarche:
    dire TEXTE_PANNEAU_MARCHE
    fin

; --- Nouveaux panneaux 2D & vie Plessis-Robinson (Sprint 4) ---
Script_PanneauMail:
    dire TEXTE_PANNEAU_MAIL
    fin

Script_PanneauJardins:
    dire TEXTE_PANNEAU_JARDINS
    fin

Script_PanneauBelvedere:
    dire TEXTE_PANNEAU_BELVEDERE
    fin

Script_MailJardinier:
    dire TEXTE_MAIL_JARDINIER
    fin

Script_JardinsVoisin:
    dire TEXTE_JARDINS_VOISIN
    fin

Script_BelvedereVue:
    dire TEXTE_BELVEDERE_VUE
    fin

Script_EcolePupitre:
    dire TEXTE_ECOLE_PUPITRE
    fin

Script_MairieLivreOr:
    dire TEXTE_MAIRIE_LIVRE_OR
    fin

Script_EtangPonton:
    dire TEXTE_ETANG_PONTON
    fin

; --- Club de Karate du Plessis-Robinson (INT-08) ---
Script_DojoSensei:
    choix TEXTE_DOJO_SENSEI
    selon .dojoJouer, .dojoNon
.dojoJouer
    dire TEXTE_MJ_KARATE_REGLES
    minijeu_ouvre MJ_KARATE
    dire TEXTE_MJ_KARATE_BRAVO
.dojoNon
    fin

Script_DojoEleve:
    dire TEXTE_DOJO_ELEVE
    fin

Script_DojoCeintures:
    dire TEXTE_DOJO_CEINTURES
    fin

Script_DojoTrophees:
    dire TEXTE_DOJO_TROPHEES
    fin
