"""T32 : l'ecran titre TIMSTAR.

- le jeu COMMENCE par l'ecran titre (ETAT_TITRE), et y revient apres une remise a zero ;
- l'ecran montre le lettrage TIMSTAR, la mention de fiction et « Appuie sur Start » ;
- Start sort du titre par ETAT_CHOIX (T80 : l'ecran de choix n'est plus dessine, le jeu va droit a Timothee : voir test_depart.py), la touche A aussi, B ne fait rien ;
- l'invite clignote (seule sa palette change : l'image du reste ne bouge pas) ;
- le dessin du lettrage dans la cartouche est bien celui de donnees/interface/titre/lettrage.txt,
  et les textes affiches sont bien ceux de donnees/interface/titre/textes.txt ;
- l'en-tete de la cartouche ($0134) porte TIMSTAR.

Aucun numero n'est ecrit en dur : les etats sont lus dans src/materiel.inc, les phases et les
places a l'ecran dans src/titre.asm, les octets des caracteres dans la table de la police.
"""
import os
import re

from outils import Jeu, RACINE, lire_constantes, lire_symboles

SRC = os.path.join(RACINE, "src")
DOSSIER_TITRE = os.path.join(RACINE, "donnees", "interface", "titre")
LETTRAGE = os.path.join(DOSSIER_TITRE, "lettrage.txt")
TEXTES = os.path.join(DOSSIER_TITRE, "textes.txt")

_ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
ETAT_TITRE, ETAT_CHOIX = _ETATS["ETAT_TITRE"], _ETATS["ETAT_CHOIX"]
_TI = lire_constantes(os.path.join(SRC, "titre.asm"), r"TI_[A-Z_0-9]+")
TI_ATTENTE, TI_SORTIE = _TI["TI_ATTENTE"], _TI["TI_SORTIE"]
TI_NB_LETTRES = _TI["TI_NB_LETTRES"]
TI_RANGEE_INVITE, TI_RANGEE_MENTION = _TI["TI_RANGEE_INVITE"], _TI["TI_RANGEE_MENTION"]

LIMITE = 400          # images au plus pour que l'ecran titre soit pret (le demarrage dure ~90 images)
LIMITE_SORTIE = 60    # images au plus pour que le fondu de sortie finisse


def rom():
    with open(os.path.join(RACINE, "gendarme.gbc"), "rb") as f:
        return f.read()


def adresse_rom(nom):
    """L'octet d'un symbole dans le fichier .gbc (banque 0 en place, les autres a banque * 16 Ko)."""
    banque, adresse = lire_symboles()[nom]
    return banque * 0x4000 + (adresse - 0x4000 if banque else adresse)


def jusqu_a_l_ecran_titre(jeu, v, quoi="l'ecran titre est pret"):
    """Attend que l'ecran titre soit affiche et attende une touche. Rend le nombre d'images."""
    phase = jeu.adresse("wTitrePhase")
    for n in range(LIMITE):
        jeu.attendre(1)
        if jeu.lire("hEtat") == ETAT_TITRE and jeu.pb.memory[phase] == TI_ATTENTE:
            jeu.attendre(2)     # l'ecran vient de se rallumer : on laisse l'image se dessiner
            v.verifier(quoi, True, True)
            return n
    v.verifier(f"{quoi} (etat {jeu.lire('hEtat')}, phase {jeu.pb.memory[phase]} apres {LIMITE} images)", False, True)
    return LIMITE


def jusqu_a_l_etat(jeu, etat):
    for _ in range(LIMITE_SORTIE):
        jeu.attendre(1)
        if jeu.lire("hEtat") == etat:
            return True
    return False


# ---------- le dessin et les textes viennent bien des fichiers de donnees ----------

def lire_lettrage():
    """donnees/interface/titre/lettrage.txt -> [(lettre, 24 lignes de 16 chiffres)], dans l'ordre du fichier."""
    lettres, nom, lignes = [], None, []
    for brute in open(LETTRAGE, encoding="utf-8"):
        ligne = brute.split(";")[0].strip()
        if not ligne:
            continue
        if ligne.startswith("lettre "):
            nom, lignes = ligne.split()[1], []
        elif ligne == "fin":
            lettres.append((nom, lignes))
        else:
            lignes.append(ligne)
    return lettres


def lire_textes():
    """donnees/interface/titre/textes.txt -> {bloc: [lignes]}."""
    blocs, nom = {}, None
    for brute in open(TEXTES, encoding="utf-8"):
        ligne = brute.split(";")[0].rstrip("\n")
        if not ligne.strip():
            continue
        if ligne == "fin":
            nom = None
        elif nom is None:
            nom, blocs[ligne.strip()] = ligne.strip(), []
        else:
            blocs[nom].append(ligne)
    return blocs


def codes_police():
    """{caractere: octet} d'apres la table fabriquee par tools/police.py."""
    chemin = os.path.join(RACINE, "build", "donnees", "charmap.inc")
    codes = {}
    for m in re.finditer(r'CHARMAP "(.+?)", \$([0-9A-F]{2})', open(chemin, encoding="utf-8").read()):
        codes[m.group(1).replace('\\"', '"')] = int(m.group(2), 16)
    return codes


def test_le_lettrage_de_la_cartouche_est_celui_du_fichier_de_dessin(v):
    """Le dessin lisible (lettrage.txt) et les tuiles de la cartouche disent la meme chose, pixel pour pixel."""
    lettres = lire_lettrage()
    v.verifier("autant de lettres dessinees que le jeu en attend", len(lettres), TI_NB_LETTRES)
    v.verifier("les lettres dessinees sont celles de TIMSTAR", sorted(n for n, _ in lettres), list("AIMRST"))
    octets = rom()
    debut = adresse_rom("Tuiles_Titre")
    attendu = bytearray()
    for nom, lignes in lettres:
        v.verifier(f"{nom} : 24 lignes de 16 pixels", (len(lignes), {len(l) for l in lignes}), (24, {16}))
        for rangee in range(3):
            for case in range(2):
                for y in range(8):
                    ligne = lignes[rangee * 8 + y][case * 8:case * 8 + 8]
                    bas = int("".join(str(int(c) & 1) for c in ligne), 2)
                    haut = int("".join(str(int(c) >> 1) for c in ligne), 2)
                    attendu += bytes((bas, haut))
    v.verifier("taille du lettrage dans la cartouche", adresse_rom("Tuiles_TitreFin") - debut, len(attendu))
    v.verifier("le lettrage de la cartouche est celui du fichier", bytes(octets[debut:debut + len(attendu)]), bytes(attendu))


def test_les_textes_de_la_cartouche_sont_ceux_du_fichier(v):
    """L'invite et la mention de fiction sont celles du fichier de textes, et elles tiennent dans le cadre."""
    blocs = lire_textes()
    codes = codes_police()
    octets = rom()
    v.verifier("le fichier donne l'invite et la mention", sorted(blocs), ["invite", "mention"])
    for ligne in blocs["invite"] + blocs["mention"]:
        v.verifier(f"« {ligne} » tient entre les bords du cadre (18 au plus)", len(ligne) <= 18, True)
    for nom, symbole in (("invite", "TiTexteInvite"), ("mention", "TiTexteMention")):
        debut = adresse_rom(symbole)
        attendu = bytearray()
        for i, ligne in enumerate(blocs[nom]):
            if i:
                attendu.append(0x01)            # TXT_LIGNE : la ligne suivante
            attendu += bytes(codes[c] for c in ligne)
        attendu.append(0x00)
        v.verifier(f"{nom} : la cartouche dit ce que dit le fichier",
                   bytes(octets[debut:debut + len(attendu)]), bytes(attendu))
    v.verifier("la mention dit que c'est une fiction",
               "fiction" in " ".join(blocs["mention"]).lower(), True)
    v.verifier("la mention parle des personnages et des situations",
               all(m in " ".join(blocs["mention"]).lower() for m in ("personnages", "situations")), True)


def test_l_entete_de_la_cartouche_porte_timstar(v):
    v.verifier("en-tete $0134", rom()[0x134:0x13B].decode("ascii"), "TIMSTAR")


# ---------- l'ecran, dans la console ----------

def test_le_jeu_commence_par_l_ecran_titre(v):
    """Au premier allumage, le jeu s'arrete sur l'ecran titre et y reste tant qu'on n'appuie sur rien."""
    jeu = Jeu(depart="titre")
    jusqu_a_l_ecran_titre(jeu, v)
    chemin = jeu.photo("T32-titre")
    jeu.attendre(120)
    v.verifier("sans toucher a rien, on reste sur le titre", jeu.lire("hEtat"), ETAT_TITRE)
    v.verifier("ni boite ni carnet", (jeu.lire("hBoite"), jeu.lire("hCarnet")), (0, 0))
    v.verifier("la capture est rangee", os.path.exists(chemin), True)
    jeu.fin()


def test_start_mene_a_l_ecran_de_choix(v):
    jeu = Jeu(depart="titre")
    jusqu_a_l_ecran_titre(jeu, v)
    jeu.tenir("start", 4)
    v.verifier("Start lance la sortie de l'ecran titre", jeu.pb.memory[jeu.adresse("wTitrePhase")], TI_SORTIE)
    v.verifier("Start mene a l'ecran de choix", jusqu_a_l_etat(jeu, ETAT_CHOIX), True)
    jeu.photo("T32-apres-start")
    jeu.fin()


def test_la_touche_a_mene_aussi_a_l_ecran_de_choix(v):
    jeu = Jeu(depart="titre")
    jusqu_a_l_ecran_titre(jeu, v)
    jeu.tenir("a", 4)
    v.verifier("A mene a l'ecran de choix", jusqu_a_l_etat(jeu, ETAT_CHOIX), True)
    jeu.fin()


def test_la_touche_b_ne_fait_rien(v):
    jeu = Jeu(depart="titre")
    jusqu_a_l_ecran_titre(jeu, v)
    jeu.tenir("b", 4)
    jeu.attendre(10)
    v.verifier("B laisse l'ecran titre en place", jeu.lire("hEtat"), ETAT_TITRE)
    v.verifier("B ne lance pas la sortie", jeu.pb.memory[jeu.adresse("wTitrePhase")], TI_ATTENTE)
    jeu.fin()


def test_l_etat_revient_au_titre_apres_une_remise_a_zero(v):
    """On joue l'ecran titre, on passe a la suite, on eteint la console et on la rallume avec la meme
    memoire de sauvegarde : le jeu repart de l'ecran titre."""
    jeu = Jeu(depart="titre")
    jusqu_a_l_ecran_titre(jeu, v)
    jeu.tenir("start", 4)
    v.verifier("on a bien quitte le titre", jusqu_a_l_etat(jeu, ETAT_CHOIX), True)
    memoire = jeu.eteindre()
    rallume = Jeu(ram=memoire, depart="titre")
    jusqu_a_l_ecran_titre(rallume, v, "apres une remise a zero, on revoit l'ecran titre")
    v.verifier("et l'etat est bien ETAT_TITRE", rallume.lire("hEtat"), ETAT_TITRE)
    rallume.fin()


def test_l_invite_clignote_sans_rien_redessiner(v):
    """« Appuie sur Start » disparait puis revient. Seule sa palette change : la rangee du titre, elle,
    est la meme pixel pour pixel (aucune ecriture en memoire video)."""
    jeu = Jeu(depart="titre")
    jusqu_a_l_ecran_titre(jeu, v)

    def rangee(r):
        img = jeu.pb.screen.image.convert("RGB")
        return img.crop((0, r * 8, 160, r * 8 + 8)).tobytes()

    invite = rangee(TI_RANGEE_INVITE)
    mention = rangee(TI_RANGEE_MENTION)
    cache = None
    for _ in range(120):
        jeu.attendre(1)
        if rangee(TI_RANGEE_INVITE) != invite:
            cache = rangee(TI_RANGEE_INVITE)
            jeu.photo("T32-titre-invite-eteinte")
            break
    v.verifier("l'invite finit par s'effacer", cache is not None, True)
    v.verifier("la mention de fiction, elle, ne clignote pas", rangee(TI_RANGEE_MENTION), mention)
    revenue = False
    for _ in range(120):
        jeu.attendre(1)
        if rangee(TI_RANGEE_INVITE) == invite:
            revenue = True
            break
    v.verifier("puis elle revient, identique", revenue, True)
    jeu.fin()


def test_l_ecran_titre_n_abime_pas_la_police(v):
    """Le lettrage est range APRES la police en banque video 1 : les tuiles de la police sont intactes."""
    jeu = Jeu(depart="titre")
    jusqu_a_l_ecran_titre(jeu, v)
    police = lire_constantes(os.path.join(RACINE, "build", "donnees", "police.inc"), r"POLICE_NB_TUILES")
    nb = police["POLICE_NB_TUILES"]
    octets = rom()
    debut = adresse_rom("Tuiles_Police")
    attendues = octets[debut:debut + nb * 16]
    lues = bytes(jeu.pb.memory[1, 0x8000 + i] for i in range(nb * 16))
    v.verifier("les tuiles de la police sont intactes en banque video 1", lues, bytes(attendues))
    # et le lettrage est bien range JUSTE APRES, a la tuile numero POLICE_NB_TUILES
    debut_logo = adresse_rom("Tuiles_Titre")
    taille = adresse_rom("Tuiles_TitreFin") - debut_logo
    logo = bytes(jeu.pb.memory[1, 0x8000 + nb * 16 + i] for i in range(taille))
    v.verifier("le lettrage est charge juste apres la police", logo, bytes(octets[debut_logo:debut_logo + taille]))
    jeu.fin()
