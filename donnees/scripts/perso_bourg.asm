; ============================================================
;  Finitions du bourg (26 novembre 2026) : ce qu'un joueur rencontre et qui ne repondait rien.
;  Aucun drapeau, aucune mission : une phrase (ou deux) par personnage, les memes a chaque fois.
;    - Virginie (BOURG-09), Myriam (BOURG-10, devant la mediatheque), Jean-Claude (BOURG-12, la station) : ils parlent.
;    - Trois portes dont l'interieur n'est pas dessine (BOURG-02 la boulangerie, BOURG-04 la mairie, BOURG-06 l'ecole) :
;      A devant la porte dit pourquoi on n'entre pas.
;  Textes : donnees/textes/bourg.txt (fin du fichier). Ecrans : donnees/ecrans/bourg-02, 04, 06, 09, 10, 12.
;
; AVENTURE: eleve
; ============================================================

SECTION "ScriptsPersoBourg", ROMX, BANK[BANQUE_SCRIPTS]

Script_BourgVirginie:
    dire TEXTE_BOURG09_VIRGINIE
    fin

Script_BourgMyriam:
    dire TEXTE_BOURG10_MYRIAM
    fin

Script_BourgJeanclaude:
    dire TEXTE_BOURG12_JEANCLAUDE
    fin

Script_PorteBoulangerie:
    dire TEXTE_PORTE_BOULANGERIE
    fin

Script_PorteMairie:
    dire TEXTE_PORTE_MAIRIE
    fin

Script_PorteEcole:
    dire TEXTE_PORTE_ECOLE
    fin

; ============================================================
;  Derniers trous (26 novembre 2026) : les objets que l'on touche avec A et qui ne disaient rien.
;  Un script par sorte d'objet, les memes dans tout le bourg et le village (donnees/ecrans/ : lignes « declencheur ... mode=a »).
;  Textes : donnees/textes/bourg.txt (fin du fichier). Aucun drapeau, aucune mission.
; ============================================================
Script_BourgVoiture:
    dire TEXTE_BOURG01_VOITURE
    fin

Script_BourgFresque:
    dire TEXTE_BOURG11_FRESQUE
    fin

Script_BourgPanier:
    dire TEXTE_BOURG15_PANIER
    fin

Script_BourgArbre:
    dire TEXTE_BOURG15_ARBRE
    fin

Script_BourgBanc:
    dire TEXTE_BOURG_BANC
    fin

Script_BourgLampe:
    dire TEXTE_BOURG_LAMPE
    fin

Script_BourgEtal:
    dire TEXTE_BOURG_ETAL
    fin

Script_BourgFontaine:
    dire TEXTE_BOURG_FONTAINE
    fin

Script_BourgMat:
    dire TEXTE_BOURG_MAT
    fin

Script_BourgRame:
    dire TEXTE_BOURG_RAME
    fin

Script_BourgAbri:
    dire TEXTE_BOURG_ABRI
    fin

Script_BourgT10:
    dire TEXTE_BOURG_T10
    fin

Script_BourgPoteau:
    dire TEXTE_BOURG_POTEAU
    fin

Script_BourgFoule:
    dire TEXTE_BOURG_FOULE
    fin

Script_BourgSouche:
    dire TEXTE_BOURG_SOUCHE
    fin

Script_BourgPorteFermee:
    dire TEXTE_BOURG_PORTE_FERMEE
    fin

Script_BourgPlante:
    dire TEXTE_BOURG_PLANTE
    fin

Script_BourgArmoire:
    dire TEXTE_BOURG_ARMOIRE
    fin

Script_BourgEtagere:
    dire TEXTE_BOURG_ETAGERE
    fin

Script_BourgBureau:
    dire TEXTE_BOURG_BUREAU
    fin
