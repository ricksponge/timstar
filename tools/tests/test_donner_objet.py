"""T100 : la commande de script `donner_objet OBJET_xxx` (src/donner_objet.asm, SC_DONNEROBJET dans src/script.inc).

Ce qu'on verifie :
  - la commande ajoute l'objet a la collection (wCollObtenus), sans toucher aucun autre objet ;
  - UNE boite « Tu as recu un objet ! » (texte objet_recu) ; l'objet donne deux fois = un seul objet et une seule boite ;
  - un objet DEJA possede : rien ne se passe (aucune boite, le script file) ;
  - l'objet est garde dans la sauvegarde : on eteint apres la fin de mission, on rallume, il est la ;
  - la mission « Le bon chemin » donne l'autocollant « le portail » AUX VRAIES TOUCHES (pas avant la grille, pas deux fois) ;
  - la banque 0 garde ses 2 048 octets libres (test_budget) ; le numero de la commande est lu dans script.inc.
Aucun numero du jeu n'est recopie : la commande, les etats, les objets sont lus dans src/ et build/donnees/collection.inc.
Controle « on retire la ligne cle, le test echoue » : voir tools/orchestration/pr/T100.md (la ligne `donner_objet OBJET_EL_PORTAIL` de
Script_ChemGrille, et la ligne de TableCommandes).
"""
import os

from outils import RACINE, lire_constantes
import test_missions as tm
import test_paquet_a as pa
import test_reprise as trp
import test_sac_chemin as tsc
import test_scripts as ts
import test_visite as tv

SRC = os.path.join(RACINE, "src")
SC = lire_constantes(os.path.join(SRC, "script.inc"), r"SC_[A-Z]+")
ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
OBJETS = lire_constantes(os.path.join(RACINE, "build", "donnees", "collection.inc"), r"OBJET_[A-Z_0-9]+|COLL_NB")
PORTAIL = OBJETS["OBJET_EL_PORTAIL"]
COIN_CALME = OBJETS["OBJET_EL_COIN_CALME"]


def objet(nom):
    """OBJETS2 : le numero d'un objet, lu dans build/donnees/collection.inc (jamais recopie). Ex. objet("OBJET_EL_AFFICHE")."""
    return OBJETS[nom]


def a_l_objet(jeu, numero):
    return bool(jeu.pb.memory[jeu.adresse("wCollObtenus") + numero // 8] >> (numero % 8) & 1)


def tous_les_objets(jeu):
    base = jeu.adresse("wCollObtenus")
    return [n for n in range(256) if jeu.pb.memory[base + n // 8] >> (n % 8) & 1]


def compter_les_boites(jeu):
    """Compte les appels de LancerTexte (une boite de dialogue = un appel). Rend la liste, qui grossit."""
    appels = []
    banque, adresse = jeu.symboles["LancerTexte"]
    jeu.pb.hook_register(banque, adresse, lambda _: appels.append(1), None)
    return appels


def jouer(jeu, appels, limite=60):
    """Fait defiler le script avec A jusqu'a l'exploration. Attend un ETAT, jamais un nombre d'images au juge."""
    for _ in range(limite):
        if jeu.lire("hEtat") == ETATS["ETAT_EXPLORATION"]:
            return True
        jeu.attendre(15)
        ts.appuyer_a(jeu, 2)
    return jeu.lire("hEtat") == ETATS["ETAT_EXPLORATION"]


def test_le_numero_de_la_commande_est_lu_a_la_source(v):
    v.verifier("la commande existe dans script.inc", "SC_DONNEROBJET" in SC, True)
    v.verifier("elle est dans la table : SC_NB la compte", SC["SC_DONNEROBJET"] < SC["SC_NB"], True)
    v.verifier("les deux objets de la mission existent dans la collection", PORTAIL != COIN_CALME and PORTAIL < OBJETS["COLL_NB"], True)


def test_donner_deux_fois_donne_un_seul_objet_et_une_seule_boite(v):
    e = tm.essai(SC["SC_DONNEROBJET"], PORTAIL, SC["SC_DONNEROBJET"], PORTAIL, SC["SC_FIN"])
    jeu = e.jeu
    # le premier appui sur A (dans essai) a lance le script : la commande a deja parle
    avant = [n for n in tous_les_objets(jeu) if n != PORTAIL]
    boites = jeu.lire("hEtat")
    v.verifier("l'objet est dans la collection", a_l_objet(jeu, PORTAIL), True)
    v.verifier("la boite est a l'ecran (le script a rendu la main)", boites != ETATS["ETAT_EXPLORATION"], True)
    appels = compter_les_boites(jeu)
    v.verifier("on ferme la boite : le script finit (la seconde commande ne montre rien)", jouer(jeu, appels), True)
    v.verifier("aucune seconde boite", len(appels), 0)
    v.verifier("un seul objet de plus, aucun autre n'a bouge", tous_les_objets(jeu), sorted(set(avant) | {PORTAIL}))
    jeu.fin()


def test_un_objet_deja_possede_ne_fait_rien(v):
    e = tm.essai(SC["SC_FIN"])          # un jeu pret, script vide : on pose l'objet a la main puis on lance la commande
    jeu = e.jeu
    jeu.pb.memory[jeu.adresse("wCollObtenus") + PORTAIL // 8] |= 1 << (PORTAIL % 8)
    avant = tous_les_objets(jeu)
    adr = jeu.adresse("wCoffreTampon")
    for k, o in enumerate([SC["SC_DONNEROBJET"], PORTAIL, SC["SC_FIN"]]):
        jeu.pb.memory[adr + k] = o
    from test_ecran import appeler
    appels = compter_les_boites(jeu)
    appeler(jeu, "LancerScript", A=1, HL=adr)
    for _ in range(40):
        jeu.attendre(1)
        if jeu.lire("hEtat") == ETATS["ETAT_EXPLORATION"]:
            break
    v.verifier("le script file jusqu'a l'exploration, sans boite", (jeu.lire("hEtat"), len(appels)), (ETATS["ETAT_EXPLORATION"], 0))
    v.verifier("la collection n'a pas change", tous_les_objets(jeu), avant)
    jeu.fin()


def test_l_objet_est_garde_dans_la_sauvegarde(v):
    e = tm.essai(SC["SC_MISSION"], tm_M1(), SC["SC_POINTS"], 4, SC["SC_DONNEROBJET"], PORTAIL, SC["SC_FINMISSION"], SC["SC_FIN"])
    jeu = e.jeu
    v.verifier("avant la fin de mission : l'objet est donne", a_l_objet(jeu, PORTAIL), True)
    for _ in range(60):                       # on ferme la boite « Tu as recu un objet ! » jusqu'a l'ecran de fin
        if jeu.lire("hEtat") == ETATS["ETAT_FIN_MISSION"]:
            break
        jeu.attendre(15)
        ts.appuyer_a(jeu, 2)
    trp.attente_du_bilan(jeu)
    ram = jeu.eteindre()
    jeu2 = trp.rallumer(ram)
    v.verifier("apres extinction et reprise : l'objet est toujours la", a_l_objet(jeu2, PORTAIL), True)
    v.verifier("... et lui seul (aucun autre objet invente)", tous_les_objets(jeu2), [PORTAIL])
    jeu2.fin()


def tm_M1():
    import test_episodes as te
    return te.M1


def test_le_bon_chemin_donne_le_portail_aux_vraies_touches(v):
    M = pa.mission("le_bon_chemin")
    jeu = pa.debut(*tsc.DEPART_PAPA[:1], 9, 9)
    v.verifier("avant la mission : pas d'autocollant", a_l_objet(jeu, PORTAIL), False)
    jeu, j = tsc.partir(tsc.DEPART_PAPA, jeu)
    v.verifier("le depart ne donne rien", a_l_objet(jeu, PORTAIL), False)
    j = tsc.le_chemin(v, M, jeu, "chemin")
    v.verifier("la grille : le mot de la fin, puis « Tu as recu un objet ! »", tv.commence_par(j, "chemin_grille", "objet_recu"), [])
    v.verifier("l'autocollant « le portail » est dans la collection", a_l_objet(jeu, PORTAIL), True)
    apres = tous_les_objets(jeu)      # (le coffre de fin de mission a pu en ajouter un autre : il est tire au hasard)
    j = tv.lire_a(jeu, tsc.GRILLE, tv_haut())
    v.verifier("relire la grille : un mot simple, pas de seconde boite", tv.commence_par(j, "chemin_grille_libre"), [])
    v.verifier("rien de plus apres avoir relu la grille", tous_les_objets(jeu), apres)
    jeu.fin()


def tv_haut():
    import test_college as tc
    return tc.HAUT
