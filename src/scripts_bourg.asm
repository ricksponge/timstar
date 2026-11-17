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
    ; T22 : pendant « Le doudou perdu » ce point n'irait pas a la mission (les points repartent de zero au debut
    ; de la mission, mais ils s'ajoutent tant qu'elle dure) : on ne le donne qu'avant la mission ou apres.
    sinon DR_DOUDOU_PRIS, .point
    si DR_DOUDOU_FINI, .point
    fin
.point
    points 1
    fin

; BOURG-04, place de la Mairie
; T22 : Lea (Script_Bourg04Lea) et Sophie (Script_Bourg04Sophie) vivent maintenant dans src/scripts_doudou.asm :
; Lea donne la mission « Le doudou perdu », Sophie est l'un des trois temoins (hors mission : son texte d'avant).
; Le boulanger de la place (T17) n'apparait que si on leve a la main le drapeau bourg04_girard_venu : le vrai
; boulanger de la mission est devant sa boulangerie (BOURG-02, Script_Bourg02Girard).

; Le boulanger de la place (T17), present seulement si bourg04_girard_venu est leve (presence=bourg04_girard_venu)
Script_Bourg04Girard:
    dire TEXTE_BOURG04_GIRARD
    fin
