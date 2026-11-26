"""T17 : les drapeaux (donnees/drapeaux.txt, tools/drapeaux.py) et les commandes de script qui s'en servent
(poser, oter, si, sinon, aller : src/script.asm).

1. L'outil (sans emulateur) : il fabrique les constantes DR_<NOM> ; il refuse un nom invalide, un doublon, un nom
   reserve, un drapeau sans commentaire, plus de 128 drapeaux communs, un drapeau inconnu cite par un ecran (presence=,
   drapeau=) ou par un fichier de src/.
2. L'assembleur : une etiquette de saut d'une autre banque et un numero qui n'est pas un drapeau sont refuses.
3. L'emulateur : poser et oter changent le bon bit ; si et sinon sautent au bon endroit ; aller saute ; un
   personnage dont le drapeau est baisse reste absent, puis apparait (ou disparait) quand un script change le
   drapeau, a la fin du script ; le parleur garde son regard meme quand les places de wPresents changent.
4. Le vrai jeu : la deuxieme conversation avec l'habitant de la brigade, puis avec Lea, differe de la premiere ;
   les drapeaux sont leves ; le boulanger apparait sur la place apres la premiere parole de Lea.
Les essais a script sur mesure sont des copies de la cartouche (comme test_scripts.py).
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

from outils import Jeu, RACINE, lire_constantes, lire_symboles
import test_habitants as th
import test_scripts as ts
import test_transition as tt

sys.path.insert(0, os.path.join(RACINE, "tools"))
import cartes  # noqa: E402
import drapeaux  # noqa: E402
from dessins import ErreurDessin  # noqa: E402
from test_cartes import Copie  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
SRC = os.path.join(RACINE, "src")
CAPTURES = os.path.join(RACINE, "docs", "captures")
ETAT_EXPLORATION, ETAT_SCRIPT = ts.ETAT_EXPLORATION, ts.ETAT_SCRIPT
_DIR = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"DIR_[A-Z]+")
DIR_BAS, DIR_HAUT, DIR_GAUCHE, DIR_DROITE = _DIR["DIR_BAS"], _DIR["DIR_HAUT"], _DIR["DIR_GAUCHE"], _DIR["DIR_DROITE"]
QUI_PARLEUR = lire_constantes(os.path.join(RACINE, "src", "script.inc"), r"QUI_PARLEUR")["QUI_PARLEUR"]
RIEN = 0xFF
DERNIER = drapeaux.NB_MAX - 1          # le dernier octet de drapeau COMMUN (ticket PLACE : 63 ; au-dela, la zone haute est propre)


def constantes(chemin, motif):
    """{nom: valeur} des « DEF NOM EQU n » d'un fichier d'assembleur dont le nom suit le motif."""
    out = {}
    with open(chemin, encoding="utf-8") as f:
        for ligne in f:
            m = re.match(r"\s*DEF\s+(%s)\s+EQU\s+(\d+)" % motif, ligne)
            if m:
                out[m.group(1)] = int(m.group(2))
    return out


# les numeros de commande viennent de src/script.inc, ceux des drapeaux de build/donnees/drapeaux.inc
SC = constantes(os.path.join(SRC, "script.inc"), r"SC_[A-Z]+")
DR = constantes(os.path.join(RACINE, "build", "donnees", "drapeaux.inc"), r"DR_[A-Z0-9_]+")
DR_NB = DR.pop("DR_NB")


def leve(jeu, numero):
    """Le drapeau numero est-il leve dans la memoire du jeu (wDrapeaux) ?"""
    return bool(jeu.pb.memory[jeu.adresse("wDrapeaux") + numero // 8] & (1 << (numero % 8)))


def fixer(jeu, numero, leve_=True):
    a = jeu.adresse("wDrapeaux") + numero // 8
    bit = 1 << (numero % 8)
    jeu.pb.memory[a] = (jeu.pb.memory[a] | bit) if leve_ else (jeu.pb.memory[a] & ~bit & 0xFF)


def monter(items, base=ts.ADR_ESSAI):
    """Assemble un script a la main : un entier ou une liste d'entiers = octets ; « :nom » = une etiquette ;
    ("si", drapeau, "nom"), ("sinon", drapeau, "nom"), ("aller", "nom") = un saut vers l'etiquette."""
    def taille(it):
        if isinstance(it, str):
            return 0
        if isinstance(it, tuple):
            return {"si": 4, "sinon": 4, "aller": 3}[it[0]]
        return len(it) if isinstance(it, list) else 1
    adresses, pos = {}, base
    for it in items:
        if isinstance(it, str):
            adresses[it[1:]] = pos
        pos += taille(it)
    out = []
    for it in items:
        if isinstance(it, str):
            continue
        if isinstance(it, tuple):
            cmd, *args = it
            a = adresses[args[-1]]
            out += [SC["SC_" + cmd.upper()]] + args[:-1] + [a & 255, a >> 8]
        else:
            out += it if isinstance(it, list) else [it]
    return out


def poser_(n):
    return [SC["SC_POSER"], n]


def oter_(n):
    return [SC["SC_OTER"], n]


FIN = [ts.SC_FIN]


def tourner_(qui, d):
    return [ts.SC_TOURNER, qui, d]


# ---------------------------------------------------------------- 1. l'outil

class DonneesDrapeaux:
    """Une copie de donnees/ ou l'on ecrit un autre drapeaux.txt."""

    def __enter__(self):
        self.tmp = tempfile.mkdtemp(prefix="t17-")
        self.donnees = os.path.join(self.tmp, "donnees")
        os.makedirs(self.donnees)
        return self

    def __exit__(self, *_):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def ecrire(self, texte):
        with open(os.path.join(self.donnees, "drapeaux.txt"), "w", encoding="utf-8") as f:
            f.write(texte)


def refus_outil(v, nom, texte, morceaux):
    with DonneesDrapeaux() as c:
        c.ecrire(texte)
        try:
            drapeaux.charger(c.donnees)
        except ErreurDessin as e:
            msg = str(e)
            v.verifier(f"{nom} : refusé", True, True)
            for m in morceaux:
                v.verifier(f"{nom} : le message dit « {m} »", m in msg, True)
            return
    v.verifier(f"{nom} : refusé", False, True)


def test_l_outil_fabrique_les_constantes(v):
    with DonneesDrapeaux() as c:
        c.ecrire("; commentaire\n\npremier   Le premier fait.\nsecond_un  Le deuxieme ; avec un point-virgule.\n")
        sortie = os.path.join(c.tmp, "sortie")
        drapeaux.fabriquer(c.donnees, sortie)
        with open(os.path.join(sortie, "drapeaux.inc"), encoding="utf-8") as f:
            t = f.read()
    v.verifier("le premier a le numéro 0", "DEF DR_PREMIER EQU 0" in t, True)
    v.verifier("le second a le numéro 1", "DEF DR_SECOND_UN EQU 1" in t, True)
    v.verifier("le commentaire est gardé, point-virgule compris", "Le deuxieme ; avec un point-virgule." in t, True)
    v.verifier("DR_NB = nombre de drapeaux", "DEF DR_NB EQU 2" in t, True)


def test_les_vrais_drapeaux(v):
    d = drapeaux.charger(DONNEES)
    v.verifier("les drapeaux du bourg existent", {"bourg01_habitant_vu", "bourg04_lea_vue", "bourg04_girard_venu"}
               <= set(d), True)
    communs = [x for x in d.values() if not x.propre and not x.evenement]     # T51 : un evenement a son octet dans PLAGE_EVENEMENTS
    v.verifier("numéros des communs = rang dans le fichier", [x.numero for x in communs], list(range(len(communs))))
    v.verifier("les constantes fabriquées sont les octets de l'outil", {x.symbole: x.octet for x in d.values()}, DR)
    v.verifier("DR_NB fabriqué", DR_NB, len(d))
    v.verifier("tous les symboles DR_ de src/ sont déclarés", drapeaux.verifier_sources(d, SRC) > 5, True)


def test_l_outil_refuse_les_drapeaux_faux(v):
    refus_outil(v, "nom avec majuscule", "Premier  Un fait.\n", ["Premier", "minuscules"])
    refus_outil(v, "nom avec accent", "égal  Un fait.\n", ["égal", "ligne 1"])
    refus_outil(v, "nom qui commence par un chiffre", "2eme  Un fait.\n", ["2eme"])
    refus_outil(v, "doublon", "un  Un fait.\ndeux  Un autre.\nun  Encore.\n", ["« un »", "déjà déclaré ligne 1", "ligne 3"])
    refus_outil(v, "nom réservé", "toujours  Un fait.\n", ["toujours", "réservé"])
    refus_outil(v, "nom réservé DR_NB", "nb  Un fait.\n", ["nb", "réservé"])
    refus_outil(v, "sans commentaire", "un\n", ["« un »", "pas de commentaire"])


def test_l_outil_refuse_plus_de_128_drapeaux_communs(v):
    # T29 : l'octet d'une commande atteint les communs 0 a NB_MAX - 1 (127 avant le ticket PLACE : les octets suivants sont la zone haute, propre)
    n = drapeaux.NB_MAX
    avec = "".join(f"d{i:03d}  Le drapeau numero {i}.\n" for i in range(n))
    with DonneesDrapeaux() as c:
        c.ecrire(avec)
        d = drapeaux.charger(c.donnees)
        v.verifier(f"{n} drapeaux communs passent", len(d), n)
        v.verifier(f"le dernier a le numéro {n - 1}", d[f"d{n - 1:03d}"].numero, n - 1)
    refus_outil(v, f"{n + 1} drapeaux", avec + "dtrop  Le drapeau de trop.\n",
                ["trop de drapeaux communs", str(n), f"ligne {n + 1}"])


def test_un_ecran_cite_un_drapeau_inconnu(v):
    """presence= et drapeau= : un drapeau pas declare dans donnees/drapeaux.txt est refuse, avec la ligne de l'ecran."""
    for option, ajout, ligne in (("presence=fantome", "perso habitant 3 10 regard=gauche presence=fantome", "perso habitant 3 10"),
                                 ("drapeau=fantome", "declencheur 4 10 2 1 mode=a drapeau=fantome script=Dire\nperso habitant 3 10",
                                  "perso habitant 3 10")):
        with Copie() as c:
            c.remplacer(ligne, ajout, "ecrans", "bourg-01.txt")
            try:
                c.charger()
            except ErreurDessin as e:
                msg = str(e)
                v.verifier(f"{option} : refusé", True, True)
                v.verifier(f"{option} : le message nomme le drapeau", "« fantome »" in msg and "inconnu" in msg, True)
                v.verifier(f"{option} : il dit où le déclarer", "donnees/drapeaux.txt" in msg, True)
                v.verifier(f"{option} : il donne le fichier d'écran", "bourg-01.txt ligne" in msg, True)
            else:
                v.verifier(f"{option} : refusé", False, True)
    # le même écran passe quand le drapeau est déclaré
    with Copie() as c:
        c.remplacer("perso habitant 3 10", "perso habitant 3 10 regard=gauche presence=fantome", "ecrans", "bourg-01.txt")
        c.ecrire("fantome  Un drapeau declare.\n", "drapeaux.txt")
        ecrans, *_ = c.charger()
        v.verifier("drapeau déclaré : l'écran passe", ecrans["BOURG-01"].persos[0]["presence"], "fantome")


def test_un_fichier_de_src_cite_un_drapeau_inconnu(v):
    d = drapeaux.charger(DONNEES)
    tmp = tempfile.mkdtemp(prefix="t17-src-")
    try:
        with open(os.path.join(tmp, "a.asm"), "w") as f:
            f.write("    poser DR_BOURG04_LEA_VUE    ; ok\n    ; poser DR_EN_COMMENTAIRE\n    db DR_TOUJOURS, DR_AUCUN, DR_NB\n")
        v.verifier("les drapeaux déclarés, les symboles spéciaux et les commentaires passent",
                   drapeaux.verifier_sources(d, tmp), 1)
        with open(os.path.join(tmp, "b.asm"), "w") as f:
            f.write("; debut\n    poser DR_FANTOME\n")
        try:
            drapeaux.verifier_sources(d, tmp)
        except ErreurDessin as e:
            msg = str(e)
            v.verifier("drapeau inconnu dans src/ : refusé", True, True)
            v.verifier("le message dit le fichier, la ligne et le nom", "b.asm ligne 2" in msg and "DR_FANTOME" in msg, True)
            v.verifier("il dit où le déclarer", "donnees/drapeaux.txt" in msg and "fantome" in msg, True)
        else:
            v.verifier("drapeau inconnu dans src/ : refusé", False, True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_la_ligne_de_commande_refuse_avec_un_code_d_erreur(v):
    with DonneesDrapeaux() as c:
        c.ecrire("un  Un fait.\nun  Le meme.\n")
        r = subprocess.run([sys.executable, "-I", os.path.join(RACINE, "tools", "drapeaux.py"), c.donnees,
                            os.path.join(c.tmp, "sortie")], capture_output=True, text=True)
        v.verifier("code de sortie 1", r.returncode, 1)
        v.verifier("message ERREUR (drapeaux)", "ERREUR (drapeaux)" in r.stderr and "déjà déclaré" in r.stderr, True)
        v.verifier("rien n'est fabriqué", os.path.exists(os.path.join(c.tmp, "sortie", "drapeaux.inc")), False)


# ---------------------------------------------------------------- 2. l'assembleur

def assembler(v_nom, source):
    """Assemble et lie un petit fichier qui inclut drapeaux.inc et script.inc. Rend (code de sortie, messages)."""
    tmp = tempfile.mkdtemp(prefix="t17-asm-")
    try:
        with open(os.path.join(tmp, "essai.asm"), "w") as f:
            f.write('INCLUDE "drapeaux.inc"\nINCLUDE "script.inc"\nDEF DR_TOUJOURS EQU $FF\nDEF DR_AUCUN EQU $FF\n' + source)
        a = subprocess.run(["rgbasm", "-I", SRC, "-I", os.path.join(RACINE, "build", "donnees"), "-o",
                            os.path.join(tmp, "essai.o"), os.path.join(tmp, "essai.asm")], capture_output=True, text=True)
        if a.returncode:
            return a.returncode, a.stderr
        b = subprocess.run(["rgblink", "-o", os.path.join(tmp, "essai.gb"), os.path.join(tmp, "essai.o")],
                           capture_output=True, text=True)
        return b.returncode, b.stderr
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_l_assembleur_controle_les_etiquettes_et_les_drapeaux(v):
    bon = ('SECTION "s", ROMX, BANK[9]\nDebut:\n    si DR_BOURG04_LEA_VUE, .la\n    sinon DR_BOURG04_LEA_VUE, .la\n'
           '    aller .la\n    poser DR_BOURG04_LEA_VUE\n    oter DR_BOURG04_LEA_VUE\n.la\n    fin\n')
    code, msg = assembler("bon", bon)
    v.verifier("un script correct s'assemble et se lie", (code, msg), (0, ""))
    for cmd, ligne in (("si", "si DR_BOURG04_LEA_VUE, Loin"), ("sinon", "sinon DR_BOURG04_LEA_VUE, Loin"), ("aller", "aller Loin")):
        code, msg = assembler(cmd, 'SECTION "a", ROMX, BANK[9]\n    ' + ligne + '\n    fin\n'
                                   'SECTION "b", ROMX, BANK[10]\nLoin:\n    fin\n')
        v.verifier(f"{cmd} vers une autre banque : refusé", code != 0, True)
        v.verifier(f"{cmd} vers une autre banque : le message le dit", "meme banque" in msg, True)
    code, msg = assembler("ok", 'SECTION "a", ROMX, BANK[9]\n    si DR_BOURG04_LEA_VUE, Pres\nPres:\n    fin\n'
                                'SECTION "b", ROMX, BANK[9]\nAutre:\n    aller Pres\n')
    v.verifier("deux sections de la même banque : accepté", (code, msg), (0, ""))
    for cmd in ("poser", "oter"):
        code, msg = assembler(cmd, 'SECTION "a", ROMX, BANK[9]\n    %s DR_TOUJOURS\n' % cmd)
        v.verifier(f"{cmd} DR_TOUJOURS : refusé", code != 0 and "pas un drapeau" in msg, True)
    code, msg = assembler("si", 'SECTION "a", ROMX, BANK[9]\nX:\n    si DR_AUCUN, X\n')
    v.verifier("si DR_AUCUN : refusé", code != 0 and "pas un drapeau" in msg, True)
    code, msg = assembler("inconnu", 'SECTION "a", ROMX, BANK[9]\n    poser DR_N_EXISTE_PAS\n')
    v.verifier("drapeau non défini : refusé par l'assembleur", code != 0, True)


def test_la_table_des_commandes_est_coherente(v):
    # Les numeros se suivent sans trou et sans doublon, quel que soit l'ordre d'arrivee des
    # tickets (T18 a pris 3 a 5, T17 les suivants) : c'est cela qui compte, pas les valeurs.
    noms = [k for k in SC if k.startswith("SC_") and k != "SC_NB"]
    v.verifier("les numeros de commandes se suivent sans trou ni doublon",
               sorted(SC[k] for k in noms), list(range(len(noms))))
    v.verifier("SC_NB couvre toutes les commandes", SC["SC_NB"], len(noms))


# ---------------------------------------------------------------- 3. l'emulateur : les commandes

def essai_un_parleur(script, autres=(), avant=()):
    """Une prairie : le parleur (colonne 9, ligne 12, regard du fichier : GAUCHE) sous le gendarme ; `avant` = personnages
    declares AVANT lui dans le fichier, `autres` = APRES lui. Rend l'Essai."""
    parleur = th.entree(th.P_HABITANT, 9, 12, regard=th.GAUCHE, script=ts.ADR_ESSAI)
    return ts.Essai(list(avant) + [parleur] + list(autres), {ts.ADR_ESSAI: script})


def lancer_et_finir(jeu):
    ts.appuyer_a(jeu)
    jeu.attendre(10)
    ts.finir_script(jeu)


def test_poser_leve_le_bon_drapeau_et_oter_le_baisse(v):
    # 7 et 8 : de part et d'autre d'une frontiere d'octet ; NB_MAX - 1 : le dernier octet commun (au-dela, la zone haute est propre)
    script = poser_(7) + poser_(8) + poser_(DERNIER) + poser_(59) + oter_(59) + oter_(40) + FIN
    e = essai_un_parleur(script)
    jeu = e.jeu
    fixer(jeu, 40)
    fixer(jeu, 41)
    v.verifier("avant : rien n'est levé (sauf 40 et 41, posés par le test)",
               [leve(jeu, n) for n in (7, 8, DERNIER, 59, 40, 41)], [False, False, False, False, True, True])
    lancer_et_finir(jeu)
    v.verifier("fin : exploration", ts.etat(jeu), ETAT_EXPLORATION)
    v.verifier("poser 7, 8 et le dernier commun les lève", [leve(jeu, n) for n in (7, 8, DERNIER)], [True, True, True])
    v.verifier("poser 59 puis oter 59 : baissé", leve(jeu, 59), False)
    v.verifier("oter 40 le baisse", leve(jeu, 40), False)
    v.verifier("le voisin (41) n'est pas touché", leve(jeu, 41), True)
    v.verifier("les voisins de 7 et 8 ne sont pas touchés", [leve(jeu, n) for n in (6, 9, DERNIER - 1)], [False, False, False])
    e.fin()


def test_poser_un_drapeau_deja_leve_et_oter_un_drapeau_baisse_ne_changent_rien(v):
    e = essai_un_parleur(poser_(20) + oter_(21) + FIN)
    jeu = e.jeu
    fixer(jeu, 20)
    lancer_et_finir(jeu)
    v.verifier("poser un drapeau déjà levé : il reste levé", leve(jeu, 20), True)
    v.verifier("oter un drapeau déjà baissé : il reste baissé", leve(jeu, 21), False)
    e.fin()


def test_si_et_sinon_sautent_au_bon_endroit(v):
    # la place 1 regarde vers le haut (fichier : HAUT) ; le script la tourne a droite (branche « oui ») ou a gauche
    # (branche « non ») : on voit donc quelle branche a ete suivie. Sans poser ni oter : pas de recalcul.
    cas = [("si", "si", True, DIR_DROITE), ("si", "si", False, DIR_GAUCHE),
           ("sinon", "sinon", True, DIR_GAUCHE), ("sinon", "sinon", False, DIR_DROITE)]
    for nom, cmd, drapeau_leve, attendu in cas:
        script = monter([(cmd, 60, "saut"), tourner_(1, DIR_GAUCHE), FIN, ":saut", tourner_(1, DIR_DROITE), FIN])
        e = essai_un_parleur(script, autres=[th.entree(th.P_HABITANT, 2, 2, regard=th.HAUT)])
        jeu = e.jeu
        fixer(jeu, 60, drapeau_leve)
        lancer_et_finir(jeu)
        etat_drapeau = "levé" if drapeau_leve else "baissé"
        v.verifier(f"{nom} avec le drapeau {etat_drapeau} : la bonne branche", ts.regards(jeu, 2)[1], attendu)
        v.verifier(f"{nom} avec le drapeau {etat_drapeau} : le script a fini", ts.etat(jeu), ETAT_EXPLORATION)
        e.fin()


def test_si_ne_saute_pas_pour_un_autre_drapeau(v):
    # le drapeau 61 est leve, mais le script teste le 60 : pas de saut
    script = monter([("si", 60, "saut"), tourner_(1, DIR_GAUCHE), FIN, ":saut", tourner_(1, DIR_DROITE), FIN])
    e = essai_un_parleur(script, autres=[th.entree(th.P_HABITANT, 2, 2, regard=th.HAUT)])
    fixer(e.jeu, 61)
    fixer(e.jeu, 59)
    lancer_et_finir(e.jeu)
    v.verifier("les drapeaux voisins ne comptent pas", ts.regards(e.jeu, 2)[1], DIR_GAUCHE)
    e.fin()


def test_aller_saute_et_un_saut_sur_place_ne_fige_pas_le_jeu(v):
    script = monter([("aller", "fin"), tourner_(1, DIR_GAUCHE), ":fin", tourner_(1, DIR_DROITE), FIN])
    e = essai_un_parleur(script, autres=[th.entree(th.P_HABITANT, 2, 2, regard=th.HAUT)])
    lancer_et_finir(e.jeu)
    v.verifier("aller saute la commande du milieu", ts.regards(e.jeu, 2)[1], DIR_DROITE)
    e.fin()
    # un script qui boucle sur lui-meme : le jeu tourne toujours (32 commandes au plus par image)
    e = essai_un_parleur(monter([":boucle", ("aller", "boucle")]))
    jeu = e.jeu
    ts.appuyer_a(jeu, 1)
    jeu.attendre(50)
    v.verifier("la boucle tourne dans l'état script, sans boîte", (ts.etat(jeu), jeu.lire("hBoite")), (ETAT_SCRIPT, 0))
    # T25 : l'image s'arrete au milieu d'une des 32 commandes de l'image, donc le pointeur est a un endroit de la
    # boucle qui depend du temps pris par le reste du jeu (+1 octet quand T25 a ajoute deux appels vides). On
    # verifie qu'il est DANS la boucle (ses 3 octets, plus celui d'apres), pas a une adresse exacte.
    ptr = jeu.pb.memory[jeu.adresse("wScriptPtr") + 1] << 8 | jeu.pb.memory[jeu.adresse("wScriptPtr")]
    v.verifier("le pointeur du script est dans la boucle", ts.ADR_ESSAI <= ptr <= ts.ADR_ESSAI + 3, True)
    jeu.attendre(5)
    v.verifier("l'émulateur avance (la boucle n'a pas gelé le jeu)", jeu.lire("hEtat"), ETAT_SCRIPT)
    e.fin()


def test_un_saut_en_arriere_fait_une_boucle_avec_condition(v):
    # un compteur fait de drapeaux : on boucle tant que le drapeau 50 est baisse ; la 3e fois le test le leve.
    # boucle : sinon 51 -> .lever (premiere fois, 51 baisse) ; la deuxieme fois 51 est leve -> 50 est pose -> fin
    script = monter([":debut", ("si", 50, "fini"), ("si", 51, "lever50"), poser_(51), ("aller", "debut"),
                     ":lever50", poser_(50), ("aller", "debut"), ":fini", FIN])
    e = essai_un_parleur(script)
    lancer_et_finir(e.jeu)
    v.verifier("la boucle a posé les deux drapeaux puis fini", (leve(e.jeu, 50), leve(e.jeu, 51), ts.etat(e.jeu)),
               (True, True, ETAT_EXPLORATION))
    e.fin()


# ---------------------------------------------------------------- 3b. presence

def test_un_personnage_a_drapeau_est_absent_puis_apparait_a_la_fin_du_script(v):
    absent = th.entree(th.P_HABITANT, 2, 2, regard=th.BAS, drapeau=44)
    script = ts.dire("essai_court") + poser_(44) + FIN
    e = essai_un_parleur(script, autres=[absent])
    jeu = e.jeu
    v.verifier("avant : seul le parleur est présent", jeu.lire("wNbPresents"), 1)
    v.verifier("avant : la case de l'absent est libre", th.lire(jeu, "wCollision", 20 * 3)[2 * 20 + 2] & 1, 0)
    oam_avant = [o for o in th.lire_oam(jeu, 4, 36) if o[0] or o[1]]
    ts.appuyer_a(jeu)
    jeu.attendre(60)
    v.verifier("pendant le texte : le drapeau n'est pas encore posé", leve(jeu, 44), False)
    v.verifier("pendant le texte : toujours un seul présent", jeu.lire("wNbPresents"), 1)
    ts.finir_script(jeu)
    v.verifier("fin : exploration", ts.etat(jeu), ETAT_EXPLORATION)
    v.verifier("le drapeau est levé", leve(jeu, 44), True)
    v.verifier("deux présents", jeu.lire("wNbPresents"), 2)
    p = th.lire(jeu, "wPresents", 12)
    v.verifier("le nouveau est celui du fichier (code, colonne, ligne)", p[6:9], [th.P_HABITANT, 2, 2])
    v.verifier("ses 4 cases bloquent", ([th.lire(jeu, "wCollision", 20 * 4)[y * 20 + x] & 1 for (x, y) in
                                         ((2, 2), (3, 2), (2, 3), (3, 3))]), [1, 1, 1, 1])
    oam_apres = [o for o in th.lire_oam(jeu, 4, 36) if o[0] or o[1]]
    v.verifier("quatre objets de plus dans la table fantôme", len(oam_apres) - len(oam_avant), 4)
    # et le parleur a repris son regard (GAUCHE du fichier)
    v.verifier("le parleur a repris son regard", ts.regards(jeu, 2)[0], DIR_GAUCHE)
    e.fin()


def test_un_personnage_disparait_quand_le_script_baisse_son_drapeau(v):
    present = th.entree(th.P_HABITANT, 2, 2, regard=th.BAS, drapeau=45)
    e = essai_un_parleur(oter_(45) + FIN, autres=[present])
    jeu = e.jeu
    fixer(jeu, 45)
    th.appeler(jeu, "RecalculerCollision")
    jeu.attendre(3)
    v.verifier("avant : deux présents", jeu.lire("wNbPresents"), 2)
    lancer_et_finir(jeu)
    v.verifier("après oter : un seul présent", jeu.lire("wNbPresents"), 1)
    v.verifier("sa case est libre", th.lire(jeu, "wCollision", 20 * 3)[2 * 20 + 2] & 1, 0)
    v.verifier("le parleur reste présent avec son regard", ts.regards(jeu, 1), [DIR_GAUCHE])
    e.fin()


def test_un_drapeau_qui_ne_change_pas_la_liste_la_laisse_telle_quelle(v):
    # le drapeau d'un personnage absent n'est pas touche : il reste absent
    absent = th.entree(th.P_HABITANT, 2, 2, regard=th.BAS, drapeau=46)
    e = essai_un_parleur(poser_(47) + FIN, autres=[absent])
    lancer_et_finir(e.jeu)
    v.verifier("un autre drapeau est levé", leve(e.jeu, 47), True)
    v.verifier("le personnage au drapeau 46 reste absent", e.jeu.lire("wNbPresents"), 1)
    e.fin()


def test_le_parleur_est_protege_quand_les_places_de_wpresents_changent(v):
    """L'absent est AVANT le parleur dans le fichier : quand il apparait, le parleur passe de la place 0 a la place 1.
    Le parleur doit retrouver SON regard, et l'arrivant garder celui de son fichier."""
    absent = th.entree(th.P_HABITANT, 2, 2, regard=th.HAUT, drapeau=56)      # DIR_HAUT une fois converti
    script = tourner_(QUI_PARLEUR, ts.VERS_JOUEUR) + ts.dire("essai_court") + poser_(56) + tourner_(QUI_PARLEUR, DIR_DROITE) + FIN
    e = essai_un_parleur(script, avant=[absent])
    jeu = e.jeu
    v.verifier("avant : le parleur est seul, à la place 0", (jeu.lire("wNbPresents"), ts.regards(jeu, 1)), (1, [DIR_GAUCHE]))
    ts.appuyer_a(jeu)
    jeu.attendre(40)
    v.verifier("pendant le texte : il regarde le gendarme (vers le haut)", ts.regards(jeu, 1), [DIR_HAUT])
    ts.finir_script(jeu)
    v.verifier("fin : exploration, plus de parleur", (ts.etat(jeu), jeu.lire("wScriptParleur")), (ETAT_EXPLORATION, RIEN))
    v.verifier("deux présents", jeu.lire("wNbPresents"), 2)
    v.verifier("l'arrivant (place 0) a le regard de son fichier, le parleur (place 1) a repris le sien",
               ts.regards(jeu, 2), [DIR_HAUT, DIR_GAUCHE])
    p = th.lire(jeu, "wPresents", 12)
    v.verifier("l'arrivant est bien à la place 0 et le parleur à la place 1", (p[1:3], p[7:9]), ([2, 2], [9, 12]))
    # on peut reparler au parleur (il a gardé son script a sa nouvelle place)
    ts.appuyer_a(jeu)
    jeu.attendre(40)
    v.verifier("on peut lui reparler", ts.etat(jeu), ETAT_SCRIPT)
    v.verifier("son script est lancé depuis sa nouvelle place", jeu.lire("wScriptParleur"), 1)
    e.fin()


def test_un_script_qui_ne_pose_rien_ne_recalcule_pas(v):
    # on tourne la place 1 vers le joueur : sans poser ni oter, ce regard n'est pas efface a la fin du script
    script = tourner_(1, DIR_DROITE) + FIN
    e = essai_un_parleur(script, autres=[th.entree(th.P_HABITANT, 2, 2, regard=th.HAUT)])
    lancer_et_finir(e.jeu)
    v.verifier("le regard donné à un autre personnage reste", ts.regards(e.jeu, 2)[1], DIR_DROITE)
    e.fin()


def test_un_script_lance_sans_parleur_peut_poser_un_drapeau(v):
    # LancerScript appelle directement (autre module) : pas de parleur, mais le recalcul se fait
    absent = th.entree(th.P_HABITANT, 2, 2, regard=th.BAS, drapeau=57)
    e = ts.Essai([absent], {ts.ADR_ESSAI: poser_(57) + FIN})
    jeu = e.jeu
    v.verifier("avant : personne", jeu.lire("wNbPresents"), 0)
    th.appeler(jeu, "LancerScript", A=ts.BANQUE_SCRIPTS, HL=ts.ADR_ESSAI)
    jeu.attendre(10)
    v.verifier("après : le personnage est là", (jeu.lire("wNbPresents"), ts.etat(jeu)), (1, ETAT_EXPLORATION))
    e.fin()


# ---------------------------------------------------------------- 4. le vrai jeu

def numero_du_texte_en_cours(jeu):
    """Quel texte la boite affiche-t-elle ? On compare banque et pointeur du dialogue a la table des textes."""
    sym = lire_symboles()
    banque_table, adr_table = sym["TableTextes"]
    nb = constantes(os.path.join(RACINE, "build", "donnees", "textes.inc"), r"NB_TEXTES")["NB_TEXTES"]
    m = jeu.pb.memory
    with open(os.path.join(RACINE, "gendarme.gbc"), "rb") as f:   # T64 : la table est en banque 11, on la lit dans la cartouche
        rom = f.read()
    table = banque_table * 0x4000 + adr_table - 0x4000
    entrees = [(rom[table + 3 * n], rom[table + 3 * n + 1] | (rom[table + 3 * n + 2] << 8), n) for n in range(nb)]
    banque = jeu.lire("wDlgBanque")
    ptr = m[jeu.adresse("wDlgPtr")] | (m[jeu.adresse("wDlgPtr") + 1] << 8)
    memes = sorted(e for e in entrees if e[0] == banque)
    for i, (b, debut, n) in enumerate(memes):
        fin = memes[i + 1][1] if i + 1 < len(memes) else 0x8000
        if debut <= ptr < fin:
            return n
    return None


def texte(nom):
    return ts.numero_texte(nom)


def parler(jeu):
    """A : lance le script, attend que le texte ecrive ses premieres lettres. Rend le numero du texte."""
    ts.appuyer_a(jeu)
    jeu.attendre(30)
    assert ts.etat(jeu) == ETAT_SCRIPT, "le script ne demarre pas"
    return numero_du_texte_en_cours(jeu)


def test_l_habitant_de_la_brigade_dit_autre_chose_la_deuxieme_fois(v):
    jeu = Jeu()
    jeu.attendre(180)
    ts.aller_contre_l_habitant(jeu)
    n = DR["DR_BOURG01_HABITANT_VU"]
    v.verifier("avant : le drapeau est baissé", leve(jeu, n), False)
    premiere = parler(jeu)
    v.verifier("1re conversation : le texte d'accueil", premiere, texte("bourg01_habitant"))
    ts.finir_script(jeu)
    v.verifier("après la 1re conversation : le drapeau est levé", leve(jeu, n), True)
    v.verifier("retour à l'exploration", ts.etat(jeu), ETAT_EXPLORATION)
    deuxieme = parler(jeu)
    v.verifier("2e conversation : un autre texte", deuxieme, texte("bourg01_habitant_bis"))
    v.verifier("la 2e est différente de la 1re", deuxieme != premiere, True)
    ts.finir_script(jeu)
    troisieme = parler(jeu)
    v.verifier("3e conversation : comme la 2e", troisieme, texte("bourg01_habitant_bis"))
    v.verifier("le drapeau reste levé", leve(jeu, n), True)
    jeu.fin()


def aller_sur_la_place(jeu):
    """Du depart (BOURG-01) a la place de la Mairie (BOURG-04) : est, puis nord."""
    tt.poser(jeu, 150, 96)
    jeu.attendre(2)
    tt.sortir(jeu, "est")
    tt.poser(jeu, 76, 60)
    jeu.attendre(2)
    jeu.tenir("up", 80)
    jeu.attendre(40)
    assert tt.numero_ecran(jeu) == cartes.numero_ecran("BOURG-04"), tt.numero_ecran(jeu)


def test_lea_change_de_replique_apres_la_premiere_conversation(v):
    """T17, repris par T22, puis par le doudou de Timothee (25 nov. 2026) : Lea propose la mission « Le doudou perdu » a la 1re
    conversation (texte lea_debut ; SIMPL-D : plus de question, Lea lance la mission en parlant), puis redit qui aller voir (lea_rappel). Le drapeau « Lea vue » de T17
    n'est plus leve par personne (la mission a ses drapeaux propres, lea_...) : on regarde que la mission est commencee.
    Le boulanger de la PLACE n'arrive plus tout seul : on leve son drapeau a la main (test suivant)."""
    jeu = Jeu()
    jeu.attendre(180)
    aller_sur_la_place(jeu)
    lea, girard = DR["DR_BOURG04_LEA_VUE"], DR["DR_BOURG04_GIRARD_VENU"]
    v.verifier("sur la place : le boulanger est absent", (jeu.lire("wNbPresents"), leve(jeu, girard), leve(jeu, lea)),
               (2, False, False))
    # le gendarme se met a droite de Lea (colonne 6, ligne 9), tourne vers elle
    ts.placer(jeu, 60, 72, DIR_GAUCHE)
    jeu.photo("T17-place-avant")
    shutil.copy(os.path.join(RACINE, "build", "tests", "T17-place-avant.png"), os.path.join(CAPTURES, "T17-place-avant.png"))
    premiere = parler(jeu)
    v.verifier("1re conversation : le texte de Léa (la mission commence)", premiere, texte("lea_debut"))
    ts.finir_script(jeu)
    v.verifier("la mission du doudou est commencee (Lea l'a lancee) ; le boulanger de la place reste absent",
               (jeu.lire("wMissionEnCours") != 0xFF, leve(jeu, girard)), (True, False))
    v.verifier("toujours deux présents", jeu.lire("wNbPresents"), 2)
    v.verifier("Léa a repris son regard (droite)", ts.regards(jeu, 2)[0], DIR_DROITE)
    jeu.attendre(10)
    jeu.photo("T17-place-apres")
    shutil.copy(os.path.join(RACINE, "build", "tests", "T17-place-apres.png"), os.path.join(CAPTURES, "T17-place-apres.png"))
    # 2e conversation avec Lea
    deuxieme = parler(jeu)
    v.verifier("2e conversation : le texte de rappel de Léa", deuxieme, texte("lea_rappel"))
    v.verifier("la 2e est différente de la 1re", deuxieme != premiere, True)
    ts.finir_script(jeu)
    v.verifier("toujours deux présents", jeu.lire("wNbPresents"), 2)
    jeu.fin()


def test_le_boulanger_parle_une_fois_arrive(v):
    jeu = Jeu()
    jeu.attendre(180)
    aller_sur_la_place(jeu)
    fixer(jeu, DR["DR_BOURG04_GIRARD_VENU"])
    th.appeler(jeu, "RecalculerCollision")
    jeu.attendre(3)
    v.verifier("le drapeau levé à la main fait apparaître le boulanger", jeu.lire("wNbPresents"), 3)
    # le boulanger : colonne 15, ligne 7 -> x 120 a 135, y 56 a 71. Le gendarme se met a sa gauche, colle.
    ts.placer(jeu, 108, 56, DIR_DROITE)
    n = parler(jeu)
    v.verifier("il dit son texte", n, texte("bourg04_girard"))
    jeu.fin()
