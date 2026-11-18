"""T63 : le plafond de missions passe de 25 a 40 (MISSIONS_MAX, src/script.inc et tools/missions.py).

 - L'outil accepte 40 missions (numeros 0 a MISSIONS_MAX - 1) et refuse la 41e (numero MISSIONS_MAX).
 - Les deux tables de missions tiennent dans la sauvegarde SANS la faire grandir (SVP_ETAPES + SVP_APPRECIATIONS).
 - Une mission de numero 39 (donnees/missions/essai39.txt) se joue, se finit, est sauvee et relue apres extinction,
   et les 39 autres places ne bougent pas (en particulier la derniere place des etapes ne deborde pas sur les niveaux).
Aucun numero du jeu n'est recopie : MISSIONS_MAX, octets de sauvegarde et commandes sont lus dans src/.
"""
import os

from outils import RACINE, Jeu, lire_constantes
import test_missions as tm
import test_changement as tc

SRC = os.path.join(RACINE, "src")
_SC = lire_constantes(os.path.join(SRC, "script.inc"), r"SC_[A-Z]+|MISSION_FINIE|MISSIONS_MAX")
MAX = _SC["MISSIONS_MAX"]
DERNIERE = MAX - 1
SV = lire_constantes(os.path.join(SRC, "sauvegarde.inc"), r"SV[CP]_[A-Z_]+|SAUVE_[A-Z_]+")


def une_mission(numero):
    return (f"[m{numero}]\nnumero {numero}\ntitre Titre {numero}\npoints 4\nseuils 2 3\nscript Machin\netape 1 Premiere\n"
            "bilan 3 trois\nbilan 2 deux\nbilan 1 un\n")


def test_l_outil_accepte_le_plafond_et_refuse_la_suivante(v):
    tout = "".join(une_mission(n) for n in range(MAX))
    v.verifier("le plafond est 40 (decision du jalon 2)", MAX, 40)
    v.verifier(f"{MAX} missions, numeros 0 a {DERNIERE} : acceptees", [m.numero for m in tm.lire(tout)], list(range(MAX)))
    tm.refus(v, f"la {MAX + 1}e mission (numero {MAX})", tout + une_mission(MAX), "numéro", f"0 à {DERNIERE}")


def test_les_deux_tables_tiennent_dans_le_bloc_sans_le_faire_grandir(v):
    v.verifier("etapes puis niveaux : 2 x MISSIONS_MAX octets = SVP_ETAPES + SVP_APPRECIATIONS",
               2 * MAX, SV["SVP_EPISODES"] - SV["SVP_ETAPES"])
    v.verifier("le bloc d'un personnage ne grandit pas (158 octets, 744 par copie)", (SV["SVP_TAILLE"], SV["SAUVE_TAILLE"]), (158, 744))


def table(jeu, nom):
    return [jeu.pb.memory[jeu.adresse(nom) + i] for i in range(MAX)]


def test_une_mission_39_se_joue_se_finit_et_est_relue_apres_extinction(v):
    m = tm.numero_mission("derniere_place")
    v.verifier("la mission d'essai est a la derniere place", m, DERNIERE)
    # 1. elle commence : en cours, etape 2, rangee a la place 39
    e = tm.essai(_SC["SC_MISSION"], m, _SC["SC_ETAPE"], 1, _SC["SC_FIN"])
    e.jeu.attendre(20)
    v.verifier("la mission 39 est en cours, etape 1 (wMissionEtapes[39])",
               (e.jeu.lire("wMissionEnCours"), tm.lire_tab(e.jeu, "wMissionEtapes", m)), (m, 1))
    e.fin()
    # 2. elle se joue jusqu'au bout : fin_mission, ecran de fin, coffre, retour a l'exploration
    e = tm.essai(_SC["SC_MISSION"], m, _SC["SC_ETAPE"], 1, _SC["SC_POINTS"], 4, _SC["SC_FINMISSION"], _SC["SC_FIN"])
    jeu = e.jeu
    tm.jouer_jusqu_a_la_fin(jeu)
    v.verifier("finie : etape = MISSION_FINIE a la place 39", tm.lire_tab(jeu, "wMissionEtapes", m), _SC["MISSION_FINIE"])
    v.verifier("finie : niveau 3 (4 points) a la place 39", tm.lire_tab(jeu, "wMissionNiveaux", m), 3)
    etapes, niveaux = table(jeu, "wMissionEtapes"), table(jeu, "wMissionNiveaux")
    v.verifier("les 39 autres etapes et niveaux sont a zero (une table ne deborde pas sur l'autre)",
               (etapes[:m] + niveaux[:m]), [0] * (2 * m))
    # 3. changer de personnage range les tables dans la sauvegarde (SauverPartie seule ne les range pas : PROVISOIRE T37)
    tc.changer_vers(jeu, tc.ROUXY)
    v.verifier("Rouxy a des tables vides", (table(jeu, "wMissionEtapes"), table(jeu, "wMissionNiveaux")), ([0] * MAX, [0] * MAX))
    ram = jeu.eteindre()
    copie = SV["SAUVE_COPIE_A"] - 0xA000
    bloc = copie + SV["SVC_TAILLE"] + tc.GENDARME * SV["SVP_TAILLE"]
    v.verifier("dans la cartouche : etape 39, niveau 39 (ranges apres les 40 etapes) et dernier octet avant SVP_EPISODES",
               (ram[bloc + SV["SVP_ETAPES"] + m], ram[bloc + SV["SVP_ETAPES"] + MAX + m], ram[bloc + SV["SVP_EPISODES"] - 1]),
               (_SC["MISSION_FINIE"], 3, 3))
    # 4. la console est rallumee : Rouxy est la ; on rejoue le gendarme, qui est RELU depuis la cartouche
    jeu2 = Jeu(ram=ram)
    jeu2.attendre(200)
    v.verifier("apres extinction : c'est Rouxy qui est joue", jeu2.lire("wHerosJoue"), tc.ROUXY)
    tc.changer_vers(jeu2, tc.GENDARME)
    v.verifier("le gendarme relu : l'etape de la mission 39", table(jeu2, "wMissionEtapes"), etapes)
    v.verifier("le gendarme relu : son niveau", table(jeu2, "wMissionNiveaux"), niveaux)
    jeu2.fin()
