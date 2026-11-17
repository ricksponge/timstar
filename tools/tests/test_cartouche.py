"""Test de la cartouche : en-tete MBC5 et appel vers la banque 1."""
from outils import Jeu, ROM


def test_entete(v):
    with open(ROM, "rb") as f:
        rom = f.read()
    v.verifier("titre", rom[0x134:0x13F].rstrip(b"\0"), b"BRIGADE")
    v.verifier("couleur seulement ($C0)", rom[0x143], 0xC0)
    v.verifier("type de cartouche ($1B : MBC5+memoire+pile)", rom[0x147], 0x1B)
    v.verifier("taille ROM ($04 = 512 Ko)", rom[0x148], 0x04)
    v.verifier("taille memoire ($02 = 8 Ko)", rom[0x149], 0x02)
    v.verifier("taille reelle du fichier", len(rom), 512 * 1024)
    controle = 0
    for octet in rom[0x134:0x14D]:
        controle = (controle - octet - 1) & 0xFF
    v.verifier("controle d'en-tete", rom[0x14D], controle)


def test_appel_banque_1(v):
    jeu = Jeu()
    jeu.attendre(180)
    v.verifier("la routine de la banque 1 a ecrit sa valeur", jeu.lire("hDemo"), 0xA5)
    v.verifier("la banque d'origine est revenue", jeu.lire("hBanque"), 1)
    v.verifier("la routine est bien rangee en banque 1", jeu.symboles["DemoBanque1"][0], 1)
    v.verifier("le jeu tourne apres l'appel (position de depart)", jeu.position(), (72, 78))
    jeu.fin()
