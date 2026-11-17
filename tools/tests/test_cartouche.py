"""Test de la cartouche : en-tete MBC5 et appel vers la banque 1."""
from outils import Jeu, ROM


# T26 : le titre du jeu, dans l'en-tete de la cartouche. Avec le drapeau « couleur seulement » ($0143 = $C0), le titre
# a droit a 15 octets ($0134 a $0142) ; rgbfix coupe au-dela. TIMSTAR en prend 7, le reste est a zero.
TITRE = b"TIMSTAR"
TITRE_LONGUEUR_MAX = 15


def test_entete(v):
    with open(ROM, "rb") as f:
        rom = f.read()
    v.verifier("titre (15 octets, completes par des zeros)", rom[0x134:0x143], TITRE.ljust(TITRE_LONGUEUR_MAX, b"\0"))
    v.verifier("le titre tient dans l'en-tete", len(TITRE) <= TITRE_LONGUEUR_MAX, True)
    v.verifier("couleur seulement ($C0)", rom[0x143], 0xC0)
    v.verifier("type de cartouche ($1B : MBC5+memoire+pile)", rom[0x147], 0x1B)
    v.verifier("taille ROM ($05 = 1 Mo)", rom[0x148], 0x05)
    v.verifier("taille memoire ($02 = 8 Ko)", rom[0x149], 0x02)
    v.verifier("taille reelle du fichier", len(rom), 1024 * 1024)
    controle = 0
    for octet in rom[0x134:0x14D]:
        controle = (controle - octet - 1) & 0xFF
    v.verifier("controle d'en-tete", rom[0x14D], controle)
    somme = (sum(rom) - rom[0x14E] - rom[0x14F]) & 0xFFFF
    v.verifier("somme de controle de la cartouche ($014E-$014F, poids fort d'abord)", (rom[0x14E] << 8) | rom[0x14F], somme)


def test_la_fin_de_cartouche_est_en_banque_63(v):
    """La banque 31 (bourrage de l'ancienne cartouche de 512 Ko) est vide ; le dernier octet du fichier est le bourrage."""
    with open(ROM, "rb") as f:
        rom = f.read()
    v.verifier("banque 31 : vide (que des $FF ou $00, rien de nouveau a cet endroit)",
               set(rom[31 * 0x4000:32 * 0x4000]) <= {0x00, 0xFF}, True)
    v.verifier("dernier octet de la banque 63", rom[-1], 0xFF)


def test_appel_banque_1(v):
    jeu = Jeu()
    jeu.attendre(180)
    v.verifier("la routine de la banque 1 a ecrit sa valeur", jeu.lire("hDemo"), 0xA5)
    v.verifier("la banque d'origine est revenue", jeu.lire("hBanque"), 1)
    v.verifier("la routine est bien rangee en banque 1", jeu.symboles["DemoBanque1"][0], 1)
    v.verifier("le jeu tourne apres l'appel (position de depart)", jeu.position(), (72, 78))
    jeu.fin()
