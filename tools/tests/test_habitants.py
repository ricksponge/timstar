"""T12 : afficher les habitants depuis les donnees de l'ecran.

On verifie : le heros bute sur un habitant, case par case ; un habitant absent n'est ni dessine ni
bloquant, et apparait quand son drapeau se leve ; les 4 regards donnent la bonne pose (avec un
personnage a 3 images, le gendarme, posé comme un habitant par un ecran d'essai) ; l'ordre de
dessin ; le regard est relu a chaque image ; la limite de places de la table des personnages.
Les ecrans d'essai sont des copies de la cartouche ou l'ecran 0 est remplace (comme test_ecran.py).
"""
import os
import shutil
import sys
import tempfile

from outils import Jeu, RACINE, ROM, lire_constantes, lire_symboles

sys.path.insert(0, os.path.join(RACINE, "tools"))
import cartes  # noqa: E402
import dessins  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
L, H = 20, 18


def _numero_perso(nom):
    """Le numero d'un personnage est son rang dans donnees/persos : il bouge des qu'on
    ajoute un personnage (T13 en a ajoute six). On le lit donc dans les donnees."""
    chemin = os.path.join(RACINE, "build", "donnees", "ecrans.inc")
    with open(chemin) as f:
        for ligne in f:
            if ligne.startswith("DEF P_%s " % nom.upper()):
                return int(ligne.split()[-1])
    raise AssertionError("P_%s introuvable" % nom.upper())


P_GENDARME = _numero_perso("gendarme")
P_HABITANT = _numero_perso("habitant")
P_VOITURE = _numero_perso("voiture")
HAUT, BAS, GAUCHE, DROITE = 0, 1, 2, 3          # REGARD_... des fichiers d'ecran
_DIR = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"DIR_[A-Z]+")
DIR_BAS, DIR_HAUT, DIR_GAUCHE, DIR_DROITE = _DIR["DIR_BAS"], _DIR["DIR_HAUT"], _DIR["DIR_GAUCHE"], _DIR["DIR_DROITE"]
TOUJOURS = 0xFF


# ---------- petits outils (les memes que test_ecran.py : on reste independant de ce fichier) ----------

def lire(jeu, nom, n):
    a = jeu.adresse(nom)
    return [jeu.pb.memory[a + i] for i in range(n)]


def lire_rom(jeu, nom, n):
    a = jeu.adresse(nom)
    return [jeu.pb.memory[a + i] for i in range(n)]


def lire_oam(jeu, debut, nb):
    o = lire(jeu, "wOAM", 160)
    return [tuple(o[4 * (debut + i):4 * (debut + i) + 4]) for i in range(nb)]


def appeler(jeu, nom, **regs):
    """Fait executer la routine `nom` au debut d'un tour de boucle (registres rendus au jeu ensuite)."""
    pb = jeu.pb
    r = pb.register_file
    m = pb.memory
    point = jeu.adresse("EtatCourant")
    etat = {"phase": 0}

    def au_point(_):
        if etat["phase"] == 0:
            etat["sauve"] = (r.A, r.F, r.B, r.C, r.D, r.E, r.HL)
            for k, val in regs.items():
                setattr(r, k, val)
            sp = r.SP - 2
            r.SP = sp
            m[sp] = point & 0xFF
            m[sp + 1] = point >> 8
            r.PC = jeu.adresse(nom)
            etat["phase"] = 1
        elif etat["phase"] == 1:
            etat["res"] = {"A": r.A, "carry": bool(r.F & 0x10), "nz": not (r.F & 0x80)}
            r.A, r.F, r.B, r.C, r.D, r.E, r.HL = etat["sauve"]
            etat["phase"] = 2

    pb.hook_register(0, point, au_point, None)
    for _ in range(8):
        pb.tick(1)
        if etat["phase"] == 2:
            break
    pb.hook_deregister(0, point)
    assert etat["phase"] == 2, f"{nom} n'est pas revenue"
    return etat["res"]


def lever(jeu, numero, leve=True):
    """Simule un drapeau d'histoire (le tableau provisoire wDrapeaux) puis refait l'ecran."""
    a = jeu.adresse("wDrapeaux") + numero // 8
    bit = 1 << (numero % 8)
    jeu.pb.memory[a] = (jeu.pb.memory[a] | bit) if leve else (jeu.pb.memory[a] & ~bit & 0xFF)
    appeler(jeu, "RecalculerCollision")
    jeu.attendre(3)


# ---------- l'ecran d'essai : une prairie vide, et la liste de personnages qu'on veut ----------

def bloc_libre():
    _, _, zones, _ = cartes.charger_ecrans(DONNEES)
    for i, b in enumerate(zones["bourg"].blocs):
        if b.collision == "libre":
            return i
    raise AssertionError("aucun bloc libre dans la zone bourg")


def entree(code, col, ligne, regard=BAS, drapeau=TOUJOURS, script=0):
    return [code, col, ligne, regard, 0, drapeau, script & 255, script >> 8]


def fabriquer_rom(dossier, entrees):
    """Copie de la cartouche dont l'ecran 0 est une prairie vide avec ces personnages."""
    sym = lire_symboles()
    banque = sym["Ecran_BOURG_01"][0]
    adr = 0x7000
    with open(ROM, "rb") as f:
        rom = bytearray(f.read())
    base = banque * 0x4000 + (adr - 0x4000)
    libre = rom[base]
    assert all(b == libre for b in rom[base:base + 0x400]), "la place de l'ecran d'essai n'est pas libre"
    persos = bytearray()
    for e in entrees:
        persos += bytes(e)
    persos += bytes([0xFF])
    persos_adr = adr + 12 + L * H
    ecran = bytearray([0, 0] + [0xFF] * 4 + [0] * 6) + bytes([bloc_libre()] * (L * H)) + persos
    portes_adr = adr + len(ecran)
    ecran += bytes([0xFF])
    decl_adr = adr + len(ecran)
    ecran += bytes([0xFF])
    ecran[6:12] = bytes([portes_adr & 255, portes_adr >> 8, persos_adr & 255, persos_adr >> 8,
                         decl_adr & 255, decl_adr >> 8])
    rom[base:base + len(ecran)] = ecran
    t = sym["TableEcrans"][1]
    rom[t + 1:t + 3] = bytes([adr & 255, adr >> 8])
    chemin = os.path.join(dossier, "essai.gbc")
    with open(chemin, "wb") as f:
        f.write(rom)
    return chemin


class Essai:
    """Un jeu lance sur un ecran d'essai ; fin() nettoie."""

    def __init__(self, entrees):
        self.dossier = tempfile.mkdtemp(prefix="essai-t12-")
        self.jeu = Jeu(rom=fabriquer_rom(self.dossier, entrees))
        self.jeu.attendre(180)

    def fin(self):
        self.jeu.fin()
        shutil.rmtree(self.dossier, ignore_errors=True)


def carre(col, ligne):
    return {(col, ligne), (col + 1, ligne), (col, ligne + 1), (col + 1, ligne + 1)}


def cases_bloquees(jeu):
    """Les cases bloquees de wCollision (bit 0) : ensemble de (colonne, ligne)."""
    coll = lire(jeu, "wCollision", L * H)
    return {(x, y) for y in range(H) for x in range(L) if coll[y * L + x] & 1}


def oam_pose(pose, col, ligne):
    """Les 4 objets attendus d'un personnage 16x16 : pose = 8 octets (tuile, attribut) x 4."""
    y, x = ligne * 8 + 16, col * 8 + 8
    pos = [(y, x), (y, x + 8), (y + 8, x), (y + 8, x + 8)]
    return [(pos[k][0], pos[k][1], pose[2 * k], pose[2 * k + 1]) for k in range(4)]


def pose_rom(jeu, table, direction, image, nb_images):
    base = jeu.adresse(table) + (direction * nb_images + image) * 8
    return [jeu.pb.memory[base + k] for k in range(8)]


# ---------- la brigade : le heros bute sur l'habitant ----------

def test_le_heros_bute_sur_l_habitant_de_la_brigade(v):
    jeu = Jeu()
    jeu.attendre(180)
    # l'habitant est en colonne 3, ligne 10 : 2x2 cases, soit x de 24 a 39, y de 80 a 95
    v.verifier("l'habitant de la brigade est dans la liste des presents", jeu.lire("wNbPresents"), 2)
    jeu.tenir("down", 4)                                   # (72, 82) : les pieds sont a la hauteur de l'habitant
    jeu.tenir("left", 200)
    v.verifier("le heros s'arrete contre l'habitant (pieds a x + 4 = 40)", jeu.position(), (36, 82))
    # case par case : exactement les 4 cases de l'habitant, en plus du decor
    bloquees = cases_bloquees(jeu)
    v.verifier("les 4 cases de l'habitant bloquent", carre(3, 10) <= bloquees, True)
    jeu.fin()


# ---------- present, absent, drapeau ----------

def test_habitant_absent_ni_dessine_ni_bloquant(v):
    # A toujours present en colonne 4 ; B (drapeau 5, baisse) en colonne 10 ; C (drapeau 6, leve) en colonne 15
    e = Essai([entree(P_HABITANT, 4, 4), entree(P_HABITANT, 10, 4, drapeau=5),
               entree(P_HABITANT, 15, 4, drapeau=6)])
    jeu = e.jeu
    a = jeu.adresse("wDrapeaux") + 0
    jeu.pb.memory[a] = 1 << 6                               # le drapeau 6 est leve
    appeler(jeu, "RecalculerCollision")
    jeu.attendre(3)
    hab = lire_rom(jeu, "HAB_POSES", 8)
    v.verifier("2 presents (A et C), B absent", jeu.lire("wNbPresents"), 2)
    v.verifier("la table des personnages : A puis C, rien d'autre",
               lire_oam(jeu, 4, 9), oam_pose(hab, 4, 4) + oam_pose(hab, 15, 4) + [(0, 0, 0, 0)])
    v.verifier("seules les cases de A et de C bloquent", cases_bloquees(jeu), carre(4, 4) | carre(15, 4))
    # le heros ne peut pas se tenir sur une case de l'absent : il marche dessus sans buter
    jeu.tenir("up", 100)                                   # tout droit vers le haut, x = 72
    v.verifier("le heros monte jusqu'en haut de l'ecran", jeu.position(), (72, 0))
    e.fin()


def test_le_drapeau_fait_apparaitre_et_disparaitre(v):
    e = Essai([entree(P_HABITANT, 5, 6, drapeau=5)])
    jeu = e.jeu
    v.verifier("drapeau baisse : personne", jeu.lire("wNbPresents"), 0)
    v.verifier("drapeau baisse : table vide", lire_oam(jeu, 4, 4), [(0, 0, 0, 0)] * 4)
    v.verifier("drapeau baisse : aucune case bloquee", cases_bloquees(jeu), set())
    lever(jeu, 5)
    hab = lire_rom(jeu, "HAB_POSES", 8)
    v.verifier("drapeau leve : il est la", jeu.lire("wNbPresents"), 1)
    v.verifier("drapeau leve : dessine", lire_oam(jeu, 4, 4), oam_pose(hab, 5, 6))
    v.verifier("drapeau leve : ses 4 cases bloquent", cases_bloquees(jeu), carre(5, 6))
    jeu.photo("T12-habitant-apparait")
    lever(jeu, 5, False)
    v.verifier("drapeau rebaisse : table vide", lire_oam(jeu, 4, 4), [(0, 0, 0, 0)] * 4)
    v.verifier("drapeau rebaisse : plus de case bloquee", cases_bloquees(jeu), set())
    # un autre numero de drapeau, dans un autre octet du tableau (bit 7 de l'octet 3 : drapeau 31)
    jeu.pb.memory[jeu.adresse("wDrapeaux") + 3] = 0x80
    res = appeler(jeu, "TesterDrapeau", A=31)
    v.verifier("TesterDrapeau 31 : leve (NZ)", res["nz"], True)
    res = appeler(jeu, "TesterDrapeau", A=30)
    v.verifier("TesterDrapeau 30 : baisse (Z)", res["nz"], False)
    e.fin()


def test_le_heros_bute_sur_un_habitant_present_pas_sur_un_absent(v):
    # habitant en colonne 10, ligne 8 : x 80 a 95, y 64 a 79 ; le heros part de (72, 78) et monte
    for drapeau, attendu, nom in [(TOUJOURS, (72, 72), "present : le heros bute dessous"),
                                  (9, (72, 0), "absent : le heros passe")]:
        e = Essai([entree(P_HABITANT, 10, 8, drapeau=drapeau)])
        e.jeu.tenir("up", 100)
        # (72 + 4 = 76 .. 83 : les pieds touchent les colonnes 9 et 10 ; l'habitant est en colonne 10)
        v.verifier(nom, e.jeu.position(), attendu)
        e.fin()


# ---------- les regards, l'ordre, la voiture ----------

def test_les_quatre_regards_donnent_la_bonne_pose(v):
    # le gendarme (3 images par direction) sert de personnage d'essai : ses 4 regards ont 4 poses differentes
    e = Essai([entree(P_GENDARME, 2, 5, HAUT), entree(P_GENDARME, 6, 5, BAS),
               entree(P_GENDARME, 10, 5, GAUCHE), entree(P_GENDARME, 14, 5, DROITE)])
    jeu = e.jeu
    # 4 octets par personnage : adresse, nombre d'images, reserve. Les numeros suivent l'ordre
    # alphabetique des fichiers de donnees/persos : on les lit au lieu de les ecrire en dur.
    table = lire_rom(jeu, "TablePoses", 4 * (max(P_GENDARME, P_HABITANT, P_VOITURE) + 1))
    nb_images = table[4 * P_GENDARME + 2]
    v.verifier("TablePoses : le gendarme a 3 images par direction, l'habitant 1, la voiture 0 (sans poses)",
               (table[4 * P_GENDARME + 2], table[4 * P_HABITANT + 2], table[4 * P_VOITURE + 2]), (3, 1, 0))
    attendu = []
    for col, d in [(2, DIR_HAUT), (6, DIR_BAS), (10, DIR_GAUCHE), (14, DIR_DROITE)]:
        attendu += oam_pose(pose_rom(jeu, "GEND_POSES", d, 0, nb_images), col, 5)
    obtenu = lire_oam(jeu, 4, 16)
    v.verifier("haut, bas, gauche, droite : la pose immobile de chaque direction", obtenu, attendu)
    v.verifier("les 4 regards ne se confondent pas",
               len({tuple((t, a) for _, _, t, a in obtenu[4 * k:4 * k + 4]) for k in range(4)}), 4)
    v.verifier("le profil gauche est retourne (bit 5 de l'attribut)", obtenu[8][3] & 0x20, 0x20)
    v.verifier("le profil droit ne l'est pas", obtenu[12][3] & 0x20, 0)
    v.verifier("leurs 16 cases bloquent",
               cases_bloquees(jeu), carre(2, 5) | carre(6, 5) | carre(10, 5) | carre(14, 5))
    jeu.photo("T12-quatre-regards")
    e.fin()


def test_l_habitant_a_la_meme_pose_dans_les_quatre_regards(v):
    e = Essai([entree(P_HABITANT, 2 + 4 * k, 5, k) for k in range(4)])
    jeu = e.jeu
    hab = lire_rom(jeu, "HAB_POSES", 8)
    v.verifier("HAB_NB_IMAGES : une image, meme pose dans les 4 directions",
               lire_rom(jeu, "HAB_POSES", 32), hab * 4)
    attendu = []
    for k in range(4):
        attendu += oam_pose(hab, 2 + 4 * k, 5)
    v.verifier("4 habitants, 4 regards : le meme dessin", lire_oam(jeu, 4, 16), attendu)
    e.fin()


def test_ordre_du_fichier_et_voiture(v):
    # habitant, voiture, habitant : le heros d'abord (places 0 a 3), puis dans l'ordre du fichier
    e = Essai([entree(P_HABITANT, 1, 1), entree(P_VOITURE, 6, 6), entree(P_HABITANT, 16, 1)])
    jeu = e.jeu
    hab = lire_rom(jeu, "HAB_POSES", 8)
    morceaux = lire_rom(jeu, "Morceaux_VOITURE", 1 + 12 * 4)
    voiture = [(6 * 8 + dy + 16, 6 * 8 + dx + 8, t, a)
               for dy, dx, t, a in [tuple(morceaux[1 + 4 * k:5 + 4 * k]) for k in range(12)]]
    v.verifier("habitant, voiture, habitant : places 4 a 23",
               lire_oam(jeu, 4, 20), oam_pose(hab, 1, 1) + voiture + oam_pose(hab, 16, 1))
    v.verifier("le heros est dans les places 0 a 3 (a sa position)", lire_oam(jeu, 0, 1)[0][:2], (78 + 16, 72 + 8))
    v.verifier("puis rien", lire_oam(jeu, 24, 16), [(0, 0, 0, 0)] * 16)
    # la voiture bloque ses 12 cases (4 x 3)
    voit_cases = {(6 + c, 6 + r) for r in range(3) for c in range(4)}
    v.verifier("cases bloquees : les 2 habitants et la voiture",
               cases_bloquees(jeu), carre(1, 1) | carre(16, 1) | voit_cases)
    e.fin()


# ---------- dessin a chaque image, depuis les donnees ----------

def test_le_regard_est_relu_a_chaque_image(v):
    e = Essai([entree(P_GENDARME, 8, 3, BAS)])
    jeu = e.jeu
    nb_images = 3
    v.verifier("regard bas au depart",
               lire_oam(jeu, 4, 4), oam_pose(pose_rom(jeu, "GEND_POSES", DIR_BAS, 0, nb_images), 8, 3))
    # le regard de l'entree wPresents (4e octet) change : l'image suivante le montre (T16 s'en servira)
    jeu.pb.memory[jeu.adresse("wPresents") + 3] = DIR_DROITE
    jeu.attendre(2)
    v.verifier("regard droite a l'image suivante",
               lire_oam(jeu, 4, 4), oam_pose(pose_rom(jeu, "GEND_POSES", DIR_DROITE, 0, nb_images), 8, 3))
    e.fin()


def test_trop_de_personnages_ne_cassent_pas_l_affichage(v):
    # 10 habitants de 4 morceaux : il n'y a de la place que pour 9 (places 4 a 39)
    e = Essai([entree(P_HABITANT, 2 * k, 4) for k in range(10)])
    jeu = e.jeu
    jeu.attendre(5)
    hab = lire_rom(jeu, "HAB_POSES", 8)
    attendu = []
    for k in range(9):
        attendu += oam_pose(hab, 2 * k, 4)
    v.verifier("les 9 premiers sont dessines, jusqu'a la place 39", lire_oam(jeu, 4, 36), attendu)
    v.verifier("9 presents", jeu.lire("wNbPresents"), 9)
    v.verifier("le 10e ne bloque pas", cases_bloquees(jeu), set().union(*[carre(2 * k, 4) for k in range(9)]))
    zone = lire(jeu, "wEcranZone", 12)
    v.verifier("l'en-tete de l'ecran, juste apres la table, n'est pas abime", zone[:6], [0, 0, 0xFF, 0xFF, 0xFF, 0xFF])
    hero = lire_oam(jeu, 0, 4)
    v.verifier("le heros est intact (places 0 a 3)", [o[:2] for o in hero][:1], [(78 + 16, 72 + 8)])
    e.fin()


def test_image_de_depart_toujours_identique(v):
    """Rappel du test de T07, reference mise a jour par T08 : la capture de depart n'a pas bouge (l'habitant et la voiture sont maintenant
    dessines a chaque image depuis les donnees)."""
    import numpy as np
    from PIL import Image
    jeu = Jeu()
    jeu.attendre(180)
    chemin = jeu.photo("ecran_depart_t12")
    avant = np.array(Image.open(os.path.join(RACINE, "docs", "captures", "T08-depart-moteur.png")).convert("RGB"))
    apres = np.array(Image.open(chemin).convert("RGB"))
    v.verifier("capture de depart = capture d'avant (pixel pour pixel)", bool((avant == apres).all()), True)
    jeu.fin()
