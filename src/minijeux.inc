; ============================================================
;  Cadre commun des mini-jeux : les constantes (ticket T55)
;  Inclus par minijeux.asm et par le fichier de chaque mini-jeu (les tests lisent ces numeros ici).
;  Le fichier se garde lui-meme : un script de donnees/scripts/ qui veut le numero de son mini-jeu l'inclut (avant minijeux.asm).
; ============================================================
IF !DEF(MINIJEUX_INC)
DEF MINIJEUX_INC EQU 1

; la liste des mini-jeux : 14 (docs/v2/02-systemes-communs.md, 9.1 : 13, puis « Karate » et « Foot » ; l'essai de T55 est retire) ; chacun a un numero de 0 a MJ_NB - 1,
; qui est aussi sa place dans la sauvegarde (SVC_MINIJEUX : 9 octets = 16 bits « ouvert » + 14 records de 4 bits : MJ_NB 14 tient SANS octet de plus)
DEF MJ_NB       EQU 14
DEF MJ_RECORD_MAX EQU 15        ; un record tient sur 4 bits
; Le mini-jeu d'essai de T55 a ete retire quand « Foot » a pris la place 13 (la derniere : MJ_NB = 14 est le maximum de SVC_MINIJEUX). Un numero
; 14 ou plus demande un ticket de sauvegarde (un octet de plus, ASSERT MJ_NB <= 14 de minijeux.asm).

; une ligne de MiniJeuxTable (minijeux.asm) : 3 mots. Un mini-jeu sans routine d'arrivee (dw 0) n'existe pas encore :
; il ne s'ouvre jamais, meme si son bit « ouvert » est leve.
DEF MJ_E_ARRIVEE EQU 0          ; dw : routine appelee une fois, ecran ETEINT : elle dessine son decor
DEF MJ_E_TOUR    EQU 2          ; dw : routine appelee a chaque image tant qu'on joue : elle rend A = le score (0 a 15)
DEF MJ_E_TITRE   EQU 4          ; dw : le titre (octets de la police, fini par 0), ecrit en haut de l'ecran
DEF MJ_E_TAILLE  EQU 6

; les phases du cadre (wMjPhase), dans cet ordre
DEF MJ_SORTIE   EQU 0           ; fondu vers le blanc de l'ecran d'exploration
DEF MJ_CHARGE   EQU 1           ; ecran eteint : le cadre et le decor du mini-jeu sont dessines
DEF MJ_ENTREE   EQU 2           ; fondu depuis le blanc
DEF MJ_JEU      EQU 3           ; on joue (B quitte)
DEF MJ_FERME    EQU 4           ; le record est garde, fondu vers le blanc
DEF MJ_RECHARGE EQU 5           ; ecran eteint : l'ecran d'exploration revient
DEF MJ_REENTREE EQU 6           ; fondu depuis le blanc, puis la main a l'etat de retour

; l'ecran : 20 x 18 cases. Le cadre prend les rangees 0 et 17 et les colonnes 0 et 19 ; le mini-jeu a le milieu.
DEF MJ_RANGEE_TITRE   EQU 1
DEF MJ_JEU_RANGEE0    EQU 3     ; la zone du mini-jeu : rangees 3 a 13, colonnes 1 a 18
DEF MJ_JEU_RANGEE1    EQU 13
DEF MJ_RANGEE_RECORD  EQU 15
DEF MJ_RANGEE_INVITE  EQU 16
DEF MJ_COL_RECORD     EQU 13    ; colonne du nombre de « Record :  N » (deux cases)

; les palettes du decor de cet ecran (le jeu les refait toutes en revenant a l'exploration)
DEF MJ_PAL_INVITE EQU 6
DEF MJ_PAL_TEXTE  EQU 7         ; l'interface : cadre, titre, textes
DEF MJ_ATTR_TEXTE  EQU %00001000 | MJ_PAL_TEXTE     ; bit 3 : tuile de la banque video 1 (la police)
DEF MJ_ATTR_INVITE EQU %00001000 | MJ_PAL_INVITE

; la tuile du chiffre 0 ; les neuf autres suivent (la police les range dans l'ordre)
DEF MJ_CHIFFRE0 EQU CHARVAL("0")

; les vrais mini-jeux : leur place dans MiniJeuxTable (minijeux.asm). La place 0 reste vide (un test du cadre y verifie qu'un jeu
; sans routine d'arrivee se refuse) ; les mini-jeux d'aventure prennent la fin de la liste (10 a 13).
DEF MJ_SAC      EQU 10          ; C1 « Mon sac » (src/mon_sac.asm)
DEF MJ_RESPIRE  EQU 11          ; C2 « Je respire » (src/respire.asm)
DEF MJ_KARATE   EQU 12          ; « Karate » (src/karate.asm)
DEF MJ_FOOT     EQU 13          ; « Foot : tir au but » (src/foot.asm)
ENDC
