"""BRUITAGES (25 novembre 2026) : onze bruitages doux de plus, et ou ils sonnent.

Ce que les tests MESURENT (rien n'est suppose) :
  - les donnees : chaque bruitage est court (60 images au plus, 120 pour BRUIT_FIN), sur la voie 2 ou 4, a un volume de depart
    raisonnable (10 sur 15 au plus), et la table n'a ni trou ni doublon ;
  - chaque branchement : un HOOK compte les appels de DemanderBruitage (le numero demande est lu dans le registre A) pendant une
    action du joueur. On verifie le NOMBRE d'appels pour UNE action : jamais un bruitage lance a chaque image ;
  - un bruitage lance pendant un autre ne plante pas, et chaque voie finit par se taire.
Aucun numero du jeu n'est recopie : tout est lu dans src/son.inc, src/script.inc, src/materiel.inc.
Le RENDU SONORE n'est pas juge ici (une machine ne l'entend pas) : voir les notes de src/bruitages.asm.
"""
import os

from outils import Jeu, RACINE, lire_constantes
from test_carnet_personnages import appeler
import test_choix as tch
import test_habitants as th
import test_donner_objet as tdo
import test_foot as tf
import test_karate as tk
import test_minijeux as tmj
import test_missions as tm
import test_mon_sac as tms
import test_scripts as ts
import test_son as tson
import test_textes as tt
import test_tresor as ttr

SRC = os.path.join(RACINE, "src")
SON = tson.SON
SC = lire_constantes(os.path.join(SRC, "script.inc"), r"SC_[A-Z]+")
ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
NOUVEAUX = ["BRUIT_PAS", "BRUIT_PORTE", "BRUIT_OBJET", "BRUIT_CURSEUR", "BRUIT_MISSION", "BRUIT_MJBON", "BRUIT_MJRATE",
            "BRUIT_PAROLE", "BRUIT_SAUVE", "BRUIT_FIN", "BRUIT_MUR"]
DUREE_MAX = 60           # images (1 seconde)
DUREE_MAX_FIN = 120      # images (2 secondes) : BRUIT_FIN seulement
VOLUME_MAX = 10          # volume de depart au plus (4 bits hauts de l'enveloppe, sur 15)


def n(nom):
    return SON[nom]


def compter(jeu):
    """Compte les appels de DemanderBruitage (banque 0). Rend la liste, qui grossit : le numero demande, dans l'ordre."""
    vus = []
    banque, adresse = jeu.symboles["DemanderBruitage"]
    jeu.pb.hook_register(banque, adresse, lambda _: vus.append(jeu.pb.register_file.A), None)
    return vus


def en_exploration():
    jeu = Jeu()
    jeu.attendre(180)
    assert jeu.lire("hEtat") == ETATS["ETAT_EXPLORATION"], "le jeu n'est pas en exploration au demarrage"
    return jeu


# ---------------------------------------------------------------- les donnees

def test_la_table_est_complete_et_les_numeros_se_suivent(v):
    """Les BRUIT_xxx vont de 0 a BRUIT_NB - 1 sans trou ni doublon, et les onze nouveaux y sont tous."""
    numeros = sorted(valeur for nom, valeur in SON.items() if nom.startswith("BRUIT_") and nom not in ("BRUIT_NB", "BRUIT_AUCUN"))
    v.verifier("les numeros vont de 0 a BRUIT_NB - 1, une seule fois chacun", numeros, list(range(n("BRUIT_NB"))))
    for nom in NOUVEAUX:
        v.verifier(f"{nom} est declare", nom in SON, True)
    v.verifier("BRUIT_AUCUN ne ressemble a aucun bruitage", n("BRUIT_AUCUN") >= n("BRUIT_NB"), True)


def test_chaque_bruitage_est_court_doux_et_sur_une_voie_de_bruitage(v):
    adresses = set()
    for nom in sorted(tson.NOMS.values()):
        numero = n(nom)
        voie, pas = tson.bruitage(numero)
        duree = tson.duree_totale(pas)
        limite = DUREE_MAX_FIN if nom == "BRUIT_FIN" else DUREE_MAX
        v.verifier(f"{nom} : voie 2 ou 4 (jamais la musique)", voie in tson.VOIES_BRUITAGES, True)
        v.verifier(f"{nom} : dure {duree} images, au plus {limite}", duree <= limite, True)
        volumes = [p[2] >> 4 for p in pas]
        v.verifier(f"{nom} : volume de depart {max(volumes)} sur 15, au plus {VOLUME_MAX}", max(volumes) <= VOLUME_MAX, True)
        v.verifier(f"{nom} : le volume ne MONTE jamais pendant le pas (bit 3 de l'enveloppe a 0 : il descend)",
                   all(p[2] & 0x08 == 0 for p in pas), True)
        adresses.add(tuple(map(tuple, pas)))
    v.verifier("aucun bruitage n'est la copie d'un autre", len(adresses), len(tson.NOMS))


def test_le_jingle_de_mission_est_plus_long_que_le_coffre_et_la_fin_que_tout(v):
    """Ce qui distingue les recompenses : la mission a plus de notes et dure plus que le coffre ; la fin dure le plus."""
    _, coffre = tson.bruitage(n("BRUIT_COFFRE"))
    _, mission = tson.bruitage(n("BRUIT_MISSION"))
    _, fin = tson.bruitage(n("BRUIT_FIN"))
    v.verifier("la mission a plus de notes que le coffre", len(mission) > len(coffre), True)
    v.verifier("la mission dure plus que le coffre", tson.duree_totale(mission) > tson.duree_totale(coffre), True)
    autres = [tson.duree_totale(tson.bruitage(n(nom))[1]) for nom in tson.NOMS.values() if nom != "BRUIT_FIN"]
    v.verifier("la fin dure plus que tous les autres", tson.duree_totale(fin) > max(autres), True)


# ---------------------------------------------------------------- les branchements : un geste = un nombre d'appels

def test_les_pas_sonnent_tous_les_16_pixels_et_jamais_a_chaque_image(v):
    jeu = en_exploration()
    vus = compter(jeu)
    total = 0
    for touche in ("down", "left", "up"):
        x0, y0 = jeu.position()
        vus.clear()
        jeu.tenir(touche, 64)
        x1, y1 = jeu.position()
        pixels = abs(x1 - x0) + abs(y1 - y0)
        attendu = pixels // 16
        v.verifier(f"{touche} : {pixels} pixels parcourus, {attendu} pas qui sonnent (un par 16 pixels), rien d'autre",
                   vus, [n("BRUIT_PAS")] * attendu)
        total += pixels
    v.verifier("on a bien marche (au moins 64 pixels en tout)", total >= 64, True)
    jeu.fin()


def test_marcher_vite_avec_b_sonne_aussi_un_pas_par_16_pixels(v):
    jeu = en_exploration()
    vus = compter(jeu)
    jeu.pb.button_press("b")
    x0, y0 = jeu.position()
    jeu.tenir("down", 30)
    jeu.pb.button_release("b")
    pixels = abs(jeu.position()[1] - y0)
    v.verifier(f"B tenu : {pixels} pixels, un pas par 16 pixels", vus, [n("BRUIT_PAS")] * (pixels // 16))
    v.verifier("B tenu : on a bien marche plus vite qu'un pixel par image", pixels > 30, True)
    jeu.fin()


def test_un_mur_fait_toc_une_fois_par_appui_jamais_en_continu(v):
    jeu = en_exploration()
    jeu.tenir("left", 200)                      # on va jusqu'au mur (la touche reste tenue : un seul appui)
    x = jeu.position()[0]
    vus = compter(jeu)
    jeu.tenir("left", 120)                      # un nouvel appui, TENU 120 images contre le mur
    v.verifier("on n'a pas bouge (mur)", jeu.position()[0], x)
    v.verifier("un appui contre un mur tenu 120 images : UN seul toc", vus, [n("BRUIT_MUR")])
    vus.clear()
    jeu.tenir("left", 3)
    jeu.tenir("left", 3)
    v.verifier("deux appuis courts : deux toc", vus, [n("BRUIT_MUR")] * 2)
    vus.clear()
    jeu.attendre(60)
    v.verifier("sans toucher la croix : aucun bruit", vus, [])
    jeu.fin()


def test_changer_d_ecran_fait_un_souffle_une_seule_fois(v):
    jeu = en_exploration()
    i0 = jeu.lire("wEcranNum")
    jeu.pb.memory[jeu.adresse("hJoueurX")] = 150          # tout contre le bord droit : le bord mene a l'ecran voisin
    jeu.pb.memory[jeu.adresse("hJoueurY")] = 78
    vus = compter(jeu)
    jeu.tenir("right", 20)
    jeu.attendre(80)
    v.verifier("un autre ecran est arrive", jeu.lire("wEcranNum") != i0, True)
    v.verifier("UN seul souffle pour UN changement d'ecran", vus.count(n("BRUIT_PORTE")), 1)
    v.verifier("rien d'autre que le souffle et d'eventuels pas", set(vus) <= {n("BRUIT_PORTE"), n("BRUIT_PAS")}, True)
    jeu.fin()


def test_parler_a_quelqu_un_fait_un_pop_et_la_conversation_n_en_refait_pas(v):
    script = ts.dire("essai_court") + [SC["SC_FIN"]]
    e = ts.Essai([th.entree(th.P_HABITANT, 9, 12, script=ts.ADR_ESSAI)], {ts.ADR_ESSAI: script})
    jeu = e.jeu
    vus = compter(jeu)
    ts.appuyer_a(jeu)
    ts.finir_script(jeu)
    v.verifier("une conversation : un seul pop (puis le « valider » de la boite), rien d'autre",
               (vus.count(n("BRUIT_PAROLE")), set(vus) <= {n("BRUIT_PAROLE"), n("BRUIT_VALIDER")}), (1, True))
    v.verifier("le pop vient AVANT le valider", vus[0], n("BRUIT_PAROLE"))
    e.fin()


def test_un_objet_donne_fait_un_tintement_une_fois_et_un_objet_deja_la_rien(v):
    objet = tdo.PORTAIL
    e = tch.essai_habitant(tm.octets(SC["SC_DONNEROBJET"], objet, SC["SC_DONNEROBJET"], objet, SC["SC_FIN"]))
    jeu = e.jeu
    vus = compter(jeu)
    ts.appuyer_a(jeu)
    v.verifier("l'objet est donne : le script a rendu la main avec sa boite", tdo.a_l_objet(jeu, objet), True)
    v.verifier("le tintement a sonne, une fois", vus.count(n("BRUIT_OBJET")), 1)
    v.verifier("le pop de la parole est parti aussi (on a parle a l'habitant)", vus.count(n("BRUIT_PAROLE")), 1)
    v.verifier("la suite du script a rendu la main a l'exploration", tdo.jouer(jeu, vus), True)
    v.verifier("donner DEUX FOIS le meme objet : toujours UN tintement", vus.count(n("BRUIT_OBJET")), 1)
    e.fin()


def test_le_curseur_d_un_choix_fait_un_tic_par_appui(v):
    jeu = tch.demarrer()
    tch.lancer(jeu, "essai_choix")
    tch.attendre_choix(jeu)
    vus = compter(jeu)
    tch.presser(jeu, "down")
    tch.presser(jeu, "down")
    tch.presser(jeu, "up")
    v.verifier("trois appuis haut/bas : trois tic", vus, [n("BRUIT_CURSEUR")] * 3)
    vus.clear()
    tch.presser(jeu, "left")
    tch.presser(jeu, "right")
    jeu.attendre(30)
    v.verifier("gauche et droite ne font aucun bruit", vus, [])
    tch.presser(jeu, "a")
    v.verifier("A valide : le « valider » sonne, une fois", vus, [n("BRUIT_VALIDER")])
    jeu.fin()


def test_sauver_fait_un_bruit_mais_pas_la_sauvegarde_automatique(v):
    jeu = en_exploration()
    vus = compter(jeu)
    appeler(jeu, "SauverPartie")
    jeu.attendre(30)
    v.verifier("SauverPartie (la sauvegarde automatique) ne fait AUCUN bruit", vus, [])
    jeu.fin()
    e = tch.essai_habitant(tm.octets(SC["SC_SAUVER"], SC["SC_FIN"]))
    vus = compter(e.jeu)
    ts.appuyer_a(e.jeu)
    ts.finir_script(e.jeu)
    v.verifier("la commande `sauver` : UN bruit de sauvegarde, une seule fois", vus.count(n("BRUIT_SAUVE")), 1)
    e.fin()


def test_la_fin_de_mission_fait_son_jingle_une_seule_fois(v):
    e = tch.essai_habitant(tm.octets(SC["SC_MISSION"], tm.M, SC["SC_POINTS"], 4, SC["SC_FINMISSION"], SC["SC_FIN"]))
    jeu = e.jeu
    vus = compter(jeu)
    ts.appuyer_a(jeu)
    tm.fermer_l_ecran(jeu)
    tm.jouer_jusqu_a_la_fin(jeu)
    v.verifier("la mission reussie : UN jingle sur tout l'ecran de fin", vus.count(n("BRUIT_MISSION")), 1)
    e.fin()


def test_l_ecran_du_tresor_fait_l_arpege_de_fin_une_seule_fois(v):
    jeu = tt.demarrer()
    ttr.poser(jeu, "ELEVE_AVENTURE_FINIE")
    vus = compter(jeu)
    r = appeler(jeu, "LancerTresor", limite=200)
    v.verifier("LancerTresor accepte", r["carry"], False)
    ttr.attendre_file_vide(jeu)
    jeu.attendre(120)
    v.verifier("l'ecran du tresor : UN seul arpege de fin", vus.count(n("BRUIT_FIN")), 1)
    jeu.fin()


def test_karate_un_coup_reussi_et_un_coup_rate(v):
    jeu = tmj.demarrer()
    tk.lancer_et_attendre(jeu)
    vus = compter(jeu)
    tk.coup_reussi(jeu)
    v.verifier("un coup reussi : un seul bruit, le bon", vus, [n("BRUIT_MJBON")])
    tk.attendre_pause_finie(jeu)
    vus.clear()
    tk.coup_rate(jeu)
    v.verifier("un coup rate : un seul bruit, le doux", vus, [n("BRUIT_MJRATE")])
    jeu.fin()


def test_foot_un_but_et_un_tir_arrete(v):
    jeu = tmj.demarrer()
    tf.lancer_et_attendre(jeu)
    vus = compter(jeu)
    tf.tirer(jeu)
    v.verifier("un but : un seul bruit, le bon", vus, [n("BRUIT_MJBON")])
    tf.fin_de_pause(jeu)
    vus.clear()
    tf.tirer(jeu, arrete=True)
    v.verifier("un tir arrete : un seul bruit, le doux", vus, [n("BRUIT_MJRATE")])
    jeu.fin()


def test_mon_sac_complet_fait_le_bruit_du_succes_une_fois(v):
    jeu = tmj.demarrer()
    tmj.ouvrir_le_jeu(jeu, tms.SAC_MJ)
    tmj.lancer(jeu, tms.SAC_MJ)
    tmj.attendre_phase(jeu, tmj.MJ["MJ_JEU"])
    tms.attendre_sac(jeu)
    vus = compter(jeu)
    tms.completer_le_sac(jeu)
    v.verifier("un sac complet : le bruit du succes, une fois (mettre des affaires ne sonne pas)", vus, [n("BRUIT_MJBON")])
    jeu.fin()


# ---------------------------------------------------------------- la cohabitation

def test_un_bruitage_lance_pendant_un_autre_ne_plante_pas(v):
    """Voie 2 pendant voie 2 (le dernier gagne), voie 4 pendant voie 2 (les deux sonnent), trois demandes dans une image :
    le jeu tourne, les voies se rendent, rien ne reste en attente."""
    jeu = en_exploration()
    for premier, second in (("BRUIT_MISSION", "BRUIT_CURSEUR"), ("BRUIT_FIN", "BRUIT_PAS"), ("BRUIT_PORTE", "BRUIT_MUR"),
                            ("BRUIT_COFFRE", "BRUIT_OBJET")):
        tson.demander(jeu, n(premier))
        jeu.attendre(3)
        tson.demander(jeu, n(second))
        longueur = max(tson.duree_totale(tson.bruitage(n(premier))[1]), tson.duree_totale(tson.bruitage(n(second))[1]))
        jeu.attendre(longueur + 20)
        v.verifier(f"{premier} puis {second} : plus aucune voie ne sonne", tson.voies_qui_sonnent(jeu), set())
        v.verifier(f"{premier} puis {second} : les deux emplacements sont libres",
                   (tson.libre(jeu, tson.SON["VOIE_NOTE"]), tson.libre(jeu, tson.SON["VOIE_BRUIT"])), (True, True))
        v.verifier(f"{premier} puis {second} : rien a faire a la fin d'image", jeu.lire("hSonTravail"), 0)
    x = jeu.position()[0]
    jeu.tenir("right", 8)
    v.verifier("le jeu tourne toujours : on marche", jeu.position()[0] != x, True)
    jeu.fin()
