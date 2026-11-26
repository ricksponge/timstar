"""T25 : le socle du jalon 2 : les etats, les commandes de script, les points d'accroche et les banques reserves
d'avance. Rien ne change pour le joueur : les 7 nouveaux etats rendent la main tout de suite, les nouvelles commandes
lisent leur parametre et passent a la suite, les points d'accroche sont vides.
Les numeros sont LUS dans src/ (materiel.inc, script.inc), jamais recopies ici ; seuls les NOMS des routines le sont."""
import os

from outils import Jeu, RACINE, ROM, lire_constantes, lire_symboles
import test_scripts as ts

SRC = os.path.join(RACINE, "src")
ETATS = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+")
SC = lire_constantes(os.path.join(SRC, "script.inc"), r"SC_[A-Z]+")
BANQUES = lire_constantes(os.path.join(SRC, "materiel.inc"), r"BANQUE_[A-Z_]+")

# la routine de chaque etat (le nom d'une routine n'est pas un numero)
ROUTINES_ETATS = {
    "ETAT_EXPLORATION": "EtatExploration", "ETAT_DIALOGUE": "EtatDialogue", "ETAT_TRANSITION": "EtatTransition",
    "ETAT_SCRIPT": "EtatScript", "ETAT_CARNET": "EtatCarnet", "ETAT_FIN_MISSION": "EtatFinMission",
    "ETAT_TITRE": "EtatTitre", "ETAT_CHOIX": "EtatChoix", "ETAT_PRENOM": "EtatPrenom", "ETAT_COFFRE": "EtatCoffre",
    "ETAT_CARTON": "EtatCarton", "ETAT_FIN_EPISODE": "EtatFinEpisode", "ETAT_MINIJEU": "EtatMiniJeu",
}
# Les etats reserves par T25 dont la routine est ENCORE VIDE. Un ticket qui ecrit la sienne retire son etat
# de cette liste et met son propre test a la place (T32 : ETAT_TITRE, voir test_titre.py ; T33 : ETAT_CHOIX, voir test_choix_heros.py ;
# T45 : ETAT_COFFRE, voir test_coffre.py).
NOUVEAUX = ["ETAT_PRENOM", "ETAT_MINIJEU"]   # T33 : ETAT_CHOIX (test_choix_heros.py) ; T36 : ETAT_CARTON et ETAT_FIN_EPISODE (test_episode_ecrans.py)
# les commandes reservees par T25 : avec un octet de parametre, ou sans
COMMANDES_AVEC_PARAMETRE = {"SC_EPISODE": "CmdEpisode", "SC_COFFRE": "CmdCoffre", "SC_MINIJEU": "CmdMiniJeu",
                            "SC_SON": "CmdSon", "SC_MUSIQUE": "CmdMusique", "SC_MOMENT": "CmdMoment", "SC_SAISON": "CmdSaison"}
COMMANDES_SANS_PARAMETRE = {"SC_CARTON": "CmdCarton", "SC_FINEPISODE": "CmdFinEpisode",
                            # T81 : les trois commandes de la fin du jeu (jouees par test_fin_jeu.py)
                            "SC_EPISODESUIVANT": "CmdEpisodeSuivant", "SC_LETTRE": "CmdLettre", "SC_TRESOR": "CmdTresor"}
# les points d'accroche et les routines vides : toutes en banque 0 (un saut de table ou un appel de la banque 1
# ne change pas de banque)
ACCROCHES = ["SonImage", "SauverFinMission", "CoffreFinMission", "TempsDeJeuImage", "EtatDeDepart",
             "InitHeros", "InitAccueil", "InitEpisode", "InitChangement", "InitCoffre", "InitCollection",
             "InitCroisements", "InitTemps", "InitMiniJeux", "InitSon"] + ["CarnetDecouvertes", "CarnetPage3", "CarnetPage4", "CarnetPage6"]   # CARNET3 : pages 1, 2 et 5 retirees ; la page 1 est Decouvertes


def octets_rom0(adresse, n):
    """Les octets de la banque 0 lus dans le FICHIER de la cartouche. (Pas dans PyBoy : sous $0100 il rend le
    programme de demarrage de la console, et le linker range de petites routines dans ce creux.)"""
    with open(ROM, "rb") as f:
        return list(f.read()[adresse:adresse + n])


def test_les_treize_etats_sont_dans_la_table(v):
    """Chaque ETAT_ a sa ligne dans TableEtats, vers la bonne routine (les ASSERT de boucle.asm le disent deja a
    l'assemblage ; ici on le relit dans la cartouche)."""
    sym = lire_symboles()
    nb = ETATS["ETAT_NB"]
    v.verifier("13 etats : 6 du jalon 1 + 7 reserves", nb, 13)
    v.verifier("tous les etats ont une routine connue", sorted(n for n in ETATS if n != "ETAT_NB"), sorted(ROUTINES_ETATS))
    v.verifier("les numeros se suivent de 0 a ETAT_NB - 1", sorted(ETATS[n] for n in ROUTINES_ETATS), list(range(nb)))
    table = sym["TableEtats"][1]
    lu = octets_rom0(table, 2 * nb)
    for nom, routine in ROUTINES_ETATS.items():
        n = ETATS[nom]
        adresse = lu[2 * n] | (lu[2 * n + 1] << 8)
        v.verifier(f"{nom} ({n}) : la table pointe vers {routine}", adresse, sym[routine][1])


def test_les_nouveaux_etats_encore_vides_rendent_la_main_sans_rien_faire(v):
    """On pose l'etat en memoire : le jeu continue de tourner, l'etat ne change pas, aucun ecran ne s'ouvre, l'image
    ne bouge pas ; on revient a l'exploration et le gendarme remarche."""
    for nom in NOUVEAUX:
        jeu = Jeu()
        jeu.attendre(180)
        avant = jeu.pb.screen.image.convert("RGB").tobytes()
        x0 = jeu.position()[0]
        jeu.pb.memory[jeu.adresse("hEtat")] = ETATS[nom]
        jeu.attendre(30)
        v.verifier(f"{nom} : l'etat reste", jeu.lire("hEtat"), ETATS[nom])
        v.verifier(f"{nom} : ni boite ni carnet", (jeu.lire("hBoite"), jeu.lire("hCarnet")), (0, 0))
        v.verifier(f"{nom} : l'image est celle d'avant, pixel pour pixel",
                   jeu.pb.screen.image.convert("RGB").tobytes() == avant, True)
        jeu.pb.memory[jeu.adresse("hEtat")] = ETATS["ETAT_EXPLORATION"]
        jeu.tenir("right", 12)
        v.verifier(f"{nom} : de retour en exploration, le gendarme marche", jeu.position()[0] > x0, True)
        jeu.fin()


def test_les_points_d_accroche_et_les_routines_vides_sont_en_banque_0(v):
    sym = lire_symboles()
    for nom in ACCROCHES + list(ROUTINES_ETATS.values()):
        v.verifier(f"{nom} existe, en banque 0", sym.get(nom, (None,))[0], 0)


def test_la_table_des_commandes_pointe_vers_les_routines_reservees(v):
    sym = lire_symboles()
    table = sym["TableCommandes"][1]
    lu = octets_rom0(table, 2 * SC["SC_NB"])
    for nom, routine in {**COMMANDES_AVEC_PARAMETRE, **COMMANDES_SANS_PARAMETRE}.items():
        n = SC[nom]
        v.verifier(f"{nom} ({n}) : la table pointe vers {routine}", lu[2 * n] | (lu[2 * n + 1] << 8), sym[routine][1])
    v.verifier("T100 : SC_DONNEROBJET (28) : la table pointe vers CmdDonnerObjet",
               lu[2 * SC["SC_DONNEROBJET"]] | (lu[2 * SC["SC_DONNEROBJET"] + 1] << 8), sym["CmdDonnerObjet"][1])
    v.verifier("toutes les commandes sont dans la table (SC_NB)", SC["SC_NB"], 30)


def test_les_commandes_reservees_lisent_leur_parametre_et_passent_a_la_suite(v):
    """Un script qui les utilise toutes puis parle. Le parametre vaut 0 : si une commande ne le lisait pas, le
    script l'executerait comme la commande `fin` (numero 0) et s'arreterait avant le texte ; si elle en lisait trop,
    il se decalerait. Dans les deux cas le texte n'apparait pas."""
    script = []
    for nom in COMMANDES_AVEC_PARAMETRE:
        if nom == "SC_COFFRE":
            continue            # T46 : `coffre 0` ouvre le coffre cache 0 (voir test_coffre_branchement.py)
        script += [SC[nom], ts.SC_FIN]
    # T36 : `carton` et `fin_episode` ne sont plus vides (apres `episode 0`, `carton` montre un ecran) : leurs tests sont
    # dans test_episode_ecrans.py. Ils restent dans COMMANDES_SANS_PARAMETRE pour la verification de la table.
    script += ts.dire("essai_court") + [ts.SC_FIN]
    e = ts.Essai([ts.th.entree(ts.th.P_HABITANT, 9, 12, script=ts.ADR_ESSAI)], {ts.ADR_ESSAI: script})
    ts.appuyer_a(e.jeu)
    e.jeu.attendre(60)
    v.verifier("le texte apres les 9 commandes s'affiche : etat script, boite ouverte",
               (ts.etat(e.jeu), e.jeu.lire("hBoite")), (ts.ETAT_SCRIPT, 1))
    ts.finir_script(e.jeu)
    v.verifier("le script finit : retour a l'exploration", ts.etat(e.jeu), ts.ETAT_EXPLORATION)
    e.fin()


def test_les_banques_reservees_sont_dans_la_cartouche(v):
    """Les numeros de banque des chantiers sont ceux de materiel.inc, distincts, et tiennent dans
    la cartouche de 1 Mo (banques 0 a 63 ; la banque 63 est la fin de cartouche, la 31 est libre)."""
    singles = {n: b for n, b in BANQUES.items() if not n.endswith(("_PREMIERE", "_DERNIERE"))}
    v.verifier("14 banques reservees (une par chantier de code, et 2 pour T65 : missions et scripts, suite)", len(singles), 14)
    v.verifier("distinctes", len(set(singles.values())), len(singles))
    v.verifier("toutes entre 2 et 62 (ni moteur, ni fin de cartouche)", all(2 <= b <= 62 for b in singles.values()), True)
    v.verifier("la suite des textes est derriere les banques 11 a 15", (BANQUES["BANQUE_TEXTES_SUITE_PREMIERE"], BANQUES["BANQUE_TEXTES_SUITE_DERNIERE"]), (16, 20))
