; ============================================================
;  Toutes les variables du jeu
; ============================================================

; --- memoire rapide (HRAM, $FF80-$FFFE) ---
SECTION "Variables", HRAM
hVBlank:          ds 1   ; passe a 1 a chaque fin d'image (levee par l'interruption)
hEtat:            ds 1   ; etat du jeu (ETAT_...)
hJoueurX:         ds 1   ; position du gendarme
hJoueurY:         ds 1
hTouches:          ds 1  ; touches tenues (bits TOUCHE_...)
hTouchesNouvelles: ds 1  ; touches enfoncees a cette image seulement
hDirection:       ds 1   ; ou regarde le gendarme (DIR_BAS, DIR_HAUT, DIR_GAUCHE, DIR_DROITE)
hImage:           ds 1   ; image d'animation : 0 = immobile, 1 et 2 = les deux images de marche
hAnim:            ds 1   ; compteur de pas (0-15) : un pas = 8 pixels parcourus
hBanque:          ds 1   ; numero de la banque de ROM visible en $4000-$7FFF
hDemo:            ds 1   ; rempli par la routine de demonstration de la banque 1
; --- file d'ecritures video et palettes (voir video.asm) ---
hFileLec:         ds 1   ; file : place de la prochaine case a ecrire (en octets, 0-252, multiple de 4)
hFileEcr:         ds 1   ; file : place libre ou le jeu depose la prochaine demande
hFileNb:          ds 1   ; nombre de cases videes a cette image (travail de la fin d'image)
hPalettes:        ds 1   ; 1 = « envoyer les palettes a la prochaine fin d'image »
hSauvePile:       ds 2   ; pile du processeur, mise de cote pendant le vidage de la file
; --- SautLointain (banques.asm, T62) : cases de travail, jamais lues entre deux appels ---
hSautA:           ds 1   ; A, mis de cote
hSautB:           ds 1   ; la banque ou l'on saute
hSautCible:       ds 2   ; l'adresse ou l'on saute
hSautHL:          ds 2   ; HL, mis de cote

; --- memoire de travail (WRAM, $C000-) ---
; Copie de travail de la table des personnages : on la remplit pendant le
; calcul, et l'interruption de fin d'image la recopie vers $FE00.
; Elle doit commencer sur une adresse ronde ($xx00) pour le transfert rapide.
SECTION "TableFantome", WRAM0, ALIGN[8]
wOAM: ds OAM_TAILLE
wOAMFin:

; La file d'ecritures video : un anneau de 64 places de 4 octets (256 octets),
; pose sur une page entiere pour que les places reviennent a 0 toutes seules.
; Une place = adresse basse, adresse haute, numero de tuile, attribut.
; Juste derriere : un MIROIR des 32 premieres places (128 octets). Il permet
; a la fin d'image de lire 32 places d'affilee meme si elles passent la fin
; de l'anneau, sans test (voir video.asm).
SECTION "FileVideo", WRAM0, ALIGN[8]
wFile:        ds 256
wFileMiroir:  ds 128

; Copie de travail des palettes : 8 palettes x 4 couleurs x 2 octets = 64 octets
; chacune. Le jeu les change ici, puis demande l'envoi (DemanderPalettes).
SECTION "Palettes", WRAM0
wPalDecor:    ds 64
wPalPersos:   ds 64
