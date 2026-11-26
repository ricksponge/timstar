"""T102 (GitHub #229, etape 2 sur 3) : le NOUVEAU JEU compte des lectures. Le moteur : le compteur « n sur 51 », la fin a 70 %,
B qui ferme le dialogue, le menu Start a quatre pages.

Les points de lecture eux-memes (textes, scripts, declencheurs sur les ecrans) viennent de la branche contenu : ici on teste le MOTEUR avec des
scripts ecrits a la main (SC_DIRE, SC_POSER DR_LU_xxx, SC_FIN) lances par LancerScript, comme le ferait un habitant ou un panneau.

Aucun numero du jeu n'est recopie : les commandes sont lues dans src/script.inc, les etats dans src/materiel.inc, les phases dans
src/dialogue.asm, les drapeaux dans build/donnees/drapeaux.inc, les textes dans build/donnees/textes.inc, le seuil dans src/episode.asm
(FIN_POURCENT) et les pages dans src/carnet.asm. On attend des ETATS, avec des limites en images.
Captures : docs/archive/captures-t102/.
"""
import os
import re
import shutil

from outils import Jeu, RACINE, lire_constantes
from test_ecran import appeler
from test_textes import CODE_VERS_CAR, DLG_ATTENTE, DLG_ECRIT
import test_drapeaux as td

SRC = os.path.join(RACINE, "src")
DONNEES = os.path.join(RACINE, "donnees")
CAPTURES = os.path.join(RACINE, "docs", "archive", "captures-t102")
ETAT = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
SC = lire_constantes(os.path.join(SRC, "script.inc"), r"SC_[A-Z]+")
P6 = lire_constantes(os.path.join(SRC, "carnet", "page6.asm"), r"P6_[A-Z]+")
FIN_POURCENT = lire_constantes(os.path.join(SRC, "episode.asm"), r"FIN_POURCENT")["FIN_POURCENT"]
NB_PAGES = lire_constantes(os.path.join(SRC, "carnet.asm"), r"CARNET_NB_PAGES")["CARNET_NB_PAGES"]
LARGEUR = lire_constantes(os.path.join(SRC, "carnet", "barre.asm"), r"BARRE_LARGEUR")["BARRE_LARGEUR"]
DR = td.DR
COLS, ROWS = 20, 18


def drapeaux_de_lecture():
    """Les DR_LU_xxx dans l'ordre de leur numero (build/donnees/drapeaux.inc)."""
    return sorted((n for n in DR if n.startswith("DR_LU_")), key=lambda n: DR[n])


def suites_de_numeros(noms):
    """Coupe la liste des noms (dans l'ordre du fichier de donnees) en suites de numeros qui se suivent."""
    ordre = []
    for ligne in open(os.path.join(RACINE, "build", "donnees", "drapeaux.inc"), encoding="utf-8"):
        m = re.match(r"DEF (DR_LU_[A-Z0-9]+) EQU", ligne)
        if m:
            ordre.append(m.group(1))
    suites = [[ordre[0]]]
    for a, b in zip(ordre, ordre[1:]):
        if DR[b] == DR[a] + 1:
            suites[-1].append(b)
        else:
            suites.append([b])
    return ordre, suites


def numero_texte(nom):
    with open(os.path.join(RACINE, "build", "donnees", "textes.inc"), encoding="utf-8") as f:
        m = re.search(r"DEF TEXTE_%s EQU (\d+)" % nom.upper(), f.read())
    assert m, f"texte inconnu : {nom}"
    return int(m.group(1))


TEXTE_3_BOITES = numero_texte("lettre_a")     # un texte de trois boites (donnees/textes/lettre.txt, ne change pas)


def seuil(total):
    n = 0
    while n * 100 < FIN_POURCENT * total:
        n += 1
    return n


# ------------------------------------------------------------------ outils de jeu
def lancer_script(jeu, octets):
    adr = jeu.adresse("wCoffreTampon")
    for k, o in enumerate(octets):
        jeu.pb.memory[adr + k] = o
    appeler(jeu, "LancerScript", A=1, HL=adr)


def script_lire(texte, drapeau):
    """dire TEXTE / poser DR_LU_xx / fin : le script de trois lignes de chaque point."""
    return [SC["SC_DIRE"], texte & 255, texte >> 8, SC["SC_POSER"], DR[drapeau], SC["SC_FIN"]]


def lire_point(jeu, drapeau, texte=TEXTE_3_BOITES, limite=900):
    """Lance le script du point et ferme chaque boite avec A. Rend le nombre de boites vues. Au plus `limite` images."""
    lancer_script(jeu, script_lire(texte, drapeau))
    boites = 0
    vu_attente = False
    for _ in range(limite):
        e = jeu.lire("hEtat")
        if e == ETAT["ETAT_EXPLORATION"]:
            break
        if jeu.lire("wDlgPhase") == DLG_ATTENTE and jeu.lire("hBoite") == 1 and e in (ETAT["ETAT_SCRIPT"], ETAT["ETAT_DIALOGUE"]):
            if not vu_attente:
                boites += 1
                vu_attente = True
            jeu.tenir("a", 2)
        else:
            vu_attente = False
            jeu.pb.tick(1)
    return boites


def leve(jeu, nom):
    return appeler(jeu, "TesterOctet", A=DR[nom])["nz"]


def poser(jeu, nom):
    appeler(jeu, "PoserOctet", A=DR[nom])


def compter(jeu):
    """Le compte du jeu (BarreCompter) : (faites, total)."""
    banque, adr = jeu.symboles["BarreCompter"]
    appeler(jeu, "AppelLointain", A=banque, HL=adr, limite=40)
    return jeu.lire("wBarreFaites"), jeu.lire("wBarreTotal")


def ouvrir_le_carnet(jeu):
    jeu.tenir("start", 3)
    for _ in range(90):
        if jeu.lire("hEtat") == ETAT["ETAT_CARNET"]:
            break
        jeu.pb.tick(1)
    jeu.attendre(2)
    assert jeu.lire("hEtat") == ETAT["ETAT_CARNET"], "le carnet ne s'est pas ouvert"


def fermer_le_carnet(jeu):
    jeu.tenir("b", 3)
    for _ in range(90):
        if jeu.lire("hEtat") == ETAT["ETAT_EXPLORATION"]:
            break
        jeu.pb.tick(1)


def rangee(jeu, r):
    """Les 20 cases de la rangee r du tampon du carnet, en caracteres."""
    a = jeu.adresse("wCarnetImage") + r * COLS
    return "".join(CODE_VERS_CAR.get(jeu.pb.memory[a + k], "?") for k in range(COLS))


def aller_a_la_page(jeu, n):
    """Tourne a droite jusqu'a la page n (au plus NB_PAGES tours)."""
    for _ in range(NB_PAGES):
        if jeu.lire("wCarnetPage") == n:
            return
        jeu.tenir("right", 3)
        jeu.attendre(30)
    assert jeu.lire("wCarnetPage") == n


HEROS_ELEVE = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_ELEVE")["HEROS_ELEVE"]


def nouveau_jeu():
    """Un jeu en exploration, Timothee joue (Jeu() saute le titre et garde le premier heros : la fin n'est que pour l'eleve)."""
    jeu = Jeu()
    jeu.attendre(200)
    jeu.pb.memory[jeu.adresse("wHerosJoue")] = HEROS_ELEVE
    return jeu


# ------------------------------------------------------------------ 1. les donnees : un seul endroit
def test_les_51_drapeaux_de_lecture_sont_deux_suites_et_le_seuil_vient_d_un_seul_endroit(v):
    ordre, suites = suites_de_numeros(drapeaux_de_lecture())
    v.verifier("il y a 51 drapeaux de lecture (A01 a D13 : 10 + 13 + 13 + 15)", len(ordre), 51)
    v.verifier("ils forment DEUX suites de numeros qui se suivent (les 48 propres, puis les 3 communs)", [len(s) for s in suites], [48, 3])
    v.verifier("la premiere suite commence a A01 et finit a C12, la seconde va de C13 a C15",
               (suites[0][0], suites[0][-1], suites[1][0], suites[1][-1]), ("DR_LU_A01", "DR_LU_C12", "DR_LU_C13", "DR_LU_C15"))
    v.verifier("le pourcentage de la fin est lu dans src/episode.asm (70)", FIN_POURCENT, 70)
    v.verifier("le seuil = le plus petit n qui verifie n x 100 >= FIN_POURCENT x 51 : 36", seuil(51), 36)
    v.verifier("35 ne suffit pas, 36 suffit", (35 * 100 >= FIN_POURCENT * 51, 36 * 100 >= FIN_POURCENT * 51), (False, True))
    barre = open(os.path.join(SRC, "carnet", "barre.asm"), encoding="utf-8").read()
    v.verifier("le seuil est ecrit UNE fois dans le jeu (LU_SEUIL, barre.asm), derive de FIN_POURCENT",
               re.findall(r"DEF LU_SEUIL\s+EQU\s+(.+?)\s*(?:;|$)", barre, re.M), ["(LU_NB * FIN_POURCENT + 99) / 100"])


# ------------------------------------------------------------------ 2. le compteur
def test_le_compteur_monte_de_un_par_drapeau_de_lecture_et_va_de_0_a_51(v):
    jeu = nouveau_jeu()
    noms = drapeaux_de_lecture()
    v.verifier("partie neuve : 0 sur 51", compter(jeu), (0, len(noms)))
    faux = []
    for k, nom in enumerate(noms, 1):
        poser(jeu, nom)
        poser(jeu, nom)             # lever deux fois ne compte pas deux fois
        if compter(jeu) != (k, len(noms)):
            faux.append((nom, k, compter(jeu)))
    v.verifier("chacun des 51 drapeaux (propres et communs) fait monter le compte de 1 exactement, le dernier donne 51 sur 51", faux, [])
    jeu.fin()


def test_lire_un_point_le_compte_une_seule_fois_meme_relu(v):
    jeu = nouveau_jeu()
    v.verifier("l'eleve est le heros joue (la fin n'a de sens que pour lui)", jeu.lire("wHerosJoue"), 1)
    boites = lire_point(jeu, "DR_LU_A01")
    v.verifier("le point est lu : ses boites defilent, puis l'exploration", (boites, jeu.lire("hEtat")), (3, ETAT["ETAT_EXPLORATION"]))
    v.verifier("son drapeau est leve", leve(jeu, "DR_LU_A01"), True)
    v.verifier("le compte : 1", compter(jeu)[0], 1)
    lire_point(jeu, "DR_LU_A01")
    lire_point(jeu, "DR_LU_A01")
    v.verifier("relu deux fois : toujours 1 (le meme texte, pas de compte en plus)", compter(jeu)[0], 1)
    lire_point(jeu, "DR_LU_C15")
    v.verifier("un point commun (C15) compte aussi, une fois", compter(jeu)[0], 2)
    jeu.fin()


# ------------------------------------------------------------------ 3. la fin a 70 %
def jouer_la_fin(jeu, limite=9000):
    """Apres le script du seuil : fait defiler fin douce, lettre, puis l'ecran du tresor. Rend (etats vus, boites vues dans la scene)."""
    vus, boites = [], 0
    vu_attente = False
    for _ in range(limite):
        e = jeu.lire("hEtat")
        if not vus or vus[-1] != e:
            vus.append(e)
        if e == ETAT["ETAT_CARNET"] and jeu.lire("wP6Mode") == P6["P6_TRESOR"]:
            return vus, boites
        if jeu.lire("wDlgPhase") == DLG_ATTENTE and jeu.lire("hBoite") == 1 and e in (ETAT["ETAT_SCRIPT"], ETAT["ETAT_DIALOGUE"]):
            if not vu_attente:
                boites += 1
                vu_attente = True
            jeu.tenir("a", 2)
        else:
            vu_attente = False
            jeu.pb.tick(1)
    raise AssertionError(f"la scene finale n'arrive pas a l'ecran du tresor en {limite} images ; etats vus : {vus}")


def test_35_lectures_pas_de_fin_la_36e_joue_la_fin_une_seule_fois(v):
    jeu = nouveau_jeu()
    noms = drapeaux_de_lecture()
    n_seuil = seuil(len(noms))
    for nom in noms[:n_seuil - 1]:
        lire_point(jeu, nom, texte=numero_texte("lettre_a"))
    jeu.attendre(120)
    v.verifier(f"apres {n_seuil - 1} lectures : le compte est bien {n_seuil - 1}", compter(jeu)[0], n_seuil - 1)
    v.verifier("... pas de fin : l'exploration, le drapeau « aventure finie » est baisse", (jeu.lire("hEtat"), leve(jeu, "DR_ELEVE_AVENTURE_FINIE")),
               (ETAT["ETAT_EXPLORATION"], False))
    v.verifier("... et pas de lettre ni de tresor (le drapeau « tresor vu » est baisse)", leve(jeu, "DR_TRESOR_VU"), False)
    # la 36e : le script lit son point, puis la fin se joue (fin douce, lettre, tresor)
    lancer_script(jeu, script_lire(numero_texte("lettre_a"), noms[n_seuil - 1]))
    # on laisse le script du point finir, puis la scene s'enchaine d'elle-meme : on compte TOUTES les boites jusqu'au tresor
    vus, boites = jouer_la_fin(jeu)
    v.verifier(f"la {n_seuil}e lecture : le compte est {n_seuil}", compter_apres(jeu), n_seuil)
    v.verifier("... le drapeau « aventure finie » est leve (la fin est gagnee)", leve(jeu, "DR_ELEVE_AVENTURE_FINIE"), True)
    v.verifier("... l'ecran du tresor s'est ouvert", jeu.lire("wP6Mode"), P6["P6_TRESOR"])
    # le point (3 boites) + fin douce (1) + lettre (6 : lettre_a 3 + lettre_b 2... lue dans le fichier) : au moins les boites du point et de la fin douce
    v.verifier("... la scene a montre plus de boites que le seul point (fin douce, lettre)", boites > 3 + 2, True)
    # on ferme l'ecran du tresor, puis on lit les points suivants : la fin ne se rejoue pas
    for _ in range(60):
        if jeu.lire("hEtat") == ETAT["ETAT_EXPLORATION"]:
            break
        jeu.tenir("a", 2)
        jeu.attendre(10)
    v.verifier("apres le tresor : l'exploration revient, le tresor est marque lu", (jeu.lire("hEtat"), leve(jeu, "DR_TRESOR_VU")),
               (ETAT["ETAT_EXPLORATION"], True))
    for nom in noms[n_seuil:n_seuil + 3]:
        lancer_script(jeu, script_lire(numero_texte("lettre_a"), nom))
        etats = set()
        for _ in range(900):
            e = jeu.lire("hEtat")
            etats.add((e, jeu.lire("wP6Mode") if e == ETAT["ETAT_CARNET"] else None))
            if e == ETAT["ETAT_EXPLORATION"]:
                break
            if jeu.lire("wDlgPhase") == DLG_ATTENTE and jeu.lire("hBoite") == 1:
                jeu.tenir("a", 2)
            else:
                jeu.pb.tick(1)
        jeu.attendre(60)
        v.verifier(f"{nom} lu apres la fin : le script se termine et rien d'autre ne se joue (ni carnet ni tresor)",
                   (jeu.lire("hEtat"), ETAT["ETAT_CARNET"] in {e for e, _ in etats}), (ETAT["ETAT_EXPLORATION"], False))
    v.verifier("la fin est rejouee zero fois de plus : le compte continue (39 sur 51)", compter_apres(jeu), n_seuil + 3)
    jeu.fin()


def compter_apres(jeu):
    return compter(jeu)[0]


# ------------------------------------------------------------------ 4. B ferme le dialogue
def test_b_ferme_le_dialogue_a_la_1re_2e_et_3e_boite(v):
    nom = drapeaux_de_lecture()[0]
    for k in range(3):
        jeu = nouveau_jeu()
        lancer_script(jeu, script_lire(TEXTE_3_BOITES, nom))
        for _ in range(k):                      # on passe k boites avec A
            attente = False
            for _ in range(900):
                if jeu.lire("wDlgPhase") == DLG_ATTENTE and jeu.lire("hBoite") == 1:
                    attente = True
                    break
                jeu.pb.tick(1)
            assert attente, f"la boite {_ + 1} n'est jamais arrivee a l'attente"
            jeu.tenir("a", 2)
            jeu.attendre(3)
        for _ in range(900):                    # la boite k + 1 est pleine
            if jeu.lire("wDlgPhase") == DLG_ATTENTE and jeu.lire("hBoite") == 1:
                break
            jeu.pb.tick(1)
        v.verifier(f"boite {k + 1} : le dialogue est ouvert et pleine", (jeu.lire("hBoite"), jeu.lire("wDlgPhase")), (1, DLG_ATTENTE))
        jeu.tenir("b", 3)
        for _ in range(60):
            if jeu.lire("hEtat") == ETAT["ETAT_EXPLORATION"]:
                break
            jeu.pb.tick(1)
        v.verifier(f"boite {k + 1} : B ferme le dialogue (exploration, fenetre eteinte)", (jeu.lire("hEtat"), jeu.lire("hBoite")),
                   (ETAT["ETAT_EXPLORATION"], 0))
        v.verifier(f"boite {k + 1} : le script a repris a la ligne d'apres (le drapeau du point est leve)", leve(jeu, nom), True)
        jeu.fin()


def test_b_ferme_aussi_pendant_que_la_boite_s_ecrit(v):
    jeu = nouveau_jeu()
    nom = drapeaux_de_lecture()[0]
    lancer_script(jeu, script_lire(TEXTE_3_BOITES, nom))
    for _ in range(600):
        if jeu.lire("wDlgPhase") == DLG_ECRIT:
            break
        jeu.pb.tick(1)
    v.verifier("la boite s'ecrit encore (phase ecriture)", jeu.lire("wDlgPhase"), DLG_ECRIT)
    jeu.tenir("b", 3)
    for _ in range(60):
        if jeu.lire("hEtat") == ETAT["ETAT_EXPLORATION"]:
            break
        jeu.pb.tick(1)
    v.verifier("B ferme le dialogue meme pendant l'ecriture", (jeu.lire("hEtat"), jeu.lire("hBoite")), (ETAT["ETAT_EXPLORATION"], 0))
    jeu.fin()


# ------------------------------------------------------------------ 5. le menu Start : quatre pages
def test_le_menu_a_quatre_pages_qui_tournent_dans_les_deux_sens(v):
    jeu = nouveau_jeu()
    ouvrir_le_carnet(jeu)
    v.verifier("le nombre de pages lu dans src/carnet.asm est 4", NB_PAGES, 4)
    titres = []
    for n in range(NB_PAGES):
        aller_a_la_page(jeu, n)
        titres.append(rangee(jeu, 0).strip(" ").strip())
    v.verifier("page 1 = Progression, page 3 = Le but du jeu", ("Progression" in titres[0], "Le but du jeu" in titres[2]), (True, True))
    v.verifier("les quatre pages ont des titres differents", len(set(titres)), NB_PAGES)
    v.verifier("« n/4 » en bas : la page 4 dit 4/4", rangee(jeu, ROWS - 1).replace(" ", "").find("4/4") >= 0, True)
    jeu.tenir("right", 3)
    jeu.attendre(30)
    v.verifier("a droite de la derniere : retour a la premiere", jeu.lire("wCarnetPage"), 0)
    jeu.tenir("left", 3)
    jeu.attendre(30)
    v.verifier("a gauche de la premiere : la derniere", jeu.lire("wCarnetPage"), NB_PAGES - 1)
    fermer_le_carnet(jeu)
    v.verifier("B ferme le carnet", jeu.lire("hEtat"), ETAT["ETAT_EXPLORATION"])
    jeu.fin()


def test_la_page_progression_affiche_le_bon_compte_la_barre_et_le_repere(v):
    jeu = nouveau_jeu()
    noms = drapeaux_de_lecture()
    total = len(noms)
    os.makedirs(CAPTURES, exist_ok=True)
    pose = 0
    for cible in (0, 7, seuil(total), total):
        while pose < cible:
            poser(jeu, noms[pose])
            pose += 1
        ouvrir_le_carnet(jeu)
        jeu.attendre(5)
        ligne = rangee(jeu, 1).replace(" ", "")
        v.verifier(f"{cible} lus : la page dit « {cible} sur {total} »", ligne.lstrip("?").startswith(f"{cible}sur{total}"), True)
        v.verifier("... « choses apprises » dessous", "chosesapprises" in rangee(jeu, 2).replace(" ", ""), True)
        pixels = jeu.lire("wBarrePixels")
        attendu = 0 if cible == 0 else max(1, min(LARGEUR, cible * LARGEUR // total))
        v.verifier(f"... la barre fait {attendu} pixels sur {LARGEUR}", pixels, attendu)
        v.verifier("... le repere « l'etoile » des 70 % est la", "l'étoile" in rangee(jeu, 4), True)
        if cible in (7, seuil(total)):
            jeu.photo(f"t102-progression-{cible}")
            shutil.copyfile(os.path.join(RACINE, "build", "tests", f"t102-progression-{cible}.png"), os.path.join(CAPTURES, f"progression-{cible}-sur-{total}.png"))
        fermer_le_carnet(jeu)
    jeu.fin()


def texte_de_la_page_but():
    """Le texte montre par la page : le nom lu dans src/carnet/but.asm (TEXTE_PAGE_BUT), puis ses boites lues dans donnees/textes."""
    nom_symbole = re.search(r"DEF TEXTE_PAGE_BUT\s+EQU\s+TEXTE_(\w+)", open(os.path.join(SRC, "carnet", "but.asm"), encoding="utf-8").read()).group(1).lower()
    dossier = os.path.join(DONNEES, "textes")
    for f in sorted(os.listdir(dossier)):
        if not f.endswith(".txt"):
            continue
        lignes = open(os.path.join(dossier, f), encoding="utf-8").read().splitlines()
        for i, l in enumerate(lignes):
            if re.match(r"\[%s\](\s|$)" % re.escape(nom_symbole), l):
                boites, courante = [], []
                for x in lignes[i + 1:]:
                    if x.startswith("["):
                        break
                    if x.startswith(";") or x.startswith("@"):
                        continue
                    if x.strip() == "---":
                        boites.append(courante)
                        courante = []
                    elif x.strip():
                        courante.append(x.strip())
                boites.append(courante)
                return nom_symbole, [b for b in boites if b]
    raise AssertionError(f"texte {nom_symbole} introuvable dans donnees/textes")


def test_la_page_le_but_du_jeu_montre_son_texte_boite_par_boite(v):
    nom, boites = texte_de_la_page_but()
    jeu = nouveau_jeu()
    ouvrir_le_carnet(jeu)
    aller_a_la_page(jeu, 2)
    jeu.attendre(10)
    v.verifier("le titre est « Le but du jeu »", "Le but du jeu" in rangee(jeu, 0), True)
    r = 2
    attendu = []
    for b in boites:
        for ligne in b:
            attendu.append((r, ligne))
            r += 1
        r += 1                                  # une rangee blanche entre deux boites
    attendu = [(r, l) for r, l in attendu if r <= ROWS - 2]
    faux = [(r, l, rangee(jeu, r)[1:19].rstrip()) for r, l in attendu if rangee(jeu, r)[1:19].rstrip() != l]
    v.verifier(f"les lignes du texte « {nom} » sont a leur place (rangee 2 et suivantes, une rangee blanche entre deux boites)", faux, [])
    v.verifier("... la rangee juste apres la derniere ligne est blanche", rangee(jeu, attendu[-1][0] + 1)[1:19].strip() if attendu[-1][0] + 1 <= ROWS - 2 else "", "")
    v.verifier("... le bord du bas n'est pas ecrase (« Fermer » est la)", "Fermer" in rangee(jeu, ROWS - 1).replace("  ", " "), True)
    os.makedirs(CAPTURES, exist_ok=True)
    jeu.photo("t102-le-but-du-jeu")
    shutil.copyfile(os.path.join(RACINE, "build", "tests", "t102-le-but-du-jeu.png"), os.path.join(CAPTURES, "le-but-du-jeu.png"))
    jeu.fin()


# ------------------------------------------------------------------ 5. la sauvegarde garde ce qui est lu (ajoute a l'integration)
def test_eteindre_et_rallumer_garde_les_points_lus(v):
    """Trois points lus (un propre au debut, un propre a la fin, un commun), on eteint, on rallume : le compte et les drapeaux sont les memes."""
    jeu = nouveau_jeu()
    for nom in ("DR_LU_A01", "DR_LU_C12", "DR_LU_C15"):
        lire_point(jeu, nom)
    v.verifier("avant l'extinction : 3 points lus", compter(jeu)[0], 3)
    ram = jeu.eteindre()
    jeu2 = Jeu(ram=ram)
    jeu2.attendre(200)
    v.verifier("apres l'extinction : le heros joue est toujours l'eleve", jeu2.lire("wHerosJoue"), HEROS_ELEVE)
    v.verifier("apres l'extinction : les trois drapeaux sont leves", [leve(jeu2, n) for n in ("DR_LU_A01", "DR_LU_C12", "DR_LU_C15")], [True, True, True])
    v.verifier("apres l'extinction : le compte est toujours 3", compter(jeu2)[0], 3)
    v.verifier("un point jamais lu reste a zero", leve(jeu2, "DR_LU_B07"), False)
    jeu2.fin()
