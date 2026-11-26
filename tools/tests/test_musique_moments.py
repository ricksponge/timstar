"""INTRO-MUSIQUE : la musique n'a lieu qu'a trois moments (le titre, l'intro, la fin) ; partout ailleurs, SILENCE (les bruitages seuls).

Ce qu'on mesure, avec le son emule (Jeu(son=True)) : les 4 bits bas de rNR52 disent quelles voies sonnent vraiment ; hMusPhase et wMusMorceau
(par leur nom dans le .sym) disent quel morceau le moteur a en main. Aucun numero du jeu n'est recopie. Les attentes sont des attentes d'etat
avec une limite calculee sur la duree du morceau (lue dans le fichier fabrique), jamais un nombre d'images au jugé.

  - le titre joue MUS_TITRE et il BOUCLE ; la sortie du titre l'arrete ;
  - l'intro joue MUS_INTRO, une fois (elle se tait d'elle-meme a la fin du morceau) ; B / Start / le dernier A l'arretent tout de suite ;
  - une partie gardee : aucune musique du titre a la chambre (apres le titre) ;
  - l'ecran du tresor joue MUS_FIN, une fois ; le quitter l'arrete ;
  - le moteur sait finir un morceau (fin de flux sans boucle) ; les morceaux sont en do majeur, doux, de bonne duree.
"""
import os
import re

from outils import Jeu, RACINE, lire_constantes, lire_symboles, intro_attend, jusqu_a_l_exploration
from test_carnet_personnages import appeler
from test_titre import jusqu_a_l_ecran_titre
import test_depart as td
import test_tresor as tt
import test_intro as ti

SRC = os.path.join(RACINE, "src")
BUILD = os.path.join(RACINE, "build", "donnees")
MUS = lire_constantes(os.path.join(SRC, "musique.asm"), r"MUS_[A-Z_]+|MUSC_TAILLE")
MUS.update(lire_constantes(os.path.join(BUILD, "musique_numeros.inc"), r"MUS_[A-Z_]+"))
SON = lire_constantes(os.path.join(SRC, "son.inc"), r"NR52_VOIE[0-9]")
P6 = lire_constantes(os.path.join(SRC, "carnet", "page6.asm"), r"P6_TRESOR")
NR52 = lire_constantes(os.path.join(SRC, "materiel.inc"), r"rNR52")["rNR52"]
ETAT = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
TOUTES = SON["NR52_VOIE1"] | SON["NR52_VOIE2"] | SON["NR52_VOIE3"] | SON["NR52_VOIE4"]
MUSIQUE = SON["NR52_VOIE1"] | SON["NR52_VOIE3"]             # les voies que la musique est seule a utiliser
_NUMEROS = lire_constantes(os.path.join(BUILD, "musique_numeros.inc"), r"MUS_[A-Z_]+")
NOMS = {valeur: nom[4:].lower() for nom, valeur in _NUMEROS.items() if nom != "MUS_NB"}       # {numero: « titre »...}
MARGE = 60              # images de marge : une demande est prise a la fin de l'image, le son part a la suivante
FICHIERS = os.path.join(RACINE, "donnees", "musiques")


class _Echec:
    def verifier(self, nom, obtenu, attendu):
        assert obtenu == attendu, f"{nom} : obtenu {obtenu}, attendu {attendu}"


def voies(jeu):
    return jeu.pb.memory[NR52] & TOUTES


def morceau_en_cours(jeu):
    """Le nom du morceau que le moteur a en main (« titre », « intro », « fin », « essai »), ou None si la musique est arretee."""
    phase = jeu.lire("hMusPhase")
    if phase == MUS["MUS_PHASE_ARRET"]:
        return None
    if phase == MUS["MUS_PHASE_DEMANDE"]:
        return NOMS.get(jeu.lire("wMusDemande"))        # demande pas encore prise (MUS_ARRET : None)
    base = jeu.adresse("wMusMorceau")
    ptr = jeu.pb.memory[base] | (jeu.pb.memory[base + 1] << 8)
    for nom in NOMS.values():
        if lire_symboles()["Morceau_" + nom][1] == ptr:
            return nom
    return "inconnu"


def voies_finies(jeu):
    """Vrai quand les 4 flux du moteur sont finis (pointeur de flux a zero) : le morceau s'est tu de lui-meme."""
    base = jeu.adresse("wMusCanal")
    taille = MUS["MUSC_TAILLE"]
    return all(jeu.pb.memory[base + v * taille] == 0 and jeu.pb.memory[base + v * taille + 1] == 0 for v in range(MUS["MUS_NB_VOIES"]))


def attendre(jeu, condition, limite):
    for n in range(limite):
        if condition():
            return n
        jeu.attendre(1)
    return None


def duree_en_images(nom):
    """La duree d'un morceau, d'apres le commentaire du fichier fabrique : « Morceau_xxx:    ; N pas[, sans boucle] »."""
    m = re.search(r"Morceau_%s:\s*; (\d+) pas" % nom, open(os.path.join(BUILD, "musique_donnees.inc"), encoding="utf-8").read())
    return int(m.group(1)) * MUS["MUS_TEMPO"]


# ---------- les morceaux eux-memes ----------

def notes_du_fichier(nom):
    """{voie: [notes ecrites]} d'un fichier de donnees/musiques (sans les silences)."""
    notes = {}
    for l in open(os.path.join(FICHIERS, nom + ".txt"), encoding="utf-8"):
        m = re.match(r"([134]):(.*)", l.strip())
        if m:
            notes[int(m.group(1))] = [mot.rsplit(":", 1)[0] for mot in m.group(2).split() if not mot.startswith("-:")]
    return notes


def test_les_trois_morceaux_existent_et_sont_en_do_majeur_et_doux(v):
    for nom in ("titre", "intro", "fin"):
        v.verifier(f"MUS_{nom.upper()} existe", f"MUS_{nom.upper()}" in MUS, True)
        notes = notes_du_fichier(nom)
        v.verifier(f"{nom} : voies 1 (melodie) et 3 (basse), la voie 2 reste aux bruitages", (1 in notes, 3 in notes, 2 in notes), (True, True, False))
        for voie in (1, 3):
            hors_gamme = [n for n in notes[voie] if not re.fullmatch(r"(do|re|mi|fa|sol|la|si)[0-9]", n)]
            v.verifier(f"{nom}, voie {voie} : que des notes naturelles (do majeur, aucun diese)", hors_gamme, [])
        aigu = [n for n in notes[1] if int(n[-1]) > 6 or (int(n[-1]) == 6 and n[:-1] in ("fa", "sol", "la", "si"))]
        v.verifier(f"{nom} : la melodie ne depasse pas mi6 (pas strident)", aigu, [])
        v.verifier(f"{nom} : la melodie finit sur do ou sol (elle se pose)", notes[1][-1][:2] in ("do", "so"), True)


def test_les_durees_et_les_fins_de_flux(v):
    inc = open(os.path.join(BUILD, "musique_donnees.inc"), encoding="utf-8").read()
    secondes = {n: duree_en_images(n) / 60 for n in ("titre", "intro", "fin")}
    v.verifier("titre : une boucle de 10 a 25 secondes", 10 <= secondes["titre"] <= 25, True)
    v.verifier("intro : environ 15 secondes (de 12 a 18)", 12 <= secondes["intro"] <= 18, True)
    v.verifier("fin : environ 20 secondes (de 16 a 24)", 16 <= secondes["fin"] <= 24, True)
    for nom, fin in (("titre", MUS["MUS_BOUCLE"]), ("intro", MUS["MUS_FINI"]), ("fin", MUS["MUS_FINI"]), ("essai", MUS["MUS_BOUCLE"])):
        blocs = re.findall(r"Flux_%s_[1-4]:\n((?:    db .*\n)+)" % nom, inc)
        v.verifier(f"{nom} : des flux", len(blocs) >= 2, True)
        v.verifier(f"{nom} : chaque flux finit par " + ("$FF (boucle)" if fin == MUS["MUS_BOUCLE"] else "$FE (sans boucle)"),
                   {b.strip().split("\n")[-1].strip() for b in blocs}, {f"db ${fin:02X}"})


# ---------- le titre ----------

def test_le_titre_joue_son_theme_et_il_boucle_puis_la_sortie_l_arrete(v):
    j = Jeu(depart="titre", son=True)
    jusqu_a_l_ecran_titre(j, _Echec())
    attendre(j, lambda: morceau_en_cours(j) == "titre", MARGE)
    v.verifier("au titre : le morceau du titre est en main", morceau_en_cours(j), "titre")
    v.verifier("au titre : une voie de la musique sonne", attendre(j, lambda: voies(j) & MUSIQUE, MARGE) is not None, True)
    j.attendre(duree_en_images("titre") + MARGE)
    v.verifier("apres un tour entier (il boucle) : il joue encore", (morceau_en_cours(j), voies_finies(j)), ("titre", False))
    j.tenir("start", 3)
    ok = attendre(j, lambda: j.lire("hEtat") == ETAT["ETAT_CHOIX"], ti.LIMITE)
    v.verifier("Start : le titre se termine", ok is not None, True)
    j.fin()


# ---------- l'intro ----------

def test_l_intro_joue_son_theme_une_fois_et_se_tait_toute_seule(v):
    j = ti.vers_l_intro(son=True)
    v.verifier("le morceau de l'intro est en main", morceau_en_cours(j), "intro")
    v.verifier("une voie de la musique sonne", attendre(j, lambda: voies(j) & MUSIQUE, MARGE) is not None, True)
    v.verifier("l'intro n'a pas change d'ecran toute seule", j.lire("wInEcran"), 0)
    j.attendre(duree_en_images("intro") + MARGE)
    v.verifier("a la fin du morceau : plus aucune voie ne sonne (pas de boucle)", voies(j), 0)
    v.verifier("les quatre flux sont finis", voies_finies(j), True)
    v.verifier("l'intro attend toujours le joueur", (j.lire("hEtat"), j.lire("wChPhase")), (ETAT["ETAT_CHOIX"], ti.CH["CH_INTRO"]))
    j.fin()


def test_passer_l_intro_arrete_la_musique_tout_de_suite_et_l_exploration_est_silencieuse(v):
    j = ti.vers_l_intro(son=True)
    attendre(j, lambda: voies(j) & MUSIQUE, MARGE)
    v.verifier("avant B : la musique sonne", voies(j) & MUSIQUE != 0, True)
    j.tenir("b", 3)
    v.verifier("B : la musique est arretee (hMusPhase)", attendre(j, lambda: morceau_en_cours(j) is None, MARGE) is not None, True)
    v.verifier("B : plus aucune voie ne sonne", attendre(j, lambda: voies(j) == 0, MARGE) is not None, True)
    v.verifier("on arrive en exploration", jusqu_a_l_exploration(j, passer_l_intro=False) is not None, True)
    for _ in range(4):
        j.attendre(60)
        v.verifier("en exploration : silence (aucune voie, aucun morceau)", (voies(j), morceau_en_cours(j)), (0, None))
    j.fin()


def test_le_dernier_A_de_l_intro_arrete_aussi_la_musique(v):
    j = ti.vers_l_intro(son=True)
    for i in range(ti.IN["IN_NB_ECRANS"]):
        ti.attendre_ecran_pret(j, i, "intro")
        j.tenir("a", 3)
    v.verifier("on arrive en exploration", jusqu_a_l_exploration(j, passer_l_intro=False) is not None, True)
    v.verifier("silence", attendre(j, lambda: voies(j) == 0 and morceau_en_cours(j) is None, MARGE) is not None, True)
    j.attendre(120)
    v.verifier("et il le reste", (voies(j), morceau_en_cours(j)), (0, None))
    j.fin()


def test_une_partie_gardee_n_a_de_musique_qu_au_titre(v):
    j = ti.vers_l_intro()
    j.tenir("b", 3)
    jusqu_a_l_exploration(j, passer_l_intro=False)
    j.attendre(20)
    ram = j.eteindre()
    j2 = Jeu(depart="titre", ram=ram, son=True)
    jusqu_a_l_ecran_titre(j2, _Echec())
    attendre(j2, lambda: morceau_en_cours(j2) == "titre", MARGE)
    v.verifier("au titre d'une partie gardee : la musique du titre joue", morceau_en_cours(j2), "titre")
    j2.tenir("start", 3)
    v.verifier("on arrive en exploration sans intro", jusqu_a_l_exploration(j2, passer_l_intro=False) is not None, True)
    v.verifier("la musique est arretee des la sortie du titre", attendre(j2, lambda: morceau_en_cours(j2) is None, MARGE) is not None, True)
    v.verifier("plus aucune voie ne sonne", attendre(j2, lambda: voies(j2) == 0, MARGE) is not None, True)
    j2.attendre(120)
    v.verifier("silence en exploration", (voies(j2), morceau_en_cours(j2)), (0, None))
    j2.fin()


# ---------- la fin ----------

def ouvrir_le_tresor():
    j = Jeu(son=True)
    j.attendre(120)
    v_ = _Echec()
    v_.verifier("exploration, silence", (j.lire("hEtat"), morceau_en_cours(j)), (ETAT["ETAT_EXPLORATION"], None))
    tt.poser(j, "ELEVE_AVENTURE_FINIE")
    r = appeler(j, "LancerTresor", limite=200)
    v_.verifier("LancerTresor accepte", r["carry"], False)
    return j


def test_l_ecran_du_tresor_joue_le_theme_de_la_fin_une_fois(v):
    j = ouvrir_le_tresor()
    v.verifier("le morceau de la fin est en main", attendre(j, lambda: morceau_en_cours(j) == "fin", MARGE) is not None, True)
    v.verifier("une voie de la musique sonne", attendre(j, lambda: voies(j) & MUSIQUE, MARGE) is not None, True)
    j.attendre(duree_en_images("fin") + MARGE)
    v.verifier("a la fin du morceau : plus rien ne sonne (pas de boucle)", (voies(j), voies_finies(j)), (0, True))
    v.verifier("l'ecran du tresor est toujours la", (j.lire("hEtat"), j.lire("wP6Mode")), (ETAT["ETAT_CARNET"], P6["P6_TRESOR"]))
    j.fin()


def test_quitter_le_tresor_arrete_la_musique(v):
    j = ouvrir_le_tresor()
    attendre(j, lambda: voies(j) & MUSIQUE, MARGE)
    v.verifier("avant de quitter : la musique sonne", voies(j) & MUSIQUE != 0, True)
    j.attendre(tt.GARDE_PAGE + 3)                       # T104 : la page de la fin se lit d'abord (B est ignore FIN_GARDE_PAGE images)
    tt.toucher(j, "B")                                  # B a la premiere boite : on sort
    v.verifier("on est revenu a l'exploration", attendre(j, lambda: j.lire("hEtat") == ETAT["ETAT_EXPLORATION"], 120) is not None, True)
    v.verifier("la musique est arretee", attendre(j, lambda: morceau_en_cours(j) is None, MARGE) is not None, True)
    v.verifier("plus aucune voie de musique ne sonne (le bruitage de l'etoile, voie 2, peut finir son arpege : il dure 1,8 s)",
               attendre(j, lambda: voies(j) & ~SON["NR52_VOIE2"] == 0, MARGE) is not None, True)
    v.verifier("et le bruitage finit lui aussi", attendre(j, lambda: voies(j) == 0, 200) is not None, True)
    j.fin()


# ---------- le moteur joue exactement ce qui est ecrit, et s'arrete a la fin d'un morceau sans boucle ----------

def test_le_moteur_joue_les_notes_du_fichier_et_s_arrete_ou_reboucle(v):
    import sys
    sys.path.insert(0, os.path.join(RACINE, "tools"))
    import musiques
    from test_musique import poser_crochet, lancer, attendre_phase
    for nom in ("intro", "fin", "titre"):
        m = musiques.lire_morceau(os.path.join(FICHIERS, nom + ".txt"))
        v.verifier(f"{nom} : le fichier dit « sans boucle » pour l'intro et la fin seulement", m["boucle"], nom == "titre")
        j = Jeu()
        j.attendre(120)
        releve = poser_crochet(j)
        lancer(j, _NUMEROS["MUS_" + nom.upper()])
        attendre_phase(j, MARGE)
        images = duree_en_images(nom)
        j.attendre(2 * images + MARGE if m["boucle"] else images + 4 * MARGE)
        for voie, evts in sorted(m["flux"].items()):
            vu = [note for (_, vv, note) in releve if vv == voie]
            voulu = [n for n, _ in evts]
            if m["boucle"]:
                v.verifier(f"{nom}, voie {voie} : les notes ecrites sont celles du fichier (et le second tour est le meme : la boucle recommence au debut)",
                           (vu[:len(voulu)], vu[len(voulu):2 * len(voulu)]), (voulu, voulu))
            else:
                v.verifier(f"{nom}, voie {voie} : les notes ecrites sont celles du fichier, puis UN silence final, puis rien", vu, voulu + [0])
        if not m["boucle"]:
            avant = len(releve)
            j.attendre(images)
            v.verifier(f"{nom} : un tour de plus, plus aucune ecriture (pas de boucle)", len(releve), avant)
        j.fin()
