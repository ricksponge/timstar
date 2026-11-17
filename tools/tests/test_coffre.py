"""T45 : la scene d'ouverture du coffre surprise.

Le jeu : src/coffre.asm, les tuiles donnees/tuiles/coffre.png (zone « coffre ») et les textes
donnees/textes/coffre.txt. On lance la scene comme T46 le fera (LancerCoffre, A = le numero de l'objet),
on joue a la touche A et on regarde :
  - les phases s'enchainent et la scene ATTEND le joueur (elle ne s'ouvre pas toute seule) ;
  - du lancement au retour, elle dure moins de 10 secondes (doc v2/02, 6.2) ;
  - la famille et le nom montres sont ceux de donnees/collection/objets.txt (lus dans la memoire video) ;
  - les trois raretes donnent les trois palettes d'objet de la cartouche (et trois captures) ;
  - l'option « eclairs : non » (wCoffreEclairs = 0) enleve l'eclat de lumiere ;
  - la partie est gardee a la fin (les deux copies de la memoire de sauvegarde) ;
  - l'ecran d'exploration revient entier (meme image, personnages revenus, tuiles de la zone rechargees).
Aucun numero du jeu n'est recopie ici : etats, phases, palettes, raretes et tailles sont lus a la source.
"""
import os
import sys

from outils import RACINE, ROM, SYM, Jeu, lire_constantes, lire_symboles
from test_ecran import appeler

sys.path.insert(0, os.path.join(RACINE, "tools"))
import collection  # noqa: E402
import police as police_mod  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
SRC = os.path.join(RACINE, "src")
POLICE = police_mod.charger_police(DONNEES)
OBJETS = collection.charger(DONNEES, police=POLICE)

COF = lire_constantes(os.path.join(SRC, "coffre.asm"), r"COF_[A-Z_0-9]+|COFFRE_[A-Z_]+")
ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
SAUVE = lire_constantes(os.path.join(SRC, "sauvegarde.inc"), r"SAUVE_TAILLE|SAUVE_COPIE_A|SAUVE_COPIE_B")
COLL = lire_constantes(os.path.join(RACINE, "build", "donnees", "collection.inc"), r"COLL_RARE_[A-Z]+|COLL_NB")
SYMBOLES = lire_symboles(SYM)

ETAT_COFFRE = ETATS["ETAT_COFFRE"]
ETAT_EXPLORATION = ETATS["ETAT_EXPLORATION"]
IMAGES_PAR_SECONDE = 60
SCENE_MAX = 10 * IMAGES_PAR_SECONDE     # « moins de 10 secondes » (doc v2/02, 6.2)
COPIE_B = SAUVE["SAUVE_COPIE_B"] - SAUVE["SAUVE_COPIE_A"]


def octets_cartouche(nom, n):
    """Les n octets de la cartouche a l'etiquette `nom` (banque et adresse lues dans le fichier .sym)."""
    banque, adr = SYMBOLES[nom]
    with open(ROM, "rb") as f:
        rom = f.read()
    debut = banque * 0x4000 + (adr - 0x4000 if banque else adr)
    return list(rom[debut:debut + n])


def objet_de_rarete(rarete):
    """Un objet de cette rarete, avec sa famille (le premier du fichier des objets)."""
    for o in OBJETS.objets:
        if o.rarete == rarete:
            famille = collection.FAMILLES[o.famille][1]
            return o.numero, o.nom, famille
    raise AssertionError(f"aucun objet de rarete {rarete} dans donnees/collection/objets.txt")


def demarrer():
    jeu = Jeu()
    jeu.attendre(180)
    assert jeu.lire("hEtat") == ETAT_EXPLORATION, "le jeu n'est pas en exploration au demarrage"
    return jeu


def lancer(jeu, numero, eclairs=None, sorte=None):
    """Lance la scene comme le fera T46 : LancerCoffre, A = le numero de l'objet."""
    if eclairs is not None:
        jeu.pb.memory[jeu.adresse("wCoffreEclairs")] = eclairs
    if sorte is not None:
        jeu.pb.memory[jeu.adresse("wCoffreSorte")] = sorte
    appeler(jeu, "LancerCoffre", A=numero)


def attendre_phase(jeu, phase, limite=SCENE_MAX):
    """Attend un ETAT du jeu (l'etat coffre, dans cette phase), avec une limite courte. Rend les images prises."""
    for i in range(limite):
        if jeu.lire("hEtat") == ETAT_COFFRE and jeu.lire("wCoffrePhase") == phase:
            return i
        jeu.pb.tick(1)
    raise AssertionError(f"la scene n'a pas atteint la phase {phase} en {limite} images "
                         f"(etat {jeu.lire('hEtat')}, phase {jeu.lire('wCoffrePhase')})")


def taper_a(jeu, limite=120):
    """Attend la fin de la garde (le A tape trop tot est ignore), puis tape A. Rend les images prises."""
    for i in range(limite):
        if jeu.lire("wCoffreGardeA") == 0:
            break
        jeu.pb.tick(1)
    else:
        raise AssertionError("la garde du bouton A ne finit pas")
    jeu.pb.button_press("a")
    jeu.pb.tick(2)
    jeu.pb.button_release("a")
    jeu.pb.tick(1)
    return i + 3


def attendre_retour(jeu, limite=SCENE_MAX):
    for i in range(limite):
        if jeu.lire("hEtat") == ETAT_EXPLORATION:
            return i
        jeu.pb.tick(1)
    raise AssertionError(f"la scene ne rend pas la main (etat {jeu.lire('hEtat')}, phase {jeu.lire('wCoffrePhase')})")


def rangee(jeu, r):
    """Les 20 tuiles de la rangee r de la carte de fond."""
    return [jeu.pb.memory[0x9800 + r * 32 + c] for c in range(20)]


def ligne_attendue(texte):
    """La rangee de 20 tuiles qu'un texte centre doit donner (espaces autour, cadre aux deux bouts)."""
    octets = list(POLICE.encoder(texte))
    debut = (20 - len(octets)) // 2
    espace = POLICE.codes[" "]
    ligne = [espace] * 20
    ligne[debut:debut + len(octets)] = octets
    ligne[0] = POLICE.noms["cadre_g"]
    ligne[19] = POLICE.noms["cadre_d"]
    return ligne


def image_ecran(jeu):
    m = jeu.pb.memory
    return ([m[0x9800 + r * 32 + c] for r in range(18) for c in range(20)],
            [m[1, 0x9800 + r * 32 + c] for r in range(18) for c in range(20)])


def jouer_la_scene(jeu, numero, **kw):
    """Lance la scene, tape A pour ouvrir, puis A pour fermer. Rend (images totales, jeu)."""
    lancer(jeu, numero, **kw)
    images = attendre_phase(jeu, COF["COF_ATTENDRE"])
    images += taper_a(jeu)
    images += attendre_phase(jeu, COF["COF_FIN"])
    images += taper_a(jeu)
    images += attendre_retour(jeu)
    return images


# ------------------------------------------------------------------ la scene entiere
def test_coffre_la_scene_montre_l_objet_puis_rend_la_main(v):
    jeu = demarrer()
    numero, nom, famille = objet_de_rarete(collection.RARETES.index("courant"))
    avant = image_ecran(jeu)
    zone = jeu.lire("wEcranZone")
    lancer(jeu, numero)
    images = attendre_phase(jeu, COF["COF_ATTENDRE"])
    v.verifier("le coffre arrive et attend le joueur", jeu.lire("hEtat"), ETAT_COFFRE)

    jeu.attendre(90)        # sans toucher a rien, la scene ne s'ouvre pas toute seule
    v.verifier("sans la touche A, la scene reste a l'attente",
               (jeu.lire("hEtat"), jeu.lire("wCoffrePhase")), (ETAT_COFFRE, COF["COF_ATTENDRE"]))
    images += 90 + taper_a(jeu)
    images += attendre_phase(jeu, COF["COF_FIN"])
    v.verifier("la famille de l'objet est ecrite", rangee(jeu, COF["COF_RANGEE_FAMILLE"]), ligne_attendue(famille))
    v.verifier("le nom de l'objet est ecrit", rangee(jeu, COF["COF_RANGEE_NOM"]), ligne_attendue(nom))
    v.verifier("le coffre est ouvert", jeu.lire("wCoffreEtat"), COF["COF_ETAT_OUVERT"])
    jeu.photo("T45-coffre-ouvert")

    jeu.attendre(90)
    v.verifier("sans la touche A, la scene ne se ferme pas toute seule",
               (jeu.lire("hEtat"), jeu.lire("wCoffrePhase")), (ETAT_COFFRE, COF["COF_FIN"]))
    images += 90 + taper_a(jeu)
    images += attendre_retour(jeu)
    v.verifier("la scene rend la main a l'etat demande", jeu.lire("hEtat"), jeu.lire("wCoffreRetour"))
    v.verifier("la scene dure moins de 10 secondes (sans les 180 images d'attente ajoutees par le test)",
               images - 180 < SCENE_MAX, True)
    v.verifier("l'ecran d'exploration est revenu entier (les 360 cases, tuiles et palettes)",
               image_ecran(jeu) == avant, True)
    v.verifier("les tuiles de la zone sont rechargees", jeu.lire("wZoneTuiles"), zone)
    jeu.photo("T45-retour-exploration")

    ram = jeu.eteindre()
    taille = SAUVE["SAUVE_TAILLE"]
    v.verifier("la partie est gardee : la copie A n'est plus vide", any(ram[:taille]), True)
    v.verifier("la partie est gardee : les deux copies sont les memes",
               list(ram[:taille]), list(ram[COPIE_B:COPIE_B + taille]))


# ------------------------------------------------------------------ les trois raretes
def test_coffre_les_trois_raretes_ont_leurs_couleurs(v):
    palettes = octets_cartouche("CoffrePalettesRarete", 8 * COLL["COLL_RARE_NB"])
    for nom_rarete in collection.RARETES:
        rarete = collection.RARETES.index(nom_rarete)
        numero, nom, _ = objet_de_rarete(rarete)
        jeu = demarrer()
        lancer(jeu, numero)
        attendre_phase(jeu, COF["COF_ATTENDRE"])
        taper_a(jeu)
        attendre_phase(jeu, COF["COF_FIN"])
        v.verifier(f"{nom_rarete} : la scene a lu la rarete de l'objet « {nom} »", jeu.lire("wCoffreRarete"), rarete)
        debut = jeu.adresse("wPalDecor") + 8 * COF["COF_PAL_OBJET"]
        montrees = [jeu.pb.memory[debut + i] for i in range(8)]
        v.verifier(f"{nom_rarete} : l'objet a la palette de sa rarete",
                   montrees, palettes[8 * rarete:8 * rarete + 8])
        # l'invite clignote : on attend qu'elle soit visible pour la capture
        for _ in range(COF["COF_CLIGNOTE"] * 2):
            if jeu.lire("wCoffreVisible") == 1:
                break
            jeu.pb.tick(1)
        jeu.pb.tick(2)
        jeu.photo(f"T45-rarete-{nom_rarete}")
        jeu.fin()


# ------------------------------------------------------------------ les trois sortes de coffre (T46 les branchera)
def test_coffre_les_trois_sortes_ont_leurs_couleurs(v):
    palettes = octets_cartouche("CoffrePalettesSorte", 8 * COF["COFFRE_SORTES"])
    numero, _, _ = objet_de_rarete(collection.RARETES.index("courant"))
    for nom_sorte, sorte in (("bois", COF["COFFRE_BOIS"]), ("dore", COF["COFFRE_DORE"]), ("bleu", COF["COFFRE_BLEU"])):
        jeu = demarrer()
        lancer(jeu, numero, sorte=sorte)
        attendre_phase(jeu, COF["COF_ATTENDRE"])
        debut = jeu.adresse("wPalDecor") + 8 * COF["COF_PAL_COFFRE"]
        v.verifier(f"coffre {nom_sorte} : ses couleurs sont celles de sa sorte",
                   [jeu.pb.memory[debut + i] for i in range(8)], palettes[8 * sorte:8 * sorte + 8])
        jeu.photo(f"T45-sorte-{nom_sorte}")
        jeu.fin()


# ------------------------------------------------------------------ l'option « eclairs »
def eclat_vu(jeu, numero, eclairs):
    """Joue jusqu'a l'objet et dit si la palette du coffre est passee par l'eclat de lumiere."""
    eclat = octets_cartouche("CoffrePaletteEclat", 8)
    debut = jeu.adresse("wPalDecor") + 8 * COF["COF_PAL_COFFRE"]
    lancer(jeu, numero, eclairs=eclairs)
    attendre_phase(jeu, COF["COF_ATTENDRE"])
    taper_a(jeu)
    vu = False
    for _ in range(SCENE_MAX):
        if [jeu.pb.memory[debut + i] for i in range(8)] == eclat:
            vu = True
        if jeu.lire("hEtat") == ETAT_COFFRE and jeu.lire("wCoffrePhase") == COF["COF_FIN"]:
            return vu
        jeu.pb.tick(1)
    raise AssertionError("la scene n'arrive pas au bout")


def test_coffre_l_option_eclairs_enleve_l_eclat(v):
    numero, _, _ = objet_de_rarete(collection.RARETES.index("tresor"))
    jeu = demarrer()
    v.verifier("eclairs : oui (le reglage par defaut) : le coffre passe par l'eclat de lumiere",
               eclat_vu(jeu, numero, 1), True)
    jeu.fin()
    jeu = demarrer()
    v.verifier("eclairs : non : plus d'eclat, seule l'image du couvercle change",
               eclat_vu(jeu, numero, 0), False)
    v.verifier("eclairs : non : le coffre s'ouvre quand meme", jeu.lire("wCoffreEtat"), COF["COF_ETAT_OUVERT"])
    jeu.fin()


# ------------------------------------------------------------------ la pioche vide : un jeton
def test_coffre_sans_objet_donne_un_jeton(v):
    jeu = demarrer()
    images = jouer_la_scene(jeu, COF["COFFRE_JETON"])
    v.verifier("un coffre sans objet se joue en entier et rend la main", jeu.lire("hEtat"), ETAT_EXPLORATION)
    v.verifier("il dure lui aussi moins de 10 secondes", images < SCENE_MAX, True)
    jeu.fin()
