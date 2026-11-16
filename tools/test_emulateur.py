#!/usr/bin/env python3
"""Lance la cartouche dans l'emulateur PyBoy et verifie le comportement."""
import sys
from pyboy import PyBoy

rom, out = sys.argv[1], sys.argv[2]
pb = PyBoy(rom, window="null", cgb=True)
X, Y = 0xFF81, 0xFF82


def pos():
    return pb.memory[X], pb.memory[Y]


def tenir(touche, images):
    pb.button_press(touche)
    pb.tick(images)
    pb.button_release(touche)
    pb.tick(2)


def photo(nom):
    pb.screen.image.convert("RGB").resize((480, 432), 0).save(f"{out}/{nom}.png")


ok = True


def verifier(nom, obtenu, attendu):
    global ok
    bon = obtenu == attendu
    ok &= bon
    print(f"{'OK ' if bon else 'ECHEC'} {nom}: obtenu {obtenu}, attendu {attendu}")


pb.tick(180)
photo("1_depart")
verifier("position de depart", pos(), (72, 78))

tenir("up", 60)
verifier("bloque par la porte de la brigade", pos(), (72, 64))
photo("2_devant_porte")

tenir("down", 10)
verifier("descend de 10 pixels", pos(), (72, 74))

tenir("left", 200)
verifier("bloque par l'habitant", pos(), (36, 74))
photo("3_contre_habitant")

tenir("down", 200)
verifier("bloque par le bas de l'ecran", pos()[1], 128)
tenir("right", 300)
verifier("bloque par le buisson", pos(), (124, 128))
photo("4_contre_buisson")

tenir("up", 200)
verifier("bloque sous la voiture", pos(), (124, 120))
photo("5_sous_voiture")

tenir("left", 60)
tenir("up", 300)
x, y = pos()
verifier("remonte jusqu'a la brigade", (x, y), (64, 64))
tenir("left", 300)
verifier("bord gauche de l'ecran", pos(), (0, 64))
tenir("up", 300)
verifier("bloque sous l'arbre", pos(), (0, 40))
tenir("right", 300)
verifier("bloque par le tronc", pos(), (4, 40))
tenir("down", 48)
tenir("right", 400)
verifier("bord droit de l'ecran", pos(), (144, 88))
tenir("up", 300)
verifier("bord haut de l'ecran", pos(), (144, 0))
photo("6_coin_haut_droit")
tenir("left", 400)
verifier("traverse tout le haut", pos(), (0, 0))
pb.stop(save=False)
print("TOUT EST BON" if ok else "IL Y A DES ECHECS")
sys.exit(0 if ok else 1)
