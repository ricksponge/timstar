; AVENTURE: eleve
INCLUDE "minijeux.inc"
; ============================================================
;  T102 (GitHub #229) : un script de 3 lignes par point de lecture du nouveau jeu (51).
;  dire le texte, poser le drapeau « lu », fin. Relire redit le meme texte ; le drapeau est deja pose, le compteur ne compte pas deux fois.
;  Textes : donnees/textes/points.txt. Drapeaux : DR_LU_xx (donnees/drapeaux.txt). Ecrans : donnees/ecrans/ (declencheur ou perso script=Point_xx).
; ============================================================

SECTION "ScriptsPoints", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_Point_A01:
    dire TEXTE_POINT_A01
    poser DR_LU_A01
    fin

Script_Point_A02:
    dire TEXTE_POINT_A02
    poser DR_LU_A02
    fin

Script_Point_A03:
    dire TEXTE_POINT_A03
    poser DR_LU_A03
    fin

Script_Point_A04:
    dire TEXTE_POINT_A04
    poser DR_LU_A04
    fin

Script_Point_A05:
    si DR_LU_A05, .sacProposer5
    dire TEXTE_POINT_A05
    poser DR_LU_A05
.sacProposer5
    choix TEXTE_MJ_SAC_PROPOSER
    selon .sacJouer5, .sacNon5
.sacJouer5
    dire TEXTE_MJ_SAC_REGLES
    minijeu_ouvre MJ_SAC
    dire TEXTE_MJ_SAC_BRAVO
.sacNon5
    fin

Script_Point_A06:
    si DR_LU_A06, .sacProposer6
    dire TEXTE_POINT_A06
    poser DR_LU_A06
    fin
.sacProposer6
    choix TEXTE_MJ_SAC_PROPOSER
    selon .sacJouer6, .sacNon6
.sacJouer6
    dire TEXTE_MJ_SAC_REGLES
    minijeu_ouvre MJ_SAC
    dire TEXTE_MJ_SAC_BRAVO
.sacNon6
    fin

Script_Point_A07:
    dire TEXTE_POINT_A07
    poser DR_LU_A07
    fin

Script_Point_A08:
    dire TEXTE_POINT_A08
    poser DR_LU_A08
    fin

Script_Point_A09:
    dire TEXTE_POINT_A09
    poser DR_LU_A09
    fin

Script_Point_A10:
    dire TEXTE_POINT_A10
    poser DR_LU_A10
    fin

Script_Point_B01:
    dire TEXTE_POINT_B01
    poser DR_LU_B01
    fin

Script_Point_B02:
    dire TEXTE_POINT_B02
    poser DR_LU_B02
    fin

Script_Point_B03:
    dire TEXTE_POINT_B03
    poser DR_LU_B03
    fin

Script_Point_B04:
    dire TEXTE_POINT_B04
    poser DR_LU_B04
    fin

Script_Point_B05:
    dire TEXTE_POINT_B05
    poser DR_LU_B05
    fin

Script_Point_B06:
    si DR_LU_B06, .footProposer
    dire TEXTE_POINT_B06
    poser DR_LU_B06
.footProposer
    choix TEXTE_MJ_FOOT_PROPOSER
    selon .footJouer, .footNon
.footJouer
    dire TEXTE_MJ_FOOT_REGLES
    minijeu_ouvre MJ_FOOT
    dire TEXTE_MJ_FOOT_BRAVO
.footNon
    fin

Script_Point_B07:
    dire TEXTE_POINT_B07
    poser DR_LU_B07
    fin

Script_Point_B08:
    dire TEXTE_POINT_B08
    poser DR_LU_B08
    fin

Script_Point_B09:
    si DR_LU_B09, .karateProposer
    dire TEXTE_POINT_B09
    poser DR_LU_B09
.karateProposer
    choix TEXTE_MJ_KARATE_PROPOSER
    selon .karateJouer, .karateNon
.karateJouer
    dire TEXTE_MJ_KARATE_REGLES
    minijeu_ouvre MJ_KARATE
    dire TEXTE_MJ_KARATE_BRAVO
.karateNon
    fin

Script_Point_B10:
    dire TEXTE_POINT_B10
    poser DR_LU_B10
    fin

Script_Point_B11:
    dire TEXTE_POINT_B11
    poser DR_LU_B11
    fin

Script_Point_B12:
    dire TEXTE_POINT_B12
    poser DR_LU_B12
    fin

Script_Point_B13:
    dire TEXTE_POINT_B13
    poser DR_LU_B13
    fin

Script_Point_D01:
    dire TEXTE_POINT_D01
    poser DR_LU_D01
    fin

Script_Point_D02:
    dire TEXTE_POINT_D02
    poser DR_LU_D02
    fin

Script_Point_D03:
    dire TEXTE_POINT_D03
    poser DR_LU_D03
    fin

Script_Point_D04:
    dire TEXTE_POINT_D04
    poser DR_LU_D04
    fin

Script_Point_D05:
    dire TEXTE_POINT_D05
    poser DR_LU_D05
    fin

Script_Point_D06:
    dire TEXTE_POINT_D06
    poser DR_LU_D06
    fin

Script_Point_D07:
    dire TEXTE_POINT_D07
    poser DR_LU_D07
    fin

Script_Point_D08:
    dire TEXTE_POINT_D08
    poser DR_LU_D08
    fin

Script_Point_D09:
    dire TEXTE_POINT_D09
    poser DR_LU_D09
    fin

Script_Point_D10:
    dire TEXTE_POINT_D10
    poser DR_LU_D10
    fin

Script_Point_D11:
    dire TEXTE_POINT_D11
    poser DR_LU_D11
    fin

Script_Point_D12:
    dire TEXTE_POINT_D12
    poser DR_LU_D12
    fin

Script_Point_D13:
    dire TEXTE_POINT_D13
    poser DR_LU_D13
    fin

Script_Point_C01:
    dire TEXTE_POINT_C01
    poser DR_LU_C01
    fin

Script_Point_C02:
    dire TEXTE_POINT_C02
    poser DR_LU_C02
    fin

Script_Point_C03:
    dire TEXTE_POINT_C03
    poser DR_LU_C03
    fin

Script_Point_C04:
    dire TEXTE_POINT_C04
    poser DR_LU_C04
    fin

Script_Point_C05:
    dire TEXTE_POINT_C05
    poser DR_LU_C05
    fin

Script_Point_C06:
    dire TEXTE_POINT_C06
    poser DR_LU_C06
    fin

Script_Point_C07:
    dire TEXTE_POINT_C07
    poser DR_LU_C07
    fin

Script_Point_C08:
    si DR_BONUS_QUETES_DETAIL2, .nougatDeja   ; SUITE: .fin
    si DR_BONUS_QUETES_DETAIL1, .nougatOffert ; SUITE: .fin
    dire TEXTE_POINT_C08
    aller .fin
.nougatOffert
    dire TEXTE_BONUS_NOUGAT_MERCI
    poser DR_BONUS_QUETES_DETAIL2
    aller .fin
.nougatDeja
    dire TEXTE_POINT_C08
.fin
    poser DR_LU_C08
    fin

Script_Point_C09:
    dire TEXTE_POINT_C09
    poser DR_LU_C09
    fin

Script_Point_C10:
    dire TEXTE_POINT_C10
    poser DR_LU_C10
    poser DR_BONUS_QUETES_DETAIL1
    fin

Script_Point_C11:
    si DR_BONUS_CARTE_RENDUE, .carteDeja
    si DR_BONUS_QUETES_DETAIL3, .carteRendue  ; SUITE: .fin
    dire TEXTE_POINT_C11
    aller .fin
.carteRendue
    dire TEXTE_BONUS_CARTE_MERCI
    poser DR_BONUS_CARTE_RENDUE
    aller .fin
.carteDeja
    dire TEXTE_POINT_C11
.fin
    poser DR_LU_C11
    fin

Script_Point_C12:
    dire TEXTE_POINT_C12
    poser DR_LU_C12
    fin

Script_Point_C13:
    dire TEXTE_POINT_C13
    poser DR_LU_C13
    fin

Script_Point_C14:
    dire TEXTE_POINT_C14
    poser DR_LU_C14
    fin

Script_Point_C15:
    dire TEXTE_POINT_C15
    poser DR_LU_C15
    fin

; --- Dialogues uniques pour les petites cousines, Celine et les habitants vivants ---
Script_Famille_Lea:
    dire TEXTE_FAMILLE_LEA
    poser DR_LU_C04
    fin

Script_Famille_Louane:
    dire TEXTE_FAMILLE_LOUANE
    poser DR_LU_C04
    fin

Script_Famille_Agathe:
    dire TEXTE_FAMILLE_AGATHE
    poser DR_LU_C04
    fin

Script_Famille_Celine:
    dire TEXTE_FAMILLE_CELINE
    poser DR_LU_C09
    fin

Script_ViePassant1:
    dire TEXTE_VIE_PASSANT1
    fin

Script_ViePassant2:
    dire TEXTE_VIE_PASSANT2
    fin

Script_VieEleve1:
    dire TEXTE_VIE_ELEVE1
    fin

Script_VieEleve2:
    dire TEXTE_VIE_ELEVE2
    fin
