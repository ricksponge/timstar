; ============================================================
;  Carnet, page 6 Personnages (changer, garder, options, effacer) (ticket T40)
;  Chantier K (carnet). Charpente posee par T39 : la page est branchee dans TablePagesCarnet
;  (carnet.asm) et sait afficher SON TITRE. Son CONTENU est le travail de T40.
;
;  Il est deja inclus par main.asm : le ticket qui le remplit change le CONTENU des routines (et ajoute les
;  siennes), sans toucher a main.asm, boucle.asm ni materiel.inc, qui sont geles pour tout le jalon 2.
;  Ses variables : une SECTION a lui, a la fin de ce fichier (jamais dans variables.inc). Ses constantes : un
;  fichier .inc a lui, inclus d'ici et de nulle part ailleurs.
;  Ses etiquettes : les lister dans un EXPORT (sans cela rgbasm ne les met pas dans le fichier .sym si rien ne les appelle).
;  Nommer ses sections ROM CarnetPage6_xxx (par exemple CarnetPage6_banque0) : tools/budget.py les reconnait ainsi.
;  Si le contenu devient gros, son corps peut vivre en banque BANQUE_CARNET (21, vide aujourd'hui) :
;  la routine ci-dessous reste en banque 0 et appelle le corps avec AppelLointain (a = banque, hl = routine).
;
;  CE QUE LA CHARPENTE A DEJA DESSINE quand la routine est appelee (ne pas le refaire) :
;    - le cadre et le fond blanc (CarnetFond) ;
;    - en rangee 17 : « B Fermer » (colonne 1) et « n/6 » (colonne 12) (CarnetReperes).
;  CE QUE LA ROUTINE ECRIT : son titre en rangee 0 colonne 1, puis son contenu dans les rangees 1 a 16.
;  La macro CTEXTE (carnet.asm) ecrit un texte : CTEXTE <texte>, <colonne>, <rangee>.
; ============================================================

SECTION "CarnetPage6_banque0", ROM0

EXPORT CarnetPage6, CarnetPage6Touches

; CarnetPage6 : la page « Personnages ».
;   Entree : le tampon wCarnetImage vient d'etre rempli par CarnetFond et CarnetReperes ; wCarnetPage = CARNET_PAGE_PERSONNAGES.
;   Sortie : retour avec ret ; modifie tout ; ecrit seulement dans wCarnetImage (jamais en memoire video).
;   PROVISOIRE T40 : composer la page Personnages. Vide : le titre seul.
CarnetPage6:
    CTEXTE TxtTitrePage6, 1, 0
    ret

; CarnetPage6Touches : les touches de la page « Personnages » (le crochet est de T48, carnet.asm : CarnetTouchesPage).
;   Entree : hTouchesNouvelles. Sortie : retenue 1 = touche prise par la page (le carnet recompose et renvoie la page) ;
;   retenue 0 = elle est pour le carnet (B, Start, gauche, droite). Modifie tout.
;   PROVISOIRE T40 : vide, elle ne prend rien.
CarnetPage6Touches:
    and a                       ; retenue 0
    ret

TxtTitrePage6:  db " Personnages ", 0
