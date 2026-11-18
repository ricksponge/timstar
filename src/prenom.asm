; ============================================================
;  Il n'y a PAS de saisie du prenom (ticket T34 abandonne : les prenoms sont fixes, decision de l'auteur ; T66).
;  Ce fichier ne garde qu'une routine VIDE, EtatPrenom, parce que la table des etats (TableEtats, boucle.asm, gelee pour tout
;  le jalon 2) la cite pour ETAT_PRENOM (numero 8, materiel.inc). Rien ne met jamais le jeu dans cet etat. Le jour ou la
;  table des etats sera degelee, on retirera ce fichier, son include dans main.asm et ETAT_PRENOM.
;  Nommer ses sections ROM Prenom_xxx : tools/budget.py les reconnait ainsi.
; ============================================================

SECTION "Prenom_banque0", ROM0

EXPORT EtatPrenom

; EtatPrenom : l'etat ETAT_PRENOM. Personne n'y entre ; si cela arrivait, il rend la main tout de suite.
;   Entree : aucune (appelee une fois par image tant que l'etat est actif, par EtatCourant).
;   Sortie : retour avec ret.
EtatPrenom:
    ret
