"""Defauts connus corriges a la main (docs/reprise.md, section 5). Chaque test joue le defaut a pied, aux vraies touches.

  1. Karim (MOU-08) : A devant le guichet, la ou on se met naturellement (sous le comptoir, face au mur), ne disait rien.
     MESURE : Karim est derriere le comptoir (cases 4 a 10, lignes 6 et 7, solides). Le point sonde par A est a 6 pixels devant les pieds ;
     de la case sous le comptoir il tombe dans le comptoir, jamais dans Karim. Seuls les cotes de Karim (a gauche et a droite) marchaient.
     CORRECTION : un declencheur mode=a sur le comptoir, dont le script est l'aiguillage de Karim (donnees/ecrans/mou-08.txt).
"""
import os

import test_college as tc
import test_doudou as dd
import test_paquet_a as pa
import test_visite as tv

BAS, HAUT, GAUCHE, DROITE = tv.BAS, tv.HAUT, tv.GAUCHE, tv.DROITE
ETAT_SCRIPT = tv.ETAT_SCRIPT
EXPLORATION = tv.ETAT_EXPLORATION

# Sous le comptoir, juste contre le mur, au milieu de Karim : x = 48 (pieds sur les colonnes 6 et 7), y = 56 (pieds sur la ligne 8).
SOUS_LE_COMPTOIR = (48, 56)


def test_karim_repond_devant_le_guichet(v):
    jeu = pa.debut("MOU_08", 9, 12)
    v.verifier("on peut se tenir sous le comptoir", dd.libre(dd.collision(jeu), *SOUS_LE_COMPTOIR), True)
    j = tv.lire_a(jeu, SOUS_LE_COMPTOIR, HAUT)
    voulu = tv.boites("college_karim_hall")
    v.verifier("A devant le guichet : Karim dit le texte du hall, comme de cote", j.boites[:len(voulu)], voulu)
    v.verifier("on retrouve l'exploration", jeu.lire("hEtat"), EXPLORATION)


def test_karim_repond_toujours_de_cote(v):
    """Le contournement d'avant n'est pas casse : par la droite, Karim parle comme avant."""
    jeu = pa.debut("MOU_08", 9, 12)
    j = tv.parler_a(jeu, tv.KARIM)
    voulu = tv.boites("college_karim_hall")
    v.verifier("de cote : le texte du hall", j.boites[:len(voulu)], voulu)
