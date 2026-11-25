"""T94 (#208) : la fin d'une mission de l'eleve ne note pas ; et les titres de l'eleve tiennent sur l'ecran de fin d'episode.

L'ecran lui-meme est joue aux vraies touches dans test_visite.py (fin de la mission 1) ; ici, les controles de donnees.
La limite de 16 est lue dans src/episode.asm (ECE_TITRE_FIN_MAX), jamais recopiee.
"""
import os
import re

from outils import RACINE, lire_constantes

SRC = os.path.join(RACINE, "src")
DONNEES = os.path.join(RACINE, "donnees")
FIN_MAX = lire_constantes(os.path.join(SRC, "episode.asm"), r"ECE_TITRE_FIN_MAX")["ECE_TITRE_FIN_MAX"]


def titres_des_missions():
    """nom de mission -> son titre (une seule ligne), lu dans donnees/missions/*.txt."""
    titres = {}
    dossier = os.path.join(DONNEES, "missions")
    for f in sorted(os.listdir(dossier)):
        if not f.endswith(".txt"):
            continue
        nom = None
        for ligne in open(os.path.join(dossier, f), encoding="utf-8"):
            m = re.match(r"\[(\w+)\]", ligne)
            if m:
                nom = m.group(1)
            m = re.match(r"titre (.+?)\s*$", ligne)
            if m and nom:
                titres[nom] = m.group(1)
    return titres


def missions_des_heros_sans_note():
    """Les missions des episodes de l'eleve et de Rouxy (leur ecran de fin d'episode porte une coche, pas une note)."""
    sortie = []
    heros = None
    for ligne in open(os.path.join(DONNEES, "episodes", "aventures.txt"), encoding="utf-8"):
        if ligne.startswith("["):
            heros = None
        m = re.match(r"heros (\w+)", ligne)
        if m:
            heros = m.group(1)
        m = re.match(r"missions (.+)", ligne)
        if m and heros in ("eleve", "rouxy"):
            sortie += [x.strip() for x in m.group(1).split(",")]
    return sortie


def test_les_titres_de_l_eleve_tiennent_sur_l_ecran_de_fin_d_episode(v):
    titres = titres_des_missions()
    noms = missions_des_heros_sans_note()
    v.verifier("la limite lue dans le jeu est celle de la coche + le titre (16)", FIN_MAX, 16)
    v.verifier("il y a des missions d'eleve a verifier", len(noms) >= 2, True)
    trop_longs = [(n, titres[n]) for n in noms if n in titres and len(titres[n].replace(" | ", "")) > FIN_MAX]
    v.verifier(f"aucun titre d'eleve ou de Rouxy de plus de {FIN_MAX} caracteres", trop_longs, [])
