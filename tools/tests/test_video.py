"""Test de la file d'ecritures video et de l'envoi des palettes (src/video.asm).

Deux facons de deposer une demande :
  - deposer() ecrit directement dans la file en memoire vive (structure lue
    par les symboles) : sert a remplir la file d'un coup ;
  - appeler_demander_case() fait executer la VRAIE routine DemanderCase par
    l'emulateur, avec les registres d'entree voulus (le test pose l'adresse de
    retour sur la pile et place le compteur ordinal sur la routine).
"""
import os

import numpy as np
from PIL import Image

from outils import Jeu, RACINE, lire_constantes

FILE_PAR_IMAGE = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"FILE_PAR_IMAGE")["FILE_PAR_IMAGE"]
# Capture de reference de l'image de depart. Avant T08 : T04-depart-avant.png (brigade d'origine). Le ticket T08 a
# retouche l'ecran de la brigade (haies, sentier, voiture deplacee) : la reference est maintenant la capture du moteur
# apres retouche, regardee a l'oeil (docs/captures/T08-depart-moteur.png).
CAPTURE_AVANT = os.path.join(RACINE, "docs", "captures", "T08-depart-moteur.png")


# ---------- petits outils ----------

def adresse_case(col, ligne):
    return 0x9800 + ligne * 32 + col


def lire_case(jeu, col, ligne):
    """(tuile, attribut) de la case, lus dans la banque video 0 puis 1."""
    m = jeu.pb.memory
    a = adresse_case(col, ligne)
    return m[a], m[1, a]


def deposer(jeu, demandes):
    """Depose des demandes (col, ligne, tuile, attribut) comme DemanderCase."""
    m = jeu.pb.memory
    fichier = jeu.adresse("wFile")
    ecr = jeu.adresse("hFileEcr")
    place = m[ecr]
    for col, ligne, tuile, attr in demandes:
        adr = adresse_case(col, ligne)
        octets = [adr & 0xFF, adr >> 8, tuile, attr]
        for i, o in enumerate(octets):
            m[fichier + place + i] = o
            if place < 128:                      # miroir des 32 premieres places
                m[fichier + 256 + place + i] = o
        place = (place + 4) & 0xFF
    m[ecr] = place


def appeler_demander_case(jeu, col, ligne, tuile, attr):
    """Fait executer DemanderCase par l'emulateur, au debut du tour de boucle
    (l'interruption de fin d'image vient de passer, le processeur ne dort pas).
    Rend (retenue, (b, c, d, e) au retour). Les registres du jeu sont remis
    tels quels ensuite : la boucle continue comme si de rien n'etait."""
    pb = jeu.pb
    r = pb.register_file
    m = pb.memory
    point = jeu.adresse("EtatCourant")          # appelee une fois par image
    etat = {"phase": 0}

    def au_point(_):
        if etat["phase"] == 0:                  # on lance DemanderCase
            etat["sauve"] = (r.A, r.F, r.B, r.C, r.D, r.E, r.HL)
            r.B, r.C, r.D, r.E = col, ligne, tuile, attr
            sp = r.SP - 2
            r.SP = sp
            m[sp] = point & 0xFF                # elle reviendra ici
            m[sp + 1] = point >> 8
            r.PC = jeu.adresse("DemanderCase")
            etat["phase"] = 1
        elif etat["phase"] == 1:                # retour de DemanderCase
            etat["resultat"] = (bool(r.F & 0x10), (r.B, r.C, r.D, r.E))
            r.A, r.F, r.B, r.C, r.D, r.E, r.HL = etat["sauve"]
            etat["phase"] = 2

    pb.hook_register(0, point, au_point, None)
    for _ in range(3):
        pb.tick(1)
        if etat["phase"] == 2:
            break
    pb.hook_deregister(0, point)
    assert etat["phase"] == 2, "DemanderCase n'est pas revenue"
    return etat["resultat"]


def bloc(jeu, col, ligne):
    """Les 8x8 pixels de la case (col, ligne) dans la capture."""
    img = np.array(jeu.pb.screen.ndarray)
    return img[ligne * 8:ligne * 8 + 8, col * 8:col * 8 + 8].copy()


def demarrer():
    jeu = Jeu()
    jeu.attendre(180)
    return jeu


# ---------- les tests ----------

def test_depart_inchange(v):
    """L'image de depart est identique, pixel pour pixel, a la capture de reference (T08, voir CAPTURE_AVANT)."""
    jeu = demarrer()
    chemin = jeu.photo("video_depart")
    avant = np.array(Image.open(CAPTURE_AVANT).convert("RGB"))
    apres = np.array(Image.open(chemin).convert("RGB"))
    v.verifier("capture de depart = capture de reference (T08)", bool((avant == apres).all()), True)
    v.verifier("file vide au depart", (jeu.lire("hFileLec"), jeu.lire("hFileEcr")), (0, 0))
    v.verifier("aucune demande de palettes en attente", jeu.lire("hPalettes"), 0)
    v.verifier("position de depart", jeu.position(), (72, 78))
    # les copies de travail contiennent bien les palettes du jeu
    with open(os.path.join(RACINE, "gendarme.gbc"), "rb") as f:
        rom = f.read()
    for nom_rom, nom_ram in (("Palettes_Bourg", "wPalDecor"), ("PalettesPersos", "wPalPersos")):
        a = jeu.symboles[nom_rom][1]
        attendu = list(rom[a:a + 64])
        ram = jeu.adresse(nom_ram)
        v.verifier(f"{nom_ram} = {nom_rom}", [jeu.pb.memory[ram + i] for i in range(64)], attendu)
    jeu.fin()


def test_une_case_a_l_image_suivante(v):
    jeu = demarrer()
    m = jeu.pb.memory
    cible = (2, 0)       # de l'herbe, en haut a gauche
    source = (8, 2)      # le toit bleu de la brigade
    tuile_src, attr_src = lire_case(jeu, *source)
    avant = bloc(jeu, *cible)
    v.verifier("la case cible est differente de la source (le test a un sens)",
               bool((avant != bloc(jeu, *source)).any()), True)
    v.verifier("tuile et attribut de la cible avant", lire_case(jeu, *cible) != (tuile_src, attr_src), True)

    # la vraie routine DemanderCase, avec la colonne 2 et la ligne 0
    retenue, regs = appeler_demander_case(jeu, cible[0], cible[1], tuile_src, attr_src)
    v.verifier("DemanderCase : retenue a 0 (accepte)", retenue, False)
    v.verifier("DemanderCase : b, c, d, e rendus intacts", regs, (cible[0], cible[1], tuile_src, attr_src))
    # ce que la routine a ecrit dans la file
    fichier = jeu.adresse("wFile")
    adr = adresse_case(*cible)
    place = jeu.lire("hFileLec")  # la file etait vide : la demande est a la place lue
    v.verifier("la demande attend dans la file (pas encore ecrite a l'ecran)",
               (jeu.lire("hFileEcr"), lire_case(jeu, *cible) != (tuile_src, attr_src)), ((place + 4) & 0xFF, True))
    v.verifier("le contenu de la file : adresse, tuile, attribut",
               [m[fichier + place + i] for i in range(4)], [adr & 0xFF, adr >> 8, tuile_src, attr_src])

    # a la fin d'image suivante : la case est ecrite en memoire video ; l'image d'apres la montre
    jeu.attendre(1)
    v.verifier("apres une fin d'image : file videe", jeu.lire("hFileLec"), jeu.lire("hFileEcr"))
    v.verifier("tuile (banque 0) et attribut (banque 1) ecrits", lire_case(jeu, *cible), (tuile_src, attr_src))
    jeu.attendre(1)
    v.verifier("la capture montre la case demandee", bool((bloc(jeu, *cible) == bloc(jeu, *source)).all()), True)
    v.verifier("la banque video est remise a 0 (bit 0 de rVBK)", m[0xFF4F] & 1, 0)
    jeu.photo("video_une_case")
    v.verifier("le reste du jeu tourne (position)", jeu.position(), (72, 78))
    jeu.fin()


def test_plus_de_32_demandes(v):
    jeu = demarrer()
    m = jeu.pb.memory
    # 40 cases dans des lignes qu'on ne voit pas (20 et 21) : tuile et attribut propres a chacune
    demandes = [(i % 32, 20 + i // 32, 100 + i, i % 8) for i in range(40)]
    avant = [lire_case(jeu, c, l) for c, l, _, _ in demandes]
    deposer(jeu, demandes)
    jeu.attendre(1)
    fait = [lire_case(jeu, c, l) == (t, a) for c, l, t, a in demandes]
    v.verifier("apres 1 image : les 32 premieres sont ecrites", fait[:32], [True] * 32)
    v.verifier("apres 1 image : les 8 autres attendent (pas encore ecrites)",
               [lire_case(jeu, c, l) for c, l, _, _ in demandes[32:]], avant[32:])
    v.verifier("apres 1 image : il reste 8 cases dans la file",
               (jeu.lire("hFileEcr") - jeu.lire("hFileLec")) & 0xFF, 8 * 4)
    jeu.attendre(1)
    fait = [lire_case(jeu, c, l) == (t, a) for c, l, t, a in demandes]
    v.verifier("apres 2 images : les 40 sont ecrites, rien de perdu", fait, [True] * 40)
    v.verifier("apres 2 images : file vide", jeu.lire("hFileLec"), jeu.lire("hFileEcr"))
    v.verifier("banque video remise a 0", m[0xFF4F] & 1, 0)
    v.verifier("le jeu tourne toujours (position)", jeu.position(), (72, 78))
    jeu.fin()


def test_anneau_et_miroir(v):
    """Beaucoup de lots de 40 : la place de lecture fait plusieurs tours de l'anneau."""
    jeu = demarrer()
    attendu = {}
    ok = True
    for lot in range(8):
        demandes = []
        for i in range(40):
            col = (lot * 7 + i) % 32
            ligne = 22 + (i % 5)
            demandes.append((col, ligne, (lot * 40 + i) & 0xFF, (lot + i) % 8))
        for c, l, t, a in demandes:
            attendu[(c, l)] = (t, a)
        deposer(jeu, demandes)
        jeu.attendre(2)
        if jeu.lire("hFileLec") != jeu.lire("hFileEcr"):
            ok = False
    v.verifier("la file est vide apres chaque lot", ok, True)
    faux = [(k, lire_case(jeu, *k), val) for k, val in attendu.items() if lire_case(jeu, *k) != val]
    v.verifier("toutes les cases ont la derniere valeur demandee (aucune perte, aucun melange)", faux, [])
    # 8 lots x 160 octets = 1280 octets : la place de lecture a fait 5 tours
    v.verifier("la place de lecture a bien tourne (320 places deposees)", jeu.lire("hFileLec") % 4, 0)
    jeu.fin()


def test_file_pleine(v):
    jeu = demarrer()
    m = jeu.pb.memory
    # 63 places = file pleine (une place reste libre pour distinguer pleine et vide)
    deposer(jeu, [(i % 32, 20 + i // 32, 1, 0) for i in range(63)])
    v.verifier("file pleine : hFileEcr", jeu.lire("hFileEcr"), 252)
    # une image « palettes » ne vide pas la file : DemanderCase la trouve pleine
    m[jeu.adresse("hPalettes")] = 1
    retenue, regs = appeler_demander_case(jeu, 5, 5, 9, 9)
    v.verifier("file pleine : DemanderCase refuse (retenue a 1)", retenue, True)
    v.verifier("file pleine : b, c, d, e rendus intacts", regs, (5, 5, 9, 9))
    v.verifier("file pleine : rien n'a ete ajoute", jeu.lire("hFileEcr"), 252)
    v.verifier("la case refusee n'a pas ete ecrite", lire_case(jeu, 5, 5) != (9, 9), True)
    jeu.attendre(4)
    v.verifier("ensuite la file se vide", jeu.lire("hFileLec"), jeu.lire("hFileEcr"))
    # et elle accepte de nouveau
    retenue, _ = appeler_demander_case(jeu, 5, 5, 9, 1)
    v.verifier("ensuite DemanderCase accepte de nouveau", retenue, False)
    jeu.attendre(2)
    v.verifier("et la case est ecrite", lire_case(jeu, 5, 5), (9, 1))
    jeu.fin()


def test_palettes_decor(v):
    jeu = demarrer()
    m = jeu.pb.memory
    cible = (2, 0)
    _, attr = lire_case(jeu, *cible)
    pal = attr & 7
    avant = bloc(jeu, *cible)
    # toutes les couleurs de cette palette deviennent du rouge pur ($001F)
    base = jeu.adresse("wPalDecor") + pal * 8
    for i in range(4):
        m[base + 2 * i] = 0x1F
        m[base + 2 * i + 1] = 0x00
    jeu.attendre(2)
    v.verifier("sans demande, la couleur affichee ne change pas", bool((bloc(jeu, *cible) == avant).all()), True)
    m[jeu.adresse("hPalettes")] = 1     # = DemanderPalettes
    jeu.attendre(1)
    v.verifier("le drapeau est retombe a 0 apres l'envoi", jeu.lire("hPalettes"), 0)
    jeu.attendre(1)
    img = bloc(jeu, *cible)
    r, g, b = (int(x) for x in img[3, 3][:3])
    v.verifier("le pixel est devenu rouge", (r > 200, g < 40, b < 40), (True, True, True))
    v.verifier("tout le bloc a change de couleur", bool((img != avant).any()), True)
    jeu.photo("video_palette_decor")
    jeu.fin()


def test_palettes_personnages(v):
    jeu = demarrer()
    m = jeu.pb.memory
    # la palette du premier morceau du gendarme (octet d'attributs de wOAM)
    pal = m[jeu.adresse("wOAM") + 3] & 7
    zone = lambda: np.array(jeu.pb.screen.ndarray)[78:94, 72:88].copy()
    avant = zone()
    base = jeu.adresse("wPalPersos") + pal * 8
    for i in range(4):                  # tout en vert pur ($03E0)
        m[base + 2 * i] = 0xE0
        m[base + 2 * i + 1] = 0x03
    m[jeu.adresse("hPalettes")] = 1
    jeu.attendre(2)
    apres = zone()
    verts = int(((apres[:, :, 1] > 200) & (apres[:, :, 0] < 40) & (apres[:, :, 2] < 40)).sum())
    v.verifier("des pixels du gendarme sont devenus verts", verts > 0, True)
    v.verifier("le gendarme a change de couleur", bool((apres != avant).any()), True)
    jeu.photo("video_palette_persos")
    jeu.fin()


def test_image_palettes_etale_les_cases(v):
    """Une image qui envoie les palettes ne vide pas la file : les cases attendent l'image suivante."""
    jeu = demarrer()
    m = jeu.pb.memory
    demandes = [(i, 20, 50 + i, 1) for i in range(5)]
    deposer(jeu, demandes)
    m[jeu.adresse("hPalettes")] = 1
    jeu.attendre(1)
    v.verifier("image palettes : les palettes sont parties", jeu.lire("hPalettes"), 0)
    v.verifier("image palettes : les 5 cases attendent toujours", (jeu.lire("hFileEcr") - jeu.lire("hFileLec")) & 0xFF, 20)
    jeu.attendre(1)
    v.verifier("image suivante : les 5 cases sont ecrites",
               [lire_case(jeu, c, l) == (t, a) for c, l, t, a in demandes], [True] * 5)
    jeu.fin()
