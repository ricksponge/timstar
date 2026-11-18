"""T51 : la convention des evenements communs (tools/drapeaux.py, donnees/drapeaux.txt, `@evenement`).

Un evenement = UN octet commun de PLAGE_EVENEMENTS : 4 bits « vecu par » (un par personnage) et 4 bits de detail.
1. L'outil (sans emulateur) : il reserve l'octet et fabrique les 8 constantes ; il refuse un evenement sans octet
   commun libre, un 11e evenement (un script ne nomme que les communs 0 a 127), un evenement propre ; il refuse un
   script qui EXIGE qu'un evenement ait ete vecu par un autre personnage, et accepte la variante a version par defaut.
2. Les vrais fichiers : l'evenement d'essai est la ; les anciens drapeaux gardent leur octet ; src/ passe la regle.
3. L'emulateur : un petit script d'essai (la variante) joue la VERSION PAR DEFAUT quand personne n'a vecu l'evenement,
   la variante quand l'eleve l'a vecu, et dans les deux cas arrive a la meme suite.
Aucun numero n'est recopie : plages, personnages, constantes DR_ sont lus a la source.
"""
import os
import shutil
import sys
import tempfile

from outils import RACINE, lire_constantes
import test_drapeaux as td
import test_scripts as ts

sys.path.insert(0, os.path.join(RACINE, "tools"))
import drapeaux  # noqa: E402
from dessins import ErreurDessin  # noqa: E402

SRC = os.path.join(RACINE, "src")
DONNEES = os.path.join(RACINE, "donnees")
MAT = lire_constantes(os.path.join(SRC, "materiel.inc"), r"PLAGE_[A-Z0-9_]+")
HEROS = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
DR = td.DR
DEBUT = MAT["PLAGE_EVENEMENTS_DEBUT"]
PERSOS = [k[6:].lower() for k, _ in sorted(HEROS.items(), key=lambda kv: kv[1]) if k != "HEROS_NB"]
NB_NOMMABLES = (drapeaux.NB_MAX - DEBUT) // 8


def charge(texte):
    with td.DonneesDrapeaux() as c:
        c.ecrire(texte)
        return drapeaux.charger(c.donnees)


def refus(v, nom, texte, morceaux):
    td.refus_outil(v, nom, texte, morceaux)


def src_verifie(d, fichiers):
    """Rend le nombre de lectures verifiees, ou leve ErreurDessin."""
    tmp = tempfile.mkdtemp(prefix="t51-src-")
    try:
        for nom, texte in fichiers.items():
            with open(os.path.join(tmp, nom), "w", encoding="utf-8") as f:
                f.write(texte)
        return drapeaux.verifier_evenements(d, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def refus_src(v, nom, d, texte, morceaux):
    try:
        src_verifie(d, {"a.asm": texte})
    except ErreurDessin as e:
        msg = str(e)
        v.verifier(f"{nom} : refusé", True, True)
        for m in morceaux:
            v.verifier(f"{nom} : le message dit « {m} »", m in msg, True)
    else:
        v.verifier(f"{nom} : refusé", False, True)


# ---------------------------------------------------------------- 1. l'outil

def test_un_evenement_reserve_un_octet_et_ses_huit_bits(v):
    d = charge("c0  Un commun.\n@evenement fete  La fete de l'ecole.\n@evenement marche  Le marche.\nc1  Un autre commun.\n")
    v.verifier("un evenement = 8 drapeaux, deux evenements = 16", sum(1 for x in d.values() if x.evenement), 16)
    bits = ["fete_vu_" + p for p in PERSOS] + [f"fete_detail{i}" for i in range(drapeaux.DETAILS)]
    v.verifier("les 8 bits : un « vécu par » par personnage, puis 4 détails", [x for x in d if x.startswith("fete_")], bits)
    v.verifier("le 1er événement occupe DEBUT .. DEBUT+7 (8 numéros qui se suivent, un octet)",
               [d[b].numero for b in bits], list(range(DEBUT, DEBUT + 8)))
    v.verifier("le 2e événement suit, octet suivant", d["marche_vu_" + PERSOS[0]].numero, DEBUT + 8)
    v.verifier("DR_ = le numéro (commun : bit 7 baissé, un script le nomme)", [d[b].octet for b in bits], list(range(DEBUT, DEBUT + 8)))
    v.verifier("les communs ordinaires gardent leur rang, avant et après", (d["c0"].numero, d["c1"].numero), (0, 1))
    v.verifier("le nom du bit dit l'événement", d["fete_vu_" + PERSOS[1]].symbole, "DR_FETE_VU_" + PERSOS[1].upper())
    v.verifier("quatre personnages et quatre détails", (len(PERSOS), drapeaux.DETAILS), (4, 4))


def test_l_outil_refuse_un_evenement_sans_octet_commun_reserve(v):
    n = DEBUT + 1                       # assez de communs ordinaires pour avoir deja pris le numero DEBUT
    avec = "".join(f"d{i:03d}  Le drapeau numero {i}.\n" for i in range(n))
    refus(v, "événement après trop de communs", avec + "@evenement fete  La fete.\n",
          ["pas d'octet commun libre", "ligne", str(DEBUT)])
    refus(v, "commun ordinaire dans l'octet d'un événement", "@evenement fete  La fete.\n" + avec,
          ["déjà réservé", "fete", "PLAGE_EVENEMENTS"])
    refus(v, "événement propre", "@propre tous\n@evenement fete  La fete.\n", ["COMMUN", "@commun"])
    refus(v, "événement sans commentaire", "@evenement fete\n", ["nom puis un commentaire"])
    refus(v, "événement sans nom", "@evenement\n", ["nom puis un commentaire"])
    refus(v, "nom d'événement invalide", "@evenement Fete  La fete.\n", ["lettres minuscules"])
    refus(v, "événement en double", "@evenement fete  La fete.\n@evenement fete  Encore.\n", ["déjà déclaré"])
    refus(v, "bit en double (drapeau du même nom)", "fete_detail0  Un drapeau.\n@evenement fete  La fete.\n", ["déjà déclaré ligne 1"])


def test_l_outil_refuse_l_evenement_de_trop_pour_un_script(v):
    ok = "".join(f"@evenement e{i}  Evenement {i}.\n" for i in range(NB_NOMMABLES))
    d = charge(ok)
    v.verifier(f"{NB_NOMMABLES} événements passent (octets {DEBUT} à {drapeaux.NB_MAX - 1})", len(d), 8 * NB_NOMMABLES)
    v.verifier("le dernier bit du dernier événement est le numéro 127 : un script le nomme",
               max(x.octet for x in d.values()), drapeaux.NB_MAX - 1)
    refus(v, "événement de trop", ok + "@evenement trop  Un de trop.\n",
          ["trop d'événements", str(NB_NOMMABLES), "ligne " + str(NB_NOMMABLES + 1), "assembleur", "TesterDrapeau"])
    v.verifier("la plage a plus de places que l'outil n'en nomme (les derniers octets sont pour l'assembleur)",
               MAT["PLAGE_EVENEMENTS_NB"] // 8 > NB_NOMMABLES, True)


EV = "@evenement fete  La fete de l'ecole.\n"
VU_E = "DR_FETE_VU_ELEVE"
BON = ("; AVENTURE: gendarme\nScript_Fete:\n    si %s, .variante    ; SUITE: .suite\n    dire TEXTE_X\n    poser DR_PRIS\n    aller .suite\n"
       ".variante\n    dire TEXTE_Y\n    poser DR_PRIS\n.suite\n    poser DR_FETE_VU_GENDARME\n    fin\n") % VU_E


def test_l_outil_accepte_une_variante_avec_version_par_defaut(v):
    d = charge(EV + "pris  Pris.\n")
    v.verifier("la variante (marque, deux versions qui se rejoignent, mêmes poser) passe : 1 lecture", src_verifie(d, {"a.asm": BON}), 1)
    v.verifier("sinon : même chose avec `sinon`", src_verifie(d, {"a.asm": BON.replace("    si ", "    sinon ")}), 1)
    v.verifier("un script lit librement son PROPRE « vu » sans marque",
               src_verifie(d, {"a.asm": "; AVENTURE: gendarme\n    si DR_FETE_VU_GENDARME, .la\n.la\n    fin\n"}), 1)
    v.verifier("un détail se lit aussi en variante",
               src_verifie(d, {"a.asm": BON.replace(VU_E, "DR_FETE_DETAIL1")}), 1)
    v.verifier("un script qui pose son propre « vu » passe",
               src_verifie(d, {"a.asm": "; AVENTURE: eleve\n    poser DR_FETE_VU_ELEVE\n    fin\n"}), 0)
    v.verifier("les scripts qui n'ont rien à voir avec un événement ne sont pas lus",
               src_verifie(d, {"a.asm": "    si DR_PRIS, .la\n.la\n    fin\n"}), 0)


def test_l_outil_refuse_un_script_qui_exige_un_evenement_deja_vecu(v):
    d = charge(EV + "pris  Pris.\n")
    # 1. le cas type : « si l'élève a vécu la fête, on avance ; sinon on s'arrête »
    refus_src(v, "avancer seulement si l'autre a vécu l'événement", d,
              "; AVENTURE: gendarme\n    sinon DR_FETE_VU_ELEVE, .attendre   ; SUITE: .suite\n    dire TEXTE_X\n    poser DR_PRIS\n"
              ".suite\n    fin\n.attendre\n    dire TEXTE_ATTENDRE\n    fin\n",
              ["a.asm ligne 2", "DR_FETE_VU_ELEVE", "n'arrive pas", "ligne 9", "EXIGE", "VARIANTE"])
    # 2. pas de marque
    refus_src(v, "lecture sans marque SUITE", d, BON.replace("    ; SUITE: .suite", "").replace("    ; SUITE", ""),
              ["a.asm ligne 3", "SUITE", "version par défaut"])
    # 3. la marque nomme une étiquette qui n'existe pas
    refus_src(v, "SUITE inconnue", d, BON.replace("SUITE: .suite", "SUITE: .nulle part"), ["n'existe pas"])
    # 4. la version par défaut n'avance pas comme la variante (elle ne pose pas DR_PRIS)
    refus_src(v, "version par défaut qui n'avance pas pareil", d,
              BON.replace("    dire TEXTE_X\n    poser DR_PRIS\n", "    dire TEXTE_X\n"), ["pas avancer pareil", "poser DR_PRIS"])
    # 5. la variante est la seule à continuer : l'autre version fait fin avant la suite
    refus_src(v, "version par défaut qui s'arrête", d, BON.replace("    aller .suite\n", "    fin\n"), ["n'arrive pas", "EXIGE"])
    # 6. un fichier d'un autre personnage ne pose pas le « vu » de l'élève
    refus_src(v, "poser le « vécu par » d'un autre", d, "; AVENTURE: gendarme\n    poser DR_FETE_VU_ELEVE\n    fin\n",
              ["a.asm ligne 2", "vécu par eleve", "seul un script de eleve"])
    refus_src(v, "poser le « vécu par » sans ligne AVENTURE", d, "    poser DR_FETE_VU_ELEVE\n    fin\n", ["sans ligne"])
    # 7. la variante saute droit à la suite : rien à jouer
    refus_src(v, "variante vide", d, BON.replace("si DR_FETE_VU_ELEVE, .variante", "si DR_FETE_VU_ELEVE, .suite"), ["jouer quelque chose", "variante"])


def test_la_ligne_de_commande_refuse_un_script_qui_exige_un_evenement(v):
    with td.DonneesDrapeaux() as c:
        c.ecrire(EV)
        tmp = tempfile.mkdtemp(prefix="t51-cli-")
        try:
            os.makedirs(os.path.join(tmp, "src"))
            with open(os.path.join(tmp, "src", "a.asm"), "w", encoding="utf-8") as f:
                f.write("; AVENTURE: gendarme\n    sinon DR_FETE_VU_ELEVE, .non\n    fin\n.non\n    fin\n")
            import subprocess
            r = subprocess.run([sys.executable, os.path.join(RACINE, "tools", "drapeaux.py"), c.donnees,
                                os.path.join(tmp, "sortie"), os.path.join(tmp, "src")], capture_output=True, text=True)
            v.verifier("code de sortie 1", r.returncode, 1)
            v.verifier("message en français : ERREUR (drapeaux) et le fichier", ("ERREUR (drapeaux)" in r.stderr, "a.asm" in r.stderr), (True, True))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------- 2. les vrais fichiers

def test_les_vrais_fichiers_ont_l_evenement_d_essai_et_les_anciens_numeros(v):
    d = drapeaux.charger(DONNEES)
    ev = [x for x in d.values() if x.evenement]
    v.verifier("un événement d'essai : 8 bits", len(ev), 8)
    v.verifier("ses bits sont les 8 numéros de l'octet DEBUT", sorted(x.numero for x in ev), list(range(DEBUT, DEBUT + 8)))
    v.verifier("DR_ fabriqué = le numéro", DR["DR_EVENEMENT_ESSAI_VU_" + PERSOS[0].upper()], DEBUT)
    # les anciens drapeaux n'ont pas bougé (la sauvegarde les range par numéro)
    for nom, numero in (("bourg01_habitant_vu", 0), ("bourg04_lea_vue", 1), ("doudou_fini", 13), ("coll_badge_gendarme", 14)):
        v.verifier(f"{nom} : toujours le numéro {numero}", d[nom].numero, numero)
    v.verifier("aucun commun ordinaire dans la plage des événements",
               [x.nom for x in d.values() if not x.propre and not x.evenement and x.numero >= DEBUT], [])
    v.verifier("tous les scripts de src/ respectent la règle des événements", drapeaux.verifier_evenements(d, SRC) >= 0, True)


# ---------------------------------------------------------------- 3. l'emulateur : la version par defaut

SUITE_POSE = "evenement_essai_vu_gendarme"


def script_variante():
    """Le meme script que BON, en octets : si l'eleve a vecu l'evenement -> variante (detail 1), sinon version PAR DEFAUT
    (detail 0) ; dans les deux cas la suite pose le « vu » du gendarme."""
    e = lambda nom: DR["DR_EVENEMENT_ESSAI_" + nom]
    return td.monter([("si", e("VU_" + PERSOS[1].upper()), "variante"),
                      td.poser_(e("DETAIL0")),                      # version par defaut
                      ("aller", "suite"),
                      ":variante", td.poser_(e("DETAIL1")),         # variante
                      ":suite", td.poser_(e("VU_" + PERSOS[0].upper())), td.FIN])


def jouer(avant):
    """Joue le script dans PyBoy ; `avant` = les numeros leves avant. Rend {nom du bit: leve ?}."""
    e = td.essai_un_parleur(script_variante())
    jeu = e.jeu
    for n in avant:
        td.fixer(jeu, n)
    td.lancer_et_finir(jeu)
    v_fin = {k[len("DR_EVENEMENT_ESSAI_"):]: td.leve(jeu, n) for k, n in DR.items() if k.startswith("DR_EVENEMENT_ESSAI_")}
    etat = ts.etat(jeu)
    e.fin()
    return v_fin, etat


def test_la_version_par_defaut_se_joue_quand_personne_n_a_vecu_l_evenement(v):
    quiet = {k: False for k in ("VU_" + p.upper() for p in PERSOS)}
    quiet.update({f"DETAIL{i}": False for i in range(drapeaux.DETAILS)})
    bits, etat = jouer([])
    v.verifier("le script s'est terminé (retour à l'exploration)", etat, ts.ETAT_EXPLORATION)
    attendu = dict(quiet, DETAIL0=True, **{"VU_" + PERSOS[0].upper(): True})
    v.verifier("personne n'a vécu l'événement : la version PAR DÉFAUT s'est jouée (détail 0), puis la suite (vu par le gendarme)",
               bits, attendu)


def test_la_variante_se_joue_quand_un_autre_a_vecu_l_evenement_et_rejoint_la_meme_suite(v):
    bits, etat = jouer([DR["DR_EVENEMENT_ESSAI_VU_" + PERSOS[1].upper()]])
    v.verifier("le script s'est terminé (retour à l'exploration)", etat, ts.ETAT_EXPLORATION)
    v.verifier("l'élève l'a vécu : la VARIANTE s'est jouée (détail 1), pas la version par défaut (détail 0)",
               (bits["DETAIL1"], bits["DETAIL0"]), (True, False))
    v.verifier("... et la suite est la même : vu par le gendarme", bits["VU_" + PERSOS[0].upper()], True)
    v.verifier("les autres bits n'ont pas bougé (l'élève garde le sien)",
               (bits["VU_" + PERSOS[1].upper()], bits["VU_" + PERSOS[2].upper()], bits["VU_" + PERSOS[3].upper()]), (True, False, False))
