"""T98 : un personnage, plusieurs missions (docs/v2/42-un-personnage-plusieurs-missions.md).

Un personnage n'a qu'UN script dans son fichier d'ecran : son AIGUILLAGE (donnees/scripts/perso_karim.asm, perso_lila.asm), qui lit l'etat des
missions (drapeaux « pris » et « fini ») et passe la main au script de la bonne. Les scripts des missions ne se connaissent pas.

Ici, une DEMONSTRATION AUX VRAIES TOUCHES (meme pilote que test_paquet_a.py : le heros marche, parle avec A, repond avec bas / A) :
  - Karim sert deux missions dans la MEME partie : « Oser demander », puis « Cinq lieux » (la visite), puis il redevient le Karim ordinaire ;
  - Lila de meme : « Le premier plateau », puis « Cinq lieux ».
On verifie aussi que l'ecran nomme bien l'aiguillage, que l'outil des missions refuse un titre de plus de 16 caracteres (T98 : la limite du
carnet) et que l'aiguillage ne coute rien en banque 0.
Le controle « on retire la ligne cle, le test echoue » : la ligne `aiguiller DR_VISITE_LIEUX_PRIS ...` de l'aiguillage de Karim (voir
tools/orchestration/pr/T98.md : mesure faite a la main, avant et apres).
Aucun numero n'est recopie : missions, drapeaux, etats sont lus dans build/donnees et dans les sources.
"""
import os
import re

from outils import RACINE
import test_college as tc
import test_missions as tm
import test_paquet_a as pa
import test_visite as tv

FINIE = tm.FINIE
KARIM, LILA = tv.KARIM, tv.LILA


def poser_en_cours(jeu, m):
    """Cinq lieux est en cours : comme apres Malo (drapeau « pris » leve, la mission est la mission en cours, etape 1)."""
    tc.fixer(jeu, "visite_lieux_pris")
    mem = jeu.pb.memory
    mem[jeu.adresse("wMissionEnCours")] = m
    mem[jeu.adresse("wMissionEtapes") + m] = 1


def finir(jeu, m, drapeau):
    tc.fixer(jeu, drapeau)
    jeu.pb.memory[jeu.adresse("wMissionEtapes") + m] = FINIE


def test_karim_deux_missions_aux_vraies_touches_dans_la_meme_partie(v):
    MO, MC = pa.mission("oser_demander"), pa.mission("cinq_lieux")
    jeu = pa.debut("MOU_08", 9, 15)
    # 1. « Oser demander » : Karim commence la mission (son accueil d'avant, puis la phrase)
    j = tv.parler_a(jeu, KARIM)
    v.verifier("Karim 1 : l'accueil d'avant, puis le souhait de Timothee", tv.commence_par(j, "college_karim_hall", "oser_karim_debut"), [])
    v.verifier("« Oser demander » est commencee, etape 2", (pa.etat(jeu, MO), jeu.lire("wMissionEnCours")), (2, MO))
    # 2. en cours : on lui reparle, la question, la mission finit
    j = tv.parler_a(jeu, KARIM, reponses=[0])
    v.verifier("Karim 2 : la question, la reponse, le chemin", tv.commence_par(j, "oser_karim_question", "oser_karim_bonjour", "oser_karim_chemin", "oser_retenir"), [])
    v.verifier("« Oser demander » est finie, niveau 3", (pa.etat(jeu, MO), pa.niveau(jeu, MO)), (FINIE, 3))
    # 3. finie : l'aiguillage rend le Karim ordinaire (A9 « A qui parler ? » et « Karate » (M2) sont finies aussi : elles se jouent dans
    #    test_paquet_a3_a9.py et test_karate.py)
    tc.fixer(jeu, "parler_fini")
    tc.fixer(jeu, "karate_fini")
    tc.fixer(jeu, "plan_fini")          # 25 nov. 2026 (episode 9) : « Le plan du hall » est la derniere offre de Karim ; elle se joue dans test_episode9.py
    j = tv.parler_a(jeu, KARIM)
    v.verifier("Karim 3 : le Karim de la rentree", tv.commence_par(j, "college_karim_numeros"), [])
    # 4. la deuxieme mission du meme personnage : « Cinq lieux » en cours
    poser_en_cours(jeu, MC)
    j = tv.parler_a(jeu, KARIM)
    v.verifier("Karim 4 : le lieu 1 de la visite (pas Oser demander, pas l'ordinaire)", tv.commence_par(j, "visite_karim"), [])
    v.verifier("... un lieu trouve, la visite continue (etape 2 : le plan)", (tv.propre(jeu, "visite_vs"), pa.etat(jeu, MC)), (True, 2))
    v.verifier("... « Oser demander » n'a pas bouge", (pa.etat(jeu, MO), pa.niveau(jeu, MO)), (FINIE, 3))
    j = tv.parler_a(jeu, KARIM)
    v.verifier("Karim 5 : il redit « deja vu » sans rien redonner", tv.commence_par(j, "visite_karim_deja"), [])
    # 5. la visite est finie : le Karim ordinaire
    finir(jeu, MC, "visite_lieux_fini")
    j = tv.parler_a(jeu, KARIM)
    v.verifier("Karim 6 : le Karim de la rentree", tv.commence_par(j, "college_karim_numeros"), [])
    jeu.fin()


def test_karim_dans_l_autre_ordre_la_visite_d_abord_puis_oser_demander(v):
    MO, MC = pa.mission("oser_demander"), pa.mission("cinq_lieux")
    jeu = pa.debut("MOU_08", 9, 15)
    poser_en_cours(jeu, MC)
    j = tv.parler_a(jeu, KARIM)
    v.verifier("pendant la visite : Karim est celui de la visite", tv.commence_par(j, "visite_karim"), [])
    v.verifier("... « Oser demander » ne commence pas pendant « Cinq lieux »", (pa.etat(jeu, MO), tv.propre(jeu, "oser_pris")), (0, False))
    finir(jeu, MC, "visite_lieux_fini")
    jeu.pb.memory[jeu.adresse("wMissionEnCours")] = tm.AUCUNE
    j = tv.parler_a(jeu, KARIM)
    v.verifier("la visite finie : Karim propose « Oser demander »", tv.commence_par(j, "college_karim_hall", "oser_karim_debut"), [])
    v.verifier("... elle commence, etape 2", (pa.etat(jeu, MO), jeu.lire("wMissionEnCours")), (2, MO))
    jeu.fin()


def test_lila_deux_missions_aux_vraies_touches_dans_la_meme_partie(v):
    MP, MC = pa.mission("premier_plateau"), pa.mission("cinq_lieux")
    jeu = pa.debut("MOU_11", 9, 15)
    j = tv.parler_a(jeu, LILA)
    v.verifier("Lila 1 : l'accueil d'avant, puis le sens du self", tv.commence_par(j, "college_lila_self", "plateau_lila_debut"), [])
    v.verifier("« Le premier plateau » est commencee, etape 2", (pa.etat(jeu, MP), jeu.lire("wMissionEnCours")), (2, MP))
    j = tv.parler_a(jeu, LILA, reponses=[1])
    v.verifier("Lila 2 : la question, la reponse, le plateau", tv.commence_par(j, "plateau_lila_question", "plateau_lila_bout", "plateau_lila_fin", "plateau_retenir"), [])
    v.verifier("« Le premier plateau » est finie, niveau 3", (pa.etat(jeu, MP), pa.niveau(jeu, MP)), (FINIE, 3))
    j = tv.parler_a(jeu, LILA)
    v.verifier("Lila 3 : la Lila de la rentree", tv.commence_par(j, "college_lila_self"), [])
    poser_en_cours(jeu, MC)
    j = tv.parler_a(jeu, LILA)
    v.verifier("Lila 4 : le lieu 5 de la visite", tv.commence_par(j, "visite_lila"), [])
    v.verifier("... « Le premier plateau » n'a pas bouge", (pa.etat(jeu, MP), pa.niveau(jeu, MP)), (FINIE, 3))
    jeu.fin()


def test_les_ecrans_nomment_l_aiguillage_et_les_scripts_de_mission_ne_se_connaissent_pas(v):
    ecrans = {n: open(os.path.join(RACINE, "donnees", "ecrans", n), encoding="utf-8").read() for n in ("mou-08.txt", "mou-11.txt")}
    v.verifier("Karim : l'ecran nomme son aiguillage", "perso karim 6 4 regard=bas script=KarimAiguillage" in ecrans["mou-08.txt"], True)
    v.verifier("Lila : l'ecran nomme son aiguillage", "perso lila 12 6 regard=bas script=LilaAiguillage" in ecrans["mou-11.txt"], True)
    # une mission ne nomme jamais le script d'une AUTRE mission : plus de « aller Script_Visite... » dans oser_demander ni premier_plateau
    for fichier in ("oser_demander.asm", "premier_plateau.asm"):
        with open(os.path.join(RACINE, "donnees", "scripts", fichier), encoding="utf-8") as f:
            code = [l.split(";")[0] for l in f]
        v.verifier(f"{fichier} : ne parle ni de la visite ni d'un script d'une autre mission",
                   [l for l in code if "VISITE" in l or "Script_Visite" in l or "aller Script_" in l], [])


def test_l_outil_refuse_un_titre_de_plus_de_16_caracteres_a_la_compilation(v):
    def mission_titre(titre):
        return (f"[m]\nnumero 24\ntitre {titre}\npoints 4\nseuils 2 3\nscript Machin\netape 1 Premiere\n"
                "bilan 3 trois\nbilan 2 deux\nbilan 1 un\n")
    v.verifier("16 caracteres : accepte", [m.titre for m in tm.lire(mission_titre("1234567890123456"))], ["1234567890123456"])
    tm.refus(v, "titre de 17 caracteres", mission_titre("12345678901234567"), "titre", "16")
    tm.refus(v, "titre de 18 caracteres (l'ancienne limite)", mission_titre("123456789012345678"), "titre", "16")
    # une etape ou une note de 18 caracteres passe sur deux lignes du carnet : la limite reste 18
    v.verifier("etape de 18 caracteres : acceptee",
               len(tm.lire(mission_titre("Titre").replace("etape 1 Premiere", "etape 1 " + "a" * 9 + " " + "b" * 8))), 1)


def test_l_aiguillage_ne_coute_rien_en_banque_0(v):
    """Aucune commande de script de plus (SC_NB inchange) et les deux macros ne font que des si / sinon / aller."""
    with open(os.path.join(RACINE, "src", "script.inc"), encoding="utf-8") as f:
        texte = f.read()
    m = re.search(r"MACRO aiguiller.*?ENDM", texte, re.S)
    corps = re.sub(r";.*", "", m.group(0))
    v.verifier("aiguiller = sinon, si, aller (rien d'autre)", re.findall(r"^\s+(\w+)\s", corps, re.M), ["sinon", "si", "aller"])
    m = re.search(r"MACRO proposer.*?ENDM", texte, re.S)
    corps = re.sub(r";.*", "", m.group(0))
    v.verifier("proposer = si, sinon (rien d'autre)", re.findall(r"^\s+(\w+)\s", corps, re.M), ["si", "sinon"])
    v.verifier("toujours 30 commandes de script (RELANCE : relance, apres T100 donner_objet)", int(re.search(r"DEF SC_NB\s+EQU (\d+)", texte).group(1)), 30)
