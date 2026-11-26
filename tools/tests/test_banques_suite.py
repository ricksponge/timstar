"""T65 : les trois banques fixes sont elargies (textes, titres et textes de mission, scripts).

Avant : les textes tenaient dans les banques 11 a 15, les titres et textes des missions dans la banque 1 seule
(MISSIONS_BANQUE), les scripts dans la banque 9 seule (BANQUE_SCRIPTS). A 40 missions de la taille de « Le doudou perdu »
elles etaient pleines a 93 %, 97 % et 91 % (docs/v2/09-mesures-jalon-2.md, partie 9).
Maintenant :
 - textes : 11 a 15, puis 16 a 20 (BANQUE_TEXTES_SUITE_..., src/materiel.inc). Teste dans test_table_textes.py (un texte de la
   banque 16 et un texte de la banque 20 s'affichent).
 - titres et textes de mission : banque 1, puis BANQUE_MISSIONS_SUITE (32). L'adresse des textes d'une mission (MI_TEXTES) a son
   bit 15 leve quand ils sont en banque 32 (SUITE_DRAPEAU, src/materiel.inc) ; le moteur lit par MissionTextes (missions.asm).
 - scripts : banque 9, puis BANQUE_SCRIPTS_SUITE (33). L'adresse du script d'un personnage a son bit 15 leve quand il est en
   banque 33 ; EssayerParler (script.asm) retire le bit et lance le script dans la bonne banque.

Ce fichier :
 1. les numeros (lus a la source) ; 2. l'outil qui range les missions (sans emulateur) ;
 3. une CARTOUCHE D'ESSAI (copie du depot assemblee a part) ou la place de la banque 1 est reduite : les missions 'doudou_perdu'
    et 'derniere_place' tombent en banque 32, et un script ecrit dans la banque 33 est donne a un habitant. On verifie que
    l'ecran de fin, le carnet et l'ecran des episodes montrent exactement les memes textes qu'avec le jeu normal (ou tout est en
    banque 1), et que le script de la banque 33 se joue pour de vrai (on lui parle, il dit sa phrase).
"""
import atexit
import os
import re
import shutil
import subprocess
import sys
import tempfile

from outils import Jeu, RACINE, lire_constantes, lire_symboles

sys.path.insert(0, os.path.join(RACINE, "tools"))
import missions  # noqa: E402
import textes  # noqa: E402
import test_carnet as tk  # noqa: E402
import test_choix as tc_  # noqa: E402
import test_doudou as td  # noqa: E402
import test_missions as tm  # noqa: E402
import test_textes as tt  # noqa: E402
from test_ecran import appeler  # noqa: E402

SRC = os.path.join(RACINE, "src")
DONNEES = os.path.join(RACINE, "donnees")
_MAT = lire_constantes(os.path.join(SRC, "materiel.inc"), r"BANQUE_[A-Z_]+|SUITE_DRAPEAU|ETAT_[A-Z_]+")
BANQUE_MISSIONS_SUITE, BANQUE_SCRIPTS_SUITE, SUITE_DRAPEAU = (_MAT[n] for n in ("BANQUE_MISSIONS_SUITE", "BANQUE_SCRIPTS_SUITE", "SUITE_DRAPEAU"))
BANQUE_SCRIPTS = lire_constantes(os.path.join(SRC, "script.inc"), r"BANQUE_SCRIPTS")["BANQUE_SCRIPTS"]
MISSIONS_BANQUE = missions.MISSIONS_BANQUE
ETAT_EXPLORATION, ETAT_SCRIPT = _MAT["ETAT_EXPLORATION"], _MAT["ETAT_SCRIPT"]
ECE_TITRE_MAX = lire_constantes(os.path.join(SRC, "episode.asm"), r"ECE_TITRE_MAX")["ECE_TITRE_MAX"]
TEXTE_SUITE = ("Ce script est dans", "la seconde banque.")


# ---------------------------------------------------------------- 1. les numeros
def test_les_banques_de_la_suite_sont_reservees_et_a_personne_d_autre(v):
    v.verifier("titres de mission : la banque de la suite est la 32", BANQUE_MISSIONS_SUITE, 32)
    v.verifier("scripts : la banque de la suite est la 33", BANQUE_SCRIPTS_SUITE, 33)
    v.verifier("le bit de la suite est le bit 15", SUITE_DRAPEAU, 0x8000)
    v.verifier("l'outil des missions ecrit la meme valeur du bit", missions.SUITE_DRAPEAU, SUITE_DRAPEAU)
    pris = set(textes.BANQUES_TEXTES) | {MISSIONS_BANQUE, BANQUE_SCRIPTS}
    v.verifier("ni 32 ni 33 ne sont deja prises par les textes, les titres ou les scripts", {BANQUE_MISSIONS_SUITE, BANQUE_SCRIPTS_SUITE} & pris, set())
    v.verifier("les textes vont de 11 a 20", (textes.BANQUES_TEXTES[0], textes.BANQUES_TEXTES[-1], len(textes.BANQUES_TEXTES)), (11, 20, 10))
    v.verifier("les banques des textes se suivent (pas de trou)", list(textes.BANQUES_TEXTES), list(range(11, 21)))


# ---------------------------------------------------------------- 2. l'outil range les missions
def une_mission(numero, longue=True):
    """Une mission de taille maximale : titre de 16 caracteres (T98), 8 etapes, 4 notes, bilans de 3 lignes de 18 caracteres."""
    ligne = "x" * 18
    t = f"[m{numero}]\nnumero {numero}\ntitre {'x' * 16}\npoints 4\nseuils 2 3\nscript PanneauNadia\n"
    if longue:
        t += "".join(f"etape {k} {ligne}\n" for k in range(1, 9)) + "".join(f"note {k} {ligne}\n" for k in range(1, 5))
        t += "".join(f"bilan {k} {ligne} | {ligne} | {ligne}\n" for k in (3, 2, 1))
    else:
        t += "etape 1 Premiere\nbilan 3 trois\nbilan 2 deux\nbilan 1 un\n"
    return t


def test_l_outil_range_les_missions_dans_la_premiere_banque_puis_dans_la_suite(v):
    liste = tm.lire("".join(une_mission(n) for n in range(40)))
    taille = missions.taille_textes(liste[0])
    # 40 missions de la taille MAXIMALE d'une mission : elles ne tiennent plus dans la banque 1 seule, elles tiennent dans les deux
    v.verifier("40 missions au maximum de taille depassent la banque 1 seule", 40 * taille > missions.PLACE_BANQUE_PREMIERE, True)
    banque_de, pris = missions.rangement(liste)
    v.verifier("...et tiennent dans les deux banques", pris["premiere"] <= missions.PLACE_BANQUE_PREMIERE and pris["suite"] <= missions.PLACE_BANQUE_SUITE, True)
    ordre = [banque_de[m.nom] for m in liste]
    v.verifier("on remplit la premiere banque d'abord, on ne revient jamais en arriere",
               ordre, ["premiere"] * ordre.count("premiere") + ["suite"] * ordre.count("suite"))
    v.verifier("les deux banques sont utilisees", (ordre.count("premiere") > 0, ordre.count("suite") > 0), (True, True))
    v.verifier("la taille calculee est celle de l'assembleur (16 pointeurs + titre de 16 + 19 chaines de 19 octets, bilans de 59)",
               taille, 2 * 16 + 17 + 3 * (3 * 18 + 2 + 1) + 8 * 19 + 4 * 19)
    # des places minuscules : la premiere banque en prend 3, la suite 2, la sixieme est refusee
    avant = (missions.PLACE_BANQUE_PREMIERE, missions.PLACE_BANQUE_SUITE)
    try:
        missions.PLACE_BANQUE_PREMIERE, missions.PLACE_BANQUE_SUITE = 3 * taille, 2 * taille
        banque_de, _ = missions.rangement(liste[:5])
        v.verifier("3 missions dans la premiere, 2 dans la suite", [banque_de[m.nom] for m in liste[:5]], ["premiere"] * 3 + ["suite"] * 2)
        try:
            missions.rangement(liste[:6])
            v.verifier("la 6e mission est refusee", "acceptee a tort", "refusee")
        except missions.ErreurDessin as e:
            v.verifier("la 6e mission est refusee, en francais, avec le nom de la mission",
                       ("ne tiennent pas dans les banques" in str(e), liste[5].nom in str(e)), (True, True))
    finally:
        missions.PLACE_BANQUE_PREMIERE, missions.PLACE_BANQUE_SUITE = avant


def test_la_vraie_place_de_la_banque_1_laisse_la_place_a_son_code(v):
    """PLACE_BANQUE_PREMIERE + le code de la banque 1 (mesure dans le fichier .map) tient dans la banque : rgblink ne le dirait
    qu'a l'assemblage, et seulement quand les missions auraient deja rempli la banque."""
    import budget
    carte = budget.Carte()
    code = sum(t for nom, b, t in carte.sections if b == MISSIONS_BANQUE and not nom.startswith("MissionsTextes"))
    v.verifier(f"code de la banque 1 ({code} octets) + place des textes ({missions.PLACE_BANQUE_PREMIERE}) <= 16384",
               code + missions.PLACE_BANQUE_PREMIERE <= 0x4000, True)


# ---------------------------------------------------------------- 3. la cartouche d'essai
_ESSAI = {}


def cartouche_d_essai():
    """Copie le depot dans un dossier temporaire, y reduit la place de la banque 1 (les missions de numero eleve tombent en
    banque 32), y ajoute un script en banque 33 donne a l'habitant de BOURG-01, et assemble le tout avec `make`.
    Rend (rom, sym, missions de la banque 1, missions de la banque 32)."""
    if _ESSAI:
        return _ESSAI["r"]
    tmp = tempfile.mkdtemp(prefix="t65-")
    atexit.register(shutil.rmtree, tmp, True)
    for d in ("src", "donnees"):
        shutil.copytree(os.path.join(RACINE, d), os.path.join(tmp, d))
    shutil.copytree(os.path.join(RACINE, "tools"), os.path.join(tmp, "tools"), ignore=shutil.ignore_patterns("tests", "__pycache__"))
    shutil.copy(os.path.join(RACINE, "Makefile"), tmp)

    def changer(chemin, avant, apres):
        chemin = os.path.join(tmp, chemin)
        with open(chemin, encoding="utf-8") as f:
            s = f.read()
        assert avant in s, f"{chemin} : « {avant} » introuvable"
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(s.replace(avant, apres, 1))

    # la banque 1 ne prend que la premiere mission (la plus petite place qui la contient) ; les autres vont en banque 32
    liste = missions.charger_missions(DONNEES)
    premiere = liste[0]
    changer("tools/missions.py", f"PLACE_BANQUE_PREMIERE = {missions.PLACE_BANQUE_PREMIERE}", f"PLACE_BANQUE_PREMIERE = {missions.taille_textes(premiere)}")
    # un script en banque 33, donne a l'habitant de BOURG-01 (qui parlait avec Script_Bourg01Habitant, en banque 9)
    with open(os.path.join(tmp, "src", "scripts_suite_essai.asm"), "w", encoding="utf-8") as f:
        f.write('SECTION "ScriptsSuiteEssai", ROMX, BANK[BANQUE_SCRIPTS_SUITE]\n\nScript_EssaiSuite:\n    dire TEXTE_ESSAI_SUITE\n    fin\n')
    changer("src/main.asm", 'INCLUDE "scripts_lettre.asm"', 'INCLUDE "scripts_suite_essai.asm"\nINCLUDE "scripts_lettre.asm"')
    with open(os.path.join(tmp, "donnees", "textes", "essai_suite.txt"), "w", encoding="utf-8") as f:
        f.write("[essai_suite] Banque 33\n" + "\n".join(TEXTE_SUITE) + "\n")
    changer("donnees/ecrans/bourg-01.txt", "script=Bourg01Habitant", "script=EssaiSuite")
    p = subprocess.run(["make"], cwd=tmp, capture_output=True, text=True)
    assert p.returncode == 0, f"make refuse dans la cartouche d'essai : {(p.stdout + p.stderr)[-600:]}"
    rom, sym = os.path.join(tmp, "gendarme.gbc"), os.path.join(tmp, "build", "gendarme.sym")
    s = lire_symboles(sym)
    en_1 = [m.nom for m in liste if s["Mission_" + m.nom][0] == MISSIONS_BANQUE]
    en_32 = [m.nom for m in liste if s["Mission_" + m.nom][0] == BANQUE_MISSIONS_SUITE]
    _ESSAI["r"] = (rom, sym, en_1, en_32)
    return _ESSAI["r"]


def demarrer(rom, sym):
    jeu = Jeu(rom=rom, sym=sym)
    jeu.attendre(180)
    return jeu


def test_la_cartouche_d_essai_a_des_missions_dans_les_deux_banques(v):
    rom, sym, en_1, en_32 = cartouche_d_essai()
    tous = [m.nom for m in missions.charger_missions(DONNEES)]
    v.verifier("la premiere mission est en banque 1", en_1, tous[:1])
    v.verifier("les autres sont en banque 32", en_32, tous[1:])
    v.verifier("il y a au moins deux missions en banque 32 (doudou_perdu, derniere_place)", len(en_32) >= 2, True)
    # le jeu normal : tout est en banque 1
    normal = lire_symboles()
    v.verifier("jeu normal : toutes les missions sont en banque 1", sorted({normal["Mission_" + n][0] for n in tous}), [MISSIONS_BANQUE])
    s = lire_symboles(sym)
    v.verifier("le script d'essai est en banque 33", s["Script_EssaiSuite"][0], BANQUE_SCRIPTS_SUITE)


def mots_de_la_table(rom, sym):
    """{numero de mission: (adresse du script, adresse des textes)} lus dans TableMissions de la cartouche (banque 0)."""
    s = lire_symboles(sym)
    with open(rom, "rb") as f:
        d = f.read()
    base = s["TableMissions"][1]
    nb = (s["TableMissionsFin"][1] - base) // 9
    return {n: (d[base + 9 * n + 5] | d[base + 9 * n + 6] << 8, d[base + 9 * n + 7] | d[base + 9 * n + 8] << 8) for n in range(nb)
            if d[base + 9 * n] != 0}


def test_l_adresse_des_textes_a_son_bit_15_leve_si_et_seulement_si_ils_sont_en_banque_32(v):
    rom, sym, _, _ = cartouche_d_essai()
    s = lire_symboles(sym)
    table = mots_de_la_table(rom, sym)
    liste = {m.nom: m for m in missions.charger_missions(DONNEES)}
    mauvais = []
    for nom, m in liste.items():
        n = m.numero
        banque, adr = s["Mission_" + nom]
        script, textes_ = table[n]
        attendu = adr | (SUITE_DRAPEAU if banque == BANQUE_MISSIONS_SUITE else 0)
        if textes_ != attendu:
            mauvais.append((nom, banque, hex(textes_), hex(attendu)))
        # T77 : un script de mission peut etre en banque 9 (adresse seule) OU en banque 33 (bit 15 leve : « La visite »)
        banque_s, adr_s = s["Script_" + m.script]
        attendu_s = adr_s | (SUITE_DRAPEAU if banque_s == BANQUE_SCRIPTS_SUITE else 0)
        if script != attendu_s:
            mauvais.append((nom, f"script en banque {banque_s}", hex(script), hex(attendu_s)))
    v.verifier("MI_TEXTES : adresse (+ bit 15 en banque 32), MI_SCRIPT : adresse (+ bit 15 en banque 33)", mauvais, [])
    v.verifier("au moins une adresse de textes a le bit 15", any(t & SUITE_DRAPEAU for _, t in table.values()), True)
    # le jeu normal n'a jamais le bit
    table_normale = mots_de_la_table(os.path.join(RACINE, "gendarme.gbc"), os.path.join(RACINE, "build", "gendarme.sym"))
    v.verifier("jeu normal : aucun bit 15 (tout est en banque 1)", [n for n, (_, t) in table_normale.items() if t & SUITE_DRAPEAU], [])


# ---- les memes textes a l'ecran
def fin_de_mission(rom, sym, mission, niveau):
    """L'ecran de fin de la mission au niveau donne, une fois arrive a l'attente : l'image du haut (titre, etoiles, bilan)."""
    jeu = demarrer(rom, sym)
    m = jeu.pb.memory
    m[jeu.adresse("wMissionNiveau")] = niveau
    appeler(jeu, "LancerFinMission", A=mission)
    assert tm.attendre_ecran(jeu, tm.FM_ATTENTE), f"l'ecran de fin de la mission {mission} n'arrive jamais"
    jeu.attendre(10)
    image = jeu.pb.screen.image.convert("RGB").crop((0, 0, 160, 120))     # sans l'invite, qui clignote : rangee 16
    rangees = [[m[0x9800 + r * 32 + c] for c in range(20)] for r in range(18)]
    jeu.fin()
    return image, rangees


def test_l_ecran_de_fin_montre_les_memes_textes_depuis_la_banque_32(v):
    from PIL import ImageChops
    rom, sym, en_1, en_32 = cartouche_d_essai()
    for nom in en_32 + en_1:
        n = tm.numero_mission(nom)
        for niveau in (1, 2, 3):
            image, _ = fin_de_mission(rom, sym, n, niveau)
            ref, _ = fin_de_mission(os.path.join(RACINE, "gendarme.gbc"), os.path.join(RACINE, "build", "gendarme.sym"), n, niveau)
            v.verifier(f"fin de mission « {nom} » (banque {'32' if nom in en_32 else '1'}), niveau {niveau} : meme image que dans le jeu normal",
                       ImageChops.difference(image, ref).getbbox(), None)
    # et ce n'est pas une image vide : le titre est bien ecrit (la rangee du titre n'est pas faite d'espaces)
    image, _ = fin_de_mission(rom, sym, tm.numero_mission(en_32[0]), 3)
    titre = image.crop((0, 24, 160, 32))
    v.verifier("le titre est dessine (la rangee 3 n'est pas unie)", len(set(titre.getdata())) > 1, True)


def test_la_page_decouvertes_lit_le_titre_en_banque_32(v):
    """CARNET3 : la page Decouvertes (carnet) lit le titre d'une mission par DecTitreMission (banque 0 : elle change de banque).
    Avant CARNET3 ce test regardait la page « En cours » (retiree) : il lisait les textes de la mission en cours dans la banque 1 ou 32.
    Ici : le titre copie dans wDecTitre est le meme dans la cartouche d'essai et dans le jeu normal, et c'est le titre ecrit."""
    rom, sym, en_1, en_32 = cartouche_d_essai()
    tous = {m.nom: m for m in missions.charger_missions(DONNEES)}
    jeu_e, jeu_n = demarrer(rom, sym), Jeu()
    jeu_n.attendre(180)
    for nom in en_32 + en_1:
        m = tous[nom]
        lus = []
        for jeu in (jeu_e, jeu_n):
            a = jeu.adresse("wDecTitre")
            for i in range(17):
                jeu.pb.memory[a + i] = 0xEE
            appeler(jeu, "DecTitreMission", A=m.numero, D=a >> 8, E=a & 255)
            lus.append(bytes(jeu.pb.memory[a + i] for i in range(len(m.titre_octets) + 1)))
        attendu = bytes(m.titre_octets) + b"\x00"
        v.verifier(f"titre de « {nom} » (banque {'32' if nom in en_32 else '1'}) : meme octets dans les deux cartouches", lus[0], lus[1])
        v.verifier(f"titre de « {nom} » : ce sont les octets du titre ecrit dans donnees/missions", lus[0], attendu)
    v.verifier("la banque visible est remise (hBanque revenu a une banque de code)", jeu_e.lire("hBanque") not in (BANQUE_MISSIONS_SUITE,), True)
    jeu_e.fin()
    jeu_n.fin()


def test_l_ecran_des_episodes_lit_le_titre_en_banque_32(v):
    """EpisodeTitreMission (banque 0) : le titre copie dans wEcTitreMission est le meme dans les deux cartouches, et c'est le titre."""
    rom, sym, en_1, en_32 = cartouche_d_essai()
    tous = {m.nom: m for m in missions.charger_missions(DONNEES)}
    jeu_e, jeu_n = demarrer(rom, sym), Jeu()
    jeu_n.attendre(180)
    for nom in en_32 + en_1:
        m = tous[nom]
        lus = []
        for jeu in (jeu_e, jeu_n):
            appeler(jeu, "EpisodeTitreMission", A=m.numero)
            a = jeu.adresse("wEcTitreMission")
            lus.append(bytes(jeu.pb.memory[a + i] for i in range(ECE_TITRE_MAX + 1)))
        attendu = (bytes(m.titre_octets)[:ECE_TITRE_MAX] + b"\x00").ljust(ECE_TITRE_MAX + 1, b"\x00")
        v.verifier(f"titre de « {nom} » : meme octets dans les deux cartouches", lus[0], lus[1])
        v.verifier(f"titre de « {nom} » : ce sont les octets du titre ecrit dans donnees/missions", lus[0][:len(m.titre_octets) + 1], attendu[:len(m.titre_octets) + 1])
    v.verifier("la banque visible est remise (hBanque revenu a une banque de code)", jeu_e.lire("hBanque") not in (BANQUE_MISSIONS_SUITE,), True)
    jeu_e.fin()
    jeu_n.fin()


# ---- un script de la banque 33
def test_un_script_de_la_banque_33_se_joue(v):
    rom, sym, _, _ = cartouche_d_essai()
    s = lire_symboles(sym)
    v.verifier("le script d'essai est en banque 33, a une adresse de banque ROM ($4000-$7FFF)",
               (s["Script_EssaiSuite"][0], 0x4000 <= s["Script_EssaiSuite"][1] < 0x8000), (BANQUE_SCRIPTS_SUITE, True))
    jeu = demarrer(rom, sym)
    td.parler(jeu, 3, 10)           # l'habitant de BOURG-01 : on s'approche, on le regarde, A
    v.verifier("l'etat est « script »", jeu.lire("hEtat"), ETAT_SCRIPT)
    v.verifier("le script tourne dans la banque 33", jeu.lire("wScriptBanque"), BANQUE_SCRIPTS_SUITE)
    assert tc_.attendre_phase_s(jeu, tt.DLG_ATTENTE), "la boite du script de la banque 33 n'est jamais devenue pleine"
    jeu.pb.tick(2)
    v.verifier("ligne 1 : le texte du script", tt.ligne_boite(jeu, 0), TEXTE_SUITE[0].ljust(18))
    v.verifier("ligne 2", tt.ligne_boite(jeu, 1), TEXTE_SUITE[1].ljust(18))
    jeu.fin()
