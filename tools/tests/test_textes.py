"""Tests du ticket T15 : le module « textes » (tools/textes.py) et l'affichage lettre par lettre
(src/dialogue.asm, etat DIALOGUE).

1. L'outil (sans emulateur) : les vraies donnees passent, les textes d'essai sont dans la cartouche a
   l'adresse de la table, et chaque erreur d'ecriture est REFUSEE avec un message qui dit laquelle.
2. Le moteur (PyBoy) : le texte s'ecrit lettre par lettre, A affiche tout puis passe a la boite
   suivante, la derniere boite ferme la fenetre et rend la main, l'image redevient identique pixel pour pixel.
"""
import os
import shutil
import subprocess
import sys
import tempfile

from outils import Jeu, RACINE, ROM, lire_constantes, lire_symboles

sys.path.insert(0, os.path.join(RACINE, "tools"))
import police as police_mod  # noqa: E402
import textes  # noqa: E402
from dessins import ErreurDessin  # noqa: E402
from test_dialogue import appeler, case_fenetre, image, CAPTURES, TUILE  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
POLICE = police_mod.charger_police(DONNEES)
CODE_VERS_CAR = {c: ch for ch, c in POLICE.codes.items()}
# constantes du moteur (src/materiel.inc et src/dialogue.asm : DEF ... EQU, pas dans le fichier .sym)
# les numeros d'etat sont LUS dans src/materiel.inc (jamais ecrits ici)
_ETATS = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_[A-Z_]+")
ETAT_EXPLORATION, ETAT_DIALOGUE = _ETATS["ETAT_EXPLORATION"], _ETATS["ETAT_DIALOGUE"]
_DLG = lire_constantes(os.path.join(RACINE, "src", "dialogue.asm"), r"DLG_[A-Z_]+")
DLG_NETTOIE, DLG_ECRIT, DLG_ATTENTE = _DLG["DLG_NETTOIE"], _DLG["DLG_ECRIT"], _DLG["DLG_ATTENTE"]
DLG_EN_COURS, DLG_FINI, DLG_FINI_CHOIX = _DLG["DLG_EN_COURS"], _DLG["DLG_FINI"], _DLG["DLG_FINI_CHOIX"]
TUILE_FLECHE = POLICE.noms["cadre_b_suite"]
TUILE_BORD_BAS = POLICE.noms["cadre_b"]


# ------------------------------------------------------------------ l'outil
def lire(contenu, nom="essai.txt"):
    """Ecrit `contenu` dans un dossier temporaire et le fait lire par l'outil.
    Rend l'objet Textes ; leve ErreurDessin si l'outil refuse."""
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, nom), "w", encoding="utf-8") as f:
            f.write(contenu)
        return textes.charger_textes(DONNEES, dossier=tmp, police=POLICE)


def refus(v, nom, contenu, *morceaux):
    """Verifie que l'outil refuse `contenu` avec un message qui contient chaque morceau."""
    try:
        lire(contenu)
    except ErreurDessin as e:
        msg = str(e)
        v.verifier(f"refus : {nom}", all(m in msg for m in morceaux), True)
        if not all(m in msg for m in morceaux):
            print(f"      message obtenu : {msg}")
        return
    v.verifier(f"refus : {nom}", "accepte a tort", "refuse")


def test_outil_refuse_une_ligne_de_19_caracteres(v):
    refus(v, "ligne de 19 caracteres", "[t]\n" + "a" * 19 + "\n", "ligne 2", "19 caractères", "maximum est 18")
    # la limite exacte passe
    r = lire("[t]\n" + "a" * 18 + "\n")
    v.verifier("18 caracteres : accepte", [b.lignes for b in r.liste[0].boites], [["a" * 18]])


def test_outil_refus_boites_lignes_noms(v):
    refus(v, "4 lignes dans une boite", "[t]\na\nb\nc\nd\n", "ligne 5", "3 lignes au plus")
    refus(v, "5 boites dans un texte", "[t]\na\n---\nb\n---\nc\n---\nd\n---\ne\n", "plus de 4 boîtes")
    r = lire("[t]\na\n---\nb\n---\nc\n---\nd\n")
    v.verifier("4 boites : accepte", len(r.liste[0].boites), 4)
    refus(v, "nom de locuteur de 17 caracteres", "[t] " + "N" * 17 + "\nSalut\n", "17 caractères", "16")
    refus(v, "nom de locuteur d'une boite trop long", "[t]\n@ " + "N" * 17 + "\nSalut\n", "17 caractères")
    r = lire("[t] " + "N" * 16 + "\nSalut\n")
    v.verifier("nom de 16 caracteres : accepte", r.liste[0].boites[0].locuteur[0], "N" * 16)


def test_outil_refus_caracteres_et_symboles(v):
    refus(v, "caractere absent de la police", "[t]\nBonjour ☺\n", "ligne 2", "☺", "absent de la police")
    refus(v, "caractere absent (tilde)", "[t]\na~b\n", "~", "absent de la police")
    refus(v, "symbole inconnu", "[t]\na <FUSEE>\n", "<FUSEE>", "inconnu")
    refus(v, "prenom pas encore gere", "[t]\nBonjour <PRENOM>\n", "n'existe pas encore")
    refus(v, "code { } inconnu", "[t]\n{danse}\n", "{danse}", "inconnu")
    refus(v, "pause sans nombre", "[t]\na{pause}\n", "pause N")
    refus(v, "pause de 0 image", "[t]\na{pause 0}\n", "entre 1 et 255")
    refus(v, "pause de 256 images", "[t]\na{pause 256}\n", "entre 1 et 255")
    refus(v, "accolade non fermee", "[t]\na{pause 5\n", "sans « } »")
    # les symboles comptent pour 1, les pauses pour 0, \; est un point-virgule
    r = lire("[t]\n" + "<COEUR>" * 18 + "\n" + "a" * 18 + "{pause 9}\n\\;" + "b" * 17 + "\n")
    v.verifier("symboles et pause : 18 caracteres chacune, accepte", len(r.liste[0].boites[0].lignes), 3)
    v.verifier("\\; donne un point-virgule", r.liste[0].boites[0].octets.count(POLICE.codes[";"]), 1)
    # le prenom ou le titre ne sont pas dans les textes d'essai : textes neutres
    r = lire(open(os.path.join(DONNEES, "textes", "essai.txt"), encoding="utf-8").read())
    mots = " ".join(" ".join(b.lignes) for t in r.liste for b in t.boites).lower()
    v.verifier("textes d'essai neutres (ni monsieur ni madame)", ("monsieur" in mots, "madame" in mots), (False, False))


def test_outil_refus_structure(v):
    refus(v, "texte vide", "[vide]\n[autre]\nSalut\n", "« vide » est vide")
    refus(v, "texte vide en fin de fichier", "[autre]\nSalut\n[vide]\n", "« vide » est vide")
    refus(v, "boite vide", "[t]\na\n---\n---\nb\n", "boîte vide")
    refus(v, "boite vide apres un locuteur", "[t]\na\n---\n@ Quelquun\n[u]\nb\n", "boîte vide")
    refus(v, "nom de texte en double", "[t]\na\n[t]\nb\n", "« t » existe déjà", "ligne 3")
    refus(v, "nom de texte invalide", "[Bonjour]\na\n", "nom de texte", "minuscules")
    refus(v, "nom de texte manquant", "[]\na\n", "nom du texte")
    refus(v, "du texte avant le premier nom", "Salut\n[t]\na\n", "ligne 1", "avant le premier")
    refus(v, "@ au milieu d'une boite", "[t]\na\n@ X\nb\n", "première ligne de la boîte")
    refus(v, "choix pas a la fin", "[t]\na\n{choix}\n> x\n> y\n---\nb\n", "boîte qui n'est pas la dernière")
    refus(v, "choix suivi de texte", "[t]\na\n{choix}\nb\n", "dernière ligne")
    refus(v, "choix avec du texte", "[t]\na {choix}\n", "seul sur sa ligne")
    refus(v, "choix sans texte avant", "[t]\n{choix}\n", "suivre au moins une ligne")


def test_outil_deux_fichiers_meme_nom(v):
    with tempfile.TemporaryDirectory() as tmp:
        for f in ("a.txt", "b.txt"):
            with open(os.path.join(tmp, f), "w", encoding="utf-8") as h:
                h.write("[meme]\nSalut\n")
        try:
            textes.charger_textes(DONNEES, dossier=tmp, police=POLICE)
            v.verifier("meme nom dans deux fichiers refuse", "accepte", "refuse")
        except ErreurDessin as e:
            v.verifier("meme nom dans deux fichiers refuse (cite l'autre fichier)", "a.txt" in str(e) and "b.txt" in str(e), True)


def test_outil_trop_de_texte_pour_les_banques(v):
    gros = "".join(f"[t{i}]\n" + "x" * 18 + "\n" + "y" * 18 + "\n" + "z" * 18 + "\n---\n" + "w" * 18 + "\n"
                   for i in range(2400))
    # T65 : 11 a 15, puis la suite 16 a 20 (10 banques, environ 2 000 textes de 78 octets) : 2 400 ne tiennent plus
    refus(v, "plus de place dans les banques 11 a 20", gros, "ne tiennent pas dans les banques 11 à 20")


def test_outil_en_ligne_de_commande_refuse_de_fabriquer(v):
    """`python3 tools/textes.py` rend le code 1 et ecrit le message : `make` s'arrete."""
    with tempfile.TemporaryDirectory() as tmp:
        d = os.path.join(tmp, "donnees")
        shutil.copytree(DONNEES, d)
        with open(os.path.join(d, "textes", "faux.txt"), "w", encoding="utf-8") as f:
            f.write("[faux]\n" + "a" * 19 + "\n")
        p = subprocess.run([sys.executable, "-I", os.path.join(RACINE, "tools", "textes.py"), d, os.path.join(tmp, "sortie")],
                           capture_output=True, text=True)
        v.verifier("code de sortie 1", p.returncode, 1)
        v.verifier("message : fichier, ligne et limite", "faux.txt ligne 2" in p.stderr and "19 caractères" in p.stderr, True)
        v.verifier("aucune donnee fabriquee", os.path.exists(os.path.join(tmp, "sortie", "textes.inc")), False)


def test_les_textes_sont_dans_la_cartouche(v):
    """Chaque texte est range dans une banque de textes, a l'adresse de la table, octet pour octet."""
    res = textes.charger_textes(DONNEES)
    sym = lire_symboles()
    banque_table, adr_table = sym["TableTextes"]
    table = banque_table * 0x4000 + adr_table - 0x4000
    with open(ROM, "rb") as f:
        rom = f.read()
    v.verifier("T64 : la table n'est plus en banque 0 : elle est dans la premiere banque des textes", banque_table, textes.BANQUE_PREMIERE)
    v.verifier("la table fait 3 octets par texte", sym["TableTextesFin"][1] - adr_table, 3 * len(res.liste))
    v.verifier("4 textes d'essai au moins", len(res.liste) >= 4, True)
    for t in res.liste:
        e = rom[table + 3 * t.numero: table + 3 * t.numero + 3]
        banque, adr = e[0], e[1] | (e[2] << 8)
        v.verifier(f"{t.nom} : banque de textes (11 a 15, pas la banque 0)", 11 <= banque <= 15, True)
        v.verifier(f"{t.nom} : adresse en $4000-$7FFF", 0x4000 <= adr < 0x8000, True)
        debut = banque * 0x4000 + adr - 0x4000
        v.verifier(f"{t.nom} : octets de la cartouche = octets de l'outil", rom[debut:debut + len(t.octets)], t.octets)


# ---------------------------------------------------------------- le moteur
def demarrer():
    jeu = Jeu()
    jeu.attendre(180)
    return jeu


def lancer(jeu, nom):
    n = textes.charger_textes(DONNEES).numero(nom)
    appeler(jeu, "LancerTexte", bc=n)
    return n


def ligne_boite(jeu, i):
    """Les 18 cases de la ligne de texte i (0-2) de la boite, en caracteres."""
    return "".join(CODE_VERS_CAR[case_fenetre(jeu, 1 + k, 1 + i)[0]] for k in range(18))


def rangee0(jeu):
    return [case_fenetre(jeu, c, 0)[0] for c in range(20)]


def nb_lettres(jeu):
    """Nombre de lettres (hors espaces) ecrites dans les 3 lignes de la boite."""
    return sum(1 for i in range(3) for k in range(18) if case_fenetre(jeu, 1 + k, 1 + i)[0] != 0x20)


def lus(jeu):
    """Adresse du prochain octet du texte a lire (wDlgPtr, 16 bits)."""
    a = jeu.adresse("wDlgPtr")
    return jeu.pb.memory[a] | (jeu.pb.memory[a + 1] << 8)


def appuyer_a(jeu, images=2):
    jeu.pb.button_press("a")
    jeu.pb.tick(images)
    jeu.pb.button_release("a")
    jeu.pb.tick(1)


def attendre_phase(jeu, phase, images_max=200):
    for _ in range(images_max):
        if jeu.lire("wDlgPhase") == phase and jeu.lire("hEtat") == ETAT_DIALOGUE:
            return True
        jeu.pb.tick(1)
    return False


def attendre_etat(jeu, etat, images_max=200):
    for _ in range(images_max):
        if jeu.lire("hEtat") == etat:
            return True
        jeu.pb.tick(1)
    return False


def attendre_tout_ecrit(jeu):
    assert attendre_phase(jeu, DLG_ATTENTE), "la boite n'est jamais devenue pleine"
    jeu.pb.tick(2)


def test_lancer_texte_inconnu_ne_change_rien(v):
    jeu = demarrer()
    avant = image(jeu)
    appeler(jeu, "LancerTexte", bc=textes.charger_textes(DONNEES).liste[-1].numero + 1)
    jeu.attendre(5)
    v.verifier("numero inconnu : etat exploration", jeu.lire("hEtat"), ETAT_EXPLORATION)
    v.verifier("numero inconnu : boite fermee", jeu.lire("hBoite"), 0)
    v.verifier("numero inconnu : image inchangee", bool((image(jeu) == avant).all()), True)
    # un numero de 16 bits tres grand. Avant : 0x0100 (256) ; il y a plus de 256 textes depuis le jalon 4 (284 : 256 est un vrai texte)
    appeler(jeu, "LancerTexte", bc=0xFF00)
    jeu.attendre(3)
    v.verifier("numero 65280 : etat exploration", jeu.lire("hEtat"), ETAT_EXPLORATION)
    jeu.fin()


def test_lettre_par_lettre_puis_a_affiche_tout_puis_boite_suivante_puis_ferme(v):
    jeu = demarrer()
    m = jeu.pb.memory
    avant = image(jeu)
    x0, y0 = jeu.position()

    lancer(jeu, "essai_accueil")
    v.verifier("etat DIALOGUE", jeu.lire("hEtat"), ETAT_DIALOGUE)
    v.verifier("boite ouverte", jeu.lire("hBoite"), 1)
    v.verifier("resultat : en cours", jeu.lire("wDlgResultat"), DLG_EN_COURS)
    v.verifier("rythme par defaut : 2 images par lettre", jeu.lire("wDlgRythme"), 2)

    # --- boite 1 : lettre par lettre
    assert attendre_phase(jeu, DLG_ECRIT), "l'ecriture ne commence jamais"
    suite = [nb_lettres(jeu)]
    debut = lus(jeu)
    for _ in range(40):
        jeu.pb.tick(1)
        suite.append(nb_lettres(jeu))
    v.verifier("le texte n'est pas la d'un coup : debut vide", suite[0], 0)
    v.verifier("une lettre au plus par image", all(b - a in (0, 1) for a, b in zip(suite, suite[1:])), True)
    v.verifier("toutes les 2 images : 40 images = 18 a 22 octets lus", 18 <= lus(jeu) - debut <= 22, True)
    v.verifier("la boite n'est pas pleine apres 40 images (texte de 43 lettres)", jeu.lire("wDlgPhase"), DLG_ECRIT)
    v.verifier("locuteur : espace, Gendarme, espace dans le bord du haut",
               [CODE_VERS_CAR.get(c, "#") for c in rangee0(jeu)[1:11]], list(" Gendarme "))
    v.verifier("le reste du bord du haut est intact", rangee0(jeu)[11:19], [TUILE["H"]] * 8)
    v.verifier("le gendarme ne bouge pas", jeu.position(), (x0, y0))
    # le gendarme ne marche pas pendant un dialogue
    jeu.pb.button_press("right")
    jeu.attendre(10)
    jeu.pb.button_release("right")
    v.verifier("la croix ne le deplace pas", jeu.position(), (x0, y0))

    # --- A : tout d'un coup
    appuyer_a(jeu)
    jeu.attendre(3)
    v.verifier("A : phase = boite pleine", jeu.lire("wDlgPhase"), DLG_ATTENTE)
    v.verifier("A : ligne 1 complete", ligne_boite(jeu, 0), "Bonjour, je suis".ljust(18))
    v.verifier("A : ligne 2 complete", ligne_boite(jeu, 1), "de la brigade de".ljust(18))
    v.verifier("A : ligne 3 complete", ligne_boite(jeu, 2), "Saint-Aubin.".ljust(18))
    v.verifier("A : toujours la 1re boite (pas de saut)", jeu.lire("hEtat"), ETAT_DIALOGUE)

    # --- la fleche clignote
    vues = set()
    for _ in range(80):
        vues.add(case_fenetre(jeu, 18, 4)[0])
        jeu.pb.tick(1)
    v.verifier("la fleche clignote (suite et bord en alternance)", vues, {TUILE_FLECHE, TUILE_BORD_BAS})
    v.verifier("la boite attend toujours (pas de passage tout seul)", jeu.lire("wDlgPhase"), DLG_ATTENTE)

    # --- A : boite suivante
    appuyer_a(jeu)
    assert attendre_phase(jeu, DLG_ECRIT)
    jeu.attendre(2)                     # le temps que la file d'ecritures soit passee a l'ecran
    v.verifier("boite 2 : texte de la boite 1 efface (au plus la 1re lettre de la boite 2)",
               (ligne_boite(jeu, 0).strip() in ("", "O"), ligne_boite(jeu, 1).strip(), ligne_boite(jeu, 2).strip()), (True, "", ""))
    v.verifier("boite 2 : la fleche est redevenue le bord", case_fenetre(jeu, 18, 4)[0], TUILE_BORD_BAS)
    jeu.attendre(30)
    v.verifier("boite 2 : en cours d'ecriture", jeu.lire("wDlgPhase"), DLG_ECRIT)
    appuyer_a(jeu)
    jeu.attendre(3)
    v.verifier("boite 2 : A affiche tout", jeu.lire("wDlgPhase"), DLG_ATTENTE)
    v.verifier("boite 2 : ligne 1 (accents)", ligne_boite(jeu, 0), "Où étiez-vous hier".ljust(18))
    v.verifier("boite 2 : ligne 2 (accents)", ligne_boite(jeu, 1), "soir, c'était où ?".ljust(18))
    v.verifier("boite 2 : ligne 3", ligne_boite(jeu, 2), "Pas loin d'ici ?".ljust(18))
    jeu.photo("T15_boite2")
    jeu.pb.screen.image.convert("RGB").resize((480, 432), 0).save(os.path.join(CAPTURES, "T15-accents.png"))

    # --- boite 3 : sans locuteur
    appuyer_a(jeu)
    assert attendre_phase(jeu, DLG_ECRIT)
    v.verifier("boite 3 : plus de nom, le bord du haut est entier", rangee0(jeu)[1:19], [TUILE["H"]] * 18)
    appuyer_a(jeu)
    jeu.attendre(3)
    v.verifier("boite 3 : ligne 1", ligne_boite(jeu, 0), "Le garçon est là !".ljust(18))
    v.verifier("boite 3 : ligne 2", ligne_boite(jeu, 1), "Ça fait plaisir…".ljust(18))
    v.verifier("boite 3 : ligne 3", ligne_boite(jeu, 2), "Merci beaucoup.".ljust(18))
    v.verifier("boite 3 : c'est la derniere", jeu.lire("wDlgSortie"), 1)
    jeu.photo("T15_boite3")
    jeu.pb.screen.image.convert("RGB").resize((480, 432), 0).save(os.path.join(CAPTURES, "T15-derniere-boite.png"))

    # --- A : fermeture
    appuyer_a(jeu)
    jeu.attendre(3)
    v.verifier("la derniere boite ferme : etat exploration", jeu.lire("hEtat"), ETAT_EXPLORATION)
    v.verifier("boite fermee", jeu.lire("hBoite"), 0)
    v.verifier("fenetre eteinte", (m[0xFF40] >> 5) & 1, 0)
    v.verifier("resultat : fini", jeu.lire("wDlgResultat"), DLG_FINI)
    v.verifier("image identique pixel pour pixel", bool((image(jeu) == avant).all()), True)
    # la main est rendue : le gendarme marche de nouveau
    jeu.tenir("right", 10)
    v.verifier("le gendarme marche de nouveau", jeu.position()[0] > x0, True)
    jeu.fin()


def test_a_ne_depasse_pas_une_boite(v):
    """Un seul A = une seule boite : apres A (tout afficher), la boite 1 reste ; apres un 2e A, la 2 commence."""
    jeu = demarrer()
    lancer(jeu, "essai_accueil")
    assert attendre_phase(jeu, DLG_ECRIT)
    appuyer_a(jeu)                      # tout afficher
    attendre_tout_ecrit(jeu)
    v.verifier("apres un A : boite 1 pleine", ligne_boite(jeu, 0), "Bonjour, je suis".ljust(18))
    jeu.attendre(60)
    v.verifier("sans A, rien ne change", ligne_boite(jeu, 0), "Bonjour, je suis".ljust(18))
    jeu.fin()


def test_rythme_reglable(v):
    """wDlgRythme = 1 : une lettre par image (au lieu d'une toutes les 2 images)."""
    jeu = demarrer()
    lancer(jeu, "essai_accueil")
    jeu.pb.memory[jeu.adresse("wDlgRythme")] = 1
    assert attendre_phase(jeu, DLG_ECRIT)
    base = nb_lettres(jeu)
    jeu.attendre(21)
    obtenu = nb_lettres(jeu) - base
    v.verifier("rythme 1 : 17 a 21 lettres en 21 images", 17 <= obtenu <= 21, True)
    jeu.fin()


def test_pause_dans_le_texte(v):
    """{pause 30} arrete l'ecriture environ 30 images ; A l'ignore et affiche tout."""
    jeu = demarrer()
    lancer(jeu, "essai_pause")
    assert attendre_phase(jeu, DLG_ECRIT)
    suite = []
    for _ in range(120):
        suite.append(nb_lettres(jeu))
        jeu.pb.tick(1)
    plus_long = 0
    courant = 1
    for a, b in zip(suite, suite[1:]):
        courant = courant + 1 if a == b else 1
        if a > 0:
            plus_long = max(plus_long, courant)
    v.verifier("l'ecriture s'arrete 28 a 36 images (pause de 30)", 28 <= plus_long <= 36, True)
    v.verifier("« Un instant… » est ecrit avant la pause", ligne_boite(jeu, 0).startswith("Un instant…"), True)
    jeu.fin()
    # A pendant la pause : tout est affiche tout de suite
    jeu = demarrer()
    lancer(jeu, "essai_pause")
    assert attendre_phase(jeu, DLG_ECRIT)
    jeu.attendre(30)                    # en pleine pause
    appuyer_a(jeu)
    jeu.attendre(3)
    v.verifier("A pendant la pause : tout est la", (ligne_boite(jeu, 0), ligne_boite(jeu, 1)),
               ("Un instant…".ljust(18), "Voilà, c'est fait."))
    v.verifier("boite pleine", jeu.lire("wDlgPhase"), DLG_ATTENTE)
    jeu.fin()


def test_locuteur_court_et_accents_de_la_police(v):
    jeu = demarrer()
    lancer(jeu, "essai_court")
    assert attendre_phase(jeu, DLG_ECRIT)
    appuyer_a(jeu)
    jeu.attendre(3)
    v.verifier("locuteur Léa dans le bord du haut", [CODE_VERS_CAR.get(c, "#") for c in rangee0(jeu)[1:6]], list(" Léa "))
    v.verifier("ligne 1", ligne_boite(jeu, 0), "Oui, c'est ça !".ljust(18))
    v.verifier("lignes 2 et 3 vides", (ligne_boite(jeu, 1).strip(), ligne_boite(jeu, 2).strip()), ("", ""))
    v.verifier("une seule boite : le texte finit", jeu.lire("wDlgSortie"), 1)
    jeu.fin()
    jeu = demarrer()
    lancer(jeu, "essai_pause")
    assert attendre_phase(jeu, DLG_ECRIT)
    appuyer_a(jeu)
    attendre_tout_ecrit(jeu)
    appuyer_a(jeu)
    assert attendre_phase(jeu, DLG_ECRIT)
    appuyer_a(jeu)
    jeu.attendre(3)
    v.verifier("accents : ligne 1", ligne_boite(jeu, 0), "Un cœur, une île,".ljust(18))
    v.verifier("accents : ligne 2", ligne_boite(jeu, 1), "un être : où ça ?".ljust(18))
    v.verifier("accents : ligne 3", ligne_boite(jeu, 2), "« À côté », « là »".ljust(18))
    jeu.fin()


def test_texte_avec_choix_se_termine_et_le_dit(v):
    """{choix} : le texte s'affiche, puis les reponses (T18) ; A valide et le jeu rend la main avec DLG_FINI_CHOIX."""
    jeu = demarrer()
    lancer(jeu, "essai_choix")
    assert attendre_phase(jeu, DLG_ECRIT)
    appuyer_a(jeu)
    assert attendre_phase(jeu, 3)                    # DLG_CHOIX : les reponses sont a l'ecran
    v.verifier("un choix suit : en cours", jeu.lire("wDlgResultat"), DLG_EN_COURS)
    jeu.attendre(15)
    appuyer_a(jeu)
    jeu.attendre(3)
    v.verifier("rend la main", jeu.lire("hEtat"), ETAT_EXPLORATION)
    v.verifier("resultat : fini avec choix", jeu.lire("wDlgResultat"), DLG_FINI_CHOIX)
    jeu.fin()


def test_deux_textes_de_suite(v):
    """On peut relancer un texte apres la fin d'un autre : meme resultat, image toujours propre."""
    jeu = demarrer()
    avant = image(jeu)
    for nom in ("essai_court", "essai_court"):
        lancer(jeu, nom)
        assert attendre_phase(jeu, DLG_ECRIT)
        appuyer_a(jeu)
        attendre_tout_ecrit(jeu)
        appuyer_a(jeu)
        jeu.attendre(3)
        v.verifier(f"{nom} : fini", (jeu.lire("hEtat"), jeu.lire("wDlgResultat")), (ETAT_EXPLORATION, DLG_FINI))
    v.verifier("image identique apres deux textes", bool((image(jeu) == avant).all()), True)
    jeu.fin()
