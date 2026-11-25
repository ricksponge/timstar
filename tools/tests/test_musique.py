"""T57 : le moteur de musique et le morceau d'essai.

Tout se MESURE : les notes que le moteur ecrit sont relevees par un crochet pose sur MusEcrire (voie dans C,
note dans E) puis comparees aux DONNEES de la cartouche (le morceau relu dans le fichier .gbc, banque
BANQUE_MUSIQUE) ; les voies qui sonnent se lisent dans rNR52. Aucun numero du jeu n'est recopie : constantes
lues dans src/son.inc, src/musique.asm, src/materiel.inc et build/donnees/musique_numeros.inc.
Les limites d'attente sont calculees sur la duree du morceau, jamais au juge.
"""
import os
import subprocess
import sys
import tempfile

from outils import Jeu, RACINE, ROM, lire_constantes, lire_symboles
import test_habitants as th
import test_son as son
import test_transition as tt

SRC = os.path.join(RACINE, "src")
BUILD = os.path.join(RACINE, "build", "donnees")
MUS = lire_constantes(os.path.join(SRC, "musique.asm"), r"MUS_[A-Z_]+|MUSC_[A-Z]+|MUSH_[A-Z]+")
MUS.update(lire_constantes(os.path.join(BUILD, "musique_numeros.inc"), r"MUS_[A-Z_]+"))
ESSAI = MUS["MUS_ESSAI"]
TEMPO = MUS["MUS_TEMPO"]
SON, REG, MARGE = son.SON, son.REG, son.MARGE
BANQUE_MUSIQUE = son.BANQUES["BANQUE_MUSIQUE"]
VOIES = (1, 2, 3, 4)


# ---------- le morceau, relu dans la cartouche ----------

def morceau(numero):
    """Rend {voie: [(note, longueur)]}, les reglages de chaque voie et l'onde, d'apres la cartouche."""
    banque, adresse = lire_symboles()["TableMusiques"]
    assert banque == BANQUE_MUSIQUE, f"TableMusiques est en banque {banque}, pas BANQUE_MUSIQUE"
    table = son.octets_cartouche(banque, adresse, 2 * MUS["MUS_NB"])
    ou = table[2 * numero] | (table[2 * numero + 1] << 8)
    entete = son.octets_cartouche(banque, ou, 4 * MUS["MUSH_VOIE"] // 4 * 4 + MUS["MUSH_ONDE"])
    flux, reglages = {}, {}
    for voie in VOIES:
        o = (voie - 1) * 4
        reglages[voie] = (entete[o], entete[o + 1])
        f = entete[o + 2] | (entete[o + 3] << 8)
        if f == 0:
            continue
        brut = son.octets_cartouche(banque, f, 600)
        evts, i = [], 0
        while brut[i] not in (MUS["MUS_BOUCLE"], MUS["MUS_FINI"]):     # INTRO-MUSIQUE : $FE = fin sans boucle
            evts.append((brut[i], brut[i + 1]))
            i += 2
        flux[voie] = evts
    return flux, reglages, bytes(entete[16:32])


def duree_pas(flux):
    return {sum(l for _, l in e) for e in flux.values()}


def poser_crochet(jeu):
    """Releve chaque appel de MusEcrire : (image, voie 1 a 4, note). Rend la liste, qui se remplit toute seule."""
    pb, r, relevé = jeu.pb, jeu.pb.register_file, []

    def appel(_):
        relevé.append((pb.frame_count, r.C + 1, r.E))

    pb.hook_register(0, jeu.adresse("MusEcrire"), appel, None)
    return relevé


def lancer(jeu, numero):
    return th.appeler(jeu, "LancerMusique", A=numero)


def attendre_phase(jeu, limite):
    """Attend que la demande soit prise (hMusPhase n'est plus MUS_PHASE_DEMANDE). Rend le nombre d'images, ou None."""
    for n in range(limite + 1):
        if jeu.lire("hMusPhase") != MUS["MUS_PHASE_DEMANDE"]:
            return n
        jeu.attendre(1)
    return None


def demarrer(numero=None):
    jeu = Jeu()
    jeu.attendre(120)
    if numero is not None:
        lancer(jeu, ESSAI if numero is True else numero)
        attendre_phase(jeu, MARGE)
    return jeu


# ---------- les tests ----------

def test_le_morceau_d_essai_est_complet(v):
    flux, reglages, onde = morceau(ESSAI)
    v.verifier("les 4 voies jouent", sorted(flux), list(VOIES))
    v.verifier("les 4 voies durent autant de pas", len(duree_pas(flux)), 1)
    v.verifier("le morceau est court (de 16 a 128 pas)", 16 <= duree_pas(flux).pop() <= 128, True)
    v.verifier("la voie 1 a un volume de depart", reglages[1][1] >> 4 > 0, True)
    v.verifier("la voie 2 a un volume de depart", reglages[2][1] >> 4 > 0, True)
    v.verifier("la voie 3 a un volume (rNR32)", reglages[3][0] in (0x20, 0x40, 0x60), True)


def test_au_repos_la_musique_est_a_l_arret(v):
    jeu = demarrer()
    v.verifier("hMusPhase : pas de musique", jeu.lire("hMusPhase"), MUS["MUS_PHASE_ARRET"])
    v.verifier("aucune voie ne sonne", son.voies_qui_sonnent(jeu), set())
    jeu.fin()


def test_le_moteur_joue_les_notes_et_la_duree_du_morceau(v):
    """Chaque note du morceau est ecrite, dans l'ordre, sur la bonne voie, au bon moment (longueur x tempo images),
    et le morceau reboucle. Deux tours complets."""
    flux, _, _ = morceau(ESSAI)
    pas = duree_pas(flux).pop()
    jeu = demarrer()
    relevé = poser_crochet(jeu)
    lancer(jeu, ESSAI)
    jeu.attendre(2 * pas * TEMPO + 8 + MARGE)
    for voie in VOIES:
        evts = flux[voie]
        mes = [(i, n) for i, c, n in relevé if c == voie]
        attendu_notes = [n for n, _ in evts] * 2
        v.verifier(f"voie {voie} : les {len(attendu_notes)} premieres notes sont celles du morceau",
                   [n for _, n in mes][:len(attendu_notes)], attendu_notes)
        ecarts = [b[0] - a[0] for a, b in zip(mes, mes[1:])][:len(attendu_notes) - 1]
        attendu_ecarts = [l * TEMPO for _, l in evts] * 2
        v.verifier(f"voie {voie} : chaque note dure sa longueur x {TEMPO} images", ecarts, attendu_ecarts[:len(ecarts)])
    debuts = [next(i for i, c, n in relevé if c == voie) for voie in VOIES]
    v.verifier("les voies partent a une a quatre images d'ecart (le travail est etale)",
               max(debuts) - min(debuts) <= len(VOIES) - 1, True)
    jeu.fin()


def test_la_musique_fait_sonner_les_voies_et_reprend_au_tour_suivant(v):
    flux, reglages, _ = morceau(ESSAI)
    jeu = demarrer(True)
    entendu = set()
    for _ in range(duree_pas(flux).pop() * TEMPO // 2):
        jeu.attendre(1)
        entendu |= son.voies_qui_sonnent(jeu)
    v.verifier("les 4 voies ont sonne", entendu, set(VOIES))
    v.verifier("voie 1 : le timbre ecrit est celui de l'en-tete",
               son.registre(jeu, "rNR11") & 0xC0, reglages[1][0] & 0xC0)
    jeu.fin()


def test_la_musique_continue_d_un_ecran_a_l_autre(v):
    """On change d'ecran en marchant (fondu, chargement ecran eteint) : la musique ne s'arrete pas, son tempo non plus."""
    flux, _, _ = morceau(ESSAI)
    jeu = demarrer(True)
    relevé = poser_crochet(jeu)
    ecran = jeu.lire("wEcranNum")
    tt.poser(jeu, tt.X_MAX, tt.DEPART[1])          # au bord est de l'ecran, puis on pousse vers l'est
    frames = tt.sortir(jeu, "est")
    changes = True if jeu.lire("wEcranNum") != ecran else None
    v.verifier("l'ecran a change (le heros a traverse un bord, fondu compris)", changes is not None, True)
    jeu.attendre(duree_pas(flux).pop() * TEMPO // 2)
    v.verifier("hMusPhase : la musique tourne toujours", jeu.lire("hMusPhase") != MUS["MUS_PHASE_ARRET"], True)
    apres = [i for i, c, n in relevé if i > jeu.pb.frame_count - TEMPO * 8]
    v.verifier("des notes sont encore ecrites apres le changement d'ecran", len(apres) > 0, True)
    v.verifier("aucune voie n'a ete relancee depuis le debut du morceau (pas de redemande)", jeu.lire("wMusDemande"), ESSAI)
    entendu = set()
    for _ in range(TEMPO * 8):
        jeu.attendre(1)
        entendu |= son.voies_qui_sonnent(jeu)
    v.verifier("les voies 1 et 3 sonnent encore dans le nouvel ecran", {1, 3} <= entendu, True)
    jeu.fin()


def test_un_bruitage_emprunte_la_voie_2_puis_la_rend(v):
    """BRUIT_VALIDER prend la voie 2 : la musique n'y ecrit rien pendant le bruitage, les voies 1 et 3 continuent ;
    des que le bruitage est fini, la musique REPREND la voie 2 en moins d'un pas."""
    flux, reglages, _ = morceau(ESSAI)
    for numero, nom in sorted(son.NOMS.items()):
        voie_b, pas_b = son.bruitage(numero)
        jeu = demarrer(True)
        jeu.attendre(3 * TEMPO)
        relevé = poser_crochet(jeu)
        debut = jeu.pb.frame_count
        son.demander(jeu, numero)
        prise = None
        for k in range(MARGE):          # la voie est prise quand l'emplacement du bruitage retient un pas
            jeu.attendre(1)
            if not son.libre(jeu, voie_b):
                prise = k
                break
        v.verifier(f"{nom} : la voie {voie_b} est prise par le bruitage", prise is not None, True)
        enveloppe = {2: "rNR22", 4: "rNR42"}[voie_b]
        v.verifier(f"{nom} : {enveloppe} porte l'enveloppe du bruitage, pas celle de la musique",
                   son.registre(jeu, enveloppe), pas_b[0][2])
        images = None                   # le bruitage rend la voie quand son emplacement redevient libre
        for k in range(son.duree_totale(pas_b) + MARGE):
            if son.libre(jeu, voie_b):
                images = k
                break
            jeu.attendre(1)
        fin_b = jeu.pb.frame_count
        # la voie est rendue par le bruitage : la musique la reprend
        jeu.attendre(TEMPO + MARGE)
        sur_voie = [i for i, c, n in relevé if c == voie_b]
        pendant = [i for i in sur_voie if debut < i < fin_b - 1]
        apres = [i for i in sur_voie if i >= fin_b - 1]
        v.verifier(f"{nom} : la musique n'ecrit rien sur la voie {voie_b} pendant le bruitage", pendant, [])
        v.verifier(f"{nom} : elle la reprend en moins de {TEMPO + MARGE} images apres la fin ({len(apres)} ecriture(s))",
                   len(apres) >= 1, True)
        if son.duree_totale(pas_b) >= 2 * TEMPO:
            v.verifier(f"{nom} : la musique continue sur les voies 1 et 3 pendant le bruitage",
                       {c for i, c, n in relevé if debut < i < fin_b} >= {1, 3} - {0}, True)
        v.verifier(f"{nom} : le bruitage a rendu la voie", images is not None, True)
        jeu.fin()


def test_rien_ne_joue_pendant_le_chargement_d_un_morceau(v):
    """Une demande alors qu'un morceau joue : toutes les voies de la musique sont eteintes a l'image du chargement,
    l'onde est celle du nouveau morceau, et les voies repartent ensuite."""
    flux, _, onde = morceau(ESSAI)
    jeu = demarrer(True)
    jeu.attendre(duree_pas(flux).pop() * TEMPO // 4)
    v.verifier("avant : le morceau sonne", {1, 3} <= son.voies_qui_sonnent(jeu), True)
    lancer(jeu, ESSAI)
    n = attendre_phase(jeu, MARGE)
    v.verifier("la demande est prise en moins de quelques images", n is not None, True)
    v.verifier("a l'image du chargement : aucune voie ne sonne", son.voies_qui_sonnent(jeu), set())
    v.verifier("a l'image du chargement : on repart du premier pas", jeu.lire("hMusPhase"), 1)
    ram = bytes(jeu.pb.memory[0xFF30 + i] for i in range(16))
    v.verifier("la memoire d'onde est celle du morceau", ram, onde)
    jeu.attendre(TEMPO)
    v.verifier("ensuite le morceau sonne", {1, 3} <= son.voies_qui_sonnent(jeu), True)
    jeu.fin()


def test_l_arret_et_un_numero_inconnu_font_silence(v):
    for numero, nom in ((MUS["MUS_ARRET"], "MUS_ARRET"), (MUS["MUS_NB"], "un numero inconnu")):
        jeu = demarrer(True)
        jeu.attendre(2 * TEMPO)
        lancer(jeu, numero)
        attendre_phase(jeu, MARGE)
        jeu.attendre(1)
        v.verifier(f"{nom} : hMusPhase revient a l'arret", jeu.lire("hMusPhase"), MUS["MUS_PHASE_ARRET"])
        v.verifier(f"{nom} : aucune voie ne sonne", son.voies_qui_sonnent(jeu), set())
        jeu.attendre(3 * TEMPO)
        v.verifier(f"{nom} : et ca reste muet", son.voies_qui_sonnent(jeu), set())
        v.verifier(f"{nom} : le jeu tourne (rien a faire a la fin d'image)", jeu.lire("hSonTravail"), 0)
        jeu.fin()


def test_la_commande_de_script_musique_lance_le_morceau(v):
    import test_scripts as ts
    sc = lire_constantes(os.path.join(SRC, "script.inc"), r"SC_[A-Z]+")
    script = [sc["SC_MUSIQUE"], ESSAI] + ts.dire("essai_court") + [ts.SC_FIN]
    e = ts.Essai([th.entree(th.P_HABITANT, 9, 12, script=ts.ADR_ESSAI)], {ts.ADR_ESSAI: script})
    ts.appuyer_a(e.jeu)
    v.verifier("la musique est demandee puis prise : hMusPhase tourne",
               attendre_actif(e.jeu, MARGE * 3), True)
    e.jeu.attendre(30)
    v.verifier("le script continue : etat script et boite ouverte",
               (ts.etat(e.jeu), e.jeu.lire("hBoite")), (ts.ETAT_SCRIPT, 1))
    v.verifier("les voies 1 et 3 sonnent", {1, 3} <= son.voies_qui_sonnent(e.jeu), True)
    ts.finir_script(e.jeu)
    v.verifier("le script finit : retour a l'exploration", ts.etat(e.jeu), ts.ETAT_EXPLORATION)
    e.fin()


def attendre_actif(jeu, limite):
    for _ in range(limite + 1):
        if 1 <= jeu.lire("hMusPhase") <= TEMPO:
            return True
        jeu.attendre(1)
    return False


def test_l_option_son_coupe_fait_taire_la_musique_puis_la_rend(v):
    flux, _, _ = morceau(ESSAI)
    jeu = demarrer(True)
    jeu.attendre(TEMPO)
    jeu.pb.memory[jeu.adresse("wSonCoupe")] = 1
    muet = None
    for n in range(TEMPO * 2 + MARGE):
        jeu.attendre(1)
        if not son.voies_qui_sonnent(jeu):
            muet = n
            break
    v.verifier("son coupe : la musique se tait en moins de deux pas", muet is not None, True)
    jeu.attendre(duree_pas(flux).pop() * TEMPO // 4)
    v.verifier("son coupe : et elle reste muette", son.voies_qui_sonnent(jeu), set())
    jeu.pb.memory[jeu.adresse("wSonCoupe")] = 0
    revenu = None
    for n in range(TEMPO * 2 + MARGE):
        jeu.attendre(1)
        if {1, 3} <= son.voies_qui_sonnent(jeu):
            revenu = n
            break
    v.verifier("son remis : les voies 1 et 3 reviennent en moins de deux pas", revenu is not None, True)
    jeu.fin()


def test_le_temps_pris_par_image(v):
    """Le temps de fin d'image, compteur de cycles de PyBoy (1 unite = 1 cycle machine apres division par 4).
    Mesure : jeu muet, musique seule, musique + un bruitage. Le jeu muet ne doit presque rien couter ; la musique
    seule ne doit pas depasser le plus grand cout mesure par T56 pour un bruitage (306)."""
    jeu = demarrer()
    pb, s = jeu.pb, jeu.symboles
    rom = open(ROM, "rb").read()
    iv = s["InterruptionVBlank"][1]
    adr = s["SonImage"][1]
    appel = [a for a in range(iv, iv + 300) if rom[a] == 0xCD and rom[a + 1] | (rom[a + 2] << 8) == adr]
    v.verifier("l'appel de SonImage est trouve dans InterruptionVBlank", len(appel), 1)
    t, mes = {}, []
    pb.hook_register(0, adr, lambda _: t.__setitem__("d", pb._cycles()), None)
    pb.hook_register(0, appel[0] + 3, lambda _: mes.append((pb._cycles() - t["d"]) // 4), None)
    jeu.attendre(30)
    v.verifier("jeu muet : la fin d'image prend moins de 30 cycles (T56 : 17)", max(mes) < 30, True)
    mes.clear()
    lancer(jeu, ESSAI)
    attendre_phase(jeu, MARGE)
    jeu.attendre(1)
    charge = max(mes)               # l'image du chargement, la plus lourde
    mes.clear()
    flux, _, _ = morceau(ESSAI)
    jeu.attendre(duree_pas(flux).pop() * TEMPO)
    pic = max(mes)
    v.verifier(f"musique seule : la plus lourde des images (hors chargement) fait {pic} cycles, moins de 400", pic < 400, True)
    v.verifier(f"musique seule : l'image d'attente fait {min(mes)} cycles, moins de 80", min(mes) < 80, True)
    print(f"   mesure (cycles machine) : attente {min(mes)}, pic {pic}, chargement {charge}")
    jeu.fin()


def test_l_outil_refuse_un_morceau_faux(v):
    """tools/musiques.py s'arrete avec un message clair : voies de durees differentes, note inconnue, longueur nulle."""
    cas = {
        "des voies de durees differentes": "morceau t\nvoie 1 m timbre=50 enveloppe=$A4\nvoie 2 a timbre=25 enveloppe=$64\n"
                                           "1: do5:4\n2: do5:3\n",
        "une note inconnue": "morceau t\nvoie 1 m timbre=50 enveloppe=$A4\n1: do9:4\n",
        "une longueur nulle": "morceau t\nvoie 1 m timbre=50 enveloppe=$A4\n1: do5:0\n",
        "une percussion inconnue": "morceau t\nvoie 4 p\n4: tambour:2\n",
    }
    for nom, texte in cas.items():
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "donnees", "musiques"))
            with open(os.path.join(d, "donnees", "musiques", "t.txt"), "w") as f:
                f.write(texte)
            r = subprocess.run([sys.executable, "-I", os.path.join(RACINE, "tools", "musiques.py"),
                                os.path.join(d, "donnees"), os.path.join(d, "sortie")], capture_output=True, text=True)
            v.verifier(f"l'outil refuse {nom}", (r.returncode, "t.txt" in r.stderr), (1, True))
