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
