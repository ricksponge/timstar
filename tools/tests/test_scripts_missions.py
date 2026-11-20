"""T84 : un fichier de script par mission (donnees/scripts/*.asm), inclus tout seul par la fabrication.

 1. L'INCLUSION AUTOMATIQUE : on copie le jeu dans un dossier temporaire, on y depose un fichier de script bidon dans
    donnees/scripts/ (rien d'autre : aucune liste, aucune ligne de src/main.asm ou du Makefile), on lance `make` et on
    verifie que son etiquette est dans le .sym, dans la banque des scripts. On le retire : l'etiquette disparait.
 2. Les REFUS, en francais, avec le fichier et la ligne : code machine, banque 0, etiquette prise deux fois, section sans nom.
 3. La banque PLEINE : le message de rgblink est suivi de la marche a suivre pour l'auteur de contenu.
 4. Le jeu normal : « Le panneau tombe » (mission d'essai) vient bien de donnees/scripts/, en banque 9 ; les outils
    (missions.py, drapeaux.py) y voient les etiquettes Script_xxx.
La mission d'essai se JOUE aux vraies touches dans test_missions.py (elle est rebranchee sur Script_PanneauNadia/Sophie).
"""
import atexit
import os
import shutil
import subprocess
import sys
import tempfile

from outils import RACINE, lire_constantes, lire_symboles

sys.path.insert(0, os.path.join(RACINE, "tools"))
import dessins  # noqa: E402
import scripts_missions  # noqa: E402

MATERIEL = os.path.join(RACINE, "src", "script.inc")   # BANQUE_SCRIPTS est defini la
SECTION = 'SECTION "{nom}", ROMX, BANK[BANQUE_SCRIPTS]\n\n'
BIDON = SECTION.format(nom="ScriptsBidonT84") + "Script_BidonT84Habitant:\n    fin\n"


def _copie():
    """Une copie du jeu (src, donnees, tools, Makefile) dans un dossier qui disparait a la fin."""
    tmp = tempfile.mkdtemp(prefix="t84-")
    atexit.register(shutil.rmtree, tmp, True)
    for nom in ("src", "donnees", "tools", "Makefile"):
        a, b = os.path.join(RACINE, nom), os.path.join(tmp, nom)
        if os.path.isdir(a):
            shutil.copytree(a, b, ignore=shutil.ignore_patterns("__pycache__", "tests"))
        else:
            shutil.copy(a, b)
    return tmp


def _make(tmp):
    p = subprocess.run(["make"], cwd=tmp, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def _ecrire(tmp, nom, texte):
    chemin = os.path.join(tmp, "donnees", "scripts", nom)
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)
    return chemin


def _sym(tmp):
    return lire_symboles(os.path.join(tmp, "build", "gendarme.sym"))


def test_un_fichier_depose_dans_donnees_scripts_est_inclus_sans_toucher_aucune_liste(v):
    banque = lire_constantes(MATERIEL, r"BANQUE_SCRIPTS")["BANQUE_SCRIPTS"]
    tmp = _copie()
    code, sortie = _make(tmp)
    v.verifier("la copie du jeu se fabrique", code, 0)
    if code:
        print(sortie[-1500:])
    avant = _sym(tmp) if code == 0 else {}
    v.verifier("avant : pas d'etiquette bidon", "Script_BidonT84Habitant" in avant, False)
    v.verifier("avant : la mission d'essai (donnees/scripts/mission_essai.asm) est la, banque des scripts",
               avant.get("Script_PanneauNadia", (None,))[0], banque)

    _ecrire(tmp, "bidon_t84.asm", BIDON)          # LE SEUL geste : deposer un fichier
    code, sortie = _make(tmp)
    v.verifier("un fichier depose : make reussit", code, 0)
    if code:
        print(sortie[-1500:])
    s = _sym(tmp)
    v.verifier("son etiquette est dans le .sym, en banque des scripts", s.get("Script_BidonT84Habitant", (None,))[0], banque)

    # deux fichiers qui prennent la meme etiquette : refus clair, avec les deux fichiers
    _ecrire(tmp, "bidon2_t84.asm", SECTION.format(nom="ScriptsBidon2T84") + "Script_BidonT84Habitant:\n    fin\n")
    code, sortie = _make(tmp)
    v.verifier("meme etiquette dans deux fichiers : make refuse", code != 0, True)
    v.verifier("le message dit l'etiquette, les deux fichiers et la ligne",
               all(t in sortie for t in ("Script_BidonT84Habitant", "bidon2_t84.asm", "bidon_t84.asm", "existe déjà")), True)
    os.remove(os.path.join(tmp, "donnees", "scripts", "bidon2_t84.asm"))

    # une banque pleine : le message de rgblink est suivi de la marche a suivre
    _ecrire(tmp, "gros_t84.asm", SECTION.format(nom="ScriptsGrosT84") + "Script_GrosT84:\n    ds 16000\n    fin\n")
    code, sortie = _make(tmp)
    v.verifier("une banque qui deborde : make refuse", code != 0, True)
    v.verifier("le message dit quoi ecrire a la place (BANQUE_SCRIPTS_SUITE) et ou lire",
               all(t in sortie for t in ("Unable to place", "BANQUE_SCRIPTS_SUITE", "LISEZMOI.md")), True)
    os.remove(os.path.join(tmp, "donnees", "scripts", "gros_t84.asm"))

    # on le retire : l'etiquette disparait (un fichier retire ne laisse rien derriere lui)
    os.remove(os.path.join(tmp, "donnees", "scripts", "bidon_t84.asm"))
    code, sortie = _make(tmp)
    v.verifier("fichier retire : make reussit", code, 0)
    if code:
        print(sortie[-1500:])
    v.verifier("fichier retire : l'etiquette n'est plus dans le .sym", "Script_BidonT84Habitant" in _sym(tmp), False)


def _refuse(tmp, texte, src=None):
    """Controle un dossier donnees/scripts/ de plus (sans emulateur ni make). Rend le message d'erreur, ou '' si accepte."""
    donnees = os.path.join(tmp, "donnees")
    os.makedirs(os.path.join(donnees, "scripts"), exist_ok=True)
    for f in os.listdir(os.path.join(donnees, "scripts")):
        os.remove(os.path.join(donnees, "scripts", f))
    for nom, t in texte.items():
        with open(os.path.join(donnees, "scripts", nom), "w", encoding="utf-8") as f:
            f.write(t)
    try:
        scripts_missions.controler(donnees, src)
    except dessins.ErreurDessin as e:
        return str(e).replace("\\", "/")
    return ""


def test_les_fichiers_faux_sont_refuses_en_francais_avec_le_fichier_et_la_ligne(v):
    with tempfile.TemporaryDirectory(prefix="t84-r-") as tmp:
        ok = SECTION.format(nom="ScriptsA") + "Script_A:\n    dire TEXTE_X\n    fin\n"
        v.verifier("un fichier correct est accepte", _refuse(tmp, {"a.asm": ok}), "")
        m = _refuse(tmp, {"a.asm": ok.replace("    fin", "    ld a, 1\n    fin")})
        v.verifier("code machine : refuse, avec fichier et ligne", ("a.asm ligne 5" in m, "code machine" in m), (True, True))
        m = _refuse(tmp, {"a.asm": ok.replace("ROMX, BANK[BANQUE_SCRIPTS]", "ROM0")})
        v.verifier("banque 0 : refuse", ("jamais en banque 0" in m, "a.asm ligne 1" in m), (True, True))
        m = _refuse(tmp, {"a.asm": ok.replace("BANQUE_SCRIPTS]", "BANQUE_TEXTES]")})
        v.verifier("une autre banque que les scripts : refuse", "jamais en banque 0" in m, True)
        m = _refuse(tmp, {"a.asm": "Script_A:\n    fin\n"})
        v.verifier("etiquette avant toute SECTION : refuse", "avant toute ligne SECTION" in m, True)
        m = _refuse(tmp, {"a.asm": "; rien\n"})
        v.verifier("aucune SECTION : refuse", "aucune ligne SECTION" in m, True)
        m = _refuse(tmp, {"a.asm": ok.replace("Script_A:", "Habitant:")})
        v.verifier("etiquette sans Script_ : refuse", "Script_" in m and "Habitant" in m, True)
        m = _refuse(tmp, {"a.asm": ok, "b.asm": ok.replace("ScriptsA", "ScriptsB")})
        v.verifier("meme etiquette dans deux fichiers : refuse, avec les deux", ("a.asm ligne 3" in m, "b.asm" in m), (True, True))
        m = _refuse(tmp, {"a.asm": ok, "b.asm": ok.replace("Script_A:", "Script_B:")})
        v.verifier("meme nom de SECTION dans deux fichiers : refuse", "déjà pris par" in m, True)
        m = _refuse(tmp, {"a.asm": ok.replace("Script_A:", "Script_Bourg01Habitant:")}, os.path.join(RACINE, "src"))
        v.verifier("etiquette deja ecrite dans src/ : refuse", ("src/scripts_bourg.asm" in m, "existe déjà" in m), (True, True))


def test_dans_le_jeu_normal_la_mission_d_essai_vient_de_donnees_scripts(v):
    banque = lire_constantes(MATERIEL, r"BANQUE_SCRIPTS")["BANQUE_SCRIPTS"]
    v.verifier("le fichier est dans donnees/scripts/", os.path.isfile(os.path.join(RACINE, "donnees", "scripts", "mission_essai.asm")), True)
    v.verifier("il n'est plus dans src/", os.path.exists(os.path.join(RACINE, "src", "scripts_mission_essai.asm")), False)
    s = lire_symboles()
    v.verifier("Script_PanneauNadia est dans le .sym, en banque des scripts", s["Script_PanneauNadia"][0], banque)
    v.verifier("Script_PanneauSophie est dans le .sym, en banque des scripts", s["Script_PanneauSophie"][0], banque)
    with open(os.path.join(RACINE, "build", "donnees", "scripts_missions.inc"), encoding="utf-8") as f:
        inc = f.read()
    v.verifier("le fichier fabrique inclut mission_essai.asm", 'INCLUDE "donnees/scripts/mission_essai.asm"' in inc, True)
    with open(os.path.join(RACINE, "src", "main.asm"), encoding="utf-8") as f:
        main = f.read()
    v.verifier("src/main.asm n'a qu'UNE ligne pour tous les scripts de mission (pas de liste de fichiers)",
               (main.count("scripts_missions.inc"), "mission_essai" in main), (1, False))


def test_les_outils_voient_les_scripts_de_donnees_scripts(v):
    import missions
    connus = missions._scripts_connus(os.path.join(RACINE, "src"), os.path.join(RACINE, "donnees", "scripts"))
    v.verifier("missions.py voit Script_PanneauNadia (dans donnees/scripts/)", "Script_PanneauNadia" in connus, True)
    v.verifier("missions.py voit toujours Script_Bourg01Habitant (dans src/)", "Script_Bourg01Habitant" in connus, True)
    sans = missions._scripts_connus(os.path.join(RACINE, "src"))
    v.verifier("sans le dossier de scripts, Script_PanneauNadia est inconnu (la preuve que le deuxieme dossier compte)",
               "Script_PanneauNadia" in sans, False)
    import drapeaux
    with tempfile.TemporaryDirectory(prefix="t84-d-") as tmp:
        os.makedirs(os.path.join(tmp, "scripts"))
        with open(os.path.join(tmp, "scripts", "x.asm"), "w", encoding="utf-8") as f:
            f.write(SECTION.format(nom="ScriptsX") + "Script_X:\n    poser DR_PAS_DECLARE_T84\n    fin\n")
        d = drapeaux.charger(os.path.join(RACINE, "donnees"))
        try:
            drapeaux.verifier_sources(d, os.path.join(RACINE, "src"), RACINE, os.path.join(tmp, "scripts"))
            msg = ""
        except dessins.ErreurDessin as e:
            msg = str(e)
        v.verifier("drapeaux.py refuse un DR_ inconnu ecrit dans un fichier de donnees/scripts/",
                   ("DR_PAS_DECLARE_T84" in msg, "x.asm" in msg.replace("\\", "/")), (True, True))


def test_la_mission_d_essai_se_joue_aux_vraies_touches_depuis_donnees_scripts(v):
    """« Le panneau tombe » : le script de Nadia est maintenant dans donnees/scripts/mission_essai.asm. On y va a pied, on lui parle
    avec A : la mission commence (etape 1 puis 2), sa phrase est a l'ecran (capture docs/captures/T84-nadia-mission-essai.png).
    La mission entiere (Sophie, les choix, l'ecran de fin) est jouee par test_missions.py (test_parcours_reel_*)."""
    import test_missions as tm
    jeu = tm.demarrer()
    tm.traverser(jeu, (136, 0), "up", tm.numero_ecran("BOURG_06"))
    tm.parler_a(jeu, 112, 88, 2)                       # brancher_l_essai + placer devant Nadia + touche A
    jeu.attendre(3)
    v.verifier("Nadia donne la mission : mission en cours, etape 1",
               (jeu.lire("wMissionEnCours"), jeu.lire("wMissionEtape")), (tm.M, 1))
    for _ in range(600):                               # on attend la boite de dialogue ouverte (pas un nombre d'images au jugé)
        if jeu.lire("hBoite") and jeu.lire("hEtat") == tm.ETAT_SCRIPT:
            break
        jeu.attendre(2)
    jeu.attendre(150)                                  # le texte s ecrit lettre apres lettre
    chemin = jeu.photo("T84-nadia-mission-essai")
    shutil.copy(chemin, os.path.join(RACINE, "docs", "captures", "T84-nadia-mission-essai.png"))
    tm.jouer_dialogue(jeu, [])
    jeu.attendre(5)
    v.verifier("apres le dialogue : etape 2 (aller voir Sophie), retour a l'exploration",
               (jeu.lire("wMissionEtape"), jeu.lire("hEtat")), (2, tm.ETAT_EXPLORATION))
    jeu.fin()
