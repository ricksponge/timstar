"""T64 : la table des textes (TableTextes) a quitte la banque 0.

Avant : 3 octets par texte en banque 0 (40 missions de 35 textes = 4,2 Ko, contre 1,8 Ko de marge).
Maintenant : la table est au debut de la premiere banque des textes (BANQUE_TEXTES_PREMIERE) ; une seule routine en
banque 0, LireEntreeTexte (src/dialogue.asm), la lit pour LancerTexte et CofLireTexte et remet la banque d'avant.

1. La table n'est plus en banque 0, et tools/budget.py la compte dans la banque des textes.
2. LireEntreeTexte rend, pour chaque texte, la banque et l'adresse de la table, et remet hBanque.
3. Les dialogues s'affichent a l'identique : trois captures faites AVANT le ticket (docs/captures/T64-avant-*.png)
   sont comparees pixel pour pixel.
4. Un texte de la DERNIERE banque des textes s'affiche (cartouche d'essai : 1900 textes en plus, la table
   comprise dans le remplissage de la banque 11). T65 : les textes vont de la banque 11 a la banque 20 (11 a 15, puis la
   suite 16 a 20 reservee dans src/materiel.inc) ; un texte de la premiere banque de la suite s'affiche aussi.
"""
import atexit
import os
import shutil
import subprocess
import sys
import tempfile

from outils import Jeu, RACINE, ROM, SYM, lire_constantes, lire_symboles

sys.path.insert(0, os.path.join(RACINE, "tools"))
import budget  # noqa: E402
import textes  # noqa: E402
from test_dialogue import appeler  # noqa: E402
from test_textes import ETAT_DIALOGUE, DLG_ATTENTE, attendre_phase, ligne_boite  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
CAPTURES = os.path.join(RACINE, "docs", "captures")
# les textes comparés avec les captures de reference : une boite d'essai, deux vrais textes du bourg.
# TEXTES-K (26 nov. 2026) : « bourg04_lea » et « bourg02_habitant » ont ete reecrits (leur premiere boite a change, donc leur image) ; on
# compare maintenant « bourg09_virginie » (un nom et deux boites) et « bourg_banc » (narration, sans nom), dont les references ont ete
# prises avec la cartouche d'avant la reecriture (meme moteur). Ne pas reecrire ces deux textes sans refaire leurs images.
TEXTES_CAPTURES = ("essai_accueil", "bourg09_virginie", "bourg_banc")


def appeler_et_lire(jeu, nom, bc):
    """Fait executer la routine `nom` avec bc ; rend (A, H, L, hBanque avant, hBanque apres) tels que la routine les rend."""
    pb = jeu.pb
    r, m = pb.register_file, pb.memory
    point = jeu.adresse("EtatCourant")
    hban = jeu.adresse("hBanque")
    etat = {"phase": 0}

    def au_point(_):
        if etat["phase"] == 0:
            etat["sauve"] = (r.A, r.F, r.B, r.C, r.D, r.E, r.HL)
            r.B, r.C = bc >> 8, bc & 0xFF
            sp = r.SP - 2
            r.SP = sp
            m[sp], m[sp + 1] = point & 0xFF, point >> 8
            etat["avant"] = m[hban]
            r.PC = jeu.adresse(nom)
            etat["phase"] = 1
        elif etat["phase"] == 1:
            etat["sortie"] = (r.A, r.HL)
            etat["apres"] = m[hban]
            r.A, r.F, r.B, r.C, r.D, r.E, r.HL = etat["sauve"]
            etat["phase"] = 2

    pb.hook_register(0, point, au_point, None)
    for _ in range(40):
        pb.tick(1)
        if etat["phase"] == 2:
            break
    pb.hook_deregister(0, point)
    assert etat["phase"] == 2, f"{nom} n'est pas revenue"
    return etat["sortie"][0], etat["sortie"][1], etat["avant"], etat["apres"]


def demarrer(rom=ROM, sym=SYM):
    jeu = Jeu(rom=rom, sym=sym)
    jeu.attendre(180)
    return jeu


def capture(jeu, numero):
    """Lance le texte `numero`, attend la 1re boite pleine, rend l'image x3 (RGB)."""
    appeler(jeu, "LancerTexte", bc=numero)
    assert attendre_phase(jeu, DLG_ATTENTE), "la boite n'est jamais devenue pleine"
    jeu.pb.tick(30)         # la fleche a fini de clignoter dans le meme etat que pour les captures de reference
    return jeu.pb.screen.image.convert("RGB").resize((480, 432), 0)


def numero(nom, res=None):
    return (res or textes.charger_textes(DONNEES)).numero(nom)


# ---------------------------------------------------------------- 1. la table et le budget
def test_la_table_n_est_plus_en_banque_0(v):
    sym = lire_symboles()
    premiere = lire_constantes(os.path.join(RACINE, "build", "donnees", "textes.inc"), r"BANQUE_TEXTES_PREMIERE")["BANQUE_TEXTES_PREMIERE"]
    v.verifier("TableTextes : dans la premiere banque des textes", sym["TableTextes"][0], premiere)
    v.verifier("TableTextes : adresse en $4000-$7FFF", 0x4000 <= sym["TableTextes"][1] < 0x8000, True)
    c = budget.Carte()
    v.verifier("budget.py : la section TableTextes est dans la banque des textes",
               [b for nom, b, _ in c.sections if nom == "TableTextes"], [premiere])
    v.verifier("budget.py : plus aucun octet de textes en banque 0 (table comprise)", c.dans_banque0("textes"), 0)
    v.verifier("budget.py : la table est classee « textes »", budget.type_de("TableTextes"), "textes")
    nb = len(textes.charger_textes(DONNEES).liste)
    taille = [t for nom, _, t in c.sections if nom == "TableTextes"]
    v.verifier("la table fait 3 octets par texte", taille, [3 * nb])


# ---------------------------------------------------------------- 2. la routine de lecture
def test_lire_entree_texte_rend_la_banque_et_l_adresse(v):
    res = textes.charger_textes(DONNEES)
    sym = lire_symboles()
    banque_table, adr = sym["TableTextes"]
    with open(ROM, "rb") as f:
        rom = f.read()
    debut = banque_table * 0x4000 + adr - 0x4000
    v.verifier("LireEntreeTexte est dans la banque 0", sym["LireEntreeTexte"][0], 0)
    jeu = demarrer()
    mauvais, banques_changees = [], []
    for t in res.liste:
        e = rom[debut + 3 * t.numero: debut + 3 * t.numero + 3]
        attendu = (e[0], e[1] | (e[2] << 8))
        a, hl, avant, apres = appeler_et_lire(jeu, "LireEntreeTexte", t.numero)
        if (a, hl) != attendu:
            mauvais.append((t.nom, (a, hl), attendu))
        if avant != apres:
            banques_changees.append((t.nom, avant, apres))
    v.verifier(f"{len(res.liste)} textes : banque et adresse comme dans la table", mauvais[:3], [])
    v.verifier("la banque d'avant est remise (hBanque inchange)", banques_changees[:3], [])
    jeu.fin()


# ---------------------------------------------------------------- 3. rien ne change a l'ecran
def test_les_dialogues_s_affichent_a_l_identique(v):
    from PIL import Image, ImageChops
    res = textes.charger_textes(DONNEES)
    for nom in TEXTES_CAPTURES:
        jeu = demarrer()
        image = capture(jeu, numero(nom, res))
        jeu.fin()
        ref = Image.open(os.path.join(CAPTURES, f"T64-avant-{nom}.png")).convert("RGB")
        v.verifier(f"{nom} : meme image qu'avant le ticket", ImageChops.difference(image, ref).getbbox(), None)


# ---------------------------------------------------------------- 4. la derniere banque des textes
_ESSAI = {}
def _nb_gros():
    """Combien de textes de bourrage il faut pour que le dernier tombe dans la DERNIERE banque.

    Ce nombre etait ecrit en dur (1900). Il a cesse de marcher des qu'on a ajoute de vrais textes au jeu :
    le bourrage plus les vrais textes debordaient les banques et l'outil refusait. On le calcule donc a partir
    de la place reellement libre (regle de CLAUDE.md : lire a la source, jamais en dur).
    Chaque texte de bourrage pese TAILLE_GROS octets ; on garde une banque de marge pour la table et le
    decoupage (un texte ne coupe jamais une banque)."""
    reels = sum(len(t.octets) for t in textes.charger_textes(DONNEES).liste)
    capacite = len(textes.BANQUES_TEXTES) * textes.BANQUE_TAILLE
    return max(1, (capacite - reels - textes.BANQUE_TAILLE) // TAILLE_GROS)


TAILLE_GROS = 78   # un texte de bourrage : 4 lignes de 18 caracteres et ses codes
NB_GROS = _nb_gros()


def cartouche_d_essai():
    """Assemble le jeu avec NB_GROS textes de plus (calcule, voir _nb_gros) (T65 : 11 a 20, soit 10 banques) : le dernier tombe dans la derniere banque
    des textes. Rend (rom, sym, numero du dernier texte, sa banque, carte, numero du premier texte de la suite, sa banque)."""
    if _ESSAI:
        return _ESSAI["r"]
    tmp = tempfile.mkdtemp(prefix="t64-")
    atexit.register(shutil.rmtree, tmp, True)
    donnees = os.path.join(tmp, "donnees")
    shutil.copytree(DONNEES, donnees)
    gros = "".join(f"[zz_{i:04d}]\n" + "x" * 18 + "\n" + "y" * 18 + "\n" + "z" * 18 + "\n---\n" + "w" * 18 + "\n"
                   for i in range(NB_GROS))
    gros += "[zz_dernier] Dernier\nLe dernier texte\nest dans la\ndernière banque.\n"
    with open(os.path.join(donnees, "textes", "zz_gros.txt"), "w", encoding="utf-8") as f:
        f.write(gros)
    sortie = os.path.join(tmp, "build")
    shutil.copytree(os.path.join(RACINE, "build", "donnees"), sortie)
    p = subprocess.run([sys.executable, "-I", os.path.join(RACINE, "tools", "textes.py"), donnees, sortie],
                       capture_output=True, text=True, cwd=RACINE)
    assert p.returncode == 0, f"textes.py refuse : {p.stderr.strip()[:400]}"
    rom, sym = os.path.join(tmp, "essai.gbc"), os.path.join(tmp, "essai.sym")
    for cmd in (["rgbasm", "-I", os.path.join(RACINE, "src"), "-I", sortie, "-o", os.path.join(tmp, "e.o"),
                 os.path.join(RACINE, "src", "main.asm")],
                ["rgblink", "-m", os.path.join(tmp, "essai.map"), "-n", sym, "-o", rom, os.path.join(tmp, "e.o")],
                ["rgbfix", "-v", "-p", "0xFF", "-C", "-m", "MBC5+RAM+BATTERY", "-r", "2", "-t", "TIMSTAR", rom]):
        r = subprocess.run(cmd, cwd=RACINE, capture_output=True, text=True)
        assert r.returncode == 0, f"{cmd[0]} refuse : {r.stderr.strip()[:400]}"
    res = textes.charger_textes(donnees)
    dernier = res.par_nom["zz_dernier"]
    suite = next(t for t in res.liste if t.banque == textes.BANQUE_SUITE_PREMIERE)
    _ESSAI["r"] = (rom, sym, dernier.numero, dernier.banque, os.path.join(tmp, "essai.map"), suite.numero, suite.banque)
    return _ESSAI["r"]


def test_un_texte_de_la_derniere_banque_s_affiche(v):
    rom, sym, n, banque, carte, _, _ = cartouche_d_essai()
    derniere = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"BANQUE_TEXTES_SUITE_DERNIERE")["BANQUE_TEXTES_SUITE_DERNIERE"]
    v.verifier("T65 : la derniere banque des textes est celle de la suite reservee dans materiel.inc", textes.BANQUES_TEXTES[-1], derniere)
    v.verifier("le dernier texte est dans la derniere banque des textes", banque, derniere)
    s = lire_symboles(sym)
    v.verifier("la table est restee dans la premiere banque", s["TableTextes"][0], textes.BANQUE_PREMIERE)
    c = budget.Carte(carte)
    v.verifier("la banque 11 (table + textes) ne deborde pas", c.utilise(textes.BANQUE_PREMIERE) <= 0x4000, True)
    v.verifier("la banque 0 n'a gagne aucun octet de textes", c.dans_banque0("textes"), 0)
    v.verifier("budget.py classe aussi les banques 16 a 20 comme textes",
               {budget.type_de(f"Textes_banque{b}") for b in textes.BANQUES_TEXTES}, {"textes"})
    jeu = demarrer(rom, sym)
    appeler(jeu, "LancerTexte", bc=n)
    v.verifier("etat DIALOGUE", jeu.lire("hEtat"), ETAT_DIALOGUE)
    v.verifier(f"le dialogue lit la banque {derniere}", jeu.lire("wDlgBanque"), derniere)
    assert attendre_phase(jeu, DLG_ATTENTE), "la boite n'est jamais devenue pleine"
    jeu.pb.tick(2)
    v.verifier("ligne 1", ligne_boite(jeu, 0), "Le dernier texte".ljust(18))
    v.verifier("ligne 2", ligne_boite(jeu, 1), "est dans la".ljust(18))
    v.verifier("ligne 3", ligne_boite(jeu, 2), "dernière banque.".ljust(18))
    jeu.fin()


def test_un_texte_de_la_premiere_banque_de_la_suite_s_affiche(v):
    """T65 : quand la banque 15 est pleine, le texte suivant va en banque 16 (et pas une erreur « ne tient pas »)."""
    rom, sym, _, _, carte, n, banque = cartouche_d_essai()
    suite = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"BANQUE_TEXTES_SUITE_PREMIERE")["BANQUE_TEXTES_SUITE_PREMIERE"]
    v.verifier("le texte est dans la premiere banque de la suite (le texte qui vient apres la banque 15)", banque, suite)
    v.verifier("les banques 11 a 15 sont pleines (le texte d'avant tient dans la banque 15)",
               budget.Carte(carte).libre.get(textes.BANQUE_DERNIERE, 0) < 200, True)
    jeu = demarrer(rom, sym)
    appeler(jeu, "LancerTexte", bc=n)
    v.verifier("etat DIALOGUE", jeu.lire("hEtat"), ETAT_DIALOGUE)
    v.verifier("le dialogue lit la banque 16", jeu.lire("wDlgBanque"), suite)
    assert attendre_phase(jeu, DLG_ATTENTE), "la boite n'est jamais devenue pleine"
    jeu.pb.tick(2)
    v.verifier("ligne 1", ligne_boite(jeu, 0), ("x" * 18))
    v.verifier("ligne 3", ligne_boite(jeu, 2), ("z" * 18))
    jeu.fin()
