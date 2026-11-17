; ============================================================
;  Scripts des habitants du bourg (ticket T16)
;  Un habitant parle quand on appuie sur A devant lui : le fichier d'ecran le declare avec
;  `script=Nom`, l'outil ecrit l'adresse de Script_Nom dans les donnees de l'ecran.
;  Tous ces scripts sont dans la banque BANQUE_SCRIPTS (script.inc).
;  Les textes sont dans donnees/textes/bourg.txt.
; ============================================================

SECTION "ScriptsBourg", ROMX, BANK[BANQUE_SCRIPTS]

; BOURG-01, devant la brigade : la premiere fois il se presente, ensuite il dit autre chose (T17)
Script_Bourg01Habitant:
    sinon DR_BOURG01_HABITANT_VU, .premiere
    dire TEXTE_BOURG01_HABITANT_BIS
    aller .fini
.premiere
    dire TEXTE_BOURG01_HABITANT
    poser DR_BOURG01_HABITANT_VU
.fini
    fin

; BOURG-02, rue principale
; Le client parle du pain, puis du portefeuille trouve pres du banc : un choix (T18).
;   reponse 0 « A la mairie »    : il le porte lui-meme, pas de point
;   reponse 1 « Je m'en occupe » : le gendarme prend en charge, 1 point d'attention
Script_Bourg02Habitant:
    choix TEXTE_BOURG02_HABITANT
    selon .mairie, .brigade
.mairie
    dire TEXTE_BOURG02_PF_MAIRIE
    points 0
    fin
.brigade
    dire TEXTE_BOURG02_PF_BRIGADE
    points 1
    fin

; BOURG-04, place de la Mairie
; Lea : la premiere fois elle parle de son metier de reve, et le boulanger arrive sur la place (a la fin du
; script, voir `fin`) ; ensuite elle le remarque (T17)
Script_Bourg04Lea:
    si DR_BOURG04_LEA_VUE, .revue
    dire TEXTE_BOURG04_LEA
    poser DR_BOURG04_LEA_VUE
    poser DR_BOURG04_GIRARD_VENU
    fin
.revue
    dire TEXTE_BOURG04_LEA_BIS
    fin

; Le boulanger, qui n'est sur la place qu'apres avoir parle a Lea (presence=bourg04_girard_venu)
Script_Bourg04Girard:
    dire TEXTE_BOURG04_GIRARD
    fin

Script_Bourg04Sophie:
    si DR_PANNEAU_PRIS, Script_PanneauSophie    ; T19 : la mission d'essai (scripts_mission_essai.asm)
    dire TEXTE_BOURG04_SOPHIE
    fin

; BOURG-06, ecole des Tilleuls
; T19 : Nadia donne la mission d'essai « Le panneau tombe » (scripts_mission_essai.asm) ; son ancien texte
; (TEXTE_BOURG06_NADIA) n'est plus dit.
Script_Bourg06Nadia:
    aller Script_PanneauNadia
