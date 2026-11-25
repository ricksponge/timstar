; ============================================================
;  T100 : la commande de script `donner_objet OBJET_xxx` (SC_DONNEROBJET, script.inc)
;
;  CONTRAT
;    Entree  : un octet de parametre dans le script = le numero de l'objet (OBJET_<ID> de build/donnees/collection.inc, lu a la source :
;              jamais ecrit en dur ; le numero d'un objet est son rang dans donnees/collection/objets.txt).
;    Effet   : l'objet est marque obtenu dans wCollObtenus (la collection, commune aux quatre heros : le bit est celui de l'objet, quel que
;              soit le heros joue ; elle est dans la sauvegarde, SVC_COLLECTION). S'il est DEJA obtenu : rien ne se passe, aucune boite.
;    Retour visible : UNE boite de dialogue, texte commun `objet_recu` (donnees/textes/objet.txt) : « Tu as recu un objet ! ». Pas de nom
;              d'objet dans la boite (un texte par objet couterait un texte de plus par objet donne : decision de T100, la plus legere ;
;              le nom se lit dans la page Collection du carnet).
;    Sortie  : retenue 1 (rendre la main) quand la boite est montree, comme `dire` ; retenue 0 sinon. Le script reprend a la fermeture.
;    Sauvegarde : la commande ne sauve pas. Mettre `donner_objet` AVANT `fin_mission` (SauverFinMission) ou avant `sauver`.
;    Laisse derriere elle : rien d'autre que le bit de l'objet et la boite.
;  Banque 0 : elle lit son parametre dans la banque du script, elle reste donc ici (CmdMission, CmdSon font de meme). Une trentaine d'octets.
; ============================================================

SECTION "DonnerObjet_moteur", ROM0

EXPORT CmdDonnerObjet

; CmdDonnerObjet : retenue 1 = une boite est a l'ecran ; retenue 0 = suite. Modifie tout.
CmdDonnerObjet:
    call ScriptOctet            ; a = le numero de l'objet
    ld d, a
    call CollObtenu             ; NZ = deja obtenu (modifie AF, BC, HL)
    jr nz, .rien
    ld a, d
    call CollMarquer
    ld a, BRUIT_OBJET           ; BRUITAGES : un tintement, une seule fois par objet (un objet deja obtenu sort plus haut, sans bruit)
    call DemanderBruitage
    ld bc, TEXTE_OBJET_RECU
    call LancerTexte
    jr c, .rien                 ; texte inconnu : l'objet est donne quand meme, on passe a la suite
    ld a, ETAT_SCRIPT
    ldh [hEtat], a              ; LancerTexte a pose ETAT_DIALOGUE : le script reste le chef
    ld a, SCA_TEXTE
    ld [wScriptAttente], a
    scf
    ret
.rien
    and a                       ; retenue 0
    ret
