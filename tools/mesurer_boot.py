"""Mesure : que montre l'ecran avant que le titre soit complet ? (demarrage a froid, sans touche)
Usage : python3 -I tools/mesurer_boot.py   (apres make)
Une image est « blanche » si tous ses pixels sont blancs ; « titre » = phase TI_ATTENTE atteinte.
On compte les images non unies montrees PENDANT que le jeu a la main (hEtat = ETAT_TITRE, ecran allume) avant que le
titre soit dessine (phase avant TI_ATTENTE). Les images du logo de la console (avant le jeu) ne comptent pas."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests"))
from outils import Jeu, RACINE, lire_constantes
etats = lire_constantes(os.path.join(RACINE, "src", "materiel.inc"), r"ETAT_[A-Z_]+")
ti = lire_constantes(os.path.join(RACINE, "src", "titre.asm"), r"TI_[A-Z_0-9]+")
jeu = Jeu(depart="titre")
phase = jeu.adresse("wTitrePhase")
visibles = []
for n in range(1, 301):
    jeu.pb.tick(1, True)
    jeu_a_la_main = jeu.lire("hEtat") == etats["ETAT_TITRE"] and jeu.pb.memory[0xFF40] & 0x80
    couleurs = set(jeu.pb.screen.image.convert("RGB").getdata()) if jeu_a_la_main else {0}
    if jeu.pb.memory[phase] == ti["TI_ATTENTE"] and jeu.lire("hEtat") == etats["ETAT_TITRE"]:
        print("titre pret a l'image", n); break
    if len(couleurs) > 1:
        visibles.append(n)
print("images dessinees avant le titre :", len(visibles), visibles[:1], visibles[-1:])
sys.exit(1 if visibles else 0)
jeu.fin()
