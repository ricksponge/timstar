; ============================================================
;  Scripts : les choix de reponse et les points (ticket T18)
;
;  `choix TEXTE_xxx` : lance le texte (dialogue.asm affiche la question, les reponses et le curseur) et
;     attend qu'une reponse soit validee. Le numero (0, 1 ou 2) est range dans wDlgReponse. Si le texte
;     n'a pas de choix, la reponse reste 0.
;  `selon e0, e1 [, e2]` : saute a l'etiquette de la reponse choisie. Les etiquettes sont des adresses
;     de la banque du script (on ne change jamais de banque). Si la reponse n'a pas d'etiquette
;     (moins d'etiquettes que de reponses), le script continue juste derriere la table.
;  `points n` : ajoute n a wPointsMission (n peut etre 0) ; la somme s'arrete a 255.
;
;  POINTS DE LA MISSION EN COURS (pour l'appreciation, T19)
;     wPointsMission : un octet. LirePoints rend sa valeur dans A. InitPoints le remet a zero (au
;     demarrage ; T19 l'appellera aussi au debut de chaque mission). Rien ne s'affiche a l'ecran.
; ============================================================

SECTION "VariablesPoints", WRAM0
wPointsMission: ds 1    ; points d'attention gagnes dans la mission en cours

SECTION "ScriptChoix", ROM0

EXPORT wPointsMission, InitPoints, LirePoints, CmdChoix, CmdSelon, CmdPoints

; InitPoints : remet les points a zero. Modifie AF.
InitPoints:
    xor a
    ld [wPointsMission], a
    ret

; LirePoints : A = les points de la mission en cours.
LirePoints:
    ld a, [wPointsMission]
    ret

; choix : dw numero de texte. Comme `dire`, apres avoir remis la reponse a 0.
CmdChoix:
    xor a
    ld [wDlgReponse], a
    jp CmdDire

; selon : db n, puis n dw (adresses). Saute a l'adresse numero wDlgReponse.
CmdSelon:
    call ScriptOctet
    ld c, a                     ; C = nombre d'etiquettes
    ld hl, wScriptPtr
    ld a, [hli]
    ld h, [hl]
    ld l, a                     ; HL = debut de la table
    ld a, [wDlgReponse]
    cp c
    jr c, .etiquette            ; reponse < n : elle a son etiquette
    ld a, c                     ; sinon on saute toute la table et on continue derriere
    add a
    ld e, a
    ld d, 0
    add hl, de
    jr .range
.etiquette
    add a
    ld e, a
    ld d, 0
    add hl, de
    ld a, [hli]
    ld h, [hl]
    ld l, a                     ; HL = l'etiquette de la reponse
.range
    ld a, l
    ld [wScriptPtr], a
    ld a, h
    ld [wScriptPtr + 1], a
    and a                       ; retenue a 0 : on enchaine
    ret

; points : db n. wPointsMission = wPointsMission + n, plafonne a 255.
CmdPoints:
    call ScriptOctet
    ld b, a
    ld a, [wPointsMission]
    add b
    jr nc, .range
    ld a, 255
.range
    ld [wPointsMission], a
    and a                       ; retenue a 0
    ret
