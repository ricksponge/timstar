"""PIVOT (26 novembre 2026) : le jeu n'a plus de « missions reussies », seulement des decouvertes.
Ce test verifie que les textes joueur du moteur ne disent plus « Mission », « Travail », « Bravo », « Excellent » :
  - dans les chaines d'affichage lues A LA SOURCE (src/*.asm, hors carnet : autre chantier) ;
  - dans l'ecran de fin de mission et l'intro, JOUES (ce que la cartouche dessine vraiment).
Un mot interdit qui revient dans un de ces textes fait echouer le test, et le message dit lequel et ou."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import RACINE, texte_source  # noqa: E402

MOTS = ("mission", "travail", "bravo", "excellent")

# (fichier, etiquette) : les chaines d'affichage que le ticket PIVOT-MOTEUR a reecrites
CHAINES = [
    ("fin_mission.asm", e) for e in ("FmTexteEntete", "FmTexteMarchand", "FmTexteNiveau1", "FmTexteNiveau2", "FmTexteNiveau3")
] + [
    ("episode.asm", e) for e in ("EcTexteFini", "EcTexteSuite", "EcTexteNiveau1", "EcTexteNiveau2", "EcTexteNiveau3")
] + [
    ("choix.asm", "ChTexteTermine"),
    ("karate.asm", "KaMsgFini"),
    ("foot.asm", "FoMsgFini0"), ("foot.asm", "FoMsgFini1"), ("foot.asm", "FoMsgFini2"),
] + [("intro.asm", f"InTexteEcran{n}") for n in range(1, 8)]


def interdits(texte):
    return [m for m in MOTS if m in texte.lower()]


def test_les_chaines_d_affichage_du_moteur_sont_sans_mission_ni_note(v):
    for fichier, etiquette in CHAINES:
        morceaux = texte_source(fichier, etiquette)
        if etiquette.startswith("InTexteEcran"):
            # un texte d'intro tient sur plusieurs lignes `db` : on lit jusqu'a l'etiquette suivante
            with open(os.path.join(RACINE, "src", fichier), encoding="utf-8") as f:
                m = re.search(r"^%s:\n((?:\s+db .*\n)+)" % etiquette, f.read(), re.M)
            morceaux = re.findall(r'"([^"]*)"', m.group(1)) if m else []
        v.verifier(f"{fichier} {etiquette} : il y a du texte", len(morceaux) > 0, True)
        v.verifier(f"{fichier} {etiquette} : aucun mot « Mission / Travail / Bravo / Excellent »",
                   interdits(" ".join(morceaux)), [])


def test_les_trois_libelles_de_note_sont_le_meme_mot(v):
    """Plus de grade : les trois niveaux disent la meme chose, a l'ecran de fin et a l'ecran d'episode."""
    for fichier, prefixe in (("fin_mission.asm", "FmTexteNiveau"), ("episode.asm", "EcTexteNiveau")):
        libelles = {texte_source(fichier, f"{prefixe}{n}")[0] for n in (1, 2, 3)}
        v.verifier(f"{fichier} : un seul libelle pour les trois niveaux", len(libelles), 1)


def test_l_intro_dit_ce_que_dit_le_fichier_de_textes(v):
    """Les ecrans 5 et 6 : la source (donnees/interface/intro/textes.txt) et la cartouche disent la meme chose."""
    from test_intro import lire_textes
    blocs = lire_textes()
    for n in (5, 6):
        lignes = blocs[f"ecran{n}"]
        v.verifier(f"intro ecran {n} : pas de mot interdit", interdits(" ".join(lignes)), [])
        with open(os.path.join(RACINE, "src", "intro.asm"), encoding="utf-8") as f:
            m = re.search(r"^InTexteEcran%d:\n((?:\s+db .*\n)+)" % n, f.read(), re.M)
        v.verifier(f"intro ecran {n} : la cartouche dit le fichier", re.findall(r'"([^"]*)"', m.group(1)), lignes)


def test_l_ecran_de_fin_joue_ne_dit_rien_de_note(v):
    """Joue pour de vrai (educatrice ou gendarme : ceux qui avaient une note) : aucun mot interdit sur l'ecran entier."""
    import test_missions as tm
    from test_missions import essai, attendre_ecran, texte_rangee, FM_ATTENTE, SC_MISSION, M, SC_POINTS, SC_FINMISSION, SC_FIN
    for pts in (0, 2, 4):
        e = essai(SC_MISSION, M, SC_POINTS, pts, SC_FINMISSION, SC_FIN)
        jeu = e.jeu
        v.verifier(f"{pts} points : attente de A", attendre_ecran(jeu, FM_ATTENTE), True)
        jeu.attendre(3)
        while jeu.lire("wFmVisible") != 1:
            jeu.attendre(1)
        ecran = " ".join(texte_rangee(jeu, r) for r in range(18))
        v.verifier(f"{pts} points : l'ecran de fin ne dit ni Mission, ni Travail, ni Bravo, ni Excellent", interdits(ecran), [])
        v.verifier(f"{pts} points : l'en-tete est celui de la source",
                   texte_rangee(jeu, tm.RANGEE_ENTETE).strip(), texte_source("fin_mission.asm", "FmTexteEntete")[0])
        jeu.fin()
