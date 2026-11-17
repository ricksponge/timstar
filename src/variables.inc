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
hBanque:          ds 1   ; numero de la banque de ROM visible en $4000-$7FFF
hDemo:            ds 1   ; rempli par la routine de demonstration de la banque 1

; --- memoire de travail (WRAM, $C000-) ---
; Copie de travail de la table des personnages : on la remplit pendant le
; calcul, et l'interruption de fin d'image la recopie vers $FE00.
; Elle doit commencer sur une adresse ronde ($xx00) pour le transfert rapide.
SECTION "TableFantome", WRAM0, ALIGN[8]
wOAM: ds OAM_TAILLE
wOAMFin:
