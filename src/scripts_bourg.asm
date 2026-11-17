; ============================================================
;  Scripts des habitants du bourg (ticket T16)
;  Un habitant parle quand on appuie sur A devant lui : le fichier d'ecran le declare avec
;  `script=Nom`, l'outil ecrit l'adresse de Script_Nom dans les donnees de l'ecran.
;  Tous ces scripts sont dans la banque BANQUE_SCRIPTS (script.inc).
;  Les textes sont dans donnees/textes/bourg.txt.
; ============================================================

SECTION "ScriptsBourg", ROMX, BANK[BANQUE_SCRIPTS]

; BOURG-01, devant la brigade
Script_Bourg01Habitant:
    dire TEXTE_BOURG01_HABITANT
    fin

; BOURG-02, rue principale
Script_Bourg02Habitant:
    dire TEXTE_BOURG02_HABITANT
    fin

; BOURG-04, place de la Mairie
Script_Bourg04Lea:
    dire TEXTE_BOURG04_LEA
    fin

Script_Bourg04Sophie:
    dire TEXTE_BOURG04_SOPHIE
    fin

; BOURG-06, ecole des Tilleuls
Script_Bourg06Nadia:
    dire TEXTE_BOURG06_NADIA
    fin
