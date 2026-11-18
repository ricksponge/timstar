"""Test du ticket T34 : {prenom} dans les textes = le prenom du heros joue (Maximilien, Timothée, Émilie, Rouxy).

1. L'outil : refuse une ligne trop longue une fois le prenom posé (il compte le plus long, 10 lettres),
   accepte une ligne de 18 avec {prenom}, refuse {prenom} dans une reponse, et refuse un code inconnu.
2. Le moteur : le meme texte, lu avec chacun des quatre heros, ecrit le bon prenom dans la boite.
   Les numeros de heros sont lus dans src/heros.asm, les prenoms dans les lignes HerosPrenom... du meme fichier.
3. Une seule table : l'ecran de choix (choix.asm) et le carnet (page6.asm) la lisent aussi.
"""
import os
import re
import sys

from outils import Jeu, RACINE, ROM, lire_constantes, lire_symboles

sys.path.insert(0, os.path.join(RACINE, "tools"))
import textes  # noqa: E402
from dessins import ErreurDessin  # noqa: E402
from test_textes import (CODE_VERS_CAR, DONNEES, DLG_ATTENTE, DLG_FINI, ETAT_EXPLORATION, appuyer_a, attendre_etat,  # noqa: E402
                         attendre_phase, attendre_tout_ecrit, lancer, ligne_boite, lire, refus)
from test_dialogue import CAPTURES  # noqa: E402

HEROS = lire_constantes(os.path.join(RACINE, "src", "heros.asm"), r"HEROS_[A-Z]+")
ORDRE = ("HEROS_GENDARME", "HEROS_ELEVE", "HEROS_EDUCATRICE", "HEROS_ROUXY")
with open(os.path.join(RACINE, "src", "heros.asm"), encoding="utf-8") as _f:
    PRENOMS = dict(zip(ORDRE, re.findall(r'^HerosPrenom\w+:\s*db\s+"([^"]+)"', _f.read(), re.M)))


def demarrer(heros):
    jeu = Jeu()
    jeu.attendre(180)
    jeu.pb.memory[jeu.adresse("wHerosJoue")] = HEROS[heros]
    return jeu


def lignes(jeu):
    return [ligne_boite(jeu, i).rstrip() for i in range(3)]


def test_les_prenoms_sont_ceux_de_l_auteur(v):
    v.verifier("quatre prenoms fixes, dans l'ordre des HEROS_", list(PRENOMS.values()),
               ["Maximilien", "Timothée", "Émilie", "Rouxy"])


def test_la_police_a_les_accents_des_prenoms(v):
    for lettre in "éÉ":
        v.verifier(f"la police a « {lettre} »", lettre in CODE_VERS_CAR.values(), True)


def test_outil_compte_le_prenom_le_plus_long(v):
    # « Salut » + espace (6) + prenom (10) + « !» : 18 passe, 19 est refuse
    r = lire("[t]\nSalut {prenom} !\n")
    v.verifier("18 caracteres avec {prenom} : accepte", r.liste[0].boites[0].lignes, ["Salut {prenom} !"])
    refus(v, "19 caracteres avec {prenom}", "[t]\nSalut {prenom} !!\n", "ligne 2", "19 caractères", "maximum est 18")
    refus(v, "prenom + 9 lettres", "[t]\n{prenom}" + "a" * 9 + "\n", "19 caractères")
    # une ligne qui tiendrait avec Rouxy (5) mais pas avec Maximilien (10) est refusee
    refus(v, "assez court pour Rouxy seulement", "[t]\nBonsoir, {prenom} et toi\n", "caractères")
    v.verifier("le code ecrit TXT_PRENOM", textes.TXT_PRENOM in r.liste[0].boites[0].octets, True)


def test_outil_refus_prenom_mal_ecrit(v):
    refus(v, "<PRENOM> avec des chevrons", "[t]\nSalut <PRENOM>\n", "{prenom}")
    refus(v, "{prenom} avec un argument", "[t]\nSalut {prenom 3}\n", "seul")
    refus(v, "{prenom} dans une reponse", "[t]\nQui ?\n{choix}\n> Moi, {prenom}\n> Non\n", "pas de code")
    refus(v, "code inconnu", "[t]\nSalut {nom}\n", "{nom}", "inconnu")
    refus(v, "{mot_heros} pas encore", "[t]\nSalut {mot_heros}\n", "n'existe pas encore")


def test_la_boite_ecrit_le_prenom_de_chaque_heros(v):
    for heros in ORDRE:
        p = PRENOMS[heros]
        jeu = demarrer(heros)
        lancer(jeu, "essai_prenom")
        attendre_tout_ecrit(jeu)
        v.verifier(f"{heros} : boite 1", lignes(jeu), [f"Bonjour {p}", "Tu as bien dormi ?", ""])
        appuyer_a(jeu)
        attendre_tout_ecrit(jeu)
        v.verifier(f"{heros} : boite 2 (prenom en debut, au milieu, en fin)", lignes(jeu),
                   [f"{p}, c'est", f"Oui, {p} !", f"Ciao {p}"])
        if heros in ("HEROS_GENDARME", "HEROS_EDUCATRICE"):
            ecrire_capture(jeu, heros)
        appuyer_a(jeu)
        v.verifier(f"{heros} : le texte finit, retour a l'exploration", attendre_etat(jeu, ETAT_EXPLORATION), True)
        v.verifier(f"{heros} : plus de prenom en cours", jeu.pb.memory[jeu.adresse("wDlgPrenom") + 1], 0)
        jeu.fin()


def ecrire_capture(jeu, heros):
    nom = {"HEROS_GENDARME": "maximilien", "HEROS_EDUCATRICE": "emilie"}[heros]
    jeu.pb.screen.image.convert("RGB").resize((480, 432), 0).save(os.path.join(CAPTURES, f"T34-prenom-{nom}.png"))


def test_le_prenom_ecrit_tout_d_un_coup_avec_a(v):
    """A enfonce pendant l'ecriture : la boite se remplit d'un coup, prenom compris."""
    jeu = demarrer("HEROS_ELEVE")
    lancer(jeu, "essai_prenom")
    assert attendre_phase(jeu, 1), "l'ecriture ne commence jamais"
    jeu.pb.button_press("a")
    jeu.pb.tick(3)
    jeu.pb.button_release("a")
    attendre_tout_ecrit(jeu)
    v.verifier("Timothée en entier avec A", lignes(jeu)[0], "Bonjour Timothée")
    jeu.fin()


def test_une_seule_table_pour_les_prenoms(v):
    """TablePrenoms (heros.asm) : les adresses, dans la banque 0, pointent sur les quatre prenoms ; choix.asm et
    page6.asm n'en gardent plus de copie."""
    sym = lire_symboles()
    with open(ROM, "rb") as f:
        rom = f.read()
    banque, adr = sym["TablePrenoms"]
    v.verifier("la table est en banque 0", banque, 0)
    for k, heros in enumerate(ORDRE):
        a = rom[adr + 2 * k] | (rom[adr + 2 * k + 1] << 8)
        v.verifier(f"{heros} : pointe sur son prenom, en banque 0", a < 0x4000, True)
        p = PRENOMS[heros]
        octets = bytes(textes.police_mod.charger_police(DONNEES).codes[c] for c in p) + b"\x00"
        v.verifier(f"{heros} : octets de {p}", rom[a:a + len(octets)], octets)
    for chemin in ("src/choix.asm", "src/carnet/page6.asm"):
        with open(os.path.join(RACINE, chemin), encoding="utf-8") as f:
            texte = f.read()
        v.verifier(f"{chemin} lit TablePrenoms", "TablePrenoms" in texte, True)
        v.verifier(f"{chemin} n'a pas de copie des prenoms", re.search(r'db\s+"(Maximilien|Émilie|Timothée)"', texte), None)
