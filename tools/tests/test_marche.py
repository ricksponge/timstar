"""Test de marche : deplacements et collisions sur l'ecran de la brigade."""
from outils import Jeu, Verificateur


def test_marche(v):
    jeu = Jeu()
    jeu.attendre(180)
    jeu.photo("marche_1_depart")
    v.verifier("position de depart", jeu.position(), (72, 78))

    jeu.tenir("up", 60)
    v.verifier("bloque par la porte de la brigade", jeu.position(), (72, 64))
    jeu.photo("marche_2_devant_porte")

    jeu.tenir("down", 10)
    v.verifier("descend de 10 pixels", jeu.position(), (72, 74))

    jeu.tenir("left", 200)
    v.verifier("bloque par l'habitant", jeu.position(), (36, 74))
    jeu.photo("marche_3_contre_habitant")

    jeu.tenir("down", 200)
    v.verifier("bloque par le bas de l'ecran", jeu.position()[1], 128)
    jeu.tenir("right", 300)
    v.verifier("bloque par le buisson", jeu.position(), (124, 128))
    jeu.photo("marche_4_contre_buisson")

    jeu.tenir("up", 200)
    v.verifier("bloque sous la voiture", jeu.position(), (124, 120))
    jeu.photo("marche_5_sous_voiture")

    jeu.tenir("left", 60)
    jeu.tenir("up", 300)
    v.verifier("remonte jusqu'a la brigade", jeu.position(), (64, 64))
    jeu.tenir("left", 300)
    v.verifier("bord gauche de l'ecran", jeu.position(), (0, 64))
    jeu.tenir("up", 300)
    v.verifier("bloque sous l'arbre", jeu.position(), (0, 40))
    jeu.tenir("right", 300)
    v.verifier("bloque par le tronc", jeu.position(), (4, 40))
    jeu.tenir("down", 48)
    jeu.tenir("right", 400)
    v.verifier("bord droit de l'ecran", jeu.position(), (144, 88))
    jeu.tenir("up", 300)
    v.verifier("bord haut de l'ecran", jeu.position(), (144, 0))
    jeu.photo("marche_6_coin_haut_droit")
    jeu.tenir("left", 400)
    v.verifier("traverse tout le haut", jeu.position(), (0, 0))
    jeu.fin()
