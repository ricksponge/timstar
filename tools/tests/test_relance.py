"""RELANCE : la commande de script `relance .etiquette` (src/relance.asm, SC_RELANCE dans src/script.inc).

Idee de l'auteur : si le joueur revient 3 fois de suite voir la meme personne SANS avoir avance, le jeu donne un indice (un cadeau).
La mission « Cahier oublie » est le seul exemple reel (donnees/scripts/cahier_oublie.asm) : Mme Chartier, a l'etape 2. Chaque fois qu'on
lui repond « Je vois Octave » sans aller le voir, on n'avance pas. Les deux premieres fois : la question seule. La troisieme : le conseil
(`cahier_indice`) AVANT la question, qui reste posee (on ne bloque jamais).

Ce qu'on verifie : le numero et la table ; passages 1 et 2 sans indice, 3 avec ; le compteur ne depasse pas 3 et l'indice reste donne ;
la mission peut toujours se finir apres l'indice ; avancer (etape, fin_mission), commencer une mission et changer d'ecran remettent le
compteur a zero. Aucun numero du jeu n'est recopie : la commande est lue dans src/script.inc, le compteur dans le fichier .sym.
"""
import os

from outils import RACINE, lire_constantes, lire_symboles
import test_college as tc
import test_paquet_a as pa
import test_socle as tso
import test_visite as tv

SC = lire_constantes(os.path.join(RACINE, "src", "script.inc"), r"SC_[A-Z]+")
RELANCE = lire_constantes(os.path.join(RACINE, "src", "relance.asm"), r"RELANCE_SEUIL")["RELANCE_SEUIL"]
CHARTIER, OCTAVE = pa.CHARTIER, pa.OCTAVE
QUESTION = "cahier_chartier_question"


def compteur(jeu):
    return jeu.lire("wRelance")


def revenir(jeu):
    """Un retour vers Mme Chartier : on choisit « Je vois Octave » (reponse 1), qui n'avance a rien."""
    return tv.parler_a(jeu, CHARTIER, reponses=[1])


def mission_commencee():
    """Un jeu neuf, la mission « Cahier oublie » commencee (etape 2) : Mme Chartier a dit sa premiere phrase."""
    jeu = pa.debut("MOU_10", 9, 15)
    tv.parler_a(jeu, CHARTIER)
    assert pa.etat(jeu, pa.mission("cahier_oublie")) == 2
    return jeu


def test_la_commande_est_a_sa_place_dans_la_table(v):
    sym = lire_symboles()
    table = sym["TableCommandes"][1]
    lu = tso.octets_rom0(table, 2 * SC["SC_NB"])
    n = SC["SC_RELANCE"]
    v.verifier("SC_RELANCE : la table pointe vers CmdRelance", lu[2 * n] | (lu[2 * n + 1] << 8), sym["CmdRelance"][1])
    v.verifier("SC_RELANCE est la derniere commande (SC_NB = SC_RELANCE + 1)", SC["SC_NB"], n + 1)
    v.verifier("le seuil est 3", RELANCE, 3)
    v.verifier("wRelance existe dans le fichier .sym", "wRelance" in sym, True)


def test_le_troisieme_retour_donne_l_indice_et_la_mission_se_finit_quand_meme(v):
    M = pa.mission("cahier_oublie")
    jeu = mission_commencee()
    v.verifier("la mission vient de commencer : compteur a zero", compteur(jeu), 0)
    j = revenir(jeu)
    v.verifier("1er retour : la question seule, pas d'indice", tv.commence_par(j, QUESTION, "cahier_vers_octave"), [])
    v.verifier("... compteur a 1", compteur(jeu), 1)
    j = revenir(jeu)
    v.verifier("2e retour : la question seule, pas d'indice", tv.commence_par(j, QUESTION, "cahier_vers_octave"), [])
    v.verifier("... compteur a 2", compteur(jeu), 2)
    j = revenir(jeu)
    v.verifier("3e retour : l'indice, PUIS la question", tv.commence_par(j, "cahier_indice", QUESTION, "cahier_vers_octave"), [])
    v.verifier("... compteur a 3", compteur(jeu), RELANCE)
    j = revenir(jeu)
    v.verifier("4e retour : l'indice reste donne", tv.commence_par(j, "cahier_indice", QUESTION, "cahier_vers_octave"), [])
    j = revenir(jeu)
    v.verifier("5e retour : encore l'indice, le compteur ne deborde pas", (compteur(jeu), tv.commence_par(j, "cahier_indice", QUESTION, "cahier_vers_octave")), (RELANCE, []))
    v.verifier("rien n'a avance : toujours l'etape 2, un seul point", (pa.etat(jeu, M), jeu.lire("wPointsMission")), (2, 1))
    j = tv.parler_a(jeu, CHARTIER, reponses=[0])
    v.verifier("apres l'indice, on peut encore repondre : « Pas de cahier » finit la mission", tv.commence_par(j, "cahier_indice", QUESTION, "cahier_main", "cahier_retenir"), [])
    v.verifier("mission finie, niveau 3", (pa.etat(jeu, M), pa.niveau(jeu, M)), (tv.tm.FINIE, 3))
    v.verifier("finir la mission remet le compteur a zero", compteur(jeu), 0)
    jeu.fin()


def test_avancer_remet_le_compteur_a_zero(v):
    M = pa.mission("cahier_oublie")
    jeu = mission_commencee()
    revenir(jeu)
    revenir(jeu)
    v.verifier("deux retours : compteur a 2", compteur(jeu), 2)
    j = tv.parler_a(jeu, OCTAVE)
    v.verifier("on va voir Octave (il donne une feuille) : etape 3", (tv.commence_par(j, "cahier_octave_aide"), pa.etat(jeu, M)), ([], 3))
    v.verifier("`etape` a remis le compteur a zero", compteur(jeu), 0)
    jeu.fin()


def test_commencer_une_mission_et_changer_d_ecran_remettent_le_compteur_a_zero(v):
    jeu = pa.debut("MOU_10", 9, 15)
    jeu.pb.memory[jeu.adresse("wRelance")] = 2          # preparation : un compteur resté a 2 d'un autre endroit
    tv.parler_a(jeu, CHARTIER)                          # `mission` commence : etape 1 puis 2
    v.verifier("`mission` remet le compteur a zero", compteur(jeu), 0)
    jeu.pb.memory[jeu.adresse("wRelance")] = 2
    tc.aller_dans(jeu, "MOU_10", 9, 15)                 # une vraie transition : ChargerEcran
    v.verifier("changer d'ecran remet le compteur a zero", compteur(jeu), 0)
    j = revenir(jeu)
    v.verifier("apres le changement d'ecran, le 1er retour ne donne pas l'indice", tv.commence_par(j, QUESTION, "cahier_vers_octave"), [])
    jeu.fin()
