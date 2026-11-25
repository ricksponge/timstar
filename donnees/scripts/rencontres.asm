; ============================================================
;  Petites rencontres (decision de l'auteur du 25 novembre 2026) : Timothee croise son papa et sa maman sur la carte.
;  Un court echange, REPETABLE : aucun drapeau, aucune mission, aucun objet, aucune commande nouvelle.
;  Textes : donnees/textes/rencontres.txt. Ecrans : MOU-03 (papa, rue du college), MOU-02 (maman, le square).
;  Rouxy a deja sa rencontre au parc : Script_ParcRouxy (donnees/scripts/avec_rouxy.asm).
; ============================================================

SECTION "ScriptsRencontres", ROMX, BANK[BANQUE_SCRIPTS_SUITE]

Script_RencontrePapa:
    dire TEXTE_RENCONTRE_PAPA
    dire TEXTE_RENCONTRE_PAPA_RE
    fin

Script_RencontreMaman:
    dire TEXTE_RENCONTRE_MAMAN
    dire TEXTE_RENCONTRE_MAMAN_RE
    fin
