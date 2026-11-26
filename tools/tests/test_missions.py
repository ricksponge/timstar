"""T19 : les missions (etapes, notes, points, appreciation) et l'ecran de fin de mission.

1. L'outil (sans emulateur) : le format de donnees/missions/*.txt, les seuils, tous ses refus, les vraies donnees,
   et la table fabriquee retrouvee dans la cartouche.
2. Les commandes de script `mission`, `etape`, `note`, `fin_mission` (PyBoy, scripts ecrits a la main dans la banque 9).
3. Les trois niveaux d'appreciation selon les points, l'ecran de fin (texte, etoiles, palettes, touches, fermeture),
   une mission recommencee qui repart de zero.
4. La vraie mission d'essai « Le panneau tombe » jouee en entier, trois fois (trois niveaux), dans le bourg.
"""
import os
import re
import shutil
import sys
import tempfile

from outils import RACINE, Jeu, lire_constantes, lire_symboles, taper_si_coffre, texte_source

sys.path.insert(0, os.path.join(RACINE, "tools"))
import missions  # noqa: E402
from dessins import ErreurDessin  # noqa: E402
import test_scripts as ts  # noqa: E402
import test_choix as tc  # noqa: E402
from test_textes import CODE_VERS_CAR, DONNEES, POLICE, demarrer  # noqa: E402

CAPTURES = os.path.join(RACINE, "docs", "captures")
SRC = os.path.join(RACINE, "src")
# Les numeros viennent des sources, jamais ecrits ici : etats dans src/materiel.inc, commandes dans src/script.inc,
# phases de l'ecran de fin dans src/fin_mission.asm.
_ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
ETAT_EXPLORATION, ETAT_SCRIPT, ETAT_FIN_MISSION = (_ETATS[n] for n in ("ETAT_EXPLORATION", "ETAT_SCRIPT", "ETAT_FIN_MISSION"))
_FM = lire_constantes(os.path.join(SRC, "fin_mission.asm"), r"FM_[A-Z]+")
FM_SORTIE, FM_CHARGE, FM_ENTREE, FM_ETOILES, FM_TEXTE, FM_ATTENTE, FM_FERME = (
    _FM["FM_" + n] for n in ("SORTIE", "CHARGE", "ENTREE", "ETOILES", "TEXTE", "ATTENTE", "FERME"))
FM_RECHARGE, FM_REENTREE = _FM["FM_RECHARGE"], _FM["FM_REENTREE"]
_SC = lire_constantes(os.path.join(SRC, "script.inc"), r"SC_[A-Z]+")
SC_FIN, SC_POINTS = _SC["SC_FIN"], _SC["SC_POINTS"]
MISSIONS_MAX = lire_constantes(os.path.join(SRC, "script.inc"), r"MISSIONS_MAX")["MISSIONS_MAX"]
SC_MISSION, SC_ETAPE, SC_NOTE, SC_FINMISSION = (_SC[n] for n in ("SC_MISSION", "SC_ETAPE", "SC_NOTE", "SC_FINMISSION"))
AUCUNE, FINIE = 0xFF, 0xFF
RANGEE_ENTETE, RANGEE_TITRE, RANGEE_ETOILES, RANGEE_NIVEAU, RANGEE_NOM, RANGEE_BILAN, RANGEE_INVITE = 1, 3, 5, 8, 10, 11, 16
SYMBOLES = {c: "<" + n.upper() + ">" for n, c in POLICE.symboles.items()}


def numero_mission(nom):
    with open(os.path.join(RACINE, "build", "donnees", "missions.inc"), encoding="utf-8") as f:
        m = re.search(r"DEF M_%s EQU (\d+)" % nom.upper(), f.read())
    assert m, f"mission inconnue : {nom}"
    return int(m.group(1))


M = numero_mission("panneau_ecole")        # 24 : 4 points, seuils 2 et 3, 4 etapes, 2 notes


# ------------------------------------------------------------------ l'outil
def lire(contenu, nom="essai.txt", src=None):
    """Ecrit `contenu` dans un dossier temporaire et le fait lire par l'outil. Rend la liste des missions."""
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, nom), "w", encoding="utf-8") as f:
            f.write(contenu)
        return missions.charger_missions(DONNEES, dossier=tmp, police=POLICE, dossier_src=src)


def refus(v, nom, contenu, *morceaux, src=None):
    try:
        lire(contenu, src=src)
    except ErreurDessin as e:
        msg = str(e)
        bon = all(m in msg for m in morceaux)
        v.verifier(f"refus : {nom}", bon, True)
        if not bon:
            print(f"      message obtenu : {msg}")
        return
    v.verifier(f"refus : {nom}", "accepte a tort", "refuse")


BASE = """[m]
numero 3
titre Un titre
points 4
script Machin
etape 1 Premiere
bilan 1 un
bilan 2 deux
bilan 3 trois
"""


def sans(ligne_debut):
    return "".join(l + "\n" for l in BASE.splitlines() if not l.startswith(ligne_debut))


def test_outil_lit_une_mission(v):
    r = lire("; un commentaire\n" + BASE.replace("etape 1 Premiere\n", "etape 1 Premiere\netape 2 Seconde\nnote 1 Une note\n")
             + "\n[autre]\nnumero 0\ntitre L'autre\npoints 6\nseuils 3 5\nscript Truc\netape 1 Un\n"
               "bilan 1 a | b | c\nbilan 2 d\nbilan 3 e\n")
    v.verifier("deux missions, rangees par numero", [m.nom for m in r], ["autre", "m"])
    m = r[1]
    v.verifier("titre, points, script", (m.titre, m.points, m.script), ("Un titre", 4, "Machin"))
    v.verifier("etapes et notes", ({k: t for k, (t, _) in m.etapes.items()}, {k: t for k, (t, _) in m.notes.items()}),
               ({1: "Premiere", 2: "Seconde"}, {1: "Une note"}))
    v.verifier("seuils par defaut pour 4 points", m.seuils, (2, 3))
    a = r[0]
    v.verifier("seuils ecrits (3 et 5 sur 6 points)", a.seuils, (3, 5))
    v.verifier("bilan a trois lignes", [t for t, _ in a.bilans[1]], ["a", "b", "c"])
    v.verifier("le texte est code avec la police", m.titre_octets, POLICE.encoder("Un titre"))
    v.verifier("constante", m.constante, "M_M")


def test_outil_seuils_par_defaut_suivent_le_game_design(v):
    """Doc 02, 3.5 : niveau 3 = tous les points ou tous sauf un ; niveau 2 = au moins la moitie ; sinon niveau 1."""
    for n in range(4, 9):
        s2, s3 = missions.seuils_par_defaut(n)
        for p in range(0, n + 1):
            attendu = 3 if p >= n - 1 else (2 if 2 * p >= n else 1)
            if missions.niveau(p, s2, s3) != attendu:
                v.verifier(f"{n} points, {p} gagnes", missions.niveau(p, s2, s3), attendu)
        v.verifier(f"{n} points : seuils par defaut", (s2, s3), ((n + 1) // 2, n - 1))
    v.verifier("niveau(p, 2, 3) pour p = 0..5", [missions.niveau(p, 2, 3) for p in range(6)], [1, 1, 2, 3, 3, 3])


def test_outil_refuse_une_mission_mal_formee(v):
    refus(v, "titre de 17 caracteres (T98 : 16 au plus, la limite du carnet)", BASE.replace("Un titre", "a" * 17), "titre", "17 caractères", "maximum est 16")
    refus(v, "etape de 19 caracteres", BASE.replace("Premiere", "b" * 19), "étape", "19 caractères")
    refus(v, "note de 19 caracteres", BASE + "note 1 " + "c" * 19 + "\n", "note", "19 caractères")
    refus(v, "ligne de bilan de 19 caracteres", BASE.replace("bilan 2 deux", "bilan 2 " + "d" * 19), "bilan 2", "19 caractères")
    refus(v, "4 lignes de bilan", BASE.replace("bilan 2 deux", "bilan 2 a | b | c | d"), "4 lignes", "maximum est 3")
    refus(v, "3 points", BASE.replace("points 4", "points 3"), "points", "4 à 8")
    refus(v, "9 points", BASE.replace("points 4", "points 9"), "points", "4 à 8")
    refus(v, "points pas un nombre", BASE.replace("points 4", "points beaucoup"), "points")
    refus(v, "seuil 0", BASE + "seuils 0 3\n", "seuils 0 et 3")
    refus(v, "seuil 3 au dessus des points", BASE + "seuils 2 5\n", "seuils 2 et 5", "4 points")
    refus(v, "seuil 2 au dessus du seuil 3", BASE + "seuils 4 3\n", "seuils 4 et 3")
    refus(v, "seuils mal ecrits", BASE + "seuils 2\n", "deux nombres")
    refus(v, f"numero {MISSIONS_MAX}", BASE.replace("numero 3", f"numero {MISSIONS_MAX}"), "numéro", f"0 à {MISSIONS_MAX - 1}")
    refus(v, "numero absent", sans("numero"), "il manque la ligne « numero »")
    refus(v, "titre absent", sans("titre"), "il manque la ligne « titre »")
    refus(v, "points absents", sans("points"), "il manque la ligne « points »")
    refus(v, "script absent", sans("script"), "il manque la ligne « script »")
    refus(v, "aucune etape", sans("etape"), "au moins une ligne « etape 1")
    refus(v, "etape qui manque (1 puis 3)", BASE + "etape 3 Troisieme\n", "l'étape 2 manque")
    refus(v, "etape en double", BASE + "etape 1 Encore\n", "etape 1", "deux fois")
    refus(v, "9e etape", BASE + "".join(f"etape {k} X\n" for k in range(2, 10)), "etape 9", "1 à 8")
    refus(v, "5e note", BASE + "".join(f"note {k} X\n" for k in range(1, 6)), "note 5", "1 à 4")
    refus(v, "note 2 sans note 1", BASE + "note 2 X\n", "la note 1 manque")
    refus(v, "bilan 3 absent", sans("bilan 3"), "il manque la ligne « bilan 3")
    refus(v, "bilan de niveau 4", BASE + "bilan 4 x\n", "bilan <niveau 1, 2 ou 3>")
    refus(v, "bilan en double", BASE + "bilan 1 encore\n", "bilan 1", "deux fois")
    refus(v, "ligne en double (titre)", BASE + "titre Autre\n", "« titre »", "deux fois")
    refus(v, "ligne inconnue", BASE + "couleur rouge\n", "ligne incomprise")
    refus(v, "texte avant le premier bloc", "titre Un titre\n" + BASE, "avant le premier")
    refus(v, "caractere absent de la police", BASE.replace("Un titre", "Un ☺"), "☺", "absent de la police")
    refus(v, "nom de mission invalide", BASE.replace("[m]", "[Ma Mission]"), "nom de mission")
    refus(v, "deux missions de meme nom", BASE + BASE.replace("numero 3", "numero 4"), "existe déjà")
    refus(v, "deux missions de meme numero", BASE + BASE.replace("[m]", "[n]"), "numéro 3", "déjà pris", "« m »")
    refus(v, "script qui n'existe pas", BASE, "Script_Machin", "n'existe dans aucun fichier", src=SRC)
    refus(v, "nom de script invalide", BASE.replace("script Machin", "script machin chose"), "script")


def test_les_vraies_missions_sont_valides(v):
    liste = missions.charger_missions(DONNEES, dossier_src=SRC)
    v.verifier("la mission d'essai est la", [m.nom for m in liste if m.numero == M], ["panneau_ecole"])
    for m in liste:
        textes = [m.titre] + [t for t, _ in m.etapes.values()] + [t for t, _ in m.notes.values()] \
            + [t for b in m.bilans.values() for t, _ in b]
        v.verifier(f"{m.nom} : tous les textes tiennent en 18 caracteres", max(len(t) for t in textes) <= 18, True)
        v.verifier(f"{m.nom} : de 4 a 8 points, seuils dans l'ordre", 4 <= m.points <= 8 and 1 <= m.seuils[0] <= m.seuils[1] <= m.points, True)
        v.verifier(f"{m.nom} : un bilan par niveau", sorted(m.bilans), [1, 2, 3])


def test_la_table_fabriquee_est_dans_la_cartouche(v):
    """TableMissions de la cartouche = ce que l'outil lit : 9 octets par mission, adresses du script et des textes."""
    sym = lire_symboles()
    m = [x for x in missions.charger_missions(DONNEES, dossier_src=SRC) if x.numero == M][0]
    with open(os.path.join(RACINE, "gendarme.gbc"), "rb") as f:
        rom = f.read()
    banque, adr = sym["TableMissions"]
    e = banque * 0x4000 + adr + 9 * M
    v.verifier("points, seuils, nombre d'etapes et de notes", list(rom[e:e + 5]),
               [m.points, m.seuils[0], m.seuils[1], len(m.etapes), len(m.notes)])
    v.verifier("adresse du script", rom[e + 5] | rom[e + 6] << 8, sym["Script_PanneauNadia"][1])
    v.verifier("adresse des textes", rom[e + 7] | rom[e + 8] << 8, sym["Mission_panneau_ecole"][1])
    v.verifier("les textes sont en banque 1", sym["Mission_panneau_ecole"][0], 1)
    v.verifier("les cases vides de la table sont a zero", list(rom[banque * 0x4000 + adr:banque * 0x4000 + adr + 9]), [0] * 9)
    # le texte du titre dans la banque 1
    t = sym["Mission_panneau_ecole"]
    debut = t[0] * 0x4000 + (t[1] - 0x4000)
    ptr = rom[debut] | rom[debut + 1] << 8
    titre = bytes(rom[t[0] * 0x4000 + (ptr - 0x4000):t[0] * 0x4000 + (ptr - 0x4000) + len(m.titre_octets) + 1])
    v.verifier("le titre : octets de la police puis 0", titre, m.titre_octets + b"\x00")


# ------------------------------------------------------------------ le moteur : outils d'essai
def octets(*items):
    out = []
    for i in items:
        out += i if isinstance(i, list) else [i]
    return out


def essai(*items):
    """Un jeu ou l'habitant de l'ecran d'essai a ce script ; A est tape : le script a demarre."""
    e = tc.essai_habitant(octets(*items))
    ts.appuyer_a(e.jeu)
    return e


def lire_tab(jeu, nom, i):
    return jeu.pb.memory[jeu.adresse(nom) + i]


def etat_mission(jeu):
    return {"en_cours": jeu.lire("wMissionEnCours"), "etape": jeu.lire("wMissionEtape"), "notes": jeu.lire("wMissionNotes"),
            "points": jeu.lire("wPointsMission")}


def attendre_ecran(jeu, phase, images_max=900):
    """Attend que l'etat soit la fin de mission, dans cette phase."""
    for _ in range(images_max):
        if jeu.lire("hEtat") == ETAT_FIN_MISSION and jeu.lire("wFmPhase") == phase:
            return True
        taper_si_coffre(jeu)    # T46 : le coffre de la mission d'avant s'ouvre ici
        jeu.pb.tick(1)
    return False


def attendre_exploration(jeu, images_max=900):
    for _ in range(images_max):
        if jeu.lire("hEtat") == ETAT_EXPLORATION:
            return True
        taper_si_coffre(jeu)    # T46 : le coffre de fin de mission s'ouvre avant le retour
        jeu.pb.tick(1)
    return False


def fermer_l_ecran(jeu):
    """A l'ecran de fin, tout est apparu : attend la fin de la garde puis tape A."""
    assert attendre_ecran(jeu, FM_ATTENTE), "l'ecran de fin n'est jamais arrive a l'attente"
    jeu.attendre(30)
    jeu.tenir("a", 3)


def jouer_jusqu_a_la_fin(jeu):
    """Un script sans dialogue : va jusqu'a l'exploration, en fermant l'ecran de fin s'il y en a un."""
    for _ in range(3000):
        e = jeu.lire("hEtat")
        if e == ETAT_EXPLORATION:
            break
        if e == ETAT_FIN_MISSION and jeu.lire("wFmPhase") == FM_ATTENTE and jeu.lire("wFmGarde") == 0:
            jeu.tenir("a", 3)
        taper_si_coffre(jeu)
        jeu.pb.tick(1)
    jeu.attendre(5)


# ------------------------------------------------------------------ les commandes
def test_mission_commence_la_mission(v):
    e = essai(SC_POINTS, 5, SC_MISSION, M, SC_FIN)
    jeu = e.jeu
    jeu.attendre(20)
    v.verifier("au demarrage (avant) rien n'etait en cours : voir le test suivant ; ici la mission est en cours",
               etat_mission(jeu), {"en_cours": M, "etape": 1, "notes": 0, "points": 0})
    v.verifier("wMissionEtapes[M] = 1", lire_tab(jeu, "wMissionEtapes", M), 1)
    v.verifier("les points repartent de zero (5 gagnes avant)", jeu.lire("wPointsMission"), 0)
    v.verifier("le script est fini", jeu.lire("hEtat"), ETAT_EXPLORATION)
    e.fin()


def test_au_demarrage_aucune_mission(v):
    jeu = demarrer()
    v.verifier("aucune mission en cours, etape 0, pas de note", etat_mission(jeu), {"en_cours": AUCUNE, "etape": 0, "notes": 0, "points": 0})
    v.verifier("toutes les etapes et tous les niveaux sont a zero",
               [lire_tab(jeu, "wMissionEtapes", i) for i in range(MISSIONS_MAX)] + [lire_tab(jeu, "wMissionNiveaux", i) for i in range(MISSIONS_MAX)],
               [0] * (2 * MISSIONS_MAX))
    jeu.fin()


def test_mission_hors_limites_ne_change_rien(v):
    # 23 : un numero sans mission ; MISSIONS_MAX et 200 : hors de la table
    for n in (23, MISSIONS_MAX, 200):
        e = essai(SC_MISSION, n, SC_POINTS, 2, SC_FIN)
        e.jeu.attendre(20)
        v.verifier(f"mission {n} : rien en cours, le script continue", (e.jeu.lire("wMissionEnCours"), e.jeu.lire("wPointsMission"),
                   e.jeu.lire("hEtat")), (AUCUNE, 2, ETAT_EXPLORATION))
        e.fin()


def test_etape_suit_le_script(v):
    e = essai(SC_MISSION, M, SC_ETAPE, 3, SC_ETAPE, 9, SC_ETAPE, 0, SC_FIN)
    e.jeu.attendre(20)
    v.verifier("etape 3 puis 9 (trop grande) et 0 (n'existe pas) : on reste a 3", etat_mission(e.jeu)["etape"], 3)
    v.verifier("wMissionEtapes[M] suit", lire_tab(e.jeu, "wMissionEtapes", M), 3)
    e.fin()
    e = essai(SC_MISSION, M, SC_ETAPE, 2, SC_ETAPE, 4, SC_ETAPE, 1, SC_FIN)
    e.jeu.attendre(20)
    v.verifier("2, 4 (la derniere), puis on peut revenir a 1", etat_mission(e.jeu)["etape"], 1)
    e.fin()
    e = essai(SC_MISSION, M, SC_ETAPE, 4, SC_FIN)
    e.jeu.attendre(20)
    v.verifier("etape 4 : la derniere existe", etat_mission(e.jeu)["etape"], 4)
    e.fin()
    e = essai(SC_ETAPE, 2, SC_FIN)
    e.jeu.attendre(20)
    v.verifier("hors mission : etape ignoree", (e.jeu.lire("wMissionEtape"), e.jeu.lire("wMissionEnCours")), (0, AUCUNE))
    e.fin()


def test_note_ecrit_dans_le_carnet(v):
    e = essai(SC_MISSION, M, SC_NOTE, 2, SC_FIN)
    e.jeu.attendre(20)
    v.verifier("note 2 : bit 1", e.jeu.lire("wMissionNotes"), 0b10)
    e.fin()
    e = essai(SC_MISSION, M, SC_NOTE, 1, SC_NOTE, 2, SC_NOTE, 3, SC_NOTE, 0, SC_NOTE, 1, SC_FIN)
    e.jeu.attendre(20)
    v.verifier("notes 1 et 2 ; la 3 (la mission n'en a que 2), la 0 : ignorees ; la 1 deux fois : une seule", e.jeu.lire("wMissionNotes"), 0b11)
    e.fin()
    e = essai(SC_NOTE, 1, SC_FIN)
    e.jeu.attendre(20)
    v.verifier("hors mission : note ignoree", e.jeu.lire("wMissionNotes"), 0)
    e.fin()


def test_une_mission_recommencee_repart_de_zero(v):
    e = essai(SC_MISSION, M, SC_POINTS, 3, SC_ETAPE, 3, SC_NOTE, 1, SC_NOTE, 2,
              SC_MISSION, M, SC_FIN)
    e.jeu.attendre(20)
    v.verifier("etape 1, points 0, plus de note", etat_mission(e.jeu), {"en_cours": M, "etape": 1, "notes": 0, "points": 0})
    v.verifier("wMissionEtapes[M] = 1", lire_tab(e.jeu, "wMissionEtapes", M), 1)
    e.fin()


def test_les_trois_niveaux_selon_les_points(v):
    """Seuils 2 et 3 (4 points) : 0 ou 1 point = niveau 1 ; 2 = niveau 2 ; 3, 4 et plus = niveau 3."""
    attendu = {0: 1, 1: 1, 2: 2, 3: 3, 4: 3, 9: 3}
    for pts, niveau in attendu.items():
        e = essai(SC_MISSION, M, SC_POINTS, pts, SC_FINMISSION, SC_FIN)
        jeu = e.jeu
        assert attendre_ecran(jeu, FM_ETOILES), f"{pts} points : l'ecran de fin n'est pas venu"
        v.verifier(f"{pts} point(s) : niveau {niveau}", jeu.lire("wMissionNiveau"), niveau)
        v.verifier(f"{pts} point(s) : range pour la mission", lire_tab(jeu, "wMissionNiveaux", M), niveau)
        v.verifier(f"{pts} point(s) : la mission est finie, plus rien en cours",
                   (lire_tab(jeu, "wMissionEtapes", M), jeu.lire("wMissionEnCours"), jeu.lire("wMissionEtape")), (FINIE, AUCUNE, 0))
        e.fin()


def test_fin_mission_hors_mission_ne_fait_rien(v):
    e = essai(SC_FINMISSION, SC_POINTS, 7, SC_FIN)
    jeu = e.jeu
    jeu.attendre(60)
    v.verifier("pas d'ecran de fin, le script continue jusqu'au bout", (jeu.lire("hEtat"), jeu.lire("wPointsMission")), (ETAT_EXPLORATION, 7))
    e.fin()


def test_le_script_reprend_apres_l_ecran_de_fin(v):
    e = essai(SC_MISSION, M, SC_POINTS, 4, SC_FINMISSION, SC_POINTS, 7, SC_FIN)
    jeu = e.jeu
    assert attendre_ecran(jeu, FM_ETOILES)
    v.verifier("pendant l'ecran : la commande suivante n'a pas eu lieu", jeu.lire("wPointsMission"), 4)
    fermer_l_ecran(jeu)
    assert attendre_exploration(jeu)
    v.verifier("apres l'ecran : `points 7` a eu lieu (4 + 7)", jeu.lire("wPointsMission"), 11)
    v.verifier("retour a l'exploration, plus de parleur", (jeu.lire("hEtat"), jeu.lire("wScriptParleur")), (ETAT_EXPLORATION, 0xFF))
    e.fin()


def test_recommencer_une_mission_finie_garde_la_meilleure_appreciation(v):
    """Une mission refaite repart de zero (etape 1, 0 point) ; son appreciation d'avant reste tant que la nouvelle n'est pas meilleure."""
    e = essai(SC_MISSION, M, SC_POINTS, 4, SC_FINMISSION,
              SC_MISSION, M, SC_NOTE, 1, SC_POINTS, 1, SC_FINMISSION,
              SC_MISSION, M, SC_ETAPE, 2, SC_FIN)
    jeu = e.jeu
    assert attendre_ecran(jeu, FM_ETOILES)
    v.verifier("1re fin : niveau 3", (jeu.lire("wMissionNiveau"), lire_tab(jeu, "wMissionNiveaux", M)), (3, 3))
    fermer_l_ecran(jeu)
    jeu.attendre(10)
    assert attendre_ecran(jeu, FM_ETOILES)
    v.verifier("2e fin (1 point sur une mission repartie de zero) : niveau 1", jeu.lire("wMissionNiveau"), 1)
    v.verifier("... mais le meilleur niveau (3) est garde", lire_tab(jeu, "wMissionNiveaux", M), 3)
    v.verifier("la mission est finie", lire_tab(jeu, "wMissionEtapes", M), FINIE)
    fermer_l_ecran(jeu)
    assert attendre_exploration(jeu)
    v.verifier("3e depart : etape 2 apres un redepart, points a zero, notes effacees",
               etat_mission(jeu), {"en_cours": M, "etape": 2, "notes": 0, "points": 0})
    v.verifier("wMissionEtapes[M] : 2 (la mission n'est plus finie)", lire_tab(jeu, "wMissionEtapes", M), 2)
    e.fin()


# ------------------------------------------------------------------ l'ecran de fin
def carte(jeu, col, rangee):
    """La tuile de la carte de fond (banque video 0)."""
    return jeu.pb.memory[0x9800 + rangee * 32 + col]


def texte_rangee(jeu, rangee, debut=1, fin=19):
    return "".join(CODE_VERS_CAR.get(carte(jeu, c, rangee)) or SYMBOLES.get(carte(jeu, c, rangee), "?") for c in range(debut, fin)).rstrip()


def palette(jeu, n):
    base = jeu.adresse("wPalDecor") + 8 * n
    return bytes(jeu.pb.memory[base + i] for i in range(8))


def rgb(*couleurs):
    out = b""
    for r, g, b in couleurs:
        c = r | g << 5 | b << 10
        out += bytes((c & 255, c >> 8))
    return out


INTERFACE = rgb((31, 31, 31), (13, 22, 29), (4, 6, 13), (2, 2, 2))
BRUN = rgb((31, 31, 31), (13, 22, 29), (17, 11, 2), (2, 2, 2))
OR = rgb((31, 31, 31), (31, 30, 21), (30, 24, 6), (17, 11, 2))
GRISE = rgb((31, 31, 31), (28, 28, 28), (22, 22, 22), (13, 13, 13))
CACHEE = rgb((31, 31, 31), (31, 31, 31), (31, 31, 31), (31, 31, 31))

# PIVOT : les libelles sont lus dans src/fin_mission.asm ; les points (0, 2, 4) donnent toujours le niveau 1, 2, 3
NIVEAUX = {n: (texte_source("fin_mission.asm", f"FmTexteNiveau{n}")[0], pts) for n, pts in ((1, 0), (2, 2), (3, 4))}
TEXTE_ENTETE = texte_source("fin_mission.asm", "FmTexteEntete")[0]
TEXTE_SIGNATURE = texte_source("fin_mission.asm", "FmTexteMarchand")[0]
BILANS = {1: ["Retenez ceci :", "notez l'heure et", "la cause d'abord."],
          2: ["Presque parfait :", "relisez vos notes", "pour la prochaine."],
          3: ["Tout est juste !", "Un compte rendu", "comme on les aime."]}


def test_l_ecran_de_fin_pour_chaque_niveau(v):
    os.makedirs(CAPTURES, exist_ok=True)
    for niveau, (texte, pts) in NIVEAUX.items():
        e = essai(SC_MISSION, M, SC_POINTS, pts, SC_FINMISSION, SC_FIN)
        jeu = e.jeu
        v.verifier(f"niveau {niveau} : attente de A", attendre_ecran(jeu, FM_ATTENTE), True)
        jeu.attendre(3)
        while jeu.lire("wFmVisible") != 1:           # l'invite clignote : on photographie quand elle est la
            jeu.attendre(1)
        v.verifier(f"niveau {niveau} : en-tete", texte_rangee(jeu, RANGEE_ENTETE).strip(), TEXTE_ENTETE)
        v.verifier(f"niveau {niveau} : titre de la mission", texte_rangee(jeu, RANGEE_TITRE).strip(), "Le panneau tombé")
        v.verifier(f"niveau {niveau} : texte du niveau (doc 02)", texte_rangee(jeu, RANGEE_NIVEAU).strip(), texte)
        v.verifier(f"niveau {niveau} : Marchand", texte_rangee(jeu, RANGEE_NOM).strip(), TEXTE_SIGNATURE)
        v.verifier(f"niveau {niveau} : le bilan du niveau, ligne par ligne",
                   [texte_rangee(jeu, RANGEE_BILAN + i).strip() for i in range(3)], BILANS[niveau])
        v.verifier(f"niveau {niveau} : invite", texte_rangee(jeu, RANGEE_INVITE).strip(), "<BOUTON_A> Continuer")
        v.verifier(f"niveau {niveau} : zone reservee vide (rangees 14 et 15)",
                   [texte_rangee(jeu, 14), texte_rangee(jeu, 15)], ["", ""])
        # le cadre
        v.verifier(f"niveau {niveau} : cadre (coins)", [carte(jeu, 0, 0), carte(jeu, 19, 0), carte(jeu, 0, 17), carte(jeu, 19, 17)],
                   [POLICE.noms[n] for n in ("cadre_hg", "cadre_hd", "cadre_bg", "cadre_bd")])
        # les trois etoiles : bonnes tuiles, bonne palette (or si gagnee, grise sinon)
        for k in range(3):
            c = 3 + 6 * k
            tuiles = [carte(jeu, c, 5), carte(jeu, c + 1, 5), carte(jeu, c, 6), carte(jeu, c + 1, 6)]
            if tuiles != [POLICE.noms[n] for n in ("etoile_hg", "etoile_hd", "etoile_bg", "etoile_bd")]:
                v.verifier(f"niveau {niveau} : etoile {k} : tuiles", tuiles, "etoile")
            v.verifier(f"niveau {niveau} : etoile {k} {'allumee (or)' if k < niveau else 'grise'}", palette(jeu, k),
                       OR if k < niveau else GRISE)
        v.verifier(f"niveau {niveau} : textes visibles (palettes 3 brune, 4 interface, 5 brune, 6 interface)",
                   [palette(jeu, n) for n in (3, 4, 5, 6)], [BRUN, INTERFACE, BRUN, INTERFACE])
        v.verifier(f"niveau {niveau} : les personnages ne sont pas affiches (bit 1 de LCDC)", jeu.pb.memory[0xFF40] & 2, 0)
        v.verifier(f"niveau {niveau} : la boite de dialogue est eteinte", (jeu.lire("hBoite"), jeu.pb.memory[0xFF40] & 0x20), (0, 0))
        nom = f"T19-fin-niveau{niveau}"
        jeu.photo(nom)
        shutil.copy(os.path.join(RACINE, "build", "tests", nom + ".png"), os.path.join(CAPTURES, nom + ".png"))
        e.fin()


def test_apparition_etoiles_une_a_une_puis_textes(v):
    """Les etoiles gagnees s'allument l'une apres l'autre ; les textes sont caches (blanc) jusqu'a leur tour."""
    e = essai(SC_MISSION, M, SC_POINTS, 4, SC_FINMISSION, SC_FIN)
    jeu = e.jeu
    assert attendre_ecran(jeu, FM_ETOILES)
    v.verifier("au debut : les trois etoiles grises, textes caches",
               [palette(jeu, n) for n in range(7)], [GRISE] * 3 + [CACHEE] * 4)
    v.verifier("la palette 7 (cadre, titre) est visible des le debut", palette(jeu, 7), INTERFACE)
    vues = []
    for _ in range(400):
        jeu.attendre(1)
        etat = tuple(palette(jeu, n) == OR for n in range(3))
        if not vues or vues[-1][0] != etat:
            vues.append((etat, jeu.lire("wFmPhase")))
        if jeu.lire("wFmPhase") >= FM_ATTENTE:
            break
    v.verifier("allumees une par une, dans l'ordre : 0 puis 1 puis 2 etoiles (puis les textes)",
               [x[0] for x in vues if x[1] in (FM_ETOILES, FM_TEXTE, FM_ATTENTE)][:4],
               [(False, False, False), (True, False, False), (True, True, False), (True, True, True)])
    # les textes : niveau, puis bilan, puis invite, a des moments differents
    e.fin()
    e = essai(SC_MISSION, M, SC_POINTS, 4, SC_FINMISSION, SC_FIN)
    jeu = e.jeu
    assert attendre_ecran(jeu, FM_TEXTE)
    ordre = []
    for _ in range(300):
        jeu.attendre(1)
        visibles = tuple(palette(jeu, n) != CACHEE for n in (3, 4, 5, 6))
        if not ordre or ordre[-1] != visibles:
            ordre.append(visibles)
        if jeu.lire("wFmPhase") == FM_ATTENTE:
            break
    v.verifier("le niveau, puis le bilan et le nom de Marchand, puis l'invite",
               ordre[:4], [(False, False, False, False), (True, False, False, False), (True, True, True, False), (True, True, True, True)])
    e.fin()


def test_a_pendant_l_apparition_montre_tout_de_suite(v):
    e = essai(SC_MISSION, M, SC_POINTS, 4, SC_FINMISSION, SC_FIN)
    jeu = e.jeu
    assert attendre_ecran(jeu, FM_ETOILES)
    jeu.tenir("a", 3)
    jeu.attendre(4)
    v.verifier("A : tout est la (3 etoiles or, textes visibles) et on attend A",
               ([palette(jeu, n) for n in range(3)], [palette(jeu, n) for n in (3, 4, 5, 6)], jeu.lire("wFmPhase")),
               ([OR] * 3, [BRUN, INTERFACE, BRUN, INTERFACE], FM_ATTENTE))
    # ce A ne ferme pas l'ecran : la garde ignore un A tape trop tot
    jeu.tenir("a", 2)
    jeu.attendre(2)
    v.verifier("un second A tout de suite (pendant la garde) ne ferme pas", (jeu.lire("hEtat"), jeu.lire("wFmPhase")), (ETAT_FIN_MISSION, FM_ATTENTE))
    e.fin()


def test_les_autres_touches_ne_ferment_pas(v):
    e = essai(SC_MISSION, M, SC_POINTS, 4, SC_FINMISSION, SC_FIN)
    jeu = e.jeu
    assert attendre_ecran(jeu, FM_ATTENTE)
    jeu.attendre(40)
    for t in ("b", "start", "select", "left", "right", "up", "down"):
        jeu.tenir(t, 3)
    jeu.attendre(10)
    v.verifier("B, Start, Select et la croix ne font rien", (jeu.lire("hEtat"), jeu.lire("wFmPhase")), (ETAT_FIN_MISSION, FM_ATTENTE))
    v.verifier("le heros n'a pas bouge", jeu.position(), (72, 78))
    e.fin()


def test_l_invite_clignote(v):
    e = essai(SC_MISSION, M, SC_POINTS, 4, SC_FINMISSION, SC_FIN)
    jeu = e.jeu
    assert attendre_ecran(jeu, FM_ATTENTE)
    jeu.attendre(2)
    vues = []
    for _ in range(140):
        jeu.attendre(1)
        p = palette(jeu, 6)
        if not vues or vues[-1] != p:
            vues.append(p)
    v.verifier("l'invite passe de visible a cachee et revient (palette 6)", vues[:4], [INTERFACE, CACHEE, INTERFACE, CACHEE])
    e.fin()


def test_l_ecran_se_ferme_proprement(v):
    """A ferme : fondu, l'ecran d'exploration revient identique (cases, personnages, regard), le script finit, le heros est la."""
    e = essai(SC_MISSION, M, SC_POINTS, 4, SC_FINMISSION, SC_FIN)
    jeu = e.jeu
    # l'ecran d'avant (la prairie d'essai) : toute la carte de fond
    avant = [jeu.pb.memory[0x9800 + r * 32 + c] for r in range(18) for c in range(20)]
    pos = jeu.position()
    assert attendre_ecran(jeu, FM_ATTENTE)
    fond_fin = [jeu.pb.memory[0x9800 + r * 32 + c] for r in range(18) for c in range(20)]
    v.verifier("l'ecran de fin remplace bien toute la carte", fond_fin != avant, True)
    jeu.attendre(30)
    jeu.tenir("a", 3)
    jeu.attendre(2)
    v.verifier("A : le coffre de la mission prend la main (T46), il ferme l'ecran de fin a sa place", jeu.lire("hEtat"), _ETATS["ETAT_COFFRE"])
    assert attendre_exploration(jeu)
    jeu.attendre(10)
    apres = [jeu.pb.memory[0x9800 + r * 32 + c] for r in range(18) for c in range(20)]
    v.verifier("l'ecran d'exploration est revenu identique (360 cases)", apres, avant)
    v.verifier("le heros n'a pas bouge", jeu.position(), pos)
    v.verifier("les personnages reviennent (LCDC), boite fermee", (jeu.pb.memory[0xFF40], jeu.lire("hBoite")), (0x93, 0))
    v.verifier("l'habitant est toujours la", jeu.lire("wNbPresents"), 1)
    # le jeu marche : le heros peut se deplacer
    jeu.tenir("left", 10)
    v.verifier("le heros marche de nouveau", jeu.position()[0] < pos[0], True)
    # les palettes de l'exploration sont revenues : la palette 7 (interface) y est aussi, mais les etoiles ont disparu
    v.verifier("les palettes de l'ecran d'essai sont revenues (plus d'etoile grise en palette 0)", palette(jeu, 0) != GRISE, True)
    e.fin()


def test_t19_une_boite_ouverte_avant_fin_mission_est_fermee(v):
    """Un `dire` juste avant fin_mission : la boite de dialogue ne reste pas sur l'ecran de fin."""
    texte = ts.numero_texte("essai_court")
    e = essai(SC_MISSION, M, [1, texte & 255, texte >> 8], SC_FINMISSION, SC_FIN)
    jeu = e.jeu
    for _ in range(400):
        if jeu.lire("hEtat") == ETAT_FIN_MISSION:
            break
        if jeu.lire("wDlgPhase") == 2:
            jeu.tenir("a", 2)
        jeu.attendre(2)
    assert attendre_ecran(jeu, FM_ATTENTE)
    v.verifier("boite fermee, fenetre eteinte", (jeu.lire("hBoite"), jeu.pb.memory[0xFF40] & 0x20), (0, 0))
    e.fin()


# ------------------------------------------------------------------ la vraie mission d'essai, jouee dans le bourg
_DLG = lire_constantes(os.path.join(RACINE, "src", "dialogue.asm"), r"DLG_[A-Z_]+")
DLG_ATTENTE, DLG_CHOIX = _DLG["DLG_ATTENTE"], _DLG["DLG_CHOIX"]


def jouer_dialogue(jeu, reponses, images_max=3000):
    """Fait defiler un script de dialogue : A sur chaque suite, et `reponses` (liste de numeros) pour les choix.
    S'arrete a l'exploration (script fini) ou a l'ecran de fin de mission. Rend le nombre de choix faits."""
    faits = 0
    jeu.attendre(5)
    for _ in range(images_max):
        e = jeu.lire("hEtat")
        if e in (ETAT_EXPLORATION, ETAT_FIN_MISSION):
            break
        phase = jeu.lire("wDlgPhase")
        if e == ETAT_SCRIPT and phase == DLG_CHOIX and jeu.lire("hBoite") == 1:
            jeu.attendre(tc.GARDE + 3)
            for _ in range(reponses[faits]):
                tc.presser(jeu, "down")
            tc.presser(jeu, "a")
            faits += 1
        elif e == ETAT_SCRIPT and phase == DLG_ATTENTE:
            jeu.tenir("a", 2)
        jeu.attendre(4)
    assert faits == len(reponses), f"{faits} choix faits, {len(reponses)} prevus"
    return faits


def brancher_l_essai(jeu):
    """T22 : depuis « Le doudou perdu » (Script_DoudouSophie, 25 nov. 2026 ; Nadia garde Script_Bourg06Nadia), Sophie est dans la vraie mission ;
    la mission d'essai « Le panneau tombe » (T19) n'est plus branchee sur eux dans le jeu. Ces tests la jouent
    toujours, avec leurs scripts (Script_PanneauNadia, Script_PanneauSophie) : on remplace, dans la liste des
    personnages presents de l'ecran courant (wPresents, 6 octets par personnage, script a l'octet 4), l'adresse
    du script de Nadia ou de Sophie par celle de leur script d'essai."""
    sym = jeu.symboles
    echange = {sym["Script_Bourg06Nadia"][1]: sym["Script_PanneauNadia"][1],
               sym["Script_DoudouSophie"][1]: sym["Script_PanneauSophie"][1],
               sym["Script_SophieAiguillage"][1]: sym["Script_PanneauSophie"][1]}      # 25 nov. 2026 (episode 9) : Sophie parle par son aiguillage (« Un pain, merci »)
    m = jeu.pb.memory
    base = jeu.adresse("wPresents")
    for i in range(jeu.lire("wNbPresents")):
        a = base + 6 * i + 4
        adr = m[a] | (m[a + 1] << 8)
        if adr in echange:
            m[a], m[a + 1] = echange[adr] & 255, echange[adr] >> 8


def parler_a(jeu, x, y, direction):
    brancher_l_essai(jeu)
    ts.placer(jeu, x, y, direction)
    ts.appuyer_a(jeu)
    jeu.attendre(5)
    assert jeu.lire("hEtat") == ETAT_SCRIPT, "le personnage n'a pas parle"


def traverser(jeu, depart, cote, vers):
    """Place le heros contre un bord et le pousse : le jeu change d'ecran (jusqu'a l'ecran numero `vers`)."""
    x, y = depart
    ts.placer(jeu, x, y, {"up": 1, "right": 3, "left": 2, "down": 0}[cote])
    jeu.tenir(cote, 12)
    for _ in range(300):
        if jeu.lire("hEtat") == ETAT_EXPLORATION and jeu.lire("wEcranNum") == vers:
            break
        jeu.attendre(2)
    jeu.attendre(10)
    assert jeu.lire("wEcranNum") == vers, f"on n'est pas arrive dans l'ecran {vers} (ecran {jeu.lire('wEcranNum')})"


def numero_ecran(nom):
    with open(os.path.join(RACINE, "build", "donnees", "ecrans.inc"), encoding="utf-8") as f:
        m = re.search(r"DEF E_%s EQU (\d+)" % nom, f.read())
    return int(m.group(1))


def test_parcours_reel_excellent(v):
    parcours_complet(v, "excellent", [2, 0], [1, 2], 3, 4)


def test_parcours_reel_bon(v):
    parcours_complet(v, "bon", [0, 0], [1, 0], 2, 2)


def test_parcours_reel_correct(v):
    parcours_complet(v, "correct", [0, 1], [0, 0], 1, 0)


def parcours_complet(v, nom, sophie, nadia, niveau, points):
    """Joue la vraie mission d'essai avec les reponses `sophie` (2 choix) et `nadia` (2 choix)."""
    E06, E04 = numero_ecran("BOURG_06"), numero_ecran("BOURG_04")
    jeu = demarrer()
    v.verifier(f"{nom} : au depart, aucune mission", etat_mission(jeu)["en_cours"], AUCUNE)
    traverser(jeu, (136, 0), "up", E06)
    # 1. Nadia donne la mission
    parler_a(jeu, 112, 88, 2)
    jeu.attendre(3)
    v.verifier(f"{nom} : Nadia donne la mission : mission en cours, etape 1", (jeu.lire("wMissionEnCours"), jeu.lire("wMissionEtape")), (M, 1))
    jouer_dialogue(jeu, [])
    jeu.attendre(5)
    v.verifier(f"{nom} : apres Nadia : etape 2 (aller voir Sophie)", etat_mission(jeu), {"en_cours": M, "etape": 2, "notes": 0, "points": 0})
    v.verifier(f"{nom} : retour a l'exploration", jeu.lire("hEtat"), ETAT_EXPLORATION)
    # Nadia redit la meme chose si on la reprend avant d'avoir vu Sophie
    parler_a(jeu, 112, 88, 2)
    jouer_dialogue(jeu, [])
    v.verifier(f"{nom} : Nadia redit son rappel : la mission ne repart pas (etape 2)", etat_mission(jeu)["etape"], 2)
    # 2. la place de la Mairie : Sophie
    traverser(jeu, (144, 80), "right", E04)
    parler_a(jeu, 80, 72, 3)
    jeu.attendre(3)
    v.verifier(f"{nom} : Sophie parle : etape 3", jeu.lire("wMissionEtape"), 3)
    jouer_dialogue(jeu, sophie)
    jeu.attendre(5)
    notes = 0b11 if sophie[0] == 2 else 0b01
    v.verifier(f"{nom} : apres Sophie : etape 4 et les notes ecrites ({notes:02b})", (jeu.lire("wMissionEtape"), jeu.lire("wMissionNotes")), (4, notes))
    # Sophie ne repete pas la question
    parler_a(jeu, 80, 72, 3)
    jouer_dialogue(jeu, [])
    v.verifier(f"{nom} : Sophie renvoie vers Nadia (pas de nouveaux points)", jeu.lire("wPointsMission"), (sophie[0] == 2) + (sophie[1] == 0))
    # 3. retour chez Nadia : compte rendu
    traverser(jeu, (0, 80), "left", E06)
    parler_a(jeu, 112, 88, 2)
    jouer_dialogue(jeu, nadia)
    v.verifier(f"{nom} : l'ecran de fin de mission est la", jeu.lire("hEtat"), ETAT_FIN_MISSION)
    v.verifier(f"{nom} : {points} points d'attention, niveau {niveau}", (jeu.lire("wMissionNiveau"), lire_tab(jeu, "wMissionNiveaux", M)), (niveau, niveau))
    assert attendre_ecran(jeu, FM_ATTENTE)
    jeu.attendre(3)
    while jeu.lire("wFmVisible") != 1:
        jeu.attendre(1)
    v.verifier(f"{nom} : l'ecran affiche « {NIVEAUX[niveau][0]} »", texte_rangee(jeu, RANGEE_NIVEAU).strip(), NIVEAUX[niveau][0])
    v.verifier(f"{nom} : et le bilan de Marchand", [texte_rangee(jeu, RANGEE_BILAN + i).strip() for i in range(3)], BILANS[niveau])
    jeu.attendre(30)
    jeu.tenir("a", 3)
    assert attendre_exploration(jeu)
    jeu.attendre(10)
    v.verifier(f"{nom} : retour dans l'ecole, a la sortie : mission finie", (lire_tab(jeu, "wMissionEtapes", M), jeu.lire("wMissionEnCours")), (FINIE, AUCUNE))
    v.verifier(f"{nom} : dans l'ecole, la boite est fermee et on peut marcher", (jeu.lire("wEcranNum"), jeu.lire("hBoite")), (E06, 0))
    # Nadia remercie, sans redonner la mission
    parler_a(jeu, 112, 88, 2)
    jouer_dialogue(jeu, [])
    v.verifier(f"{nom} : Nadia remercie ; la mission ne repart pas", (jeu.lire("wMissionEnCours"), lire_tab(jeu, "wMissionEtapes", M)), (AUCUNE, FINIE))
    jeu.fin()


# ------------------------------------------------------------------ les trois ecrans plein cadre cohabitent
# La fin d'image (src/interruptions.asm) est la SEULE a toucher aux bits « fenetre » (5 et 6) du registre LCDC :
# boite de dialogue (T14, WY = BOITE_WY), carnet (T20, WY = 0) et ecran de fin de mission (T19, pas de fenetre).
# Ce test les enchaine pour de vrai et regarde LCDC et la fenetre a chaque etape.
LCDC, WY = 0xFF40, 0xFF4A
FENETRE_BITS = 0x60         # bit 5 : fenetre allumee ; bit 6 : sa carte en $9C00
BOITE_WY = lire_constantes(os.path.join(SRC, "materiel.inc"), r"BOITE_WY")["BOITE_WY"]
LCDC_EXPLORATION = 0x93     # ecran allume, decor et personnages, pas de fenetre
ETAT_CARNET = _ETATS["ETAT_CARNET"]


def test_les_trois_ecrans_s_enchainent(v):
    import test_carnet as tk
    E06, E04 = numero_ecran("BOURG_06"), numero_ecran("BOURG_04")
    jeu = demarrer()
    m = jeu.pb.memory

    def lcdc():
        return m[LCDC]

    def carnet_ouvert_et_ferme(nom, titre, etape):
        tk.ouvrir(jeu)
        v.verifier(f"{nom} : carnet ouvert", jeu.lire("hEtat"), ETAT_CARNET)
        v.verifier(f"{nom} : fenetre plein ecran (bits 5 et 6, WY = 0)", (lcdc() & FENETRE_BITS, m[WY]), (FENETRE_BITS, 0))
        # CARNET3 : le texte de la mission en cours n'est plus dans le carnet (page En cours retiree) : seul le cadre est verifie ici
        jeu.tenir("b", 3)
        jeu.attendre(5)
        v.verifier(f"{nom} : carnet ferme, LCDC comme en exploration", (jeu.lire("hEtat"), lcdc()), (ETAT_EXPLORATION, LCDC_EXPLORATION))

    def titre_etape(titre, etape):
        return (titre,) + etape

    # 1. carnet sans mission
    carnet_ouvert_et_ferme("sans mission", "", ("", ""))
    # (le texte « Aucune mission » est a la rangee 4 : la rangee 3 est vide, comme on l'attend ici)
    # 2. la boite de dialogue : Nadia donne la mission
    traverser(jeu, (136, 0), "up", E06)
    parler_a(jeu, 112, 88, 2)
    vue = False
    for _ in range(400):
        if jeu.lire("hBoite") == 1 and jeu.lire("hEtat") == ETAT_SCRIPT:
            jeu.attendre(3)
            vue = (lcdc() & FENETRE_BITS, m[WY], lcdc() & 0x02)
            break
        jeu.attendre(1)
    v.verifier("boite ouverte : fenetre allumee, en bas (WY = BOITE_WY), personnages visibles", vue, (FENETRE_BITS, BOITE_WY, 0x02))
    jouer_dialogue(jeu, [])
    jeu.attendre(5)
    v.verifier("boite fermee : LCDC comme en exploration", (jeu.lire("hEtat"), jeu.lire("hBoite"), lcdc()), (ETAT_EXPLORATION, 0, LCDC_EXPLORATION))
    # 3. le carnet montre la vraie mission (etape 2 : « Aller voir Sophie »)
    carnet_ouvert_et_ferme("mission en cours", "Le panneau tombé", ("Aller voir", "Sophie"))
    # 4. la suite de la mission, puis l'ecran de fin
    traverser(jeu, (144, 80), "right", E04)
    parler_a(jeu, 80, 72, 3)
    jouer_dialogue(jeu, [2, 0])
    jeu.attendre(5)
    carnet_ouvert_et_ferme("apres Sophie", "Le panneau tombé", ("Rendre compte", ""))
    traverser(jeu, (0, 80), "left", E06)
    parler_a(jeu, 112, 88, 2)
    jouer_dialogue(jeu, [1, 2])
    v.verifier("l'ecran de fin est la", jeu.lire("hEtat"), ETAT_FIN_MISSION)
    # pendant tout l'ecran de fin : jamais de fenetre, ni boite ni carnet ; personnages eteints entre le chargement et la sortie
    vus = {}
    appuye = False
    for _ in range(1500):
        e = jeu.lire("hEtat")
        if e == ETAT_EXPLORATION:
            break
        if e == ETAT_FIN_MISSION:
            phase = jeu.lire("wFmPhase")
            if phase >= FM_ENTREE:
                vus.setdefault(phase, set()).add((lcdc() & FENETRE_BITS, lcdc() & 0x02, jeu.lire("hBoite"), jeu.lire("hCarnet")))
            if phase == FM_ATTENTE and jeu.lire("wFmGarde") == 0 and not appuye:
                jeu.tenir("a", 2)
                appuye = True
                continue
        taper_si_coffre(jeu)    # T46 : le coffre ferme l'ecran de fin a sa place
        jeu.attendre(1)
    v.verifier("l'ecran de fin s'est ferme", jeu.lire("hEtat"), ETAT_EXPLORATION)
    v.verifier("les phases de l'ecran ont ete vues (la fermeture est faite par le coffre, T46)", sorted(vus),
               [FM_ENTREE, FM_ETOILES, FM_TEXTE, FM_ATTENTE])
    plein_cadre = {p: s for p, s in vus.items() if p in (FM_ENTREE, FM_ETOILES, FM_TEXTE, FM_ATTENTE, FM_FERME)}
    v.verifier("ecran de fin : ni fenetre, ni personnages, ni boite, ni carnet (a chaque image vue)",
               set().union(*plein_cadre.values()), {(0, 0, 0, 0)})
    jeu.attendre(15)
    v.verifier("apres l'ecran de fin : LCDC comme en exploration", lcdc(), LCDC_EXPLORATION)
    # 5. le carnet se rouvre : plus de mission
    tk.ouvrir(jeu)
    v.verifier("apres la mission : carnet ouvert, fenetre plein ecran", (jeu.lire("hEtat"), lcdc() & FENETRE_BITS, m[WY]), (ETAT_CARNET, FENETRE_BITS, 0))
    # CARNET3 : « Aucune mission » (page En cours retiree) n'existe plus ; la page Decouvertes est verifiee dans test_carnet_decouvertes
    tk.copier_capture(jeu, "T19-carnet-apres-mission")
    jeu.tenir("b", 3)
    jeu.attendre(5)
    v.verifier("apres la mission : carnet ferme, on peut marcher", (jeu.lire("hEtat"), lcdc()), (ETAT_EXPLORATION, LCDC_EXPLORATION))
    # (on repart de la place ou le heros arrive dans l'ecole : la ou il parlait a Nadia, une case est prise par un objet de la mission)
    ts.placer(jeu, 136, 128, 2)
    depart = jeu.position()
    jeu.tenir("left", 10)
    v.verifier("le heros marche de nouveau", jeu.position()[0] < depart[0], True)
    jeu.fin()
