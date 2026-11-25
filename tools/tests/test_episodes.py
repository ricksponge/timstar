"""T35 : la table des episodes et la machine d'episode (src/episode.asm, tools/episodes.py).

1. L'outil (sans emulateur) : le format de donnees/episodes/*.txt, ses refus, les vrais episodes des quatre
   aventures, et la table fabriquee retrouvee dans la cartouche (banque BANQUE_EPISODES).
2. La machine (PyBoy, scripts ecrits a la main en banque 9) : `episode N` entre dans l'episode, le reprend,
   refuse un numero inconnu, une case vide et une autre aventure ; l'episode d'essai a deux missions se
   deroule en entier et son bit « termine » est leve ; M1 (25 nov. 2026) : l'ORDRE N'EST PLUS IMPOSE : une mission proposee
   « hors de son tour » commence et se finit comme les autres (EpisodeMissionPermise n'existe plus). `fin_episode` refuse
   encore de marquer un episode termine tant qu'une de ses missions reste a faire.

Aucun numero du jeu n'est ecrit ici : les etats viennent de src/materiel.inc, les commandes de src/script.inc,
les limites des episodes de src/episode.asm, les numeros d'episode et de mission des fichiers fabriques.
"""
import os
import re
import sys
import tempfile

from outils import RACINE, lire_constantes, lire_symboles, taper_si_coffre
from test_ecran import appeler

sys.path.insert(0, os.path.join(RACINE, "tools"))
import episodes  # noqa: E402
import missions as missions_mod  # noqa: E402
from dessins import ErreurDessin  # noqa: E402
import test_choix as tc  # noqa: E402
import test_missions as tm  # noqa: E402
import test_scripts as ts  # noqa: E402
from test_textes import DONNEES, POLICE, demarrer  # noqa: E402

SRC = os.path.join(RACINE, "src")
FABRIQUE = os.path.join(RACINE, "build", "donnees")
_ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
ETAT_EXPLORATION = _ETATS["ETAT_EXPLORATION"]
_SC = lire_constantes(os.path.join(SRC, "script.inc"), r"SC_[A-Z]+|MISSION_[A-Z]+")
SC_FIN, SC_EPISODE, SC_FINEPISODE = _SC["SC_FIN"], _SC["SC_EPISODE"], _SC["SC_FINEPISODE"]
SC_MISSION, SC_FINMISSION = _SC["SC_MISSION"], _SC["SC_FINMISSION"]
MISSION_AUCUNE, MISSION_FINIE = _SC["MISSION_AUCUNE"], _SC["MISSION_FINIE"]
_EP = lire_constantes(os.path.join(SRC, "episode.asm"), r"EPISODE_[A-Z_]+|EPISODES_OCTETS|EPI_[A-Z_]+")
EPISODE_AUCUN, EPISODES_OCTETS = _EP["EPISODE_AUCUN"], _EP["EPISODES_OCTETS"]
EPISODE_RANGS_MAX, EPISODE_MISSIONS_MAX = _EP["EPISODE_RANGS_MAX"], _EP["EPISODE_MISSIONS_MAX"]
EPISODE_TAILLE = _EP["EPISODE_TAILLE"]
EPI_NB_MISSIONS, EPI_MISSIONS, EPI_TITRE, EPI_SAISON = (_EP[n] for n in ("EPI_NB_MISSIONS", "EPI_MISSIONS", "EPI_TITRE", "EPI_SAISON"))

MISSIONS = missions_mod.charger_missions(DONNEES, police=POLICE)
TOUS = episodes.charger_episodes(DONNEES, dossier_src=SRC, liste_missions=MISSIONS)
ESSAI = [e for e in TOUS if e.nom == "essai_moteur"][0]
M1 = ESSAI.missions[0][1]        # la premiere mission de l'episode d'essai (39 : « Derniere place », depuis le 25 nov. 2026)
M2 = ESSAI.missions[1][1]        # la seconde (24 : « Le panneau tombe »)


def constante_fabriquee(nom):
    """La valeur d'une constante du fichier fabrique (NB_EPISODES, EP_xxx) : lue la ou elle est ecrite."""
    with open(os.path.join(FABRIQUE, "episodes.inc"), encoding="utf-8") as f:
        m = re.search(r"DEF %s EQU (\d+)" % nom, f.read())
    assert m, f"constante inconnue dans episodes.inc : {nom}"
    return int(m.group(1))


NB_EPISODES = constante_fabriquee("NB_EPISODES")
EP_ESSAI = constante_fabriquee(ESSAI.constante)


# ------------------------------------------------------------------ l'outil
BASE = """[un_episode]
heros gendarme
rang 4
titre Un titre
saison octobre
"""


def lire(contenu, nom="essai.txt"):
    """Ecrit `contenu` dans un dossier temporaire et le fait lire par l'outil. Rend la liste des Episode."""
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, nom), "w", encoding="utf-8") as f:
            f.write(contenu)
        return episodes.charger_episodes(DONNEES, dossier=tmp, police=POLICE, dossier_src=SRC, liste_missions=MISSIONS)


def refus(v, nom, contenu, *morceaux):
    try:
        lire(contenu)
    except ErreurDessin as e:
        msg = str(e)
        bon = all(m in msg for m in morceaux)
        v.verifier(f"refus : {nom}", bon, True)
        if not bon:
            print(f"      message obtenu : {msg}")
        return
    v.verifier(f"refus : {nom}", "accepte a tort", "refuse")


def sans(ligne_debut):
    return "".join(l + "\n" for l in BASE.splitlines() if not l.startswith(ligne_debut))


def test_outil_lit_un_episode(v):
    r = lire("; un commentaire\n" + BASE.replace("titre Un titre", "titre Un titre | sur deux lignes")
             + "missions derniere_place, panneau_ecole\n"
             + "\n[autre]\nheros rouxy\nrang 1\ntitre L'autre\nsaison été\n")
    v.verifier("deux episodes, ranges par numero", [e.nom for e in r], ["un_episode", "autre"])
    e = r[0]
    v.verifier("heros, rang, saison", (e.heros, e.rang, e.saison), ("gendarme", 4, "octobre"))
    v.verifier("le numero se calcule : heros x rangs + rang - 1", e.numero, e.heros_numero * EPISODE_RANGS_MAX + 3)
    v.verifier("les deux lignes du titre", [t for t, _ in e.titre_lignes], ["Un titre", "sur deux lignes"])
    v.verifier("les missions, dans l'ordre du fichier", e.missions, [("derniere_place", M1), ("panneau_ecole", M2)])
    v.verifier("le texte est code avec la police", e.titre_lignes[0][1], POLICE.encoder("Un titre"))
    v.verifier("constante", e.constante, "EP_UN_EPISODE")
    v.verifier("sans ligne missions : aucune mission", r[1].missions, [])


def test_outil_refuse_un_episode_mal_forme(v):
    for rub in ("heros", "rang", "titre", "saison"):
        refus(v, f"il manque « {rub} »", sans(rub), "il manque", rub)
    refus(v, "rubrique inconnue", BASE + "lieu la place\n", "ligne incomprise")
    refus(v, "ligne en double", BASE + "saison juin\n", "deux fois")
    refus(v, "du texte avant le premier [nom]", "heros rouxy\n" + BASE, "avant le premier")
    refus(v, "heros inconnu", BASE.replace("heros gendarme", "heros facteur"), "facteur", "inconnu")
    refus(v, "rang 0", BASE.replace("rang 4", "rang 0"), "rang", "de 1 à")
    refus(v, f"rang {EPISODE_RANGS_MAX + 1}", BASE.replace("rang 4", f"rang {EPISODE_RANGS_MAX + 1}"), "rang")
    refus(v, "titre de 19 caracteres", BASE.replace("Un titre", "A" * 19), "19 caractères")
    refus(v, "titre de trois lignes", BASE.replace("Un titre", "a | b | c"), "3 lignes")
    refus(v, "saison trop longue", BASE.replace("saison octobre", "saison " + "b" * 19), "saison", "19 caractères")
    refus(v, "caractere absent de la police", BASE.replace("Un titre", "Un titre ~"), "titre")
    refus(v, "mission inconnue", BASE + "missions la_lune\n", "la_lune", "inconnue")
    refus(v, "mission ecrite deux fois", BASE + "missions panneau_ecole, panneau_ecole\n", "deux fois")
    refus(v, f"plus de {EPISODE_MISSIONS_MAX} missions", BASE + "missions " + ", ".join(["panneau_ecole"] * (EPISODE_MISSIONS_MAX + 1)) + "\n",
          "maximum est", str(EPISODE_MISSIONS_MAX))
    refus(v, "deux fois le meme nom", BASE + BASE.replace("rang 4", "rang 5"), "existe déjà")
    refus(v, "le meme heros et le meme rang", BASE + BASE.replace("[un_episode]", "[autre]"), "déjà pris")
    refus(v, "une mission dans deux episodes", BASE + "missions panneau_ecole\n"
          + BASE.replace("[un_episode]", "[autre]").replace("rang 4", "rang 5") + "missions panneau_ecole\n",
          "panneau_ecole", "un seul épisode")


def test_les_vrais_episodes_sont_valides(v):
    """Les 14 episodes de la premiere version (puis 17 avec les episodes 7, 8 et 9 de l'eleve) (docs/v2/08, question 3) et l'episode d'essai du moteur."""
    attendu = {"eleve": 9, "gendarme": 2, "educatrice": 3, "rouxy": 3}
    vrais = [e for e in TOUS if not e.nom.startswith("essai")]
    par_heros = {}
    for e in vrais:
        par_heros.setdefault(e.heros, []).append(e)
    v.verifier("14 vrais episodes, et un episode d'essai", (len(vrais), len(TOUS) - len(vrais)), (17, 1))   # episode 9 : « Un coup de main » (17 vrais) ; jalon 6 : + les episodes 7 et 8 de l eleve   # T85 : l'essai de la fin est retire
    v.verifier("combien par aventure", {h: len(x) for h, x in par_heros.items()}, attendu)
    for h, liste in sorted(par_heros.items()):
        v.verifier(f"{h} : les rangs se suivent a partir de 1", sorted(e.rang for e in liste),
                   list(range(1, len(liste) + 1)))
    v.verifier("les titres du gendarme (docs/v2/21)", [e.titre for e in sorted(par_heros["gendarme"], key=lambda x: x.rang)],
               ["Premier jour", "La porte forcée"])
    v.verifier("les titres de Rouxy (docs/v2/23)", [e.titre for e in sorted(par_heros["rouxy"], key=lambda x: x.rang)],
               ["La truffe au vent", "Le gant de | la factrice", "Moustache"])
    for e in TOUS:
        textes = [t for t, _ in e.titre_lignes] + [e.saison]
        v.verifier(f"{e.nom} : chaque ligne tient en 18 caracteres", max(len(t) for t in textes) <= 18, True)
        v.verifier(f"{e.nom} : son numero reste dans son aventure",
                   e.numero // EPISODE_RANGS_MAX, e.heros_numero)
    # Finitions (26 nov. 2026) : un titre d'episode de l'eleve est court, sans « jour », et son badge (el_epNN) porte le MEME nom
    badges = dict(re.findall(r"^(el_ep\d\d)\s+badge\s+\S+\s+eleve\s*:\s*(.+?)\s*$",
                             open(os.path.join(DONNEES, "collection", "objets.txt"), encoding="utf-8").read(), re.M))
    for e in sorted(par_heros["eleve"], key=lambda x: x.rang):
        titre = " ".join(e.titre.replace("|", " ").split())
        v.verifier(f"eleve {e.rang} : titre de 16 caracteres au plus, sans « jour »", (len(titre) <= 16, "jour" in titre.lower()), (True, False))
        v.verifier(f"eleve {e.rang} : le badge de l'episode porte le titre", badges.get(f"el_ep{e.rang:02d}"), titre)
    v.verifier("l'episode d'essai a bien deux missions", len(ESSAI.missions), 2)
    v.verifier("... dans un ordre qui n'est pas celui des numeros", M1 > M2, True)


def test_la_table_fabriquee_est_dans_la_cartouche(v):
    """TableEpisodes de la cartouche = ce que l'outil lit : EPISODE_TAILLE octets par numero, en banque BANQUE_EPISODES."""
    sym = lire_symboles()
    with open(os.path.join(RACINE, "gendarme.gbc"), "rb") as f:
        rom = f.read()
    banque, adr = sym["TableEpisodes"]
    banque_voulue = lire_constantes(os.path.join(SRC, "materiel.inc"), r"BANQUE_EPISODES")["BANQUE_EPISODES"]
    v.verifier("la table est dans la banque des episodes", banque, banque_voulue)
    base = banque * 0x4000 + (adr - 0x4000)
    e = base + EPISODE_TAILLE * EP_ESSAI
    v.verifier("nombre de missions de l'episode d'essai", rom[e + EPI_NB_MISSIONS], 2)
    v.verifier("ses missions, dans l'ordre, puis les places vides",
               list(rom[e + EPI_MISSIONS:e + EPI_MISSIONS + EPISODE_MISSIONS_MAX]),
               [M1, M2] + [MISSION_AUCUNE] * (EPISODE_MISSIONS_MAX - 2))
    v.verifier("la table fait NB_EPISODES entrees", sym["TableEpisodesFin"][1] - adr, NB_EPISODES * EPISODE_TAILLE)
    v.verifier("une case sans episode est a zero",
               list(rom[base + EPISODE_TAILLE * 2:base + EPISODE_TAILLE * 3]), [0] * EPISODE_TAILLE)
    separateur = bytes((episodes.TXT_LIGNE,))      # le code « nouvelle ligne » de la police, lu dans l'outil
    for quoi, place, texte in (("titre", EPI_TITRE, separateur.join(oc for _, oc in ESSAI.titre_lignes)),
                               ("saison", EPI_SAISON, ESSAI.saison_octets)):
        ptr = rom[e + place] | rom[e + place + 1] << 8
        debut = banque * 0x4000 + (ptr - 0x4000)
        v.verifier(f"le {quoi} : octets de la police puis 0", bytes(rom[debut:debut + len(texte) + 1]), texte + b"\x00")


# ------------------------------------------------------------------ la machine (PyBoy)
def etat_episode(jeu):
    return {"en_cours": jeu.lire("wEpisodeEnCours"), "etape": jeu.lire("wEpisodeEtape"),
            "attendue": jeu.lire("wEpisodeAttendue")}


def termines(jeu):
    adr = jeu.adresse("wEpisodesTermines")
    return list(jeu.pb.memory[adr:adr + EPISODES_OCTETS])


def bits_du_rang(rang):
    """Les EPISODES_OCTETS octets attendus quand l'episode de ce rang est le seul termine."""
    out = [0] * EPISODES_OCTETS
    out[(rang - 1) // 8] |= 1 << ((rang - 1) % 8)
    return out


def test_au_demarrage_aucun_episode(v):
    jeu = demarrer()
    v.verifier("aucun episode en cours, rien d'attendu", etat_episode(jeu),
               {"en_cours": EPISODE_AUCUN, "etape": 0, "attendue": MISSION_AUCUNE})
    v.verifier("aucun episode termine", termines(jeu), [0] * EPISODES_OCTETS)
    jeu.fin()


def test_episode_entre_dans_l_episode(v):
    e = tm.essai(SC_EPISODE, EP_ESSAI, SC_FIN)
    jeu = e.jeu
    jeu.attendre(20)
    v.verifier("l'episode d'essai est en cours ; il attend sa premiere mission", etat_episode(jeu),
               {"en_cours": EP_ESSAI, "etape": 0, "attendue": M1})
    v.verifier("rien n'est termine, rien n'est affiche", (termines(jeu), jeu.lire("hEtat")),
               ([0] * EPISODES_OCTETS, ETAT_EXPLORATION))
    e.fin()


def test_episode_refuse_un_numero_sans_episode(v):
    """Un numero trop grand, une case vide de la table, un episode d'une autre aventure : rien ne change."""
    vide = 2                                        # gendarme rang 3 : pas encore ecrit
    autre = EPISODE_RANGS_MAX                       # le premier rang de l'aventure suivante (l'eleve)
    for nom, n in (("numero trop grand", NB_EPISODES), ("case vide de la table", vide),
                   ("autre aventure que le personnage joue", autre)):
        e = tm.essai(SC_EPISODE, n, SC_FIN)
        jeu = e.jeu
        jeu.attendre(20)
        v.verifier(f"{nom} : aucun episode en cours", etat_episode(jeu),
                   {"en_cours": EPISODE_AUCUN, "etape": 0, "attendue": MISSION_AUCUNE})
        e.fin()


def test_fin_episode_hors_episode_ne_fait_rien(v):
    e = tm.essai(SC_FINEPISODE, SC_FIN)
    jeu = e.jeu
    jeu.attendre(20)
    v.verifier("rien n'est termine", termines(jeu), [0] * EPISODES_OCTETS)
    v.verifier("le script continue quand meme", jeu.lire("hEtat"), ETAT_EXPLORATION)
    e.fin()


def fermer_la_fin_d_episode(jeu):
    """T36 : attend l'ecran de fin d'episode a l'attente de A (etat et phase lus dans le jeu), puis tape A."""
    ece = lire_constantes(os.path.join(SRC, "episode.asm"), r"ECE_ATTENTE|ECE_GARDE")
    for _ in range(1800):
        if jeu.lire("hEtat") == _ETATS["ETAT_FIN_EPISODE"] and jeu.lire("wEcPhase") == ece["ECE_ATTENTE"]:
            break
        taper_si_coffre(jeu)     # T46 : chaque mission finie ouvre un coffre, on le ferme au passage
        jeu.pb.tick(1)
    else:
        raise AssertionError("l'ecran de fin d'episode n'est pas arrive a l'attente de A")
    jeu.attendre(ece["ECE_GARDE"] + 4)
    jeu.tenir("a", 3)


def test_l_episode_d_essai_se_deroule_en_entier(v):
    """Les deux missions dans l'ordre de la table, puis `fin_episode` : l'episode est marque termine.
    `episode N` est rejoue entre les missions : la commande reprend l'episode et recalcule ou l'on en est."""
    e = tm.essai(SC_EPISODE, EP_ESSAI, SC_MISSION, M1, SC_FINMISSION,
                 SC_EPISODE, EP_ESSAI, SC_MISSION, M2, SC_FINMISSION,
                 SC_EPISODE, EP_ESSAI, SC_FINEPISODE, SC_FIN)
    jeu = e.jeu
    assert tm.attendre_ecran(jeu, tm.FM_ETOILES), "le premier ecran de fin de mission n'est pas arrive"
    v.verifier("1re mission finie : l'episode attend encore la premiere (pas encore recalcule)",
               etat_episode(jeu), {"en_cours": EP_ESSAI, "etape": 0, "attendue": M1})
    tm.fermer_l_ecran(jeu)
    assert tm.attendre_ecran(jeu, tm.FM_ETOILES), "le second ecran de fin de mission n'est pas arrive"
    v.verifier("l'episode a avance d'un cran et attend sa seconde mission",
               etat_episode(jeu), {"en_cours": EP_ESSAI, "etape": 1, "attendue": M2})
    v.verifier("toujours rien de termine", termines(jeu), [0] * EPISODES_OCTETS)
    tm.fermer_l_ecran(jeu)
    fermer_la_fin_d_episode(jeu)                    # T36 : `fin_episode` montre maintenant son ecran
    assert tm.attendre_exploration(jeu), "le script n'est pas revenu a l'exploration"
    v.verifier("les deux missions sont finies",
               [tm.lire_tab(jeu, "wMissionEtapes", M1), tm.lire_tab(jeu, "wMissionEtapes", M2)],
               [MISSION_FINIE, MISSION_FINIE])
    v.verifier("l'episode est marque termine (le bit de son rang)", termines(jeu), bits_du_rang(ESSAI.rang))
    v.verifier("plus d'episode en cours", etat_episode(jeu),
               {"en_cours": EPISODE_AUCUN, "etape": 0, "attendue": MISSION_AUCUNE})
    e.fin()


def jamais_d_ecran_de_fin(jeu, limite=600):
    """Attend le retour a l'exploration ; rend True si ni l'ecran de fin de mission, ni le coffre, ni l'ecran de fin d'episode
    ne se sont montres pendant ce temps."""
    interdits = {_ETATS["ETAT_FIN_MISSION"], _ETATS["ETAT_COFFRE"], _ETATS["ETAT_FIN_EPISODE"]}
    for _ in range(limite):
        e = jeu.lire("hEtat")
        if e in interdits:
            return False
        if e == ETAT_EXPLORATION:
            return True
        jeu.pb.tick(1)
    raise AssertionError(f"le script ne revient pas a l'exploration (etat {jeu.lire('hEtat')})")


def test_l_ordre_des_missions_n_est_plus_impose(v):
    """M1 : la seconde mission de la liste, proposee la premiere, COMMENCE et se finit (ecran de fin, coffre) ; la premiere ensuite aussi ;
    puis `fin_episode` marque l'episode termine. Avant M1 (T66) la seconde etait refusee sans bruit."""
    e = tm.essai(SC_EPISODE, EP_ESSAI, SC_MISSION, M2, SC_FINMISSION,
                 SC_EPISODE, EP_ESSAI, SC_MISSION, M1, SC_FINMISSION,
                 SC_EPISODE, EP_ESSAI, SC_FINEPISODE, SC_FIN)
    jeu = e.jeu
    assert tm.attendre_ecran(jeu, tm.FM_ETOILES), "la seconde mission, proposee la premiere, n'a pas ete jouee : son ecran de fin n'est pas arrive"
    v.verifier("la seconde mission de la liste est finie la premiere", tm.lire_tab(jeu, "wMissionEtapes", M2), MISSION_FINIE)
    v.verifier("la premiere n'est pas commencee", tm.lire_tab(jeu, "wMissionEtapes", M1), 0)
    tm.fermer_l_ecran(jeu)
    assert tm.attendre_ecran(jeu, tm.FM_ETOILES), "la premiere mission, proposee en second, n'a pas ete jouee"
    v.verifier("l'episode attend encore sa premiere mission tant que `episode` ne l'a pas recalcule : plus aucune porte fermee",
               etat_episode(jeu)["en_cours"], EP_ESSAI)
    tm.fermer_l_ecran(jeu)
    fermer_la_fin_d_episode(jeu)
    assert tm.attendre_exploration(jeu), "le script n'est pas revenu a l'exploration"
    v.verifier("les deux missions sont finies, dans l'ordre inverse",
               [tm.lire_tab(jeu, "wMissionEtapes", M1), tm.lire_tab(jeu, "wMissionEtapes", M2)], [MISSION_FINIE, MISSION_FINIE])
    v.verifier("l'episode est marque termine", termines(jeu), bits_du_rang(ESSAI.rang))
    e.fin()


def test_fin_episode_refuse_encore_quand_une_mission_reste_a_faire(v):
    """M1 : l'ordre est libre, mais on ne TERMINE pas un episode en sautant une mission : la marque reste a zero."""
    e = tm.essai(SC_EPISODE, EP_ESSAI, SC_MISSION, M2, SC_FINMISSION,
                 SC_EPISODE, EP_ESSAI, SC_FINEPISODE, SC_FIN)
    jeu = e.jeu
    assert tm.attendre_ecran(jeu, tm.FM_ETOILES), "l'ecran de fin de la mission n'est pas arrive"
    tm.fermer_l_ecran(jeu)
    assert tm.attendre_exploration(jeu), "le script n'est pas revenu a l'exploration"
    v.verifier("la mission est finie", tm.lire_tab(jeu, "wMissionEtapes", M2), MISSION_FINIE)
    v.verifier("l'episode n'est PAS termine (la premiere mission reste a faire)", termines(jeu), [0] * EPISODES_OCTETS)
    v.verifier("il est toujours en cours et attend la mission qui reste", etat_episode(jeu),
               {"en_cours": EP_ESSAI, "etape": 0, "attendue": M1})
    e.fin()


def test_la_fin_gagnee_ne_se_rebaisse_jamais(v):
    """M1 : EpisodeRecalculer baissait DR_ELEVE_AVENTURE_FINIE (T81) tant qu'un episode avec des missions restait a jouer : la fin gagnee se perdait
    des la mission suivante. Le moteur ne baisse plus jamais ce drapeau : on le leve, on recalcule dans un episode inacheve, il reste leve."""
    import test_drapeaux as td
    jeu = demarrer()
    jeu.pb.memory[jeu.adresse("wHerosJoue")] = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_ELEVE")["HEROS_ELEVE"]
    n = td.DR["DR_ELEVE_AVENTURE_FINIE"]
    td.fixer(jeu, n)
    jeu.pb.memory[jeu.adresse("wEpisodeEnCours")] = constante_fabriquee("EP_ELEVE_02_LA_VEILLE")
    avant = td.leve(jeu, n)
    v.verifier("avant : la fin est gagnee", avant, True)
    appeler(jeu, "EpisodeMettreAJour")
    v.verifier("apres un recalcul dans un episode qui a des missions a jouer : elle reste gagnee", td.leve(jeu, n), True)
    jeu.fin()


def jamais_d_ecran_de_fin(jeu, limite=600):
    """Attend le retour a l'exploration ; rend True si ni l'ecran de fin de mission, ni le coffre, ni l'ecran de fin d'episode
    ne se sont montres pendant ce temps."""
    interdits = {_ETATS["ETAT_FIN_MISSION"], _ETATS["ETAT_COFFRE"], _ETATS["ETAT_FIN_EPISODE"]}
    for _ in range(limite):
        e = jeu.lire("hEtat")
        if e in interdits:
            return False
        if e == ETAT_EXPLORATION:
            return True
        jeu.pb.tick(1)
    raise AssertionError(f"le script ne revient pas a l'exploration (etat {jeu.lire('hEtat')})")


def test_une_mission_commence_meme_quand_l_episode_en_attend_une_autre(v):
    """Par le script (CmdMission) : la seconde mission de la liste demarre alors que l'episode en cours attend la premiere ; et une mission
    finie qu'on rejoue (wRejouerMission) demarre aussi. M1 : plus aucun refus « pas son tour »."""
    for rejeu in (False, True):
        e = tc.essai_habitant(tm.octets(SC_EPISODE, EP_ESSAI, SC_MISSION, M2, SC_FIN))     # le script n'a pas encore commence
        jeu = e.jeu
        if rejeu:
            jeu.pb.memory[jeu.adresse("wMissionEtapes") + M2] = MISSION_FINIE              # deja finie ...
            jeu.pb.memory[jeu.adresse("wRejouerMission")] = M2                             # ... et on la rejoue
        ts.appuyer_a(jeu)
        jamais_d_ecran_de_fin(jeu)
        v.verifier("on la rejoue : elle demarre" if rejeu else "on ne la rejoue pas : elle demarre quand meme",
                   (jeu.lire("wMissionEnCours"), jeu.lire("wEpisodeEnCours")), (M2, EP_ESSAI))
        e.fin()
