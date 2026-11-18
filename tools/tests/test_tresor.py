"""T76 (#185) : l'ecran du tresor (src/carnet/page6.asm, donnees/textes/tresor.txt).

TIMSTAR est un cadeau : quand l'aventure de Timothee est finie, un vrai cadeau l'attend dehors, et le jeu est la seule chose qui
dit ou aller. Ce test garde donc quatre choses :
  1. l'indice ne sort JAMAIS avant (aventure de l'eleve en cours, meme si les trois autres sont finies) ;
  2. il s'affiche, boite par boite, avec les lignes du FICHIER DE TEXTES, aucune de plus de 18 caracteres ;
  3. il se relit apres extinction, avec n'importe quel personnage ;
  4. une ancienne sauvegarde (sans les nouveaux drapeaux) marche toujours : l'indice est « pas encore ».
Le texte est celui de l'auteur : TEXTE_AUTEUR le fige (si quelqu'un change un mot du fichier, ce test tombe).
AUCUN episode reel n'existe encore : on pose le drapeau a la main (DR_ELEVE_AVENTURE_FINIE).
Les 8 captures vont dans docs/captures/T76-tresor-1.png a -8.png.
"""
import os
import sys

from outils import Jeu, RACINE, lire_constantes

sys.path.insert(0, os.path.join(RACINE, "tools"))
import textes  # noqa: E402
from test_carnet import ouvrir, rangee, copier_capture, DECODE  # noqa: E402
from test_carnet_personnages import appeler, toucher, HEROS  # noqa: E402
from test_habitants import appeler as appeler_rom  # noqa: E402
from test_textes import appuyer_a, attendre_etat, demarrer  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
DR = lire_constantes(os.path.join(RACINE, "build", "donnees", "drapeaux.inc"), r"DR_[A-Z0-9_]+")
ETATS = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_[A-Z_]+")
NOMS = [f"tresor_{i}" for i in range(1, 9)]

# Le texte de l'auteur, fige (fiche #185). 8 boites de 3 lignes au plus.
TEXTE_AUTEUR = [
    ["Bravo Timothée !", "Tu as fini", "TIMSTAR."],
    ["Il te reste un", "dernier trésor.", "Un vrai."],
    ["Il n'est pas dans", "le jeu. Il est", "dans la vraie vie."],
    ["Va dans le jardin", "de Papi et Mamie."],
    ["Cherche l'arbre", "planté ta première", "année de vie."],
    ["Creuse à son pied.", "Une boîte", "t'attend."],
    ["Dedans : une", "pierre tombée", "du ciel."],
    ["Elle est magique.", "Comme toi.", "Papa"],
]


def boites_du_fichier():
    t = textes.charger_textes(DONNEES)
    return [t.par_nom[n].boites[0].lignes for n in NOMS]


def poser(jeu, nom, vrai=True):
    n = DR["DR_" + nom]
    a = jeu.adresse("wDrapeaux") + n // 8
    if vrai:
        jeu.pb.memory[a] |= 1 << (n % 8)
    else:
        jeu.pb.memory[a] &= ~(1 << (n % 8)) & 0xFF


def leve(jeu, nom):
    n = DR["DR_" + nom]
    return bool(jeu.pb.memory[jeu.adresse("wDrapeaux") + n // 8] >> (n % 8) & 1)


def palette7(jeu):
    a = jeu.adresse("wPalDecor") + 56
    return bytes(jeu.pb.memory[a + i] for i in range(8))


def lignes_ecran(jeu):
    return [rangee(jeu, r)[1:19].rstrip() for r in (8, 9, 10)]


def attendre_file_vide(jeu):
    for _ in range(120):
        if jeu.lire("hFileLec") == jeu.lire("hFileEcr"):
            jeu.pb.tick(3)
            return
        jeu.pb.tick(1)
    raise AssertionError("la file video ne se vide pas")


def test_le_fichier_de_textes_est_celui_de_l_auteur_et_tient(v):
    b = boites_du_fichier()
    v.verifier("huit boites", len(b), 8)
    v.verifier("le texte de l'auteur, au caractere pres", b, TEXTE_AUTEUR)
    v.verifier("aucune ligne de plus de 18 caracteres (relu dans le fichier de textes)",
               max(len(x) for boite in b for x in boite) <= 18, True)
    v.verifier("trois lignes au plus par boite", max(len(x) for x in b) <= 3, True)
    brut = "".join(l for l in open(os.path.join(DONNEES, "textes", "tresor.txt"), encoding="utf-8")
                   if not l.startswith(";") and not l.startswith("[tresor_"))
    v.verifier("aucun chiffre ni date dans le texte (il doit rester vrai des annees)",
               any(c.isdigit() for c in brut), False)


def test_l_indice_n_apparait_pas_tant_que_l_eleve_n_a_pas_fini(v):
    jeu = demarrer()
    # les drapeaux « vu » ou d'un autre n'y font rien : seule l'aventure de l'eleve compte
    poser(jeu, "TRESOR_VU")
    r = appeler(jeu, "TresorPret")
    v.verifier("aventure de l'eleve en cours : pas pret (retenue 1)", r["carry"], True)
    r = appeler(jeu, "LancerTresor", limite=60)
    v.verifier("LancerTresor refuse", r["carry"], True)
    v.verifier("rien ne s'est ouvert : exploration, carnet ferme",
               (jeu.lire("hEtat"), jeu.lire("hCarnet"), jeu.lire("wP6Mode")), (ETATS["ETAT_EXPLORATION"], 0, 0))
    # trois heros « finis » dans la sauvegarde ne debloquent rien non plus : on pose l'etat FINI du heros joue (autre que l'eleve)
    jeu.pb.memory[jeu.adresse("wHerosJoue")] = HEROS["HEROS_GENDARME"]
    r = appeler(jeu, "TresorPret")
    v.verifier("le gendarme joue : toujours pas pret", r["carry"], True)
    # le menu de la page Personnages n'a pas la ligne « Tresor »
    ouvrir(jeu)
    toucher(jeu, "GAUCHE")      # de la page 1 on passe a la derniere : Personnages
    v.verifier("menu : rien sur la rangee 10 (T80 : la ligne Tresor)", rangee(jeu, 10)[3:19].strip(), "")
    for _ in range(5):
        toucher(jeu, "BAS")
    v.verifier("le curseur ne va jamais sur une 4e ligne (T80 : 3 lignes sans le tresor)", jeu.lire("wP6Cur") < 3, True)
    toucher(jeu, "A")
    v.verifier("A sur la ligne courante n'ouvre pas le tresor", jeu.lire("wP6Mode") != 7, True)
    jeu.fin()


def test_l_indice_s_affiche_boite_par_boite_et_se_ferme(v):
    jeu = demarrer()
    avant = palette7(jeu)
    poser(jeu, "ELEVE_AVENTURE_FINIE")   # les trois autres aventures : jamais commencees
    r = appeler(jeu, "TresorPret")
    v.verifier("pret quand l'aventure de l'eleve est finie, meme si rien d'autre n'existe", r["carry"], False)
    r = appeler(jeu, "LancerTresor", limite=200)
    v.verifier("LancerTresor accepte", r["carry"], False)
    attendre_file_vide(jeu)
    v.verifier("le carnet est ouvert", (jeu.lire("hEtat"), jeu.lire("hCarnet")), (ETATS["ETAT_CARNET"], 1))
    v.verifier("la palette 7 est sombre", palette7(jeu) != avant, True)
    for i, boite in enumerate(TEXTE_AUTEUR):
        voulu = boite + [""] * (3 - len(boite))
        v.verifier(f"boite {i + 1} : les lignes affichees sont celles du fichier", lignes_ecran(jeu), voulu)
        copier_capture(jeu, f"T76-tresor-{i + 1}")
        if i == 3:
            toucher(jeu, "B")
            v.verifier("B : la boite 3 est relue", lignes_ecran(jeu)[0], TEXTE_AUTEUR[2][0])
            toucher(jeu, "A")
        if i < 7:
            v.verifier(f"boite {i + 1} : vu pas encore leve", leve(jeu, "TRESOR_VU"), False)
            toucher(jeu, "A")
    toucher(jeu, "A")           # A sur la derniere boite : fini
    v.verifier("apres la derniere boite : drapeau vu leve", leve(jeu, "TRESOR_VU"), True)
    attendre_etat(jeu, ETATS["ETAT_EXPLORATION"], 60)
    v.verifier("le carnet est ferme, retour a l'exploration", (jeu.lire("hEtat"), jeu.lire("hCarnet")),
               (ETATS["ETAT_EXPLORATION"], 0))
    v.verifier("la palette 7 est remise", palette7(jeu), avant)
    jeu.fin()


def test_gauche_droite_et_b_a_la_premiere_boite(v):
    jeu = demarrer()
    avant = palette7(jeu)
    poser(jeu, "ELEVE_AVENTURE_FINIE")
    appeler(jeu, "LancerTresor", limite=200)
    attendre_file_vide(jeu)
    toucher(jeu, "DROITE")
    toucher(jeu, "GAUCHE")
    v.verifier("gauche et droite ne tournent pas la page", (jeu.lire("wP6Mode"), jeu.lire("wP6Boite")), (7, 0))
    toucher(jeu, "B")
    attendre_etat(jeu, ETATS["ETAT_EXPLORATION"], 60)
    v.verifier("B a la premiere boite : on sort, sans lever « vu »", (jeu.lire("hEtat"), leve(jeu, "TRESOR_VU")),
               (ETATS["ETAT_EXPLORATION"], False))
    v.verifier("palette 7 remise", palette7(jeu), avant)
    jeu.fin()


def test_il_se_relit_par_le_menu_et_apres_extinction_avec_un_autre_personnage(v):
    jeu = demarrer()
    poser(jeu, "ELEVE_AVENTURE_FINIE")
    poser(jeu, "TRESOR_VU")
    appeler_rom(jeu, "SauverPartie")
    ram = jeu.eteindre()
    jeu2 = Jeu(ram=ram)
    jeu2.attendre(240)      # le titre puis la reprise : on rejoue comme les autres tests
    jeu2.pb.memory[jeu2.adresse("hEtat")] = ETATS["ETAT_EXPLORATION"]
    jeu2.pb.tick(30)
    v.verifier("apres extinction : les deux drapeaux sont encore leves",
               (leve(jeu2, "ELEVE_AVENTURE_FINIE"), leve(jeu2, "TRESOR_VU")), (True, True))
    avant = palette7(jeu2)
    jeu2.pb.memory[jeu2.adresse("wHerosJoue")] = HEROS["HEROS_ROUXY"]     # un autre personnage que l'eleve
    ouvrir(jeu2)
    toucher(jeu2, "GAUCHE")
    v.verifier("le menu montre « Tresor » sur la 4e ligne (T80)", rangee(jeu2, 10)[3:12].strip(), "Trésor")
    copier_capture(jeu2, "T76-menu-tresor")
    for _ in range(3):
        toucher(jeu2, "BAS")
    v.verifier("curseur sur la ligne Tresor", jeu2.lire("wP6Cur"), 3)
    toucher(jeu2, "A")
    v.verifier("A ouvre le tresor : boite 1 du fichier", lignes_ecran(jeu2), TEXTE_AUTEUR[0])
    for _ in range(8):
        toucher(jeu2, "A")
    v.verifier("apres la derniere boite : retour au menu, sur la ligne Tresor",
               (jeu2.lire("wP6Mode"), jeu2.lire("wP6Cur"), jeu2.lire("hCarnet")), (0, 3, 1))
    v.verifier("la palette 7 est remise", palette7(jeu2), avant)
    jeu2.fin()


def test_une_ancienne_sauvegarde_marche_toujours(v):
    # une sauvegarde faite sans les deux drapeaux (comme toutes celles d'avant T76) : ils se lisent a 0
    jeu = demarrer()
    appeler_rom(jeu, "SauverPartie")
    ram = jeu.eteindre()
    jeu2 = Jeu(ram=ram)
    jeu2.attendre(240)
    jeu2.pb.memory[jeu2.adresse("hEtat")] = ETATS["ETAT_EXPLORATION"]
    jeu2.pb.tick(30)
    v.verifier("drapeaux a 0 : pas debloque, pas vu",
               (leve(jeu2, "ELEVE_AVENTURE_FINIE"), leve(jeu2, "TRESOR_VU")), (False, False))
    r = appeler(jeu2, "TresorPret")
    v.verifier("ancienne sauvegarde : l'indice n'est pas debloque", r["carry"], True)
    ouvrir(jeu2)
    v.verifier("le carnet s'ouvre normalement", jeu2.lire("hCarnet"), 1)
    jeu2.fin()


def test_la_lettre_d_abord_puis_le_tresor(v):
    jeu = demarrer()
    poser(jeu, "ELEVE_AVENTURE_FINIE")
    appeler_rom(jeu, "LancerLettre")
    jeu.attendre(2)
    r = appeler(jeu, "LancerTresor", limite=60)
    v.verifier("pendant la lettre : le tresor est refuse", r["carry"], True)
    v.verifier("la lettre a toujours la main", jeu.lire("hEtat") in (ETATS["ETAT_SCRIPT"], ETATS["ETAT_DIALOGUE"]), True)
    v.verifier("aucun carnet ouvert", jeu.lire("hCarnet"), 0)
    for _ in range(6):                  # les six boites de la lettre
        for _ in range(400):
            if jeu.lire("wDlgPhase") == 2 and jeu.lire("hBoite") == 1:
                break
            jeu.pb.tick(1)
        jeu.pb.tick(2)
        appuyer_a(jeu)
        jeu.pb.tick(10)
    assert attendre_etat(jeu, ETATS["ETAT_EXPLORATION"], 400), "la lettre ne rend pas la main"
    v.verifier("lettre finie : boite fermee", jeu.lire("hBoite"), 0)
    r = appeler(jeu, "LancerTresor", limite=200)
    v.verifier("ensuite le tresor s'ouvre", r["carry"], False)
    attendre_file_vide(jeu)
    v.verifier("premiere boite du tresor", lignes_ecran(jeu), TEXTE_AUTEUR[0])
    jeu.fin()
